import { Project, Experience, Certification } from './index';

export interface SiteSettingsContent {
  heroHeadline: string;
  heroSubtitle: string;
  ctaPrimaryText: string;
  ctaPrimaryLink: string;
  ctaSecondaryText: string;
  ctaSecondaryLink: string;
  supportingText: string;
  availabilityStatus: string;
  showcaseImage?: string;
  showcaseAlt?: string;
  stats: { number: string; label: string }[];
}

export interface ProfileContent {
  name: string;
  role: string;
  imageUrl: string;
  altText: string;
  headline: string;
  bioParagraphs: string[];
  technicalPillars: { title: string; body: string }[];
  interests: string[];
  journeyMilestones: { year: string; title: string; organization: string; description: string }[];
}

export interface EducationContent {
  id: string;
  degree: string;
  field: string;
  institution: string;
  period: string;
  grade?: string;
  details: string[];
}

export interface SkillCategoryContent {
  id: string;
  title: string;
  description: string;
  skills: { name: string; level?: string }[];
}

export interface SocialLinkContent {
  platform: string;
  url: string;
  iconName: string;
  label: string;
}

export interface PortfolioContent {
  siteSettings: SiteSettingsContent;
  profile: ProfileContent;
  projects: Project[];
  experiences: Experience[];
  educations: EducationContent[];
  skillCategories: SkillCategoryContent[];
  certifications: Certification[];
  socialLinks: SocialLinkContent[];
}
