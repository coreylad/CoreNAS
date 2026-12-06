import { useState, type ReactNode } from 'react';
import type { IconName, ViewId } from '../types';
import { Icon } from './Icon';
import type { GatewaySnapshot } from '../data/gateway';

interface NavItem {
  id: ViewId;
  label: string;
  icon: IconName;
}

const workspace: NavItem[] = [
  { id: 'overview', label: 'Overview', icon: 'grid' },
  { id: 'storage', label: 'Storage', icon: 'database' },
  { id: 'apps', label: 'Apps', icon: 'boxes' },
];

const manage: NavItem[] = [
  { id: 'people', label: 'People', icon: 'users' },
  { id: 'network', label: 'Network', icon: 'network' },
  { id: 'settings', label: 'Settings', icon: 'settings' },
];

interface ShellProps {
  active: ViewId;
  onNavigate: (view: ViewId) => void;
  children: ReactNode;
  theme: 'light' | 'dark';
  onToggleTheme: () => void;
  gateway: GatewaySnapshot | null;
}

export function Shell({ active, onNavigate, children, theme, onToggleTheme, gateway }: ShellProps) {
  const [mobileOpen, setMobileOpen] = useState(false);

  const go = (view: ViewId) => {
    onNavigate(view);
    setMobileOpen(false);
  };

  return (
    <div className="app-shell">
      <button
        className={`mobile-scrim ${mobileOpen ? 'is-open' : ''}`}
        type="button"
        aria-label="Close navigation"
        onClick={() => setMobileOpen(false)}
      />

      <aside className={`sidebar ${mobileOpen ? 'is-open' : ''}`}>
        <div className="brand">
          <img src="/logo.svg" alt="" width="38" height="38" />
          <div>
            <strong>CoreNAS</strong>
            <span>A calmer NAS</span>
          </div>
        </div>

        <nav className="side-nav" aria-label="Main navigation">
          <p className="nav-label">Workspace</p>
          {workspace.map((item) => (
            <button
              key={item.id}
              type="button"
              className={`nav-item ${active === item.id ? 'is-active' : ''}`}
              onClick={() => go(item.id)}
              aria-current={active === item.id ? 'page' : undefined}
            >
              <Icon name={item.icon} size={18} />
              <span>{item.label}</span>
            </button>
          ))}

          <p className="nav-label">Manage</p>
          {manage.map((item) => (
            <button
              key={item.id}
              type="button"
              className={`nav-item ${active === item.id ? 'is-active' : ''}`}
              onClick={() => go(item.id)}
              aria-current={active === item.id ? 'page' : undefined}
            >
              <Icon name={item.icon} size={18} />
              <span>{item.label}</span>
            </button>
          ))}
        </nav>

        <div className="sidebar-foot">
          <div className="system-pill">
            <span className="status-dot" />
            <div>
              <strong>{gateway ? 'Gateway connected' : 'Demo data'}</strong>
              <span>{gateway ? gateway.system.hostname + ' · read-only' : 'Start the gateway for live data'}</span>
            </div>
          </div>
          <div className="user-chip">
            <span className="avatar avatar-teal">CL</span>
            <div>
              <strong>Corey Lad</strong>
              <span>Administrator</span>
            </div>
            <button className="icon-button small" type="button" aria-label="Account menu">
              <Icon name="more" size={16} />
            </button>
          </div>
        </div>
      </aside>

      <div className="main-wrap">
        <header className="topbar">
          <button
            className="icon-button mobile-menu"
            type="button"
            aria-label="Open navigation"
            aria-expanded={mobileOpen}
            onClick={() => setMobileOpen(true)}
          >
            <Icon name="menu" size={20} />
          </button>

          <label className="search">
            <Icon name="search" size={17} />
            <input type="search" placeholder="Search apps, settings, files…" aria-label="Search" />
            <kbd>⌘K</kbd>
          </label>

          <div className="topbar-actions">
            <button className="icon-button" type="button" aria-label={`Switch to ${theme === 'light' ? 'dark' : 'light'} theme`} onClick={onToggleTheme}>
              <Icon name={theme === 'light' ? 'moon' : 'sun'} size={18} />
            </button>
            <button className="icon-button has-dot" type="button" aria-label="Notifications">
              <Icon name="bell" size={18} />
            </button>
            <span className="avatar avatar-teal topbar-avatar">CL</span>
          </div>
        </header>

        <main className="content">{children}</main>
      </div>
    </div>
  );
}
