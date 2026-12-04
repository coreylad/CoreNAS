# 0001 — Gateway runtime: TypeScript or Go?

- **Status:** proposed
- **Date:** 2026-12-04
- **Deciders:** CoreNAS maintainers

## Context

CoreNAS needs a small server that authenticates browser sessions, holds the TrueNAS API credential, normalizes jobs, and serves the built web app. The web UI is TypeScript. The gateway will run on the appliance, where image size and memory matter, but contributor velocity matters more in the first year.

## Options

### A. TypeScript + Fastify

**Pros**

- Shared types and validation schemas with the web app.
- Large contributor pool.
- Fast iteration; easy mocking and contract tests.
- Can reuse the same toolchain as the UI.

**Cons**

- Node runtime adds image size and memory.
- Dependency supply chain is larger.
- Need discipline to keep the API contract independent of Fastify.

### B. Go

**Pros**

- Single static binary; small image; low memory.
- Strong standard library for HTTP and WebSockets.
- Easy cross-compilation for appliance images.

**Cons**

- Contract types must be generated or duplicated.
- Smaller overlap with the web contributor pool.
- Slower early iteration for UI-focused contributors.

## Recommendation

Start with **TypeScript + Fastify** for phases 1–2, behind a typed contract package. Revisit Go if the appliance image footprint or memory becomes a real constraint, or if the gateway grows into a long-running data service.

The contract is the stable part; the runtime is replaceable.

## Consequences

- Add a `packages/contracts` workspace for shared schemas.
- Keep gateway handlers thin; no business logic in route definitions.
- Benchmark the gateway on a 1 GB VM before shipping an image.
