# Debian and TrueNAS middleware architecture spike

## Question

Can CoreNAS become a Debian installer and reuse TrueNAS middleware on the same
machine, especially on low-end hardware such as the Lenovo ThinkCentre M72e?

## Evidence reviewed

This spike inspected public metadata and selected files from the
[`truenas/middleware`](https://github.com/truenas/middleware) repository without
cloning it:

- The repository describes itself as the TrueNAS CORE/Enterprise/SCALE
  middleware source and is primarily Python.
- It contains Debian packaging for `amd64` and `arm64`, `systemd` units, and
  build Jenkinsfiles, so Debian packaging is real evidence of a build target,
  not evidence of a standalone Debian appliance contract.
- The package metadata pulls in a large appliance set: `openzfs-zfs-zed`, NFS,
  `truenas-samba`, `truenas-sssd`, `truenas-binaries`, `truenas-webui`,
  `truenas-licensed`, nginx, netdata, Docker, libvirt/QEMU, networking
  services, and other TrueNAS-specific packages.
- The package install rules enable a broad set of TrueNAS-specific services,
  including boot, pre/post-init, network, reporting, SSH key, disk-sync, and
  ZFS units. This is substantially more than a portable API daemon.
- The repository has an LGPL-3.0 `LICENSE` and a separate `LICENSE.IX` covering
  portions identified as TrueNAS Enterprise usage. These files require a
  careful component-by-component licensing and trademark review; this spike
  makes no legal determination.

The evidence indicates that middleware can be built into a TrueNAS-shaped
Debian package environment, but is tightly coupled to the broader TrueNAS
appliance and packaging ecosystem. It is not a realistic drop-in library for a
new Debian CoreNAS installer.

## Path comparison

### A — Debian CoreNAS owns the storage appliance

CoreNAS would install Debian and own the complete storage product:

- OpenZFS/ZFS kernel modules, userland, boot integration, pool import/export,
  scrubs, snapshots, replication, encryption, and disk replacement;
- disk discovery, stable identity, SMART, controller/HBA behavior, and failure
  handling;
- SMB/NFS services, identity/permissions, ACL behavior, alerts, and network
  configuration;
- the installer, partitioning policy, upgrades, rollback, recovery media,
  configuration backup/restore, and hardware compatibility matrix; and
- the gateway, UI, audit model, jobs, and all integration tests.

This gives the most control over low-end footprint, but also creates the
largest safety and maintenance surface. It is not justified by the current
mock UI and gateway placeholder. On 4–8 GiB systems it would still require a
lighter backend and careful service selection, not merely a Debian base.

**Assessment:** viable only as a later, deliberately scoped product line.

### B — Debian CoreNAS controls a separate TrueNAS appliance via API

CoreNAS owns the gateway, browser session/authentication, typed API adapter,
read-only policy, confirmations, audit presentation, compatibility matrix, and
low-footprint UI. TrueNAS owns ZFS, disk discovery, SMB/NFS, networking,
upgrades, recovery, and storage jobs.

This is the smallest ownership boundary and matches the current architecture.
It can be tested against a disposable or spare TrueNAS host without putting
CoreNAS in the data path. It does not turn an M72e into a supported TrueNAS
host; hardware support still has to be established separately.

**Assessment:** recommended immediately for the first live integration.

### C — Directly reuse or port TrueNAS middleware into Debian CoreNAS

CoreNAS would need to select a compatible middleware revision, reproduce the
TrueNAS Debian package universe and service ordering, resolve TrueNAS-specific
binaries and UI dependencies, decide which Enterprise-marked components are
usable, and then own divergence as upstream changes. It would also inherit the
storage, services, installer, upgrade, and recovery responsibilities from A.

A partial port is especially risky: a middleware API that starts is not proof
that disk lifecycle, alerts, replication, permissions, boot, or recovery work.
The public Debian packaging files show a build path, but not a supported
standalone deployment contract.

**Assessment:** do not pursue as the CoreNAS short-term path. Treat any future
port as a separate research project with upstream coordination, a narrow
capability target, and disposable-hardware tests.

## Recommendation: B first, A as a future low-end option

Keep TrueNAS Community Edition as CoreNAS's first storage integration where the
hardware is supported, and build the CoreNAS gateway against its documented API
with read-only scopes first. This minimizes what CoreNAS owns while the product
is low-end-first and the backend is incomplete.

In parallel, define a future lightweight backend option for constrained 4–8 GiB
machines. That backend should be evaluated as an explicit product decision,
not smuggled in through a middleware fork. It may eventually make a Debian
CoreNAS appliance practical, but only after CoreNAS has independently tested
storage safety, network services, upgrades, recovery, and hardware support.

For the M72e reference target, do not claim “Debian installer plus TrueNAS
middleware.” The honest near-term choices are a read-only CoreNAS UI/gateway
against a separate supported TrueNAS host, or a separately validated TrueNAS
installation on the M72e. Do not install, wipe, partition, or create a pool as
part of this spike.

## Roadmap consequences

- Implement the gateway/API adapter and read-only live connection before any
  middleware reuse or installer work.
- Add a supported-TrueNAS hardware/version matrix and disposable integration
  tests.
- Define the constrained lab/UI-only mode for 4–8 GiB systems.
- Create a lightweight-backend research milestone with explicit ownership of
  storage, services, installer, upgrades, and recovery before selecting Debian
  as a base.
- Keep direct middleware reuse/porting out of the installer milestone unless
  a supported upstream deployment contract and a maintained dependency set are
  established.
