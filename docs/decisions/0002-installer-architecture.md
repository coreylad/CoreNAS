# Installer architecture (historical; superseded)

> Superseded by [decision 0007](0007-debian-native-appliance-direction.md).
> Debian is now the active appliance and installer baseline.

This record captured an earlier proposal to use an external TrueNAS installer and
keep CoreNAS as a post-install integration. That proposal is retained only to
explain why the repository contains pinned ISO metadata and verification
helpers.

The current installer contract remains useful:

- UEFI x86_64 first;
- read-only hardware discovery before writes;
- stable disk identity, size, serial, transport, and health;
- backup warning, explicit target selection, and a second destructive
  confirmation;
- auditable plans, recovery export, and rollback documentation.

The old TrueNAS ISO metadata is not downloaded, committed, or redistributed.
TrueNAS branding, licensing, and component boundaries remain upstream concerns.
See decision 0007 for the active Debian-native architecture.
