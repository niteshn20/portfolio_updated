import { SkillCategory } from '../../types';

export interface SkillsData {
  header: {
    tag: string;
    title: string;
    subtitle: string;
  };
  introDescription: string;
  categories: SkillCategory[];
}

export const skillsData: SkillsData = {
  header: {
    tag: "TECHNICAL CAPABILITIES",
    title: "Skills & Technical Repertoire",
    subtitle: "A typography-driven overview of programming languages, machine learning frameworks, generative AI pipelines, and embedded engineering tools.",
  },
  introDescription: "Focused on depth in algorithmic problem-solving and breadth across scalable production architectures.",
  categories: [],
};
