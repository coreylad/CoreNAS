# Optional TrueNAS compatibility notes

CoreNAS is a Debian-native appliance. This document records an optional API,
compatibility, and migration adapter; TrueNAS is not a CoreNAS runtime or
installer dependency.

## API surfaces

### REST

- Base: `https://<host>/api/v2.0`
- Auth: `Authorization: Bearer <api-key>` for API keys; session cookies for the web UI.
- Useful endpoints:
  - `system/info`
  - `system/health`
  - `pool`
  - `pool/dataset`
  - `sharing/smb`
  - `sharing/nfs`
  - `user`
  - `group`
  - `app`
  - `network/interface`
  - `core/get_jobs`
  - `core/get_job`
  - `alert/list`

### WebSocket JSON-RPC

- URL: `wss://<host>/websocket`
- Used for real-time events and job progress.
- Authentication is a JSON-RPC `auth.login` call, or an API key depending on version.
- Event subscription examples: `collection_update`, `job`, `alert`.

## Version compatibility

TrueNAS API and app schemas change between major releases. CoreNAS will declare a compatibility matrix per release:

| CoreNAS | TrueNAS Community Edition | Notes |
| --- | --- | --- |
| 0.1.x | 25.04+ (planned) | Read-only dashboard |

Do not assume an endpoint exists. Probe capabilities at startup and degrade the UI gracefully.

## Authentication and secrets

- The gateway stores the TrueNAS API key in a root-owned file (`0600`), never in the browser.
- The browser receives a CoreNAS session, not the upstream key.
- Future: OIDC / passkeys for CoreNAS login; TrueNAS remains the source of truth for local users.
- API keys should be scoped to the minimum required role. Read-only mode uses a read-only key.

## Jobs and mutations

TrueNAS mutations often return a job ID. CoreNAS normalizes them:

```json
{
  "id": "corenas-job-123",
  "kind": "pool.create",
  "state": "running",
  "progress": 42,
  "message": "Creating vdev",
  "startedAt": "2026-12-04T22:00:00Z",
  "links": { "self": "/api/v1/jobs/corenas-job-123" }
}
```

The UI must not poll aggressively. Prefer WebSocket events with a slow REST fallback.

## Things to verify on real hardware

- [ ] REST vs WebSocket coverage for pool creation and dataset deletion.
- [ ] How job progress is reported for long scrubs and replications.
- [ ] Whether app installs can be fully driven through the API.
- [ ] API key permissions for read-only vs admin.
- [ ] Behavior when the middleware is starting or degraded.
- [ ] TLS certificate handling for local access.
- [ ] Upgrade events and API compatibility across releases.

## Upstream contribution policy

If CoreNAS needs a capability TrueNAS does not expose:

1. Check the upstream API and issue tracker.
2. Open a focused upstream feature request.
3. If a workaround is unavoidable, isolate it behind a documented adapter and a feature flag.
4. Never ship a silent shell command as a substitute for an API.
