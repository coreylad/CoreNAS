# Optional TrueNAS compatibility notes

CoreNAS is an independent Debian-native appliance. This document records
optional API, compatibility, and migration notes only. TrueNAS is not a
CoreNAS runtime, installer, or build dependency, and CoreNAS is not a TrueNAS
product.

The current CoreNAS gateway uses local auth/session and read-only services. No
TrueNAS credential is required for normal development or operation. If a future
adapter is added, it must be isolated behind capabilities, keep credentials
server-side, and never replace the Debian storage contract.

## Candidate API surfaces

### REST

- Base: `https://<host>/api/v2.0`
- Auth: `Authorization: Bearer <api-key>` for API keys; session cookies for the web UI.
- Useful research endpoints include `system/info`, `system/health`,
  `pool`, `pool/dataset`, `sharing/smb`, `sharing/nfs`, `user`,
  `group`, `network/interface`, `core/get_jobs`, `core/get_job`, and
  `alert/list`.

### WebSocket JSON-RPC

- URL: `wss://<host>/websocket`
- Candidate source for events and job progress.
- Authentication and event names vary by release and must be probed, not
  assumed.

## Compatibility policy

TrueNAS API and app schemas change between major releases. A future adapter
must publish a tested matrix per CoreNAS release and probe capabilities at
startup. It must degrade gracefully when a capability is absent.

| CoreNAS | TrueNAS Community Edition | Status |
| --- | --- | --- |
| 0.x pre-alpha | None required | Research/migration adapter not yet a product dependency |

Do not label a TrueNAS host as a supported CoreNAS appliance without a separate
hardware, API, security, and recovery test record.

## Authentication and secrets

- CoreNAS local sessions and bearer tokens are documented in
  [the gateway README](../services/gateway/README.md).
- A future upstream API key must be stored server-side with restrictive
  permissions and never sent to the browser or committed.
- Scope any upstream credential to the minimum read-only capability first.
- OIDC/passkeys and durable roles are CoreNAS roadmap work, not supplied by
  this research note.

## Jobs and mutations

TrueNAS mutations may return a job ID. If an adapter is ever implemented, it
must normalize jobs behind CoreNAS capability checks and preserve the same
confirmation, audit, and recovery contract as native Debian services. This
example is documentation only, not a current endpoint:

```json
{
  "id": "corenas-job-123",
  "kind": "pool.create",
  "state": "running",
  "progress": 42,
  "message": "Creating vdev"
}
```

The current CoreNAS `/api/v1/jobs` surface is empty/read-only and does not
proxy TrueNAS jobs.

## Research checklist

- [ ] REST/WebSocket coverage for the required read-only state.
- [ ] Job progress, failure, cancellation, and reboot behavior.
- [ ] API-key permissions for read-only versus admin operations.
- [ ] TLS certificate handling for local access.
- [ ] Version skew and middleware-startup behavior.
- [ ] Migration import/export and recovery evidence.
- [ ] Licensing, attribution, trademark, and security-maintenance review.

## Boundary

Never ship a silent shell command as a substitute for an upstream API. If CoreNAS
needs a capability TrueNAS does not expose, isolate the workaround behind a
feature flag and document why it cannot be native. Normal Debian development
must not clone, build, or download TrueNAS artifacts.
