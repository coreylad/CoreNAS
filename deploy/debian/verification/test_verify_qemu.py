"""Lightweight tests only: python3 -m unittest discover -s deploy/debian/verification -v"""
import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

import verify_qemu as v


class HarnessTests(unittest.TestCase):
    def test_bios_refusal_split_and_never_prompts(self):
        data = (b'CoreNAS Installer\n' + v.BIOS_REFUSAL +
                b'\nInstall refused; no disks were changed.\n')
        for split in range(len(data) + 1):
            c = v.BiosConversation()
            c.feed(data[:split], lambda _: self.fail('BIOS sent input'))
            self.assertTrue(c.feed(data[split:], lambda _: self.fail('BIOS sent input')))
        for forbidden in (v.COMPLETE, *(p[0] for p in v.PROMPTS), *v.FATAL_SERIAL):
            with self.assertRaises(RuntimeError):
                v.BiosConversation().feed(data + forbidden, lambda _: None)

    def test_bios_command_no_ovmf(self):
        cmd = v.command('qemu', '/code', '/vars', '/scratch', iso='/iso', bios=True)
        self.assertFalse(any('pflash' in a for a in cmd))
        self.assertIn('order=d', cmd)
        self.assertFalse(any('/dev/' in a for a in cmd))

    def test_catalog_requires_both_bootable_distinct_entries(self):
        valid = (b'El Torito boot img : 1 BIOS y none\n'
                 b'El Torito boot img : 2 UEFI y none\n'
                 b'grub2-mbr eltorito.img efiboot.img target-initrd.img BOOTX64.EFI vmlinuz installer-initrd.img')
        v.validate_iso_report(valid)
        for bad in (valid.replace(b'BIOS y', b'BIOS n'),
                    valid.replace(b'2 UEFI', b'1 UEFI'),
                    valid.replace(b'grub2-mbr', b'MBR'),
                    valid.replace(b'1 BIOS', b'1 UEFI')):
            with self.assertRaises(ValueError):
                v.validate_iso_report(bad)

    def test_deadline_defaults_and_overrides_recorded(self):
        for extra, expected in (([], (600, 300)),
                                (['--install-timeout', '1200', '--boot-timeout', '450'], (1200, 450))):
            with self.subTest(extra=extra), tempfile.TemporaryDirectory() as d:
                out = Path(d) / 'evidence'
                argv = ['--iso', 'unused', '--ovmf-code', 'unused', '--ovmf-vars', 'unused',
                        '--output', str(out)] + extra
                with patch.object(v, 'run') as run, contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(v.main(argv), 0)
                args = run.call_args.args[0]
                self.assertEqual((args.install_timeout, args.boot_timeout), expected)
                recorded = json.loads((out / 'invocation.json').read_text())
                self.assertEqual((recorded['install_timeout'], recorded['boot_timeout']), expected)

    def test_invalid_deadlines_rejected_before_output_or_run(self):
        for flag in ('--install-timeout', '--boot-timeout'):
            for value in ('0', '-1', '1.5', 'not-an-int'):
                with self.subTest(flag=flag, value=value), tempfile.TemporaryDirectory() as d:
                    out = Path(d) / 'evidence'
                    argv = ['--iso', 'unused', '--ovmf-code', 'unused', '--ovmf-vars', 'unused',
                            '--output', str(out), flag, value]
                    with patch.object(v, 'run') as run, contextlib.redirect_stderr(io.StringIO()):
                        with self.assertRaises(SystemExit) as error:
                            v.main(argv)
                    self.assertEqual(error.exception.code, 2)
                    run.assert_not_called()
                    self.assertFalse(out.exists())

    def test_prompts_not_early_and_split(self):
        c, sent = v.Conversation(), []
        c.feed(b'CoreNAS installer\n', sent.append)
        self.assertEqual(sent, [])
        for part in (v.PROMPTS[0][0][:20], v.PROMPTS[0][0][20:]):
            c.feed(part, sent.append)
        self.assertEqual(sent, [b'/dev/sda\n'])
        c.feed(b'\nSelected disk identity:\n/dev/sda 8G QEMU HARDDISK\n', sent.append)
        c.feed(v.PROMPTS[1][0], sent.append)
        c.feed(v.PROMPTS[2][0], sent.append)
        self.assertTrue(c.feed(v.COMPLETE, sent.append))
        self.assertEqual(sent, [p[1] for p in v.PROMPTS])

    def test_refusal_every_split(self):
        for marker in v.REFUSAL_SERIAL:
            for split in range(len(marker) + 1):
                c, sent = v.Conversation(), []
                with self.assertRaisesRegex(RuntimeError, 'installer refused'):
                    c.feed(marker[:split], sent.append)
                    c.feed(marker[split:] + v.PROMPTS[0][0] + v.COMPLETE, sent.append)
                self.assertEqual(sent, [])

    def test_refusal_before_truncation_and_process_cleanup(self):
        with self.assertRaisesRegex(RuntimeError, 'installer refused'):
            v.Conversation().feed(v.REFUSAL_SERIAL[0] + b'x' * 140000, lambda _: None)
        with tempfile.TemporaryDirectory() as d:
            log = Path(d) / 'serial'
            script = ("import time; print('Unsafe install target: missing stable serial/WWN',"
                      "flush=True); time.sleep(60)")
            with self.assertRaisesRegex(RuntimeError, 'installer refused'):
                with v.VM([sys.executable, '-u', '-c', script], log) as vm:
                    deadline = time.monotonic() + 5
                    while time.monotonic() < deadline:
                        vm.pump(True)
                    self.fail('installer refusal did not fail fast')
            self.assertIsNotNone(vm.process.poll())
            self.assertIn(b'Unsafe install target:', log.read_bytes())

    def test_missing_identity(self):
        c = v.Conversation()
        c.feed(v.PROMPTS[0][0], lambda _: None)
        with self.assertRaisesRegex(RuntimeError, 'identity'):
            c.feed(v.PROMPTS[1][0], lambda _: None)

    def test_out_of_order_never_answers(self):
        c, sent = v.Conversation(), []
        c.feed(v.PROMPTS[2][0], sent.append)
        self.assertFalse(sent)
        with self.assertRaises(RuntimeError):
            c.feed(v.COMPLETE, sent.append)

    def test_token_split_and_redacted(self):
        c = v.Conversation()
        line = b'CoreNAS first-boot token (store securely, shown once): test-secret\n'
        c.feed(line[:-4], lambda _: None)
        self.assertIsNone(c.token)
        c.feed(line[-4:], lambda _: None)
        self.assertEqual(c.token, 'test-secret')
        self.assertNotIn(b'test-secret', v.redact(line))

    def test_token_all_splits_crlf_and_safe_timeout_diagnostics(self):
        line = b'CoreNAS first-boot token (store securely, shown once): fixture-only-secret\r\n'
        for split in range(len(line) + 1):
            c = v.Conversation()
            c.feed(line[:split], lambda _: None)
            c.feed(line[split:], lambda _: None)
            self.assertEqual(c.token, 'fixture-only-secret')
            data = c.diagnostics('transport-unreachable')
            self.assertTrue(data['token_complete'])
            self.assertFalse(data['dhcp_lease_applied'])
            self.assertNotIn(c.token, json.dumps(data))
            self.assertEqual(c.diagnostics(c.token)['http_state'], 'unknown')
        c.feed(b'CoreNAS network lease applied: eth0\n'
               b'CoreNAS gateway listening on http://0.0.0.0:8080\n', lambda _: None)
        self.assertTrue(c.diagnostics('http-status-401')['gateway_listening'])
        self.assertTrue(c.diagnostics('http-status-401')['dhcp_lease_applied'])

    def test_fatal_serial_every_split_before_replies_or_success(self):
        for marker in v.FATAL_SERIAL:
            for split in range(len(marker) + 1):
                with self.subTest(marker=marker, split=split):
                    c, sent = v.Conversation(), []
                    with self.assertRaisesRegex(RuntimeError, 'guest kernel panic'):
                        c.feed(marker[:split], sent.append)
                        c.feed(marker[split:] + v.PROMPTS[0][0] + v.COMPLETE, sent.append)
                    self.assertEqual(sent, [])

    def test_fatal_serial_before_buffer_truncation(self):
        with self.assertRaisesRegex(RuntimeError, 'guest kernel panic'):
            v.Conversation().feed(v.FATAL_SERIAL[0] + b'x' * 140000, lambda _: None)

    def test_fake_process_panic_install_and_boot_redacted_cleanup(self):
        # Sleep after the panic: a timeout/EOF must not be needed to fail.
        for interact in (True, False):
            with self.subTest(interact=interact), tempfile.TemporaryDirectory() as d:
                log = Path(d) / 'serial'
                script = ("import sys,time; "
                          "sys.stdout.write('CoreNAS first-boot token (store securely, shown once): do-not-leak'); "
                          "sys.stdout.flush(); time.sleep(.05); "
                          "print('\\nKernel pan',end='',flush=True); time.sleep(.05); "
                          "print('ic - not syncing: Attempted to kill init!',flush=True); time.sleep(60)")
                with self.assertRaisesRegex(RuntimeError, 'guest kernel panic') as error:
                    with v.VM([sys.executable, '-u', '-c', script], log) as vm:
                        deadline = time.monotonic() + 5
                        while time.monotonic() < deadline:
                            vm.pump(interact)
                        self.fail('fatal serial was not detected promptly')
                self.assertIsNotNone(vm.process.poll())
                # The panic diagnostic deliberately contains no guest text.
                self.assertNotIn('do-not-leak', str(error.exception))
                data = log.read_bytes()
                self.assertIn(b'[REDACTED]', data)
                self.assertNotIn(b'do-not-leak', data)

    def test_commands_disk_only_and_fresh_vars(self):
        install = v.command('qemu', '/code', '/install-vars', '/scratch', iso='/iso')
        boot = v.command('qemu', '/code', '/boot-vars', '/scratch', port=8080)
        self.assertIn('tcg', install)
        self.assertIn('512', install)
        self.assertIn('file=/scratch,format=raw,if=none,id=install-disk', install)
        self.assertIn('ide-hd,drive=install-disk,bus=ide.0,unit=0,serial=CORENAS-VERIFY-DISK', install)
        for cmd in (install, boot):
            self.assertEqual(cmd[cmd.index('-cpu') + 1], 'max')
            self.assertEqual(cmd[cmd.index('-smp') + 1], '1')
            self.assertEqual(cmd[cmd.index('-m') + 1], '512')
            self.assertEqual(cmd[cmd.index('-accel') + 1], 'tcg')
            for i, arg in enumerate(cmd[:-1]):
                if arg == '-drive':
                    self.assertNotIn('serial=', cmd[i + 1])
        self.assertIn('user,model=e1000,hostfwd=tcp:127.0.0.1:8080-10.0.2.15:8080', boot)
        self.assertFalse(any('/iso' in x or '/install-vars' in x or 'cdrom' in x for x in boot))
        self.assertFalse(any('/dev/' in x or 'kvm' in x for x in install + boot))

    def test_health_rejects_generic_http(self):
        self.assertFalse(v.health_valid({'ok': True}))
        h = {'ok': True, 'status': 'read-only-pre-alpha', 'mode': 'pre-alpha-read-only',
             'checks': {'gateway': 'ok', 'firmwareMode': 'uefi'}, 'identity': {'hostname': 'corenas'}}
        self.assertTrue(v.health_valid(h))
        h['checks']['firmwareMode'] = 'bios'
        self.assertFalse(v.health_valid(h))

    def test_reject_inputs(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            (p / 'real').write_text('input')
            (p / 'link').symlink_to(p / 'real')
            with self.assertRaises(ValueError):
                v.regular(p / 'link')
            with self.assertRaises(ValueError):
                v.regular(p)

    def test_preexisting_output_preserved(self):
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stderr(io.StringIO()):
            p = Path(d)
            (p / 'keep').write_text('keep')
            with self.assertRaises(SystemExit):
                v.main(['--iso', 'none', '--ovmf-code', 'none', '--ovmf-vars', 'none', '--output', d])
            self.assertEqual((p / 'keep').read_text(), 'keep')

    def test_output_symlink_parent_rejected(self):
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stderr(io.StringIO()):
            p = Path(d)
            (p / 'link').symlink_to(p, target_is_directory=True)
            with self.assertRaises(SystemExit):
                v.main(['--iso', 'none', '--ovmf-code', 'none', '--ovmf-vars', 'none', '--output', str(p / 'link' / 'out')])
            self.assertFalse((p / 'out').exists())

    def test_preflight_failure_retains_all_logs(self):
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stderr(io.StringIO()):
            out = Path(d) / 'evidence'
            self.assertEqual(v.main(['--iso', '/no-such-iso', '--ovmf-code', 'none', '--ovmf-vars', 'none', '--output', str(out)]), 1)
            for name in ('serial-install.log', 'serial-boot.log', 'commands.txt', 'result.json', 'invocation.json'):
                self.assertTrue((out / name).is_file())
            self.assertFalse(json.loads((out / 'result.json').read_text())['ok'])

    def test_fake_process_prompt_and_cleanup(self):
        script = "import sys,time; print('Target disk path (for example /dev/sda; no auto-selection): ',end='',flush=True); x=sys.stdin.readline(); print('got='+x,flush=True); time.sleep(60)"
        with tempfile.TemporaryDirectory() as d:
            log = Path(d) / 'serial'
            with v.VM([sys.executable, '-u', '-c', script], log) as vm:
                end = time.monotonic() + 5
                while vm.conversation.stage == 0 and time.monotonic() < end:
                    vm.pump(True)
                self.assertEqual(vm.conversation.stage, 1)
            self.assertIsNotNone(vm.process.poll())
            self.assertIn(b'Target disk path', log.read_bytes())

    def test_fake_process_secret_redaction_on_exception(self):
        script = "import sys,time; sys.stdout.write('CoreNAS first-boot token (store securely, shown once): '); sys.stdout.flush(); time.sleep(.1); print('do-not-retain',flush=True); time.sleep(60)"
        with tempfile.TemporaryDirectory() as d:
            log = Path(d) / 'serial'
            with self.assertRaisesRegex(RuntimeError, 'test failure'):
                with v.VM([sys.executable, '-u', '-c', script], log) as vm:
                    end = time.monotonic() + 5
                    while not vm.conversation.token and time.monotonic() < end:
                        vm.pump()
                    self.assertEqual(vm.conversation.token, 'do-not-retain')
                    raise RuntimeError('test failure')
            self.assertNotIn(b'do-not-retain', log.read_bytes())
            self.assertIn(b'[REDACTED]', log.read_bytes())
            self.assertIsNotNone(vm.process.poll())

    def test_full_orchestration_with_fake_vms(self):
        import argparse
        import subprocess
        calls = []
        health = {'ok': True, 'status': 'read-only-pre-alpha', 'mode': 'pre-alpha-read-only',
                  'checks': {'gateway': 'ok', 'firmwareMode': 'uefi'}, 'identity': {'hostname': 'corenas'}}
        class FakeVM:
            def __init__(self, cmd, log, conversation=None):
                calls.append(cmd)
                self.conversation = v.Conversation()
                self.conversation.stage = 3
                self.conversation.token = 'in-memory-only'
                Path(log).write_text('fake serial\n')
            def __enter__(self):
                return self
            def __exit__(self, *_):
                pass
            def pump(self, interact=False):
                return True
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            iso = root / 'test.iso'
            iso.write_bytes(b'\0' * 32769 + b'CD001')
            code, variables = root / 'code.fd', root / 'vars.fd'
            for f in (code, variables):
                f.write_bytes(b'_FVH' + b'\0' * 65536)
            out = root / 'out'
            out.mkdir()
            args = argparse.Namespace(iso=iso, ovmf_code=code, ovmf_vars=variables,
                                      install_timeout=10, boot_timeout=10, port=8080)
            report = b'El Torito boot img : 1 BIOS y none\nEl Torito boot img : 2 UEFI y none\ngrub2-mbr eltorito.img efiboot.img target-initrd.img BOOTX64.EFI vmlinuz installer-initrd.img'
            with patch.object(v, 'VM', FakeVM), patch.object(v.shutil, 'which', side_effect=lambda x: '/fake/' + x), \
                 patch.object(v.subprocess, 'run', return_value=subprocess.CompletedProcess([], 0, report, b'')), \
                 patch.object(v, 'digest', return_value='fake-sha256'), \
                 patch.object(v, 'request', side_effect=[b'<html>CoreNAS</html>', json.dumps(health).encode()]) as request, \
                 patch.object(v.socket, 'socket'):
                v.run(args, out)
            self.assertEqual(len(calls), 3)
            self.assertEqual(request.call_args_list[0].args, (8080, '/'))
            self.assertEqual(request.call_args_list[1].args,
                             (8080, '/api/v1/health', 'in-memory-only'))
            self.assertFalse(any('test.iso' in arg or 'install-vars' in arg for arg in calls[2]))
            self.assertEqual((out / 'boot-vars.fd').read_bytes(), variables.read_bytes())
            self.assertTrue(json.loads((out / 'installer-checks.json').read_text())['erase_prompt_answered'])
            self.assertNotIn('in-memory-only', (out / 'http-verification.json').read_text())
            self.assertTrue((out / 'inputs.sha256.json').exists())

    def test_fake_process_early_exit(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(RuntimeError):
                with v.VM([sys.executable, '-c', 'pass'], Path(d) / 'serial') as vm:
                    for _ in range(50):
                        vm.pump()


if __name__ == '__main__':
    unittest.main()
