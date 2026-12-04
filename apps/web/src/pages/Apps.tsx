import { useMemo, useState } from 'react';
import type { App } from '../types';
import { apps, catalog } from '../data/mock';
import { Card } from '../components/Card';
import { Icon } from '../components/Icon';
import { Modal } from '../components/Modal';

interface AppsProps {
  onAction: (message: string) => void;
}

const categories = ['All', 'Media', 'Photos', 'Documents', 'Security', 'Home', 'Files'];

export function Apps({ onAction }: AppsProps) {
  const [filter, setFilter] = useState('All');
  const [installing, setInstalling] = useState<App | null>(null);
  const [target, setTarget] = useState('tank/apps');

  const visibleCatalog = useMemo(
    () => catalog.filter((app) => filter === 'All' || app.category === filter),
    [filter],
  );

  const install = () => {
    if (!installing) return;
    onAction(`${installing.name} install queued on ${target} (prototype)`);
    setInstalling(null);
  };

  return (
    <div className="page">
      <header className="page-head">
        <div>
          <p className="eyebrow">Apps</p>
          <h1>Useful software, one click away.</h1>
          <p className="lede">Curated containers with sensible defaults. Your data stays on your box.</p>
        </div>
        <button className="button primary" type="button" onClick={() => setInstalling(catalog[0])}>
          <Icon name="plus" size={17} />
          Install app
        </button>
      </header>

      <section>
        <div className="section-head">
          <div><p className="eyebrow">Installed</p><h2>{apps.length} apps</h2></div>
          <span className="muted">{apps.filter((app) => app.status === 'running').length} running · 1 update available</span>
        </div>
        <div className="app-grid">
          {apps.map((app) => (
            <Card key={app.id} className="app-card" padded={false}>
              <div className="app-card-top">
                <span className="app-icon large" style={{ background: app.color }}>{app.initials}</span>
                <button className="icon-button small" type="button" aria-label={`More options for ${app.name}`} onClick={() => onAction(`${app.name} menu opened`)}>
                  <Icon name="more" size={16} />
                </button>
              </div>
              <div className="app-card-copy">
                <h3>{app.name}</h3>
                <p>{app.description}</p>
              </div>
              <div className="app-card-meta">
                <span className={`app-status ${app.status}`}>
                  <span className="status-dot" />
                  {app.status === 'update' ? 'Update available' : app.status}
                </span>
                <span className="muted">v{app.version}</span>
              </div>
              <div className="app-card-foot">
                <button className="button subtle" type="button" onClick={() => onAction(`${app.name} opened`)}>Open</button>
                <button className="text-button" type="button" onClick={() => onAction(`${app.name} settings opened`)}>Settings <Icon name="chevronRight" size={14} /></button>
              </div>
            </Card>
          ))}
        </div>
      </section>

      <section className="catalog-section">
        <div className="section-head">
          <div><p className="eyebrow">Catalog</p><h2>Find something new</h2></div>
          <div className="chips" role="group" aria-label="Filter apps by category">
            {categories.map((category) => (
              <button key={category} type="button" className={`chip ${filter === category ? 'is-active' : ''}`} onClick={() => setFilter(category)}>
                {category}
              </button>
            ))}
          </div>
        </div>
        <div className="catalog-grid">
          {visibleCatalog.map((app) => (
            <button key={app.id} className="catalog-card" type="button" onClick={() => setInstalling(app)}>
              <span className="app-icon" style={{ background: app.color }}>{app.initials}</span>
              <div><strong>{app.name}</strong><span>{app.description}</span></div>
              <span className="catalog-action"><Icon name="plus" size={16} /></span>
            </button>
          ))}
        </div>
      </section>

      <Modal
        open={Boolean(installing)}
        onClose={() => setInstalling(null)}
        title={installing ? `Install ${installing.name}` : 'Install app'}
        description="We’ll create the app, its storage, and a local URL. You can change everything later."
        footer={
          <>
            <button className="button ghost" type="button" onClick={() => setInstalling(null)}>Cancel</button>
            <button className="button primary" type="button" onClick={install}>Install app</button>
          </>
        }
      >
        {installing && (
          <div className="install-preview">
            <div className="install-app">
              <span className="app-icon large" style={{ background: installing.color }}>{installing.initials}</span>
              <div><strong>{installing.name}</strong><span>{installing.description}</span></div>
              <span className="pill good">v{installing.version}</span>
            </div>
            <label className="field">
              <span>Install location</span>
              <select value={target} onChange={(event) => setTarget(event.target.value)}>
                <option value="tank/apps">tank/apps · 310 GB used</option>
                <option value="fast/scratch">fast/scratch · 340 GB used</option>
              </select>
              <small>App data goes in its own dataset. Backups can be added later.</small>
            </label>
            <label className="check-row">
              <input type="checkbox" defaultChecked />
              <span>Create a daily snapshot of app data</span>
            </label>
            <label className="check-row">
              <input type="checkbox" defaultChecked />
              <span>Allow access from the local network only</span>
            </label>
          </div>
        )}
      </Modal>
    </div>
  );
}
