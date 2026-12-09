#!/usr/bin/env python3
"""Offline, fail-closed Debian repository provenance; never installs or extracts.

CLI: python3 debian_provenance.py MANIFEST.json
Schema version 1 (all keys required; unknown/duplicate keys rejected):
{
 "schema": 1, "archive": "debian", "cache": "/absolute/cache", "keyring": "/operator/trusted.gpg",
 "allowedSigners": ["FULL_40_OR_64_HEX_SIGNING_KEY_FINGERPRINT"],
 "release": "dists/bookworm/InRelease", "signature": null,
 "expectedOrigin": "Debian", "expectedLabel": "Debian",
 "suite": "oldstable", "codename": "bookworm", "component": "main",
 "architecture": "amd64", "now": "2026-01-01T00:00:00+00:00",
 "maxAgeSeconds": 604800, "futureSkewSeconds": 300,
 "requireValidUntil": true,
 "index": "main/binary-amd64/Packages.xz",
 "packages": [{"name": "example", "version": "1.0", "architecture": "amd64",
               "filename": "pool/main/e/example/example_1.0_amd64.deb"}]
}
release/signature are cache-relative; index is Release-relative and loaded
beside Release. Package Filename is cache-relative. signature=null selects
InRelease, otherwise supply detached signature + plain Release. Only gzip,
xz and plain Packages are supported. Compressed indexes require BOTH the
compressed and uncompressed SHA256/size entries in Release. No network.
archive is "debian" (Label Debian, pool/<component>/) or "debian-security"
(Label Debian-Security, suite AND codename ending -security,
pool/updates/<component>/; Release Components uses updates/<component>
while the index path remains <component>/binary-amd64/Packages). Both require Origin Debian; security identities
cannot be used with the regular archive selector.
The operator provisions trust independently; fixtures do not establish Debian
trust. allowedSigners pins the VALIDSIG signing fingerprint (not primary key
fallback). Metadata identity is bound via authenticated Packages; .deb bytes
are hashed, not unpacked or internally interpreted. Output is evidence only,
not packaged-root acceptance, dependency closure, builder input or CPU proof.
"""
import argparse
import datetime as dt
import email.utils
import gzip
import hashlib
import json
import lzma
import os
from pathlib import Path, PurePosixPath
import re
import stat
import subprocess
import tempfile

MAX_META = 64 * 1024 * 1024
MAX_RELEASE = 4 * 1024 * 1024
MAX_DEB = 2 * 1024 * 1024 * 1024


class Invalid(ValueError):
    pass


def need(ok, message):
    if not ok:
        raise Invalid(message)


def unique(pairs):
    out = {}
    for key, value in pairs:
        need(key not in out, "duplicate JSON key")
        out[key] = value
    return out


def keys(obj, expected):
    need(type(obj) is dict and set(obj) == set(expected.split()), "invalid object schema")


def relative(value):
    need(isinstance(value, str) and value and not any(c.isspace() for c in value),
         "invalid relative path")
    p = PurePosixPath(value)
    need(not p.is_absolute() and str(p) == value and
         all(x not in (".", "..") for x in p.parts) and
         "\\" not in value and "\x00" not in value, "ambiguous/escaping path")
    return value


def safe_read(path, limit):
    """Walk every ancestor with dirfd/O_NOFOLLOW, including absolute paths."""
    path = Path(path)
    need(path.is_absolute() and ".." not in path.parts, "absolute canonical path required")
    fd = os.open("/", os.O_RDONLY | os.O_DIRECTORY)
    try:
        for part in path.parts[1:-1]:
            nxt = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
            os.close(fd)
            fd = nxt
        leaf = os.open(path.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=fd)
        with os.fdopen(leaf, "rb") as stream:
            info = os.fstat(stream.fileno())
            need(stat.S_ISREG(info.st_mode) and info.st_size <= limit, "file type/size limit")
            data = stream.read(limit + 1)
            need(len(data) <= limit and len(data) == info.st_size, "file size changed/limit")
            return data
    finally:
        os.close(fd)


def fields(text):
    """Strict Debian control parser: duplicate fields and orphan continuations fail."""
    out = {}
    current = None
    for line in text.splitlines():
        need(line != "", "unexpected empty field line")
        if line.startswith((" ", "\t")):
            need(current is not None, "orphan continuation")
            out[current] += "\n" + line[1:]
        else:
            match = re.fullmatch(r"([A-Za-z0-9][A-Za-z0-9-]*):[ \t]*(.*)", line)
            need(match is not None, "malformed control field")
            current = match[1].lower()
            need(current not in out, "duplicate control field")
            out[current] = match[2]
    return out


def digest(data):
    return hashlib.sha256(data).hexdigest()


def number(value):
    need(isinstance(value, str) and re.fullmatch(r"0|[1-9][0-9]*", value) is not None,
         "invalid size")
    return int(value)


