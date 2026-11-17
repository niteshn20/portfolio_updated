import { NavigationItem, SocialLink } from '../types';

export const navItems: NavigationItem[] = [
  { id: 'home', label: 'Home', path: '/' },
  { id: 'about', label: 'About', path: '/about' },
  { id: 'projects', label: 'Projects', path: '/projects' },
  { id: 'experience', label: 'Experience', path: '/experience' },
  { id: 'skills', label: 'Skills', path: '/skills' },
  { id: 'certifications', label: 'Certifications', path: '/certifications' },
  { id: 'contact', label: 'Contact', path: '/contact' },
];

export const sharedSocialLinks: SocialLink[] = [
  { platform: 'GitHub', url: 'https://github.com', iconName: 'github', label: 'GitHub Profile' },
  { platform: 'LinkedIn', url: 'https://linkedin.com', iconName: 'linkedin', label: 'LinkedIn Profile' },
  { platform: 'Email', url: 'mailto:contact@nitesh.dev', iconName: 'mail', label: 'Direct Email' },
];
