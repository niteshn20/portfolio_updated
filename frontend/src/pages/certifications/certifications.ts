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
  certifications: [],
};
