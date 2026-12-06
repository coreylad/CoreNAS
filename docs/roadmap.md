# Roadmap

Low-end-first is a product constraint, not a later optimization: the reference
target is an old UEFI x86_64 mini server such as the Lenovo M72e. Storage-backed
work targets 8 GiB RAM as a practical minimum and 12–16 GiB as preferred, with
low CPU/RAM use, wired Ethernet, and SSD boot. 4–8 GiB systems remain
UI/gateway-only or constrained lab targets until a lighter backend exists.

The roadmap is deliberately small. A NAS project fails by promising a platform before it can safely create a pool.

## Phase 0 — Foundation (current)

- [x] Repository, license, contributing, security docs.
- [x] Architecture and API contract sketch.
- [x] React UI prototype with mock data.
- [ ] Design review with storage operators.
- [ ] Decide gateway runtime (TypeScript vs Go).
- [ ] CI: lint, typecheck, build.

**Exit:** a contributor can clone, install, and see the prototype in under five minutes.

## Architecture gate

- [x] Set the product direction: maintained TrueNAS-derived CoreNAS fork as
      the primary appliance, with Debian live build as fallback/prototype.
- [ ] Define a constrained 4–8 GiB UI/gateway-only mode while the lightweight
      storage backend is not ready.
- [ ] Keep SCALE TS-25.10.8 as the active baseline; evaluate CORE 13.3-U1.2 only
      through the disposable FreeBSD/UEFI/M72e proof gate in decision 0006 and its
      metadata-only candidate manifest/workflow. No FreeBSD 13.x runner is configured yet.
- [ ] Keep the explicit ownership and installation boundary in [decision 0005](decisions/0005-truenas-derived-fork-baseline.md).

The earlier Debian/CoreNAS versus TrueNAS middleware spike remains useful
background in [decision 0003](decisions/0003-debian-and-truenas-middleware.md).
The final fork baseline and staged milestones are in [decision 0005](decisions/0005-truenas-derived-fork-baseline.md). CORE comparison and its conditional gate are in [decision 0006](decisions/0006-core-vs-scale-baseline.md).

## Phase 1 — Read-only live connection

- [ ] Gateway boots against a supported low-end TrueNAS host and authenticates with a scoped API key.
- [ ] Dashboard reads hostname, version, uptime, CPU, memory, pools, datasets, apps.
- [ ] Pool and dataset detail screens use real data.
- [ ] Connection errors are actionable, not generic.
- [ ] No write endpoints enabled.

**Exit:** point CoreNAS at a lab TrueNAS box and browse the system without changing it.

## Phase 2 — Safe writes

- [ ] Create dataset with quota, compression, and snapshot policy.
- [ ] Create SMB share and show the exact path and permissions.
- [ ] Create local user and group.
- [ ] Job progress stream and audit log.
- [ ] Confirmation-token flow for destructive actions.
- [ ] E2E tests against a disposable VM.

**Exit:** a new user can create a pool, dataset, share, and user without the TrueNAS UI.

## Phase 3 — Onboarding

- [ ] First-boot wizard: language, network, admin account, hostname, and hardware discovery before writes.
- [ ] Disk inventory with serial numbers and health.
- [ ] Recommended pool layout by disk count and redundancy preference.
- [ ] Guided first share and first app install.
- [ ] Recovery mode and “start over” path.

**Exit:** a non-expert can go from blank disks to a working share in under 10 minutes.

## Phase 4 — TrueNAS-derived CoreNAS appliance

- [x] Pin the TS-25.10.8 TrueNAS-derived baseline and add a manual capacity-gated verification workflow.
- [ ] Reproduce the SCALE baseline in a disposable Debian build VM (package/ISO build remains gated).
- [ ] Evaluate CORE 13.3-U1.2 in a disposable FreeBSD 13.x build VM; do not switch baselines until the architecture gate passes.
- [ ] Boot the unmodified baseline in a disposable UEFI x86_64 VM before CoreNAS changes.
- [ ] Add read-only CoreNAS gateway/UI integration and first-boot hardware discovery.
- [ ] Future installer requires explicit disk identity, backup warning, target selection, and destructive confirmation.
- [ ] Define a constrained low-end mode for 4–8 GiB systems and disable VMs/transcoding/apps by default.
- [ ] Upgrade path that preserves upstream configuration.
- [ ] Rollback and recovery documentation.
- [ ] Signed releases and checksums.

**Exit:** an installable image that a cautious user can evaluate on spare hardware.

## Later

- Snapshot browser with file-level restore.
- Replication setup in plain language.
- App catalog curation and one-click backups.
- Mobile-friendly monitoring and alerts.
- Plugin API for community screens.
- Accessibility audit and localization.

## Non-goals for v1

- Treating the historical public builder as maintained without reconstructing its inputs.
- A custom filesystem or volume manager.
- Kubernetes orchestration.
- A cloud control plane.
- Supporting every legacy TrueNAS release.
