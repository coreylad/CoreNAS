#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
BUILD_DIR="$ROOT_DIR/deploy/debian/build"
STAGE_DIR="$BUILD_DIR/stage"
MODE=check

usage() {
  cat <<USAGE
Usage: $0 [--check|--stage|--build]

  --check  validate the UEFI x86_64 Debian scaffold and dependencies
  --stage  copy the existing web build and live overlay into a local stage
  --build  build the UEFI x86_64 inventory-only test ISO

Build output is confined to deploy/debian/build and deploy/debian/release. No mode touches block devices.
USAGE
}

case "${1:---check}" in
  --check) MODE=check ;;
  --stage) MODE=stage ;;
  --build) MODE=build ;;
  -h|--help) usage; exit 0 ;;
  *) usage >&2; exit 2 ;;
esac

[[ "$(uname -m)" == x86_64 ]] || {
  echo "error: first artifact targets UEFI x86_64; host is $(uname -m)" >&2
  exit 1
}
for path in \
  "$ROOT_DIR/apps/web/package.json" \
  "$ROOT_DIR/deploy/debian/config/package-lists/corenas.list.chroot" \
  "$ROOT_DIR/deploy/debian/config/includes.chroot/usr/local/libexec/corenas-hardware-discovery"; do
  [[ -e "$path" ]] || { echo "error: missing required scaffold input: $path" >&2; exit 1; }
done

if [[ "$MODE" == check ]]; then
  printf '%s\n' 'ok: UEFI x86_64 target contract'
  if command -v xorriso >/dev/null 2>&1 && command -v mkfs.fat >/dev/null 2>&1 && command -v mcopy >/dev/null 2>&1 && command -v grub-mkstandalone >/dev/null 2>&1 && command -v grub-file >/dev/null 2>&1 && command -v cpio >/dev/null 2>&1 && command -v busybox >/dev/null 2>&1; then
    echo 'ok: demo ISO toolchain available'
  else
    echo 'note: demo ISO toolchain unavailable; --build requires xorriso, FAT tools, GRUB EFI tools, cpio, and busybox'
  fi
  echo 'ok: no block-device operations performed'
  exit 0
fi

if [[ "$MODE" == build ]]; then
  exec "$ROOT_DIR/deploy/debian/build-demo-iso.sh"
fi

[[ -f "$ROOT_DIR/apps/web/dist/index.html" ]] || {
  echo 'error: web build missing; run (cd apps/web && npm run build) first' >&2
  exit 1
}
rm -rf "$STAGE_DIR"
mkdir -p "$STAGE_DIR/opt/corenas/web" "$STAGE_DIR/var/lib/corenas" "$STAGE_DIR/etc/corenas"
cp -a "$ROOT_DIR/apps/web/dist/." "$STAGE_DIR/opt/corenas/web/"
cp -a "$ROOT_DIR/deploy/debian/config/includes.chroot/." "$STAGE_DIR/"
printf '%s\n' 'mode=demo-stage' 'architecture=x86_64' 'disk_policy=inventory-only' > "$STAGE_DIR/etc/corenas/build-manifest.txt"
find "$STAGE_DIR" -type f -print0 | sort -z | xargs -0 sha256sum > "$STAGE_DIR/../stage.sha256"

if [[ "$MODE" == stage ]]; then
  echo "ok: staged demo assets under $STAGE_DIR"
  echo 'ok: no block-device operations performed'
  exit 0
fi
