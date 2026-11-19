import { Project, Experience } from '../../types';
import { projectsData } from '../projects/projects';

export interface HomeHeroData {
  headline: string;
  subtitle: string;
  ctaText: string;
  ctaLink: string;
  secondaryCtaText: string;
  secondaryCtaLink: string;
  supportingText: string;
  showcaseImage?: string;
  showcaseAlt?: string;
}

export interface ExpertiseItem {
  id: string;
  tag: string;
  title: string;
  description: string;
  technologies: string[];
}

export interface HomeData {
  hero: HomeHeroData;
  featuredProjectsHeading: {
    tag: string;
    title: string;
    subtitle: string;
    viewAllText: string;
    viewAllLink: string;
  };
  featuredProjects: Project[];
  aboutIntro: {
    tag: string;
    title: string;
    paragraph1: string;
    paragraph2: string;
    readMoreText: string;
    readMoreLink: string;
    stats: {
      number: string;
      label: string;
    }[];
  };
  expertiseSection: {
    tag: string;
    title: string;
    subtitle: string;
    items: ExpertiseItem[];
  };
  experiencePreviewHeading: {
    tag: string;
    title: string;
    subtitle: string;
    viewAllText: string;
    viewAllLink: string;
  };
  experiencePreview: Experience[];
  ctaBanner: {
    title: string;
    subtitle: string;
    primaryButtonText: string;
    primaryButtonLink: string;
    secondaryButtonText: string;
    secondaryButtonLink: string;
  };
}

export const homeData: HomeData = {
  hero: {
    headline: "Engineering ideas into real-world solutions.",
    subtitle: "Software Engineering | Artificial Intelligence | Machine Learning",
    ctaText: "Explore My Work",
    ctaLink: "/projects",
    secondaryCtaText: "Get in Touch",
    secondaryCtaLink: "/contact",
    supportingText: "Building practical software solutions through engineering and technology.",
  },
  featuredProjectsHeading: {
    tag: "FEATURED WORK",
    title: "Engineered for Performance & Scale",
    subtitle: "Selected machine learning models, distributed pipelines, and intelligent software applications.",
    viewAllText: "Explore All Projects",
    viewAllLink: "/projects",
  },
  featuredProjects: projectsData.projects.filter((p) => p.featured).slice(0, 5),
  aboutIntro: {
    tag: "ABOUT NITESH",
    title: "Driven by curiosity, grounded in engineering rigor.",
    paragraph1: "I specialize in bridging the gap between cutting-edge Artificial Intelligence and robust, maintainable software engineering. From architecting scalable full-stack applications to quantizing models for microcontrollers, my focus remains constant: delivering software that creates measurable impact.",
    paragraph2: "With verified research experience at IIIT Kottayam (MORAL) and rigorous software trainee engineering at Venpep Solutions, I bring both academic precision and practical craftsmanship to every codebase.",
    readMoreText: "Learn More About My Journey",
    readMoreLink: "/about",
    stats: [
      { number: "06+", label: "Production & Research Projects" },
      { number: "04", label: "Specialized Engineering Domains" },
      { number: "100%", label: "Commitment to Clean Architecture" },
    ],
  },
  expertiseSection: {
    tag: "TECHNICAL EXPERTISE",
    title: "Core Engineering Disciplines",
    subtitle: "A balanced synthesis of foundational computer science, machine intelligence, and edge architectures.",
    items: [
      {
        id: "se",
        tag: "01 / ARCHITECTURE",
        title: "Software Engineering & Systems",
        description: "Designing deterministic, type-safe, and modular web platforms. Emphasizing clean separation of concerns, testability, and resilient API contracts.",
        technologies: ["TypeScript", "React", "Node.js", "FastAPI", "SQL", "Docker"],
      },
      {
        id: "aiml",
        tag: "02 / INTELLIGENCE",
        title: "Artificial Intelligence & ML",
        description: "Developing supervised, unsupervised, and deep learning architectures. From predictive regression to complex classification and model quantization.",
        technologies: ["PyTorch", "Scikit-Learn", "TensorFlow", "Pandas", "Feature Engineering"],
      },
      {
        id: "genai",
        tag: "03 / SYNTHESIS",
        title: "Generative AI & RAG",
        description: "Orchestrating retrieval-augmented generation pipelines, vector similarity indexes, prompt engineering, and contextual grounded synthesis.",
        technologies: ["LangChain", "Vector Databases", "Embeddings", "LLM Orchestration"],
      },
      {
        id: "edge",
        tag: "04 / HARDWARE",
        title: "Edge AI & Embedded Systems",
        description: "Deploying intelligent inference on memory-constrained microcontrollers. Real-time telemetry, low latency execution, and hardware interfacing.",
        technologies: ["TinyML", "C++", "ESP32", "CAN Bus", "Edge Impulse"],
      },
    ],
  },
  experiencePreviewHeading: {
    tag: "EXPERIENCE",
    title: "Professional Milestones",
    subtitle: "Verified career experience spanning industry engineering, research institutions, and technical workshops.",
    viewAllText: "View Full Timeline",
    viewAllLink: "/experience",
  },
  experiencePreview: [
    {
      id: "venpep",
      role: "Software Engineer Trainee",
      organization: "Venpep Solutions",
      location: "On-site / Hybrid",
      period: "April 2026 — September 2026",
      description: [
        "Contributing to enterprise software engineering solutions with focus on modular web applications.",
        "Developing robust application logic, writing maintainable TypeScript code, and collaborating with cross-functional teams.",
      ],
      technologies: ["Software Engineering", "Web Development", "TypeScript", "Clean Architecture"],
    },
    {
      id: "iiit-kottayam",
      role: "Research Internship",
      organization: "IIIT Kottayam / MORAL",
      location: "Kottayam, Kerala",
      period: "May 2025 — September 2025",
      description: [
        "Conducted in-depth academic research in applied machine learning algorithms and computational methodologies.",
        "Analyzed empirical datasets and evaluated model convergence behaviors under varying hyperparameters.",
      ],
      technologies: ["Machine Learning", "Research Methodology", "Data Analytics", "Python"],
    },
  ],
  ctaBanner: {
    title: "Ready to collaborate on something extraordinary?",
    subtitle: "Whether you have an ambitious AI project, need a resilient software solution, or wish to connect — my inbox is open.",
    primaryButtonText: "Start a Conversation",
    primaryButtonLink: "/contact",
    secondaryButtonText: "Explore All Projects",
    secondaryButtonLink: "/projects",
  },
};
