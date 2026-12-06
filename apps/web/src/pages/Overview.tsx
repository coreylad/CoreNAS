import type { ViewId } from '../types';
import { activities, apps, pools, storageSummary, system } from '../data/mock';
import { Card } from '../components/Card';
import { Icon } from '../components/Icon';
import { Ring } from '../components/Ring';
import type { GatewaySnapshot } from '../data/gateway';

interface OverviewProps {
  onNavigate: (view: ViewId) => void;
  onAction: (message: string) => void;
  gateway: GatewaySnapshot | null;
}

export function Overview({ onNavigate, onAction, gateway }: OverviewProps) {
  return (
    <div className="page">
      {gateway && (
        <div className="notice" role="status">
          <span className="notice-icon"><Icon name="shield" size={19} /></span>
          <div><strong>Connected to {gateway.system.hostname}</strong><span>Read-only gateway · destructive operations disabled</span></div>
        </div>
      )}

      <header className="page-head">
        <div>
          <p className="eyebrow">Friday, 4 December</p>
          <h1>Good evening, Corey.</h1>
          <p className="lede">Everything is running smoothly. Your data is protected and your apps are online.</p>
        </div>
        <button className="button primary" type="button" onClick={() => onNavigate('storage')}>
          <Icon name="plus" size={17} />
          Create storage
        </button>
      </header>

      <div className="overview-grid">
        <Card className="health-card" padded={false}>
          <div className="health-top">
            <div>
              <p className="eyebrow">System health</p>
              <h2>All systems calm</h2>
              <p className="muted">No alerts. Last check 2 minutes ago.</p>
            </div>
            <span className="status-tag good">
              <span className="status-dot" />
              Healthy
            </span>
          </div>
          <div className="health-main">
            <Ring value={system.health} label={`${system.health}%`} sublabel="health" />
            <div className="health-stats">
              <div>
                <span className="stat-icon"><Icon name="cpu" size={15} /></span>
                <div><strong>{system.cpu}%</strong><span>CPU</span></div>
              </div>
              <div>
                <span className="stat-icon"><Icon name="memory" size={15} /></span>
                <div><strong>{system.memory}%</strong><span>Memory</span></div>
              </div>
              <div>
                <span className="stat-icon"><Icon name="thermometer" size={15} /></span>
                <div><strong>{system.temperature}°C</strong><span>Package</span></div>
              </div>
              <div>
                <span className="stat-icon"><Icon name="clock" size={15} /></span>
                <div><strong>{system.uptime}</strong><span>Uptime</span></div>
              </div>
            </div>
          </div>
          <div className="health-foot">
            <span><Icon name="shield" size={15} /> {system.services} services online</span>
            <button className="text-button" type="button" onClick={() => onNavigate('settings')}>
              View details <Icon name="chevronRight" size={14} />
            </button>
          </div>
        </Card>

        <Card
          className="storage-card"
          title="Storage"
          eyebrow="2 pools"
          action={
            <button className="text-button" type="button" onClick={() => onNavigate('storage')}>
              Manage <Icon name="chevronRight" size={14} />
            </button>
          }
        >
          <div className="storage-hero">
            <div>
              <strong>{storageSummary.usedPercent}%</strong>
              <span>of {storageSummary.total} used</span>
            </div>
            <span className="muted">{storageSummary.free} free</span>
          </div>
          <div className="meter" aria-hidden="true">
            <span style={{ width: `${storageSummary.usedPercent}%` }} />
          </div>
          <div className="pool-list">
            {pools.map((pool) => (
              <button key={pool.id} className="pool-row" type="button" onClick={() => onNavigate('storage')}>
                <span className={`pool-icon ${pool.status}`}>
                  <Icon name="hardDrive" size={17} />
                </span>
                <div>
                  <strong>{pool.name}</strong>
                  <span>{pool.layout} · {pool.disks} disks</span>
                </div>
                <div className="pool-usage">
                  <strong>{pool.usedPercent}%</strong>
                  <span>{pool.free} free</span>
                </div>
                <Icon name="chevronRight" size={15} />
              </button>
            ))}
          </div>
        </Card>

        <Card
          className="apps-card"
          title="Apps"
          eyebrow={`${apps.filter((app) => app.status === 'running').length} running`}
          action={
            <button className="text-button" type="button" onClick={() => onNavigate('apps')}>
              Browse catalog <Icon name="chevronRight" size={14} />
            </button>
          }
        >
          <div className="app-list">
            {apps.slice(0, 3).map((app) => (
              <button key={app.id} className="app-row" type="button" onClick={() => onNavigate('apps')}>
                <span className="app-icon" style={{ background: app.color }}>{app.initials}</span>
                <div>
                  <strong>{app.name}</strong>
                  <span>{app.description}</span>
                </div>
                <span className={`app-status ${app.status}`}>
                  {app.status === 'update' ? 'Update' : app.status}
                </span>
              </button>
            ))}
          </div>
          <button className="app-add" type="button" onClick={() => { onNavigate('apps'); onAction('App catalog opened'); }}>
            <span className="app-add-icon"><Icon name="plus" size={18} /></span>
            <span><strong>Install something new</strong><small>Photos, media, documents, and more</small></span>
            <Icon name="chevronRight" size={16} />
          </button>
        </Card>

        <Card className="quick-card" title="Quick actions" eyebrow="Common tasks">
          <div className="quick-grid">
            <button type="button" onClick={() => onNavigate('storage')}>
              <span className="quick-icon"><Icon name="database" size={19} /></span>
              <strong>New dataset</strong>
              <span>Organise your files</span>
            </button>
            <button type="button" onClick={() => onNavigate('people')}>
              <span className="quick-icon"><Icon name="users" size={19} /></span>
              <strong>Add a person</strong>
              <span>Give someone access</span>
            </button>
            <button type="button" onClick={() => onNavigate('apps')}>
              <span className="quick-icon"><Icon name="boxes" size={19} /></span>
              <strong>Install an app</strong>
              <span>One click, no terminal</span>
            </button>
            <button type="button" onClick={() => onNavigate('network')}>
              <span className="quick-icon"><Icon name="network" size={19} /></span>
              <strong>Check network</strong>
              <span>Addresses and links</span>
            </button>
          </div>
        </Card>

        <Card
          className="activity-card"
          title="Recent activity"
          eyebrow="Last 24 hours"
          action={<button className="text-button" type="button" onClick={() => onNavigate('settings')}>View all</button>}
        >
          <ol className="activity-list">
            {activities.map((activity) => (
              <li key={activity.id}>
                <span className={`activity-dot ${activity.tone}`} />
                <div>
                  <strong>{activity.title}</strong>
                  <span>{activity.detail}</span>
                </div>
                <time>{activity.time}</time>
              </li>
            ))}
          </ol>
        </Card>
      </div>
    </div>
  );
}
