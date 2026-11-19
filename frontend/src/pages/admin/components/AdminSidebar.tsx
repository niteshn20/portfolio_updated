import React from 'react';
import {
  LayoutDashboard,
  User,
  Layers,
  Cpu,
  Briefcase,
  GraduationCap,
  Award,
  Share2,
  Sliders,
  ShieldCheck,
  ExternalLink,
  LogOut,
} from 'lucide-react';
import { CMSSection } from '../../../types/cms';

interface AdminSidebarProps {
  activeSection: CMSSection;
  onSelectSection: (section: CMSSection) => void;
  username: string | null;
  onLogout: () => void;
  isLoggingOut: boolean;
}

interface NavItem {
  id: CMSSection;
  label: string;
  icon: React.ReactNode;
}

const NAV_ITEMS: NavItem[] = [
  { id: 'overview', label: 'Overview', icon: <LayoutDashboard size={18} /> },
  { id: 'profile', label: 'Profile & About', icon: <User size={18} /> },
  { id: 'projects', label: 'Projects', icon: <Layers size={18} /> },
  { id: 'skills', label: 'Skills Matrix', icon: <Cpu size={18} /> },
  { id: 'experience', label: 'Experience', icon: <Briefcase size={18} /> },
  { id: 'education', label: 'Education', icon: <GraduationCap size={18} /> },
  { id: 'certifications', label: 'Certifications', icon: <Award size={18} /> },
  { id: 'social', label: 'Social Links', icon: <Share2 size={18} /> },
  { id: 'settings', label: 'SEO & Settings', icon: <Sliders size={18} /> },
  { id: 'security', label: 'Security & Telemetry', icon: <ShieldCheck size={18} /> },
];

export const AdminSidebar: React.FC<AdminSidebarProps> = ({
  activeSection,
  onSelectSection,
  username,
  onLogout,
  isLoggingOut,
}) => {
  return (
    <aside className="cms-sidebar">
      {/* Brand Header */}
      <div className="cms-sidebar-brand">
        <div className="cms-sidebar-logo">
          <span>PORTFOLIO CMS</span>
          <span className="brand-dot" />
        </div>
        <div className="cms-sidebar-user">
          <div className="admin-avatar">{username ? username.charAt(0).toUpperCase() : 'A'}</div>
          <div className="cms-user-text">
            <span className="cms-user-name">{username || 'Administrator'}</span>
            <span className="cms-user-badge">Database Verified</span>
          </div>
        </div>
      </div>

      {/* Navigation Sections */}
      <nav className="cms-sidebar-nav" aria-label="CMS Navigation">
        {NAV_ITEMS.map((item) => {
          const isActive = activeSection === item.id;
          return (
            <button
              key={item.id}
              type="button"
              className={`cms-nav-item ${isActive ? 'active' : ''}`}
              aria-current={isActive ? 'page' : undefined}
              onClick={() => onSelectSection(item.id)}
            >
              <span className="cms-nav-icon">{item.icon}</span>
              <span className="cms-nav-label">{item.label}</span>
              {isActive && <span className="cms-nav-indicator" />}
            </button>
          );
        })}
      </nav>

      {/* Footer Actions */}
      <div className="cms-sidebar-footer">
        <a href="/" target="_blank" rel="noopener noreferrer" className="cms-footer-btn">
          <ExternalLink size={15} />
          <span>View Live Site</span>
        </a>

        <button
          type="button"
          onClick={onLogout}
          disabled={isLoggingOut}
          className="cms-footer-btn logout"
        >
          <LogOut size={15} />
          <span>{isLoggingOut ? 'Signing out...' : 'Sign Out'}</span>
        </button>
      </div>
    </aside>
  );
};
