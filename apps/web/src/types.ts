export type ViewId = 'overview' | 'storage' | 'apps' | 'people' | 'network' | 'settings';

export type IconName =
  | 'grid'
  | 'database'
  | 'boxes'
  | 'users'
  | 'network'
  | 'settings'
  | 'search'
  | 'bell'
  | 'plus'
  | 'chevronRight'
  | 'hardDrive'
  | 'cpu'
  | 'memory'
  | 'shield'
  | 'check'
  | 'x'
  | 'arrowUpRight'
  | 'sparkles'
  | 'refresh'
  | 'server'
  | 'folder'
  | 'lock'
  | 'sun'
  | 'moon'
  | 'menu'
  | 'thermometer'
  | 'clock'
  | 'download'
  | 'more';

export interface Dataset {
  id: string;
  name: string;
  used: string;
  quota: string;
  encrypted: boolean;
  snapshots: number;
}

export interface Pool {
  id: string;
  name: string;
  status: 'online' | 'degraded';
  usedPercent: number;
  used: string;
  total: string;
  free: string;
  layout: string;
  disks: number;
  datasets: Dataset[];
}

export interface App {
  id: string;
  name: string;
  description: string;
  category: string;
  version: string;
  status: 'running' | 'stopped' | 'update';
  color: string;
  initials: string;
}

export interface Person {
  id: string;
  name: string;
  username: string;
  role: 'Administrator' | 'User' | 'Service';
  status: 'active' | 'invited';
  initials: string;
  color: string;
}

export interface Activity {
  id: string;
  title: string;
  detail: string;
  time: string;
  tone: 'good' | 'info' | 'warn';
}

export interface NetworkInterface {
  id: string;
  name: string;
  kind: string;
  address: string;
  state: 'up' | 'down';
  speed: string;
}
