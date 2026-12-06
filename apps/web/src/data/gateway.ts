export interface GatewaySystem {
  hostname: string;
  platform: string;
  architecture: string;
  cpuCount: number;
  memoryTotalKiB: number | null;
  uptimeSeconds: number;
  mode: string;
}

export interface GatewayCapabilities {
  auth: string;
  storage: string;
  installer: string;
  jobs: string;
  destructiveOperations: boolean;
}

export interface GatewayInterface {
  name: string;
  address: string;
  family: string;
  internal: boolean;
  cidr?: string;
}

export interface GatewayDisk {
  id: string;
  name: string;
  sizeBytes: number | null;
  type: string;
  model: string | null;
  serial: string | null;
  transport: string | null;
  rotational: boolean | null;
  mountpoints: string[];
}

export interface GatewayStorage {
  backend: string;
  mode: string;
  pools: unknown[];
  message: string;
}

export interface GatewaySnapshot {
  system: GatewaySystem;
  capabilities: GatewayCapabilities;
  interfaces: GatewayInterface[];
  disks: GatewayDisk[];
  storage: GatewayStorage;
}

async function getJson<T>(path: string, signal?: AbortSignal): Promise<T> {
  const response = await fetch(path, { headers: { accept: 'application/json' }, signal });
  if (!response.ok) throw new Error('Gateway request failed: ' + path);
  return response.json() as Promise<T>;
}

export async function fetchGatewaySnapshot(signal?: AbortSignal): Promise<GatewaySnapshot> {
  // The gateway permits this only from loopback; remote clients must use the
  // token login flow before requesting live data.
  await fetch('/api/v1/session/bootstrap', { credentials: 'same-origin', signal }).catch(() => undefined);
  const [system, capabilities, network, disks, storage] = await Promise.all([
    getJson<GatewaySystem>('/api/v1/system', signal),
    getJson<GatewayCapabilities>('/api/v1/capabilities', signal),
    getJson<{ interfaces: GatewayInterface[] }>('/api/v1/network/interfaces', signal),
    getJson<{ disks: GatewayDisk[] }>('/api/v1/disks', signal),
    getJson<GatewayStorage>('/api/v1/storage/status', signal),
  ]);
  return { system, capabilities, interfaces: network.interfaces, disks: disks.disks, storage };
}
