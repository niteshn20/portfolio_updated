import React, { useState, useEffect, useCallback } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { ADMIN_LOGIN_PATH } from '../../config/adminRoute';
import { adminApi } from '../../api/adminApi';
import { ServerStatsResponse } from '../../types/api';
import {
  CMSSection,
  OverviewStats,
  ProjectItem,
  ProfileData,
  CategoryWithSkills,
  SkillItem,
  ExperienceItem,
  EducationItem,
  CertificationItem,
  SocialLinkItem,
  SiteSettingsData,
  DeploymentJob,
  AuditLogEntry,
} from '../../types/cms';
import { AdminSidebar } from './components/AdminSidebar';
import { AdminHeader } from './components/AdminHeader';
import { ToastContainer, ToastMessage } from './components/Toast';
import { OverviewSection } from './sections/OverviewSection';
import { ProjectsSection } from './sections/ProjectsSection';
import { ProfileSection } from './sections/ProfileSection';
import { SkillsSection } from './sections/SkillsSection';
import { ExperienceSection } from './sections/ExperienceSection';
import { EducationSection } from './sections/EducationSection';
import { CertificationsSection } from './sections/CertificationsSection';
import { SocialLinksSection } from './sections/SocialLinksSection';
import { SettingsSection } from './sections/SettingsSection';
import { SecuritySection } from './sections/SecuritySection';
import { InquiriesSection } from './sections/InquiriesSection';
import './admin.css';

const VALID_SECTIONS = new Set<CMSSection>([
  'overview',
  'profile',
  'projects',
  'skills',
  'experience',
  'education',
  'certifications',
  'social',
  'settings',
  'security',
  'inquiries',
]);

