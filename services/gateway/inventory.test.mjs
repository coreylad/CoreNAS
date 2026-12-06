import test from 'node:test';
import assert from 'node:assert/strict';
import { collectDisks } from './inventory.mjs';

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
          mountpoints: [null],
        }],
      }),
    }),
  });
  assert.equal(disks[0].id, '/dev/sda');
  assert.deepEqual(disks[0].health, { status: 'online', source: 'lsblk-state', readOnly: true });
});

test('missing disk health stays unknown and is never reported healthy', async () => {
  const disks = await collectDisks({
    runner: async () => ({ stdout: JSON.stringify({ blockdevices: [{ name: 'sdb', path: '/dev/sdb', type: 'disk' }] }) }),
  });
  assert.equal(disks[0].health.status, 'unknown');
  assert.equal(disks[0].health.readOnly, true);
});
