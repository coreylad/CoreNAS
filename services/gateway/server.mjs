import http from 'node:http';
import { readFile } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join, relative, resolve } from 'node:path';
import { randomBytes } from 'node:crypto';
import { collectDisks, collectNetwork, collectSystem } from './inventory.mjs';
import { collectReadiness } from './readiness.mjs';
import { createInstallerEngine } from './installer.mjs';
import { createReadOnlyStorageService } from './storage.mjs';
import { createZfsAdapter } from './zfs.mjs';
import { createAuditLog, createSafeJobRegistry } from './audit.mjs';
import { loadConfig, tokenMatches } from './config.mjs';

const DEFAULT_HOST = process.env.CORENAS_HOST ?? '127.0.0.1';
const DEFAULT_PORT = Number(process.env.CORENAS_PORT ?? 8787);
const API_TOKEN = process.env.CORENAS_API_TOKEN ?? '';
const DEFAULT_WEB_ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '../../apps/web/dist');

function json(res, status, body, extraHeaders = {}) {
  res.writeHead(status, {
    'content-type': 'application/json; charset=utf-8',
    'cache-control': 'no-store',
    'access-control-allow-origin': 'same-origin',
    'access-control-allow-headers': 'content-type, authorization',
    ...extraHeaders,
  });
  res.end(JSON.stringify(body));
}

function isLoopback(address) {
  return address === '127.0.0.1' || address === '::1' || address === '::ffff:127.0.0.1';
}

function parseCookies(header = '') {
  return Object.fromEntries(header.split(';').map((part) => part.trim().split('=').map(decodeURIComponent)).filter(([key, value]) => key && value));
}

function cookie(name, value, maxAge = 8 * 60 * 60) {
  return name + '=' + encodeURIComponent(value) + '; HttpOnly; SameSite=Strict; Path=/; Max-Age=' + maxAge;
}

function contentType(path) {
  if (path.endsWith('.html')) return 'text/html; charset=utf-8';
  if (path.endsWith('.js')) return 'text/javascript; charset=utf-8';
  if (path.endsWith('.css')) return 'text/css; charset=utf-8';
  if (path.endsWith('.svg')) return 'image/svg+xml';
  return 'application/octet-stream';
}