export const AdminDashboard: React.FC = () => {
  const { username, logout } = useAuth();
  const navigate = useNavigate();
  const [searchParams, setSearchParams] = useSearchParams();

  // Navigation State derived from URL query parameters
  const rawSection = searchParams.get('section');
  const activeSection: CMSSection =
    rawSection && VALID_SECTIONS.has(rawSection as CMSSection)
      ? (rawSection as CMSSection)
      : 'overview';

  // Normalize invalid or redundant overview section query parameters to canonical URL
  useEffect(() => {
    if (rawSection && (!VALID_SECTIONS.has(rawSection as CMSSection) || rawSection === 'overview')) {
      setSearchParams(
        (prev) => {
          const next = new URLSearchParams(prev);
          next.delete('section');
          return next;
        },
        { replace: true }
      );
    }
  }, [rawSection, setSearchParams]);

  // Update section while preserving all other query parameters and pushing browser history
  const handleSelectSection = useCallback(
    (section: CMSSection) => {
      setSearchParams((prev) => {
        const next = new URLSearchParams(prev);
        if (section === 'overview') {
          next.delete('section');
        } else {
          next.set('section', section);
        }
        return next;
      });
    },
    [setSearchParams]
  );

  const [isLoggingOut, setIsLoggingOut] = useState(false);

  // Global Toast Notifications State
  const [toasts, setToasts] = useState<ToastMessage[]>([]);

  const addToast = useCallback((type: 'success' | 'error' | 'info', text: string) => {
    const id = Math.random().toString(36).substring(2, 9);
    setToasts((prev) => [...prev, { id, type, text }]);
    setTimeout(() => {
      setToasts((prev) => prev.filter((t) => t.id !== id));
    }, 4500);
  }, []);

  const handleDismissToast = (id: string) => {
    setToasts((prev) => prev.filter((t) => t.id !== id));
  };

  // Telemetry & Overview State
  const [stats, setStats] = useState<ServerStatsResponse | null>(null);
  const [overview, setOverview] = useState<OverviewStats | null>(null);
  const [latestDeployment, setLatestDeployment] = useState<DeploymentJob | null>(null);
  const [isDeploying, setIsDeploying] = useState(false);

  // Sidebar unread inquiry count — fetched independently so it stays current
  const [unreadInquiries, setUnreadInquiries] = useState(0);

  const refreshUnreadCount = useCallback(async () => {
    try {
      const data = await adminApi.getInquiryStats();
      setUnreadInquiries(data.unread);
    } catch {
      // Non-critical: keep current value on failure, do not reset to 0
    }
  }, []);

  // CMS Resources State
  const [projects, setProjects] = useState<ProjectItem[]>([]);
  const [profile, setProfile] = useState<ProfileData | null>(null);
  const [skills, setSkills] = useState<CategoryWithSkills[]>([]);
  const [experiences, setExperiences] = useState<ExperienceItem[]>([]);
  const [educations, setEducations] = useState<EducationItem[]>([]);
  const [certifications, setCertifications] = useState<CertificationItem[]>([]);
  const [socialLinks, setSocialLinks] = useState<SocialLinkItem[]>([]);
  const [siteSettings, setSiteSettings] = useState<SiteSettingsData | null>(null);
  const [auditLogs, setAuditLogs] = useState<AuditLogEntry[]>([]);
  const [isLoadingSection, setIsLoadingSection] = useState(false);

  // 1. Initial Overview & Telemetry Fetch
  const loadOverviewAndTelemetry = useCallback(async () => {
    try {
      const [overviewData, serverStats, deployJobs] = await Promise.all([
        adminApi.getOverview(),
        adminApi.getStats(),
        adminApi.getDeployments(1),
      ]);
      setOverview(overviewData);
      setStats(serverStats);
      if (deployJobs && deployJobs.length > 0) {
        setLatestDeployment(deployJobs[0]);
      }
    } catch {
      // Session errors handled by ProtectedRoute/AuthContext
    }
  }, []);

  // Fetch unread count on mount
  useEffect(() => {
    refreshUnreadCount();
  }, [refreshUnreadCount]);

  useEffect(() => {
    loadOverviewAndTelemetry();
  }, [loadOverviewAndTelemetry]);

  // 2. Fetch specific section data when activeSection changes
  const loadActiveSectionData = useCallback(async () => {
    setIsLoadingSection(true);
    try {
      switch (activeSection) {
        case 'projects': {
          const data = await adminApi.getProjects();
          setProjects(data);
          break;
        }
        case 'profile': {
          const data = await adminApi.getProfile();
          setProfile(data);
          break;
        }
        case 'skills': {
          const data = await adminApi.getSkills();
          setSkills(data);
          break;
        }
        case 'experience': {
          const data = await adminApi.getExperiences();
          setExperiences(data);
          break;
        }
        case 'education': {
          const data = await adminApi.getEducations();
          setEducations(data);
          break;
        }
        case 'certifications': {
          const data = await adminApi.getCertifications();
          setCertifications(data);
          break;
        }
        case 'social': {
          const data = await adminApi.getSocialLinks();
          setSocialLinks(data);
          break;
        }
        case 'settings': {
          const data = await adminApi.getSettings();
          setSiteSettings(data);
          break;
        }
        case 'security': {
          const [logs, serverStats] = await Promise.all([
            adminApi.getAuditLogs(50),
            adminApi.getStats(),
          ]);
          setAuditLogs(logs);
          setStats(serverStats);
          break;
        }
        default:
          await loadOverviewAndTelemetry();
          break;
      }
    } catch (err: any) {
      addToast('error', `Failed to load ${activeSection} data: ${err.message || 'Server error'}`);
    } finally {
      setIsLoadingSection(false);
    }
  }, [activeSection, addToast, loadOverviewAndTelemetry]);

  useEffect(() => {
    loadActiveSectionData();
  }, [loadActiveSectionData]);

  // Logout Handler
  const handleLogout = async () => {
    setIsLoggingOut(true);
    try {
      await logout();
      navigate(ADMIN_LOGIN_PATH, { replace: true });
    } finally {
      setIsLoggingOut(false);
    }
  };

  // Deployment Trigger
  const handleTriggerDeploy = async () => {
    setIsDeploying(true);
    try {
      const job = await adminApi.triggerDeployment();
      setLatestDeployment(job);
      addToast('success', `Snapshot v${job.content_version} created and deployment triggered.`);
      await loadOverviewAndTelemetry();
    } catch (err: any) {
      addToast('error', `Deploy trigger failed: ${err.message || 'Server error'}`);
    } finally {
      setIsDeploying(false);
    }
  };

  // ---------------- Project Handlers ----------------
  const handleSaveProject = async (data: Partial<ProjectItem>, isNew: boolean) => {
    try {
      if (isNew) {
        await adminApi.createProject(data);
        addToast('success', `Project "${data.title}" created successfully.`);
      } else {
        await adminApi.updateProject(data.id!, data);
        addToast('success', `Project "${data.title || data.id}" updated.`);
      }
      const updated = await adminApi.getProjects();
      setProjects(updated);
      await loadOverviewAndTelemetry();
    } catch (err: any) {
      addToast('error', err.message || 'Failed to save project.');
      throw err;
    }
  };

  const handleDeleteProject = async (id: string) => {
    try {
      await adminApi.deleteProject(id);
      addToast('success', 'Project deleted successfully.');
      setProjects((prev) => prev.filter((p) => p.id !== id));
      await loadOverviewAndTelemetry();
    } catch (err: any) {
      addToast('error', err.message || 'Failed to delete project.');
      throw err;
    }
  };

  const handleReorderProjects = async (orders: { id: string; display_order: number }[]) => {
    try {
      await adminApi.reorderProjects(orders);
      addToast('success', 'Project display order saved.');
      const updated = await adminApi.getProjects();
      setProjects(updated);
    } catch (err: any) {
      addToast('error', err.message || 'Failed to reorder projects.');
    }
  };

  // ---------------- Profile Handler ----------------
  const handleSaveProfile = async (data: Partial<ProfileData>) => {
    try {
      const res = await adminApi.updateProfile(data);
      setProfile(res);
      addToast('success', 'Profile information updated successfully.');
      await loadOverviewAndTelemetry();
    } catch (err: any) {
      addToast('error', err.message || 'Failed to update profile.');
      throw err;
    }
  };

  // ---------------- Skills Handlers ----------------
  const handleCreateSkillCategory = async (data: { id: string; title: string; description?: string }) => {
    try {
      await adminApi.createSkillCategory(data);
      addToast('success', `Category "${data.title}" created.`);
      const updated = await adminApi.getSkills();
      setSkills(updated);
      await loadOverviewAndTelemetry();
    } catch (err: any) {
      addToast('error', err.message || 'Failed to create category.');
      throw err;
    }
  };

  const handleCreateSkill = async (data: { category_id: string; name: string; level?: string }) => {
    try {
      await adminApi.createSkill(data);
      addToast('success', `Skill "${data.name}" added.`);
      const updated = await adminApi.getSkills();
      setSkills(updated);
      await loadOverviewAndTelemetry();
    } catch (err: any) {
      addToast('error', err.message || 'Failed to add skill.');
      throw err;
    }
  };

  const handleUpdateSkill = async (id: string, data: Partial<SkillItem>) => {
    try {
      await adminApi.updateSkill(id, data);
      addToast('success', 'Skill updated.');
      const updated = await adminApi.getSkills();
      setSkills(updated);
    } catch (err: any) {
      addToast('error', err.message || 'Failed to update skill.');
    }
  };

  const handleDeleteSkill = async (id: string) => {
    try {
      await adminApi.deleteSkill(id);
      addToast('success', 'Skill removed.');
      const updated = await adminApi.getSkills();
      setSkills(updated);
      await loadOverviewAndTelemetry();
    } catch (err: any) {
      addToast('error', err.message || 'Failed to delete skill.');
      throw err;
    }
  };

  // ---------------- Experience Handlers ----------------
  const handleSaveExperience = async (data: Partial<ExperienceItem>, isNew: boolean) => {
    try {
      if (isNew) {
        await adminApi.createExperience(data);
        addToast('success', `Experience entry "${data.role}" created.`);
      } else {
        await adminApi.updateExperience(data.id!, data);
        addToast('success', `Experience entry "${data.role}" updated.`);
      }
      const updated = await adminApi.getExperiences();
      setExperiences(updated);
      await loadOverviewAndTelemetry();
    } catch (err: any) {
      addToast('error', err.message || 'Failed to save experience.');
      throw err;
    }
  };

  const handleDeleteExperience = async (id: string) => {
    try {
      await adminApi.deleteExperience(id);
      addToast('success', 'Experience entry deleted.');
      setExperiences((prev) => prev.filter((e) => e.id !== id));
      await loadOverviewAndTelemetry();
    } catch (err: any) {
      addToast('error', err.message || 'Failed to delete experience.');
      throw err;
    }
  };

  const handleReorderExperiences = async (orders: { id: string; display_order: number }[]) => {
    try {
      await adminApi.reorderExperiences(orders);
      addToast('success', 'Experience order saved.');
      const updated = await adminApi.getExperiences();
      setExperiences(updated);
    } catch (err: any) {
      addToast('error', err.message || 'Failed to reorder experiences.');
    }
  };

  // ---------------- Education Handlers ----------------
  const handleSaveEducation = async (data: Partial<EducationItem>, isNew: boolean) => {
    try {
      if (isNew) {
        await adminApi.createEducation(data);
        addToast('success', 'Academic record created.');
      } else {
        await adminApi.updateEducation(data.id!, data);
        addToast('success', 'Academic record updated.');
      }
      const updated = await adminApi.getEducations();
      setEducations(updated);
    } catch (err: any) {
      addToast('error', err.message || 'Failed to save education record.');
      throw err;
    }
  };

  const handleDeleteEducation = async (id: string) => {
    try {
      await adminApi.deleteEducation(id);
      addToast('success', 'Education record deleted.');
      setEducations((prev) => prev.filter((e) => e.id !== id));
    } catch (err: any) {
      addToast('error', err.message || 'Failed to delete education record.');
      throw err;
    }
  };

  // ---------------- Certifications Handlers ----------------
  const handleSaveCertification = async (data: Partial<CertificationItem>, isNew: boolean) => {
    try {
      if (isNew) {
        await adminApi.createCertification(data);
        addToast('success', `Certification "${data.title}" created.`);
      } else {
        await adminApi.updateCertification(data.id!, data);
        addToast('success', `Certification "${data.title}" updated.`);
      }
      const updated = await adminApi.getCertifications();
      setCertifications(updated);
      await loadOverviewAndTelemetry();
    } catch (err: any) {
      addToast('error', err.message || 'Failed to save certification.');
      throw err;
    }
  };

  const handleDeleteCertification = async (id: string) => {
    try {
      await adminApi.deleteCertification(id);
      addToast('success', 'Certification deleted.');
      setCertifications((prev) => prev.filter((c) => c.id !== id));
      await loadOverviewAndTelemetry();
    } catch (err: any) {
      addToast('error', err.message || 'Failed to delete certification.');
      throw err;
    }
  };

  const handleReorderCertifications = async (orders: { id: string; display_order: number }[]) => {
    try {
      await adminApi.reorderCertifications(orders);
      addToast('success', 'Certification order saved.');
      const updated = await adminApi.getCertifications();
      setCertifications(updated);
    } catch (err: any) {
      addToast('error', err.message || 'Failed to reorder certifications.');
    }
  };

  // ---------------- Social Links Handlers ----------------
  const handleSaveSocialLink = async (data: Partial<SocialLinkItem>, isNew: boolean) => {
    try {
      if (isNew) {
        await adminApi.createSocialLink(data);
        addToast('success', `Link to ${data.platform} added.`);
      } else {
        await adminApi.updateSocialLink(data.id!, data);
        addToast('success', `Link to ${data.platform} updated.`);
      }
      const updated = await adminApi.getSocialLinks();
      setSocialLinks(updated);
    } catch (err: any) {
      addToast('error', err.message || 'Failed to save social link.');
      throw err;
    }
  };

  const handleDeleteSocialLink = async (id: string) => {
    try {
      await adminApi.deleteSocialLink(id);
      addToast('success', 'Social link deleted.');
      setSocialLinks((prev) => prev.filter((l) => l.id !== id));
    } catch (err: any) {
      addToast('error', err.message || 'Failed to delete social link.');
      throw err;
    }
  };

  // ---------------- Settings Handler ----------------
  const handleSaveSettings = async (data: Partial<SiteSettingsData>) => {
    try {
      const res = await adminApi.updateSettings(data);
      setSiteSettings(res);
      addToast('success', 'Site settings saved successfully.');
      await loadOverviewAndTelemetry();
    } catch (err: any) {
      addToast('error', err.message || 'Failed to save settings.');
      throw err;
    }
  };

  // ---------------- Password Change Handler ----------------
  const handleChangePassword = async (currentPass: string, newPass: string) => {
    const res = await adminApi.changePassword(currentPass, newPass);
    addToast('success', 'Admin password changed successfully.');
    return { success: true, message: res.message || 'Password updated.' };
  };

  return (
    <div className="cms-layout-root">
      {/* Toast Notification Container */}
      <ToastContainer toasts={toasts} onDismiss={handleDismissToast} />

      {/* Collapsible SaaS Sidebar */}
      <AdminSidebar
        activeSection={activeSection}
        onSelectSection={handleSelectSection}
        username={username}
        onLogout={handleLogout}
        isLoggingOut={isLoggingOut}
        unreadInquiries={unreadInquiries}
      />

      {/* Main CMS Work Area */}
      <main className="cms-main-content">
        <AdminHeader
          activeSection={activeSection}
          latestDeployment={latestDeployment}
          onDeploy={handleTriggerDeploy}
          isDeploying={isDeploying}
        />

        <div className="cms-section-body">
          {activeSection === 'overview' && (
            <OverviewSection
              stats={overview}
              onNavigate={handleSelectSection}
              onOpenAddProject={() => handleSelectSection('projects')}
            />
          )}

          {activeSection === 'projects' && (
            <ProjectsSection
              projects={projects}
              isLoading={isLoadingSection}
              onSaveProject={handleSaveProject}
              onDeleteProject={handleDeleteProject}
              onReorderProjects={handleReorderProjects}
            />
          )}

          {activeSection === 'profile' && (
            <ProfileSection
              profile={profile}
              isLoading={isLoadingSection}
              onSaveProfile={handleSaveProfile}
            />
          )}

          {activeSection === 'skills' && (
            <SkillsSection
              categories={skills}
              isLoading={isLoadingSection}
              onCreateCategory={handleCreateSkillCategory}
              onCreateSkill={handleCreateSkill}
              onUpdateSkill={handleUpdateSkill}
              onDeleteSkill={handleDeleteSkill}
            />
          )}

          {activeSection === 'experience' && (
            <ExperienceSection
              experiences={experiences}
              isLoading={isLoadingSection}
              onSaveExperience={handleSaveExperience}
              onDeleteExperience={handleDeleteExperience}
              onReorderExperiences={handleReorderExperiences}
            />
          )}

          {activeSection === 'education' && (
            <EducationSection
              educations={educations}
              isLoading={isLoadingSection}
              onSaveEducation={handleSaveEducation}
              onDeleteEducation={handleDeleteEducation}
            />
          )}

          {activeSection === 'certifications' && (
            <CertificationsSection
              certifications={certifications}
              isLoading={isLoadingSection}
              onSaveCertification={handleSaveCertification}
              onDeleteCertification={handleDeleteCertification}
              onReorderCertifications={handleReorderCertifications}
            />
          )}

          {activeSection === 'social' && (
            <SocialLinksSection
              links={socialLinks}
              isLoading={isLoadingSection}
              onSaveLink={handleSaveSocialLink}
              onDeleteLink={handleDeleteSocialLink}
            />
          )}

          {activeSection === 'settings' && (
            <SettingsSection
              settings={siteSettings}
              isLoading={isLoadingSection}
              onSaveSettings={handleSaveSettings}
            />
          )}

          {activeSection === 'security' && (
            <SecuritySection
              stats={stats}
              auditLogs={auditLogs}
              onChangePassword={handleChangePassword}
            />
          )}

          {activeSection === 'inquiries' && (
            <InquiriesSection onToast={addToast} onUnreadCountChange={refreshUnreadCount} />
          )}
        </div>
      </main>
    </div>
  );
};

export default AdminDashboard;
