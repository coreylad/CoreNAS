# CoreNAS image scaffold

This directory is a **non-destructive build scaffold**, not a production NAS
installer. It currently validates the first target contract and documents the inputs
needed for a future deterministic build. It does not partition disks, create pools, install
TrueNAS, or ship a gateway backend.

## Architecture

The recommended first appliance is stock TrueNAS Community Edition plus the
CoreNAS gateway and web assets. TrueNAS remains responsible for storage and
recovery. See [the installer architecture decision](../../docs/decisions/0002-installer-architecture.md).

The eventual image build will need a pinned TrueNAS installer/base artifact
provided through an explicitly reviewed release process. The repository does
not redistribute that artifact and does not silently download one.

## Safe local checks

From the repository root:

```bash
deploy/image/build.sh --check
```

This verifies the host is x86_64 and that the required image-build inputs are
described. It does not inspect or modify block devices.

## Build status

An ISO is not produced yet. A real bootable ISO requires a pinned TrueNAS base
artifact and an approved image assembly toolchain (`xorriso`/equivalent plus
the upstream boot payload). The current host lacks `xorriso`, and the CoreNAS
gateway is still a placeholder, so a production installer would be misleading.

When implemented, the build must be reproducible and emit:

- the upstream base version and CoreNAS revision;
- a file manifest and SHA-256 checksums;
- UEFI x86_64 boot metadata; and
- an explicit statement that no target disk was accessed.
