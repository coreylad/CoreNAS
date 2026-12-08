# CoreNAS execution roadmap

CoreNAS is a Debian-native, low-end-first NAS appliance. The Lenovo
ThinkCentre M72e is the reference target. Storage-backed work targets 8 GiB
RAM as a practical minimum and 12–16 GiB as preferred, with low CPU/RAM use,
wired Ethernet, and SSD boot. 4–8 GiB systems remain UI/gateway-only or
constrained lab targets until a lighter backend exists.

The Debian image, installer, runtime, and release process are self-contained.

## Current release boundary

The pre-alpha.4 image is an installer and read-only gateway prototype. Its
builder selects a kernel from the build host and copies BusyBox, tools and
libraries into the image; it is not a package-managed Debian installed system.
Debian/systemd packaging is the product direction, not an implemented fact.
QEMU verified UEFI installation, reboot and authenticated UI/health access;
BIOS boot displays a UEFI-required refusal. VMware Player and physical hardware
remain unverified. Administrator onboarding, pool creation and SMB publication
are not complete. Do not describe this release as a working NAS.

## Current product priority

Ship a real Debian-based NAS distribution for older x86_64 hardware, with the
ThinkCentre M72e as the reference system. Build the user-facing path from
first boot and administrator setup through storage, SMB sharing and reboot
persistence; follow with NFS, apps, updates, backups and recovery. Hardware
validation is a product milestone, not a substitute for product functionality.

Actual disk operations require explicit identity checks, backup acknowledgement
and destructive confirmation. Automated builds and CI must not write host block
devices; isolated tests reduce risk but do not replace real hardware validation.
Publish only pre-alpha releases, with behavior and compatibility stated honestly.

## Product experience target

The feature-complete pre-alpha product is a local, approachable appliance with
these user-facing areas:

- guided first boot and administrator setup;
- Overview with trustworthy health, capacity, alerts, jobs, and service status;
- Storage with pools, datasets, snapshots, disk health, and recovery actions;
- Shared folders with clear users, groups, permissions, and protocol status;
- Apps with a curated catalogue, resource limits, persistent-data visibility,
  updates, rollback, and removal safeguards;
- People, Network, Settings, audit, backup, and recovery workflows; and
- local operation without a mandatory cloud account.

These are product requirements, not current implementation claims. The current
UI provides the shell plus several live read-only integrations; the remaining
areas stay staged until their backend and safety tests exist.

## How to read this roadmap

Every phase has:

- **Dependencies:** prerequisites that must be complete first.
- **Proof:** the smallest evidence required; prose or an untested mock is not
  completion.
- **Exit:** a concrete gate before the next phase starts.

No phase authorizes target-disk writes by itself. Destructive behavior requires
the separate installer safety gate in Phase 3.

## Now — foundation toward the feature-complete pre-alpha product

### Now 1: Keep the repository honest

Status: **in progress**

- Keep Debian as the only active product base and installer direction.
- Document the gateway as a working read-only vertical slice, not a placeholder.
- Label the remaining mock UI surfaces honestly; they are not the
  feature-complete product.
- Extend CI beyond the web build to run gateway tests, fixture harness tests,
  documentation checks, shell syntax, and non-destructive Debian checks.
- Keep every release at `0.x.y-pre-alpha.n`; stable releases are not authorized.

**Dependencies:** repository and decision 0007.

**Proof/tests:** web build; gateway tests and disposable fixture harness;
bash -n for scaffold scripts; `deploy/debian/build.sh --check`; `git diff --check`; the release workflow remains pre-alpha and no storage writes are enabled.

**Exit:** CI and local checks distinguish a working read-only foundation from a
buildable, installable, or feature-complete NAS.

### Now 2: Reproducible installer artifact

Status: **in progress**

- Use a disposable Debian build VM, not the Gateway.
- Produce a UEFI x86_64 installer ISO with the UI, the local gateway, and the
  installer engine. Target behaviour: the artifact boots in isolated
  QEMU/OVMF and installs to a selected disk only after the disk-identity
  display, backup acknowledgment, and second confirmation.
