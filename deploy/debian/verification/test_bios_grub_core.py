"""Generate only the real BIOS GRUB core; no ISO, VM, kernel or root needed."""
from pathlib import Path
import os
import re
import shutil
import subprocess
import tempfile
import unittest

BUILD = (Path(__file__).resolve().parents[1] / 'build-installer-iso.sh').read_text()
RECIPE = re.search(r"^BIOS_MODULES=.*?\n(?=cat /usr/lib/grub/i386-pc/cdboot.img)",
                   BUILD, re.M | re.S).group()
CONFIG = re.search(r"cat > \"\$BUILD_DIR/grub.cfg\" <<'GRUBCFG'\n(.*?)\nGRUBCFG",
                   BUILD, re.S).group(1)


class BiosCoreTests(unittest.TestCase):
    def test_compact_recipe_contract(self):
        for option in ('--install-modules="$BIOS_MODULES"',
                       '--modules="$BIOS_MODULES"', "--fonts=''",
                       "--locales=''", "--themes=''", '--compress=xz'):
            self.assertIn(option, RECIPE)
        for module in ('biosdisk', 'part_gpt', 'part_msdos', 'iso9660',
                       'linux', 'normal', 'search', 'search_fs_file', 'serial'):
            self.assertIn(module, RECIPE.splitlines()[0].split("'")[1].split())
        for command in ('search --no-floppy', 'menuentry ', 'linux ', 'initrd '):
            self.assertIn(command, CONFIG)

    @unittest.skipUnless(shutil.which('grub-mkstandalone') and
                         Path('/usr/lib/grub/i386-pc/modinfo.sh').is_file(),
                         'requires grub-common and grub-pc-bin')
    def test_real_bios_core_fits(self):
        with tempfile.TemporaryDirectory(prefix='corenas-bios-core-') as tmp:
            root = Path(tmp)
            (root / 'grub.cfg').write_text(CONFIG + '\n')
            env = dict(os.environ, BUILD_DIR=tmp,
                       GRUB_STANDALONE=shutil.which('grub-mkstandalone'))
            result = subprocess.run(['bash', '-eu', '-o', 'pipefail', '-c', RECIPE],
                                    env=env, text=True, capture_output=True, timeout=60)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            size = (root / 'bios-core.img').stat().st_size
            self.assertGreater(size, 0)
            # GRUB enforces its internal 0x78000 limit too; check the resulting
            # artifact explicitly so removing the compact flags cannot regress.
            self.assertLess(size, 0x78000)
            print(f'BIOS standalone core: {size} bytes < {0x78000} bytes')


if __name__ == '__main__':
    unittest.main()
