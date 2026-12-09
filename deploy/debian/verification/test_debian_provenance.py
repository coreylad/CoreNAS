"""Local temporary signing keys test the mechanism, never Debian archive trust."""
import copy
import datetime as dt
import gzip
import hashlib
import importlib.util
import json
import lzma
from unittest import mock
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

SPEC = importlib.util.spec_from_file_location(
    "debian_provenance", Path(__file__).parents[1] / "installer/debian_provenance.py")
v = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(v)


@unittest.skipUnless(shutil.which("gpg") and shutil.which("gpgv"),
                     "existing gpg and gpgv required; no tools installed")
class ProvenanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary = tempfile.TemporaryDirectory()
        cls.root = Path(cls.temporary.name)
        cls.home = cls.root / "gnupg"
        cls.home.mkdir(mode=0o700)
        cls.gpg("--batch", "--passphrase", "", "--quick-generate-key",
                "Offline fixture only <fixture@example.invalid>", "rsa2048", "sign", "0")
        listing = cls.gpg("--with-colons", "--list-keys").stdout.decode()
        cls.fingerprint = next(line.split(":")[9] for line in listing.splitlines()
                               if line.startswith("fpr:"))
        cls.keyring = cls.root / "trusted.gpg"
        cls.keyring.write_bytes(cls.gpg("--export", cls.fingerprint).stdout)

    @classmethod
    def tearDownClass(cls):
        subprocess.run(["gpgconf", "--homedir", str(cls.home), "--kill", "gpg-agent"],
                       capture_output=True, check=False)
        cls.temporary.cleanup()

    @classmethod
    def gpg(cls, *args):
        return subprocess.run(["gpg", "--homedir", str(cls.home), *args],
                              capture_output=True, check=True, timeout=30)

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=self.root)
        self.addCleanup(self.temp.cleanup)
        self.cache = Path(self.temp.name)
        self.filename = "pool/main/f/fixture/fixture_1_amd64.deb"
        self.payload = b"fixture opaque package bytes: never installed"
        target = self.cache / self.filename
        target.parent.mkdir(parents=True)
        target.write_bytes(self.payload)
        self.packages = ("Package: fixture\nVersion: 1\nArchitecture: amd64\n"
                         f"Filename: {self.filename}\nSize: {len(self.payload)}\n"
                         f"SHA256: {v.digest(self.payload)}\n\n").encode()
        self.m = {
            "schema": 1, "archive": "debian", "cache": str(self.cache), "keyring": str(self.keyring),
            "allowedSigners": [self.fingerprint], "release": "dists/test/InRelease",
            "signature": None, "expectedOrigin": "Debian", "expectedLabel": "Debian",
            "suite": "stable", "codename": "test", "component": "main",
            "architecture": "amd64", "now": "2026-12-09T12:00:00+00:00",
            "maxAgeSeconds": 86400, "futureSkewSeconds": 300,
            "requireValidUntil": True, "index": "main/binary-amd64/Packages.gz",
            "packages": [{"name": "fixture", "version": "1", "architecture": "amd64",
                          "filename": self.filename}]}
        self.sign()

    def sign(self, detached=False, extra="", transform=lambda x: x, weak=False):
        directory = self.cache / "dists/test"
        directory.mkdir(parents=True, exist_ok=True)
        index = directory / self.m["index"]
        index.parent.mkdir(parents=True, exist_ok=True)
        packed = gzip.compress(self.packages, mtime=0)
        index.write_bytes(packed)
        base = self.m["index"][:-3]
        release = ("Origin: Debian\nLabel: Debian\nSuite: stable\nCodename: test\n"
                   "Architectures: amd64 all\nComponents: main\n"
                   "Date: Wed, 09 Dec 2026 00:00:00 +0000\n"
                   "Valid-Until: Thu, 10 Dec 2026 00:00:00 +0000\nSHA256:\n"
                   f" {v.digest(packed)} {len(packed)} {self.m['index']}\n"
                   f" {v.digest(self.packages)} {len(self.packages)} {base}\n" + extra)
        plain = directory / "Release"
        plain.write_text(transform(release))
        options = ["--batch", "--yes", "--pinentry-mode", "loopback",
                   "--passphrase", "", "--digest-algo", "SHA1" if weak else "SHA256"]
        if detached:
            signature = directory / "Release.gpg"
            self.gpg(*options, "--output", str(signature), "--detach-sign", str(plain))
            self.m["release"] = "dists/test/Release"
            self.m["signature"] = "dists/test/Release.gpg"
        else:
            self.gpg(*options, "--output", str(directory / "InRelease"),
                     "--clearsign", str(plain))

    def reject(self):
        with self.assertRaises((v.Invalid, OSError, ValueError)):
            v.verify(self.m)

    def test_inrelease_and_detached(self):
        for detached in (False, True):
            self.sign(detached=detached)
            evidence = v.verify(self.m)
            self.assertTrue(evidence["verified"])
            self.assertFalse(evidence["packaged_root_accepted"])
            self.assertEqual(evidence["signers"], [self.fingerprint])

    def test_cli_and_duplicate_json(self):
        path = self.cache / "manifest.json"
        path.write_text(json.dumps(self.m))
        result = subprocess.run(["python3", str(SPEC.origin), str(path)],
                                capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        path.write_text('{"schema":1,"schema":1}')
        result = subprocess.run(["python3", str(SPEC.origin), str(path)],
                                capture_output=True)
        self.assertNotEqual(result.returncode, 0)

    def test_signature_tamper(self):
        p = self.cache / self.m["release"]
        p.write_bytes(p.read_bytes().replace(b"Origin: Debian", b"Origin: EvilXX"))
        self.reject()

    def test_detached_tamper(self):
        self.sign(detached=True)
        p = self.cache / self.m["release"]
        p.write_bytes(p.read_bytes() + b"Label: Evil\n")
        self.reject()

    def test_untrusted_and_short_fingerprint(self):
        self.m["allowedSigners"] = ["0" * 40]
        self.reject()
        self.m["allowedSigners"] = [self.fingerprint[-16:]]
        self.reject()

    def test_wrong_keyring(self):
        empty = self.cache / "empty.gpg"
        empty.write_bytes(b"")
        self.m["keyring"] = str(empty)
        self.reject()

    def test_weak_signature(self):
        self.sign(weak=True)
        self.reject()

    def test_identity_and_policy(self):
        original = copy.deepcopy(self.m)
        for key, bad in [("expectedOrigin", "Other"), ("expectedLabel", "Other"),
                         ("suite", "testing"), ("codename", "other"),
                         ("component", "contrib"), ("architecture", "arm64"),
                         ("now", "2026-12-11T00:00:00+00:00"),
                         ("now", "2026-12-08T00:00:00+00:00"),
                         ("now", "2026-12-09T00:00:00"),
                         ("maxAgeSeconds", 1)]:
            with self.subTest(key=key, bad=bad):
                self.m = copy.deepcopy(original)
                self.m[key] = bad
                self.reject()

    def test_release_duplicate_and_validity(self):
        for transform in (
            lambda s: s + "Origin: Debian\n",
            lambda s: s.replace("Valid-Until:", "Ignored-Until:"),
            lambda s: s.replace("Thu, 10 Dec 2026", "Tue, 08 Dec 2026"),
            lambda s: s.replace("Architectures: amd64 all", "Architectures: arm64"),
            lambda s: s.replace("Components: main", "Components: contrib"),
            lambda s: s.replace("Date: Wed, 09 Dec 2026 00:00:00 +0000", "Date: garbage"),
        ):
            self.sign(transform=transform)
            self.reject()

    def test_index_tamper(self):
        index = self.cache / "dists/test" / self.m["index"]
        index.write_bytes(index.read_bytes() + b"x")
        self.reject()

    def test_uncompressed_hash_and_duplicate_path(self):
        self.sign(transform=lambda s: s.replace(v.digest(self.packages), "0" * 64))
        self.reject()
        self.sign(extra=f" {'0'*64} 1 {self.m['index']}\n")
        self.reject()

    def test_deb_tamper(self):
        (self.cache / self.filename).write_bytes(b"X" * len(self.payload))
        self.reject()

    def test_package_metadata(self):
        original = copy.deepcopy(self.m)
        for key, value in [("name", "other"), ("version", "2"),
                           ("architecture", "all"), ("filename", "pool/main/other.deb")]:
            self.m = copy.deepcopy(original)
            self.m["packages"][0][key] = value
            self.reject()

    def test_duplicate_records_fields_escape_and_hash(self):
        original = self.packages
        for bad in (original + original,
                    original.replace(b"Version: 1", b"Version: 1\nVersion: 2"),
                    original.replace(self.filename.encode(), b"../outside.deb"),
                    original.replace(self.filename.encode(), b"pool/main/../outside.deb"),
                    original.replace(b"SHA256: ", b"SHA256: bad"),
                    original.replace(f"Size: {len(self.payload)}".encode(), b"Size: 999"),
                    original.replace(b"Architecture: amd64", b"Architecture: arm64")):
            self.packages = bad
            self.sign()
            self.reject()

    def test_symlink_leaf_and_ancestor(self):
        target = self.cache / self.filename
        backup = self.cache / "actual"
        target.rename(backup)
        target.symlink_to(backup)
        self.reject()
        target.unlink()
        target.write_bytes(self.payload)
        pool = self.cache / "pool"
        moved = self.cache / "real-pool"
        pool.rename(moved)
        pool.symlink_to(moved, target_is_directory=True)
        self.reject()

    def test_security_archive_and_cross_suite_rejection(self):
        old_filename = self.filename
        self.filename = old_filename.replace("pool/main/", "pool/updates/main/")
        target = self.cache / self.filename
        target.parent.mkdir(parents=True)
        target.write_bytes(self.payload)
        self.packages = self.packages.replace(old_filename.encode(), self.filename.encode())
        self.m.update(archive="debian-security", expectedLabel="Debian-Security",
                      suite="stable-security", codename="test-security")
        self.m["packages"][0]["filename"] = self.filename
        transform = lambda s: s.replace("Label: Debian", "Label: Debian-Security").replace(
            "Suite: stable", "Suite: stable-security").replace(
            "Codename: test", "Codename: test-security").replace(
            "Components: main", "Components: updates/main")
        self.sign(transform=transform)
        self.assertTrue(v.verify(self.m)["verified"])
        original = copy.deepcopy(self.m)
        for changes in ({"archive": "debian"}, {"suite": "stable"},
                        {"codename": "test"}, {"suite": "testing-security"},
                        {"expectedLabel": "Debian"}, {"component": "contrib"}):
            self.m = copy.deepcopy(original)
            self.m.update(changes)
            self.reject()
        self.m = copy.deepcopy(original)
        self.packages = self.packages.replace(self.filename.encode(), old_filename.encode())
        self.sign(transform=transform)
        self.reject()

    def test_regular_archive_rejects_security_pool(self):
        self.packages = self.packages.replace(b"pool/main/", b"pool/updates/main/")
        self.sign()
        self.reject()

    def test_plain_and_xz_indexes(self):
        for suffix in ("", ".xz"):
            directory = self.cache / "dists/test"
            base = "main/binary-amd64/Packages"
            self.m["index"] = base + suffix
            data = self.packages if not suffix else lzma.compress(self.packages)
            (directory / self.m["index"]).write_bytes(data)
            release = (directory / "Release").read_text().split("SHA256:")[0]
            release += f"SHA256:\n {v.digest(self.packages)} {len(self.packages)} {base}\n"
            if suffix:
                release += f" {v.digest(data)} {len(data)} {base + suffix}\n"
            (directory / "Release").write_text(release)
            self.gpg("--batch", "--yes", "--digest-algo", "SHA256", "--output",
                     str(directory / "InRelease"), "--clearsign", str(directory / "Release"))
            self.assertTrue(v.verify(self.m)["verified"])

    def test_authenticated_index_size_and_package_size(self):
        self.sign(transform=lambda s: s.replace(
            f"{len(gzip.compress(self.packages, mtime=0))} {self.m['index']}",
            f"999 {self.m['index']}"))
        self.reject()
        self.packages = self.packages.replace(
            f"Size: {len(self.payload)}".encode(), b"Size: 999")
        self.sign()
        self.reject()

    def test_goodsig_alone_and_nonzero_never_accepted(self):
        for status, code in ((b"[GNUPG:] GOODSIG 1234 fixture\n", 0),
                             (f"[GNUPG:] VALIDSIG {self.fingerprint} 2026-12-09 "
                              "1 0 4 0 1 8 01\n".encode(), 1)):
            with mock.patch.object(v.subprocess, "run",
                                   return_value=subprocess.CompletedProcess(
                                       [], code, status, b"")):
                self.reject()

    def test_optional_valid_until_explicit_policy(self):
        self.sign(transform=lambda s: s.replace("Valid-Until:", "Ignored-Until:"))
        self.m["requireValidUntil"] = False
        self.assertTrue(v.verify(self.m)["verified"])
        self.m["now"] = "2026-12-12T00:00:00+00:00"
        self.reject()

    def test_ambiguous_request_path_and_schema(self):
        original = copy.deepcopy(self.m)
        for bad in ("../Release", "/etc/passwd", "dists//test/InRelease",
                    "dists/./test/InRelease", "dists/test/../InRelease"):
            self.m = copy.deepcopy(original)
            self.m["release"] = bad
            self.reject()
        self.m = copy.deepcopy(original)
        self.m["extra"] = True
        self.reject()


if __name__ == "__main__":
    unittest.main()