async function serveFile(res, webRoot, pathname) {
  const requested = pathname === '/' ? '/index.html' : pathname;
  const target = resolve(webRoot, '.' + requested);
  if (!relative(webRoot, target).startsWith('..') && existsSync(target)) {
    const data = await readFile(target);
    res.writeHead(200, { 'content-type': contentType(target), 'cache-control': pathname === '/' ? 'no-cache' : 'public, max-age=3600' });
    return res.end(data);
  }
  if (pathname !== '/' && !pathname.includes('.')) {
    const data = await readFile(join(webRoot, 'index.html'));
    res.writeHead(200, { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-cache' });
    return res.end(data);
  }
  res.writeHead(404, { 'content-type': 'text/plain; charset=utf-8' });
  res.end('Not found');
}

async function body(req) {
  let raw = '';
  for await (const chunk of req) {
    raw += chunk;
    if (raw.length > 64 * 1024) throw new Error('request body too large');
  }
  return raw ? JSON.parse(raw) : {};
}

export function createGateway({
  inventory = {},
  system = collectSystem,
  network = collectNetwork,
  readiness = collectReadiness,
  disks = collectDisks,
  apiToken = API_TOKEN,
  configPath,
  bootstrapToken,
  webRoot = DEFAULT_WEB_ROOT,
  zfsAdapter = createZfsAdapter(),
} = {}) {
  const audit = createAuditLog();
  const jobs = createSafeJobRegistry();
  const storage = createReadOnlyStorageService({ inventory, adapter: zfsAdapter, audit });
  const installer = createInstallerEngine({ getDisks: disks, audit });
  const persisted = loadConfig({ path: configPath, bootstrapToken });
  const sessions = new Map();
  const configuredToken = apiToken || null;

  if (persisted.firstBootToken) {
    console.warn('CoreNAS first-boot token (store securely, shown once): ' + persisted.firstBootToken);
  }

  function authenticated(req) {
    const supplied = req.headers.authorization?.replace(/^Bearer\s+/i, '');
    if ((configuredToken && supplied === configuredToken) || tokenMatches(supplied, persisted.config)) return true;
    const sessionId = parseCookies(req.headers.cookie).corenas_session;
    return Boolean(sessionId && sessions.has(sessionId));
  }

  function requireAuth(req, res) {
    if (authenticated(req)) return true;
    json(res, configuredToken ? 401 : 403, {
      error: configuredToken ? 'unauthorized' : 'forbidden',
      message: configuredToken ? 'Bearer authentication or session required' : 'Session required; bootstrap is loopback-only',
    }, configuredToken ? { 'www-authenticate': 'Bearer' } : {});
    return false;
  }

  return http.createServer(async (req, res) => {
    const url = new URL(req.url ?? '/', 'http://localhost');
    if (req.method === 'OPTIONS') return json(res, 204, {});

    try {
      if (url.pathname === '/api/v1/session/bootstrap' && req.method === 'GET') {
        if (!isLoopback(req.socket.remoteAddress)) return json(res, 403, { error: 'forbidden', message: 'Bootstrap is loopback-only' });
        const sessionId = randomBytes(24).toString('base64url');
        sessions.set(sessionId, { createdAt: Date.now(), source: 'loopback-bootstrap' });
        return json(res, 200, { authenticated: true, mode: 'loopback-bootstrap' }, { 'set-cookie': cookie('corenas_session', sessionId) });
      }
      if (url.pathname === '/api/v1/session/login' && req.method === 'POST') {
        const request = await body(req);
        if (!tokenMatches(request.token, persisted.config) && (!configuredToken || request.token !== configuredToken)) {
          return json(res, 401, { error: 'unauthorized', message: 'Invalid bootstrap token' });
        }
        const sessionId = randomBytes(24).toString('base64url');
        sessions.set(sessionId, { createdAt: Date.now(), source: 'token-login' });
        return json(res, 200, { authenticated: true }, { 'set-cookie': cookie('corenas_session', sessionId) });
      }
      if (url.pathname === '/api/v1/session/logout' && req.method === 'POST') {
        const sessionId = parseCookies(req.headers.cookie).corenas_session;
        sessions.delete(sessionId);
        return json(res, 200, { authenticated: false }, { 'set-cookie': cookie('corenas_session', '', 0) });
      }

      if (!url.pathname.startsWith('/api/v1/')) {
        return serveFile(res, webRoot, url.pathname);
      }
      if (!requireAuth(req, res)) return;

      if (req.method === 'GET' && url.pathname === '/api/v1/health') {
        const systemStatus = await system();
        return json(res, 200, {
          ok: true,
          status: 'read-only-pre-alpha',
          mode: 'pre-alpha-read-only',
          version: '0.1.0-prealpha',
          identity: systemStatus.identity ?? { hostname: systemStatus.hostname ?? null, machineId: null },
          checks: { gateway: 'ok', firmwareMode: systemStatus.firmwareMode ?? 'unknown', diskHealth: 'read-only-contract' },
        });
      }
      if (req.method === 'GET' && url.pathname === '/api/v1/readiness') {
        return json(res, 200, await readiness());
      }
      if (req.method === 'GET' && url.pathname === '/api/v1/identity') {
        const systemStatus = await system();
        return json(res, 200, { identity: systemStatus.identity ?? { hostname: systemStatus.hostname ?? null, machineId: null }, architecture: systemStatus.architecture ?? null, platform: systemStatus.platform ?? null, firmwareMode: systemStatus.firmwareMode ?? 'unknown', firmwareEvidence: systemStatus.firmwareEvidence ?? { mode: 'unknown', source: 'not-provided', readOnly: true } });
      }
      if (req.method === 'GET' && url.pathname === '/api/v1/capabilities') {
        return json(res, 200, { auth: configuredToken ? 'bearer-or-session' : 'session', identity: 'stable-host-identity', firmwareMode: 'boot-evidence-only', diskIdentity: 'lsblk-read-only', diskHealth: 'lsblk-state-only', smartProbing: 'disabled', storage: 'read-only', installer: 'disposable-image-plan-and-confirmation', jobs: 'none', destructiveOperations: false });
      }
      if (req.method === 'GET' && url.pathname === '/api/v1/session') return json(res, 200, { authenticated: true });
      if (req.method === 'GET' && url.pathname === '/api/v1/system') return json(res, 200, await system());
      if (req.method === 'GET' && url.pathname === '/api/v1/network/interfaces') return json(res, 200, { interfaces: await network() });
      if (req.method === 'GET' && url.pathname === '/api/v1/disks') return json(res, 200, { disks: await disks() });
      if (req.method === 'GET' && url.pathname === '/api/v1/storage/status') return json(res, 200, await storage.getStatus());
      if (req.method === 'GET' && url.pathname === '/api/v1/storage/imports') return json(res, 200, await storage.inspectImports());
      if (req.method === 'GET' && url.pathname === '/api/v1/audit') return json(res, 200, { entries: audit.list() });
      if (req.method === 'GET' && url.pathname === '/api/v1/jobs') return json(res, 200, { jobs: jobs.list() });
      if (req.method === 'POST' && url.pathname === '/api/v1/install/plan') {
        return json(res, 200, await installer.plan(await body(req)));
      }
      if (req.method === 'POST' && url.pathname === '/api/v1/install/confirm') {
        return json(res, 200, installer.confirm(await body(req)));
      }
      if (req.method === 'POST' && url.pathname === '/api/v1/install/execute-image') {
        return json(res, 200, await installer.executeToImage(await body(req)));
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
