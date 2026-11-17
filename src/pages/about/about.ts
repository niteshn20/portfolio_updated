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
    items: [
      {
        degree: "Bachelor of Technology",
        field: "Computer Science & Engineering",
        institution: "Engineering University / Technical Institute",
        period: "2022 — 2026",
        details: [
          "Core coursework: Data Structures, Algorithms, Operating Systems, Database Management Systems, Machine Learning, Computer Networks, and Distributed Computing.",
          "Active researcher and participant in technical symposiums, research paper presentations, and machine learning workshops.",
        ],
      },
    ],
  },
  technicalBackground: {
    tag: "ENGINEERING PHILOSOPHY",
    title: "Technical Background & Approach",
    description: "My engineering approach is built on three core tenets: type safety, end-to-end observability, and sustainable code architecture.",
    pillars: [
      {
        title: "Deterministic & Type-Safe Architecture",
        body: "I leverage strict TypeScript and strongly typed interfaces across the entire stack. Eliminating runtime surprises through compiler-checked correctness yields robust, long-term maintainability.",
      },
      {
        title: "Grounded Machine Learning",
        body: "Rather than treating machine learning models as black boxes, I focus on empirical feature analysis, proper data leakage prevention, cross-validation rigor, and verifiable retrieval pipelines.",
      },
      {
        title: "Resource-Conscious Deployment",
        body: "From TinyML running on 18 KB microcontrollers to microservices deployed on cloud containers, I prioritize minimal latency, low memory footprint, and high execution speed.",
      },
    ],
  },
  interests: {
    tag: "FOCUS AREAS",
    title: "Professional & Research Interests",
    list: [
      "Artificial Intelligence & Applied Machine Learning",
      "Retrieval-Augmented Generation (RAG) & Vector Search",
      "TinyML & Constrained Edge Computing",
      "Modular Full-Stack Application Architecture",
      "System Performance & Algorithmic Optimization",
      "Scientific & Empirical Research Methodologies",
    ],
  },
  journey: {
    tag: "CAREER TIMELINE",
    title: "Personal Journey & Growth",
    milestones: [
      {
        year: "2026",
        title: "Software Engineer Trainee",
        organization: "Venpep Solutions",
        description: "Engaged in professional software engineering, modern development workflows, and high-quality web platform delivery.",
      },
      {
        year: "2025",
        title: "Research Internship",
        organization: "IIIT Kottayam / MORAL",
        description: "Investigated applied machine learning models, statistical evaluation methods, and experimental research documentation.",
      },
      {
        year: "2024 — 2025",
        title: "Siemens Centre of Excellence Training",
        organization: "Siemens CoE",
        description: "Advanced training in automation systems, industrial communication protocols, and embedded paradigms.",
      },
      {
        year: "2024",
        title: "Industrial Workshop & Training",
        organization: "Southern Railway S&T Workshop",
        description: "Gained operational insights into critical signal processing, communications infrastructure, and safety-critical engineering systems.",
      },
    ],
  },
};
