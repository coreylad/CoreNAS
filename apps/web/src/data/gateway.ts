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

export interface GatewaySnapshot {
  system: GatewaySystem;
  capabilities: GatewayCapabilities;
}

export async function fetchGatewaySnapshot(signal?: AbortSignal): Promise<GatewaySnapshot> {
  const headers = { accept: 'application/json' };
  const [systemResponse, capabilitiesResponse] = await Promise.all([
    fetch('/api/v1/system', { headers, signal }),
    fetch('/api/v1/capabilities', { headers, signal }),
  ]);
  if (!systemResponse.ok || !capabilitiesResponse.ok) throw new Error('Gateway is unavailable');
  return {
    system: await systemResponse.json() as GatewaySystem,
    capabilities: await capabilitiesResponse.json() as GatewayCapabilities,
  };
}
