import { ContactInfo } from '../../types';

export interface ContactPageData {
  header: {
    tag: string;
    title: string;
    subtitle: string;
  };
  contactInfo: ContactInfo;
}

export const contactData: ContactPageData = {
  header: {
    tag: "START A CONVERSATION",
    title: "Let's Build Something Exceptional Together",
    subtitle: "Whether you have an inquiry regarding engineering roles, research collaborations, or software consultation, feel free to reach out.",
  },
  contactInfo: {
    heading: "Get in Touch",
    subtitle: "I am actively exploring challenging roles in Software Engineering, Machine Learning, and Applied AI.",
    invitationText: "Available for full-time engineering appointments, research initiatives, and ambitious technical projects.",
    email: "contact@nitesh.dev",
    location: "India & Open to Remote Globally",
    socials: [
      {
        platform: "GitHub",
        url: "https://github.com/niteshn20",
        iconName: "github",
        label: "github.com/niteshn20",
      },
      {
        platform: "LinkedIn",
        url: "https://www.linkedin.com/in/nnitesh/",
        iconName: "linkedin",
        label: "linkedin.com/in/nnitesh",
      },
      {
        platform: "Direct Email",
        url: "mailto:niteshn1235@gmail.com",
        iconName: "mail",
        label: "niteshn1235@gmail.com",
      },
    ],
    formPlaceholders: {
      name: "Your Name",
      email: "your.email@organization.com",
      subject: "Project or Opportunity Subject",
      message: "Tell me about your project, timeline, or engineering opportunity...",
      submitButton: "Send Message",
    },
  },
};
