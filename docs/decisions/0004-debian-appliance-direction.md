# Debian appliance product direction

## Status

Active direction, with the original staging record partly superseded by current
implementation. Decision 0007 is the canonical summary. The repository now has
a working read-only gateway/auth/UI slice, a fail-closed OpenZFS status
adapter, and a UEFI x86_64 installer under test designed to write only after
the explicit target-selection and confirmation steps.

## Decision

CoreNAS is an all-in-one Debian-based appliance and installer. Debian is the
product base OS, installer platform, and active engineering baseline. The
appliance is self-contained and does not depend on another NAS product or
vendor middleware.

CoreNAS will eventually own the installer, disk identity/health, OpenZFS/ZFS,
SMB/NFS, users/permissions, snapshots, upgrades, rollback, recovery,
configuration export, gateway, UI, jobs, audit, and low-end hardware contract.

## Current boundary

The current build includes an installer under test, the local
gateway/auth/session foundation, read-only inventory, and read-only OpenZFS
capability/status inspection. The installer writes to a disk only after
target selection, backup acknowledgment, and a second confirmation. Pool
mutations, shares, production identity, upgrades, and recovery remain future
work.

## Low-end-first constraints

The reference target is the Lenovo ThinkCentre M72e: old UEFI x86_64, 12 GiB
RAM, SSD boot, and wired Ethernet. The storage-backed profile targets 8 GiB as
a practical minimum and 12–16 GiB as preferred. Systems with 4–8 GiB or
unsuitable disk connectivity remain UI/gateway-only or constrained lab targets
until a lighter backend exists. Do not assume ECC, NVMe, hardware RAID, extra
bays, VMs, transcoding, or app workloads.

## Installation safety boundary

The installer must never create a pool or write a target disk without stable
identity and health on display, a data-loss warning, verified backup
acknowledgement, explicit target selection, a second
confirmation, an auditable plan, and recovery/config export.

## Implementation sequence

1. Reproducible Debian installer image and read-only hardware inventory.
2. Gateway, local auth/session, UI serving, and typed read-only API.
3. Installer planning, health, identity, audit, and recovery contracts.
4. Disposable VM/loopback safety harness, then OpenZFS/ZFS writes.
5. SMB/NFS, permissions, updates, rollback, and recovery.
6. Spare-hardware/M72e validation and low-end release gates.

This is an engineering direction, not a production claim. All releases remain
pre-alpha until Corey authorizes v1.
