#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
MODE=build

usage() {
  cat <<USAGE
Usage: $0 [--check]

  --check  validate the non-destructive image-build contract only

Default build mode is intentionally blocked until a pinned TrueNAS base
artifact and image assembly toolchain are supplied. This script never writes
to block devices.
USAGE
}

case "${1:-}" in
  "") ;;
  --check) MODE=check ;;
  -h|--help) usage; exit 0 ;;
  *) usage >&2; exit 2 ;;
esac

if [[ "$(uname -m)" != "x86_64" ]]; then
  echo "error: first milestone targets UEFI x86_64; host is $(uname -m)" >&2
  exit 1
fi

for path in \
  "$ROOT_DIR/README.md" \
  "$ROOT_DIR/apps/web/package.json" \
  "$ROOT_DIR/docs/decisions/0002-installer-architecture.md"; do
  [[ -f "$path" ]] || { echo "error: missing required repository file: $path" >&2; exit 1; }
done

if [[ "$MODE" == check ]]; then
  echo "ok: x86_64 host"
  echo "ok: repository and installer contract present"
  echo "ok: no block-device operations performed"
  exit 0
fi

cat >&2 <<'MESSAGE'
image build is not implemented yet.
Provide a pinned TrueNAS base artifact and review an image assembly toolchain
before enabling ISO generation. No target disk was accessed.
MESSAGE
exit 2
