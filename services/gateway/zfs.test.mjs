import test from 'node:test';
import assert from 'node:assert/strict';
import { createZfsAdapter } from './zfs.mjs';

test('ZFS adapter fails closed when tools are unavailable', async () => {
  const adapter = createZfsAdapter({ runner: async () => { throw new Error('not installed'); } });
  assert.equal((await adapter.capabilities()).available, false);
  assert.deepEqual((await adapter.status()).pools, []);
  const imports = await adapter.inspectImports({ allowScan: true, disposableHarness: true });
  assert.equal(imports.scanned, false);
});

test('ZFS adapter parses read-only fixture output and blocks imports by default', async () => {
  const calls = [];
  const runner = async (command, args) => {
    calls.push([command, args]);
    if (args[0] === '--version') return { stdout: command + ' 2.2' };
    if (command === 'zpool' && args[0] === 'list') return { stdout: 'tank\t1000\t400\t600\tONLINE\n' };
    if (command === 'zfs') return { stdout: 'tank\t400\t600\t/tank\n' };
    throw new Error('unexpected command');
  };
  const adapter = createZfsAdapter({ runner });
  const status = await adapter.status();
  assert.equal(status.pools[0].name, 'tank');
  assert.equal(status.pools[0].health, 'ONLINE');
  const datasets = await adapter.datasets();
  assert.equal(datasets.datasets[0].mountpoint, '/tank');
  const blocked = await adapter.inspectImports();
  assert.equal(blocked.scanned, false);
  assert.equal(calls.some(([command, args]) => command === 'zpool' && args[0] === 'import'), false);
});
