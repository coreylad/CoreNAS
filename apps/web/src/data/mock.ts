import type { Activity, App, NetworkInterface, Person, Pool } from '../types';

export const system = {
  hostname: 'corenas',
  edition: 'CoreNAS 0.1 · Debian appliance',
  uptime: '12d 4h',
  health: 96,
  cpu: 18,
  memory: 42,
  temperature: 41,
  services: '7 / 7',
};

export const storageSummary = {
  pools: 2,
  total: '14.9 TB',
  used: '9.8 TB',
  free: '5.1 TB',
  usedPercent: 66,
};

export const pools: Pool[] = [
  {
    id: 'tank',
    name: 'tank',
    status: 'online',
    usedPercent: 68,
    used: '8.9 TB',
    total: '13.1 TB',
    free: '4.2 TB',
    layout: 'RAIDZ1',
    disks: 4,
    datasets: [
      { id: 'photos', name: 'tank/photos', used: '1.2 TB', quota: '2 TB', encrypted: true, snapshots: 14 },
      { id: 'media', name: 'tank/media', used: '5.8 TB', quota: '8 TB', encrypted: false, snapshots: 6 },
      { id: 'backups', name: 'tank/backups', used: '1.6 TB', quota: '2 TB', encrypted: true, snapshots: 30 },
      { id: 'apps', name: 'tank/apps', used: '310 GB', quota: '500 GB', encrypted: false, snapshots: 8 },
    ],
  },
  {
    id: 'fast',
    name: 'fast',
    status: 'online',
    usedPercent: 42,
    used: '760 GB',
    total: '1.8 TB',
    free: '1.1 TB',
    layout: 'Mirror',
    disks: 2,
    datasets: [
      { id: 'vms', name: 'fast/vms', used: '420 GB', quota: '1 TB', encrypted: false, snapshots: 4 },
      { id: 'scratch', name: 'fast/scratch', used: '340 GB', quota: 'none', encrypted: false, snapshots: 0 },
    ],
  },
];

export const apps: App[] = [
  {
    id: 'immich',
    name: 'Immich',
    description: 'Self-hosted photo and video library',
    category: 'Photos',
    version: '1.119.0',
    status: 'running',
    color: '#f59e0b',
    initials: 'IM',
  },
  {
    id: 'plex',
    name: 'Plex',
    description: 'Movies, shows, and music on every screen',
    category: 'Media',
    version: '1.41.2',
    status: 'running',
    color: '#eab308',
    initials: 'PX',
  },
  {
    id: 'home-assistant',
    name: 'Home Assistant',
    description: 'Your home, local and private',
    category: 'Home',
    version: '2026.11',
    status: 'update',
    color: '#38bdf8',
    initials: 'HA',
  },
  {
    id: 'syncthing',
    name: 'Syncthing',
    description: 'Continuous file sync between devices',
    category: 'Files',
    version: '1.29.0',
    status: 'running',
    color: '#22c55e',
    initials: 'ST',
  },
];

export const catalog: App[] = [
  {
    id: 'jellyfin',
    name: 'Jellyfin',
    description: 'Free software media system',
    category: 'Media',
    version: '10.10',
    status: 'stopped',
    color: '#7c3aed',
    initials: 'JF',
  },
  {
    id: 'paperless',
    name: 'Paperless-ngx',
    description: 'Scan, index, and find your documents',
    category: 'Documents',
    version: '2.15',
    status: 'stopped',
    color: '#0ea5e9',
    initials: 'PL',
  },
  {
    id: 'vaultwarden',
    name: 'Vaultwarden',
    description: 'A lightweight Bitwarden-compatible server',
    category: 'Security',
    version: '1.33',
    status: 'stopped',
    color: '#2563eb',
    initials: 'VW',
  },
];

export const people: Person[] = [
  { id: 'corey', name: 'Corey Lad', username: 'corey', role: 'Administrator', status: 'active', initials: 'CL', color: '#0f766e' },
  { id: 'family', name: 'Family', username: 'family', role: 'User', status: 'active', initials: 'FA', color: '#c2410c' },
  { id: 'media', name: 'Media', username: 'media', role: 'Service', status: 'active', initials: 'ME', color: '#6d28d9' },
];

export const interfaces: NetworkInterface[] = [
  {
    id: 'enp1s0',
    name: 'enp1s0',
    kind: 'Ethernet',
    address: '192.168.1.20 / 24',
    state: 'up',
    speed: '2.5 Gbps',
  },
  {
    id: 'br0',
    name: 'br0',
    kind: 'Bridge',
    address: '192.168.1.21 / 24',
    state: 'up',
    speed: '2.5 Gbps',
  },
  {
    id: 'wg0',
    name: 'wg0',
    kind: 'WireGuard',
    address: '10.8.0.1 / 24',
    state: 'up',
    speed: '—',
  },
];

export const activities: Activity[] = [
  {
    id: 'a1',
    title: 'Snapshot completed',
    detail: 'tank/photos · daily-2026-12-04',
    time: '18 min ago',
    tone: 'good',
  },
  {
    id: 'a2',
    title: 'Home Assistant update available',
    detail: '2026.11.2 is ready to install',
    time: '42 min ago',
    tone: 'warn',
  },
  {
    id: 'a3',
    title: 'New user added',
    detail: 'family · SMB access to tank/media',
    time: '2 hours ago',
    tone: 'info',
  },
  {
    id: 'a4',
    title: 'Scrub finished',
    detail: 'tank · 0 errors found',
    time: 'Yesterday',
    tone: 'good',
  },
];

export const jobs = [
  { id: 'j1', name: 'Snapshot: tank/photos', state: 'Running', progress: 64 },
  { id: 'j2', name: 'App update: Home Assistant', state: 'Queued', progress: 0 },
];
