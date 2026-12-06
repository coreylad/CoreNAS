"""Non-destructive GRUB handoff fixtures; no disks, build, or VM required."""
from pathlib import Path
import re
import subprocess
import tempfile
import unittest

DEBIAN = Path(__file__).resolve().parents[1]
BUILD = (DEBIAN / 'build-installer-iso.sh').read_text()
INIT = (DEBIAN / 'installer/installer-init').read_text()
EMBEDDED = BUILD.split('cat > "$BUILD_DIR/installed-grub.cfg" <<\'GRUBCFG\'\n', 1)[1].split('\nGRUBCFG', 1)[0]


class InstalledGrubTests(unittest.TestCase):
    def configs(self, root):
        # Execute only the production config-writing heredocs, with a fake UUID.
        start = INIT.index('cat > /mnt/boot/grub.cfg <<EOF')
        end = INIT.index('\nsync', start)
        script = INIT[start:end].replace('/mnt/', str(root) + '/')
        (root / 'boot/grub').mkdir(parents=True)
        subprocess.run(['sh', '-eu', '-c',
                        'rootpart=/dev/fixture; blkid() { echo fixture-uuid; };\n' + script], check=True)

    def test_handoff_does_not_find_standalone_memdisk(self):
        # Standalone always contains its own boot/grub/grub.cfg. Emulate search
        # with memdisk first, the condition that caused unbounded configfile.
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self.configs(root)
            memdisk = {'/boot/grub/grub.cfg': EMBEDDED}
            disk = {'/' + str(p.relative_to(root)): p.read_text()
                    for p in root.rglob('*') if p.is_file()}
            target = re.search(r'--file (\S+); then', EMBEDDED).group(1)
            candidates = [fs for fs in (memdisk, disk) if target in fs]
            self.assertEqual(candidates, [disk])
            handoff = re.search(r'configfile \(\$root\)(\S+)', EMBEDDED).group(1)
            self.assertEqual(handoff, target)
            stub = disk[handoff]
            self.assertIn('--fs-uuid --set=root fixture-uuid', stub)
            self.assertIn('set prefix=($root)/boot/grub', stub)
            self.assertIn('configfile $prefix/grub.cfg', stub)
            final = disk['/boot/grub/grub.cfg']
            self.assertIn('root=UUID=fixture-uuid', final)
            self.assertIn('console=ttyS0,115200n8', final)
            self.assertLess(final.index('linux /boot/vmlinuz'), final.index('initrd /boot/initrd.img'))
            self.assertRegex(final, r'initrd /boot/initrd.img\nboot\n}')
            self.assertNotIn('configfile', final)

    def test_missing_disk_is_guarded_not_recursive(self):
        self.assertRegex(EMBEDDED, r'if search .*--file /boot/grub.cfg; then\n  configfile')
        self.assertIn("else\n  echo 'CoreNAS installed boot configuration not found'\nfi", EMBEDDED)
        self.assertNotIn('--file /boot/grub/grub.cfg', EMBEDDED)

    def test_corenas_branding_at_both_boot_stages(self):
        self.assertIn("menuentry 'CoreNAS Installer", BUILD)
        self.assertIn("echo 'CoreNAS Installer'", INIT)
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self.configs(root)
            self.assertIn("menuentry 'CoreNAS' {", (root / 'boot/grub/grub.cfg').read_text())
        self.assertIn("echo 'CoreNAS installed system booting.'",
                      (DEBIAN / 'installer/boot-init').read_text())
        self.assertIn("echo 'CoreNAS installed appliance starting.'",
                      (DEBIAN / 'installer/runtime-init').read_text())


if __name__ == '__main__':
    unittest.main()
