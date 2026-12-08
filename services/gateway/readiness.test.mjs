import test from 'node:test';
import assert from 'node:assert/strict';
import { collectReadiness } from './readiness.mjs';

const header = 'Iface Destination Gateway Flags RefCnt Use Metric Mask MTU Window IRTT\n';
const route = (iface = 'eth0', flags = '0003') => iface + ' 00000000 0100000A ' + flags + ' 0 0 0 00000000 0 0 0\n';
function fixture({ address = '10.0.0.2', carrier = '1', state = 'up', routes = header + route(),
  id = '1234567890abcdef1234567890abcdef', missing = [], names = ['lo', 'eth0'] } = {}) {
  const files = { '/etc/machine-id': id, '/proc/net/route': routes,
    '/sys/class/net/eth0/carrier': carrier, '/sys/class/net/eth0/operstate': state };
  return { platform: 'linux', interfaces: () => ({ eth0: address ? [{ address, internal: false }] : [] }),
    list: async () => names, read: async (path) => {
      if (missing.includes(path) || files[path] === undefined) throw new Error('unavailable');
      return files[path];
    } };
}

test('routed IPv4 means observed route, not Internet connectivity', async () => {
  const result = await collectReadiness(fixture());
  assert.equal(result.status, 'ready');
  assert.equal(result.network.status, 'routed');
  assert.equal(result.network.internet, 'not-probed');
  assert.equal(result.scope, 'local-management-IPv4');
  assert.equal(result.readOnly, true);
});

test('LAN without default route is usable local management, not routed', async () => {
  assert.equal((await collectReadiness(fixture({ routes: header }))).network.status, 'lan-only');
});

test('gateway response alone never implies network readiness', async () => {
  for (const options of [{ carrier: '0' }, { state: 'down' }, { address: '' },
    { address: '169.254.1.1' }, { address: '127.0.0.1' }, { address: '0.0.0.0' },
    { address: '224.0.0.1' }, { address: '255.255.255.255' }, { address: '2001:db8::1' },
    { names: ['lo'] }]) {
    const result = await collectReadiness(fixture(options));
    assert.equal(result.status, 'degraded', JSON.stringify(options));
    assert.equal(result.network.status, 'degraded');
  }
});

test('route must be up, non-rejected, and on the addressed link', async () => {
  for (const routes of [header + route('eth1'), header + route('eth0', '0002'),
    header + route('eth0', '0203')]) {
    assert.equal((await collectReadiness(fixture({ routes }))).network.status, 'lan-only');
  }
});

test('missing evidence and malformed route data fail honestly', async () => {
  for (const options of [{ missing: ['/proc/net/route'] }, { routes: 'garbage' },
    { routes: header + 'broken row' }, { missing: ['/sys/class/net/eth0/carrier'] },
    { carrier: 'unexpected' }]) {
    const result = await collectReadiness(fixture(options));
    assert.equal(result.network.status, 'unavailable');
    assert.notEqual(result.status, 'ready');
    assert.ok(result.network.errors.length);
  }
  assert.equal((await collectReadiness({ ...fixture(), list: async () => { throw Error(); } })).status, 'unavailable');
  assert.equal((await collectReadiness({ ...fixture(), interfaces: () => { throw Error(); } })).status, 'unavailable');
});

test('missing or invalid machine identity degrades an otherwise routed appliance', async () => {
  for (const options of [{ missing: ['/etc/machine-id'] }, { id: 'uninitialized' },
    { id: '0'.repeat(32) }, { id: '' }]) {
    const result = await collectReadiness(fixture(options));
    assert.equal(result.status, 'degraded');
    assert.equal(result.network.status, 'routed');
    assert.notEqual(result.identity.status, 'present');
  }
});

test('non-Linux evidence is unavailable without attempting filesystem access', async () => {
  assert.equal((await collectReadiness({ platform: 'darwin', read: () => assert.fail() })).status, 'unavailable');
});
