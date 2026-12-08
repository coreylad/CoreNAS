#!/usr/bin/env bash
set -euo pipefail
export PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin

ROOT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
BUILD_DIR="$ROOT_DIR/deploy/debian/build/installer-iso"
RELEASE_DIR="$ROOT_DIR/deploy/debian/build/release"
VERSION=${CORENAS_VERSION:-0.1.0-pre-alpha.3}
OUT="$RELEASE_DIR/CoreNAS-installer-$VERSION-amd64.iso"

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
for tool in sfdisk mkfs.ext4 mount umount lsblk blkid partprobe tar python3; do
  command -v "$tool" >/dev/null || { echo "error: required installer tool unavailable: $tool" >&2; exit 1; }
done

# Both firmware targets must exist before any expensive build work.
for file in /usr/lib/grub/i386-pc/{modinfo.sh,cdboot.img,boot_hybrid.img,linux.mod,normal.mod,iso9660.mod} /usr/lib/grub/x86_64-efi/modinfo.sh; do
  [[ -r "$file" ]] || { echo "error: required GRUB platform file unavailable: $file (install grub-pc-bin and grub-efi-amd64-bin)" >&2; exit 1; }
done

KERNEL=${CORENAS_KERNEL:-}
if [[ -z "$KERNEL" ]]; then
  KERNEL=$(find /boot -maxdepth 1 -type f -name 'vmlinuz-*-generic' -print 2>/dev/null | sort -V | tail -n 1)
fi
[[ -r "$KERNEL" ]] || { echo 'error: readable generic kernel required (or set CORENAS_KERNEL explicitly)' >&2; exit 1; }
[[ -d "$ROOT_DIR/apps/web/node_modules" ]] || { echo 'error: apps/web dependencies are missing; run npm ci first' >&2; exit 1; }

npm --prefix "$ROOT_DIR/apps/web" run build
rm -rf "$BUILD_DIR"
mkdir -p "$BUILD_DIR/installer-root"/{bin,sbin,usr/bin,usr/sbin,usr/lib,lib,lib64,etc,dev,proc,sys,run,tmp} \
  "$BUILD_DIR/target-root"/{bin,sbin,usr/bin,usr/sbin,usr/lib,lib,lib64,etc,dev,proc,sys,run,tmp,var/lib/corenas,opt/corenas/gateway,opt/corenas/web,lib/modules} \
  "$BUILD_DIR/iso/boot" "$BUILD_DIR/iso/EFI/BOOT" "$RELEASE_DIR"

copy_libs() {
  local binary=$1 root=$2 line lib
  while IFS= read -r line; do
    lib=$(printf '%s\n' "$line" | sed -n 's/.*=> \([^ ]*\).*/\1/p; s/^\s*\(\/[^ ]*\) (0x.*/\1/p' | head -n1)
    [[ -n "$lib" && -e "$lib" ]] || continue
    mkdir -p "$root$(dirname "$lib")"
    cp -L "$lib" "$root$lib"
  done < <(ldd "$binary" 2>/dev/null || true)
}

copy_busybox_tree() {
  local root=$1
  cp -L "$BUSYBOX" "$root/bin/busybox"
  chmod 0755 "$root/bin/busybox"
  for applet in cat chmod cp cpio date dd df echo grep gzip head hostname ip kill ln ls mkdir mount mv od printf ps readlink rm route sed sh sleep sort sync tar touch tr umount uname udhcpc httpd mdev switch_root; do
    ln -sf /bin/busybox "$root/bin/$applet"
  done
  ln -sf /bin/busybox "$root/sbin/mdev"
  ln -sf /bin/busybox "$root/sbin/insmod"
  ln -sf /bin/busybox "$root/sbin/switch_root"
}

copy_tool() {
  local name=$1 root=$2 path
  path=$(command -v "$name")
  mkdir -p "$root$(dirname "$path")"
  cp -L "$path" "$root$path"
  copy_libs "$path" "$root"
}

copy_busybox_tree "$BUILD_DIR/installer-root"
copy_busybox_tree "$BUILD_DIR/target-root"
for tool in sfdisk mkfs.fat mkfs.ext4 mount umount lsblk blkid partprobe cpio; do copy_tool "$tool" "$BUILD_DIR/installer-root"; done
python3 "$ROOT_DIR/deploy/debian/installer/runtime_binary.py" "$(command -v node)" "$BUILD_DIR/target-root"
copy_tool lsblk "$BUILD_DIR/target-root"
copy_tool blkid "$BUILD_DIR/target-root"
copy_libs "$BUSYBOX" "$BUILD_DIR/installer-root"
copy_libs "$BUSYBOX" "$BUILD_DIR/target-root"

