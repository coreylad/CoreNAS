#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<USAGE
Usage:
  $0 --url HTTPS_URL --sha256 HEX --signature-url HTTPS_URL \\
    --keyring FILE --output FILE

Explicitly fetch and verify a user-supplied official TrueNAS ISO. The output
must not already exist. This script never inspects or modifies block devices,
never auto-imports keys, and never enables ISO assembly.
USAGE
}

url=''
sha256=''
signature_url=''
keyring=''
output=''
while [[ $# -gt 0 ]]; do
  case "$1" in
    --url) url=${2:-}; shift 2 ;;
    --sha256) sha256=${2:-}; shift 2 ;;
    --signature-url) signature_url=${2:-}; shift 2 ;;
    --keyring) keyring=${2:-}; shift 2 ;;
    --output) output=${2:-}; shift 2 ;;
    -h|--help) usage; exit 0 ;;
    *) usage >&2; exit 2 ;;
  esac
done

for value in url sha256 signature_url keyring output; do
  [[ -n "${!value}" ]] || { echo "error: --${value//_/-} is required" >&2; exit 2; }
done

[[ "$url" == https://* ]] || { echo 'error: ISO URL must use https://' >&2; exit 2; }
[[ "$signature_url" == https://* ]] || { echo 'error: signature URL must use https://' >&2; exit 2; }
[[ "$sha256" =~ ^[[:xdigit:]]{64}$ ]] || { echo 'error: SHA-256 must be 64 hexadecimal characters' >&2; exit 2; }
[[ -f "$keyring" ]] || { echo "error: keyring not found: $keyring" >&2; exit 2; }
[[ ! -e "$output" ]] || { echo "error: refusing to overwrite existing output: $output" >&2; exit 2; }
command -v curl >/dev/null || { echo 'error: curl is required' >&2; exit 1; }
command -v sha256sum >/dev/null || { echo 'error: sha256sum is required' >&2; exit 1; }
command -v gpg >/dev/null || { echo 'error: gpg is required' >&2; exit 1; }

mkdir -p "$(dirname "$output")"
tmpdir=$(mktemp -d)
cleanup() { rm -rf "$tmpdir"; }
trap cleanup EXIT

iso_tmp="$tmpdir/base.iso"
sig_tmp="$tmpdir/base.iso.sig"
echo "Fetching ISO to temporary storage: $url"
curl --fail --location --proto '=https' --tlsv1.2 --output "$iso_tmp" "$url"
printf '%s  %s\n' "$sha256" "$iso_tmp" | sha256sum --check --status || {
  echo 'error: ISO SHA-256 verification failed' >&2
  exit 1
}
echo "Fetching detached signature: $signature_url"
curl --fail --location --proto '=https' --tlsv1.2 --output "$sig_tmp" "$signature_url"
gpg --batch --no-auto-key-retrieve --keyring "$keyring" --verify "$sig_tmp" "$iso_tmp"
cp --no-preserve=mode,ownership "$iso_tmp" "$output"
printf '%s  %s\n' "$sha256" "$output" > "$output.sha256"
echo "verified ISO saved to $output"
echo "SHA-256 manifest saved to $output.sha256"
