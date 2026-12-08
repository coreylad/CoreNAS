import test from 'node:test';
import assert from 'node:assert/strict';
import { unlink, rm } from 'node:fs/promises';
import { createGateway } from './server.mjs';
import { planInstallation } from './installer.mjs';
import { loadConfig, tokenMatches } from './config.mjs';

async function withServer(fn) {
  const server = createGateway({
    system: async () => ({ hostname: 'fixture', architecture: 'x86_64', firmwareMode: 'uefi', firmwareEvidence: { mode: 'uefi', readOnly: true }, identity: { hostname: 'fixture', machineId: 'fixture-machine' } }),
    network: async () => [{ name: 'enp2s0', address: '192.0.2.10', family: 'IPv4' }],
    readiness: async () => ({ status: 'degraded', gateway: 'responding', network: { status: 'degraded', internet: 'not-probed' } }),
    disks: async () => [{ id: '/dev/sdb', name: 'sdb', sizeBytes: 3000000000000, type: 'disk', serial: 'fixture-serial', health: { status: 'online', source: 'fixture', readOnly: true } }],
    apiToken: 'test-token',
    configPath: '/tmp/corenas-gateway-test-' + process.pid + '.json',
    bootstrapToken: 'test-bootstrap',
    zfsAdapter: {
      capabilities: async () => ({ available: false, zpool: false, zfs: false, mode: 'unavailable', mutations: false }),
      status: async () => ({ available: false, pools: [] }),
      datasets: async () => ({ available: false, datasets: [] }),
      inspectImports: async () => ({ available: false, scanned: false, imports: [], message: 'blocked in fixture' }),
    },
  });
  await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve));
  const address = server.address();
  try { await fn('http://127.0.0.1:' + address.port); }
  finally {
    await new Promise((resolve, reject) => server.close((error) => error ? reject(error) : resolve()));
    await unlink('/tmp/corenas-gateway-test-' + process.pid + '.json').catch(() => {});
  }
}

test('configuration persists a hashed first-boot token', async () => {
  const path = '/tmp/corenas-config-test-' + process.pid + '.json';
  const first = loadConfig({ path, bootstrapToken: 'persisted-token' });
  const second = loadConfig({ path });
  assert.equal(first.firstBootToken, 'persisted-token');
  assert.equal(second.firstBootToken, null);
  assert.equal(tokenMatches('persisted-token', second.config), true);
  assert.notEqual(second.config.adminTokenHash, 'persisted-token');
  await unlink(path).catch(() => {});
});

test('health and read-only inventory endpoints are available', async () => {
  await withServer(async (base) => {
    const denied = await fetch(base + '/api/v1/health');
    assert.equal(denied.status, 401);

    const health = await fetch(base + '/api/v1/health', { headers: { authorization: 'Bearer test-token' } });
    assert.equal(health.status, 200);
    const healthBody = await health.json();
    assert.equal(healthBody.mode, 'pre-alpha-read-only');
    assert.equal(healthBody.checks.diskHealth, 'read-only-contract');

    const identity = await fetch(base + '/api/v1/identity', { headers: { authorization: 'Bearer test-token' } });
    const identityBody = await identity.json();
    assert.equal(identityBody.identity.hostname, 'fixture');
    assert.equal(identityBody.firmwareMode, 'uefi');

    const headers = { authorization: 'Bearer test-token' };
    assert.equal((await fetch(base + '/api/v1/readiness')).status, 401);
    const readiness = await fetch(base + '/api/v1/readiness', { headers });
    assert.equal(readiness.status, 200);
    const readinessBody = await readiness.json();
    assert.equal(readinessBody.status, 'degraded');
    assert.equal(readinessBody.network.internet, 'not-probed');
    const capabilities = await fetch(base + '/api/v1/capabilities', { headers });
    const capabilityBody = await capabilities.json();
    assert.equal(capabilityBody.destructiveOperations, false);
    assert.equal(capabilityBody.smartProbing, 'disabled');
    assert.equal(capabilityBody.firmwareMode, 'boot-evidence-only');
    assert.equal(capabilityBody.diskIdentity, 'lsblk-read-only');
    assert.equal(capabilityBody.installer, 'disposable-image-plan-and-confirmation');

    const disks = await fetch(base + '/api/v1/disks', { headers });
    const diskBody = await disks.json();
    assert.equal(diskBody.disks[0].serial, 'fixture-serial');
    assert.equal(diskBody.disks[0].health.status, 'online');

    const storage = await fetch(base + '/api/v1/storage/status', { headers });
    assert.equal((await storage.json()).backend, 'unavailable');

    const jobs = await fetch(base + '/api/v1/jobs', { headers });
    assert.deepEqual((await jobs.json()).jobs, []);

    const audit = await fetch(base + '/api/v1/audit', { headers });
    assert.ok((await audit.json()).entries.length >= 1);
  });
});