kernel_release=$(basename "$KERNEL" | sed 's/^vmlinuz-//')
# Select generic appliance coverage, not the runner's newer cloud-only kernel.
# Log the exact metadata tree; absence must never be reported as builtin support.
printf 'CoreNAS kernel: %s; module metadata: /lib/modules/%s\n' "$KERNEL" "$kernel_release"
# Storage/filesystem roots below are mandatory. Only legacy EHCI controllers
# may be unavailable; present optional drivers still require a valid closure.
optional_hardware=(--optional-hardware ehci-pci --optional-hardware ehci-hcd)
# Resolve the complete dependency graph rather than copying selected leaf modules.
modules=(ahci libahci sd_mod ext4 vfat fat nls_cp437 nls_ascii nls_iso8859-1 efivarfs r8169 phylink mii usb-storage uas xhci-pci xhci-hcd e1000 virtio_net virtio_pci virtio_blk)
python3 "$ROOT_DIR/deploy/debian/installer/module_graph.py" "/lib/modules/$kernel_release" "$BUILD_DIR/installer-root" "${modules[@]}" isofs "${optional_hardware[@]}"
python3 "$ROOT_DIR/deploy/debian/installer/module_graph.py" "/lib/modules/$kernel_release" "$BUILD_DIR/target-root" "${modules[@]}" "${optional_hardware[@]}"

cp "$ROOT_DIR/deploy/debian/installer/installer-init" "$BUILD_DIR/installer-root/init"
cp "$ROOT_DIR/deploy/debian/installer/runtime-init" "$BUILD_DIR/target-root/sbin/init"
cp "$ROOT_DIR/deploy/debian/installer/runtime-dhcp" "$BUILD_DIR/target-root/sbin/corenas-dhcp"
chmod 0755 "$BUILD_DIR/target-root/sbin/corenas-dhcp"
cp "$ROOT_DIR/deploy/debian/installer/boot-init" "$BUILD_DIR/target-root/init"
chmod 0755 "$BUILD_DIR/target-root/init"
chmod 0755 "$BUILD_DIR/installer-root/init" "$BUILD_DIR/target-root/sbin/init"
cp -a "$ROOT_DIR/apps/web/dist/." "$BUILD_DIR/target-root/opt/corenas/web/"
cp -a "$ROOT_DIR/services/gateway/." "$BUILD_DIR/target-root/opt/corenas/gateway/"
mkdir -p "$BUILD_DIR/target-root/opt/apps/web"
ln -s /opt/corenas/web "$BUILD_DIR/target-root/opt/apps/web/dist"
printf '%s\n' '127.0.0.1 localhost corenas' > "$BUILD_DIR/target-root/etc/hosts"
printf 'corenas\n' > "$BUILD_DIR/target-root/etc/hostname"
printf '%s\n' "version=$VERSION" 'architecture=x86_64' 'mode=installed-appliance' 'disk_policy=explicit-target-confirmation' 'storage=read-only-until-configured' > "$BUILD_DIR/target-root/opt/corenas/BUILD-MANIFEST.txt"

(
  cd "$BUILD_DIR/target-root"
  find . -print0 | "$CPIO" --null --create --format=newc 2>/dev/null | gzip -9 > "$BUILD_DIR/target-initrd.img"
)

cp "$KERNEL" "$BUILD_DIR/iso/boot/vmlinuz"

cat > "$BUILD_DIR/grub.cfg" <<'GRUBCFG'
set timeout=5
set default=0
search --no-floppy --set=root --file /boot/vmlinuz
menuentry 'CoreNAS Installer (writes only after explicit confirmation)' {
  linux /boot/vmlinuz console=tty0 console=ttyS0,115200n8
  initrd /boot/installer-initrd.img
}
GRUBCFG

"$GRUB_STANDALONE" --format=x86_64-efi --directory=/usr/lib/grub/x86_64-efi \
  --modules='part_gpt fat ext2 iso9660 linux normal search search_fs_file search_fs_uuid configfile efi_gop all_video' \
  --output="$BUILD_DIR/iso/EFI/BOOT/BOOTX64.EFI" \
  "boot/grub/grub.cfg=$BUILD_DIR/grub.cfg"
