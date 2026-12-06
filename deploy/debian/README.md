# Debian CoreNAS installer scaffold

This is the first concrete foundation for the final product direction: an
all-in-one Debian-based CoreNAS appliance. It is a **safe live/demo scaffold**,
not a production NAS installer or storage backend.

## What exists

- A reproducible `build.sh` entrypoint with CI-friendly `--check` and explicit
  `--stage` modes.
- A live-build configuration target for UEFI x86_64 when the operator provides
  the standard Debian `live-build` and ISO toolchain.
- A read-only first-boot hardware discovery service using `uname`, `/proc`,
  `lsblk`, and `ip`; it writes inventory under `/run/corenas` and never
  partitions, formats, wipes, imports, or creates pools.
- A staging path for the existing `apps/web/dist` assets.

The current gateway is still a placeholder. The scaffold therefore does not
claim a working production API, SMB/NFS service, ZFS policy, or safe storage
mutation path.

## Commands

From the repository root:

```bash
deploy/debian/build.sh --check
(cd apps/web && npm run build)
deploy/debian/build.sh --stage
```

`--stage` writes only to `deploy/debian/build/stage/`; it requires a current
web build and produces a manifest. It does not inspect or modify block devices.

`--build` is intentionally explicit and requires `live-build` and `xorriso`.
It is blocked on this host because those tools are unavailable. When enabled,
`live-build` will build in the repository's build directory; it will not be an
installer approval for a target disk.

## Intended demo boot

The eventual demo ISO is UEFI x86_64 and should boot into a read-only live
session, start hardware discovery, and serve the CoreNAS static UI through a
small gateway or demo web server. The first artifact must be useful for UI and
hardware evaluation without touching storage.

## Future installation boundary

A real installation flow is a separate, later capability. Before any target
disk write it must:

1. show stable disk identity, model, serial, size, transport, and health;
2. warn that installation can destroy existing data and require a verified
   backup acknowledgment;
3. require explicit target-disk selection and a second destructive confirmation;
4. create an auditable plan before partitioning or formatting; and
5. provide recovery/configuration export and a rollback story.

No current command crosses this boundary.

## Storage milestones

CoreNAS will eventually own or integrate storage services in stages: first
hardware inventory and read-only state, then a lightweight backend evaluation,
then carefully tested OpenZFS/ZFS, SMB/NFS, disk lifecycle, upgrades, and
recovery. TrueNAS middleware remains an optional adapter/reference path, not a
hard dependency for the Debian appliance.
