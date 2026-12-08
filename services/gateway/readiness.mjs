import { readFile, readdir } from 'node:fs/promises';
import os from 'node:os';
import { isIP } from 'node:net';

// Observe only: never bring links up, renew leases, write identity, or probe the Internet.
export async function collectReadiness({
  platform = os.platform(),
  interfaces = os.networkInterfaces,
  read = (path) => readFile(path, 'utf8'),
  list = (path) => readdir(path),
} = {}) {
  const result = {
    status: 'unavailable', scope: 'local-management-IPv4', gateway: 'responding', readOnly: true,
    identity: { status: 'unavailable', source: '/etc/machine-id' },
    network: { status: 'unavailable', scope: 'IPv4-main-routing-table',
      internet: 'not-probed', interfaces: [], defaultRouteInterfaces: [], errors: [] },
  };
  if (platform !== 'linux') {
    result.network.errors.push('linux-required');
    return result;
  }
  try {
    const id = (await read('/etc/machine-id')).trim();
    result.identity.status = /^[a-f0-9]{32}$/.test(id) && !/^0+$/.test(id) ? 'present' : 'invalid';
  } catch { /* Missing identity is not a stable appliance identity. */ }
  let names, addresses, routes;
  try {
    names = await list('/sys/class/net');
    addresses = interfaces();
    routes = await read('/proc/net/route');
    if (!/^Iface\s+Destination\s+Gateway\s+Flags\s+/m.test(routes)) throw new Error('invalid route data');
  } catch {
    result.network.errors.push('network-evidence-unavailable');
    return result;
  }
  const defaults = new Set();
  for (const line of routes.trim().split('\n').slice(1)) {
    const fields = line.trim().split(/\s+/);
    const [name, destination, , flags] = fields;
    if (fields.length < 11 || !/^[0-9a-f]{4,8}$/i.test(flags ?? '')) {
      result.network.errors.push('invalid-route-row');
      continue;
    }
    const bits = Number.parseInt(flags, 16);
    if (destination === '00000000' && fields[7] === '00000000' && (bits & 1) && !(bits & 0x200)) defaults.add(name);
  }
  for (const name of names.filter((name) => name !== 'lo').sort()) {
    let operstate = null, carrier = null;
    try {
      operstate = (await read('/sys/class/net/' + name + '/operstate')).trim();
      carrier = (await read('/sys/class/net/' + name + '/carrier')).trim();
      if (!['0', '1'].includes(carrier)) throw new Error('invalid carrier');
    } catch { result.network.errors.push('link-evidence-unavailable:' + name); carrier = null; }
    const ipv4 = (addresses[name] ?? []).filter((a) => !a.internal && isIP(a.address) === 4 &&
      Number(a.address.split('.')[0]) < 224 && !/^(0|127|169\.254)\./.test(a.address)).map((a) => a.address);
    const link = carrier === '1' && operstate === 'up';
    result.network.interfaces.push({ name, operstate, carrier: carrier === null ? null : carrier === '1',
      ipv4, link, addressReady: link && ipv4.length > 0, defaultRoute: defaults.has(name) });
  }
  result.network.defaultRouteInterfaces = [...defaults].sort();
  const lan = result.network.interfaces.some((i) => i.addressReady);
  const routed = result.network.interfaces.some((i) => i.addressReady && i.defaultRoute);
  result.network.status = result.network.errors.length ? 'unavailable' : routed ? 'routed' : lan ? 'lan-only' : 'degraded';
  result.status = result.identity.status === 'present' && ['routed', 'lan-only'].includes(result.network.status)
    ? 'ready' : 'degraded';
  return result;
}
