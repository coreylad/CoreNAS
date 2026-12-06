# Debian CoreNAS installer scaffold

This is the primary product path: a **safe live/demo scaffold** for the future
all-in-one Debian CoreNAS appliance. It is not yet a production installer or
storage backend.

## What exists

- Reproducible build.sh entrypoint with CI-friendly --check, --stage, and
  explicit --build modes.
- A small bootable UEFI x86_64 inventory-only demo ISO for testing the UI,
  boot path, networking, and read-only hardware discovery.
- Read-only first-boot hardware discovery using `uname`, `/proc`, `lsblk`,
  and `ip`; it never partitions, formats, wipes, imports, or creates pools.
- Staging for the existing `apps/web/dist` assets.

The gateway is still a placeholder. The scaffold does not claim a working
production API, OpenZFS/ZFS policy, SMB/NFS service, or storage mutation path.

## Commands

From the repository root:

```bash
deploy/debian/build.sh --check
(cd apps/web && npm run build)
deploy/debian/build.sh --stage
```

`--stage` writes only to `deploy/debian/build/stage/`, requires a current web
build, and produces a manifest. It does not inspect or modify block devices.

--build is intentionally explicit and creates a test ISO in
deploy/debian/build/release. The release workflow uploads it to a GitHub
pre-alpha release rather than committing the binary. It uses a small BusyBox initramfs and the host-selected
Linux kernel, so this is a demo artifact rather than a production Debian
installer. It requires xorriso, mkfs.fat, mcopy, grub-mkstandalone, grub-file,
cpio, and busybox. The build writes only under deploy/debian/build/ and
deploy/debian/build/; it never installs packages or touches a target disk.

The image boots UEFI x86_64, starts a read-only BusyBox web server on port
8080, attempts DHCP on non-loopback interfaces, and exposes the captured
inventory at /inventory.txt. It does not contain OpenZFS/ZFS, SMB/NFS, a
partitioner, a storage backend, or a production recovery path.

## Intended demo boot

The eventual demo image is UEFI x86_64, boots read-only, starts hardware
discovery, and serves the CoreNAS static UI through a small gateway or demo web
server. This milestone is for UI, hardware, and installer-safety evaluation
without touching storage.

## Future installation boundary

Before any target disk write, CoreNAS must:

1. show stable disk identity, model, serial, size, transport, and health;
2. warn that installation can destroy existing data and require verified backup
   acknowledgment;
3. require explicit target-disk selection and a second destructive confirmation;
4. create an auditable plan before partitioning or formatting; and
5. provide recovery/configuration export and rollback documentation.

No current command crosses this boundary. The demo ISO is deliberately
inventory-only.

## Release policy

All published artifacts remain pre-alpha until the project owner explicitly
authorizes a v1 release. The GitHub workflow accepts only versions matching
0.x.y-pre-alpha.n, always marks the GitHub release as a pre-release, and refuses
stable or v1 version strings. ISO binaries are workflow artifacts, not tracked
files in the repository.

## Optional TrueNAS research inputs

The SCALE and CORE manifests and workflows in this repository are historical
research artifacts only. They are not required to build, install, or operate
Debian CoreNAS.

- `truenas-fork-baseline.yaml` records SCALE 25.10.8 metadata.
- `truenas-core-baseline.yaml` records the conditional CORE 13.3 metadata.
- Their manual workflows are disabled unless an operator deliberately provides
  the required isolated research runner.
- Neither workflow builds a package or ISO, and neither accesses block devices.

Do not download an ISO, clone large upstream trees, install packages on the
Gateway, or run a TrueNAS build as part of the Debian product path.

## Storage milestones

CoreNAS will own storage in stages: hardware inventory and read-only state,
then OpenZFS/ZFS, SMB/NFS, disk lifecycle, upgrades, rollback, and recovery.
A TrueNAS adapter may help compatibility or migration testing, but it is never
a hard dependency.
