export interface NavigationItem {
  id: string;
  label: string;
  path: string;
}

export type IconType = 'github' | 'linkedin' | 'mail' | 'external-link' | 'award' | 'briefcase' | 'code' | 'cpu' | 'terminal';

export interface SocialLink {
  platform: string;
  url: string;
  iconName: IconType;
  label?: string;
}

export type DefaultProjectCategory = 
  | 'All' 
  | 'AI / ML' 
  | 'Generative AI' 
  | 'Software Development' 
  | 'Embedded Systems';

export type ProjectCategory = DefaultProjectCategory | (string & {});

export interface Project {
  id: string;
  title: string;
  category: ProjectCategory;
  shortDescription: string;
  fullDescription: string;
  technologies: string[];
  image: string;
  altText: string;
  githubUrl: string;
  liveUrl?: string;
  featured: boolean;
  highlights: string[];
}

export interface Experience {
  id: string;
  role: string;
  organization: string;
  location: string;
  period: string;
  description: string[];
  technologies: string[];
}

export interface SkillItem {
  name: string;
  level?: string;
}

export interface SkillCategory {
  id: string;
  title: string;
  description: string;
  skills: SkillItem[];
}

export interface Certification {
  id: string;
  title: string;
  issuer: string;
  date: string;
  type: 'Certification' | 'Award' | 'Competition';
  credentialId?: string;
  credentialUrl?: string;
  image?: string;
  description?: string;
}

export interface ContactInfo {
  heading: string;
  subtitle: string;
  invitationText: string;
  email: string;
  location: string;
  socials: SocialLink[];
  formPlaceholders: {
    name: string;
    email: string;
    subject: string;
    message: string;
    submitButton: string;
  };
}

export interface ButtonProps {
  children: React.ReactNode;
  variant?: 'primary' | 'secondary' | 'mint' | 'outline';
  to?: string;
  href?: string;
  onClick?: (e: React.MouseEvent<HTMLButtonElement>) => void;
  className?: string;
  ariaLabel?: string;
  icon?: React.ReactNode;
  external?: boolean;
  type?: 'button' | 'submit' | 'reset';
  disabled?: boolean;
}

export interface SectionHeadingProps {
  tag?: string;
  title: string;
  subtitle?: string;
  centered?: boolean;
  className?: string;
}
