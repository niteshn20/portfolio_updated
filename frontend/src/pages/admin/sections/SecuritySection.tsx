import React, { useState } from 'react';
import { ShieldCheck, Database, KeyRound, Clock, CheckCircle2, AlertCircle } from 'lucide-react';
import { ServerStatsResponse } from '../../../types/api';
import { AuditLogEntry } from '../../../types/cms';
import { Button } from '../../../components/Button';

interface SecuritySectionProps {
  stats: ServerStatsResponse | null;
  auditLogs: AuditLogEntry[];
  onChangePassword: (currentPass: string, newPass: string) => Promise<{ success: boolean; message: string }>;
}

export const SecuritySection: React.FC<SecuritySectionProps> = ({
  stats,
  auditLogs,
  onChangePassword,
}) => {
  const [currentPassword, setCurrentPassword] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [message, setMessage] = useState<{ type: 'success' | 'error'; text: string } | null>(null);

  const handlePasswordSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setMessage(null);

    if (newPassword.length < 8) {
      setMessage({ type: 'error', text: 'New password must be at least 8 characters long.' });
      return;
    }

    if (newPassword !== confirmPassword) {
      setMessage({ type: 'error', text: 'New password and confirmation do not match.' });
      return;
    }

    setIsSubmitting(true);
    try {
      const res = await onChangePassword(currentPassword, newPassword);
      setMessage({ type: 'success', text: res.message });
      setCurrentPassword('');
      setNewPassword('');
      setConfirmPassword('');
    } catch (err: any) {
      setMessage({ type: 'error', text: err.message || 'Failed to update password.' });
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="cms-section-container">
      <div className="cms-two-col-layout">
        {/* Left Column: Password Management */}
        <div className="admin-panel">
          <div className="admin-panel-title">
            <span style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <KeyRound size={18} color="#059669" />
              <span>Admin Account Security</span>
            </span>
          </div>

          <p style={{ color: 'var(--text-secondary)', fontSize: '0.875rem', marginBottom: '1.25rem' }}>
            Passwords are verified and hashed in PostgreSQL using the Argon2id cryptographic algorithm.
          </p>

          {message && (
            <div
              style={{
                padding: '10px 14px',
                borderRadius: '8px',
                fontSize: '0.85rem',
                fontWeight: 500,
                marginBottom: '1rem',
                display: 'flex',
                alignItems: 'center',
                gap: '8px',
                backgroundColor: message.type === 'success' ? '#ECFDF5' : '#FEF2F2',
                color: message.type === 'success' ? '#065F46' : '#991B1B',
                border: `1px solid ${message.type === 'success' ? '#A7F3D0' : '#FCA5A5'}`,
              }}
            >
              {message.type === 'success' ? <CheckCircle2 size={16} /> : <AlertCircle size={16} />}
              <span>{message.text}</span>
            </div>
          )}

          <form onSubmit={handlePasswordSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
            <div className="admin-form-group">
              <label className="admin-label">Current Password *</label>
              <input
                type="password"
                className="admin-input"
                value={currentPassword}
                onChange={(e) => setCurrentPassword(e.target.value)}
                required
              />
            </div>

            <div className="admin-form-group">
              <label className="admin-label">New Password (min 8 characters) *</label>
              <input
                type="password"
                className="admin-input"
                value={newPassword}
                onChange={(e) => setNewPassword(e.target.value)}
                required
              />
            </div>

            <div className="admin-form-group">
              <label className="admin-label">Confirm New Password *</label>
              <input
                type="password"
                className="admin-input"
                value={confirmPassword}
                onChange={(e) => setConfirmPassword(e.target.value)}
                required
              />
            </div>

            <Button type="submit" variant="primary" disabled={isSubmitting}>
              {isSubmitting ? 'Updating...' : 'Update Password'}
            </Button>
          </form>
        </div>

        {/* Right Column: Telemetry & Security Engine */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
          <div className="admin-panel">
            <div className="admin-panel-title">
              <span style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                <ShieldCheck size={18} color="#059669" />
                <span>Active Security Protections</span>
              </span>
            </div>

            <div className="telemetry-row">
              <span className="telemetry-label">Password Storage</span>
              <span className="telemetry-value" style={{ color: '#059669' }}>Argon2id (PostgreSQL)</span>
            </div>
            <div className="telemetry-row">
              <span className="telemetry-label">Session Protection</span>
              <span className="telemetry-value" style={{ color: '#059669' }}>HttpOnly Cookie</span>
            </div>
            <div className="telemetry-row">
              <span className="telemetry-label">Session Token Signature</span>
              <span className="telemetry-value">HMAC-SHA256 (Stateless)</span>
            </div>
            <div className="telemetry-row">
              <span className="telemetry-label">CSRF Token Binding</span>
              <span className="telemetry-value" style={{ color: '#059669' }}>Session SID Bound</span>
            </div>
            <div className="telemetry-row">
              <span className="telemetry-label">Rate Limiter Threshold</span>
              <span className="telemetry-value">5 attempts / 15m</span>
            </div>
          </div>

          <div className="admin-panel">
            <div className="admin-panel-title">
              <span style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                <Database size={18} />
                <span>Backend Telemetry</span>
              </span>
              {stats?.status === 'online' && (
                <span style={{ display: 'inline-flex', alignItems: 'center', gap: '4px', fontSize: '0.75rem', color: '#059669', fontWeight: 600 }}>
                  <CheckCircle2 size={13} /> ONLINE
                </span>
              )}
            </div>

            <div className="telemetry-row">
              <span className="telemetry-label">Python Version</span>
              <span className="telemetry-value">{stats?.pythonVersion ? `Python ${stats.pythonVersion}` : '3.12'}</span>
            </div>
            <div className="telemetry-row">
              <span className="telemetry-label">Process Uptime</span>
              <span className="telemetry-value">{stats?.uptime ? `${Math.floor(stats.uptime)} seconds` : 'Active'}</span>
            </div>
            <div className="telemetry-row">
              <span className="telemetry-label">Server Verified Time</span>
              <span className="telemetry-value" style={{ fontSize: '0.75rem' }}>
                {stats?.serverTime ? new Date(stats.serverTime).toLocaleTimeString() : 'Verified'}
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* Audit Logs Table */}
      <div className="admin-panel" style={{ marginTop: '1.5rem' }}>
        <div className="admin-panel-title">
          <span>Security & Content Audit Ledger</span>
          <span style={{ fontSize: '0.8rem', color: '#6B7280', fontWeight: 400 }}>Last {auditLogs.length} events</span>
        </div>

        <div style={{ overflowX: 'auto' }}>
          <table className="cms-table">
            <thead>
              <tr>
                <th>Timestamp</th>
                <th>Administrator</th>
                <th>Action</th>
                <th>Resource Type</th>
                <th>Resource ID</th>
              </tr>
            </thead>
            <tbody>
              {auditLogs.map((log) => (
                <tr key={log.id}>
                  <td style={{ fontSize: '0.8rem', color: '#6B7280', whiteSpace: 'nowrap' }}>
                    <Clock size={12} style={{ display: 'inline', marginRight: '4px' }} />
                    {new Date(log.created_at).toLocaleString()}
                  </td>
                  <td style={{ fontWeight: 600 }}>{log.admin_username}</td>
                  <td>
                    <span className="cms-badge-action">{log.action}</span>
                  </td>
                  <td style={{ color: '#374151' }}>{log.resource_type}</td>
                  <td style={{ fontFamily: 'var(--font-mono)', fontSize: '0.8rem' }}>{log.resource_id}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
