# TrueNAS CORE versus SCALE fork baseline

## Question

Would TrueNAS CORE be a better low-end base for CoreNAS than the current SCALE
baseline?

## Public metadata reviewed

This comparison used public repository metadata and selected README/Makefile
files only; no source tree was cloned or built.

### CORE candidate

- Repository: [`truenas/core-build`](https://github.com/truenas/core-build)
- Public description: TrueNAS CORE/Enterprise build system.
- Final candidate: TrueNAS CORE 13.3-U1.2, tag `TN-13.3-U1.2`, commit
  `f1e079cdfb9845a562b59f131f4a70aeda215bbe`.
- The public README requires an amd64-compatible CPU, FreeBSD 13.x/13-STABLE
  build host, 16 GB memory or equivalent memory plus swap, and at least 80 GB
  free disk. Its flow is `make bootstrap-pkgs`, `make checkout`, `make update`,
  and `make release`; it says clean builds take a long time because poudriere
  builds the ports.
- The repository metadata shows the last public push in 2025. TrueNAS official
  documentation identifies CORE 13.3 as EOL/archived, with 13.3-U1.2 as the
  final update.

### Current SCALE baseline

- Repository: [`truenas/scale-build`](https://github.com/truenas/scale-build)
- Baseline: tag `TS-25.10.8`, commit
  `453acc8fddacf20c82a509a0177730e9479d49af`.
- Historical README requires Debian, 20 GB RAM, and 15 GB free disk. The
  Makefile stages checkout, packages, update, and ISO; source inspection shows
  a 10-thread checkout pool and CPU-derived parallel build defaults.
- CoreNAS now has a serialized low-memory profile for SCALE, but no full build
  has been run yet.

## Tradeoff

CORE may have a smaller runtime footprint for an appliance that does not need
Linux containers or the SCALE application stack, and its FreeBSD/ZFS lineage
could fit old hardware well. That is a hypothesis, not compatibility evidence.
The build host still asks for 16 GB and 80 GB, and poudriere/ports can be a
substantial build and maintenance burden.

For the M72e reference target, the old x86_64 CPU and Realtek RTL8111/8168/8211/
8411 NIC may be workable, but FreeBSD driver/firmware behavior must be proven.
The external USB disk may enumerate, but USB disconnect behavior, SMART
passthrough, boot reliability, and storage-pool safety are unknown. No
compatibility claim is made for either path. The current single USB disk is not
redundant production storage under either platform.

CORE also carries a larger strategic risk: 13.3 is EOL/archived, so CoreNAS
would own security response, driver fixes, ports updates, boot maintenance,
upgrade tooling, and recovery beyond the final upstream release. A fork may be
technically possible while becoming operationally stranded.

## Candidate manifest and verification boundary

The conditional CORE baseline is recorded in [`deploy/debian/truenas-core-baseline.yaml`](../../deploy/debian/truenas-core-baseline.yaml). The manual workflow [`TrueNAS CORE candidate baseline`](../../.github/workflows/truenas-core-baseline.yml) is restricted to labelled self-hosted FreeBSD 13.x amd64 runners. It checks FreeBSD 13.x, amd64, at least 16 GiB of physical RAM plus swap, and at least 80 GiB free filesystem space before any source checkout. It then verifies the exact tag/commit and, only when requested, performs a shallow checkout; it never runs the historical make targets, builds packages or an ISO, or accesses block devices. No matching runner is configured yet. SCALE TS-25.10.8 remains the active baseline and is not changed by this candidate.

## Recommendation

Keep the current SCALE TS-25.10.8 baseline. Do not silently switch the
manifest or installer workflow to CORE. Add CORE as a conditional low-end fork
candidate only if all of these gates pass:

1. A disposable FreeBSD 13.x build VM reproduces the public CORE baseline from
   the pinned `TN-13.3-U1.2` tag without the Gateway or target disks.
2. A disposable UEFI x86_64 VM boots the resulting image and survives install,
   upgrade, and recovery checks.
3. A spare M72e lab run proves wired Realtek networking, SATA/USB enumeration,
   SMART visibility, and stable reboot/boot behavior.
4. A security and maintenance plan covers EOL advisories, FreeBSD ports,
   drivers, bootloader, ZFS, SMB/NFS, upgrades, rollback, and recovery.
5. Licensing, attribution, and TrueNAS/FreeNAS branding are reviewed before
   distributing a derived appliance.

Until then, SCALE remains the better-maintained starting point despite its
heavier historical build host, and the Debian live scaffold remains the safe
fallback/prototype. No package installation, ISO download, build, or disk
operation is authorized by this comparison.