def hash_value(value):
    need(isinstance(value, str) and re.fullmatch(r"[a-fA-F0-9]{64}", value) is not None,
         "invalid SHA256")
    return value.lower()


def bound(data, size, sha):
    need(len(data) == size and digest(data) == sha, "SHA256/size mismatch")


def date(value):
    try:
        parsed = email.utils.parsedate_to_datetime(value)
        need(parsed.tzinfo is not None, "timezone required")
        return parsed
    except (TypeError, ValueError, OverflowError) as exc:
        raise Invalid("invalid Release date") from exc


def authenticate(release, signature, keyring, allowed):
    # Copy already safely read bytes into a private directory: gpgv never opens
    # caller-controlled paths, defaults or a mutable keyring during validation.
    with tempfile.TemporaryDirectory(prefix="debian-provenance-") as directory:
        root = Path(directory)
        (root / "trusted.gpg").write_bytes(keyring)
        (root / "release").write_bytes(release)
        command = ["gpgv", "--homedir", directory, "--keyring", str(root / "trusted.gpg"),
                   "--status-fd", "1", "--output", str(root / "authenticated")]
        if signature is None:
            command += [str(root / "release")]
        else:
            (root / "signature").write_bytes(signature)
            command += [str(root / "signature"), str(root / "release")]
        result = subprocess.run(command, capture_output=True, timeout=30, check=False,
                                env={"PATH": os.defpath, "LC_ALL": "C"})
        need(result.returncode == 0, "gpgv authentication failed")
        signers = []
        bad = {"BADSIG", "ERRSIG", "EXPSIG", "EXPKEYSIG", "REVKEYSIG",
               "KEYEXPIRED", "SIGEXPIRED", "FAILURE", "NODATA"}
        for line in result.stdout.decode("utf-8", "strict").splitlines():
            need(line.startswith("[GNUPG:] "), "malformed gpgv status")
            parts = line[9:].split()
            need(parts and parts[0] not in bad, "invalid signature status")
            if parts[0] == "VALIDSIG":
                need(len(parts) in (10, 11), "malformed VALIDSIG")
                fingerprint = parts[1].upper()
                need(re.fullmatch(r"(?:[A-F0-9]{40}|[A-F0-9]{64})", fingerprint)
                     is not None and fingerprint in allowed, "signer not allowed")
                # GnuPG hash IDs SHA256/384/512/224 only; reject SHA1/MD5.
                need(parts[8] in ("8", "9", "10", "11") and parts[9] in ("00", "01"),
                     "weak hash or non-document signature")
                signers.append(fingerprint)
        need(signers, "no allowed VALIDSIG")
        if signature is None:
            return (root / "authenticated").read_bytes(), signers
        return release, signers


