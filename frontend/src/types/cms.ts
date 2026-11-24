export interface OverviewStats {
  total_projects: number;
  published_projects: number;
  draft_projects: number;
  total_skills: number;
  total_experiences: number;
  total_certifications: number;
  last_content_version: number;
  latest_update: string | null;
  latest_audit_logs: AuditLogEntry[];
  latest_deployment: DeploymentJob | null;
}

export interface ProjectItem {
  id: string;
  title: string;
  category: string;
  short_description: string;
  full_description: string;
  technologies: string[];
  image_url: string;
  alt_text: string;
  github_url: string;
  live_url?: string | null;
  is_featured: boolean;
  is_published: boolean;
  display_order: number;
  highlights: string[];
  updated_at: string;
}

export interface ProfileData {
  id: string;
  name: string;
  role: string;
  image_url: string;
  alt_text: string;
  headline: string;
  bio_paragraphs: string[];
  technical_pillars: { title: string; body: string }[];
  interests: string[];
  journey_milestones: { year: string; title: string; organization: string; description: string }[];
  updated_at: string;
}

export interface SkillItem {
  id: string;
  category_id: string;
  name: string;
  level?: string | null;
  display_order: number;
}

export interface CategoryWithSkills {
  id: string;
  title: string;
  description: string;
  display_order: number;
  skills: SkillItem[];
}

export interface ExperienceItem {
  id: string;
  role: string;
  organization: string;
  location: string;
  period: string;
  description: string[];
  technologies: string[];
  display_order: number;
  is_published: boolean;
  updated_at: string;
}

export interface EducationItem {
  id: string;
  degree: string;
  field: string;
  institution: string;
  period: string;
  grade?: string | null;
  details: string[];
  display_order: number;
  is_published: boolean;
}

export interface CertificationItem {
  id: string;
  title: string;
  issuer: string;
  date: string;
  type: string;
  description: string;
  display_order: number;
  is_published: boolean;
}

export interface SocialLinkItem {
  id: string;
  platform: string;
  url: string;
  icon_name: string;
  label: string;
  display_order: number;
}

export interface SiteSettingsData {
  id: string;
  hero_headline: string;
  hero_subtitle: string;
  cta_primary_text: string;
  cta_primary_link: string;
  cta_secondary_text: string;
  cta_secondary_link: string;
  supporting_text: string;
  availability_status: string;
  showcase_image?: string;
  showcase_alt?: string;
  stats: { number: string; label: string }[];
  updated_at: string;
}

export interface DeploymentJob {
  id: string;
  content_version: number;
  status: 'PENDING' | 'SNAPSHOT_SAVED' | 'TRIGGERED' | 'IN_PROGRESS' | 'SUCCESS' | 'FAILED' | 'STALE';
  trigger_source: string;
  cloudflare_build_id?: string | null;
  error_message?: string | null;
  retry_count: number;
  created_at: string;
  started_at?: string | null;
  completed_at?: string | null;
}

export interface AuditLogEntry {
  id: string;
  admin_username: string;
  resource_type: string;
  resource_id: string;
  action: string;
  change_metadata: Record<string, any>;
  created_at: string;
}

export type CMSSection =
  | 'overview'
  | 'profile'
  | 'projects'
  | 'skills'
  | 'experience'
  | 'education'
  | 'certifications'
  | 'social'
  | 'settings'
  | 'security'
  | 'inquiries';

export interface InquiryItem {
  id: string;
  name: string;
  email: string;
  subject: string;
  message: string;
  is_read: boolean;
  email_status: 'PENDING' | 'SENT' | 'FAILED' | string;
  email_error?: string | null;
  idempotency_key?: string | null;
  created_at: string;
  updated_at: string;
}

export interface InquiryStats {
  total: number;
  unread: number;
  read: number;
  failed_email: number;
}

export interface InquiryListResponse {
  items: InquiryItem[];
  total: number;
  page: number;
  per_page: number;
  unread_count: number;
}
