# Debian appliance product direction

## Decision

CoreNAS is now intended to become an all-in-one Debian-based appliance and
installer. The first concrete artifact is a UEFI x86_64 live/demo image that
boots without writing disks, inventories hardware, and launches the CoreNAS UI
assets. Storage mutation remains staged and is not part of this milestone.

This supersedes the earlier recommendation to make a separate TrueNAS host the
primary product boundary. TrueNAS Community Edition and its middleware remain
optional adapters/reference implementations for supported hardware and API
compatibility work; they are not a hard dependency of the Debian appliance.

## Ownership boundary

The Debian appliance will eventually own:

- the installer, partitioning policy, target-disk selection, backup warnings,
  destructive confirmations, recovery media, and configuration export;
- hardware discovery, stable disk identity, SMART/controller handling, and
  boot/network setup;
- a lightweight storage backend built around OpenZFS/ZFS only after its safety
  contract is tested;
- SMB/NFS services, identity/permissions, snapshots, replication, alerts,
  upgrades, rollback, and recovery; and
- the CoreNAS gateway, UI, jobs, audit trail, and compatibility matrix.

The repository does not yet implement those storage responsibilities. The
current milestone intentionally owns only the live/demo boot contract, static
UI staging, and read-only hardware inventory.

## Low-end-first constraints

The reference target is the Lenovo ThinkCentre M72e: old UEFI x86_64, 12 GiB
RAM, SSD boot, and wired Ethernet. The storage-backed profile targets 8 GiB RAM
as a practical minimum and 12–16 GiB as preferred. Systems with 4–8 GiB or
unsuitable disk connectivity remain UI/gateway-only or constrained lab targets
until a lighter backend exists. Do not assume ECC, NVMe, hardware RAID, extra
bays, VMs, transcoding, or app workloads.

## Installation safety boundary

The live/demo image must never create a pool or write a target disk. A future
installation flow must first show stable disk identity and health, warn about
data loss, require a verified backup acknowledgment, require explicit target
disk selection and a second destructive confirmation, produce an auditable
plan, and provide recovery/configuration export.

## Implementation sequence

1. Build and test the live/demo image and read-only hardware inventory.
2. Implement a minimal gateway and static UI launch path.
3. Define and test the storage backend contract on disposable disks/VMs.
4. Add OpenZFS/ZFS, SMB/NFS, disk lifecycle, upgrades, and recovery in
   independently testable stages.
5. Keep the TrueNAS adapter available for comparison and migration, without
   making TrueNAS middleware part of the Debian boot dependency.

This direction is an engineering decision, not a claim that the current repo
is a production NAS or that its licensing and third-party components have been
fully reviewed.
