import { useState } from 'react';
import { people } from '../data/mock';
import { Card } from '../components/Card';
import { Icon } from '../components/Icon';
import { Modal } from '../components/Modal';

interface PeopleProps {
  onAction: (message: string) => void;
}

export function People({ onAction }: PeopleProps) {
  const [adding, setAdding] = useState(false);
  const [name, setName] = useState('');
  const [username, setUsername] = useState('');
  const [role, setRole] = useState<'User' | 'Administrator'>('User');

  const reset = () => {
    setAdding(false);
    setName('');
    setUsername('');
    setRole('User');
  };

  const add = () => {
    onAction(`${name || 'New person'} added as ${role.toLowerCase()} (prototype)`);
    reset();
  };

  return (
    <div className="page">
      <header className="page-head">
        <div>
          <p className="eyebrow">People</p>
          <h1>Who can use this NAS?</h1>
          <p className="lede">Give people their own login and only the access they need.</p>
        </div>
        <button className="button primary" type="button" onClick={() => setAdding(true)}>
          <Icon name="plus" size={17} />
          Add person
        </button>
      </header>

      <div className="people-grid">
        <Card className="people-list-card" title="People" eyebrow={`${people.length} accounts`} padded={false}>
          <ul className="people-list">
            {people.map((person) => (
              <li key={person.id}>
                <span className="avatar" style={{ background: person.color }}>{person.initials}</span>
                <div className="person-copy">
                  <strong>{person.name}</strong>
                  <span>@{person.username}</span>
                </div>
                <span className={`pill ${person.role === 'Administrator' ? 'good' : ''}`}>{person.role}</span>
                <span className="person-status"><span className="status-dot" /> {person.status}</span>
                <button className="icon-button small" type="button" aria-label={`Manage ${person.name}`} onClick={() => onAction(`${person.name} selected`)}>
                  <Icon name="more" size={16} />
                </button>
              </li>
            ))}
          </ul>
        </Card>

        <Card className="access-card" title="Access rules" eyebrow="Plain-language permissions">
          <div className="access-row">
            <span className="quick-icon"><Icon name="folder" size={18} /></span>
            <div><strong>Family shared folder</strong><span>tank/media · read and write · SMB</span></div>
            <span className="pill good">2 people</span>
          </div>
          <div className="access-row">
            <span className="quick-icon"><Icon name="folder" size={18} /></span>
            <div><strong>Photos</strong><span>tank/photos · read and write · encrypted</span></div>
            <span className="pill good">1 person</span>
          </div>
          <div className="access-row">
            <span className="quick-icon"><Icon name="lock" size={18} /></span>
            <div><strong>Admin only</strong><span>System settings and pool management</span></div>
            <span className="pill">1 person</span>
          </div>
          <button className="text-button access-link" type="button" onClick={() => onAction('Access rule editor is a prototype')}>
            Edit access rules <Icon name="chevronRight" size={14} />
          </button>
        </Card>
      </div>

      <div className="notice">
        <span className="notice-icon"><Icon name="shield" size={19} /></span>
        <div><strong>Two-factor authentication is available</strong><span>Add it to any administrator account from their profile.</span></div>
        <button className="text-button" type="button" onClick={() => onAction('Security settings opened')}>Review security</button>
      </div>

      <Modal
        open={adding}
        onClose={reset}
        title="Add a person"
        description="They’ll get their own username and password. You can choose their access next."
        footer={
          <>
            <button className="button ghost" type="button" onClick={reset}>Cancel</button>
            <button className="button primary" type="button" onClick={add} disabled={!name.trim() || !username.trim()}>Add person</button>
          </>
        }
      >
        <div className="form-stack">
          <label className="field"><span>Full name</span><input value={name} onChange={(event) => setName(event.target.value)} placeholder="Alex Smith" /></label>
          <label className="field"><span>Username</span><input value={username} onChange={(event) => setUsername(event.target.value.toLowerCase().replace(/[^a-z0-9._-]/g, ''))} placeholder="alex" /></label>
          <div className="field">
            <span>Role</span>
            <div className="choice-grid two">
              <button type="button" className={`choice ${role === 'User' ? 'is-selected' : ''}`} onClick={() => setRole('User')}>
                <strong>User</strong><span>Files and apps you allow</span>
              </button>
              <button type="button" className={`choice ${role === 'Administrator' ? 'is-selected' : ''}`} onClick={() => setRole('Administrator')}>
                <strong>Administrator</strong><span>Full system access</span>
              </button>
            </div>
          </div>
          <label className="check-row"><input type="checkbox" defaultChecked /><span>Send an invite with a temporary password</span></label>
        </div>
      </Modal>
    </div>
  );
}
