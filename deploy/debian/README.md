# Debian CoreNAS installer

This is the active product path for the **Debian-native CoreNAS appliance**:
a UEFI x86_64 installer ISO under development. End-to-end installation and
installed-system boot remain unverified.

## Current implementation

- Explicit `build.sh --check` and `--build` entrypoints.
- A UEFI x86_64 installer ISO under test: installer environment, target-system
  payload, gateway, and built UI.
- Disk discovery using `lsblk` with model, serial, size, transport, and
  read-only state shown before any write.
- An installer that partitions and formats only after target selection, a
  verified-backup acknowledgment, and a second confirmation.
- A target root with the gateway, built UI, and runtime init.
- Manifest and SHA-256 output for workflow artifacts.

Storage sharing (SMB/NFS), pool mutation, updates, and recovery services are
staged roadmap work.

## Commands

From the repository root:

```bash
deploy/debian/build.sh --check
npm --prefix apps/web run build
npm --prefix services/gateway test
npm --prefix services/gateway run test:harness
deploy/debian/build.sh --build
```

The build writes only under ignored `deploy/debian/build/` and does not install
packages on the host or touch a host block device. Required host tools are
checked before image work.

## Installer boundary

Before any target disk write, the installer:

1. shows stable disk identity — path, model, serial, size, transport;
2. warns that installation destroys existing data and requires a verified
   backup acknowledgment (`BACKUP VERIFIED`);
3. requires explicit target-disk selection and a second destructive
   confirmation (`INSTALL CORENAS TO <target>`); and
4. writes only to the selected disk.

The install payload ships on the installer medium and is mounted at runtime,
so the installer initrd stays small enough to boot on low-memory UEFI
machines.

## Release policy

Publication is disabled pending functional and product gates. The GitHub workflow accepts only `0.x.y-pre-alpha.n` versions, marks the
release pre-release, and rejects stable/v1 version strings. ISO binaries are
workflow artifacts, not tracked repository files.

## Storage milestones

CoreNAS will own storage in stages: inventory and read-only state, then
OpenZFS/ZFS, SMB/NFS, disk lifecycle, updates, rollback, and recovery.