"$GRUB_FILE" --is-x86_64-efi "$BUILD_DIR/iso/EFI/BOOT/BOOTX64.EFI"
# GRUB's BIOS CD stage loads a standalone core with the same installer menu.
mkdir -p "$BUILD_DIR/iso/boot/grub/i386-pc"
# --modules only preloads modules; without --install-modules the standalone
# memdisk still contains ALL modules and can exceed the i386-pc core limit.
# Keep a text menu (no fonts, translations or themes) and resolve dependencies
# through GRUB itself. biosdisk/iso9660 cover CD and hybrid-disk media access.
BIOS_MODULES='biosdisk part_gpt part_msdos fat ext2 iso9660 linux normal search search_fs_file configfile serial'
"$GRUB_STANDALONE" --format=i386-pc --directory=/usr/lib/grub/i386-pc \
  --install-modules="$BIOS_MODULES" --modules="$BIOS_MODULES" \
  --fonts='' --locales='' --themes='' --compress=xz \
  --output="$BUILD_DIR/bios-core.img" "boot/grub/grub.cfg=$BUILD_DIR/grub.cfg"
cat /usr/lib/grub/i386-pc/cdboot.img "$BUILD_DIR/bios-core.img" > "$BUILD_DIR/iso/boot/grub/i386-pc/eltorito.img"


(
  cd "$BUILD_DIR/installer-root"
  find . -print0 | "$CPIO" --null --create --format=newc 2>/dev/null | gzip -9 > "$BUILD_DIR/installer-initrd.img"
)
cp "$BUILD_DIR/installer-initrd.img" "$BUILD_DIR/iso/boot/installer-initrd.img"

# The install payload stays on the ISO filesystem itself (mounted as /iso at
# runtime); it is not embedded into the installer initrd, which keeps the
# initrd small enough to load and decompress on low-memory UEFI machines.
mkdir -p "$BUILD_DIR/iso/payload"
cp "$BUILD_DIR/target-initrd.img" "$BUILD_DIR/iso/payload/target-initrd.img"
cat > "$BUILD_DIR/installed-grub.cfg" <<'GRUBCFG'
# grub-mkstandalone embeds /boot/grub/grub.cfg on its memdisk. Never
# search for that same path: it can find itself and recurse indefinitely.
if search --no-floppy --set=root --file /boot/grub.cfg; then
  configfile ($root)/boot/grub.cfg
else
  echo 'CoreNAS installed boot configuration not found'
fi
GRUBCFG
"$GRUB_STANDALONE" --format=x86_64-efi --directory=/usr/lib/grub/x86_64-efi \
  --modules='part_gpt fat ext2 linux normal search search_fs_file search_fs_uuid configfile efi_gop all_video' \
  --output="$BUILD_DIR/iso/payload/BOOTX64.EFI" \
  "boot/grub/grub.cfg=$BUILD_DIR/installed-grub.cfg"
"$GRUB_FILE" --is-x86_64-efi "$BUILD_DIR/iso/payload/BOOTX64.EFI"

mkdir -p "$BUILD_DIR/efi-copy/EFI/BOOT"
cp "$BUILD_DIR/iso/EFI/BOOT/BOOTX64.EFI" "$BUILD_DIR/efi-copy/EFI/BOOT/BOOTX64.EFI"
dd if=/dev/zero of="$BUILD_DIR/iso/EFI/BOOT/efiboot.img" bs=1M count=8 status=none
"$MKFS_FAT" -F 12 -n CORENAS "$BUILD_DIR/iso/EFI/BOOT/efiboot.img" >/dev/null
"$MCOPY" -i "$BUILD_DIR/iso/EFI/BOOT/efiboot.img" -s "$BUILD_DIR/efi-copy/EFI" ::EFI

rm -f "$OUT" "$OUT.sha256" "$OUT.manifest"
"$XORRISO" -as mkisofs -iso-level 3 -volid CORENAS_INSTALLER   --grub2-mbr /usr/lib/grub/i386-pc/boot_hybrid.img -partition_offset 16   -b boot/grub/i386-pc/eltorito.img -c boot/grub/boot.cat   -no-emul-boot -boot-load-size 4 -boot-info-table --grub2-boot-info   -eltorito-alt-boot -e EFI/BOOT/efiboot.img -no-emul-boot -isohybrid-gpt-basdat -output "$OUT" "$BUILD_DIR/iso"
sha256sum "$OUT" > "$OUT.sha256"
cat > "$OUT.manifest" <<MANIFEST
version=$VERSION
architecture=x86_64
boot=BIOS+UEFI
installer_boot=BIOS+UEFI
installed_boot=UEFI
mode=product-pre-alpha
disk_policy=installer-safe
install_layout=gpt-efi-ext4
storage=read-only-until-configured
MANIFEST
"$XORRISO" -indev "$OUT" -ls / >/dev/null
echo "ok: built $OUT"
cat "$OUT.sha256"
echo 'ok: build did not access host block devices'
