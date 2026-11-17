import { Project, Experience } from '../../types';

export interface HomeHeroData {
  headline: string;
  subtitle: string;
  ctaText: string;
  ctaLink: string;
  secondaryCtaText: string;
  secondaryCtaLink: string;
  supportingText: string;
  showcaseImage: string;
  showcaseAlt: string;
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
    showcaseImage: "/images/hero/hero-showcase.svg",
    showcaseAlt: "Nitesh developer portfolio engineering and system architecture showcase",
  },
  featuredProjectsHeading: {
    tag: "FEATURED WORK",
    title: "Engineered for Performance & Scale",
    subtitle: "Selected machine learning models, distributed pipelines, and intelligent software applications.",
    viewAllText: "View All Projects",
    viewAllLink: "/projects",
  },
  featuredProjects: [
    {
      id: "carvalue-ai",
      title: "CarValue.ai — Used Car Price Predictor",
      category: "AI / ML",
      shortDescription: "High-precision valuation engine predicting automobile secondary market prices using gradient boosting regression and feature analysis.",
      fullDescription: "An end-to-end machine learning system trained on extensive vehicle market transactions. Leverages XGBoost and Random Forest algorithms with custom feature engineering on mileage degradation, year deprecation, and brand sentiment.",
      technologies: ["Python", "XGBoost", "Scikit-Learn", "FastAPI", "React", "Docker"],
      image: "/images/projects/carvalue.svg",
      altText: "CarValue.ai Used Car Price Predictor dashboard and regression analysis",
      githubUrl: "https://github.com",
      liveUrl: "https://github.com",
      featured: true,
      highlights: ["96.8% model confidence", "Sub-50ms inference latency", "Comprehensive feature importance matrix"],
    },
    {
      id: "rag-document-qa",
      title: "RAG Document Q&A Engine",
      category: "Generative AI",
      shortDescription: "Enterprise retrieval-augmented generation engine capable of parsing, indexing, and contextual synthesis across unstructured multi-page documents.",
      fullDescription: "A production RAG pipeline orchestrating dense vector embeddings, hybrid semantic retrieval, and contextual reranking to deliver grounded, hallucination-resistant syntheses from legal, financial, and technical manuals.",
      technologies: ["LangChain", "Python", "ChromaDB", "FastAPI", "Vector Embeddings", "React"],
      image: "/images/projects/rag-qa.svg",
      altText: "RAG Document Q&A search query interface with citation grounding",
      githubUrl: "https://github.com",
      liveUrl: "https://github.com",
      featured: true,
      highlights: ["Cosine similarity > 0.92", "Multi-document synthesis", "Zero hallucination citation engine"],
    },
    {
      id: "tinyml-ids",
      title: "TinyML Intrusion Detection System",
      category: "Embedded Systems",
      shortDescription: "Ultra-compact anomaly detection neural network deployed on constrained microcontrollers for automotive and IoT edge security.",
      fullDescription: "Quantized neural network architecture fitted into 18.4 KB SRAM. Sniffs CAN bus packets and network flows in real time to intercept unauthorized packet spoofing and denial-of-service attempts without cloud dependency.",
      technologies: ["TinyML", "C++", "TensorFlow Lite", "ESP32", "Edge Impulse", "CAN Bus"],
      image: "/images/projects/tinyml-ids.svg",
      altText: "TinyML Intrusion Detection System edge telemetry console",
      githubUrl: "https://github.com",
      liveUrl: "https://github.com",
      featured: true,
      highlights: ["18.4 KB SRAM footprint", "12ms edge inference", "Autonomous offline protection"],
    },
  ],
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
