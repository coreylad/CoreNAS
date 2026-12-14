import { Card } from '../components/Card';
import type { GatewaySnapshot } from '../data/gateway';

interface NetworkProps {
  onAction: (message: string) => void;
  gateway: GatewaySnapshot | null;
}

export function Network({ gateway }: NetworkProps) {
  const interfaces = gateway?.interfaces ?? [];
  return (
    <div className="page">
      <header className="page-head">
        <div>
          <p className="eyebrow">Network</p>
          <h1>How your NAS connects.</h1>
          <p className="lede">Read-only addresses reported by the local gateway.</p>
        </div>
      </header>
      <div className="network-grid">
        <Card className="interface-card" title="Interface addresses" eyebrow={gateway ? 'Live gateway data' : 'Unavailable'} padded={false}>
          {!gateway ? <p className="muted">Network information is unavailable. Sign in or connect to the gateway.</p>
            : interfaces.length === 0 ? <p className="muted">No interface addresses were reported.</p>
            : <ul className="interface-list">
                {interfaces.map((item, index) => (
                  <li key={`${item.name}-${item.address}-${index}`}>
                    <div><strong>{item.name}</strong><span>{item.family}{item.internal ? ' · loopback' : ''}</span></div>
                    <div className="interface-address"><strong>{item.address}</strong><span>{item.cidr ?? 'Prefix unknown'}</span></div>
                  </li>
                ))}
              </ul>}
        </Card>
        <Card className="network-summary" title="Network details" eyebrow="Read only">
          <div className="summary-row"><span>Hostname</span><strong>{gateway?.system.hostname || 'Unknown'}</strong></div>
          <div className="summary-row"><span>Default gateway</span><strong>Not reported</strong></div>
          <div className="summary-row"><span>DNS</span><strong>Not reported</strong></div>
          <div className="summary-row"><span>Link state and speed</span><strong>Not reported</strong></div>
        </Card>
        <Card className="remote-card" title="Remote access" eyebrow="Not configured here">
          <p className="muted">Remote-access configuration and status are not available in this version.</p>
        </Card>
        <Card className="ports-card" title="Services" eyebrow="Status unavailable">
          <p className="muted">Listening ports and sharing services are not reported by this page. No service is assumed to be running.</p>
        </Card>
      </div>
    </div>
  );
}