- Capture input versions, resource measurements, file manifest, and checksums.
- Publish verified installer builds as pre-alpha releases; state which product
  features and hardware remain unverified.

**Dependencies:** Now 1; operator-provided Debian build toolchain;
disposable VM with capacity recorded before build.

**Proof/tests:** build log and manifest; UEFI boot in a disposable VM;
scripted install to a disposable disk image; boot of the installed disk;
a before/after disk inventory outside the selected target shows no change.

**Exit:** a disposable VM boots the installer and installs to an explicitly
selected disposable disk without touching any other block device.

### Now 3: Read-only gateway vertical slice

Status: **in progress** — the gateway now serves the built UI with persistent
local auth and live read-only system data; production identity/session
management and storage ownership remain.

- [x] Implement a dependency-free local Node gateway with health, system,
      network, disk, and storage-status endpoints.
- [x] Add fixture-backed contract tests without inspecting host disks.
- [x] Add an installer plan endpoint that requires disk identity and backup
      acknowledgment but always returns non-executable, destructive=false.
- [x] Add a read-only storage service seam that fails closed for mutations.
- [x] Add OpenZFS capability detection, read-only pool/dataset status,
      import-scan blocking, audit entries, and a fixture-only harness.
- [x] Add authenticated health and stable host identity endpoints with explicit
      read-only disk-health semantics.
- [x] Add bearer-token authentication when configured, otherwise enforce
      loopback-only access.
- [x] Persist a hashed first-boot admin token and issue HttpOnly session cookies.
- [x] Serve the built web app from the gateway process with safe path handling.
- [x] Expose capabilities and an empty safe job surface so the UI can detect
      read-only/plan-only behavior.
- [x] Integrate live network, disk inventory, storage policy, and capability
      data into the Network, Storage, Settings, and Overview views.
- [ ] Add production identity/session management, token rotation, and CSRF
      protection.

**Dependencies:** Now 1; no storage backend is required.

**Proof/tests:** services/gateway npm test and test:harness; injected fixture
providers; bearer 401 behavior; capability response; Vite proxy/build; no
write endpoint, generic shell, partition, format, wipe, or pool operation.

**Exit:** the UI can obtain real read-only system/inventory data through a
documented local API without exposing credentials or disk mutation.

## Next — ownership, installer safety, and storage

### Next 1: Complete read-only appliance services

- [x] Establish the initial disk, network, and system inventory service seam.
- [x] Add OpenZFS capability detection and read-only pool/dataset status.
- [x] Wire live backend status into the Storage view.
- [x] Add health, stable host identity, and fixture-backed disk health fields;
      SMART probing remains explicitly disabled.
- [x] Add read-only UEFI/legacy/unknown firmware evidence and richer disk
      identity fields: path, model, serial, WWN, transport, size, and partition
      relationship, with unknown values explicit.
- [ ] Enumerate operator-provided /dev/disk/by-id paths and add firmware-mode
      support-matrix evidence.
- [ ] Define Debian package/service boundaries and disable VMs, transcoding,
      and apps by default.
- [ ] Define standard migration/import formats without adding an external
      appliance runtime dependency.

**Dependencies:** Now 2 and Now 3; the current gateway slice is not sufficient
for production installation or storage management.

**Proof/tests:** ten gateway/fixture tests; disposable fixture harness;
health/identity/firmware and disk-identity assertions; M72e inventory capture
remains pending; migration tests use documented local fixtures only.

**Exit:** a lab user can inspect a Debian CoreNAS system and its disks without
any write-capable endpoint enabled.

### Next 2: Installer safety boundary

- Show stable disk identity before presenting any installation action.
- Require backup acknowledgment, explicit target selection, and a second
  destructive confirmation.
- Generate an auditable installation plan before partitioning or formatting.
- Provide configuration export, recovery mode, and an interrupted-install
  path.
- Keep a dry-run planner and simulator separate from real block-device code.

**Dependencies:** Next 1; disposable VM snapshots; test fixtures for missing
serials, USB disks, duplicate models, and degraded health.

**Proof/tests:** automated planner tests; UI/API confirmation tests; disposable
VM install simulation; negative tests prove that omitted confirmation cannot
reach a write operation.

