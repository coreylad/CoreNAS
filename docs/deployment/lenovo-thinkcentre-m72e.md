# Lenovo ThinkCentre M72e target profile

This profile records the confirmed inventory for the CoreNAS reference target.
It is a low-end validation profile, not an install-image compatibility promise.

## Confirmed inventory

- **System:** Lenovo MT_3267; board `MAHOBAY`.
- **CPU:** Intel Core i3-3220T.
- **Memory:** 12 GiB DDR3, reported as 8 GiB + 4 GiB SODIMM.
- **Internal disk:** 128 GB Fanxiang S101 SATA SSD at `/dev/sda`, with an
  existing EFI partition and EXT4 filesystem.
- **External disk:** 3 TB Sonnics USB 3.0 disk at `/dev/sdb`, with EXT4.
- **Network:** wired Realtek RTL8111/8168/8211/8411 PCIe NIC, interface
  `enp2s0`.

The 12 GiB memory meets the practical 8 GiB floor and the lower end of the
preferred 12–16 GiB range. This is the reference low-end target, not evidence
that every M72e variant or stock TrueNAS release is supported.

## Product tier

This machine represents the **storage-backed low-end tier**: old UEFI x86_64,
SSD boot, wired Ethernet, and at least 8 GiB RAM. Do not assume ECC, NVMe,
hardware RAID, or extra bays. A 4–8 GiB machine without suitable storage
should use gateway/read-only lab mode until a lighter backend exists.

## Current CoreNAS mode

The current gateway and UI can be evaluated read-only on this hardware after a
separate backup decision. The current Debian ISO is inventory-only validation;
it does not install, repartition, format, create pools, serve SMB/NFS, or
provide recovery. Keep the M72e out of destructive tests until disposable or
replaceable media and the roadmap safety harness are available.

## Conservative recommendation

- Treat existing `/dev/sda` and `/dev/sdb` contents as valuable. Do not
  install, repartition, format, or create a pool automatically.
- The single 3 TB USB disk is non-redundant lab storage only, never a production
  pool for irreplaceable data.
- Reusing the 128 GB SSD requires explicit backup and installation approval;
  it currently contains EFI and EXT4 data.
- Prefer wired `enp2s0`; Wi-Fi is not a prerequisite.
- Avoid VMs, transcoding, apps, and other heavy workloads at first.

TrueNAS documentation has historically cited 8 GB RAM, a 20 GB SSD boot
device, and two identically sized devices for a single pool as baseline
guidance. That does not make the current one-disk USB layout redundant or make
TrueNAS a CoreNAS dependency.

## Still required before storage or install work

1. SMART health, power-on hours, reallocated/pending sectors, and long tests;
   confirm USB enclosure health passthrough.
2. SATA/USB controller identity and mode, physical bays, and available ports.
3. BIOS/UEFI version, boot mode, Secure Boot, boot order, and firmware needs.
4. Exact Debian kernel/OpenZFS/NIC support and stable wired link behavior.
5. Verified backup, redundancy goal, usable capacity, and lab versus valuable
   data decision.
6. Additional directly attached, identically sized devices if redundancy is
   required.

Until these checks and safety gates are complete, this remains a lab/read-only
profile rather than a supported production system.

## References

- [CoreNAS deployment notes](../../deploy/README.md)
- [CoreNAS roadmap](../roadmap.md)
- [Optional TrueNAS integration notes](../truenas-integration.md)
- [TrueNAS Hardware Guide](https://www.truenas.com/docs/scale/gettingstarted/tnhardwareguide/)
