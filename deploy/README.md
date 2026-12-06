# Deployment notes

CoreNAS is a Debian-native pre-alpha appliance in active development. The
current deployment artifacts prove boot, UI, gateway, and read-only inventory
contracts; they are not yet a production installer or storage release.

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

## Debian validation image

The active image path is [`debian/`](debian/). Run:

```bash
deploy/debian/build.sh --check
deploy/debian/build.sh --stage
```

The explicit ISO build produces a temporary UEFI x86_64 inventory/demo image
under ignored build output. The GitHub workflow uploads the ISO, manifest, and
SHA-256 file to a pre-alpha release; no binary belongs in the repository. The
image intentionally has no partitioner, OpenZFS/ZFS write path, SMB/NFS,
installer, or recovery implementation.

No image command touches a target disk. A release must include its inputs,
manifest, checksum, architecture, and the explicit pre-alpha/demo limitation.

## Legacy/reference image notes

[`image/`](image/) records historical TrueNAS metadata and safe verification
helpers only. TrueNAS SCALE/CORE source, middleware, ISO, and build systems are
not CoreNAS dependencies. The product is not a TrueNAS product and does not
redistribute upstream release artifacts.

See the [M72e target profile](../docs/deployment/lenovo-thinkcentre-m72e.md),
[roadmap](../docs/roadmap.md), and [Debian-native decision](../docs/decisions/0007-debian-native-appliance-direction.md).
