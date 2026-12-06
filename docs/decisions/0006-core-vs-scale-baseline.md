# Historical TrueNAS CORE versus SCALE comparison

> Historical research record. Superseded by [decision 0007](0007-debian-native-appliance-direction.md).
> Neither platform is the CoreNAS base OS or active product baseline.

## Scope

This comparison inspected public metadata and selected README/Makefile material
without cloning large trees or building either platform.

### CORE candidate

- Repository: [truenas/core-build](https://github.com/truenas/core-build)
- Final candidate: `TN-13.3-U1.2`, commit
  `f1e079cdfb9845a562b59f131f4a70aeda215bbe`
- Historical host: FreeBSD 13.x, amd64, 16 GiB RAM or RAM plus swap, 80 GiB
  free disk.
- CORE 13.3 is EOL/archived, so a fork would inherit security, driver, ports,
  boot, upgrade, and recovery maintenance.

### SCALE candidate

- Repository: [truenas/scale-build](https://github.com/truenas/scale-build)
- Historical candidate: `TS-25.10.8`, commit
  `453acc8fddacf20c82a509a0177730e9479d49af`
- Historical host: Debian, 20 GiB RAM, 15 GiB free disk, with concurrency
  drivers that CoreNAS previously documented and bounded.
- The public builder is not maintained as the current image build system.

## Research conclusion

Neither candidate is adopted. Debian CoreNAS must own its base OS, installer,
disk discovery, OpenZFS/ZFS, SMB/NFS, upgrades, recovery, and low-end hardware
contract. The TrueNAS manifests and manual workflows remain optional,
research-only compatibility and migration inputs. No matching research runner
is required for normal Debian development.
