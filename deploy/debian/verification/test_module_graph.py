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
            dep = root / 'modules.dep'
            dep.write_text(dep.read_text().replace('libphy.ko:\n', 'libphy.ko: r8169.ko\n'))
            with self.assertRaisesRegex(ValueError, 'cyclic'):
                graph.resolve(root, ['r8169'])

    def test_optional_absent_builtin_and_required_precedence(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self.fixture(root)
            self.assertEqual(graph.resolve(root, ['ahci'], ['ehci-pci']), [])
            with (root / 'modules.builtin').open('a') as f:
                f.write('kernel/ehci-pci.ko\n')
            self.assertEqual(graph.resolve(root, ['ehci_pci']), [])
            with self.assertRaisesRegex(ValueError, 'absent'):
                graph.resolve(root, ['ext4'], ['ehci-pci'])
            with self.assertRaisesRegex(ValueError, 'unsupported optional'):
                graph.resolve(root, [], ['ext4'])
            with self.assertRaisesRegex(ValueError, 'absent'):
                graph.resolve(root, ['ehci-hcd'], ['ehci-hcd'])

    def test_optional_present_broken_closure_is_not_skipped(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self.fixture(root)
            (root / 'ehci-pci.ko').touch()
            with (root / 'modules.dep').open('a') as f:
                f.write('ehci-pci.ko: missing.ko\n')
            with self.assertRaisesRegex(ValueError, 'missing module dependency'):
                graph.resolve(root, [], ['ehci-pci'])
            (root / 'modules.dep').write_text('ehci-pci.ko: ehci-pci.ko\n')
            with self.assertRaisesRegex(ValueError, 'cyclic'):
                graph.resolve(root, [], ['ehci-pci'])

    def test_missing_and_malformed_metadata_fail_even_for_optional(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self.fixture(root)
            for filename in ('modules.dep', 'modules.builtin'):
                original = (root / filename).read_text()
                (root / filename).unlink()
                with self.assertRaises(FileNotFoundError):
                    graph.resolve(root, [], ['ehci-pci'])
                (root / filename).write_text(original)
            for record in ('garbage', '../escape.ko:', '/absolute.ko:',
                           'ehci-pci.ko: ../escape.ko', 'x.ko: :',
                           'x.ko:\nx.ko:', 'x-y.ko:\nx_y.ko:'):
                (root / 'modules.dep').write_text(record + '\n')
                with self.subTest(record=record), self.assertRaises(ValueError):
                    graph.resolve(root, [], ['ehci-pci'])
            (root / 'modules.dep').write_text('')
            (root / 'modules.builtin').write_text('not a module\n')
            with self.assertRaisesRegex(ValueError, 'malformed'):
                graph.resolve(root, [], ['ehci-pci'])

    def test_build_keeps_required_storage_and_generic_default(self):
        source = (INSTALLER.parent / 'build-installer-iso.sh').read_text()
        self.assertIn("-name 'vmlinuz-*-generic'", source)
        self.assertIn('KERNEL=${CORENAS_KERNEL:-}', source)
        modules = source.split('modules=(', 1)[1].split(')', 1)[0].split()
        for required in ('ahci', 'sd_mod', 'ext4', 'vfat', 'usb-storage',
                         'xhci-pci', 'virtio_pci', 'virtio_blk'):
            self.assertIn(required, modules)
        self.assertIn('"${modules[@]}" isofs "${optional_hardware[@]}"', source)

    def test_all_init_consumers_use_build_order(self):
        for name in ('installer-init', 'boot-init', 'runtime-init'):
            source = (INSTALLER / name).read_text()
            self.assertIn('done < /lib/modules/load-order', source)
            self.assertNotIn('for module in /lib/modules/*.ko', source)
