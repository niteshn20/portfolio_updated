import { Experience } from '../../types';

export interface ExperienceData {
  header: {
    tag: string;
    title: string;
    subtitle: string;
  };
  introNote: string;
  timeline: Experience[];
}

export const experienceData: ExperienceData = {
  header: {
    tag: "CAREER TIMELINE",
    title: "Verified Professional Experience",
    subtitle: "A chronology of industry engineering internships, academic research fellowships, and industrial training.",
  },
  introNote: "Every entry reflects verified technical appointments, formal internships, and research institutions.",
  timeline: [],
};
