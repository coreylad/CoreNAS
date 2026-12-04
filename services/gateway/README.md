# CoreNAS Gateway

**Status: placeholder.** The web prototype does not call a gateway yet; it uses mock data.

The gateway is the only process that will talk to TrueNAS middleware. Its job is to make the browser's API small, typed, and safe.

## Planned responsibilities

- Authenticate the CoreNAS browser session.
- Hold the TrueNAS API credential server-side.
- Expose `/api/v1/...` endpoints for system, storage, apps, people, network, and jobs.
- Normalize TrueNAS job events into a single progress model.
- Enforce confirmation tokens for destructive operations.
- Write an audit record for every mutation.
- Serve the built web app in production.

## Non-goals

- Reimplementing ZFS or TrueNAS middleware.
- A generic shell endpoint.
- Direct database access.
- Letting the browser hold an upstream API key.

## Contract sketch

See [`../../docs/architecture.md`](../../docs/architecture.md) and [`../../docs/truenas-integration.md`](../../docs/truenas-integration.md).

## Runtime decision

Open. The current candidates are:

- **TypeScript + Fastify** — fastest contributor onboarding, shared types with the web app, larger runtime image.
- **Go** — single static binary, small image, strong concurrency; separate contract types.

The decision will be recorded in `docs/decisions/`.
