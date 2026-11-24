import { Project, ProjectCategory } from '../../types';

export interface ProjectsData {
  header: {
    tag: string;
    title: string;
    subtitle: string;
  };
  categories: ProjectCategory[];
  projects: Project[];
}

export const projectsData: ProjectsData = {
  header: {
    tag: "PORTFOLIO OF WORK",
    title: "Engineered Projects & Systems",
    subtitle: "A curated collection of machine learning algorithms, retrieval-augmented intelligence, and high-performance software systems.",
  },
  categories: [
    "All",
    "AI / ML",
    "Generative AI",
    "Software Development",
    "Embedded Systems",
  ],
  projects: [],
};
