"""Non-destructive mocks and real lsblk parser checks on a regular file."""
from pathlib import Path
import subprocess
import unittest
import tempfile
import shlex
import re
import os
import shutil

INIT = Path(__file__).resolve().parents[1] / 'installer/installer-init'
HELPERS = INIT.read_text().split('# INSTALLER_MAIN', 1)[0]
MOCKS = r'''
SAFETY_SYSFS_ROOT=/nonexistent-fixture-sysfs
safety_is_block() { [ "$BLOCK" = 1 ]; }
readlink() { printf '%s\n' "$CANON"; }
lsblk() {
 case "$*" in
 '-dnro TYPE '*) echo "$KIND" ;;
 '-dnro SERIAL '*) printf '%s\n' "$SERIAL" ;;
 '-dnro WWN '*) printf '%s\n' "$WWN" ;;
 '-dnro MAJ:MIN '*) echo 8:0 ;;
 '-bdnro SIZE '*) echo 8589934592 ;;
 '--noheadings --raw --output MAJ:MIN,RO,MOUNTPOINTS '*)
 [ "$FAIL_TREE" = 0 ] || return 1
 printf '%s\n' "$TREE" ;;
 '--inverse --noheadings --raw --output MAJ:MIN '*) printf '%s\n' "$PARENTS" ;;
 *) return 1 ;;
 esac
}
sfdisk() { echo WOULD_PARTITION; }
BLOCK=1
CANON=/dev/sda
KIND=disk
SERIAL=CORENAS-VERIFY-DISK
WWN=
FAIL_TREE=0
TREE='8:0 0
8:1 0'
PARENTS=11:0
'''

