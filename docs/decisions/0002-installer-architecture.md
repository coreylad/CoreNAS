# Installer architecture

## Decision

## Low-end-first constraint

The reference installer target is an old UEFI x86_64 mini server such as the
Lenovo M72e. The storage-backed profile assumes 8 GiB RAM as a practical
minimum and 12–16 GiB as preferred, plus wired Ethernet and SSD boot. The
installer must not assume ECC, NVMe, hardware RAID, or extra drive bays.
Systems with 4–8 GiB should be limited to UI/gateway-only or constrained lab
mode until a lighter backend exists.

CoreNAS will not initially replace TrueNAS Community Edition with a custom
Debian or Ubuntu storage appliance. The first installable milestone should be
a **stock-TrueNAS-based integration**: keep TrueNAS responsible for boot,
ZFS, disk discovery, middleware, networking, upgrades, and recovery; ship the
CoreNAS gateway and built web UI as a separately versioned integration layer.

This preserves the safety-critical storage implementation and gives CoreNAS a
real platform to exercise while the gateway and UI are still incomplete.

The public `truenas/scale-build` repository is no longer maintained as a
current builder; CoreNAS must not clone or treat it as the image build system.
Use an official TrueNAS Community Edition ISO only after recording its version,
HTTPS URL, SHA-256, and detached PGP signature verification. CoreNAS may
provide a user-invoked fetch/verify helper, but must not silently download,
redistribute, or auto-import release keys. TrueNAS branding and licensing
remain upstream boundaries; CoreNAS is a separately versioned post-install or
first-boot integration until a supported full build toolchain exists.

## Why not a custom Debian/Ubuntu image now?

A custom image would require CoreNAS to own or integrate boot, installer
partitioning, ZFS policy, disk replacement, alerts, SMB/NFS services,
permissions, upgrades, rollback, recovery, and hardware compatibility. The
current repository has a mock React UI and a gateway placeholder, so claiming a
custom NAS installer now would create a dangerous gap between the UI and the
storage system.

Debian/Ubuntu remains a possible later appliance base if the project explicitly
accepts ownership of those responsibilities and has a working gateway,
installer tests, recovery tests, and a supported hardware matrix.

## Non-negotiable installer safety

- Target architecture is UEFI x86_64 for the first milestone.
- The installer must show detected disks by stable identity, size, and serial
  before any destructive action.
- No pool creation, partitioning, formatting, or disk wiping occurs by
  default. A future destructive path requires an explicit confirmation step
  after backup and disk-selection review.
- First boot performs hardware discovery and reports CPU, memory, disks,
  controllers, firmware mode, and network interfaces before enabling writes.
- The first milestone is read-only and must work without the CoreNAS gateway;
  the current UI has no production backend.
- Every image build records the upstream TrueNAS version, CoreNAS revision,
  source artifacts, and checksums.

## Milestones

1. Define and test the preflight contract without touching disks.
2. Produce a reproducible staging tree and manifest from pinned upstream
   artifacts; require an external TrueNAS installer/base artifact.
3. Add first-boot discovery and a read-only CoreNAS integration package.
4. Test upgrades and recovery on disposable UEFI x86_64 VMs and spare disks.
5. Only then evaluate a guided, opt-in storage setup flow.
