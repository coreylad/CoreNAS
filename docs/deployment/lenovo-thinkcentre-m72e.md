# Lenovo ThinkCentre M72e target profile

This profile records the confirmed inventory for the current CoreNAS target.
It is a deployment-planning document, not an install-image compatibility
statement.

## Confirmed inventory

- **System:** Lenovo MT_3267; motherboard/board `MAHOBAY`.
- **CPU:** Intel Core i3-3220T.
- **Memory:** 12 GiB DDR3, reported as 8 GiB + 4 GiB SODIMM.
- **Internal disk:** 128 GB Fanxiang S101 SATA SSD at `/dev/sda`, with an
  existing EFI partition and EXT4 filesystem.
- **External disk:** 3 TB Sonnics USB 3.0 disk at `/dev/sdb`, with EXT4.
- **Network:** wired Realtek RTL8111/8168/8211/8411 PCIe NIC, interface
  `enp2s0`.

The 12 GiB memory meets the practical 8 GiB floor and the lower end of the
preferred 12–16 GiB range for a storage-backed CoreNAS profile. The CPU is an older low-power x86-64 platform, so the first deployment
should stay focused on storage management and the CoreNAS UI rather than
additional workloads. This system is the reference low-end target for the
project, not evidence that every mini server can run stock TrueNAS safely.

## Product tier

This machine is the reference for the **storage-backed low-end tier**: old
x86_64/UEFI hardware, 8 GiB or more RAM, SSD boot, and wired Ethernet. The
preferred tier is 12–16 GiB RAM; this M72e has 12 GiB. Do not assume ECC, NVMe,
hardware RAID, or extra drive bays. A 4–8 GiB machine without suitable storage
should use only the UI/gateway or constrained lab mode until a lighter backend
exists.

## Conservative deployment recommendation

- Treat the existing `/dev/sda` and `/dev/sdb` contents as valuable until
  Corey explicitly confirms a backup and a wipe plan. Do not install, repartition,
  format, or create a pool on either disk automatically.
- Do not use the single 3 TB USB disk as a non-redundant production pool for
  irreplaceable data. It is suitable only for temporary/lab evaluation or a
  separately backed-up test dataset; USB storage also adds disconnect and
  enclosure/controller failure modes.
- The 128 GB internal SSD is large enough for a dedicated boot device by
  capacity, but it currently contains an EFI partition and EXT4 filesystem.
  Reusing it requires an explicit backup and installation decision.
- Prefer the wired `enp2s0` interface for appliance access. Do not make Wi-Fi
  a prerequisite.
- Run only the CoreNAS gateway and web UI at first. Avoid VMs, transcoding,
  app workloads, and other memory/CPU-heavy services on this target.
- Keep CoreNAS read-only until TrueNAS version compatibility, disk health,
  controller behavior, and recovery procedures have been validated.

TrueNAS currently documents 8 GB RAM, a 20 GB SSD boot device, and two
identically sized devices for a single storage pool as minimum hardware
guidance. Meeting the memory minimum does not make the current one-disk USB
layout redundant or production-safe.

## Still required before image or storage design

The lshw inventory is not enough to approve an install or pool layout. Check:

1. SMART health, power-on hours, reallocated/pending sectors, and long-test
   results for both disks; confirm the USB enclosure passes through health data.
2. SATA controller model and mode (AHCI, HBA/JBOD, or hardware RAID), USB
   controller/enclosure identity, physical bays, and available ports.
3. BIOS/UEFI version and settings: UEFI/legacy boot availability, Secure Boot
   state, boot-device ordering, and any firmware update requirements.
4. Exact TrueNAS Community Edition release support for this CPU/firmware and
   the Realtek NIC, plus stable wired link negotiation on `enp2s0`.
5. A verified backup of any data on `/dev/sda` and `/dev/sdb`, the intended
   redundancy goal, usable-capacity target, and whether the system is strictly
   a lab host or will hold irreplaceable data.
6. Whether additional directly attached, identically sized data devices can be
   provided. Do not design redundancy around the current single USB disk.

Until these checks and the backup decision are complete, CoreNAS should remain
a lab/read-only deployment rather than promise an install image or pool layout.

## Scaffold assumptions

The current scaffold assumes a future Debian-native CoreNAS appliance;
TrueNAS references are optional compatibility inputs, not the base platform.

The current hardware profile was originally compared against TrueNAS Community
Edition, with a small server-side gateway, a static React build, systemd, and
LAN access through a reverse proxy. It does **not** yet provide an installer,
gateway implementation, image build, hardware discovery, or recovery tooling.

## References

- [TrueNAS Hardware Guide](https://www.truenas.com/docs/scale/gettingstarted/tnhardwareguide/)
- [CoreNAS deployment notes](../../deploy/README.md)
- [TrueNAS integration notes](../truenas-integration.md)
