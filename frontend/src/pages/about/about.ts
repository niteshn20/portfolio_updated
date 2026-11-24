export interface EducationItem {
  degree: string;
  field: string;
  institution: string;
  period: string;
  grade?: string;
  details: string[];
}

export interface JourneyMilestone {
  year: string;
  title: string;
  organization: string;
  description: string;
}

export interface AboutData {
  header: {
    tag: string;
    title: string;
    subtitle: string;
  };
  profile: {
    name: string;
    role: string;
    image: string;
    altText: string;
    headline: string;
    bioParagraphs: string[];
  };
  educationSection: {
    tag: string;
    title: string;
    items: EducationItem[];
  };
  technicalBackground: {
    tag: string;
    title: string;
    description: string;
    pillars: {
      title: string;
      body: string;
    }[];
  };
  interests: {
    tag: string;
    title: string;
    list: string[];
  };
  journey: {
    tag: string;
    title: string;
    milestones: JourneyMilestone[];
  };
}

export const aboutData: AboutData = {
  header: {
    tag: "ABOUT NITESH",
    title: "Engineering Solutions with Intentional Craftsmanship",
    subtitle: "A deeper look into my technical philosophy, formal education, research contributions, and career path.",
  },
  profile: {
    name: "Nitesh",
    role: "Software Engineer & AI/ML Practitioner",
    image: "/images/about/profile-monochrome.svg",
    altText: "Monochrome editorial portrait of Nitesh",
    headline: "Transforming theoretical machine learning and system engineering into real-world production software.",
    bioParagraphs: [
      "I am an engineer focused on the intersection of modern software systems and artificial intelligence. My philosophy revolves around simplicity, computational efficiency, and maintainable software architecture.",
      "Throughout my academic and professional journey, I have prioritized hands-on research and practical engineering. Whether analyzing data distributions for regression models, optimizing edge inference algorithms for low-power microcontrollers, or architecting responsive frontend interfaces, I aim for precision in every line of code.",
      "I believe that the most impactful technology is that which solves tangible problems seamlessly, reliably, and with minimal operational overhead.",
    ],
  },
  educationSection: {
    tag: "EDUCATION & FOUNDATIONS",
    title: "Academic Background",
    items: [],
  },
  technicalBackground: {
    tag: "ENGINEERING PHILOSOPHY",
    title: "Technical Background & Approach",
    description: "My engineering approach is built on three core tenets: type safety, end-to-end observability, and sustainable code architecture.",
    pillars: [],
  },
  interests: {
    tag: "FOCUS AREAS",
    title: "Professional & Research Interests",
    list: [],
  },
  journey: {
    tag: "CAREER TIMELINE",
    title: "Personal Journey & Growth",
    milestones: [],
  },
};