**Exit:** the installer can explain and simulate a complete plan while all
destructive operations remain disabled by default.

### Next 3: Storage-backed Debian profile

- [ ] Select and validate Debian kernel/userspace/OpenZFS packaging strategy.
- [x] Implement OpenZFS/ZFS capability/status discovery with fixture coverage.
- [ ] Implement pool/dataset/snapshot mutations only after the disposable
      VM/loopback safety harness proves them safe.
- Add SMB/NFS shares, permissions, quotas, and job progress.
- Define encryption, replacement, import, and recovery behavior before
  enabling destructive UI actions.

**Dependencies:** Next 1 and Next 2; disposable VM test matrix; spare disks;
documented backup and recovery procedure.

**Proof/tests:** disposable VM pool tests; import/export and reboot tests;
SMB/NFS interoperability tests; interruption and recovery tests; no test uses
the Gateway host or irreplaceable data.

**Exit:** a spare-disk or disposable-VM system can create and recover a tested
share through CoreNAS with an auditable job and no undocumented shell steps.

## Later — lifecycle and low-end release gates

### Later 1: M72e hardware validation

- Confirm BIOS/UEFI mode, CPU feature set, RAM, SATA/USB topology, and SSD boot.
- Validate the RTL8111/8168/8211/8411 wired NIC, link stability, and reboot.
- Check SMART visibility, USB enclosure behavior, controller mode, thermals,
  and disk health.
- Treat the single 3 TB USB disk as non-redundant lab storage only; never use
  it for irreplaceable production data.
- Record exact supported/unsupported combinations rather than claiming that
  every M72e variant is supported.

**Dependencies:** Next 1–3; spare/replaceable media; confirmed backup; no
installer test on the existing disks without explicit separate authorization.

**Proof/tests:** repeatable cold/warm boot matrix; network soak; disk
disconnect/reconnect observation; SMART and recovery logs; before/after disk
identity evidence.

**Exit:** the reference M72e has a documented support profile and known
failure modes, with no unreviewed destructive test.

### Later 2: Upgrades, rollback, and recovery

- Implement signed/versioned Debian appliance updates.
- Test interrupted upgrades, failed boot, rollback, config restore, pool import,
  disk replacement, and recovery-mode networking.
- Publish release manifests, checksums, support matrix, and runbooks.

**Dependencies:** stable storage services and installer boundary; disposable
VM snapshots; M72e support profile.

**Proof/tests:** fault-injection VM runs and recovery drills; upgrade/rollback
logs; restored configuration and share verification.

**Exit:** a release can be upgraded or recovered without silently losing
configuration or storage access.

### Later 3: Low-end release

- Define the 4–8 GiB constrained mode and its explicit non-storage guarantees.
- Measure idle/peak RAM, CPU, boot time, and disk footprint on the M72e.
- Disable or omit features that exceed the supported resource envelope.
- Establish signed artifacts, reproducible build records, security response, and
  a clear no-production-data warning until the release gate passes.

**Dependencies:** all earlier phases and lifecycle proof.

**Proof/tests:** resource-budget runs on 8 GiB and 12–16 GiB profiles; UEFI boot;
storage/recovery regression suite; documented security and support review.

**Exit:** an installable Debian CoreNAS release is safe to evaluate on spare
low-end hardware and its limits are visible before installation.

## Next three concrete engineering tasks

1. **Add CI contract checks:** run gateway tests, the apps/web build, scaffold
   shell syntax, deploy/debian/build.sh --check, and git diff --check in a
   dedicated non-destructive job; keep all image builds manual.
2. **Build the disposable ZFS harness:** validate loopback/VM-backed pool and
   import fixtures without exposing host block devices, then capture safety
   evidence before considering any mutation endpoint.
3. **Replace storage mock surfaces:** consume live pool/dataset status in the UI
   and add a read-only job/audit view before enabling any storage mutation.


## Non-goals for v1

- Depending on an external appliance or vendor middleware.
- A generic shell or unsafe automatic disk handling.
- Kubernetes orchestration or a cloud control plane.
- Supporting every legacy NAS release or every old mini-server.