class InstallerSafetyTests(unittest.TestCase):
 def gate(self, setup='', target='/dev/sda', action=None):
  with tempfile.TemporaryDirectory() as root:
   return subprocess.run(['sh', '-c', HELPERS + MOCKS + '\nSAFETY_SYSFS_ROOT=' + shlex.quote(root) + '\n' + setup + '\n' + (action or f"safety_identity '{target}' /dev/sr0\n")], text=True, capture_output=True)

 def test_firmware_gate(self):
  with tempfile.TemporaryDirectory() as root:
   action = 'SAFETY_FIRMWARE_ROOT=' + shlex.quote(root) + '; safety_firmware'
   r = self.gate(action=action)
   self.assertNotEqual(r.returncode, 0)
   self.assertIn('boot in UEFI to install', r.stdout)
   Path(root, 'efi').mkdir()
   self.assertEqual(self.gate(action=action).returncode, 0)
  main = INIT.read_text().split('# INSTALLER_MAIN', 1)[1]
  self.assertLess(main.index('safety_firmware ||'), main.index('mdev -s'))
  self.assertLess(main.index('safety_firmware ||'), main.index('read target'))

 def test_valid(self):
  r = self.gate()
  self.assertEqual(r.returncode, 0, r.stderr)
  self.assertIn('serial=CORENAS-VERIFY-DISK', r.stdout)
  self.assertEqual(self.gate('SERIAL=; WWN=0x1234').returncode, 0)

 def test_ineligible(self):
  for setup in ('SERIAL=; WWN=', "SERIAL='  '; WWN=' '", 'KIND=part', "TREE='8:0 0 /'", "TREE='8:0 0\n8:1 0 /mnt/data'", "TREE='8:0 0\n8:1 0 [SWAP]'", "TREE='8:0 1'", "TREE='8:0 0\n8:1 1'", 'PARENTS=8:0', "PARENTS='8:1\n8:0'", 'TREE=', 'PARENTS=', 'FAIL_TREE=1', 'BLOCK=0', 'CANON=/dev/sdb'):
   with self.subTest(setup=setup):
    self.assertNotEqual(self.gate(setup).returncode, 0)
  self.assertNotEqual(self.gate('KIND=part; CANON=/dev/sda1', '/dev/sda1').returncode, 0)

 def test_invalid_paths(self):
  for target in ('sda', '/tmp/sda', '/dev/', '/dev/../sda', '/dev/disk/by-id/foo', '/dev/sda;echo', '/dev/sda x'):
   with self.subTest(target=target):
    self.assertNotEqual(self.gate(target=target).returncode, 0)

 def test_post_confirmation_drift(self):
  for mutation in ('SERIAL=changed', 'SERIAL=', 'KIND=part', "TREE='8:0 0 /'", "TREE='8:0 1'", "PARENTS='8:1\n8:0'"):
   action = 'identity=$(safety_identity /dev/sda /dev/sr0) || exit 99\n' + mutation + '\nsafety_partition /dev/sda /dev/sr0 "$identity"\n'
   with self.subTest(mutation=mutation):
    r = self.gate(action=action)
    self.assertNotEqual(r.returncode, 0)
    self.assertNotIn('WOULD_PARTITION', r.stdout)

 def test_partition_unchanged(self):
  r = self.gate(action='identity=$(safety_identity /dev/sda /dev/sr0)\nsafety_partition /dev/sda /dev/sr0 "$identity"\n')
  self.assertEqual(r.returncode, 0, r.stderr)
  self.assertIn('WOULD_PARTITION', r.stdout)

 def test_confirmation_order(self):
  main = INIT.read_text().split('# INSTALLER_MAIN', 1)[1]
  self.assertLess(main.index('identity=$(safety_identity'), main.index('read backup'))
  self.assertLess(main.index('read backup'), main.index('read confirm'))
  self.assertLess(main.index('read confirm'), main.index('safety_partition "$target"'))
  self.assertIn('[ "$backup" = \'BACKUP VERIFIED\' ]', main)
  self.assertIn('[ "$confirm" = "INSTALL CORENAS TO $target" ]', main)
  self.assertNotIn('sfdisk', main)

 def test_actual_prompts_and_post_confirm_drift(self):
  main = INIT.read_text().split('# INSTALLER_MAIN', 1)[1]
  prompts = main[main.index("printf 'Target disk path"):main.index('case "$target" in', main.index('read confirm'))]
  prompts = prompts.replace('exec sh', 'exit 77')
  for answers, drift, accepted in (
      ('/dev/sda\nBACKUP VERIFIED\nINSTALL CORENAS TO /dev/sda\n', False, True),
      ('/dev/sda\nBACKUP VERIFIED\nINSTALL CORENAS TO /dev/sda\n', True, False),
      ('/dev/sda\nno\nINSTALL CORENAS TO /dev/sda\n', False, False),
      ('/dev/sda\nBACKUP VERIFIED\nINSTALL CORENAS TO /dev/sdb\n', False, False)):
   hook = 'reads=0\nread() { command read -r "$@" || return $?; reads=$((reads + 1)); '
   hook += ('if [ "$reads" = 3 ]; then SERIAL=changed; fi; ' if drift else '') + '}\n'
   script = HELPERS + MOCKS + '\ndevice=/dev/sr0\n' + hook + prompts + '\nsafety_partition "$target" "$device" "$identity"\n'
   r = subprocess.run(['sh', '-c', script], input=answers, text=True, capture_output=True)
   self.assertEqual('WOULD_PARTITION' in r.stdout, accepted, r.stdout + r.stderr)

 def test_sysfs_identity_sources(self):
  for attr, contents, expected in (
      ('device/serial', b' CORENAS-VERIFY-DISK \n', 'serial=CORENAS-VERIFY-DISK'),
      ('serial', b'nvme-serial\n', 'serial=nvme-serial'),
      ('device/vpd_pg80', b'\x00\x80\x00\x08ATA-DISK', 'serial=ATA-DISK'),
      ('wwid', b'naa.1234\n', 'wwn=0x1234'),
      ('device/wwid', b'eui.1234\n', 'wwn=0x1234')):
   with self.subTest(attr=attr), tempfile.TemporaryDirectory() as root:
    file = Path(root) / 'sda' / attr
    file.parent.mkdir(parents=True)
    file.write_bytes(contents)
    result = self.gate('SERIAL=; WWN=; SAFETY_SYSFS_ROOT=' + shlex.quote(root))
    self.assertEqual(result.returncode, 0, result.stderr)
    self.assertIn(expected, result.stdout)

 def test_sysfs_missing_blank_conflicting_malformed_and_drift(self):
  for content in (b'', b'  \n', b'different', b'bad\x01serial'):
   with self.subTest(content=content), tempfile.TemporaryDirectory() as root:
    file = Path(root) / 'sda/device/serial'
    file.parent.mkdir(parents=True)
    file.write_bytes(content)
    setup = 'SAFETY_SYSFS_ROOT=' + shlex.quote(root)
    if content.strip() == b'':
     setup += '; SERIAL=; WWN='
    self.assertNotEqual(self.gate(setup).returncode, 0)
  with tempfile.TemporaryDirectory() as root:
   file = Path(root) / 'sda/device/serial'
   file.parent.mkdir(parents=True)
   file.write_text('fixture')
   setup = 'SERIAL=; SAFETY_SYSFS_ROOT=' + shlex.quote(root)
   action = ('identity=$(safety_identity /dev/sda /dev/sr0) || exit 99\n'
             'printf changed > ' + shlex.quote(str(file)) +
             '\nsafety_partition /dev/sda /dev/sr0 "$identity"')
   result = self.gate(setup, action=action)
   self.assertNotEqual(result.returncode, 0)
   self.assertNotIn('WOULD_PARTITION', result.stdout)

 def test_vpd_malformed_and_sysfs_conflicts(self):
  for data in (b'bad', b'\0\x83\0\x04disk', b'\0\x80\0\x08short',
               b'\0\x80\0\0', b'\0\x80\0\x04a\0bc'):
   with tempfile.TemporaryDirectory() as root:
    file = Path(root) / 'sda/device/vpd_pg80'
    file.parent.mkdir(parents=True)
    file.write_bytes(data)
    result = self.gate('SERIAL=; SAFETY_SYSFS_ROOT=' + shlex.quote(root))
    self.assertNotEqual(result.returncode, 0)
  with tempfile.TemporaryDirectory() as root:
   device = Path(root) / 'sda/device'
   device.mkdir(parents=True)
   (device / 'serial').write_text('first')
   (device.parent / 'serial').write_text('second')
   result = self.gate('SERIAL=; SAFETY_SYSFS_ROOT=' + shlex.quote(root))
   self.assertNotEqual(result.returncode, 0)
   self.assertIn('conflicting SERIAL', result.stderr)

 def test_wwn_conflict_and_drift(self):
  with tempfile.TemporaryDirectory() as root:
   file = Path(root) / 'sda/wwid'
   file.parent.mkdir(parents=True)
   file.write_text('naa.1234')
   setup = 'SAFETY_SYSFS_ROOT=' + shlex.quote(root)
   self.assertNotEqual(self.gate(setup + '; WWN=0x5678').returncode, 0)
   action = ('identity=$(safety_identity /dev/sda /dev/sr0) || exit 99\n'
             'printf naa.5678 > ' + shlex.quote(str(file)) +
             '\nsafety_partition /dev/sda /dev/sr0 "$identity"')
   result = self.gate(setup, action=action)
   self.assertNotEqual(result.returncode, 0)
   self.assertNotIn('WOULD_PARTITION', result.stdout)