def verify(manifest):
    keys(manifest, "schema archive cache keyring allowedSigners release signature expectedOrigin "
         "expectedLabel suite codename component architecture now maxAgeSeconds "
         "futureSkewSeconds requireValidUntil index packages")
    m = manifest
    need(type(m["schema"]) is int and m["schema"] == 1, "unsupported schema")
    cache = Path(m["cache"])
    need(cache.is_absolute() and ".." not in cache.parts, "absolute cache required")
    allowed = m["allowedSigners"]
    need(type(allowed) is list and allowed and all(isinstance(x, str) and
         re.fullmatch(r"(?:[A-Fa-f0-9]{40}|[A-Fa-f0-9]{64})", x) for x in allowed),
         "full signing fingerprints required")
    need(len(set(x.upper() for x in allowed)) == len(allowed), "duplicate signer")
    for key in ("expectedOrigin", "expectedLabel", "suite", "codename", "component"):
        need(isinstance(m[key], str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9.+_-]*", m[key]),
             "invalid expected identity")
    need(m["archive"] in ("debian", "debian-security"), "unsupported archive")
    security = m["archive"] == "debian-security"
    need(m["expectedOrigin"] == "Debian" and
         m["expectedLabel"] == ("Debian-Security" if security else "Debian"),
         "archive Origin/Label mismatch")
    need(all(m[key].endswith("-security") == security for key in ("suite", "codename")),
         "suite/codename outside selected archive")
    pool_prefix = "pool/" + ("updates/" if security else "") + m["component"] + "/"
    need(m["architecture"] == "amd64", "only amd64 supported")
    for key in ("maxAgeSeconds", "futureSkewSeconds"):
        need(type(m[key]) is int and 0 <= m[key] <= 366 * 86400, "invalid freshness policy")
    need(m["maxAgeSeconds"] > 0 and type(m["requireValidUntil"]) is bool,
         "explicit freshness policy required")
    now = dt.datetime.fromisoformat(m["now"])
    need(now.tzinfo is not None, "explicit timezone required")
    release_path = cache / relative(m["release"])
    release = safe_read(release_path, MAX_RELEASE)
    signature = None if m["signature"] is None else safe_read(
        cache / relative(m["signature"]), MAX_RELEASE)
    plain, signers = authenticate(release, signature, safe_read(Path(m["keyring"]), MAX_RELEASE),
                                  {x.upper() for x in allowed})
    need(len(plain) <= MAX_RELEASE, "Release too large")
    r = fields(plain.decode("utf-8", "strict").strip("\n"))
    for field, expectation in (("origin", "expectedOrigin"), ("label", "expectedLabel"),
                               ("suite", "suite"), ("codename", "codename")):
        need(r.get(field) == m[expectation], "Release identity mismatch: " + field)
    for field, wanted in (("architectures", "amd64"), ("components", ("updates/" if security else "") + m["component"])):
        words = r.get(field, "").split()
        need(len(words) == len(set(words)) and wanted in words, "Release scope mismatch")
    issued = date(r.get("date"))
    need(-m["futureSkewSeconds"] <= (now - issued).total_seconds() <= m["maxAgeSeconds"],
         "Release stale or future")
    need(not m["requireValidUntil"] or "valid-until" in r, "Valid-Until required")
    if "valid-until" in r:
        expires = date(r["valid-until"])
        need(expires >= issued and now <= expires, "Release expired/invalid validity")
    sums = {}
    for line in r.get("sha256", "").splitlines():
        if not line:
            continue
        parts = line.split()
        need(len(parts) == 3, "malformed Release SHA256")
        sha, size, name = parts
        relative(name)
        need(name not in sums, "duplicate Release path")
        sums[name] = (number(size), hash_value(sha))
    index = relative(m["index"])
    base = m["component"] + "/binary-amd64/Packages"
    need(index in (base, base + ".gz", base + ".xz"), "index outside expected scope")
    need(index in sums and base in sums, "index SHA256 binding missing")
    packed = safe_read(release_path.parent / index, MAX_META)
    bound(packed, *sums[index])
    if index == base:
        unpacked = packed
    else:
        import io
        stream = (gzip.GzipFile(fileobj=io.BytesIO(packed), mode="rb")
                  if index.endswith(".gz") else lzma.LZMAFile(io.BytesIO(packed), "rb"))
        with stream:
            unpacked = stream.read(MAX_META + 1)
        need(len(unpacked) <= MAX_META, "decompressed index limit")
    bound(unpacked, *sums[base])
    records = {}
    filenames = set()
    text = unpacked.decode("utf-8", "strict")
    need("\r" not in text, "noncanonical Packages newlines")
    for stanza in text.strip("\n").split("\n\n"):
        p = fields(stanza)
        need(all(k in p for k in ("package", "version", "architecture", "filename", "size", "sha256")),
             "missing package binding")
        need(re.fullmatch(r"[a-z0-9][a-z0-9+.-]*", p["package"]) is not None and
             re.fullmatch(r"[A-Za-z0-9.+:~_-]+", p["version"]) is not None,
             "invalid package identity")
        need(p["architecture"] in ("amd64", "all"), "unexpected Packages architecture")
        name = relative(p["filename"])
        need(name.startswith(pool_prefix) and name.endswith(".deb"),
             "package outside component")
        identity = (p["package"], p["version"], p["architecture"])
        need(identity not in records and name not in filenames, "ambiguous package record")
        p["size"] = number(p["size"])
        p["sha256"] = hash_value(p["sha256"])
        records[identity] = p
        filenames.add(name)
    need(type(m["packages"]) is list and m["packages"], "packages required")
    evidence = []
    selected = set()
    for request in m["packages"]:
        keys(request, "name version architecture filename")
        need(all(isinstance(x, str) for x in request.values()), "invalid package request")
        identity = (request["name"], request["version"], request["architecture"])
        need(identity not in selected and identity in records, "missing/duplicate selected package")
        selected.add(identity)
        p = records[identity]
        need(request["filename"] == p["filename"], "Filename mismatch")
        data = safe_read(cache / p["filename"], MAX_DEB)
        bound(data, p["size"], p["sha256"])
        evidence.append(dict(request, size=p["size"], sha256=p["sha256"]))
    return {"schema": 1, "verified": True, "signers": signers,
            "releaseSha256": digest(plain), "packages": evidence,
            "packaged_root_accepted": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("manifest", help="bounded schema-1 JSON manifest")
    args = parser.parse_args()
    try:
        manifest = json.loads(safe_read(Path(os.path.abspath(args.manifest)), MAX_RELEASE),
                              object_pairs_hook=unique)
        print(json.dumps(verify(manifest), sort_keys=True))
    except (Invalid, OSError, ValueError, TypeError, KeyError, EOFError,
            lzma.LZMAError, subprocess.SubprocessError) as exc:
        parser.exit(1, "provenance rejected: " + str(exc) + "\n")


if __name__ == "__main__":
    main()
