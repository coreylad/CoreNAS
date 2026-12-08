# CoreNAS

**A calmer NAS.**

CoreNAS turns a modest mini PC into a self-contained storage appliance you run
yourself. Everything lives on your own hardware: no cloud account, no
subscription, and no data leaving the box unless you send it somewhere.

It is built for people who want dependable home or small-office storage
without becoming full-time system administrators — and for people who do know
their way around a system and want the details available when they need them.

[![Status: pre-alpha](https://img.shields.io/badge/status-pre--alpha-f59e0b)](docs/roadmap.md)
[![License: AGPL-3.0](https://img.shields.io/badge/license-AGPL--3.0-0f766e)](LICENSE)

## What CoreNAS is being built to do

CoreNAS is in early development. The capabilities below describe the product
we are building; not all are available yet. The current pre-alpha image is an
installer and read-only gateway prototype, not a working NAS distribution. It
uses a build-host-selected kernel and copied BusyBox, tools and libraries—not a
package-managed Debian installed system. VMware Player and physical hardware
have not yet been verified.

**Guided setup.** First boot walks you through creating an administrator
account and connecting the appliance to your network.

**A dashboard that tells the truth.** System health, storage capacity, alerts,
active jobs, and service status in one place, in plain language.

**Storage and pools.** Disks are identified clearly — model, serial, size,
transport — and pools and datasets are managed with real names and visible
consequences.

**Shared folders.** Share folders over SMB and NFS with explicit users,
groups, and permissions.

**People and permissions.** Decide who can reach what, with sensible defaults
and a record of changes.

**Apps.** Run self-hosted applications with sensible resource limits and clear
data locations.

**Network.** Configure wired networking, check connectivity, and see what the
appliance exposes.

**Jobs.** Long-running work is visible and interruptible, so you always know
what the appliance is doing.

**Settings and updates.** Change settings with confidence and keep the
appliance current.

**Backups and recovery.** Snapshots and a documented recovery path, with
restore steps written for humans.

## Hardware

CoreNAS targets low-end hardware first. You do not need a server rack or an
enterprise budget.

- A modest dual-core CPU is the target.
- 8–12 GB of RAM is a good target for storage use.
- A SATA SSD for the system disk keeps the appliance responsive.
- USB disks are a target for bulk storage.
- No ECC memory, NVMe, hardware RAID, or spare drive bays required.

## Install and first boot

The installer and first-boot experience are under development and have not yet
been verified end to end. These are the intended steps:

1. Write the CoreNAS installer ISO to a USB stick.
2. Boot the machine from the stick. The installer starts on its own and lists
   the disks it can see.
3. Type the path of the disk to install on, for example `/dev/sda`. CoreNAS
   prints that disk's model, serial, size, and transport so you can confirm it
   is the right one.
4. Type `BACKUP VERIFIED` to confirm you have a backup of anything already on
   that disk.
5. Type `INSTALL CORENAS TO /dev/sda` to confirm erasing and installing.
6. CoreNAS partitions and formats only the disk you named, installs itself, and
   tells you when it has finished.
7. Remove the USB stick and reboot. The appliance starts on its own.
8. Open `http://<appliance-address>:8080` in a browser and finish setup.

The installer is designed not to write to a disk before the final confirmation.
Verify backups before installing; an installation erases the selected disk.

## Getting help

Check [docs/](docs/) first, then open an issue on GitHub. If you have found a
security problem, follow [SECURITY.md](SECURITY.md) instead of opening a public
issue.

## Contributing

Start with [CONTRIBUTING.md](CONTRIBUTING.md).

## License

CoreNAS is licensed under the **GNU Affero General Public License v3.0**. See
[LICENSE](LICENSE).
