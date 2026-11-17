import { Certification } from '../../types';

export interface CertificationsData {
  header: {
    tag: string;
    title: string;
    subtitle: string;
  };
  certifications: Certification[];
}

export const certificationsData: CertificationsData = {
  header: {
    tag: "HONORS & CREDENTIALS",
    title: "Certifications & Research Awards",
    subtitle: "Formal credentials earned from government-accredited academic initiatives, technical symposiums, and language proficiencies.",
  },
  certifications: [
    {
      id: "nptel-python-ds",
      title: "Python for Data Science",
      issuer: "NPTEL (National Programme on Technology Enhanced Learning)",
      date: "Certified",
      type: "Certification",
      description: "Rigorous evaluation covering algorithmic data manipulation, NumPy arrays, Pandas DataFrames, and statistical data science computation.",
    },
    {
      id: "nptel-intro-ml",
      title: "Introduction to Machine Learning",
      issuer: "NPTEL (IIT Kharagpur / Madras)",
      date: "Certified",
      type: "Certification",
      description: "Comprehensive study of supervised learning, decision boundaries, neural representations, dimensionality reduction, and Bayesian methods.",
    },
    {
      id: "zenfox-25-winner",
      title: "ZENFOX'25 Paper Presentation — Winner",
      issuer: "ZENFOX National Level Technical Symposium",
      date: "2025",
      type: "Award",
      description: "Awarded 1st Place for presenting original technical research on innovative machine learning architectures and implementation feasibility.",
    },
    {
      id: "kct-yugam-25",
      title: "KCT Yugam'25 Paper Presentation — Third Place",
      issuer: "Kumaraguru College of Technology (KCT Yugam)",
      date: "2025",
      type: "Competition",
      description: "Recognized with 3rd Place among regional and national competitors for research paper presentation in advanced applied technology.",
    },
    {
      id: "linguaskill-business-english",
      title: "Linguaskill Business English",
      issuer: "Cambridge Assessment English",
      date: "Certified",
      type: "Certification",
      description: "Certified proficiency in international business communication, technical writing, listening comprehension, and professional discourse.",
    },
  ],
};
