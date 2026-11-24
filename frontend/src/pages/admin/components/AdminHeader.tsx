import React from 'react';
import { RefreshCw, CheckCircle2, AlertCircle, Clock } from 'lucide-react';
import { CMSSection, DeploymentJob } from '../../../types/cms';
import { Button } from '../../../components/Button';

interface AdminHeaderProps {
  activeSection: CMSSection;
  latestDeployment: DeploymentJob | null;
  onDeploy: () => void;
  isDeploying: boolean;
}

const SECTION_TITLES: Record<CMSSection, { title: string; subtitle: string }> = {
  overview: {
    title: 'Dashboard Overview',
    subtitle: 'System telemetry, recent updates, and portfolio metrics.',
  },
  profile: {
    title: 'Profile & About Information',
    subtitle: 'Manage your professional bio, headline, technical pillars, and career journey.',
  },
  projects: {
    title: 'Projects Showcase',
    subtitle: 'Add, update, reorder, and publish engineered software and AI projects.',
  },
  skills: {
    title: 'Skills Matrix',
    subtitle: 'Group skills by domain, set proficiency, and organize technical capabilities.',
  },
  experience: {
    title: 'Work Experience',
    subtitle: 'Career appointments, achievements, organizations, and timelines.',
  },
  education: {
    title: 'Academic Education',
    subtitle: 'Degrees, institutions, academic grades, and honors.',
  },
  certifications: {
    title: 'Certifications & Awards',
    subtitle: 'Technical credentials, conference symposia, and competition wins.',
  },
  social: {
    title: 'Social & External Links',
    subtitle: 'GitHub, LinkedIn, Email, and public developer profiles.',
  },
  settings: {
    title: 'SEO & Site Configuration',
    subtitle: 'Hero headline, CTAs, metrics counters, and meta tags.',
  },
  security: {
    title: 'Security & System Telemetry',
    subtitle: 'Stateless session inspection, timing-safe auth defense, and password management.',
  },
  inquiries: {
    title: 'Inquiries & Contact Messages',
    subtitle: 'Review, manage, search, and respond to incoming visitor submissions.',
  },
};

export const AdminHeader: React.FC<AdminHeaderProps> = ({
  activeSection,
  latestDeployment,
  onDeploy,
  isDeploying,
}) => {
  const current = SECTION_TITLES[activeSection];

  const getDeployStatusBadge = () => {
    if (!latestDeployment) {
      return (
        <span className="deploy-pill ready">
          <CheckCircle2 size={13} />
          <span>Snapshot Ready</span>
        </span>
      );
    }

    if (isDeploying || latestDeployment.status === 'IN_PROGRESS' || latestDeployment.status === 'TRIGGERED') {
      return (
        <span className="deploy-pill building">
          <Clock size={13} className="spin-icon" />
          <span>Deploying v{latestDeployment.content_version}...</span>
        </span>
      );
    }

    if (latestDeployment.status === 'SUCCESS') {
      return (
        <span className="deploy-pill success">
          <CheckCircle2 size={13} />
          <span>Live Snapshot v{latestDeployment.content_version}</span>
        </span>
      );
    }

    return (
      <span className="deploy-pill failed">
        <AlertCircle size={13} />
        <span>Deploy Failed (Retryable)</span>
      </span>
    );
  };

  return (
    <header className="cms-header">
      <div className="cms-header-text">
        <h1 className="cms-header-title">{current.title}</h1>
        <p className="cms-header-subtitle">{current.subtitle}</p>
      </div>

      <div className="cms-header-actions">
        {getDeployStatusBadge()}

        <Button
          variant="outline"
          onClick={onDeploy}
          disabled={isDeploying}
          icon={<RefreshCw size={13} className={isDeploying ? 'spin-icon' : ''} />}
        >
          {isDeploying ? 'Publishing...' : 'Publish & Sync'}
        </Button>
      </div>
    </header>
  );
};
