import assert from 'node:assert/strict';
import { unlink } from 'node:fs/promises';
import { createGateway } from './server.mjs';

const fixtureAdapter = {
  capabilities: async () => ({ available: true, zpool: true, zfs: true, mode: 'fixture-read-only', mutations: false }),
  status: async () => ({ available: true, pools: [{ name: 'fixturepool', health: 'ONLINE', sizeBytes: '1000', allocatedBytes: '100', freeBytes: '900' }] }),
  datasets: async () => ({ available: true, datasets: [{ name: 'fixturepool/data', mountpoint: '/fixturepool/data' }] }),
  inspectImports: async () => ({ available: false, scanned: false, imports: [], message: 'Import scan disabled in harness' }),
};

const server = createGateway({
  apiToken: 'harness-token',
  configPath: '/tmp/corenas-disposable-harness-' + process.pid + '.json',
  bootstrapToken: 'harness-bootstrap',
  webRoot: '/tmp/corenas-empty-web-' + process.pid,
  zfsAdapter: fixtureAdapter,
});
await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve));
const address = server.address();
try {
  const headers = { authorization: 'Bearer harness-token' };
  const statusResponse = await fetch('http://127.0.0.1:' + address.port + '/api/v1/storage/status', { headers });
  const status = await statusResponse.json();
  assert.equal(status.backend, 'openzfs');
  assert.equal(status.pools[0].health, 'ONLINE');
  const importsResponse = await fetch('http://127.0.0.1:' + address.port + '/api/v1/storage/imports', { headers });
  assert.equal((await importsResponse.json()).scanned, false);
  console.log('disposable harness passed: fixture-only read-only storage path');
} finally {
  await new Promise((resolve, reject) => server.close((error) => error ? reject(error) : resolve()));
  await unlink('/tmp/corenas-disposable-harness-' + process.pid + '.json').catch(() => {});
}
