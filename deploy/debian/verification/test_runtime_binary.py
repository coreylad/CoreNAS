"""Small runtime staging fixtures; no ISO build or VM."""
import contextlib
import io
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'installer'))
import runtime_binary as runtime
import verify_qemu as v


class RuntimeTests(unittest.TestCase):
    def test_nonstandard_and_symlink_source_stages_fixed_executable(self):
        for location in ('opt/hostedtoolcache/node/24/bin/node', 'usr/local/bin/node'):
            with self.subTest(location=location), tempfile.TemporaryDirectory() as d:
                base = Path(d)
                source = base / location
                source.parent.mkdir(parents=True)
                shutil.copy2('/bin/true', source)
                link = base / 'selected-node'
                link.symlink_to(source)
                root = base / 'root'
                with contextlib.redirect_stdout(io.StringIO()):
                    runtime.stage(link, root)
                target = root / 'usr/bin/node'
                self.assertTrue(os.access(target, os.X_OK))
                self.assertFalse(target.is_symlink())
                loader = runtime.interpreter(source)
                self.assertTrue((root / loader.lstrip('/')).is_file())
                # A privileged test also proves no dependency accidentally came
                # from host library fallback during the non-root loader smoke.
                if os.geteuid() == 0:
                    subprocess.run(['chroot', str(root), '/usr/bin/node', '--version'],
                                   check=True, capture_output=True)
                self.assertFalse((root / location).exists())

    def test_unresolved_library_fails_before_copy(self):
        with tempfile.TemporaryDirectory() as d:
            result = subprocess.CompletedProcess([], 0, 'libnode.so => not found\n', '')
            with patch.object(runtime.subprocess, 'run', return_value=result):
                with self.assertRaisesRegex(ValueError, 'unresolved'):
                    runtime.stage('/bin/true', Path(d) / 'root')
            self.assertFalse((Path(d) / 'root/usr/bin/node').exists())

    def test_missing_interpreter_fails(self):
        with tempfile.TemporaryDirectory() as d:
            result = subprocess.CompletedProcess([], 0, '', '')
            with patch.object(runtime, 'interpreter', return_value='/missing/ld.so'), \
                    patch.object(runtime.subprocess, 'run', return_value=result):
                with self.assertRaisesRegex(ValueError, 'missing runtime ELF dependency'):
                    runtime.stage('/bin/true', Path(d) / 'root')

    def test_script_and_wrong_architecture_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / 'node'
            for data in (b'#!/bin/sh\n', Path('/bin/true').read_bytes()):
                data = bytearray(data)
                if data.startswith(b'\x7fELF'):
                    struct.pack_into('<H', data, 18, 183)
                path.write_bytes(data)
                with self.assertRaisesRegex(ValueError, 'x86_64 ELF'):
                    runtime.interpreter(path)

    def test_runtime_launch_contract(self):
        base = Path(__file__).resolve().parents[1]
        script = (base / 'installer/runtime-init').read_text()
        self.assertIn('/usr/bin/node --version', script)
        self.assertIn('/usr/bin/node /opt/corenas/gateway/server.mjs', script)
        self.assertIn('wait "$gateway_pid"', script)
        builder = (base / 'build-installer-iso.sh').read_text()
        self.assertIn('runtime_binary.py" "$(command -v node)"', builder)

    def test_runtime_failure_every_split(self):
        for marker in v.RUNTIME_SERIAL:
            for split in range(len(marker) + 1):
                c, sent = v.Conversation(), []
                with self.assertRaisesRegex(RuntimeError, 'runtime launch failed'):
                    c.feed(marker[:split], sent.append)
                    c.feed(marker[split:] + v.PROMPTS[0][0] + v.COMPLETE, sent.append)
                self.assertEqual(sent, [])

    def test_runtime_failure_process_cleanup(self):
        with tempfile.TemporaryDirectory() as d:
            script = "import time; print('/sbin/init: line 30: node: not found', flush=True); time.sleep(60)"
            with self.assertRaisesRegex(RuntimeError, 'runtime launch failed'):
                with v.VM([sys.executable, '-u', '-c', script], Path(d) / 'serial') as vm:
                    while True:
                        vm.pump(False)
            self.assertIsNotNone(vm.process.poll())
