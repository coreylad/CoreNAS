import { execFile } from 'node:child_process';
import { promisify } from 'node:util';

const execFileAsync = promisify(execFile);

async function commandAvailable(name, runner) {
  try {
    await runner(name, ['--version'], { timeout: 2000 });
    return true;
  } catch {
    return false;
  }
}

function parseRows(stdout, fields) {
  return stdout.trim() ? stdout.trim().split('\n').map((line) => {
    const values = line.split('\t');
    return Object.fromEntries(fields.map((field, index) => [field, values[index] ?? null]));
  }) : [];
}

export function createZfsAdapter({ runner = execFileAsync } = {}) {
  async function capabilities() {
    const [zpool, zfs] = await Promise.all([
      commandAvailable('zpool', runner),
      commandAvailable('zfs', runner),
    ]);
    return {
      available: zpool && zfs,
      zpool,
      zfs,
      mode: zpool && zfs ? 'read-only-inspection' : 'unavailable',
      mutations: false,
    };
  }

  return Object.freeze({
    async capabilities() {
      return capabilities();
    },
    async status() {
      const caps = await capabilities();
      if (!caps.available) return { available: false, pools: [], message: 'OpenZFS tools are unavailable; no success is assumed.' };
      try {
        const { stdout } = await runner('zpool', ['list', '-H', '-p', '-o', 'name,size,alloc,free,health'], { timeout: 5000 });
        return { available: true, pools: parseRows(stdout, ['name', 'sizeBytes', 'allocatedBytes', 'freeBytes', 'health']) };
      } catch {
        return { available: true, pools: [], message: 'OpenZFS is installed but pool status could not be read.' };
      }
    },
    async datasets() {
      const caps = await capabilities();
      if (!caps.available) return { available: false, datasets: [] };
      try {
        const { stdout } = await runner('zfs', ['list', '-H', '-p', '-o', 'name,used,avail,mountpoint'], { timeout: 5000 });
        return { available: true, datasets: parseRows(stdout, ['name', 'usedBytes', 'availableBytes', 'mountpoint']) };
      } catch {
        return { available: true, datasets: [], message: 'Dataset status could not be read.' };
      }
    },
    async inspectImports({ allowScan = false, disposableHarness = false } = {}) {
      if (!allowScan || !disposableHarness) {
        return { available: false, scanned: false, imports: [], message: 'Import scanning is blocked unless a disposable harness explicitly enables it.' };
      }
      const caps = await capabilities();
      if (!caps.zpool) return { available: false, scanned: false, imports: [], message: 'zpool is unavailable.' };
      try {
        const { stdout } = await runner('zpool', ['import', '-H', '-p'], { timeout: 10000 });
        return { available: true, scanned: true, imports: stdout.trim() ? stdout.trim().split('\n') : [] };
      } catch {
        return { available: true, scanned: true, imports: [], message: 'Import inspection failed.' };
      }
    },
  });
}
