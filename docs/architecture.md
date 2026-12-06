# Architecture

## Goals

CoreNAS should feel like a product, not a control panel. Architecturally that means a clean separation between:

1. **The TrueNAS-derived appliance** — boot, installer, ZFS/middleware, services, hardware discovery, and recovery.
2. **The CoreNAS integration layer** — a low-footprint gateway, first-boot experience, and maintained product policy.
3. **The CoreNAS web UI** — a focused React application served from the appliance.

The gateway is the only component that talks to storage backends or optional TrueNAS adapters. The browser never receives an upstream credential.

## Low-end-first product constraint

CoreNAS is an all-in-one TrueNAS-derived appliance targeting low-end x86_64 hardware and mini servers first. The Lenovo
ThinkCentre M72e is the reference target, not an exceptional edge case. Every
architecture and UX decision must preserve a low CPU/RAM footprint and remain
useful without ECC memory, NVMe, hardware RAID, or extra drive bays. Wired
Ethernet and an SSD boot device are the baseline; Wi-Fi, NVMe, ECC, RAID, and
multiple internal bays must never be assumed.

| Profile | Hardware envelope | Supported ambition |
| --- | --- | --- |
| Storage-backed | Old x86_64 with UEFI, 8 GiB RAM practical minimum, SSD boot, wired Ethernet, and enough directly attached disks for the chosen layout | Maintained TrueNAS-derived appliance where CPU, firmware, controllers, and disks are supported; read-only first |
| Preferred mini-server | x86_64/UEFI, 12–16 GiB RAM, SSD boot, wired Ethernet, direct disk access | Storage-backed CoreNAS with conservative gateway/UI services; no default VMs, transcoding, or app workloads |
| Constrained lab | 4–8 GiB RAM and limited or unsuitable storage connectivity | UI/gateway-only or read-only lab mode until a lighter backend exists; not a production storage appliance |

The 8 GiB threshold is a practical storage-backed floor, not a promise that
every old system can run TrueNAS. Hardware support and disk topology still
need verification. Systems below that floor should not be presented as
production NAS targets. A future lightweight backend may serve constrained
mini servers, but CoreNAS must not overpromise stock TrueNAS on hardware it
cannot safely support.

The product direction and staged ownership boundary are recorded in [decision 0005](decisions/0005-truenas-derived-fork-baseline.md).

## System context

```text
┌──────────────────────────────────────────────────────────────┐
│                TrueNAS-derived CoreNAS appliance              │
│                                                              │
│  ┌──────────────┐      ┌──────────────────┐                  │
│  │  CoreNAS Web │─────▶│  CoreNAS Gateway │                  │
│  │  React SPA   │ HTTP │  typed local API  │                  │
│  └──────────────┘      └────────┬─────────┘                  │
│                                 │                             │
│                        ┌────────▼─────────┐                  │
│                        │ Storage backend  │                  │
│                        │ OpenZFS, SMB/NFS, │                  │
│                        │ SMB/NFS, network │                  │
│                        └──────────────────┘                  │
│                                 │ optional adapter            │
│                        ┌────────▼─────────┐                  │
│                        │ Separate TrueNAS │                  │
│                        │ API integration  │                  │
│                        └──────────────────┘                  │
└──────────────────────────────────────────────────────────────┘
```

## Components

### `apps/web`

- React 19 + Vite + TypeScript.
- Plain CSS with design tokens; no component framework lock-in.
- Routes (future): `/`, `/storage`, `/apps`, `/people`, `/network`, `/settings`.
- Current prototype uses `src/data/mock.ts`; the mock module is the seam for the gateway client.
- Accessibility: semantic landmarks, visible focus, keyboard-operable dialogs, reduced-motion support.

### `services/gateway`

Planned responsibilities:

- Authenticate the browser session (local session cookie or bearer token).
- Hold backend or optional TrueNAS adapter credentials server-side.
- Expose a small, stable, typed API (`/api/v1/...`).
- Translate TrueNAS job events into a normalized job stream (`queued`, `running`, `success`, `failed`) with progress and logs.
- Enforce policy: read-only mode, confirmation tokens for destructive operations, audit logging.
- Serve the built web app in production.

Suggested stack: TypeScript + Fastify (or Go if the image footprint matters more). The contract should be independent of the implementation.

### TrueNAS-derived storage platform

- The maintained fork owns the appliance contract for OpenZFS/ZFS, SMB/NFS, disk lifecycle, upgrades, and recovery, while preserving upstream middleware boundaries.
- The first milestone is read-only hardware discovery; production storage changes remain gated by disposable tests.
- CoreNAS uses the TrueNAS middleware APIs and package boundaries rather than reading or writing its internal database directly.
- The Debian live scaffold remains an optional fallback/prototype, not the final storage platform.
- Upstream compatibility is explicit: each CoreNAS release declares its TrueNAS-derived source and supported hardware versions.

## API contract sketch

```text
GET  /api/v1/system                 -> hostname, version, uptime, health
GET  /api/v1/system/metrics         -> cpu, memory, temperature, network
GET  /api/v1/pools                  -> pool summaries
GET  /api/v1/pools/:id/datasets     -> dataset tree
POST /api/v1/pools/:id/datasets     -> create dataset (confirmation token)
GET  /api/v1/apps                   -> installed apps
GET  /api/v1/apps/catalog           -> available apps
POST /api/v1/apps                   -> install app (job)
GET  /api/v1/jobs/:id               -> normalized job status
GET  /api/v1/users                  -> local users
GET  /api/v1/network/interfaces     -> interfaces and addresses
GET  /api/v1/events                 -> server-sent events for UI updates
```

Every mutating endpoint returns `202 Accepted` with a job ID, or `409` with a human-readable conflict. The UI never assumes a mutation completed synchronously.

## Safety model

- **Read-only first.** Phase 1 connects to live systems without write scopes.
- **Confirmation tokens.** Destructive endpoints require a short-lived token issued by a `POST .../confirm` call after the UI explains the impact.
- **No raw shell.** The gateway does not expose a generic command runner. Narrow, typed operations only.
- **Audit trail.** Every mutation records actor, action, target, timestamp, and job ID.
- **Recovery docs.** Pool deletion, encryption, and disk replacement have dedicated runbooks.

## Deployment

Development:

```bash
cd apps/web
npm install
npm run dev
```

Production (planned):

- Gateway serves `apps/web/dist` as static assets.
- systemd unit for the gateway.
- Reverse proxy terminates TLS; gateway binds to loopback.
- Any backend credential is stored in a root-owned file with mode `0600`; the browser never receives it.

## Open questions

- Should the gateway be TypeScript for contributor accessibility, or Go for a single static binary?
- How much of the first-boot flow can be handled before a storage backend is available?
- Which lightweight storage backend can meet the low-end hardware tiers safely?
- How do we represent zvols and snapshots without confusing new users?
- What is the upgrade story when upstream TrueNAS changes its API?
