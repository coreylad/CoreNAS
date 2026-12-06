# Architecture

## Goals

CoreNAS is a Debian-native all-in-one NAS appliance, not a control panel for
another product. The architecture separates:

1. **Debian appliance base** — boot, installer, services, updates, recovery, and
   the system boundary.
2. **CoreNAS storage and safety services** — disk discovery, OpenZFS/ZFS,
   SMB/NFS, lifecycle policy, jobs, and destructive-action controls.
3. **CoreNAS gateway and web UI** — a small local API and focused React
   application.

TrueNAS components and APIs may be used as optional compatibility or migration
references, but no CoreNAS boot or installer depends on them.

## Low-end-first product constraint

CoreNAS targets low-end x86_64 mini servers first. The Lenovo ThinkCentre M72e
is the reference target. Every decision must preserve low CPU/RAM use and avoid
assuming ECC, NVMe, hardware RAID, or extra bays. Wired Ethernet and SSD boot
are the baseline.

| Profile | Hardware envelope | Supported ambition |
| --- | --- | --- |
| Storage-backed | Old UEFI x86_64, 8 GiB RAM practical minimum, SSD boot, wired Ethernet, directly attached disks | Debian CoreNAS storage profile after hardware and safety validation |
| Preferred mini-server | UEFI x86_64, 12–16 GiB RAM, SSD boot, wired Ethernet | Full storage-backed appliance with conservative services |
| Constrained lab | 4–8 GiB RAM or unsuitable disk connectivity | UI/gateway-only or read-only demo; not a production storage appliance |

The thresholds are practical targets, not compatibility promises. VMs,
transcoding, and app workloads are disabled by default.

## System context

```text
┌──────────────────────────────────────────────────────────────┐
│                    Debian CoreNAS appliance                 │
│                                                              │
│  ┌──────────────┐      ┌──────────────────┐                  │
│  │  CoreNAS Web │─────▶│  CoreNAS Gateway │                  │
│  │  React SPA   │ HTTP │  typed local API  │                  │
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

The Debian image must boot UEFI x86_64, support a read-only demo mode, and
provide a reproducible build path. The eventual installer is a separate
capability: it must discover stable disk identity, show a backup warning,
require target selection and explicit destructive confirmation, create an
auditable plan, and provide recovery/configuration export.

### apps/web

React + Vite + TypeScript UI. The current prototype uses mock data and is the
seam for the typed gateway client. It does not touch disks or a real pool.

### services/gateway

Planned responsibilities:

- authenticate browser sessions;
- expose a small stable typed API;
- orchestrate typed storage and system jobs;
- enforce read-only mode and confirmation tokens;
- audit mutations; and
- serve the built web app.

The gateway never exposes a generic shell or raw disk operation.

### CoreNAS storage services

CoreNAS will own these boundaries in stages:

- disk discovery, identity, health, and topology;
- OpenZFS/ZFS integration and pool/dataset/snapshot policy;
- SMB/NFS shares and permissions;
- upgrades, rollback, recovery, and configuration export;
- low-end resource policy and hardware compatibility.

Each service begins read-only and is tested in disposable VMs and on spare
hardware before writes are enabled.

### Optional TrueNAS compatibility layer

A separate adapter may read TrueNAS APIs or assist migration from TrueNAS
systems. It is not required to boot, install, or operate the Debian appliance.
TrueNAS build repositories and historical manifests remain research evidence only.

## Safety model

- **Read-only first.** Hardware and pool state are inspected before writes.
- **Stable identity.** Disk model, serial, size, transport, and health are shown.
- **Explicit destruction.** Backup acknowledgment, target selection, and a
  second confirmation are mandatory before partitioning or formatting.
- **No raw shell.** Only narrow typed operations are exposed.
- **Audit trail.** Mutations record actor, action, target, time, and job ID.
- **Recovery.** Encryption, pool deletion, disk replacement, upgrade, and
  rollback each require documented recovery paths.

## Deployment

Development:

```bash
cd apps/web
npm install
npm run dev
```

Production is planned around a Debian system service, a loopback-bound gateway,
and a local static web bundle. Backend credentials, if any, remain root-owned
and never reach the browser.

## Open questions

- Should the gateway be TypeScript or Go for the target footprint?
- Which OpenZFS/ZFS packaging and kernel support can be maintained on Debian?
- How should SMB/NFS identity and permissions map to the UI?
- What upgrade and rollback mechanism works on old SSD boot devices?
- Which TrueNAS migration/API capabilities are useful without becoming runtime
  dependencies?
