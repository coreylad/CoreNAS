# Debian-native CoreNAS appliance direction

## Decision

CoreNAS is an independent Debian-based, all-in-one NAS appliance and
installer. Debian is the product base OS, installer platform, and active
engineering baseline.

CoreNAS will independently own and validate:

- UEFI x86_64 boot and installer safety;
- disk discovery, stable identity, health, and destructive-action controls;
- OpenZFS/ZFS integration;
- SMB/NFS, permissions, datasets, and snapshots;
- upgrades, rollback, recovery, and configuration export; and
- low-end resource policy and hardware support.

## Product experience target

The finished appliance is intended to be friendly enough for a home user and
explicit enough for an administrator. It will combine guided first boot, a
clear dashboard, shared-folder and People workflows, a curated app catalogue,
visible jobs and alerts, and advanced storage/recovery controls without a
mandatory cloud account.

## Current implementation status

The repository is pre-alpha and not feature-complete yet. It now includes:

- a Debian UEFI x86_64 installer ISO workflow with an explicit-target,
  double-confirmation installer;
- a dependency-free local Node gateway serving the built React UI;
- loopback bootstrap, optional bearer authentication, hashed local config, and
  HttpOnly session cookies;
- live read-only system/network/disk/capability data in the UI;
- fail-closed OpenZFS capability, pool/dataset status, import inspection, audit,
  safe jobs, and a fixture-only harness.

The missing product gates are deliberate: production identity/CSRF/rotation,
end-to-end installation and installed-system boot, storage mutations, SMB/NFS, users/ACLs, health,
updates/rollback, recovery, and M72e validation. Installer ISO builds are
local/CI artifacts, not feature-complete product releases.

## Why

A Debian-native design gives CoreNAS control over the complete appliance
contract and permits optimization for old mini servers without depending on an
unavailable or historical upstream image builder. It makes destructive
installer behavior an explicit CoreNAS boundary.

The M72e remains the reference target. 8 GiB is the practical storage-backed
floor; 12–16 GiB is preferred. Wired Ethernet, SSD boot, modest CPUs, no ECC,
no NVMe assumption, no hardware RAID assumption, and no extra-bay assumption
are product constraints.

## Staged implementation

1. Reproducible installer image with read-only hardware discovery.
2. Gateway/auth/session/UI serving and typed read-only API.
3. Installer plan, health, stable identity, audit, and recovery contracts.
4. Disposable VM/loopback safety harness and OpenZFS/ZFS writes.
5. SMB/NFS, permissions, snapshots, updates, rollback, and recovery.
6. Hardware matrix and low-end pre-alpha release gates.

## Platform boundary

CoreNAS is self-contained and does not depend on another NAS product, vendor
middleware, or external appliance runtime. Future migrations must use documented
standard formats and isolated tooling.

## Release boundary

Feature-complete does not mean stable: releases remain `0.x.y-pre-alpha.n`
until Corey explicitly authorizes v1. A feature-complete claim requires the
roadmap gates for installer safety, storage, sharing, lifecycle, recovery, and
low-end hardware evidence.
