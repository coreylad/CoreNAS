import http from 'node:http';
import { collectDisks, collectNetwork, collectSystem } from './inventory.mjs';
import { planInstallation } from './installer.mjs';
import { createReadOnlyStorageService } from './storage.mjs';

const DEFAULT_HOST = process.env.CORENAS_HOST ?? '127.0.0.1';
const DEFAULT_PORT = Number(process.env.CORENAS_PORT ?? 8787);

function json(res, status, body) {
  res.writeHead(status, {
    'content-type': 'application/json; charset=utf-8',
    'cache-control': 'no-store',
    'access-control-allow-origin': 'same-origin',
    'access-control-allow-headers': 'content-type',
  });
  res.end(JSON.stringify(body));
}

async function body(req) {
  let raw = '';
  for await (const chunk of req) {
    raw += chunk;
    if (raw.length > 64 * 1024) throw new Error('request body too large');
  }
  return raw ? JSON.parse(raw) : {};
}

export function createGateway({ inventory = {}, system = collectSystem, network = collectNetwork, disks = collectDisks } = {}) {
  const storage = createReadOnlyStorageService({ inventory });
  return http.createServer(async (req, res) => {
    if (req.method === 'OPTIONS') return json(res, 204, {});
    if (!req.url?.startsWith('/api/v1/')) return json(res, 404, { error: 'not_found' });
    try {
      if (req.method === 'GET' && req.url === '/api/v1/health') {
        return json(res, 200, { ok: true, mode: 'pre-alpha-read-only', version: '0.1.0-prealpha' });
      }
      if (req.method === 'GET' && req.url === '/api/v1/system') return json(res, 200, await system());
      if (req.method === 'GET' && req.url === '/api/v1/network/interfaces') return json(res, 200, { interfaces: await network() });
      if (req.method === 'GET' && req.url === '/api/v1/disks') return json(res, 200, { disks: await disks() });
      if (req.method === 'GET' && req.url === '/api/v1/storage/status') return json(res, 200, await storage.getStatus());
      if (req.method === 'POST' && req.url === '/api/v1/install/plan') {
        const request = await body(req);
        return json(res, 200, planInstallation(request, { disks: await disks() }));
      }
      return json(res, 404, { error: 'not_found' });
    } catch (error) {
      return json(res, 400, { error: 'invalid_request', message: error instanceof Error ? error.message : 'request failed' });
    }
  });
}

if (import.meta.url === new URL(process.argv[1], 'file:').href) {
  const server = createGateway();
  server.listen(DEFAULT_PORT, DEFAULT_HOST, () => {
    console.log('CoreNAS gateway listening on http://' + DEFAULT_HOST + ':' + DEFAULT_PORT);
  });
}
