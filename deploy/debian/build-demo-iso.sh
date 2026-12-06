#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
BUILD_DIR="$ROOT_DIR/deploy/debian/build/demo-iso"
RELEASE_DIR="$ROOT_DIR/deploy/debian/build/release"
VERSION=${CORENAS_VERSION:-0.1.0-pre-alpha.1}
OUT="$RELEASE_DIR/CoreNAS-demo-${VERSION}-amd64.iso"

usage() {
  cat <<USAGE
Usage: $0

Build the small UEFI x86_64 CoreNAS inventory-only test ISO. The image is a
bootable demo, not a production installer or NAS storage release. It writes
only under deploy/debian/build.

Optional environment variables:
  CORENAS_VERSION  pre-alpha release label (default: 0.1.0-pre-alpha.1)
  CORENAS_KERNEL   kernel image (default: newest /boot/vmlinuz-*)
  CORENAS_XORRISO  xorriso executable
  CORENAS_MKFS_FAT mkfs.fat executable
  CORENAS_MCOPY    mcopy executable
USAGE
}

if [[ "${1:-}" == "-h" || "${1:-}" == "--help" ]]; then
  usage
  exit 0
fi
[[ $# -eq 0 ]] || { usage >&2; exit 2; }

find_tool() {
  local override=$1 name=$2
  if [[ -n "$override" ]]; then
    [[ -x "$override" ]] || { echo "error: tool is not executable: $override" >&2; exit 1; }
    printf '%s' "$override"
    return
  fi
  command -v "$name" || { echo "error: required tool unavailable: $name" >&2; exit 1; }
}

XORRISO=$(find_tool "${CORENAS_XORRISO:-}" xorriso)
MKFS_FAT=$(find_tool "${CORENAS_MKFS_FAT:-}" mkfs.fat)
MCOPY=$(find_tool "${CORENAS_MCOPY:-}" mcopy)
GRUB_STANDALONE=$(find_tool "${CORENAS_GRUB_MKSTANDALONE:-}" grub-mkstandalone)
GRUB_FILE=$(find_tool "${CORENAS_GRUB_FILE:-}" grub-file)
CPIO=$(find_tool "${CORENAS_CPIO:-}" cpio)
BUSYBOX=$(find_tool "${CORENAS_BUSYBOX:-}" busybox)

KERNEL=${CORENAS_KERNEL:-}
if [[ -z "$KERNEL" ]]; then
  KERNEL=$(find /boot -maxdepth 1 -type f -name 'vmlinuz-*' -print 2>/dev/null | sort -V | tail -n 1)
fi
[[ -r "$KERNEL" ]] || { echo "error: readable kernel required: ${KERNEL:-unset}" >&2; exit 1; }
[[ -d "$ROOT_DIR/apps/web/node_modules" ]] || { echo 'error: apps/web dependencies are missing; run npm ci first' >&2; exit 1; }

echo '==> building web assets'
npm --prefix "$ROOT_DIR/apps/web" run build

rm -rf "$BUILD_DIR"
mkdir -p "$BUILD_DIR/rootfs/bin" "$BUILD_DIR/rootfs/sbin" \
  "$BUILD_DIR/rootfs/usr/bin" "$BUILD_DIR/rootfs/usr/sbin" \
  "$BUILD_DIR/rootfs/usr/share" "$BUILD_DIR/rootfs/etc" "$BUILD_DIR/rootfs/dev" \
  "$BUILD_DIR/rootfs/lib/modules" "$BUILD_DIR/rootfs/proc" "$BUILD_DIR/rootfs/sys" "$BUILD_DIR/rootfs/run" \
  "$BUILD_DIR/rootfs/tmp" "$BUILD_DIR/rootfs/opt/corenas/web" \
  "$BUILD_DIR/iso/boot" "$BUILD_DIR/iso/EFI/BOOT" "$RELEASE_DIR"

cp -a "$ROOT_DIR/apps/web/dist/." "$BUILD_DIR/rootfs/opt/corenas/web/"
cp "$ROOT_DIR/deploy/debian/demo/init" "$BUILD_DIR/rootfs/init"
cp "$ROOT_DIR/deploy/debian/demo/udhcpc.script" "$BUILD_DIR/rootfs/usr/share/udhcpc.script"
chmod 0755 "$BUILD_DIR/rootfs/init" "$BUILD_DIR/rootfs/usr/share/udhcpc.script"
printf '%s\n' \
  "version=$VERSION" \
  'architecture=x86_64' \
  'mode=inventory-only-demo' \
  "kernel=$(basename "$KERNEL")" \
  'disk_policy=no-write' \
  'kernel_module_policy=best-effort-host-modules' \
  > "$BUILD_DIR/rootfs/opt/corenas/BUILD-MANIFEST.txt"

cp "$BUSYBOX" "$BUILD_DIR/rootfs/bin/busybox"
chmod 0755 "$BUILD_DIR/rootfs/bin/busybox"
for applet in cat cp date df free grep head hostname ifconfig insmod ip ls mkdir mount mdev printf route sed sh sleep sort touch tr uname udhcpc httpd; do
  ln -s /bin/busybox "$BUILD_DIR/rootfs/bin/$applet"
done
ln -s /bin/busybox "$BUILD_DIR/rootfs/sbin/insmod"
ln -s /bin/busybox "$BUILD_DIR/rootfs/sbin/mdev"
ln -s /bin/busybox "$BUILD_DIR/rootfs/sbin/ifconfig"
ln -s /bin/busybox "$BUILD_DIR/rootfs/sbin/route"
ln -s /bin/busybox "$BUILD_DIR/rootfs/sbin/udhcpc"
ln -s /bin/busybox "$BUILD_DIR/rootfs/sbin/httpd"

if command -v zstd >/dev/null 2>&1; then
  kernel_release=$(basename "$KERNEL" | sed 's/^vmlinuz-//')
  for module in r8169 phylink usb-storage; do
    module_path=$(find "/lib/modules/$kernel_release" -type f -name "$module.ko.zst" -print -quit 2>/dev/null || true)
    if [[ -n "$module_path" ]]; then
      zstd -dc "$module_path" > "$BUILD_DIR/rootfs/lib/modules/$module.ko"
    fi
  done
fi

echo '==> building initramfs'
(
  cd "$BUILD_DIR/rootfs"
  find . -print0 | "$CPIO" --null --create --format=newc 2>/dev/null | gzip -9 > "$BUILD_DIR/initrd.img"
)
cp "$KERNEL" "$BUILD_DIR/iso/boot/vmlinuz"
cp "$BUILD_DIR/initrd.img" "$BUILD_DIR/iso/boot/initrd.img"

cat > "$BUILD_DIR/grub.cfg" <<'GRUBCFG'
set timeout=5
set default=0
search --no-floppy --set=root --file /boot/vmlinuz

menuentry 'CoreNAS Debian demo (inventory only)' {
  linux /boot/vmlinuz console=tty0 console=ttyS0,115200n8
  initrd /boot/initrd.img
}
GRUBCFG

echo '==> building UEFI bootloader'
"$GRUB_STANDALONE" \
  --format=x86_64-efi \
  --directory=/usr/lib/grub/x86_64-efi \
  --modules='part_gpt fat iso9660 linux normal search search_fs_file configfile efi_gop all_video' \
  --output="$BUILD_DIR/iso/EFI/BOOT/BOOTX64.EFI" \
  "boot/grub/grub.cfg=$BUILD_DIR/grub.cfg"
"$GRUB_FILE" --is-x86_64-efi "$BUILD_DIR/iso/EFI/BOOT/BOOTX64.EFI"

echo '==> creating EFI system partition'
dd if=/dev/zero of="$BUILD_DIR/iso/EFI/BOOT/efiboot.img" bs=1M count=8 status=none
"$MKFS_FAT" -F 12 -n CORENAS "$BUILD_DIR/iso/EFI/BOOT/efiboot.img" >/dev/null
mkdir -p "$BUILD_DIR/efi-copy/EFI/BOOT"
cp "$BUILD_DIR/iso/EFI/BOOT/BOOTX64.EFI" "$BUILD_DIR/efi-copy/EFI/BOOT/BOOTX64.EFI"
"$MCOPY" -i "$BUILD_DIR/iso/EFI/BOOT/efiboot.img" -s "$BUILD_DIR/efi-copy/EFI" ::EFI

echo '==> creating ISO'
rm -f "$OUT" "$OUT.sha256" "$OUT.manifest"
"$XORRISO" -as mkisofs \
  -iso-level 3 \
  -volid CORENAS_DEMO \
  -eltorito-alt-boot \
  -e EFI/BOOT/efiboot.img \
  -no-emul-boot \
  -isohybrid-gpt-basdat \
  -output "$OUT" \
  "$BUILD_DIR/iso"

sha256sum "$OUT" > "$OUT.sha256"
cat > "$OUT.manifest" <<MANIFEST
version=$VERSION
architecture=x86_64
boot=UEFI
mode=inventory-only-demo
kernel=$(basename "$KERNEL")
source_kernel=$KERNEL
disk_policy=no-write
MANIFEST

"$XORRISO" -indev "$OUT" -ls / >/dev/null
echo "ok: built $OUT"
cat "$OUT.sha256"
echo 'ok: no block-device operations performed'
