import { useState } from 'react';
import { Card } from '../components/Card';
import { Icon } from '../components/Icon';
import type { GatewaySnapshot } from '../data/gateway';

interface SettingsProps {
  theme: 'light' | 'dark';
  onToggleTheme: (theme: 'light' | 'dark') => void;
  onAction: (message: string) => void;
  gateway: GatewaySnapshot | null;
}

export function Settings({ theme, onToggleTheme, onAction, gateway }: SettingsProps) {
  const [emailAlerts, setEmailAlerts] = useState(true);
  const [pushAlerts, setPushAlerts] = useState(false);
  const [telemetry, setTelemetry] = useState(false);

  return (
    <div className="page">
      <header className="page-head">
        <div>
          <p className="eyebrow">Settings</p>
          <h1>Make it yours.</h1>
          <p className="lede">The defaults are good. These are the few things worth changing.</p>
        </div>
      </header>

      <div className="settings-grid">
        {gateway && (
          <Card title="Gateway capabilities" eyebrow="Live system policy" className="settings-card">
            <div className="summary-row"><span>Authentication</span><strong>{gateway.capabilities.auth}</strong></div>
            <div className="summary-row"><span>Storage</span><strong>{gateway.capabilities.storage}</strong></div>
            <div className="summary-row"><span>Installer</span><strong>{gateway.capabilities.installer}</strong></div>
            <p className="muted small">Destructive operations are {gateway.capabilities.destructiveOperations ? 'enabled' : 'disabled'}.</p>
          </Card>
        )}
        <Card title="Appearance" eyebrow="How CoreNAS looks" className="settings-card">
          <div className="theme-picker" role="group" aria-label="Theme">
            <button type="button" className={`theme-option ${theme === 'light' ? 'is-selected' : ''}`} onClick={() => onToggleTheme('light')}>
              <span className="theme-swatch light"><Icon name="sun" size={18} /></span>
              <strong>Light</strong><span>Warm and calm</span>
            </button>
            <button type="button" className={`theme-option ${theme === 'dark' ? 'is-selected' : ''}`} onClick={() => onToggleTheme('dark')}>
              <span className="theme-swatch dark"><Icon name="moon" size={18} /></span>
              <strong>Dark</strong><span>For late-night admin</span>
            </button>
          </div>
        </Card>

        <Card title="Updates" eyebrow="CoreNAS 0.1.0" className="settings-card">
          <div className="update-row">
            <span className="quick-icon"><Icon name="download" size={19} /></span>
            <div><strong>You’re up to date</strong><span>Last checked 2 minutes ago · CoreNAS pre-alpha</span></div>
            <button className="button subtle" type="button" onClick={() => onAction('Update check started (prototype)')}>Check again</button>
          </div>
          <p className="muted small">CoreNAS will never install an update without asking. A snapshot is taken first.</p>
        </Card>

        <Card title="Notifications" eyebrow="Only what matters" className="settings-card">
          <label className="toggle-row">
            <div><strong>Email alerts</strong><span>Disk health, failed jobs, and security notices.</span></div>
            <input type="checkbox" checked={emailAlerts} onChange={(event) => setEmailAlerts(event.target.checked)} />
          </label>
          <label className="toggle-row">
            <div><strong>Push notifications</strong><span>Send alerts to the CoreNAS app.</span></div>
            <input type="checkbox" checked={pushAlerts} onChange={(event) => setPushAlerts(event.target.checked)} />
          </label>
        </Card>

        <Card title="Privacy" eyebrow="Your data stays here" className="settings-card">
          <label className="toggle-row">
            <div><strong>Anonymous usage stats</strong><span>Off by default. CoreNAS works fully without it.</span></div>
            <input type="checkbox" checked={telemetry} onChange={(event) => setTelemetry(event.target.checked)} />
          </label>
          <p className="muted small">We never send file names, pool names, or personal data. This prototype sends nothing at all.</p>
        </Card>

        <Card title="About" eyebrow="Open source" className="settings-card about-card">
          <div className="about-brand">
            <img src="/logo.svg" alt="" width="44" height="44" />
            <div><strong>CoreNAS 0.1.0</strong><span>A calmer NAS · AGPL-3.0</span></div>
          </div>
          <div className="about-links">
            <button className="text-button" type="button" onClick={() => onAction('Documentation opened')}>Documentation <Icon name="arrowUpRight" size={14} /></button>
            <button className="text-button" type="button" onClick={() => onAction('Source code opened')}>Source code <Icon name="arrowUpRight" size={14} /></button>
            <button className="text-button" type="button" onClick={() => onAction('License opened')}>License <Icon name="arrowUpRight" size={14} /></button>
          </div>
        </Card>
      </div>
    </div>
  );
}
