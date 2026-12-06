import { execFile } from 'node:child_process';
import { promisify } from 'node:util';
import { readFile } from 'node:fs/promises';
import os from 'node:os';

const execFileAsync = promisify(execFile);

async function readProc(path) {
  try { return (await readFile(path, 'utf8')).trim(); } catch { return ''; }
}

export async function collectSystem() {
  const meminfo = await readProc('/proc/meminfo');
  const machineId = await readProc('/etc/machine-id');
  const memTotal = meminfo.match(/^MemTotal:\s+(\d+)/m)?.[1];
  return {
    identity: {
      hostname: os.hostname(),
      machineId: machineId || null,
    },
    hostname: os.hostname(),
    platform: os.platform() + ' ' + os.release(),
    architecture: os.arch(),
    cpuCount: os.cpus().length,
    memoryTotalKiB: memTotal ? Number(memTotal) : null,
    uptimeSeconds: Math.floor(os.uptime()),
    mode: 'pre-alpha-read-only',
  };
}

export async function collectNetwork() {
  return Object.entries(os.networkInterfaces()).flatMap(([name, addresses]) =>
    (addresses ?? []).map((address) => ({
      name, address: address.address, family: address.family,
      internal: address.internal, cidr: address.cidr,
    })),
  );
}

export async function collectDisks({ runner = execFileAsync } = {}) {
  try {
    const { stdout } = await runner('lsblk', ['--json', '--bytes', '--output', 'NAME,PATH,SIZE,TYPE,MODEL,SERIAL,TRAN,ROTA,STATE,MOUNTPOINTS'], { timeout: 3000 });
    const data = JSON.parse(stdout);
    return (data.blockdevices ?? []).map((disk) => ({
      id: disk.path ?? '/dev/' + disk.name,
      name: disk.name,
      sizeBytes: disk.size ?? null,
      type: disk.type,
      model: disk.model?.trim() || null,
      serial: disk.serial?.trim() || null,
      transport: disk.tran?.trim() || null,
      rotational: disk.rota ?? null,
      mountpoints: disk.mountpoints ?? [],
      health: {
        status: disk.state?.toLowerCase() === 'running' ? 'online' : 'unknown',
        source: disk.state ? 'lsblk-state' : 'not-probed',
        readOnly: true,
      },
    }));
  } catch {
    return [];
  }
}
