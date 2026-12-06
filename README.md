<div align="center">

<img src="assets/logo.svg" width="96" height="96" alt="CoreNAS logo" />

# CoreNAS

**A calmer NAS.**

An independent, low-end-first NAS project with a human-first web UI and a
planned TrueNAS-derived appliance.

[![Status: pre-alpha](https://img.shields.io/badge/status-pre--alpha-f59e0b)](#status)
[![License: AGPL-3.0](https://img.shields.io/badge/license-AGPL--3.0-0f766e)](LICENSE)

</div>

> CoreNAS is an independent project. It is not affiliated with, endorsed by,
> sponsored by, or supported by iXsystems, TrueNAS, or HexOS.

## What CoreNAS is

CoreNAS aims to become a complete NAS appliance for older x86_64 mini servers
and low-end hardware. The current direction is to maintain a separately
branded and independently maintained fork derived from a historical public
TrueNAS SCALE build baseline where technically viable.

The current baseline is:

- `truenas/scale-build` tag `TS-25.10.8`
- commit `453acc8fddacf20c82a509a0177730e9479d49af`
- TrueNAS SCALE Community Edition 25.10.8 source/artifact family

This baseline is a starting point for engineering investigation, not a claim
of current TrueNAS support or a production-ready CoreNAS release. The public
builder says its build system moved to internal infrastructure, so CoreNAS must
reconstruct, pin, test, and maintain its own build inputs and release process.

CoreNAS does **not** redistribute the official TrueNAS ISO. Upstream components
retain their own licenses, copyrights, trademarks, and attribution
requirements. Any fork or bundled component requires a component-by-component
license, attribution, redistribution, and branding review. Nothing here is a
legal conclusion.

## Low-end-first target

The Lenovo ThinkCentre M72e is the reference target, not an exception. CoreNAS
prioritizes:

- old UEFI x86_64 systems;
- 8 GiB RAM as a practical storage-backed floor, with 12–16 GiB preferred;
- wired Ethernet and SSD boot;
- modest CPU/RAM use; and
- no assumption of ECC, NVMe, hardware RAID, or extra drive bays.

VMs, transcoding, and app workloads are not enabled by default. Systems with
4–8 GiB RAM or unsuitable disk connectivity remain constrained lab or
UI/gateway targets until the storage profile is proven.

## Current status

**Pre-alpha / design and foundation phase.** The repository currently contains:

- a working React + Vite UI prototype using mock data;
- architecture, fork-baseline, hardware, and safety documentation;
- a gateway/API contract and placeholder, not a production backend;
- a Debian live/demo scaffold for UEFI x86_64 hardware inventory; and
- a manual, capacity-gated workflow for verifying the pinned historical fork
  baseline without running a package or ISO build.

Do not install this on a system with data you care about. No current command is
a production installer, storage backend, or safe pool-creation workflow.

## UI prototype

```bash
cd apps/web
npm install
npm run dev
```

Open the printed local URL. The prototype includes:

- an overview with mock system health, storage, apps, and activity;
- storage, apps, people, network, and settings screens;
- mock create-pool and install-app flows; and
- light and dark themes.

The prototype is intentionally dependency-light: React, Vite, TypeScript, and
plain CSS. It does not touch disks or a real pool.

## Safe fork and installer roadmap

1. Reproduce the pinned `TS-25.10.8` baseline in a disposable Debian build VM.
2. Boot the unmodified baseline in a disposable UEFI x86_64 VM.
3. Add CoreNAS UI/gateway integration and read-only hardware discovery.
4. Test the M72e and other low-end hardware without enabling destructive paths.
5. Build and verify storage, SMB/NFS, upgrades, recovery, and rollback before
   calling anything a NAS release.

The Debian live scaffold remains a useful fallback, recovery, and UI/hardware
prototype while the TrueNAS-derived fork is being reconstructed. See
[docs/roadmap.md](docs/roadmap.md) and
[docs/decisions/0005-truenas-derived-fork-baseline.md](docs/decisions/0005-truenas-derived-fork-baseline.md).

## Repository layout

```text
.
├── apps/web/              # React + Vite UI prototype
├── services/gateway/      # gateway/API placeholder
├── deploy/debian/         # safe live/demo and fork-build scaffolding
├── docs/                  # architecture, decisions, roadmap, and hardware notes
├── assets/                # brand assets
├── CONTRIBUTING.md
├── CODE_OF_CONDUCT.md
├── SECURITY.md
└── LICENSE
```

## Design principles

1. **Explain before you ask.** Make consequences clear before every choice.
2. **Defaults are a feature.** Keep advanced controls one layer deeper.
3. **Never hide the ZFS.** Show real pool, dataset, and snapshot names.
4. **Destructive actions are conversations.** Require identity, backup warning,
   target selection, and explicit confirmation.
5. **Progress is visible.** Long jobs have a status and a clear next step.
6. **Accessible by default.** Support keyboard paths, focus, contrast, and
   reduced motion.
7. **No lock-in.** Export configuration, use standard protocols, and document
   the exit path.

## Contributing

Start with [CONTRIBUTING.md](CONTRIBUTING.md). Useful areas include:

- reproducible TrueNAS-derived build and source maintenance;
- low-end hardware and UEFI compatibility testing;
- storage safety, recovery, and upgrade testing;
- gateway/API contracts and typed integrations;
- UX and accessibility; and
- installer and plain-language documentation.

## Security

Please do not open public issues for security problems. See [SECURITY.md](SECURITY.md).

## License

CoreNAS code in this repository is licensed under the **GNU Affero General
Public License v3.0**. See [LICENSE](LICENSE).

Upstream TrueNAS and other bundled or referenced components retain their own
licenses and trademarks. CoreNAS does not redistribute the official TrueNAS
ISO or claim ownership of upstream components.
