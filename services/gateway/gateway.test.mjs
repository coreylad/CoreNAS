import test from 'node:test';
import assert from 'node:assert/strict';
import { createGateway } from './server.mjs';
import { planInstallation } from './installer.mjs';

async function withServer(fn) {
  const server = createGateway({
    system: async () => ({ hostname: 'fixture', architecture: 'x86_64' }),
    network: async () => [{ name: 'enp2s0', address: '192.0.2.10', family: 'IPv4' }],
    disks: async () => [{ id: '/dev/sdb', name: 'sdb', sizeBytes: 3000000000000, type: 'disk', serial: 'fixture-serial' }],
    apiToken: 'test-token',
  });
  await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve));
  const address = server.address();
  try { await fn('http://127.0.0.1:' + address.port); }
  finally {
    await new Promise((resolve, reject) => server.close((error) => error ? reject(error) : resolve()));
  }
}

test('health and read-only inventory endpoints are available', async () => {
  await withServer(async (base) => {
    const denied = await fetch(base + '/api/v1/health');
    assert.equal(denied.status, 401);

    const health = await fetch(base + '/api/v1/health', { headers: { authorization: 'Bearer test-token' } });
    assert.equal(health.status, 200);
    assert.equal((await health.json()).mode, 'pre-alpha-read-only');

    const headers = { authorization: 'Bearer test-token' };
    const capabilities = await fetch(base + '/api/v1/capabilities', { headers });
    assert.equal((await capabilities.json()).destructiveOperations, false);

    const disks = await fetch(base + '/api/v1/disks', { headers });
    assert.equal((await disks.json()).disks[0].serial, 'fixture-serial');

    const storage = await fetch(base + '/api/v1/storage/status', { headers });
    assert.equal((await storage.json()).backend, 'unconfigured');

    const jobs = await fetch(base + '/api/v1/jobs', { headers });
    assert.deepEqual((await jobs.json()).jobs, []);
  });
});

test('installation plan is explicit, non-executable, and requires backup and identity', () => {
  const plan = planInstallation({ targetDiskId: '/dev/sdb' }, {
    disks: [{ id: '/dev/sdb', sizeBytes: 3000000000000 }],
  });
  assert.equal(plan.destructive, false);
  assert.equal(plan.executable, false);
  assert.deepEqual(plan.missing, ['backupAcknowledged']);
  assert.match(plan.warnings[0], /dry-run/);
});

test('installation plan accepts a known disk only as a review artifact', () => {
  const plan = planInstallation({ targetDiskId: '/dev/sdb', backupAcknowledged: true }, {
    disks: [{ id: '/dev/sdb', sizeBytes: 3000000000000 }],
  });
  assert.equal(plan.targetDisk.id, '/dev/sdb');
  assert.equal(plan.nextStep, 'Review this plan again after a disposable installer harness exists.');
});
