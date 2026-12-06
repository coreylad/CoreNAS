# CoreNAS Gateway

Status: **working pre-alpha read-only vertical slice**. The gateway is a small,
dependency-free Node ESM service that serves the built React UI and a local API.
It is not a production NAS backend and it does not enable storage writes.

## Run

From the repository root:

```bash
npm --prefix services/gateway test
npm --prefix services/gateway run test:harness
npm --prefix apps/web run build
node services/gateway/server.mjs
```

The default bind is `127.0.0.1:8787`. Override it with `CORENAS_HOST` and
`CORENAS_PORT`. Set `CORENAS_API_TOKEN` to require bearer-token or session
authentication; without it, bootstrap is loopback-only. Set
`CORENAS_CONFIG_PATH` to choose the local configuration path.

## Current API

Authenticated routes include:

- `GET /api/v1/health`
- `GET /api/v1/capabilities`
- `GET /api/v1/session`
- `GET /api/v1/system`
- `GET /api/v1/network/interfaces`
- `GET /api/v1/disks`
- `GET /api/v1/storage/status`
- `GET /api/v1/storage/imports`
- `GET /api/v1/audit`
- `GET /api/v1/jobs`
- `POST /api/v1/install/plan`

Session helpers are `GET /api/v1/session/bootstrap`,
`POST /api/v1/session/login`, and `POST /api/v1/session/logout`.
The built UI is served for non-API paths with safe path handling.

Capabilities currently report storage as read-only, installer as plan-only,
jobs as empty, and destructive operations as false. Disk collection uses
read-only system providers; tests inject fixtures and do not inspect host disks.

## Storage boundary

The OpenZFS adapter detects `zpool` and `zfs`, reports capability and
read-only pool/dataset status, and refuses success when tools are unavailable.
Import inspection is blocked unless an explicit disposable fixture harness is
used. Storage mutations currently fail closed. No route partitions, formats,
wipes, imports, creates pools, or changes datasets.

The installer endpoint produces a non-executable plan only. Future storage
services must remain typed and narrow rather than exposing a generic shell.

## Authentication status

Local configuration stores a hashed bootstrap token with restrictive file
permissions. Sessions use HttpOnly, SameSite cookies. This is foundation code,
not production identity management: CSRF protection, durable roles, token
rotation, TLS deployment, and a durable audit trail remain open work.

## Non-goals of this slice

- No production installer or release claim.
- No target-disk writes, pool creation, SMB/NFS mutation, or recovery workflow.
- No TrueNAS runtime dependency; TrueNAS remains research/compatibility input.
- No generic shell endpoint.

See [docs/roadmap.md](../../docs/roadmap.md) for the gates before feature-complete
pre-alpha storage behavior.
