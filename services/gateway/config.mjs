import { createHash, randomBytes } from 'node:crypto';
import { mkdirSync, readFileSync, writeFileSync, chmodSync } from 'node:fs';
import { dirname, resolve } from 'node:path';

function hash(value) {
  return createHash('sha256').update(value).digest('hex');
}

export function loadConfig({ path = process.env.CORENAS_CONFIG_PATH ?? '/var/lib/corenas/config.json', bootstrapToken = process.env.CORENAS_BOOTSTRAP_TOKEN } = {}) {
  const configPath = resolve(path);
  try {
    const config = JSON.parse(readFileSync(configPath, 'utf8'));
    return { path: configPath, config, firstBootToken: null };
  } catch (error) {
    if (error.code !== 'ENOENT') throw error;
  }

  const token = bootstrapToken ?? randomBytes(24).toString('base64url');
  const config = {
    version: 1,
    createdAt: new Date().toISOString(),
    hostname: 'corenas',
    adminTokenHash: hash(token),
  };
  mkdirSync(dirname(configPath), { recursive: true, mode: 0o700 });
  writeFileSync(configPath, JSON.stringify(config, null, 2) + '\n', { mode: 0o600, flag: 'wx' });
  chmodSync(configPath, 0o600);
  return { path: configPath, config, firstBootToken: token };
}

export function tokenMatches(token, config) {
  return typeof token === 'string' && token.length > 0 && hash(token) === config.adminTokenHash;
}
