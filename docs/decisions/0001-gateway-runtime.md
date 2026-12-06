# 0001 — Gateway runtime

- **Status:** accepted and implemented as a foundation; revisit after footprint measurements
- **Date:** 2026-12-04 (updated 2026-12-06)
- **Deciders:** CoreNAS maintainers

## Context

CoreNAS needs a small local server that authenticates browser sessions, owns
local configuration, normalizes jobs, serves the built web app, and exposes
narrow storage/system APIs. It runs on old mini-server hardware, so memory and
supply-chain footprint matter, but early contributor velocity matters too.

## Decision

Start with **dependency-free Node.js ESM using the built-in HTTP/runtime APIs**.
The current gateway in `services/gateway` implements this choice. It serves
the built UI, provides session/bootstrap and optional bearer authentication,
and exposes read-only system, network, disk, capability, storage, audit, job,
and installer-plan routes.

The API contract is the stable part. A later move to Go or a typed framework is
allowed only after measured resource data and a migration plan; it must not
change safety semantics or introduce a generic shell.

## Why this first

- No framework dependency is needed for the initial appliance slice.
- The built-in APIs are enough for the local HTTP contract and fixture tests.
- A small dependency surface is useful on low-end Debian targets.
- The web app remains independently built with TypeScript/Vite.

## Consequences

- Keep route handlers thin and storage work behind typed service modules.
- Maintain fixture-backed tests and a disposable harness instead of probing host
  disks in CI.
- Track RAM/CPU/startup measurements on the M72e and disposable VMs.
- Add production identity/roles, CSRF, token rotation, durable audit, and
  supervisor integration before calling the gateway production-ready.
- Reconsider Go or a framework only when measurements justify the migration.
