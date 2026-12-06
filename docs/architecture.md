# Architecture

## Product direction

CoreNAS is an independent, Debian-native all-in-one NAS appliance, not a
control panel for another product. The long-term product owns boot and
installer safety, storage lifecycle, OpenZFS/ZFS, SMB/NFS, upgrades, recovery,
and the gateway/UI. TrueNAS is optional research, compatibility, and migration
input; it is not the base OS or a runtime dependency.

The current repository is a pre-alpha foundation, not a feature-complete
release. The gateway and UI already provide a working read-only vertical slice;
storage writes, sharing, upgrades, rollback, and recovery remain gated behind
later proof.

## Low-end-first constraint

CoreNAS targets old x86_64 mini servers first. The Lenovo ThinkCentre M72e is
the reference target. Every decision must preserve low CPU/RAM use and avoid
assuming ECC, NVMe, hardware RAID, or extra bays. Wired Ethernet and SSD boot
are the baseline.

| Profile | Hardware envelope | Supported ambition |
| --- | --- | --- |
| Storage-backed | Old UEFI x86_64, 8 GiB RAM practical minimum, SSD boot, wired Ethernet, directly attached disks | CoreNAS storage profile after safety validation |
| Preferred mini-server | UEFI x86_64, 12–16 GiB RAM, SSD boot, wired Ethernet | Full storage-backed appliance with conservative services |
| Constrained lab | 4–8 GiB RAM or unsuitable disk connectivity | UI/gateway-only or read-only demo; not a storage release |

These are practical targets, not compatibility promises. VMs, transcoding, and
app workloads are disabled by default.

## System context

```text
┌──────────────────────────────────────────────────────────────┐
│                    Debian CoreNAS appliance                 │
│                                                              │
│  ┌──────────────┐      ┌──────────────────┐                  │
│  │  CoreNAS Web │─────▶│  CoreNAS Gateway │                  │
│  │  React SPA   │ HTTP │  local typed API  │                  │
│  └──────────────┘      └────────┬─────────┘                  │
│                                 │                             │
│                        ┌────────▼─────────┐                  │
│                        │ CoreNAS services │                  │
│                        │ ZFS, SMB/NFS,     │                  │
│                        │ disks, updates,   │                  │
│                        │ recovery          │                  │
│                        └───────────────────┘                  │
└──────────────────────────────────────────────────────────────┘
             optional TrueNAS adapter / migration tooling
```

## Components

### Debian base and installer

The image must boot UEFI x86_64 and support a reproducible read-only validation
mode. The eventual installer is a separate capability: it must discover stable
disk identity, show a backup warning, require target selection and explicit
destructive confirmation, create an auditable plan, and provide recovery and
configuration export. The current ISO does not cross this boundary.

### apps/web

React + Vite + TypeScript UI. Overview, Network, Storage, and Settings consume
live gateway data in the current slice. Other screens may still contain
transitional mock data. The browser never touches disks or storage tools.

### services/gateway

The current gateway is a dependency-free Node ESM service that:

- serves the built UI with safe static-path handling;
- exposes health, capabilities, system, network, disk, storage, import, audit,
  job, session, and plan-only installer routes;
- provides loopback bootstrap and optional bearer-token authentication;
- persists hashed local bootstrap configuration;
- reports fail-closed OpenZFS capability and read-only pool/dataset status; and
- keeps mutations, generic shell, and target-disk access unavailable.

This is foundation code. Production identity/roles, CSRF, token rotation,
durable audit, and a complete service supervisor remain open work.

### CoreNAS storage services

CoreNAS will own these boundaries in stages:

- disk discovery, stable identity, health, and topology;
- OpenZFS/ZFS pool, dataset, snapshot, import, and replacement policy;
- SMB/NFS shares and permissions;
- upgrades, rollback, recovery, and configuration export; and
- low-end resource policy and hardware compatibility.

Each service begins read-only and is tested in disposable VMs and on spare
hardware before writes are enabled.

### Optional TrueNAS compatibility layer

A separate adapter may read TrueNAS APIs or assist migration from TrueNAS
systems. It is not required to boot, install, or operate the Debian appliance.
TrueNAS builders, middleware repositories, and historical manifests remain
research evidence only.

## Safety model

- **Read-only first.** Hardware and pool state are inspected before writes.
- **Stable identity.** Disk model, serial, size, transport, and health are shown.
- **Explicit destruction.** Backup acknowledgment, target selection, and a
  second confirmation are mandatory before partitioning or formatting.
- **No raw shell.** Only narrow typed operations are exposed.
- **Audit trail.** Mutations must record actor, action, target, time, and job ID.
- **Recovery.** Encryption, pool deletion, disk replacement, upgrade, and
  rollback each require documented recovery paths.

## Deployment and verification

Development:

```bash
npm --prefix apps/web run build
npm --prefix services/gateway test
npm --prefix services/gateway run test:harness
node services/gateway/server.mjs
```

The gateway defaults to loopback. The Debian ISO workflow is a temporary
inventory-only validation artifact published as a pre-alpha GitHub release;
it is not the official feature-complete product. Release versioning stays
`0.x.y-pre-alpha.n` until the owner authorizes v1.

## Open questions

- Which Debian kernel/userspace/OpenZFS packaging can be maintained on old CPUs?
- How should SMB/NFS identity, ACLs, and recovery map to the UI?
- What upgrade and rollback mechanism works on old SSD boot devices?
- Which health, SMART, controller, and disk-replacement signals are reliable?
- Which TrueNAS migration/API capabilities are useful without runtime coupling?
- Should the gateway later move from dependency-free Node to Go after measured
  footprint data, rather than assumption?
