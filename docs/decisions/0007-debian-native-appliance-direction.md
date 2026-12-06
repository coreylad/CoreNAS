# Debian-native CoreNAS appliance direction

## Decision

CoreNAS is a Debian-based, all-in-one NAS appliance and installer. Debian is
the product base OS, installer platform, and active engineering baseline.

CoreNAS will independently own and validate:

- UEFI x86_64 boot and the installer;
- disk discovery, stable identity, health, and destructive-action safety;
- OpenZFS/ZFS integration;
- SMB/NFS, permissions, datasets, and snapshots;
- upgrades, rollback, recovery, and configuration export;
- low-end resource policy and hardware support.

The current implementation is still a safe live/demo scaffold with a mock UI
and placeholder gateway. No production storage claim is made.

## Why

A Debian-native design gives CoreNAS control over the complete appliance
contract and lets the project optimize for old mini servers without depending
on an unavailable or historical upstream image builder. It also makes the
installer boundary explicit rather than hiding destructive behavior behind an
external appliance.

The Lenovo ThinkCentre M72e remains the reference target. 8 GiB is the
practical storage-backed floor; 12–16 GiB is preferred. Wired Ethernet, SSD
boot, modest CPUs, no ECC, no NVMe assumption, no hardware RAID assumption, and
no extra-bay assumption are product constraints.

## Staged implementation

1. Reproducible Debian live/demo image with read-only hardware discovery.
2. Gateway and typed local API with no raw shell.
3. Disk inventory, stable identity, health, and installer plan preview.
4. Explicit backup warning, target selection, destructive confirmation, and
   recovery export before any disk write.
5. OpenZFS/ZFS, SMB/NFS, snapshots, upgrades, rollback, and recovery.
6. Disposable VM and spare-hardware validation, then low-end release gates.

4–8 GiB systems remain UI/gateway-only or constrained lab targets until a
lighter storage profile is proven. VMs, transcoding, and apps are disabled by
default.

## TrueNAS boundary

TrueNAS SCALE/CORE and historical `scale-build`, `core-build`, and
middleware repositories are optional reference inputs for compatibility,
migration, and research. They are not the base OS, installer dependency,
active baseline, or runtime dependency. Their manual workflows are research
only and must not run on the Gateway.

Any reused component requires source pinning, license and attribution review,
trademark review, security maintenance planning, and independent tests. CoreNAS
does not redistribute TrueNAS ISOs or claim upstream support.

This decision supersedes the earlier fork-primary direction in decisions 0002,
0005, and 0006. Those documents remain historical research records.
