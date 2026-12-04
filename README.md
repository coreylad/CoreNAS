<div align="center">

<img src="assets/logo.svg" width="96" height="96" alt="CoreNAS logo" />

# CoreNAS

**A calmer NAS.**

Open-source network storage built on TrueNAS Community Edition, with a human-first web UI.

[![Status: pre-alpha](https://img.shields.io/badge/status-pre--alpha-f59e0b)](#status)
[![License: AGPL-3.0](https://img.shields.io/badge/license-AGPL--3.0-0f766e)](LICENSE)
[![Upstream: TrueNAS](https://img.shields.io/badge/upstream-TrueNAS%20Community%20Edition-2563eb)](https://www.truenas.com/)

</div>

> CoreNAS is an independent community project. It is not affiliated with, endorsed by, or sponsored by iXsystems or HexOS.

## Why CoreNAS?

TrueNAS is an excellent storage platform. It is also built for people who already know what a pool, dataset, zvol, snapshot task, and replication topology are. HexOS showed that a friendly layer on top of a serious NAS can make the first week dramatically easier — but it is proprietary.

CoreNAS takes the opposite approach:

- **Open source end to end.** Our code is AGPL-3.0. Upstream TrueNAS remains upstream.
- **Opinionated defaults, not a dumbed-down NAS.** ZFS, snapshots, permissions, and apps are still there when you need them.
- **One job per screen.** No wall of toggles on first boot.
- **Safe by default.** Destructive actions are explained, confirmed, and reversible where the platform allows.
- **Upstream-first.** We integrate with TrueNAS APIs instead of forking the middleware. Fixes that belong upstream go upstream.

## What it is

CoreNAS is a management experience and, eventually, a distribution:

1. **CoreNAS Web** — a React web UI that talks to a small gateway.
2. **CoreNAS Gateway** — an API facade over TrueNAS middleware (REST + WebSocket JSON-RPC), with typed contracts, job progress, and audit events.
3. **CoreNAS Image** — a future installer image built from TrueNAS Community Edition, shipping the gateway and web UI as the default experience.

The first milestone is a working UI prototype against mock data. The second is a read-only live connection to a TrueNAS box. Nothing in the prototype can touch a real pool yet.

## Status

**Pre-alpha / design phase.** The repository currently contains:

- Product and architecture documents.
- A working React + Vite UI prototype with mock data.
- A typed API contract sketch and gateway placeholder.

Do not install this on a system with data you care about.

## UI prototype

```bash
cd apps/web
npm install
npm run dev
```

Open the printed local URL. The prototype includes:

- A calm overview with system health, storage, apps, and activity.
- Storage, apps, people, network, and settings screens.
- A create-pool wizard and install-app flow using mock data.
- Light and dark themes.

The prototype is intentionally dependency-light: React, Vite, and TypeScript, with plain CSS.

## Repository layout

```text
.
├── apps/
│   └── web/                 # React + Vite UI prototype
├── services/
│   └── gateway/             # API facade over TrueNAS (placeholder)
├── docs/
│   ├── architecture.md
│   ├── design-principles.md
│   ├── roadmap.md
│   └── truenas-integration.md
├── deploy/                  # Container and image build notes
├── assets/                  # Brand assets
├── CONTRIBUTING.md
├── CODE_OF_CONDUCT.md
├── SECURITY.md
└── LICENSE
```

## Roadmap

| Phase | Focus | Exit criteria |
| --- | --- | --- |
| 0 — Foundation | Docs, UI prototype, contracts | `npm run build` passes; architecture reviewed |
| 1 — Read-only | Live TrueNAS connection | Dashboard, pools, datasets, apps read from a real box |
| 2 — Safe writes | Storage and shares | Create dataset/share with confirmations and job progress |
| 3 — Onboarding | First-boot wizard | Install, network, admin, pool creation in under 10 minutes |
| 4 — Image | CoreNAS installer | Reproducible image; upgrade path; recovery docs |

See [docs/roadmap.md](docs/roadmap.md) for detail.

## Design principles

1. **Explain before you ask.** Every choice says what it does and what happens next.
2. **Defaults are a feature.** Ship a good path; keep advanced controls one layer deeper.
3. **Never hide the ZFS.** Show the real pool, dataset, and snapshot names.
4. **Destructive actions are conversations.** Type-to-confirm for deletes; no surprise wipes.
5. **Progress is visible.** Long jobs have a home, a status, and a clear next step.
6. **Accessible by default.** Keyboard paths, focus states, contrast, reduced motion.
7. **No lock-in.** Export config, use standard protocols, and document the exit.

More in [docs/design-principles.md](docs/design-principles.md).

## Contributing

We want contributors who care about storage *and* the first five minutes. Start with [CONTRIBUTING.md](CONTRIBUTING.md), open a discussion, or pick a `good first issue`.

Areas where help is especially useful:

- TrueNAS API research and typed contracts.
- UX flows for pool creation, shares, and snapshots.
- Accessibility and responsive layout.
- Installer/image build research.
- Documentation and plain-language copy.

## Security

Please do not open public issues for security problems. See [SECURITY.md](SECURITY.md).

## License

CoreNAS is licensed under the **GNU Affero General Public License v3.0**. See [LICENSE](LICENSE).

TrueNAS and any upstream components retain their own licenses and trademarks. CoreNAS does not redistribute upstream code in this repository.
