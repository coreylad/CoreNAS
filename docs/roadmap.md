# Roadmap

The roadmap is deliberately small. A NAS project fails by promising a platform before it can safely create a pool.

## Phase 0 — Foundation (current)

- [x] Repository, license, contributing, security docs.
- [x] Architecture and API contract sketch.
- [x] React UI prototype with mock data.
- [ ] Design review with storage operators.
- [ ] Decide gateway runtime (TypeScript vs Go).
- [ ] CI: lint, typecheck, build.

**Exit:** a contributor can clone, install, and see the prototype in under five minutes.

## Phase 1 — Read-only live connection

- [ ] Gateway boots on a TrueNAS host and authenticates with a scoped API key.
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

- [ ] First-boot wizard: language, network, admin account, hostname.
- [ ] Disk inventory with serial numbers and health.
- [ ] Recommended pool layout by disk count and redundancy preference.
- [ ] Guided first share and first app install.
- [ ] Recovery mode and “start over” path.

**Exit:** a non-expert can go from blank disks to a working share in under 10 minutes.

## Phase 4 — CoreNAS image

- [ ] Reproducible integration image/staging build from a pinned TrueNAS Community Edition artifact.
- [ ] First milestone remains UEFI x86_64, read-only, and non-destructive.
- [ ] CoreNAS gateway and web UI as the default experience.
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

- Replacing TrueNAS middleware.
- A custom filesystem or volume manager.
- Kubernetes orchestration.
- A cloud control plane.
- Supporting every legacy TrueNAS release.
