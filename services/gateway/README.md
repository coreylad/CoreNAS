# CoreNAS Gateway

Status: **working pre-alpha vertical slice**. This is a local, dependency-free
Node gateway with read-only system, network, disk, storage-status, and
installer-plan endpoints. It is not a production backend and does not serve
the web bundle yet.

## Run

From this directory:

    npm test
    npm start

The default bind is 127.0.0.1:8787. Override with CORENAS_HOST and CORENAS_PORT.

## Endpoints

- GET /api/v1/health
- GET /api/v1/system
- GET /api/v1/network/interfaces
- GET /api/v1/disks
- GET /api/v1/storage/status
- POST /api/v1/install/plan

Disk collection uses lsblk JSON in the running appliance. Tests inject fixture
providers and do not inspect host disks.

The installation endpoint produces a non-executable plan only. It requires a
stable target disk identity and backup acknowledgment to produce a review
artifact, but always returns destructive=false and executable=false. It never
partitions, formats, wipes, imports, or creates a pool.

## Storage seam

storage.mjs defines the read-only storage service boundary. Mutations
currently fail closed until a disposable installer and storage safety harness
exists. Future adapters will own OpenZFS/ZFS, SMB/NFS, users/ACLs, health,
updates, rollback, and recovery behind typed services rather than a generic
shell.

## Non-goals

- No generic shell endpoint.
- No target-disk writes or pool creation.
- No TrueNAS runtime dependency; TrueNAS remains research-only.
- No production authentication, persistence, or release claim yet.
