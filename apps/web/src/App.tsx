import { useEffect, useRef, useState } from 'react';
import { Shell } from './components/Shell';
import { Icon } from './components/Icon';
import type { ViewId } from './types';
import { Overview } from './pages/Overview';
import { Storage } from './pages/Storage';
import { Apps } from './pages/Apps';
import { People } from './pages/People';
import { Network } from './pages/Network';
import { Settings } from './pages/Settings';
import { fetchGatewaySnapshot, type GatewaySnapshot } from './data/gateway';

type Theme = 'light' | 'dark';

function readTheme(): Theme {
  if (typeof window === 'undefined') return 'light';
  const stored = window.localStorage.getItem('corenas-theme');
  if (stored === 'dark' || stored === 'light') return stored;
  return window.matchMedia?.('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
}

export default function App() {
  const [view, setView] = useState<ViewId>('overview');
  const [theme, setTheme] = useState<Theme>(readTheme);
  const [toast, setToast] = useState<string | null>(null);
  const [gateway, setGateway] = useState<GatewaySnapshot | null>(null);
  const toastTimer = useRef<number | undefined>(undefined);

  useEffect(() => {
    document.documentElement.dataset.theme = theme;
    window.localStorage.setItem('corenas-theme', theme);
  }, [theme]);

  useEffect(() => () => window.clearTimeout(toastTimer.current), []);

  useEffect(() => {
    const controller = new AbortController();
    fetchGatewaySnapshot(controller.signal).then(setGateway).catch(() => setGateway(null));
    return () => controller.abort();
  }, []);

  const notify = (message: string) => {
    window.clearTimeout(toastTimer.current);
    setToast(message);
    toastTimer.current = window.setTimeout(() => setToast(null), 3200);
  };

  const navigate = (next: ViewId) => {
    setView(next);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  return (
    <>
      <Shell active={view} onNavigate={navigate} theme={theme} onToggleTheme={() => setTheme((current) => (current === 'light' ? 'dark' : 'light'))} gateway={gateway}>
        {view === 'overview' && <Overview onNavigate={navigate} onAction={notify} gateway={gateway} />}
        {view === 'storage' && <Storage onAction={notify} gateway={gateway} />}
        {view === 'apps' && <Apps onAction={notify} />}
        {view === 'people' && <People onAction={notify} />}
        {view === 'network' && <Network onAction={notify} gateway={gateway} />}
        {view === 'settings' && <Settings theme={theme} onToggleTheme={setTheme} onAction={notify} gateway={gateway} />}
      </Shell>

      <div className={`toast ${toast ? 'is-visible' : ''}`} role="status" aria-live="polite">
        <span className="toast-icon"><Icon name="check" size={16} /></span>
        <span>{toast}</span>
        <button type="button" className="icon-button small" aria-label="Dismiss notification" onClick={() => setToast(null)}>
          <Icon name="x" size={14} />
        </button>
      </div>
    </>
  );
}
