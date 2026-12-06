# Historical TrueNAS-derived fork baseline

> Historical research record. Superseded by [decision 0007](0007-debian-native-appliance-direction.md).
> TrueNAS metadata is optional reference material only.

This record documents the investigation of the public
`truenas/scale-build` tag `TS-25.10.8` at commit
`453acc8fddacf20c82a509a0177730e9479d49af`. The builder is no longer a
current public build service. Its historical requirements, package inputs,
parallelism, and licensing boundaries were useful for assessing maintenance
risk, but they do not define CoreNAS's product architecture.

The related manifest and manual workflow are retained for research and
migration experiments only. They are never required for Debian CoreNAS builds,
never run on the Gateway, and never perform package/ISO builds or block-device
operations.

The investigation identified substantial ownership if CoreNAS were to fork
that stack: boot, OpenZFS/ZFS, SMB/NFS, disk lifecycle, upgrades, recovery,
hardware compatibility, source reconstruction, security response, and
branding/licensing review. Decision 0007 intentionally assigns those product
responsibilities to a Debian-native CoreNAS implementation instead.
