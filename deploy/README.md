# Deployment notes

CoreNAS is a Debian-native pre-alpha appliance in active development. The
current deployment path is the UEFI x86_64 installer ISO; storage sharing,
updates, and recovery services remain staged behind the roadmap safety gates.

## Local UI and gateway

```bash
npm --prefix apps/web ci
npm --prefix apps/web run build
npm --prefix services/gateway test
node services/gateway/server.mjs
```

The gateway serves the built UI and local API on `127.0.0.1:8787` by default.
It exposes session/bootstrap or configured bearer authentication and fail-closed
read-only capabilities. See [services/gateway/README.md](../services/gateway/README.md).

## Intended appliance layout

```text
/opt/corenas/
├── gateway/             # CoreNAS gateway bundle
├── web/                 # built static UI
└── config/              # root-owned CoreNAS configuration

/etc/systemd/system/corenas-gateway.service
```

A future LAN deployment needs an explicit reverse-proxy/TLS decision. The
browser must never receive a storage or upstream API credential.

## Installer ISO

The active image path is [`debian/`](debian/). Run:

```bash
deploy/debian/build.sh --check
deploy/debian/build.sh --build
```

The build targets a UEFI x86_64 installer ISO under ignored build output; end-to-end installation is not yet verified. The
installer writes to a disk only after the user selects the target disk,
acknowledges a verified backup, and confirms the installation a second time.
The GitHub workflow uploads the ISO, manifest, and SHA-256 file only after the
release contract passes; no binary belongs in the repository.

No image command touches a host disk. A release must include its inputs,
manifest, checksum, and architecture.

See the [M72e target profile](../docs/deployment/lenovo-thinkcentre-m72e.md),
[roadmap](../docs/roadmap.md), and [Debian-native decision](../docs/decisions/0007-debian-native-appliance-direction.md).
