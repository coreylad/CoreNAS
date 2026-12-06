"""No kernel loading: graph/copy fixtures and shell consumer contracts."""
import importlib.util
from pathlib import Path
import tempfile
import unittest

INSTALLER = Path(__file__).resolve().parents[1] / 'installer'
spec = importlib.util.spec_from_file_location('module_graph', INSTALLER / 'module_graph.py')
graph = importlib.util.module_from_spec(spec)
spec.loader.exec_module(graph)


class ModuleGraphTests(unittest.TestCase):
    def fixture(self, root):
        (root / 'modules.dep').write_text(
            'r8169.ko: phylink.ko\nphylink.ko: libphy.ko\nlibphy.ko:\n'
            'usb-storage.ko: libphy.ko\n')
        (root / 'modules.builtin').write_text('kernel/ahci.ko\n')
        for name in ('r8169', 'phylink', 'libphy', 'usb-storage'):
            (root / (name + '.ko')).write_bytes(name.encode())

    def test_dependency_first_deduplicated_and_builtin(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self.fixture(root)
            self.assertEqual(graph.resolve(root, ['r8169', 'phylink', 'ahci', 'usb_storage']),
                             ['libphy.ko', 'phylink.ko', 'r8169.ko', 'usb-storage.ko'])
            target = root / 'target'
            graph.copy_modules(root, target, ['r8169', 'usb-storage'])
            self.assertEqual((target / 'lib/modules/load-order').read_text(),
                             'libphy.ko\nphylink.ko\nr8169.ko\nusb_storage.ko\n')
            self.assertEqual((target / 'lib/modules/r8169.ko').read_bytes(), b'r8169')

    def test_missing_leaf_dependency_and_cycle_refused(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self.fixture(root)
            with self.assertRaisesRegex(ValueError, 'absent'):
                graph.resolve(root, ['not_a_module'])
            (root / 'libphy.ko').unlink()
            with self.assertRaisesRegex(ValueError, 'missing'):
                graph.resolve(root, ['r8169'])
            (root / 'libphy.ko').touch()
            with (root / 'modules.dep').open('a') as f:
                f.write('libphy.ko: r8169.ko\n')
            with self.assertRaisesRegex(ValueError, 'cyclic'):
                graph.resolve(root, ['r8169'])

    def test_all_init_consumers_use_build_order(self):
        for name in ('installer-init', 'boot-init', 'runtime-init'):
            source = (INSTALLER / name).read_text()
            self.assertIn('done < /lib/modules/load-order', source)
            self.assertNotIn('for module in /lib/modules/*.ko', source)
