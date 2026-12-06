# Deployment notes

The prototype is a static web app. Nothing here is production-ready yet.

## Local

```bash
cd apps/web
npm install
npm run dev
```

## Static build

```bash
cd apps/web
npm run build
# serve dist/ with any static server
```

## Planned appliance layout

```text
/opt/corenas/
├── gateway/             # CoreNAS gateway binary or bundle
├── web/                 # built static UI
└── config/
    └── truenas.key      # root-owned, mode 0600

/etc/systemd/system/corenas-gateway.service
```

The gateway should bind to `127.0.0.1:8787`; a reverse proxy handles TLS and exposes the UI on the LAN. The TrueNAS API key must never be served to the browser.

For the current low-power hardware target, see the [Lenovo ThinkCentre M72e
target profile](../docs/deployment/lenovo-thinkcentre-m72e.md). It is a
planning profile only; collect the target's exact hardware inventory before
building an image or choosing a pool layout.

## Image build

The current non-destructive build scaffold is in [`image/`](image/). Run
`deploy/image/build.sh --check` to validate the UEFI x86_64 target contract.
It does not produce an ISO yet and never touches block devices. The recommended
architecture is documented in
[`docs/decisions/0002-installer-architecture.md`](../docs/decisions/0002-installer-architecture.md):
use the Debian-native CoreNAS appliance as the storage base; keep TrueNAS
as an optional compatibility and migration reference
after the gateway exists.

The eventual reproducible image should include:

- The gateway and web UI installed by default.
- First-boot hardware discovery before any write path is enabled.
- Explicit disk identity and confirmation before partitioning or pool creation.
- An upgrade path that preserves upstream configuration.
- Recovery documentation, manifests, and signed checksums.
