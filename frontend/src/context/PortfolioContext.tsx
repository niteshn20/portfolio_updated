import React, { createContext, useContext, useState } from 'react';
import bundledData from '../data/portfolio-content.json';
import {
  PortfolioContent,
  SiteSettingsContent,
  ProfileContent,
  EducationContent,
  SkillCategoryContent,
  SocialLinkContent,
} from '../types/portfolio';
import { Project, Experience, Certification } from '../types';
import { BASE_URL } from '../api/client';

export type SyncStatus = 'bundled' | 'syncing' | 'synced' | 'fallback';

interface PortfolioContextType {
  content: PortfolioContent;
  syncStatus: SyncStatus;
  refreshContent: () => Promise<void>;
}

const defaultContent: PortfolioContent = bundledData as unknown as PortfolioContent;

const PortfolioContext = createContext<PortfolioContextType>({
  content: defaultContent,
  syncStatus: 'bundled',
  refreshContent: async () => {},
});

export const PortfolioProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [content, setContent] = useState<PortfolioContent>(defaultContent);
  const [syncStatus, setSyncStatus] = useState<SyncStatus>('bundled');

  // Opt-in manual refresh helper (used strictly for Admin preview or dev testing; never invoked on public mount)
  const refreshContent = async () => {
    try {
      setSyncStatus('syncing');
      const controller = new AbortController();
      const timeoutId = setTimeout(() => controller.abort(), 6000);

      const res = await fetch(`${BASE_URL}/api/portfolio/content`, {
        signal: controller.signal,
        headers: { Accept: 'application/json' },
      });
      clearTimeout(timeoutId);

      if (res.ok) {
        const freshData = await res.json();
        if (freshData && freshData.projects && freshData.profile) {
          setContent(freshData);
          setSyncStatus('synced');
          return;
        }
      }
      setSyncStatus('fallback');
    } catch {
      setSyncStatus('fallback');
    }
  };

  return (
    <PortfolioContext.Provider value={{ content, syncStatus, refreshContent }}>
      {children}
    </PortfolioContext.Provider>
  );
};

export const usePortfolioContent = () => useContext(PortfolioContext);

export const useProjects = (): Project[] => {
  const { content } = useContext(PortfolioContext);
  return content.projects || [];
};

export const useProfile = (): ProfileContent => {
  const { content } = useContext(PortfolioContext);
  return content.profile;
};

export const useSiteSettings = (): SiteSettingsContent => {
  const { content } = useContext(PortfolioContext);
  return content.siteSettings;
};

export const useExperiences = (): Experience[] => {
  const { content } = useContext(PortfolioContext);
  return content.experiences || [];
};

export const useEducations = (): EducationContent[] => {
  const { content } = useContext(PortfolioContext);
  return content.educations || [];
};

export const useSkillCategories = (): SkillCategoryContent[] => {
  const { content } = useContext(PortfolioContext);
  return content.skillCategories || [];
};

export const useCertifications = (): Certification[] => {
  const { content } = useContext(PortfolioContext);
  return content.certifications || [];
};

export const useSocialLinks = (): SocialLinkContent[] => {
  const { content } = useContext(PortfolioContext);
  return content.socialLinks || [];
};
