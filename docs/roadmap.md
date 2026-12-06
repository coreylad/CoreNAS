# Roadmap

CoreNAS is a **Debian-native, low-end-first NAS appliance**. The Lenovo
ThinkCentre M72e is the reference target. Storage-backed work targets 8 GiB
RAM as a practical minimum and 12–16 GiB as preferred, with low CPU/RAM use,
wired Ethernet, and SSD boot. 4–8 GiB systems remain UI/gateway-only or
constrained lab targets until a lighter backend exists.

TrueNAS SCALE/CORE and historical build systems are optional research,
compatibility, migration, and interoperability inputs. They are not the base
OS, installer dependency, or active baseline.

## Phase 0 — Foundation (current)

- [x] Repository, license, contributing, security docs.
- [x] Architecture and API contract sketch.
- [x] React UI prototype with mock data.
- [x] Debian live/demo installer scaffold with safe staging.
- [ ] Design review with storage operators.
- [ ] Decide gateway runtime (TypeScript vs Go).
- [ ] CI: lint, typecheck, build.

**Exit:** a contributor can clone, install, and see the prototype in under five
minutes.

## Phase 1 — Safe Debian demo image

- [ ] Reproduce the live-build toolchain in a disposable Debian build VM.
- [ ] Boot a read-only UEFI x86_64 demo image in a disposable VM.
- [ ] Serve the CoreNAS UI and run first-boot hardware discovery.
- [ ] Capture build manifest, checksums, and resource measurements.
- [ ] Keep all target-disk operations disabled.

**Exit:** the image boots and inventories hardware without modifying storage.

## Phase 2 — Read-only appliance services

- [ ] Implement the gateway and typed local API.
- [ ] Add disk inventory with stable identity, serial, transport, size, and health.
- [ ] Add read-only system, network, and storage status.
- [ ] Define Debian package/service boundaries and low-memory defaults.
- [ ] Add optional TrueNAS API/migration adapter without making it a dependency.

**Exit:** a lab user can inspect an installed or live system through CoreNAS
without changing storage.

## Phase 3 — Installer and storage ownership

- [ ] First-boot wizard: language, network, admin account, and discovery.
- [ ] Installer plan preview with target disk selection.
- [ ] Require backup acknowledgment and a second destructive confirmation.
- [ ] Implement and test OpenZFS/ZFS integration.
- [ ] Implement SMB/NFS shares, permissions, datasets, and snapshots.
- [ ] Add audit logs, recovery mode, and configuration export.

**Exit:** a cautious user can install to a spare disk and create a tested share
with an auditable plan.

## Phase 4 — Lifecycle and low-end validation

- [ ] Upgrade and rollback path for the Debian appliance.
- [ ] Recovery after interrupted upgrade, disk replacement, and failed boot.
- [ ] Validate the M72e: SATA/USB topology, Realtek networking, firmware, SMART,
      thermal behavior, and reboot reliability.
- [ ] Define constrained 4–8 GiB mode; disable VMs, transcoding, and apps by default.
- [ ] Disposable VM and spare-hardware tests for every destructive operation.
- [ ] Signed releases, checksums, support matrix, and release runbooks.

**Exit:** an installable Debian CoreNAS release is safe to evaluate on spare
low-end hardware.

## Research-only tracks

- [ ] Review the pinned historical SCALE and CORE metadata for migration,
      compatibility, and storage behavior.
- [ ] Keep their manual workflows disabled unless a deliberately provisioned
      research runner exists.
- [ ] Never make a TrueNAS source tree, ISO, middleware package, or build host a
      Debian CoreNAS prerequisite.

## Later

- Snapshot browser with file-level restore.
- Replication setup in plain language.
- Curated apps only after the core storage profile is stable.
- Mobile-friendly monitoring, alerts, accessibility audit, and localization.

## Non-goals for v1

- Treating historical TrueNAS builders as maintained upstream.
- A generic shell or unsafe automatic disk handling.
- Kubernetes orchestration or a cloud control plane.
- Supporting every legacy NAS release or every old mini-server.
