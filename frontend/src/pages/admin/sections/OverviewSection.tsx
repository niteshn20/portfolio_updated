import React from 'react';
import {
  Layers,
  Cpu,
  Briefcase,
  Award,
  Plus,
  Edit3,
  Clock,
  ArrowUpRight,
  GitCommit,
} from 'lucide-react';
import { OverviewStats, CMSSection } from '../../../types/cms';
import { Button } from '../../../components/Button';

interface OverviewSectionProps {
  stats: OverviewStats | null;
  onNavigate: (section: CMSSection) => void;
  onOpenAddProject: () => void;
}

export const OverviewSection: React.FC<OverviewSectionProps> = ({
  stats,
  onNavigate,
  onOpenAddProject,
}) => {
  return (
    <div className="cms-overview-grid">
      {/* 1. Quick Stats Cards */}
      <div className="cms-stats-cards-row">
        <div className="cms-stat-card" onClick={() => onNavigate('projects')}>
          <div className="cms-stat-header">
            <span className="cms-stat-label">Projects</span>
            <span className="cms-stat-icon-wrapper"><Layers size={18} /></span>
          </div>
          <div className="cms-stat-number">{stats?.total_projects ?? 0}</div>
          <div className="cms-stat-sub">
            <span style={{ color: '#059669', fontWeight: 600 }}>{stats?.published_projects ?? 0} published</span>
            {stats && stats.draft_projects > 0 && (
              <span style={{ color: '#D97706', marginLeft: '6px' }}>({stats.draft_projects} draft)</span>
            )}
          </div>
        </div>

        <div className="cms-stat-card" onClick={() => onNavigate('skills')}>
          <div className="cms-stat-header">
            <span className="cms-stat-label">Skills</span>
            <span className="cms-stat-icon-wrapper"><Cpu size={18} /></span>
          </div>
          <div className="cms-stat-number">{stats?.total_skills ?? 0}</div>
          <div className="cms-stat-sub">Across 5 domains</div>
        </div>

        <div className="cms-stat-card" onClick={() => onNavigate('experience')}>
          <div className="cms-stat-header">
            <span className="cms-stat-label">Experience</span>
            <span className="cms-stat-icon-wrapper"><Briefcase size={18} /></span>
          </div>
          <div className="cms-stat-number">{stats?.total_experiences ?? 0}</div>
          <div className="cms-stat-sub">Timeline entries</div>
        </div>

        <div className="cms-stat-card" onClick={() => onNavigate('certifications')}>
          <div className="cms-stat-header">
            <span className="cms-stat-label">Certifications</span>
            <span className="cms-stat-icon-wrapper"><Award size={18} /></span>
          </div>
          <div className="cms-stat-number">{stats?.total_certifications ?? 0}</div>
          <div className="cms-stat-sub">Awards & credentials</div>
        </div>
      </div>

      {/* 2. Middle Row: Quick Actions & Version Telemetry */}
      <div className="cms-two-col-layout">
        {/* Quick Actions Panel */}
        <div className="admin-panel">
          <div className="admin-panel-title">
            <span>Quick Management Actions</span>
          </div>
          <p style={{ color: 'var(--text-secondary)', fontSize: '0.875rem', marginBottom: '1.25rem' }}>
            Frequently accessed content editing shortcuts.
          </p>

          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px' }}>
            <Button
              variant="primary"
              onClick={onOpenAddProject}
              icon={<Plus size={15} />}
            >
              Add Project
            </Button>
            <Button
              variant="outline"
              onClick={() => onNavigate('profile')}
              icon={<Edit3 size={15} />}
            >
              Edit Profile
            </Button>
            <Button
              variant="outline"
              onClick={() => onNavigate('skills')}
              icon={<Plus size={15} />}
            >
              Manage Skills
            </Button>
            <Button
              variant="outline"
              onClick={() => onNavigate('experience')}
              icon={<Plus size={15} />}
            >
              Add Experience
            </Button>
          </div>

          <div style={{ marginTop: '1.5rem', paddingTop: '1.5rem', borderTop: '1px solid #EBEBEB' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <span style={{ fontSize: '0.85rem', color: '#6B7280' }}>Published Content Version</span>
              <span style={{ fontSize: '0.9rem', fontWeight: 600, color: '#111827', display: 'flex', alignItems: 'center', gap: '6px' }}>
                <GitCommit size={15} color="#059669" />
                v{stats?.last_content_version ?? 1}
              </span>
            </div>
            {stats?.latest_update && (
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: '8px' }}>
                <span style={{ fontSize: '0.85rem', color: '#6B7280' }}>Last Snapshot Time</span>
                <span style={{ fontSize: '0.8rem', color: '#374151' }}>
                  {new Date(stats.latest_update).toLocaleString()}
                </span>
              </div>
            )}
          </div>
        </div>

        {/* Recent Activity Audit Logs */}
        <div className="admin-panel">
          <div className="admin-panel-title">
            <span>Recent Content Updates</span>
            <button
              type="button"
              onClick={() => onNavigate('security')}
              style={{
                background: 'none',
                border: 'none',
                color: '#059669',
                fontSize: '0.8rem',
                fontWeight: 600,
                cursor: 'pointer',
                display: 'flex',
                alignItems: 'center',
                gap: '4px',
              }}
            >
              View All <ArrowUpRight size={13} />
            </button>
          </div>

          <div className="cms-activity-list">
            {stats && stats.latest_audit_logs.length > 0 ? (
              stats.latest_audit_logs.map((log) => (
                <div key={log.id} className="cms-activity-item">
                  <div className="cms-activity-dot" />
                  <div className="cms-activity-details">
                    <div className="cms-activity-action">
                      <span className="cms-badge-action">{log.action}</span>
                      <span className="cms-activity-target">{log.resource_type}: {log.resource_id}</span>
                    </div>
                    <div className="cms-activity-time">
                      <Clock size={12} />
                      <span>{new Date(log.created_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })} by {log.admin_username}</span>
                    </div>
                  </div>
                </div>
              ))
            ) : (
              <p style={{ color: '#9CA3AF', fontSize: '0.875rem', margin: '1rem 0' }}>
                No recent activity recorded.
              </p>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
