import { execFile } from 'node:child_process';
import { promisify } from 'node:util';
import { readFile } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import os from 'node:os';

const execFileAsync = promisify(execFile);

async function readProc(path) {
  try { return (await readFile(path, 'utf8')).trim(); } catch { return ''; }
}

export function detectFirmwareMode({ pathExists = existsSync } = {}) {
  if (pathExists('/sys/firmware/efi')) return { mode: 'uefi', source: '/sys/firmware/efi', readOnly: true };
  if (pathExists('/sys/firmware')) return { mode: 'legacy', source: '/sys/firmware (EFI directory absent)', readOnly: true };
  return { mode: 'unknown', source: 'firmware evidence unavailable', readOnly: true };
}

export async function collectSystem({ pathExists = existsSync } = {}) {
  const meminfo = await readProc('/proc/meminfo');
  const machineId = await readProc('/etc/machine-id');
  const memTotal = meminfo.match(/^MemTotal:\s+(\d+)/m)?.[1];
  const firmware = detectFirmwareMode({ pathExists });
  return {
    identity: {
      hostname: os.hostname(),
      machineId: machineId || null,
    },
    hostname: os.hostname(),
    platform: os.platform() + ' ' + os.release(),
    architecture: os.arch(),
    firmwareMode: firmware.mode,
    firmwareEvidence: firmware,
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
    const { stdout } = await runner('lsblk', ['--json', '--bytes', '--output', 'NAME,PATH,SIZE,TYPE,MODEL,SERIAL,WWN,TRAN,ROTA,STATE,PKNAME,PARTLABEL,PARTUUID,FSTYPE,MOUNTPOINTS'], { timeout: 3000 });
    const data = JSON.parse(stdout);
    return (data.blockdevices ?? []).map((disk) => {
      const parentDevice = disk.pkname ? '/dev/' + disk.pkname : null;
      const isPartition = disk.type === 'part';
      return {
        id: disk.path ?? '/dev/' + disk.name,
        name: disk.name,
        stablePath: disk.byIdPath ?? null,
        stablePathSource: disk.byIdPath ? 'fixture-or-operator-supplied' : 'not-enumerated',
        sizeBytes: disk.size ?? null,
        type: disk.type ?? 'unknown',
        model: disk.model?.trim() || null,
        serial: disk.serial?.trim() || null,
        wwn: disk.wwn?.trim() || null,
        transport: disk.tran?.trim() || null,
        rotational: disk.rota ?? null,
        parentDevice,
        partition: {
          isPartition,
          parentDevice,
          label: disk.partlabel?.trim() || null,
          uuid: disk.partuuid?.trim() || null,
          filesystem: disk.fstype?.trim() || null,
        },
        mountpoints: disk.mountpoints ?? [],
        health: {
          status: disk.state?.toLowerCase() === 'running' ? 'online' : 'unknown',
          source: disk.state ? 'lsblk-state' : 'not-probed',
          readOnly: true,
        },
      };
    });
  } catch {
    return [];
  }
}