class RealLsblkParserTests(unittest.TestCase):
 def test_helper_commands_accept_options_before_rejecting_regular_file(self):
  # Exercise the actual helper argv, not a separately maintained option list.
  # Override permits testing the ISO's extracted binary as well as host lsblk.
  binary = os.environ.get('SAFETY_TEST_LSBLK') or shutil.which('lsblk')
  self.assertTrue(binary, 'real lsblk is required for the parser regression test')
  version = subprocess.run([binary, '--version'], text=True, capture_output=True, check=True).stdout.strip()
  commands = re.findall(r'\$\(lsblk ([^\n)]+)\)', HELPERS)
  self.assertEqual(len(commands), 6)
  with tempfile.NamedTemporaryFile(prefix='corenas-lsblk-parser-') as fixture:
   for command in commands:
    for field in (('SERIAL', 'WWN') if '$field' in command else ('SERIAL',)):
     argv = [token.replace('$disk', fixture.name).replace('$medium', fixture.name).replace('$field', field)
             for token in shlex.split(command)]
     with self.subTest(version=version, argv=argv):
      result = subprocess.run([binary, *argv], text=True, capture_output=True,
                              env={**os.environ, 'LC_ALL': 'C'})
      # util-linux reaches device validation only after accepting the options.
      # Never use a block device or invoke partitioning in this integration test.
      self.assertEqual(result.returncode, 32, result.stderr)
      self.assertIn(f'{fixture.name}: not a block device', result.stderr)
      self.assertNotIn('mutually exclusive', result.stderr)
      self.assertEqual(result.stdout, '')
