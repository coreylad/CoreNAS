# CoreNAS image scaffold

This directory is a **non-destructive build scaffold**, not a production NAS
installer. It currently validates the first target contract and documents the inputs
needed for a future deterministic build. It does not partition disks, create pools, install
TrueNAS, or ship a gateway backend.

## Architecture

The recommended first appliance is stock TrueNAS Community Edition plus the
CoreNAS gateway and web assets. TrueNAS remains responsible for storage and
recovery. See [the installer architecture decision](../../docs/decisions/0002-installer-architecture.md).

The public `truenas/scale-build` repository is no longer maintained as a
current builder, so do not clone it as the image build system. The eventual
image build needs a pinned official TrueNAS Community Edition ISO as an
external base artifact, recorded with its version, HTTPS URL, SHA-256, and
verified detached PGP signature. The repository does not redistribute that
artifact, silently download it, or auto-import release keys. TrueNAS branding
and licensing remain upstream boundaries; CoreNAS is separately versioned.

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
