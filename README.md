<div align="center">

<img src="assets/logo.svg" width="96" height="96" alt="CoreNAS logo" />

# CoreNAS

**A calmer NAS.**

An independent, low-end-first Debian NAS appliance project with a human-first
web UI and a safety-first installer roadmap.

[![Status: pre-alpha](https://img.shields.io/badge/status-pre--alpha-f59e0b)](#status)
[![License: AGPL-3.0](https://img.shields.io/badge/license-AGPL--3.0-0f766e)](LICENSE)

</div>

> CoreNAS is independent software. It is not affiliated with, endorsed by,
> sponsored by, or supported by iXsystems, TrueNAS, or HexOS.

## What CoreNAS is

CoreNAS is intended to become a complete, all-in-one **Debian-based NAS
appliance** for older x86_64 mini servers and low-end hardware. CoreNAS owns
the product contract: boot and installer safety, disk discovery, storage
lifecycle, OpenZFS/ZFS integration, SMB/NFS, upgrades, recovery, and the
gateway/UI. These capabilities are staged; the current repository is not a
production NAS.

The product target is a **feature-complete pre-alpha Debian NAS appliance**,
not an inventory viewer. Feature-complete means a real installer, storage
backend, pool/dataset/snapshot lifecycle, SMB/NFS sharing, users and
permissions, health and disk replacement paths, updates, rollback, recovery,
and a functioning gateway/UI on the supported low-end profile. The
inventory-only ISO is a temporary boot and safety-validation artifact, not the
official product endpoint. Feature-complete still remains pre-alpha until the
owner explicitly authorizes a v1 release.

TrueNAS SCALE and CORE, their public source repositories, middleware, build
systems, and release artifacts are optional research, compatibility, migration,
and interoperability inputs only. They are not CoreNAS's base OS, installer
dependency, or active product baseline. CoreNAS does not redistribute TrueNAS
ISOs or present upstream components as CoreNAS.

Upstream components retain their own licenses, copyrights, trademarks, and
attribution requirements. Any reuse or bundled component requires component
review and appropriate notices. Nothing here is a legal conclusion.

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
UI/gateway targets until a lighter storage profile is proven.

## Current status

**Pre-alpha / design and foundation phase.** The repository currently contains:

- a working React + Vite UI prototype using mock data;
- a Debian live/demo installer scaffold for UEFI x86_64 hardware inventory;
- a gateway/API placeholder, not a production backend;
- architecture, hardware, ownership, and destructive-action safety documents; and
- research-only TrueNAS metadata and manual verification workflows.

Do not install this on a system with data you care about. No current command is a
production installer, storage backend, or safe pool-creation workflow.

## UI prototype

```bash
cd apps/web
npm install
npm run dev
```

The prototype uses mock system, storage, apps, people, network, and activity
data. It does not touch disks or a real pool.

## Debian appliance roadmap

1. Make the Debian live/demo image reproducible and bootable in disposable UEFI
   x86_64 environments.
2. Add read-only first-boot hardware and disk discovery plus the CoreNAS gateway.
3. Define and test the installer boundary: stable disk identity, backup warning,
   target selection, explicit destructive confirmation, and recovery export.
4. Implement storage ownership in stages: OpenZFS/ZFS, SMB/NFS, disk lifecycle,
   upgrades, rollback, and recovery.
5. Validate the M72e and other low-end hardware before any production claim.

See [docs/roadmap.md](docs/roadmap.md) and
[docs/decisions/0007-debian-native-appliance-direction.md](docs/decisions/0007-debian-native-appliance-direction.md).

## Repository layout

```text
.
├── apps/web/              # React + Vite UI prototype
├── services/gateway/      # gateway/API placeholder
├── deploy/debian/         # Debian live/demo and installer scaffolding
├── deploy/image/          # legacy/reference image notes and guards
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

Start with [CONTRIBUTING.md](CONTRIBUTING.md). Useful areas include Debian
image/installer work, low-end UEFI hardware testing, storage safety and
recovery, gateway/API contracts, UX, and accessibility.

## Security

Please do not open public issues for security problems. See [SECURITY.md](SECURITY.md).

## License

CoreNAS code in this repository is licensed under the **GNU Affero General
Public License v3.0**. See [LICENSE](LICENSE). Referenced or bundled components
retain their own licenses and trademarks.
