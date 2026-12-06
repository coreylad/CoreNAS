# CoreNAS

**A calmer NAS.**

CoreNAS is an independent, low-end-first Debian NAS appliance project with a
human-first web UI, a local gateway, and a safety-first path to storage
ownership.

[![Status: pre-alpha](https://img.shields.io/badge/status-pre--alpha-f59e0b)](#status)
[![License: AGPL-3.0](https://img.shields.io/badge/license-AGPL--3.0-0f766e)](LICENSE)

> CoreNAS is independent software, built as a Debian-native project for low-end hardware.

## Product target

CoreNAS is intended to become a complete, all-in-one **Debian-based NAS
appliance** for older x86_64 mini servers and low-end hardware. CoreNAS owns
the product contract: boot and installer safety, disk discovery, storage
lifecycle, OpenZFS/ZFS integration, SMB/NFS, upgrades, recovery, and the
gateway/UI.

The target is a **feature-complete pre-alpha Debian NAS appliance**, not an
inventory viewer. Feature-complete means a real installer, storage backend,
pool/dataset/snapshot lifecycle, SMB/NFS sharing, users and permissions, health
and disk replacement paths, updates, rollback, recovery, and a functioning gateway/UI on the supported low-end profile. The current repository is not yet
that finished product: writes, shares, upgrades, and recovery remain gated.
The inventory-only ISO is a temporary local boot and safety-validation artifact,
not a product release or product endpoint. Everything remains pre-alpha until Corey explicitly
authorizes a v1 release.

Third-party components retain their own licenses, copyrights, trademarks, and
attribution requirements. Any reuse or bundled component requires component
review and appropriate notices.

## Product experience target

CoreNAS aims to make self-hosted storage feel calm and approachable without
hiding the underlying system. The finished appliance will provide:

- guided first-boot setup and plain-language health summaries;
- a visual dashboard for storage, shares, people, services, alerts, and jobs;
- an app catalogue with resource-aware installation, updates, rollback, and
  clear data locations;
- simple shared-folder workflows backed by explicit users, groups, and
  permissions;
- safe advanced controls for ZFS, networking, backups, snapshots, and recovery;
  and
- a complete local appliance experience that works without a cloud account.

This is a product-shape goal, not a claim that those features are implemented
today. The current build is still a read-only foundation with transitional mock
surfaces.

## Current status

**Pre-alpha / active foundation.** The repository currently contains:

- a React + Vite UI with live Overview, Network, Storage, and Settings data from
  the local gateway; remaining pages may still use clearly transitional mock
  surfaces;
- a dependency-free Node gateway that serves the built UI and read-only API;
- loopback bootstrap plus optional bearer-token authentication, hashed local
configuration, and HttpOnly session cookies;
- fail-closed OpenZFS capability, pool/dataset status, import inspection, audit,
and safe-job seams, with fixture-backed tests;
- a UEFI x86_64 Debian inventory/demo ISO workflow published only as a GitHub
  pre-alpha release artifact; and
- roadmap and safety contracts for the installer, storage writes, SMB/NFS,
updates, rollback, recovery, and M72e validation.

No current command is a production installer or safe pool-creation workflow.
The gateway deliberately exposes no generic shell and no target-disk writes.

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
gateway-only targets until a lighter storage profile is proven.

## Run the UI and gateway

Build the web bundle:

```bash
npm --prefix apps/web ci
npm --prefix apps/web run build
```

Run the gateway (it serves the built UI when the bundle exists):

```bash
npm --prefix services/gateway test
npm --prefix services/gateway run test:harness
node services/gateway/server.mjs
```

The default bind is `127.0.0.1:8787`. Set `CORENAS_HOST`,
`CORENAS_PORT`, `CORENAS_API_TOKEN`, or `CORENAS_CONFIG_PATH` for a
local test environment. The default mode is deliberately read-only.

For UI-only work, `npm --prefix apps/web run dev` uses the Vite development
server and its local API proxy.

## Debian validation image

The active image path is `deploy/debian`. Its current ISO is a temporary
inventory-only validation artifact: UEFI x86_64 boot, static UI/demo access,
read-only hardware discovery, and no partitioning, formatting, wiping, pool
creation, or installation. It is not published as a GitHub product release.
The product-release workflow refuses this artifact until the installer, storage,
sharing, health, recovery, and low-end gates are complete. No release may use a stable or v1 version until explicitly
authorized.

`deploy/debian/build.sh --check` is safe and CI-friendly. Image builds run
only through explicit workflow/local commands and write to ignored build output.
They do not touch target disks.

## Roadmap

1. Keep the validation image and gateway contracts reproducible.
2. Complete read-only health, identity, installer planning, audit, and recovery
   contracts.
3. Build a disposable VM/loopback safety harness before enabling any write.
4. Implement OpenZFS/ZFS, SMB/NFS, users/permissions, disk lifecycle, updates,
   rollback, and recovery in independently tested stages.
5. Validate the M72e and other low-end hardware before any production claim.

See [docs/roadmap.md](docs/roadmap.md) and
[decision 0007](docs/decisions/0007-debian-native-appliance-direction.md).

## Repository layout

```text
.
├── apps/web/              # React + Vite UI
├── services/gateway/      # local API, auth/session, read-only adapters
├── deploy/debian/         # Debian validation image and future installer
├── docs/                  # architecture, decisions, roadmap, hardware notes
├── assets/                # brand assets
├── CONTRIBUTING.md
├── CODE_OF_CONDUCT.md
├── SECURITY.md
└── LICENSE
```

## Design principles

1. Explain consequences before every choice.
2. Keep advanced controls one layer deeper.
3. Show real pool, dataset, and snapshot names.
4. Require identity, backup warning, target selection, and explicit confirmation
   before destructive work.
5. Make long jobs and recovery state visible.
6. Support keyboard use, focus, contrast, and reduced motion.
7. Use standard protocols and document the exit path.

## Contributing and security

Start with [CONTRIBUTING.md](CONTRIBUTING.md). Report vulnerabilities through
[SECURITY.md](SECURITY.md), not public issues.

## License

CoreNAS code in this repository is licensed under the **GNU Affero General
Public License v3.0**. See [LICENSE](LICENSE). Referenced or bundled components
retain their own licenses and trademarks.
