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

## TrueNAS-derived fork milestone 1

The committed baseline manifest is [`truenas-fork-baseline.yaml`](truenas-fork-baseline.yaml). It pins `truenas/scale-build` tag `TS-25.10.8` and commit `453acc8fddacf20c82a509a0177730e9479d49af`, the matching TrueNAS 25.10.8 artifact metadata, historical host requirements, and source/license/build boundaries. It is metadata only; no ISO is stored.

The manual workflow [TrueNAS fork baseline](../../.github/workflows/truenas-fork-baseline.yml) is the first isolated build-host milestone. Trigger it from **Actions → TrueNAS fork baseline (manual) → Run workflow**. Leave the optional checkout input off for a capacity/tag verification, or enable it to perform only a shallow checkout of the exact historical tag. The workflow uses the provisional 16 GiB total / 12 GiB available RAM gate and at least 15 GiB free disk before any repository or upstream source checkout. It never runs package/ISO builds and never accesses block devices.

The conditional CORE candidate is metadata-only in [`truenas-core-baseline.yaml`](truenas-core-baseline.yaml). It pins `truenas/core-build` tag `TN-13.3-U1.2` at `f1e079cdfb9845a562b59f131f4a70aeda215bbe`, records CORE 13.3 as EOL/archived, and preserves the historical FreeBSD 13.x, 16 GiB RAM-or-swap, and 80 GiB disk requirements. The manual [TrueNAS CORE candidate baseline](../../.github/workflows/truenas-core-baseline.yml) is deliberately restricted to labels `self-hosted`, `freebsd`, `freebsd-13`, and `x86_64`; it gates OS, architecture, memory, and disk before checkout, then only verifies the exact tag and optionally performs a shallow source checkout. No matching runner is configured yet, so it is not runnable today. SCALE TS-25.10.8 remains the active baseline; CORE does not replace it.

Full package and ISO reproduction is a later gated step requiring a disposable Debian build VM, pinned inputs, captured logs, and review of licensing, signing, storage, boot, and recovery behavior. Do not run it on the Gateway.

### Low-memory build profile

The historical TS-25.10.8 README asks for 20 GiB RAM, but the source shows two
concrete concurrency drivers: `scale_build/checkout.py` creates a 10-thread
checkout pool, and `scale_build/config.py` derives `PARALLEL_BUILD` from CPU
count (with a floor of eight CPUs). The historical `make` target also chains
checkout, package, update, and ISO stages in one invocation. CoreNAS's fork
profile serializes these sources of pressure with one checkout thread,
`PARALLEL_BUILDS=1`, `MAKEFLAGS=-j1`, `DEB_BUILD_OPTIONS=parallel=1`, and
related CMake/Ninja limits. A review-only patch is recorded in
`scale-build-low-memory.patch`.

The manual workflow uses a **provisional 16 GiB total / 12 GiB available RAM**
gate with the historical 15 GiB free-disk requirement. Its bounded 256 MiB
probe tests only the runner path; it does not prove a successful package or ISO
build. The full build remains unverified until the serialized profile runs on
a disposable build VM with peak memory and artifact results captured.

## Storage milestones

CoreNAS will eventually own or integrate storage services in stages: first
hardware inventory and read-only state, then a lightweight backend evaluation,
then carefully tested OpenZFS/ZFS, SMB/NFS, disk lifecycle, upgrades, and
recovery. TrueNAS middleware remains an optional adapter/reference path, not a
hard dependency for the Debian appliance.
