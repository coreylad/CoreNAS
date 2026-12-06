# TrueNAS-derived CoreNAS fork baseline

## Decision

The complete CoreNAS NAS product will be a maintained TrueNAS-derived fork if
that path remains technically and operationally viable. The Debian live/demo
scaffold remains useful as a fallback, recovery/prototyping path, and isolated
UI/hardware test image, but it is no longer the final product assumption.

The realistic starting point is the public `truenas/scale-build` tag
**TS-25.10.8** at commit `453acc8fddacf20c82a509a0177730e9479d49af`, paired
with the supplied TrueNAS SCALE Community Edition 25.10.8 ISO metadata. This
is a reproducible historical baseline, not a claim that the public builder is
currently supported. Its README says the build system moved to internal
infrastructure and lists a substantial build host: supported Debian, Python
3.11+, 20 GB RAM, and at least 15 GB free disk, plus debootstrap, squashfs,
rsync, archive tools, and related packages.

Do not start by cloning or building on the Gateway. Create a separate,
throwaway build host/VM and pin every source repository, tag/commit, package
input, signing key, and output checksum before adapting it for CoreNAS.

## Why this baseline

- It matches the already pinned 25.10.8 installer/version family rather than
  mixing an arbitrary old builder with a newer ISO.
- It contains the historical SCALE build stages for package checkout, Debian
  package creation, update generation, and ISO assembly.
- It gives CoreNAS an upstream storage foundation instead of immediately
  owning ZFS, SMB/NFS, disk lifecycle, boot, upgrades, and recovery from zero.

The public builder is not enough on its own: its source checkouts and internal
build infrastructure must be reconstructed, audited, and maintained. The
middleware repository's Debian packaging also depends on a broad TrueNAS
appliance ecosystem, so this is a fork-and-maintain project, not a small UI
customization.

## What CoreNAS must maintain or verify

1. **Storage:** OpenZFS/ZFS versions, pool import/export, scrubs, snapshots,
   replication, encryption, disk replacement, SMART, controller/HBA behavior,
   alerts, and data-loss recovery.
2. **Services:** SMB/NFS, identity, ACLs, permissions, networking, SSH, jobs,
   audit logs, and the CoreNAS gateway/UI integration.
3. **Boot and installer:** UEFI x86_64 boot, partitioning, upgrade-safe layout,
   stable disk identity, recovery media, configuration export, and an explicit
   no-write/demo mode.
4. **Upgrades:** upstream security fixes, kernel/ZFS/middleware compatibility,
   rollback, migrations, and reproducible release artifacts.
5. **Hardware:** low-end CPU/RAM limits, Realtek NICs, SATA/USB controllers,
   absent ECC/NVMe/RAID/extra bays, and a tested Lenovo M72e profile.

The first release must not enable pool creation or disk writes by default. A
future install flow must show stable disk identity, backup warnings, target
selection, a second destructive confirmation, an audit plan, and recovery
options.

## Low-memory build profile

The historical TS-25.10.8 README requires 20 GiB RAM, but its source exposes
specific avoidable concurrency: `scale_build/checkout.py` uses a 10-thread
`ThreadPoolExecutor`, while `scale_build/config.py` defaults `PARALLEL_BUILD`
from CPU count with a floor of eight. The Makefile's default target chains
checkout, packages, update, and ISO work, making peak memory and disk pressure
harder to attribute.

CoreNAS therefore defines a provisional serialized profile: 16 GiB total RAM,
12 GiB available RAM at the gate, 15 GiB free disk, one checkout thread, one
parallel build, `MAKEFLAGS=-j1`, and `DEB_BUILD_OPTIONS=parallel=1`. This is a
reasoned target, not a certified requirement: the workflow's bounded 256 MiB
probe does not replace a full package/ISO reproduction. The next disposable VM
milestone must capture peak memory and artifacts before lowering the target
again or claiming the profile is sufficient.

## Risks and boundaries

- **Storage risk:** a fork can boot while still being unsafe for pools,
  replacement, replication, or recovery. Disposable disks and failure tests
  are mandatory before user data.
- **Boot risk:** historical build assumptions may fail on current UEFI firmware,
  Secure Boot, older CPUs, or the M72e's controller/NIC combination.
- **Upgrade risk:** diverging from upstream creates a permanent merge and
  security-response burden; every upstream release becomes an integration
  event.
- **Low-end risk:** upstream defaults may exceed the M72e's 12 GiB RAM and old
  CPU budget. VMs, transcoding, and apps remain disabled by default; 4–8 GiB
  systems need constrained mode or a lighter future profile.
- **Licensing/trademark risk:** public repositories contain multiple license
  files and TrueNAS Enterprise-marked portions. CoreNAS needs a component,
  attribution, redistribution, and branding review before shipping a fork;
  this document is not a legal conclusion.
- **Supply-chain risk:** source repos, Debian packages, ISO inputs, PGP keys,
  and signing credentials must be pinned and verified in the isolated build
  environment.

## Staged milestones

1. **Baseline manifest:** record the TS-25.10.8 builder commit, ISO/version
   metadata, middleware/source revisions discovered from the builder, licenses,
   and checksums; do not download or build on production hosts.
2. **Disposable build host:** provision an isolated Debian VM/build host with
   the historical requirements, no target disks, no production credentials,
   and captured logs/artifacts. Reproduce the upstream baseline or document the
   exact blocker.
3. **Disposable UEFI boot:** boot the unmodified baseline in a disposable
   x86_64 VM, verify installer/recovery paths, and prove that the build output
   and VM tests are repeatable.
4. **CoreNAS integration:** add the gateway/UI as a separately versioned,
   read-only package and first-boot hardware discovery; preserve upstream
   middleware boundaries.
5. **M72e lab matrix:** test UEFI boot, wired Realtek networking, RAM pressure,
   SATA/USB enumeration, SMART visibility, and no-write mode on spare hardware
   or a device-backed lab only after backup/approval.
6. **Storage safety:** test pool lifecycle, SMB/NFS, permissions, snapshots,
   replication, disk failure/replacement, configuration export, upgrades, and
   rollback on disposable VMs/disks.
7. **Release gate:** publish only after reproducible builds, signed artifacts,
   recovery documentation, supported hardware/version matrices, and explicit
   data-loss warnings pass review.

Until milestone 3 succeeds, the Debian live scaffold is the safe demo and
fallback artifact. Until milestone 6 succeeds, CoreNAS is not a production NAS.
