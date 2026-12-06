# Legacy/reference image notes

The primary product path is the Debian-native scaffold in
[deploy/debian](../debian/). This directory is retained for non-destructive
reference tooling and historical TrueNAS artifact notes. It is not the Debian
installer, a TrueNAS installer, or a production NAS image builder.

## TrueNAS reference boundary

TrueNAS SCALE/CORE source repositories, middleware, build systems, and release
artifacts are optional research, compatibility, and migration inputs. They are
not a CoreNAS base OS, installer dependency, or active baseline.

The public `truenas/scale-build` repository is historical and not a current
builder. Its pinned ISO metadata and fetch helper remain only as an explicit,
operator-supplied reference path. The repository does not silently download,
redistribute, or auto-import TrueNAS artifacts or release keys. Upstream
licenses, trademarks, and attribution remain separate.

## Safe local checks

From the repository root:

```bash
deploy/image/build.sh --check
```

The default build mode remains blocked. No command in this directory partitions,
formats, wipes, creates pools, or installs to a target disk.

A future Debian image must instead emit:

- CoreNAS and Debian input versions;
- a file manifest and SHA-256 checksums;
- UEFI x86_64 boot metadata; and
- an explicit statement that no target disk was accessed.

See [the Debian scaffold](../debian/README.md), the
[Debian-native direction decision](../../docs/decisions/0007-debian-native-appliance-direction.md),
and the [research baseline decision](../../docs/decisions/0005-truenas-derived-fork-baseline.md).
