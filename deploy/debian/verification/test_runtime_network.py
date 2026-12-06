"""DHCP event fixtures: fake ip only, no host networking or filesystem changes."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class RuntimeNetworkTests(unittest.TestCase):
    def event(self, event, **lease):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            log = root / 'calls'
            fake = root / 'ip'
            fake.write_text('#!/bin/sh\nprintf "%s\\n" "$*" >> "$CALLS"\n')
            fake.chmod(0o755)
            script = root / 'dhcp'
            script.write_text((ROOT / 'installer/runtime-dhcp').read_text().replace(
                '/etc/resolv.conf', str(root / 'resolv.conf')))
            env = dict(os.environ, PATH=d + ':' + os.environ['PATH'], CALLS=str(log),
                       interface='eth0', ip='10.0.2.15', subnet='255.255.255.0',
                       router='10.0.2.2 10.0.2.3', dns='10.0.2.3')
            env.update(lease)
            result = subprocess.run(['sh', str(script), event], env=env, capture_output=True)
            return result, log.read_text() if log.exists() else '', (
                (root / 'resolv.conf').read_text() if (root / 'resolv.conf').exists() else '')

    def test_bound_and_renew_apply_address_route_dns(self):
        for event in ('bound', 'renew'):
            result, calls, dns = self.event(event)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('-4 addr add 10.0.2.15/255.255.255.0 dev eth0', calls)
            self.assertIn('route add default via 10.0.2.2 dev eth0', calls)
            self.assertNotIn('route flush', calls)  # preserve connected route
            self.assertNotIn('via 10.0.2.3', calls)
            self.assertEqual(dns, 'nameserver 10.0.2.3\n')

    def test_deconfig_and_no_router(self):
        result, calls, _ = self.event('deconfig')
        self.assertEqual(result.returncode, 0)
        self.assertEqual(calls, '-4 addr flush dev eth0\n')
        result, calls, dns = self.event('bound', router='', dns='')
        self.assertEqual(result.returncode, 0)
        self.assertNotIn('route add', calls)
        self.assertEqual(dns, '')

    def test_missing_lease_fails_before_network_mutation(self):
        result, calls, _ = self.event('bound', subnet='')
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(calls, '')

    def test_runtime_and_packaging_use_explicit_executable_hook(self):
        init = (ROOT / 'installer/runtime-init').read_text()
        self.assertIn('-s /sbin/corenas-dhcp', init)
        self.assertNotIn('udhcpc -b', init)
        self.assertIn('ip -4 addr show dev', init)
        build = (ROOT / 'build-installer-iso.sh').read_text()
        self.assertIn('installer/runtime-dhcp', build)
        self.assertIn('chmod 0755 "$BUILD_DIR/target-root/sbin/corenas-dhcp"', build)
