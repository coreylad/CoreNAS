#!/usr/bin/env python3
"""Disposable TCG/UEFI installer acceptance test. Never attach host disks.

Example: python3 deploy/debian/verification/verify_qemu.py --iso image.iso
 --ovmf-code /usr/share/OVMF/OVMF_CODE_4M.fd
 --ovmf-vars /usr/share/OVMF/OVMF_VARS_4M.fd --output /tmp/new-evidence
Dependencies: Python 3.10+, qemu-system-x86_64, xorriso, matching OVMF CODE/VARS.
The output MUST NOT exist. It retains the disposable 8GiB sparse disk, logs,
checksums, exact shell-quoted commands and result.json, even on failure.
No host mount, privilege escalation, KVM, build or qemu-img is used.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import selectors
import shlex
import shutil
import signal
import socket
import stat
import subprocess
import sys
import time
import urllib.error
import urllib.request

TOKEN = re.compile(rb'CoreNAS first-boot token \(store securely, shown once\): ([^\r\n]+)')
PROMPTS = [
    (b'Target disk path (for example /dev/sda; no auto-selection): ', b'/dev/sda\n'),
    (b'Type BACKUP VERIFIED to confirm a verified backup: ', b'BACKUP VERIFIED\n'),
    (b'Type INSTALL CORENAS TO /dev/sda to erase and install: ', b'INSTALL CORENAS TO /dev/sda\n'),
]
COMPLETE = b'CoreNAS installation completed.'
# Fixed diagnostics only: never copy guest text (which may contain tokens) to errors.
FATAL_SERIAL = (b'Kernel panic - not syncing', b'Attempted to kill init',
                b'invalid opcode', b'maximum recursion depth exceeded',
                b'CoreNAS installed boot configuration not found')
RUNTIME_SERIAL = (b'CoreNAS runtime Node launch failed',
                  b'CoreNAS runtime gateway exited:',
                  b'node: not found', b'/usr/bin/node: not found')
REFUSAL_SERIAL = (b'Unsafe install target:', b'Nothing was changed.',
                  b'nothing was changed.', b'Install refused; no further writes.')
FATAL_TAIL = max(map(len, FATAL_SERIAL + REFUSAL_SERIAL + RUNTIME_SERIAL)) - 1


def redact(data):
    return TOKEN.sub(b'CoreNAS first-boot token (store securely, shown once): [REDACTED]', data)


def regular(path):
    p = Path(path).absolute()
    if p.is_symlink() or not stat.S_ISREG(p.stat().st_mode):
        raise ValueError('input must be a non-symlink regular file: ' + str(p))
    # Commas are QEMU option separators; reject instead of ambiguous escaping.
    if ',' in str(p) or '\n' in str(p):
        raise ValueError('unsafe input path')
    return p.resolve()


def digest(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


class Conversation:
    def __init__(self):
        self.stage = 0
        self.data = b''
        self.token = None
        self.fatal_tail = b''
        self.gateway_listening = False
        self.lease_applied = False

    def diagnostics(self, http_state):
        # Allowlisted values only: never serialize token, serial, HTTP text or headers.
        allowed = {'not-attempted', 'ui-reached', 'transport-unreachable'}
        if http_state not in allowed and not re.fullmatch(r'http-status-[0-9]{3}', http_state):
            http_state = 'unknown'
        return {'token_complete': bool(self.token),
                'gateway_listening': self.gateway_listening,
                'dhcp_lease_applied': self.lease_applied,
                'forward_guest': '10.0.2.15:8080', 'http_state': http_state}

    def feed(self, chunk, send):
        # Check before prompt replies/completion and before truncating the buffer.
        # This runs for both install and installed boot, even without interaction.
        scan = self.fatal_tail + chunk
        self.fatal_tail = scan[-FATAL_TAIL:]
        if any(marker in scan for marker in FATAL_SERIAL):
            raise RuntimeError('guest kernel panic or invalid opcode; see redacted serial log')
        if any(marker in scan for marker in RUNTIME_SERIAL):
            raise RuntimeError('guest runtime launch failed; see redacted serial log')
        if any(marker in scan for marker in REFUSAL_SERIAL):
            raise RuntimeError('guest installer refused installation; see redacted serial log')
        self.data = (self.data + chunk)[-131072:]
        self.gateway_listening |= b'CoreNAS gateway listening on http://0.0.0.0:8080' in self.data
        self.lease_applied |= b'CoreNAS network lease applied:' in self.data
        match = TOKEN.search(self.data)
        if match and b'\n' in self.data[match.end():]:
            self.token = match[1].decode().strip()
        if self.stage < len(PROMPTS):
            prompt, answer = PROMPTS[self.stage]
            if prompt in self.data:
                if self.stage == 1 and not re.search(rb'Selected disk identity:\s*\r?\n[^\n]* /dev/sda|Selected disk identity:\s*\r?\n\s*/dev/sda', self.data):
                    raise RuntimeError('missing selected /dev/sda identity')
                send(answer)
                self.stage += 1
                self.data = self.data.split(prompt, 1)[1]
        if COMPLETE in self.data and self.stage != 3:
            raise RuntimeError('completion before both confirmations')
        return COMPLETE in self.data



BIOS_REFUSAL = b'BIOS installer boot verified; boot in UEFI to install.'


class BiosConversation:
    def __init__(self):
        self.data = b''

    def feed(self, chunk, send):
        self.data += chunk
        if len(self.data) > 1024 * 1024:
            raise RuntimeError('BIOS serial limit exceeded')
        if any(m in self.data for m in FATAL_SERIAL + RUNTIME_SERIAL):
            raise RuntimeError('BIOS guest failed')
        if any(m in self.data for m in (COMPLETE, *(p[0] for p in PROMPTS))):
            raise RuntimeError('BIOS reached install prompts or completion')
        return (b'CoreNAS Installer' in self.data and BIOS_REFUSAL in self.data
                and b'Install refused; no disks were changed.' in self.data)


def validate_iso_report(report):
    # Require two distinct bootable catalog entries, not filenames or prose.
    entries = re.findall(rb'El Torito boot img\s*:\s*(\d+)\s+(BIOS|UEFI)\s+y\s+', report)
    if {platform for _, platform in entries} != {b'BIOS', b'UEFI'} or len({n for n, _ in entries}) < 2:
        raise ValueError('ISO lacks distinct bootable BIOS/UEFI El Torito entries')
    for item in (b'grub2-mbr', b'eltorito.img', b'efiboot.img',
                 b'target-initrd.img', b'BOOTX64.EFI', b'vmlinuz', b'installer-initrd.img'):
        if item not in report:
            raise ValueError('ISO lacks hybrid system area or payload; see iso-validation.log')


class VM:
    def __init__(self, command, log, conversation=None):
        self.command, self.log = command, log
        self.process = None
        self.pending = b''
        self.conversation = conversation or Conversation()

    def __enter__(self):
        self.file = open(self.log, 'wb')
        try:
            self.process = subprocess.Popen(self.command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                            stderr=subprocess.STDOUT, start_new_session=True)
            self.selector = selectors.DefaultSelector()
            self.selector.register(self.process.stdout, selectors.EVENT_READ)
        except BaseException:
            self.file.close()
            raise
        return self

    def pump(self, interact=False):
        done = False
        for key, _ in self.selector.select(0.2):
            chunk = os.read(key.fileobj.fileno(), 8192)
            if not chunk:
                raise RuntimeError('QEMU serial closed unexpectedly')
            self.pending += chunk
            # Only persist complete lines so split token chunks cannot leak.
            if b'\n' in self.pending:
                lines, self.pending = self.pending.rsplit(b'\n', 1)
                self.file.write(redact(lines + b'\n'))
                self.file.flush()
            def send(answer):
                self.process.stdin.write(answer)
                self.process.stdin.flush()
            done = self.conversation.feed(chunk, send if interact else lambda _: None)
        if self.process.poll() is not None:
            raise RuntimeError('QEMU exited unexpectedly: ' + str(self.process.returncode))
        return done

    def __exit__(self, *_):
        try:
            if self.process and self.process.poll() is None:
                os.killpg(self.process.pid, signal.SIGTERM)
                try:
                    self.process.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    os.killpg(self.process.pid, signal.SIGKILL)
                    self.process.wait(timeout=10)
            if self.process:
                # Process is stopped; drain remaining serial without interpreting it.
                rest = self.process.stdout.read()
                self.file.write(redact(self.pending + rest))
                self.process.stdin.close()
                self.process.stdout.close()
        finally:
            self.selector.close()
            self.file.close()


def command(qemu, code, variables, disk, iso=None, port=None, bios=False):
    result = [qemu, '-machine', 'pc', '-accel', 'tcg',
              # Host tools/libraries are copied into both initrds. qemu64 (the
              # implicit default) lacks AVX/XSAVE and cannot run newer runtimes.
              # max exposes TCG's emulated features, not host/KVM passthrough.
              # Keep one vCPU: supported TCG targets default to multi-threading,
              # but extra guest CPUs can increase host contention; no speedup measured.
              '-cpu', 'max', '-m', '512', '-smp', '1',
              '-display', 'none', '-monitor', 'none', '-serial', 'stdio', '-no-reboot',
              '-drive', f'if=pflash,format=raw,readonly=on,file={code}',
              '-drive', f'if=pflash,format=raw,file={variables}',
              '-drive', f'file={disk},format=raw,if=none,id=install-disk',
              '-device', 'ide-hd,drive=install-disk,bus=ide.0,unit=0,serial=CORENAS-VERIFY-DISK',
              '-nic', ('user,model=e1000,hostfwd=tcp:127.0.0.1:' + str(port) + '-10.0.2.15:8080') if port else 'none',
              '-boot', 'order=d' if iso else 'order=c']
    if iso:
        result += ['-drive', f'file={iso},format=raw,if=ide,index=2,media=cdrom,readonly=on']
    if bios:
        # QEMU pc defaults to SeaBIOS; never attach OVMF pflash in this phase.
        for value in (f'if=pflash,format=raw,readonly=on,file={code}',
                      f'if=pflash,format=raw,file={variables}'):
            index = result.index(value)
            del result[index-1:index+1]
    return result


def request(port, path, token=None):
    req = urllib.request.Request(f'http://127.0.0.1:{port}{path}')
    if token:
        req.add_header('Authorization', 'Bearer ' + token)
    # Do not use environment proxy configuration or persist headers/body tokens.
    with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req, timeout=2) as response:
        return response.read(1024 * 1024)


def health_valid(h):
    return (h.get('ok') is True and h.get('status') == 'read-only-pre-alpha'
            and h.get('mode') == 'pre-alpha-read-only'
            and h.get('checks', {}).get('gateway') == 'ok'
            and h.get('checks', {}).get('firmwareMode') == 'uefi'
            and bool(h.get('identity', {}).get('hostname')))


def run(args, out):
    iso, code, template = map(regular, (args.iso, args.ovmf_code, args.ovmf_vars))
    with open(iso, 'rb') as f:
        f.seek(32769)
        if f.read(5) != b'CD001':
            raise ValueError('not an ISO9660 image')
    for firmware in (code, template):
        if not 64 * 1024 <= firmware.stat().st_size <= 16 * 1024 * 1024 or b'_FVH' not in firmware.read_bytes():
            raise ValueError('not a plausible OVMF firmware volume')
    qemu = shutil.which('qemu-system-x86_64')
    xorriso = shutil.which('xorriso')
    if not qemu or not xorriso:
        raise ValueError('qemu-system-x86_64 and xorriso must be installed')
    checksums = {str(p): digest(p) for p in (iso, code, template, Path(__file__).resolve())}
    (out / 'inputs.sha256.json').write_text(json.dumps(checksums, indent=2) + '\n')
    def record(cmd):
        with open(out / 'commands.txt', 'a') as f:
            f.write(shlex.join(cmd) + '\n')
    for executable in (qemu, xorriso):
        version_cmd = [executable, '--version' if executable == qemu else '-version']
        record(version_cmd)
        version = subprocess.run(version_cmd, capture_output=True, timeout=15, check=True)
        with open(out / 'tool-versions.log', 'ab') as f:
            f.write(version.stdout + version.stderr)
    cmd = [xorriso, '-indev', str(iso), '-report_el_torito', 'plain', '-report_system_area', 'plain', '-ls', '/payload', '/boot']
    record(cmd)
    result = subprocess.run(cmd, capture_output=True, timeout=60)
    report = result.stdout + result.stderr
    (out / 'iso-validation.log').write_bytes(report)
    if result.returncode:
        raise ValueError('ISO inspection failed; see iso-validation.log')
    validate_iso_report(report)
    disk = out / 'disposable-sda.raw'
    with open(disk, 'xb') as f:
        f.truncate(8 * 1024**3)
    # BIOS is a prompt/refusal gate only, never an installation success.
    cmd = command(qemu, code, template, disk, iso=iso, bios=True)
    record(cmd)
    with VM(cmd, out / 'serial-bios.log', conversation=BiosConversation()) as vm:
        deadline = time.monotonic() + args.install_timeout
        while time.monotonic() < deadline:
            if vm.pump():
                break
        else:
            raise TimeoutError('BIOS installer refusal deadline exceeded')
    with open(disk, 'rb') as f:
        if any(any(block) for block in iter(lambda: f.read(1024 * 1024), b'')):
            raise RuntimeError('BIOS phase modified disposable disk')
    (out / 'bios-checks.json').write_text(json.dumps({
        'installer_boot': 'BIOS', 'uefi_required_refusal': True,
        'install_prompts_reached': False, 'disk_unchanged': True,
        'installed_boot': 'UEFI-only'}, indent=2) + '\n')
    # Never reuse install firmware NVRAM: installed boot proves fallback loader.
    for phase in ('install', 'boot'):
        shutil.copyfile(template, out / (phase + '-vars.fd'))
    cmd = command(qemu, code, out / 'install-vars.fd', disk, iso=iso)
    record(cmd)
    with VM(cmd, out / 'serial-install.log') as vm:
        deadline = time.monotonic() + args.install_timeout
        while time.monotonic() < deadline:
            if vm.pump(interact=True):
                (out / 'installer-checks.json').write_text(json.dumps({
                    'target': '/dev/sda', 'selected_identity': True,
                    'backup_prompt_answered': vm.conversation.stage >= 2,
                    'erase_prompt_answered': vm.conversation.stage == 3,
                    'completion_marker': True}, indent=2) + '\n')
                break
        else:
            raise TimeoutError('installer deadline exceeded')
    # Host port 8080 by default; binding test is advisory, QEMU bind failures fail loudly.
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', args.port))
    cmd = command(qemu, code, out / 'boot-vars.fd', disk, port=args.port)
    record(cmd)
    with VM(cmd, out / 'serial-boot.log') as vm:
        deadline = time.monotonic() + args.boot_timeout
        next_http = 0
        http_state = 'not-attempted'
        while time.monotonic() < deadline:
            vm.pump()
            if not vm.conversation.token or time.monotonic() < next_http:
                continue
            next_http = time.monotonic() + 2
            try:
                page = request(args.port, '/')
                http_state = 'ui-reached'
                h = json.loads(request(args.port, '/api/v1/health', vm.conversation.token))
                if b'<html' not in page.lower() or not health_valid(h):
                    raise RuntimeError('HTTP responded but CoreNAS UI/UEFI health contract did not match')
                (out / 'http-verification.json').write_text(json.dumps({
                    'url': f'http://127.0.0.1:{args.port}', 'ui_html': True,
                    'health': h, 'authentication': 'ephemeral first-boot bearer (not retained)'}, indent=2) + '\n')
                break
            except urllib.error.HTTPError as error:
                # Status only, never response body/headers or exception text.
                http_state = 'http-status-' + str(error.code)
                if error.code in (401, 403):
                    raise RuntimeError('forwarded HTTP authentication rejected (status ' + str(error.code) + ')') from None
            except (urllib.error.URLError, TimeoutError, ConnectionError):
                http_state = 'transport-unreachable'
                continue
        else:
            (out / 'boot-diagnostics.json').write_text(json.dumps(
                vm.conversation.diagnostics(http_state), indent=2) + '\n')
            raise TimeoutError('installed boot/forwarded authenticated HTTP deadline exceeded; see boot-diagnostics.json')
    (out / 'installed-disk.sha256').write_text(digest(disk) + '  disposable-sda.raw\n')


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for name in ('iso', 'ovmf-code', 'ovmf-vars', 'output'):
        p.add_argument('--' + name, required=True)
    p.add_argument('--install-timeout', type=int, default=600,
                   help='installer deadline in seconds (positive integer; default: 600); raise for slow TCG hosts')
    p.add_argument('--boot-timeout', type=int, default=300,
                   help='separate installed-boot/authenticated HTTP deadline in seconds (positive integer; default: 300)')
    p.epilog = ('Guest resources remain fixed at 512 MiB and one vCPU. TCG supports '
                'multi-threading on supported hosts/guests, but two vCPUs are not a '
                'measured speedup and may increase shared-host contention.')
    p.add_argument('--port', type=int, default=8080)
    a = p.parse_args(argv)
    out = Path(a.output).absolute()
    if any(c in str(out) for c in ',\n') or min(a.install_timeout, a.boot_timeout) <= 0 or not 1024 <= a.port <= 65535:
        p.error('invalid output, timeout or port')
    # Reject symlink ancestors, existing directories and missing parents. Never clobber.
    if any(parent.is_symlink() for parent in (out, *out.parents)):
        p.error('symlink output path forbidden')
    try:
        out.mkdir(mode=0o700)
    except OSError:
        p.error('output must be a new directory under an existing real parent')
    for name in ('serial-bios.log', 'serial-install.log', 'serial-boot.log', 'commands.txt'):
        (out / name).touch()
    def interrupted(signum, _frame):
        raise InterruptedError('signal ' + str(signum))
    signal.signal(signal.SIGTERM, interrupted)
    (out / 'invocation.json').write_text(json.dumps(vars(a), indent=2) + '\n')
    status = {'ok': False}
    try:
        run(a, out)
        status = {'ok': True}
    except BaseException as e:
        # Never stringify HTTP requests, response headers, or serial data.
        status['error'] = type(e).__name__
        if isinstance(e, (RuntimeError, ValueError, TimeoutError, InterruptedError)):
            status['detail'] = str(e)
        print('FAIL: ' + type(e).__name__ + ': ' + status.get('detail', 'see retained logs') + '; evidence: ' + str(out), file=sys.stderr)
        return 1
    finally:
        (out / 'result.json').write_text(json.dumps(status, indent=2) + '\n')
    print('PASS: evidence: ' + str(out))
    return 0


if __name__ == '__main__':
    sys.exit(main())
