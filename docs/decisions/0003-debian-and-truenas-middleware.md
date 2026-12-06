# Debian and TrueNAS middleware architecture spike

> **Historical research only.** Superseded by [decision 0007](0007-debian-native-appliance-direction.md).
> The recommendation below is not the active CoreNAS architecture.

## Question

Can CoreNAS become a Debian installer and reuse TrueNAS middleware on the same
machine, especially on low-end hardware such as the Lenovo ThinkCentre M72e?

## Conclusion

CoreNAS chose the Debian-native path. TrueNAS middleware remains optional
research and migration input; it is not a drop-in Debian library or runtime
dependency. The current CoreNAS gateway is a small local Node service with
native read-only seams, not a TrueNAS middleware port.

The original inspection found that public TrueNAS middleware packaging is
coupled to a broad appliance ecosystem: OpenZFS/ZED, NFS, Samba/SSSD/binaries,
web UI, nginx, reporting, Docker, libvirt/QEMU, networking, boot, disk-sync,
and TrueNAS-specific systemd units. Debian package metadata is evidence of an
upstream appliance build target, not a standalone deployment contract. License,
attribution, and trademark review must be component-specific; this record is
not a legal determination.

## Historical alternatives

### A — Debian CoreNAS owns the storage appliance

This is now the active direction: CoreNAS must eventually own the installer,
disk identity/SMART, OpenZFS/ZFS, SMB/NFS, identity/ACLs, upgrades, rollback,
recovery, gateway, UI, jobs, and tests. The ownership is large, so each write
capability is gated by disposable tests and spare hardware.

### B — Debian CoreNAS controls a separate TrueNAS appliance

This remains a possible future compatibility adapter for migration or research.
CoreNAS would own its UI/auth/policy and TrueNAS would own its own storage
services. It is not a way to make the M72e a supported TrueNAS host.

### C — Direct middleware reuse or port

Do not pursue as the normal product path. A partial port would inherit package,
service-ordering, storage, upgrade, recovery, security, and divergence risk
without proving a supported appliance.

## Consequences

- Keep TrueNAS tracks manual and research-only.
- Keep the Debian gateway/storage contracts independently testable.
- Add an adapter only behind explicit capabilities and a compatibility matrix.
- Never install, wipe, partition, or create a pool as part of this research note.
