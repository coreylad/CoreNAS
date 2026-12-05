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

Not implemented. The long-term goal is a reproducible image derived from TrueNAS Community Edition with:

- The gateway and web UI installed by default.
- A first-boot wizard that runs before the standard TrueNAS UI.
- An upgrade path that preserves upstream configuration.
- Recovery documentation and signed checksums.
