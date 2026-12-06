# Legacy/reference image notes

The active product path is the Debian-native CoreNAS workflow in
[deploy/debian](../debian/). This directory is retained for non-destructive
reference tooling and historical TrueNAS artifact metadata. It is not a
TrueNAS installer, a CoreNAS product image builder, or a production NAS image
path.

## TrueNAS boundary

TrueNAS SCALE/CORE source repositories, middleware, build systems, and release
artifacts are optional research, compatibility, and migration inputs. They are
not the CoreNAS base OS, installer dependency, active baseline, or runtime.
CoreNAS is an independent source fork/project, not a TrueNAS product and does
not redistribute upstream releases.

The public `truenas/scale-build` repository is historical and not a current
builder. Pinned metadata and the fetch helper remain only as an explicit,
operator-supplied research path. The repository does not silently download,
redistribute, or auto-import TrueNAS artifacts or release keys. Upstream
licenses, trademarks, and attribution remain separate.

## Safe local checks

From the repository root:

```bash
deploy/image/build.sh --check
```

The default build remains blocked. No command in this directory partitions,
formats, wipes, creates pools, installs to a target disk, or becomes part of the
normal Debian build.

See the [Debian validation path](../debian/README.md), the
[Debian-native direction](../../docs/decisions/0007-debian-native-appliance-direction.md),
and the [roadmap](../../docs/roadmap.md).
