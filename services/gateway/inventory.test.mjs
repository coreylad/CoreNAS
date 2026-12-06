import test from 'node:test';
import assert from 'node:assert/strict';
import { collectDisks, collectSystem, detectFirmwareMode } from './inventory.mjs';

test('disk inventory exposes read-only health contract from fixture state', async () => {
  const disks = await collectDisks({
    runner: async () => ({
      stdout: JSON.stringify({
        blockdevices: [{
          name: 'sda',
          path: '/dev/sda',
          size: 128000000000,
          type: 'disk',
          model: 'Fixture SSD',
          serial: 'fixture-ssd',
          tran: 'sata',
          rota: false,
          state: 'running',
          wwn: '0xfixturewwn',
          pkname: null,
          mountpoints: [null],
        }],
      }),
    }),
  });
  assert.equal(disks[0].id, '/dev/sda');
  assert.equal(disks[0].wwn, '0xfixturewwn');
  assert.equal(disks[0].partition.isPartition, false);
  assert.equal(disks[0].stablePath, null);
  assert.deepEqual(disks[0].health, { status: 'online', source: 'lsblk-state', readOnly: true });
});

test('firmware mode uses explicit read-only evidence', async () => {
  assert.equal(detectFirmwareMode({ pathExists: (path) => path === '/sys/firmware/efi' }).mode, 'uefi');
  assert.equal(detectFirmwareMode({ pathExists: (path) => path === '/sys/firmware' }).mode, 'legacy');
  assert.equal(detectFirmwareMode({ pathExists: () => false }).mode, 'unknown');
  const system = await collectSystem({ pathExists: (path) => path === '/sys/firmware/efi' });
  assert.equal(system.firmwareMode, 'uefi');
  assert.equal(system.firmwareEvidence.readOnly, true);
});

test('missing disk health stays unknown and is never reported healthy', async () => {
  const disks = await collectDisks({
    runner: async () => ({ stdout: JSON.stringify({ blockdevices: [{ name: 'sdb', path: '/dev/sdb', type: 'disk' }] }) }),
  });
  assert.equal(disks[0].health.status, 'unknown');
  assert.equal(disks[0].health.readOnly, true);
});
