"""Optional, unactivated staged-input validator; NOT release acceptance.

Lock schema 1: distro=debian, suite, architecture=amd64,
files={root-relative path: sha256}, artifacts={artifact-relative path: sha256},
packages=[{name, version, architecture, artifact}], kernel/runtime artifact paths.
Regular files use physical root-relative names, without hashing aliases.
Optional symlinks={path: literal target} must inventory every root link.
Absolute link targets mean the target root, never the host. Artifact links
remain unsupported. An authenticated operator inventory is NOT
authenticated Debian repository provenance or proof of package installation.
Inputs must be operator-owned, quiescent snapshots: this offline inspector is not
safe against concurrent malicious filesystem mutation (TOCTOU). Captured-name
resolution prevents host link traversal only for quiescent inputs; path-based
walking, hashing and identity reads are not race-hardened. It never activates inputs.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import subprocess

CPU_CONTRACT = {
    "baseline": "conservative x86-64-v1; AVX/AVX2/FMA disabled",
    "required_execution": [
        "retain hypervisor command, CPU model and guest CPUID proving AVX/AVX2/FMA absent",
        "boot exact digest-bound kernel/root; install and reboot",
        "exercise exact runtime running gateway and browser/API workload, not --version",
        "retain serial, exit status, HTTP/browser results; reject SIGILL/runtime failures",
    ],
    "acceptance": "independent actual masked execution review required; fixtures are not proof",
}


def fail(message):
    raise ValueError(message)


def unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            fail("duplicate JSON key: " + key)
        result[key] = value
    return result


def plain_file(path):
    path = Path(path)
    for part in (*reversed(path.parents), path):
        if part.is_symlink():
            fail("symlink input")
    if not stat.S_ISREG(path.stat().st_mode):
        fail("not a regular file")
    return path


def digest(path):
    with plain_file(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def relative(name):
    if (not isinstance(name, str) or not name
            or PurePosixPath(name).is_absolute()
            or any(p in ("", ".", "..") for p in name.split("/"))):
        fail("unsafe relative path")
    return name


def resolve_entry(name, entries, links):
    """Resolve captured names only, never following host symlinks."""
    relative(name)
    pending, resolved, visited = name.split("/"), [], set()
    while pending:
        component = pending.pop(0)
        if component in ("", "."):
            continue
        if component == "..":
            if not resolved:
                fail("symlink traversal outside target root")
            resolved.pop()
            continue
        candidate = "/".join(resolved + [component])
        kind = entries.get(candidate)
        if kind is None:
            fail("dangling inventory path: " + candidate)
        if kind == "link":
            state = (candidate, tuple(pending))
            if state in visited or len(visited) >= 256:
                fail("symlink cycle or excessive chain")
            visited.add(state)
            target = links[candidate]
            if target.startswith("/"):
                resolved = []
            pending = target.split("/") + pending
        else:
            if pending and kind != "directory":
                fail("non-directory ancestor")
            resolved.append(component)
    return "/".join(resolved)


def inventory(base, expected, links=None):
    base = Path(base).absolute()
    if (any(p.is_symlink() for p in (*reversed(base.parents), base))
            or not base.is_dir()):
        fail("unsafe inventory directory")
    if not isinstance(expected, dict) or not expected:
        fail("missing inventory")
    if links is None:
        links = {}
    if not isinstance(links, dict):
        fail("invalid symlink inventory")
    for name, target in links.items():
        relative(name)
        if not isinstance(target, str) or not target or "\x00" in target:
            fail("invalid symlink target")
    actual, actual_links, entries = set(), {}, {}

    def walk_error(error):
        raise error

    for parent, directories, files in os.walk(
            base, followlinks=False, onerror=walk_error):
        for name in directories + files:
            path = Path(parent) / name
            key = path.relative_to(base).as_posix()
            relative(key)
            mode = path.lstat().st_mode
            if stat.S_ISLNK(mode):
                entries[key] = "link"
                actual_links[key] = os.readlink(path)
            elif stat.S_ISREG(mode):
                entries[key] = "file"
                actual.add(key)
            elif stat.S_ISDIR(mode):
                entries[key] = "directory"
            else:
                fail("special inventory entry")
    if actual_links != links:
        fail("symlink inventory missing, extra or retargeted entry")
    for name, value in expected.items():
        relative(name)
        if not isinstance(value, str) or not re.fullmatch("[0-9a-f]{64}", value):
            fail("invalid digest")
    if actual != set(expected):
        fail("inventory missing or extra files")
    for name in links:
        resolve_entry(name, entries, links)
    for name, value in expected.items():
        if digest(base / name) != value:
            fail("digest mismatch: " + name)

    return entries, links


def inspect(root, artifacts, lock_path, suite, keyring=None, signature=None):
    if not isinstance(suite, str) or not suite.strip():
        fail("operator suite required")
    lock_path = plain_file(Path(lock_path).absolute())
    raw = lock_path.read_bytes()
    lock = json.loads(raw, object_pairs_hook=unique_pairs)
    if not isinstance(lock, dict):
        fail("lock must be an object")
    if (lock.get("schema") != 1 or lock.get("distro") != "debian"
            or lock.get("architecture") != "amd64" or lock.get("suite") != suite):
        fail("foreign or incomplete lock identity")
    authenticated = False
    if keyring is not None or signature is not None:
        if keyring is None or signature is None:
            fail("signature and operator-trusted keyring required together")
        keyring = plain_file(Path(keyring).absolute())
        signature = plain_file(Path(signature).absolute())
        gpgv = shutil.which("gpgv")
        if not gpgv:
            fail("existing gpgv required; no installation attempted")
        result = subprocess.run(
            [gpgv, "--keyring", str(keyring), str(signature), str(lock_path)],
            capture_output=True, timeout=30, check=False)
        if result.returncode:
            fail("signed inventory verification failed")
        if lock_path.read_bytes() != raw:
            fail("lock changed during signature verification")
        authenticated = True
    entries, links = inventory(root, lock.get("files"), lock.get("symlinks", {}))
    inventory(artifacts, lock.get("artifacts"))
    identity = {}
    identity_path = resolve_entry("etc/os-release", entries, links)
    if entries.get(identity_path) != "file" or identity_path not in lock["files"]:
        fail("root identity must resolve to an inventoried regular file")
    for line in plain_file(Path(root) / identity_path).read_text().splitlines():
        if line.startswith(("ID=", "VERSION_CODENAME=")):
            key, value = line.split("=", 1)
            if key in identity:
                fail("duplicate root identity")
            identity[key] = value.strip('"')
    if identity != {"ID": "debian", "VERSION_CODENAME": suite}:
        fail("foreign or incomplete root identity")
    packages = lock.get("packages")
    if not isinstance(packages, list) or not packages:
        fail("missing package metadata")
    seen = set()
    for package in packages:
        if not isinstance(package, dict):
            fail("invalid package metadata")
        for field in ("name", "version", "architecture", "artifact"):
            if not isinstance(package.get(field), str) or not package[field].strip():
                fail("incomplete package metadata")
        if package["architecture"] not in ("amd64", "all"):
            fail("foreign package architecture")
        if package["name"] in seen:
            fail("duplicate package identity")
        seen.add(package["name"])
        if relative(package["artifact"]) not in lock["artifacts"]:
            fail("missing package artifact")
    for role in ("kernel", "runtime"):
        if relative(lock.get(role)) not in lock["artifacts"]:
            fail("missing " + role + " artifact")
    return {
        "status": "partial", "accepted": False, "content_validated": True,
        "operator_inventory_authenticated": authenticated,
        "debian_repository_provenance_authenticated": False,
        "package_to_root_derivation_verified": False,
        "cpu_execution_verified": False, "cpu_contract": CPU_CONTRACT,
        "blockers": ["Debian signed Release -> Packages -> deb chain not implemented",
                     "inventory/dpkg records do not prove package-to-root derivation",
                     "actual digest-bound masked noAVX execution evidence/review required"],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("root", "artifacts", "lock", "suite"):
        parser.add_argument("--" + name, required=True)
    parser.add_argument("--keyring")
    parser.add_argument("--signature")
    args = parser.parse_args()
    try:
        result = inspect(args.root, args.artifacts, args.lock, args.suite,
                         args.keyring, args.signature)
    except (ValueError, OSError, TypeError, subprocess.SubprocessError) as error:
        print(json.dumps({"status": "rejected", "accepted": False, "error": str(error)}))
        return 1
    print(json.dumps(result, indent=2))
    return 2  # Partial must not become release acceptance.


if __name__ == "__main__":
    raise SystemExit(main())
