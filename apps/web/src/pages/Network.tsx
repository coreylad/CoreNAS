import { interfaces } from '../data/mock';
import { Card } from '../components/Card';
import { Icon } from '../components/Icon';
import type { GatewaySnapshot } from '../data/gateway';

interface NetworkProps {
  onAction: (message: string) => void;
  gateway: GatewaySnapshot | null;
}

export function Network({ onAction, gateway }: NetworkProps) {
  const liveInterfaces = gateway?.interfaces.map((item) => ({
    id: item.name + item.address,
    name: item.name,
    kind: item.family,
    address: item.address,
    state: item.internal ? 'down' as const : 'up' as const,
    speed: item.cidr ?? 'speed unknown',
  })) ?? interfaces;
  return (
    <div className="page">
      <header className="page-head">
        <div>
          <p className="eyebrow">Network</p>
          <h1>How your NAS connects.</h1>
          <p className="lede">One address for your home, one private path for when you’re away.</p>
        </div>
        <button className="button ghost" type="button" onClick={() => onAction('Network settings are a prototype')}>
          <Icon name="settings" size={17} />
          Edit network
        </button>
      </header>

      <div className="network-grid">
        <Card className="interface-card" title="Interfaces" eyebrow={`${liveInterfaces.length} detected`} padded={false}>
          <ul className="interface-list">
            {liveInterfaces.map((item) => (
              <li key={item.id}>
                <span className="interface-icon"><Icon name="server" size={19} /></span>
                <div><strong>{item.name}</strong><span>{item.kind} · {item.speed}</span></div>
                <div className="interface-address"><strong>{item.address}</strong><span className="pill good"><span className="status-dot" /> {item.state}</span></div>
                <button className="icon-button small" type="button" aria-label={`Edit ${item.name}`} onClick={() => onAction(`${item.name} settings opened`)}>
                  <Icon name="more" size={16} />
                </button>
              </li>
            ))}
          </ul>
        </Card>

        <Card className="network-summary" title="Network" eyebrow={gateway ? 'Live gateway data' : 'Prototype data'}>
          <div className="summary-row"><span>Hostname</span><strong>corenas.local</strong></div>
          <div className="summary-row"><span>Gateway</span><strong>192.168.1.1</strong></div>
          <div className="summary-row"><span>DNS</span><strong>192.168.1.1 · 1.1.1.1</strong></div>
          <div className="summary-row"><span>Link speed</span><strong>2.5 Gbps</strong></div>
          <div className="summary-row"><span>IPv6</span><strong>Enabled</strong></div>
        </Card>

        <Card className="remote-card" title="Remote access" eyebrow="Private by default">
          <div className="remote-head">
            <span className="quick-icon"><Icon name="shield" size={19} /></span>
            <div><strong>CoreNAS Connect</strong><span>A private WireGuard link, no port forwarding.</span></div>
            <span className="pill good"><span className="status-dot" /> On</span>
          </div>
          <div className="remote-address">
            <span>Your private address</span>
            <code>corenas.corey.core-nas.net</code>
          </div>
          <p className="muted">Only devices you approve can reach the NAS. You can turn this off at any time.</p>
          <button className="button subtle" type="button" onClick={() => onAction('Remote access settings opened')}>Manage remote access</button>
        </Card>

        <Card className="ports-card" title="What’s exposed" eyebrow="Local network">
          <div className="port-row"><span className="port-icon"><Icon name="folder" size={17} /></span><div><strong>SMB</strong><span>File sharing for Windows and Mac</span></div><code>445</code><span className="pill good">LAN</span></div>
          <div className="port-row"><span className="port-icon"><Icon name="boxes" size={17} /></span><div><strong>Apps</strong><span>Web interfaces for your apps</span></div><code>443</code><span className="pill good">LAN</span></div>
          <div className="port-row"><span className="port-icon"><Icon name="network" size={17} /></span><div><strong>SSH</strong><span>Advanced administration</span></div><code>22</code><span className="pill">Off</span></div>
        </Card>
      </div>
    </div>
  );
}
