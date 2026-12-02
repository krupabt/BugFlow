import React from 'react';
import { Settings as SettingsIcon, Shield, Database, Server, User, Mail } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

export default function Settings() {
  const { user } = useAuth();

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">System & Account Settings</h1>
          <p className="page-subtitle">Configure application preferences, database status, and security keys</p>
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1.2fr 1fr', gap: '24px' }}>
        {/* Account Info */}
        <div className="card">
          <h2 style={{ fontSize: '1rem', fontWeight: 700, marginBottom: '16px', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <User size={18} /> Profile Information
          </h2>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '12px', fontSize: '0.88rem' }}>
            <div>
              <span style={{ color: '#74748B', display: 'block', fontSize: '0.78rem', fontWeight: 600 }}>User ID</span>
              <strong>{user?.id}</strong>
            </div>
            <div>
              <span style={{ color: '#74748B', display: 'block', fontSize: '0.78rem', fontWeight: 600 }}>Full Name</span>
              <strong>{user?.name}</strong>
            </div>
            <div>
              <span style={{ color: '#74748B', display: 'block', fontSize: '0.78rem', fontWeight: 600 }}>Email Address</span>
              <strong>{user?.email}</strong>
            </div>
            <div>
              <span style={{ color: '#74748B', display: 'block', fontSize: '0.78rem', fontWeight: 600 }}>System Role</span>
              <span className="user-role-badge">{user?.role_display || user?.role}</span>
            </div>
          </div>
        </div>

        {/* System & Data Store Info */}
        <div className="card">
          <h2 style={{ fontSize: '1rem', fontWeight: 700, marginBottom: '16px', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Database size={18} /> System Integration Status
          </h2>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '12px', fontSize: '0.88rem' }}>
            <div>
              <span style={{ color: '#74748B', display: 'block', fontSize: '0.78rem', fontWeight: 600 }}>System Storage</span>
              <span>Enterprise Active Data Store (Connected)</span>
            </div>
            <div>
              <span style={{ color: '#74748B', display: 'block', fontSize: '0.78rem', fontWeight: 600 }}>Workspace Environment</span>
              <span>Production Enterprise Cluster</span>
            </div>
            <div>
              <span style={{ color: '#74748B', display: 'block', fontSize: '0.78rem', fontWeight: 600 }}>Initial Source Dataset</span>
              <span>Synthetic BugFlow CSV Bundle (730 Issues, 8 Projects, 48 Sprints, 20 Users, 5 Workflow States)</span>
            </div>
            <div>
              <span style={{ color: '#74748B', display: 'block', fontSize: '0.78rem', fontWeight: 600 }}>Workflow Pipeline</span>
              <span>Open → In Progress → Testing → Resolved → Closed</span>
            </div>
            <div style={{ paddingTop: '8px', borderTop: '1px solid #EAE5E0' }}>
              <span style={{ color: '#74748B', display: 'block', fontSize: '0.78rem', fontWeight: 600, marginBottom: '6px' }}>Connect</span>
              <a
                href="mailto:krupabt83@gmail.com"
                className="btn btn-primary"
                style={{ display: 'inline-flex', alignItems: 'center', gap: '8px', textDecoration: 'none', fontSize: '0.84rem' }}
              >
                <Mail size={15} />
                <span>Email Me (krupabt83@gmail.com)</span>
              </a>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
