"""Offline fixtures only; neither Debian provenance nor CPU/hardware proof."""
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "installer"))
import packaged_root as p


class PackagedRootTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.root = self.base / "root"
        self.artifacts = self.base / "artifacts"
        (self.root / "etc").mkdir(parents=True)
        self.artifacts.mkdir()
        (self.root / "etc/os-release").write_text("ID=debian\nVERSION_CODENAME=bookworm\n")
        for name in ("kernel.deb", "runtime.deb"):
            (self.artifacts / name).write_bytes(b"fixture, not a Debian package")
        self.lock = {
            "schema": 1, "distro": "debian", "suite": "bookworm",
            "architecture": "amd64",
            "files": {"etc/os-release": p.digest(self.root / "etc/os-release")},
            "artifacts": {n: p.digest(self.artifacts / n)
                          for n in ("kernel.deb", "runtime.deb")},
            "packages": [{"name": "kernel", "version": "1", "architecture": "amd64",
                          "artifact": "kernel.deb"}],
            "kernel": "kernel.deb", "runtime": "runtime.deb",
        }
        self.lock_path = self.base / "lock.json"

    def run_inspect(self, **kw):
        self.lock_path.write_text(json.dumps(self.lock))
        return p.inspect(self.root, self.artifacts, self.lock_path, "bookworm", **kw)

    def test_inventory_is_partial_never_acceptance(self):
        result = self.run_inspect()
        self.assertTrue(result["content_validated"])
        for flag in ("accepted", "operator_inventory_authenticated",
                     "debian_repository_provenance_authenticated",
                     "package_to_root_derivation_verified", "cpu_execution_verified"):
            self.assertFalse(result[flag])
        self.assertIn("not --version", " ".join(p.CPU_CONTRACT["required_execution"]))
        self.assertIn("CPUID", " ".join(p.CPU_CONTRACT["required_execution"]))

    def test_missing_and_foreign_identity(self):
        original = copy.deepcopy(self.lock)
        for key in ("schema", "distro", "suite", "architecture", "kernel", "runtime",
                    "packages", "files", "artifacts"):
            self.lock = copy.deepcopy(original)
            del self.lock[key]
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.run_inspect()
        for key, value in (("distro", "ubuntu"), ("architecture", "arm64"),
                           ("suite", "trixie")):
            self.lock = copy.deepcopy(original)
            self.lock[key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.run_inspect()

    def test_tamper_missing_extra(self):
        for mode in ("tamper", "missing", "extra"):
            target = self.artifacts / "runtime.deb"
            target.write_bytes(b"fixture, not a Debian package")
            if mode == "tamper":
                target.write_bytes(b"tamper")
            elif mode == "missing":
                target.unlink()
            else:
                (self.artifacts / "extra").write_bytes(b"x")
            with self.subTest(mode=mode), self.assertRaises(ValueError):
                self.run_inspect()

    def test_root_identity_cannot_be_repaired_by_hash(self):
        (self.root / "etc/os-release").write_text("ID=ubuntu\nVERSION_CODENAME=bookworm\n")
        self.lock["files"]["etc/os-release"] = p.digest(self.root / "etc/os-release")
        with self.assertRaisesRegex(ValueError, "root identity"):
            self.run_inspect()

    def add_link(self, name, target):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.symlink_to(target)
        self.lock.setdefault("symlinks", {})[name] = target

    def add_file(self, name, content=b"fixture"):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        self.lock["files"][name] = p.digest(path)

    def test_debian_merged_usr_alternatives_soname_and_identity(self):
        self.add_file("usr/bin/editor")
        self.add_file("usr/lib/x86_64-linux-gnu/libfixture.so.1.2")
        self.add_file("usr/lib/os-release",
                      b"ID=debian\nVERSION_CODENAME=bookworm\n")
        (self.root / "etc/os-release").unlink()
        del self.lock["files"]["etc/os-release"]
        for name, target in (
                ("bin", "usr/bin"), ("lib", "/usr/lib"),
                ("etc/os-release", "../usr/lib/os-release"),
                ("etc/alternatives/editor", "/usr/bin/editor"),
                ("usr/bin/vi", "/etc/alternatives/editor"),
                ("usr/bin/view", "vi"),
                ("usr/lib/x86_64-linux-gnu/libfixture.so.1", "libfixture.so.1.2"),
                ("usr/lib/x86_64-linux-gnu/libfixture.so", "libfixture.so.1"),
                ("etc/library", "/lib/x86_64-linux-gnu/libfixture.so")):
            self.add_link(name, target)
        result = self.run_inspect()
        self.assertTrue(result["content_validated"])
        self.assertFalse(result["accepted"])
        entries, links = p.inventory(self.root, self.lock["files"],
                                      self.lock["symlinks"])
        self.assertEqual(p.resolve_entry("bin/view", entries, links), "usr/bin/editor")
        self.assertEqual(p.resolve_entry("etc/library", entries, links),
                         "usr/lib/x86_64-linux-gnu/libfixture.so.1.2")
        with patch.object(p, "digest", wraps=p.digest) as hashes:
            p.inventory(self.root, self.lock["files"], self.lock["symlinks"])
        self.assertEqual(hashes.call_count, len(self.lock["files"]))

    def test_unlisted_and_retargeted_links_rejected(self):
        self.add_link("etc/link", "os-release")
        self.run_inspect()
        self.lock["symlinks"] = {}
        with self.assertRaisesRegex(ValueError, "symlink inventory"):
            self.run_inspect()
        self.lock["symlinks"]["etc/link"] = "os-release"
        (self.root / "etc/link").unlink()
        (self.root / "etc/link").symlink_to("/etc/os-release")
        with self.assertRaisesRegex(ValueError, "retargeted"):
            self.run_inspect()

    def test_reject_dangling_cycles_escape_and_host_absolute(self):
        for target in ("absent", "/etc/passwd", "../../outside",
                       "/../etc/os-release", "link", "link/child",
                       "/etc/os-release/../os-release"):
            self.add_link("etc/link", target)
            with self.subTest(target=target), self.assertRaises(ValueError):
                self.run_inspect()
            (self.root / "etc/link").unlink()
        self.add_link("etc/link", "other")
        self.add_link("etc/other", "link")
        with self.assertRaisesRegex(ValueError, "cycle"):
            self.run_inspect()

    def test_absolute_targets_never_read_host(self):
        outside = self.base / "outside"
        outside.write_text("host sentinel")
        self.add_link("etc/link", str(outside))
        with patch.object(p, "digest", side_effect=AssertionError("unexpected read")):
            with self.assertRaisesRegex(ValueError, "dangling"):
                self.run_inspect()
        self.assertEqual(outside.read_text(), "host sentinel")

    def test_alias_files_inventory_and_ancestor_links_rejected(self):
        self.add_file("usr/bin/tool")
        self.add_link("bin", "usr/bin")
        self.lock["files"]["bin/tool"] = self.lock["files"]["usr/bin/tool"]
        with self.assertRaisesRegex(ValueError, "extra files"):
            self.run_inspect()
        del self.lock["files"]["bin/tool"]
        self.run_inspect()
        with self.assertRaisesRegex(ValueError, "unsafe inventory directory"):
            p.inventory(self.root / "bin", {"tool": self.lock["files"]["usr/bin/tool"]})

    def test_link_inventory_is_in_signed_lock(self):
        self.add_link("etc/link", "/etc/os-release")
        keyring, signature = self.base / "trusted.gpg", self.base / "lock.sig"
        keyring.write_bytes(b"mock")
        signature.write_bytes(b"mock")
        def verify(command, **kwargs):
            signed = json.loads(Path(command[-1]).read_text())
            self.assertEqual(signed["symlinks"], {"etc/link": "/etc/os-release"})
            return subprocess.CompletedProcess(command, 0)
        with patch.object(p.shutil, "which", return_value="/usr/bin/gpgv"), \
                patch.object(p.subprocess, "run", side_effect=verify):
            self.assertTrue(self.run_inspect(keyring=keyring, signature=signature)
                            ["operator_inventory_authenticated"])

    def test_identity_via_ancestor_link_and_root_tamper(self):
        (self.root / "etc/os-release").unlink()
        (self.root / "etc").rmdir()
        del self.lock["files"]["etc/os-release"]
        self.add_file("usr/etc/os-release",
                      b"ID=debian\nVERSION_CODENAME=bookworm\n")
        self.add_link("etc", "/usr/etc")
        self.run_inspect()
        (self.root / "usr/etc/os-release").write_bytes(b"tampered")
        with self.assertRaisesRegex(ValueError, "digest mismatch"):
            self.run_inspect()

    def test_bad_link_maps_and_missing_listed_link(self):
        for mapping in ([], {"../link": "etc"}, {"link": ""},
                        {"link": 3}, {"link": "bad\x00target"},
                        {"link": "/etc/os-release"}):
            self.lock["symlinks"] = mapping
            with self.subTest(mapping=mapping), self.assertRaises(ValueError):
                self.run_inspect()

    def test_lock_changed_during_signature_verification(self):
        keyring, signature = self.base / "trusted.gpg", self.base / "lock.sig"
        keyring.write_bytes(b"mock")
        signature.write_bytes(b"mock")
        def verify(command, **kwargs):
            self.lock_path.write_text("{}")
            return subprocess.CompletedProcess(command, 0)
        with patch.object(p.shutil, "which", return_value="/usr/bin/gpgv"), \
                patch.object(p.subprocess, "run", side_effect=verify):
            with self.assertRaisesRegex(ValueError, "lock changed"):
                self.run_inspect(keyring=keyring, signature=signature)

    def test_artifact_links_still_rejected(self):
        (self.artifacts / "alias").symlink_to("kernel.deb")
        with self.assertRaisesRegex(ValueError, "symlink inventory"):
            self.run_inspect()

    def test_path_traversal_and_bad_digest(self):
        for name in ("../escape", "/absolute", "etc//os-release", "etc/./os-release"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                p.relative(name)
        self.lock["files"]["etc/os-release"] = "no"
        with self.assertRaisesRegex(ValueError, "invalid digest"):
            self.run_inspect()

    def test_incomplete_or_foreign_package(self):
        for field in ("name", "version", "architecture", "artifact"):
            original = self.lock["packages"][0].pop(field)
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.run_inspect()
            self.lock["packages"][0][field] = original
        self.lock["packages"][0]["architecture"] = "arm64"
        with self.assertRaisesRegex(ValueError, "architecture"):
            self.run_inspect()

    def test_signature_pair_required(self):
        with self.assertRaisesRegex(ValueError, "required together"):
            self.run_inspect(keyring=self.base / "absent")

    def test_bad_signature_real_gpgv_rejects(self):
        keyring, signature = self.base / "trusted.gpg", self.base / "lock.sig"
        keyring.write_bytes(b"not a keyring")
        signature.write_bytes(b"not a signature")
        if not p.shutil.which("gpgv"):
            self.skipTest("gpgv unavailable")
        with self.assertRaisesRegex(ValueError, "verification failed"):
            self.run_inspect(keyring=keyring, signature=signature)

    def test_mock_signed_inventory_does_not_claim_repository_or_cpu(self):
        keyring, signature = self.base / "trusted.gpg", self.base / "lock.sig"
        keyring.write_bytes(b"mock")
        signature.write_bytes(b"mock")
        with patch.object(p.shutil, "which", return_value="/usr/bin/gpgv"), \
                patch.object(p.subprocess, "run",
                             return_value=subprocess.CompletedProcess([], 0)) as run:
            result = self.run_inspect(keyring=keyring, signature=signature)
        self.assertTrue(result["operator_inventory_authenticated"])
        self.assertFalse(result["debian_repository_provenance_authenticated"])
        self.assertFalse(result["accepted"])
        self.assertEqual(run.call_args.args[0][1:3], ["--keyring", str(keyring)])

    def test_duplicate_json_rejected(self):
        self.lock_path.write_text('{"schema":1,"schema":1}')
        with self.assertRaisesRegex(ValueError, "duplicate JSON"):
            p.inspect(self.root, self.artifacts, self.lock_path, "bookworm")

    def test_cli_partial_nonzero(self):
        self.run_inspect()
        result = subprocess.run(
            [sys.executable, "-B", p.__file__, "--root", str(self.root),
             "--artifacts", str(self.artifacts), "--lock", str(self.lock_path),
             "--suite", "bookworm"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertFalse(json.loads(result.stdout)["accepted"])


if __name__ == "__main__":
    unittest.main()
