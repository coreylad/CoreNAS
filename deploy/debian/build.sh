#!/usr/bin/env bash
set -euo pipefail
export PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin

ROOT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
MODE=check

usage() {
  cat <<USAGE
Usage: $0 [--check|--build]

  --check  validate the UEFI x86_64 installer scaffold and dependencies
  --build  build the UEFI x86_64 CoreNAS installer ISO

Build output is confined to deploy/debian/build. The build never writes host
block devices; the ISO installer writes only to the disk selected through the
explicit target-selection and confirmation steps.
USAGE
}

[[ $# -le 1 ]] || { echo "error: expected one mode flag" >&2; usage >&2; exit 2; }
case "${1:---check}" in
  --check) MODE=check ;;
  --build) MODE=build ;;
  -h|--help) usage; exit 0 ;;
  *) echo "error: unknown flag: $1" >&2; usage >&2; exit 2 ;;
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
  required_tools=(xorriso mkfs.fat mcopy grub-mkstandalone grub-file cpio busybox sfdisk mkfs.ext4 partprobe lsblk blkid tar)
  missing=()
  for tool in "${required_tools[@]}"; do command -v "$tool" >/dev/null 2>&1 || missing+=("$tool"); done
  if [[ ${#missing[@]} -eq 0 ]]; then
    echo 'ok: installer ISO toolchain available'
  else
    echo "note: installer ISO toolchain unavailable: ${missing[*]}"
  fi
  echo 'ok: no block-device operations performed'
  exit 0
fi

if [[ "$MODE" == build ]]; then
  exec "$ROOT_DIR/deploy/debian/build-installer-iso.sh"
fi
