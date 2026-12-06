# CoreNAS image scaffold

This directory is a **non-destructive build scaffold**, not a production NAS
installer. It currently validates the first target contract and documents the inputs
needed for a future deterministic build. It does not partition disks, create pools, install
TrueNAS, or ship a gateway backend.

## Architecture

The primary product direction is a maintained TrueNAS-derived CoreNAS fork;
the Debian live scaffold is the safe fallback/prototype while that baseline is
reconstructed. See [the fork baseline decision](../../docs/decisions/0005-truenas-derived-fork-baseline.md).

The public `truenas/scale-build` repository is no longer maintained as a
current builder, so do not clone it as the image build system. The eventual
image build needs a pinned official TrueNAS Community Edition ISO as an
external base artifact, recorded with its version, HTTPS URL, SHA-256, and
verified detached PGP signature. The repository does not redistribute that
artifact, silently download it, or auto-import release keys. TrueNAS branding
and licensing remain upstream boundaries; CoreNAS is separately versioned.

The currently pinned base candidate is TrueNAS SCALE Community Edition
**25.10.8** (the supplied ISO is approximately 2.3 GB and is intentionally not
stored here):

- ISO: [`TrueNAS-SCALE-25.10.8.iso`](https://download.sys.truenas.net/TrueNAS-SCALE-Goldeye/25.10.8/TrueNAS-SCALE-25.10.8.iso)
- SHA-256: `af5c8cea73d6258429aa0cad4b1a30732bd85db36b1ce9ce14a55be8f419d7bc`
- Detached signature: [`TrueNAS-SCALE-25.10.8.iso.gpg`](https://download.sys.truenas.net/TrueNAS-SCALE-Goldeye/25.10.8/TrueNAS-SCALE-25.10.8.iso.gpg)

The operator must supply and verify the corresponding release keyring through
`TRUENAS_PGP_KEYRING`; the repository does not guess or fetch it.

For an explicit, non-destructive fetch and verification, copy
`truenas-base.env.example` to a private file and use
`fetch-truenas-base.sh` with the values from the official download page. The
helper refuses to overwrite an existing output, requires an operator-supplied
PGP keyring, and never touches block devices. It is not part of the default ISO
build path.

## Safe local checks

From the repository root:

```bash
deploy/image/build.sh --check
```

This verifies the host is x86_64 and that the required image-build inputs are
described. It does not inspect or modify block devices.

## Build status

An ISO is not produced yet. A real bootable ISO requires a verified pinned
TrueNAS base artifact and an approved image assembly toolchain
(`xorriso`/equivalent plus the upstream boot payload). The current host lacks `xorriso`, and the CoreNAS
gateway is still a placeholder, so a production installer would be misleading.

When implemented, the build must be reproducible and emit:

- the upstream base version and CoreNAS revision;
- a file manifest and SHA-256 checksums;
- UEFI x86_64 boot metadata; and
- an explicit statement that no target disk was accessed.
