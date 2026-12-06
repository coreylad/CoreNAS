import { useState } from 'react';
import type { Pool } from '../types';
import { pools, storageSummary } from '../data/mock';
import { Card } from '../components/Card';
import { Icon } from '../components/Icon';
import { Modal } from '../components/Modal';
import type { GatewaySnapshot } from '../data/gateway';

interface StorageProps {
  onAction: (message: string) => void;
  gateway: GatewaySnapshot | null;
}

const layouts = [
  { id: 'raidz1', name: 'RAIDZ1', detail: '1 disk of protection', note: 'Best for 3–5 disks' },
  { id: 'raidz2', name: 'RAIDZ2', detail: '2 disks of protection', note: 'Best for 6+ disks' },
  { id: 'mirror', name: 'Mirror', detail: '1:1 copy', note: 'Fast, uses half the space' },
];

const disks = [
  { id: 'sda', name: 'Disk 1', detail: 'WDC WD40EFPX · 4 TB · SN 7K2A91', health: 'Good' },
  { id: 'sdb', name: 'Disk 2', detail: 'WDC WD40EFPX · 4 TB · SN 7K2B14', health: 'Good' },
  { id: 'sdc', name: 'Disk 3', detail: 'WDC WD40EFPX · 4 TB · SN 7K2C08', health: 'Good' },
  { id: 'sdd', name: 'Disk 4', detail: 'WDC WD40EFPX · 4 TB · SN 7K2D77', health: 'Good' },
];