test('gateway serves the built UI and loopback bootstrap creates a session', async () => {
  await withServer(async (base) => {
    const page = await fetch(base + '/');
    assert.equal(page.status, 200);
    assert.match(await page.text(), /id="root"/);

    const bootstrap = await fetch(base + '/api/v1/session/bootstrap');
    assert.equal(bootstrap.status, 200);
    const sessionCookie = bootstrap.headers.get('set-cookie');
    assert.ok(sessionCookie);
    const session = await fetch(base + '/api/v1/session', { headers: { cookie: sessionCookie } });
    assert.equal(session.status, 200);
  });
});

test('installation plan is explicit, non-executable, and requires backup and identity', () => {
  const plan = planInstallation({ targetDiskId: '/dev/sdb' }, {
    disks: [{ id: '/dev/sdb', sizeBytes: 3000000000000 }],
  });
  assert.equal(plan.destructive, false);
  assert.equal(plan.executable, false);
  assert.ok(plan.missing.includes('backupAcknowledged'));
  assert.ok(plan.missing.includes('targetIdentity'));
  assert.ok(plan.missing.includes('disposableImageTarget'));
  assert.match(plan.warnings[0], /dry-run/);
});

test('gateway installer performs only a disposable image write after two confirmations', async () => {
  const imageTarget = '/tmp/corenas-gateway-image-' + process.pid;
  await rm(imageTarget, { recursive: true, force: true });
  await withServer(async (base) => {
    const headers = { authorization: 'Bearer test-token', 'content-type': 'application/json' };
    const planResponse = await fetch(base + '/api/v1/install/plan', { method: 'POST', headers, body: JSON.stringify({
      targetDiskId: '/dev/sdb',
      targetIdentity: { id: '/dev/sdb', serial: 'fixture-serial', sizeBytes: 3000000000000 },
      backupAcknowledged: true,
      imageTargetPath: imageTarget,
    }) });
    const plan = await planResponse.json();
    assert.deepEqual(plan.missing, []);
    const denied = await fetch(base + '/api/v1/install/execute-image', { method: 'POST', headers, body: JSON.stringify({ planId: plan.id }) });
    assert.equal(denied.status, 400);
    const confirmed = await fetch(base + '/api/v1/install/confirm', { method: 'POST', headers, body: JSON.stringify({ planId: plan.id, confirmationToken: plan.confirmationToken, destructiveConfirmation: true }) });
    assert.equal((await confirmed.json()).hostDiskWrites, false);
    const executed = await fetch(base + '/api/v1/install/execute-image', { method: 'POST', headers, body: JSON.stringify({ planId: plan.id }) });
    assert.equal((await executed.json()).written, true);
  });
  await rm(imageTarget, { recursive: true, force: true });
});

test('installation plan accepts a known disk only as a review artifact', () => {
  const plan = planInstallation({
    targetDiskId: '/dev/sdb',
    targetIdentity: { id: '/dev/sdb', sizeBytes: 3000000000000 },
    backupAcknowledged: true,
    imageTargetPath: '/tmp/corenas-review-image',
  }, { disks: [{ id: '/dev/sdb', sizeBytes: 3000000000000 }] });
  assert.equal(plan.targetDisk.id, '/dev/sdb');
  assert.equal(plan.missing.length, 0);
  assert.match(plan.nextStep, /confirmInstallation/);
});
