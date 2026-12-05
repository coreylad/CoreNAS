# Lenovo ThinkCentre M72e target profile

This is a planning profile for a Lenovo ThinkCentre M72e target. The exact
sub-variant and installed hardware are not known yet, so this is not an
install-image compatibility statement.

## Recommended first deployment

- Use a supported **x86_64** TrueNAS Community Edition release as the storage
  platform; keep CoreNAS as a read-only gateway/UI layer initially.
- Use wired Ethernet. Do not make Wi-Fi a prerequisite for the appliance.
- Use a dedicated boot device, separate from data devices. Treat the boot
  device as disposable and keep an exported TrueNAS configuration backup.
- Start with one small, non-production pool only after the data-device layout
  and health are verified. Do not create a pool or overwrite disks
  automatically.
- Run only the CoreNAS gateway and web UI at first. Avoid app workloads,
  transcoding, VMs, and other memory/CPU-heavy services on this low-power
  target.

TrueNAS currently documents 8 GB RAM, a 20 GB SSD boot device, and two
identically sized devices for a single storage pool as minimum hardware
guidance. For a more comfortable CoreNAS evaluation, 16 GB RAM is preferred;
that is a recommendation, not a confirmed M72e capability.

## Assumptions to verify

The current scaffold assumes a future appliance based on TrueNAS Community
Edition, with a small server-side gateway, a static React build, systemd, and
LAN access through a reverse proxy. It does **not** yet provide an installer,
gateway implementation, image build, hardware discovery, or recovery tooling.

In particular, do not assume that an M72e has enough internal bays, SATA
connectors, cooling, or power budget for a desired pool. Prefer direct SATA or
a supported HBA in a non-RAID/JBOD mode; do not design around an unknown
hardware RAID controller.

## Required inventory before image or storage design

Collect these exact details from the target:

1. Full machine type/model and CPU model, including whether the firmware and
   CPU boot a current x86_64 TrueNAS release.
2. Installed RAM and the maximum supported RAM.
3. Every internal and externally attached disk: model, size, interface,
   health, and whether it is intended for boot or data.
4. SATA/SAS/NVMe controller model and mode (AHCI, HBA/JBOD, or hardware
   RAID), plus the number of usable ports and physical bays.
5. BIOS/UEFI version and settings: UEFI/legacy boot availability, Secure Boot
   state, virtualization settings if later needed, and boot-device ordering.
6. Network hardware and link speed, especially the wired NIC model; confirm
   that it obtains a reliable LAN address. Record Wi-Fi only as optional.
7. Intended TrueNAS release, pool redundancy goal, usable-capacity target,
   and whether the box is a test system or will hold irreplaceable data.

Until this inventory is complete, CoreNAS should target a lab/read-only
deployment rather than promise an install image or a pool layout.

## References

- [TrueNAS Hardware Guide](https://www.truenas.com/docs/scale/gettingstarted/tnhardwareguide/)
- [CoreNAS deployment notes](../../deploy/README.md)
- [TrueNAS integration notes](../truenas-integration.md)