export function Storage({ onAction, gateway }: StorageProps) {
  const [creating, setCreating] = useState(false);
  const [step, setStep] = useState(1);
  const [name, setName] = useState('tank2');
  const [layout, setLayout] = useState('raidz1');
  const [selected, setSelected] = useState<string[]>(['sda', 'sdb', 'sdc']);

  const reset = () => {
    setCreating(false);
    setStep(1);
    setName('tank2');
    setLayout('raidz1');
    setSelected(['sda', 'sdb', 'sdc']);
  };

  const finish = () => {
    onAction(`Pool “${name}” creation queued (prototype)`);
    reset();
  };

  const toggleDisk = (id: string) => {
    setSelected((current) => (current.includes(id) ? current.filter((item) => item !== id) : [...current, id]));
  };

  return (
    <div className="page">
      <header className="page-head">
        <div>
          <p className="eyebrow">Storage</p>
          <h1>Your pools and datasets.</h1>
          <p className="lede">ZFS underneath, plain language on top. Snapshots and checksums are on by default.</p>
        </div>
        <button className="button primary" type="button" onClick={() => onAction('Pool creation is disabled until the safety harness exists')} disabled={Boolean(gateway)}>
          <Icon name="plus" size={17} />
          Create pool
        </button>
      </header>

      <div className="stat-strip">
        <div><span>Total capacity</span><strong>{storageSummary.total}</strong></div>
        <div><span>Used</span><strong>{storageSummary.used}</strong></div>
        <div><span>Free</span><strong>{storageSummary.free}</strong></div>
        <div><span>Pools</span><strong>{storageSummary.pools}</strong></div>
      </div>

      {gateway && (
        <Card className="dataset-card" title="Storage service" eyebrow="Live read-only status">
          <div className="summary-row"><span>Backend</span><strong>{gateway.storage.backend}</strong></div>
          <div className="summary-row"><span>Mode</span><strong>{gateway.storage.mode}</strong></div>
          <p className="muted small">{gateway.storage.message}</p>
        </Card>
      )}

      {gateway && (
        <Card className="dataset-card" title="Detected disks" eyebrow="Read-only hardware inventory" padded={false}>
          <div className="table-wrap">
            <table className="data-table">
              <thead><tr><th>Path</th><th>Model</th><th>Size</th><th>Transport</th><th>Serial</th></tr></thead>
              <tbody>{gateway.disks.filter((disk) => disk.type === 'disk').map((disk) => (
                <tr key={disk.id}><td><code>{disk.id}</code></td><td>{disk.model ?? 'Unknown model'}</td><td>{disk.sizeBytes ? Math.round(disk.sizeBytes / 1e9) + ' GB' : 'Unknown'}</td><td>{disk.transport ?? 'Unknown'}</td><td>{disk.serial ?? 'Unavailable'}</td></tr>
              ))}</tbody>
            </table>
          </div>
          <p className="muted small">Inventory is live; destructive storage actions are disabled.</p>
        </Card>
      )}

      <div className="storage-grid">
        {pools.map((pool) => (
          <PoolCard key={pool.id} pool={pool} onAction={onAction} />
        ))}
      </div>

      <Card
        className="dataset-card"
        title="Datasets"
        eyebrow="Where your files actually live"
        action={<button className="button ghost" type="button" onClick={() => onAction('Dataset creation is a prototype')}><Icon name="plus" size={16} /> New dataset</button>}
        padded={false}
      >
        <div className="table-wrap">
          <table className="data-table">
            <thead>
              <tr>
                <th>Dataset</th>
                <th>Used</th>
                <th>Quota</th>
                <th>Snapshots</th>
                <th>Encryption</th>
                <th><span className="sr-only">Actions</span></th>
              </tr>
            </thead>
            <tbody>
              {pools.flatMap((pool) => pool.datasets).map((dataset) => (
                <tr key={dataset.id}>
                  <td>
                    <span className="dataset-name"><Icon name="folder" size={16} /> {dataset.name}</span>
                  </td>
                  <td>{dataset.used}</td>
                  <td>{dataset.quota}</td>
                  <td>{dataset.snapshots}</td>
                  <td>{dataset.encrypted ? <span className="pill good"><Icon name="lock" size={13} /> Encrypted</span> : <span className="pill">Off</span>}</td>
                  <td><button className="icon-button small" type="button" aria-label={`Manage ${dataset.name}`} onClick={() => onAction(`${dataset.name} selected`)}><Icon name="more" size={16} /></button></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Card>

      <div className="notice">
        <span className="notice-icon"><Icon name="shield" size={19} /></span>
        <div><strong>Last scrub: yesterday, 02:14</strong><span>tank · 0 errors found · next scrub in 29 days</span></div>
        <button className="text-button" type="button" onClick={() => onAction('Scrub scheduled (prototype)')}>Scrub now</button>
      </div>

      <Modal
        open={creating}
        onClose={reset}
        title="Create a pool"
        description="A pool is the container for your datasets. We’ll suggest a safe layout."
        width="lg"
        footer={
          <>
            <button className="button ghost" type="button" onClick={reset}>Cancel</button>
            <div className="modal-actions">
              {step > 1 && <button className="button ghost" type="button" onClick={() => setStep(step - 1)}>Back</button>}
              {step < 3 ? (
                <button className="button primary" type="button" onClick={() => setStep(step + 1)} disabled={step === 1 && !name.trim()}>
                  Continue
                </button>
              ) : (
                <button className="button primary" type="button" onClick={finish} disabled={selected.length < 2}>
                  Create pool
                </button>
              )}
            </div>
          </>
        }
      >
        <div className="steps" aria-label={`Step ${step} of 3`}>
          {[1, 2, 3].map((number) => (
            <span key={number} className={`step ${step >= number ? 'is-done' : ''}`}>
              <b>{step > number ? <Icon name="check" size={13} /> : number}</b>
              {number === 1 ? 'Name' : number === 2 ? 'Disks' : 'Review'}
            </span>
          ))}
        </div>

        {step === 1 && (
          <div className="form-stack">
            <label className="field">
              <span>Pool name</span>
              <input value={name} onChange={(event) => setName(event.target.value.replace(/[^a-zA-Z0-9_-]/g, ''))} placeholder="tank" />
              <small>Lowercase letters, numbers, dashes, and underscores.</small>
            </label>
            <div className="field">
              <span>Protection</span>
              <div className="choice-grid">
                {layouts.map((item) => (
                  <button
                    key={item.id}
                    type="button"
                    className={`choice ${layout === item.id ? 'is-selected' : ''}`}
                    onClick={() => setLayout(item.id)}
                  >
                    <strong>{item.name}</strong>
                    <span>{item.detail}</span>
                    <small>{item.note}</small>
                  </button>
                ))}
              </div>
            </div>
          </div>
        )}

        {step === 2 && (
          <div className="form-stack">
            <p className="muted">Select the disks for this pool. All data on selected disks will be erased.</p>
            <div className="disk-list">
              {disks.map((disk) => (
                <label key={disk.id} className={`disk-row ${selected.includes(disk.id) ? 'is-selected' : ''}`}>
                  <input type="checkbox" checked={selected.includes(disk.id)} onChange={() => toggleDisk(disk.id)} />
                  <span className="disk-icon"><Icon name="hardDrive" size={19} /></span>
                  <span className="disk-copy"><strong>{disk.name}</strong><small>{disk.detail}</small></span>
                  <span className="pill good">{disk.health}</span>
                </label>
              ))}
            </div>
            <p className="hint"><Icon name="shield" size={15} /> {selected.length} disks selected · {layouts.find((item) => item.id === layout)?.name}</p>
          </div>
        )}

        {step === 3 && (
          <div className="review">
            <div className="review-row"><span>Pool name</span><strong>{name}</strong></div>
            <div className="review-row"><span>Layout</span><strong>{layouts.find((item) => item.id === layout)?.name}</strong></div>
            <div className="review-row"><span>Disks</span><strong>{selected.length} × 4 TB</strong></div>
            <div className="review-row"><span>Usable capacity</span><strong>{layout === 'mirror' ? '8 TB' : layout === 'raidz2' ? '8 TB' : '12 TB'}</strong></div>
            <div className="review-warning">
              <Icon name="shield" size={17} />
              <span>This will erase the selected disks. The pool will be created with compression and daily snapshots enabled.</span>
            </div>
          </div>
        )}
      </Modal>
    </div>
  );
}

function PoolCard({ pool, onAction }: { pool: Pool; onAction: (message: string) => void }) {
  return (
    <Card className="pool-card" padded={false}>
      <div className="pool-card-head">
        <div className="pool-title">
          <span className={`pool-icon ${pool.status}`}><Icon name="hardDrive" size={18} /></span>
          <div><h2>{pool.name}</h2><p>{pool.layout} · {pool.disks} disks</p></div>
        </div>
        <span className="status-tag good"><span className="status-dot" /> {pool.status}</span>
      </div>
      <div className="pool-card-body">
        <div className="pool-numbers">
          <div><strong>{pool.used}</strong><span>used</span></div>
          <div><strong>{pool.free}</strong><span>free</span></div>
          <div><strong>{pool.total}</strong><span>total</span></div>
        </div>
        <div className="meter large" aria-hidden="true"><span style={{ width: `${pool.usedPercent}%` }} /></div>
        <div className="pool-meta"><span>{pool.usedPercent}% full</span><span>{pool.datasets.length} datasets</span></div>
      </div>
      <div className="pool-card-foot">
        <button className="text-button" type="button" onClick={() => onAction(`${pool.name} details opened`)}>Manage pool <Icon name="chevronRight" size={14} /></button>
        <button className="icon-button small" type="button" aria-label={`More options for ${pool.name}`} onClick={() => onAction(`${pool.name} menu opened`)}><Icon name="more" size={16} /></button>
      </div>
    </Card>
  );
}
