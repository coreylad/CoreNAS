# Debian CoreNAS validation image and installer path

This is the active product path for the **Debian-native CoreNAS appliance**.
The current ISO is a safe validation/demo artifact, not a feature-complete
installer or storage release. The product target remains a feature-complete
pre-alpha NAS for low-end hardware; inventory-only behavior is temporary proof,
not the endpoint.

## What exists

- Explicit `build.sh --check`, `--stage`, and `--build` entrypoints.
- A bootable UEFI x86_64 inventory/demo ISO path used for UI, boot, networking,
  and read-only hardware discovery validation.
- Read-only discovery using `uname`, `/proc`, `lsblk`, and `ip`.
- A real local CoreNAS gateway that can serve the built UI and read-only API,
  with auth/session foundation and fail-closed OpenZFS status inspection.
- Manifest and SHA-256 output for workflow artifacts.

The image does not yet contain a production installer, storage writer,
OpenZFS/ZFS mutation path, SMB/NFS service, or recovery implementation.

## Commands

From the repository root:

```bash
deploy/debian/build.sh --check
npm --prefix apps/web run build
npm --prefix services/gateway test
npm --prefix services/gateway run test:harness
deploy/debian/build.sh --stage
```

`--stage` writes only to ignored `deploy/debian/build/stage/`, requires a
current web build, and emits a manifest. It never inspects or modifies a target
block device.

The explicit ISO build writes only under ignored
`deploy/debian/build/`. It uses a small UEFI x86_64 demo boot path and
publishes through the GitHub pre-alpha workflow; it does not install packages
on the host or touch a target disk. Required host tools are checked before
image work. The workflow uploads ISO, manifest, and checksum files to a GitHub
release rather than committing binaries.

The current image boots a read-only demo, attempts DHCP on non-loopback
interfaces, and exposes captured inventory. It is not the official product,
does not create a pool, and must not be used with irreplaceable data.

## Gateway integration

The gateway is developed and tested separately under
[services/gateway](../../services/gateway/README.md). It serves the built UI on
loopback, exposes capability reporting, sessions, inventory, audit/jobs, and
read-only OpenZFS status. The ISO and gateway are not yet a complete installed
appliance; integration into a supervised Debian installation is a roadmap gate.

## Future installation boundary

Before any target disk write, CoreNAS must:

1. show stable disk identity, model, serial, size, transport, and health;
2. warn that installation can destroy existing data and require verified backup
   acknowledgement;
3. require explicit target-disk selection and a second destructive confirmation;
4. create an auditable plan before partitioning or formatting; and
5. provide recovery/configuration export and rollback documentation.

No current command crosses this boundary. The demo ISO is deliberately
inventory-only.

## Release policy

All published artifacts remain pre-alpha until Corey explicitly authorizes a v1
release. The GitHub workflow accepts only `0.x.y-pre-alpha.n` versions, marks
the release pre-release, and refuses stable/v1 version strings. ISO binaries
are workflow artifacts, not tracked repository files.

## TrueNAS boundary

TrueNAS SCALE/CORE and historical builders are optional research,
compatibility, and migration inputs only. They are not required to build,
install, or operate Debian CoreNAS. CoreNAS is a source-independent Debian
project, not a TrueNAS product and not a redistribution of TrueNAS artifacts.

## Storage milestones

CoreNAS will own storage in stages: inventory and read-only state, then
OpenZFS/ZFS, SMB/NFS, disk lifecycle, updates, rollback, and recovery. A TrueNAS
adapter may help compatibility or migration testing, but it is never a hard
dependency.
