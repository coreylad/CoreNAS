"""Non-destructive shell fixtures: no real device metadata or writes."""
from pathlib import Path
import subprocess
import unittest

INIT = Path(__file__).resolve().parents[1] / 'installer/installer-init'
HELPERS = INIT.read_text().split('# INSTALLER_MAIN', 1)[0]
MOCKS = r'''
safety_is_block() { [ "$BLOCK" = 1 ]; }
readlink() { printf '%s\n' "$CANON"; }
lsblk() {
 case "$*" in
 '-dnro TYPE '*) echo "$KIND" ;;
 '-dnro SERIAL '*) printf '%s\n' "$SERIAL" ;;
 '-dnro WWN '*) printf '%s\n' "$WWN" ;;
 '-dnro MAJ:MIN '*) echo 8:0 ;;
 '-bdnro SIZE '*) echo 8589934592 ;;
 '--list --noheadings --raw --output MAJ:MIN,RO,MOUNTPOINTS '*)
 [ "$FAIL_TREE" = 0 ] || return 1
 printf '%s\n' "$TREE" ;;
 '--inverse --list --noheadings --raw --output MAJ:MIN '*) printf '%s\n' "$PARENTS" ;;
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
  return subprocess.run(['sh', '-c', HELPERS + MOCKS + '\n' + setup + '\n' + (action or f"safety_identity '{target}' /dev/sr0\n")], text=True, capture_output=True)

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
