"""Static builder contract; no builds, firmware, or VM required."""
from pathlib import Path
import unittest

BUILD = (Path(__file__).resolve().parents[1] / 'build-installer-iso.sh').read_text()


class HybridBuilderTests(unittest.TestCase):
    def test_platform_preflight_before_build(self):
        for name in ('cdboot.img', 'boot_hybrid.img', 'modinfo.sh', 'linux.mod'):
            self.assertIn(name, BUILD)
        self.assertLess(BUILD.index('for file in /usr/lib/grub/i386-pc'),
                        BUILD.index('npm --prefix'))

    def test_bios_image_and_system_area_recipe(self):
        self.assertIn('--format=i386-pc --directory=/usr/lib/grub/i386-pc', BUILD)
        self.assertIn('cat /usr/lib/grub/i386-pc/cdboot.img "$BUILD_DIR/bios-core.img"', BUILD)
        self.assertIn('--grub2-mbr /usr/lib/grub/i386-pc/boot_hybrid.img', BUILD)
        self.assertIn('-b boot/grub/i386-pc/eltorito.img -c boot/grub/boot.cat', BUILD)
        self.assertIn('-boot-load-size 4 -boot-info-table --grub2-boot-info', BUILD)
        self.assertIn('-eltorito-alt-boot -e EFI/BOOT/efiboot.img -no-emul-boot', BUILD)

    def test_installed_payload_and_truthful_manifest(self):
        self.assertEqual(BUILD.count('--format=x86_64-efi'), 2)
        self.assertIn('boot=BIOS+UEFI\ninstaller_boot=BIOS+UEFI\ninstalled_boot=UEFI', BUILD)
        self.assertIn('--output="$BUILD_DIR/iso/payload/BOOTX64.EFI"', BUILD)
        self.assertNotIn('--format=i386-pc --output="$BUILD_DIR/iso/payload', BUILD)
