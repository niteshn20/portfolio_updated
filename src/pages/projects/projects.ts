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
  projects: [
    {
      id: "carvalue-ai",
      title: "CarValue.ai — Used Car Price Predictor",
      category: "AI / ML",
      shortDescription: "High-precision valuation engine predicting secondary automobile market prices using gradient boosting regression and feature analysis.",
      fullDescription: "An end-to-end machine learning system trained on extensive vehicle market transactions. Leverages XGBoost and Random Forest algorithms with custom feature engineering on mileage degradation, year deprecation, and brand sentiment.",
      technologies: ["Python", "XGBoost", "Scikit-Learn", "FastAPI", "React", "Docker"],
      image: "/images/projects/carvalue.svg",
      altText: "CarValue.ai Used Car Price Predictor dashboard and regression analysis",
      githubUrl: "https://github.com",
      liveUrl: "https://github.com",
      featured: true,
      highlights: [
        "96.8% regression accuracy with low mean absolute error",
        "FastAPI microservice delivering sub-50ms inference",
        "Interactive parameter adjustment for prospective buyers",
      ],
    },
    {
      id: "rag-document-qa",
      title: "RAG Document Q&A",
      category: "Generative AI",
      shortDescription: "Enterprise retrieval-augmented generation engine capable of parsing, indexing, and contextual synthesis across unstructured multi-page documents.",
      fullDescription: "A production RAG pipeline orchestrating dense vector embeddings, hybrid semantic retrieval, and contextual reranking to deliver grounded, hallucination-resistant syntheses from legal, financial, and technical manuals.",
      technologies: ["LangChain", "Python", "ChromaDB", "FastAPI", "Vector Embeddings", "React"],
      image: "/images/projects/rag-qa.svg",
      altText: "RAG Document Q&A search query interface with citation grounding",
      githubUrl: "https://github.com",
      liveUrl: "https://github.com",
      featured: true,
      highlights: [
        "Cosine similarity metric > 0.92 across document partitions",
        "Chunking strategies optimized for dense financial tables",
        "Source document page citation highlighting",
      ],
    },
    {
      id: "startup-survival-prediction",
      title: "Startup Survival Prediction",
      category: "AI / ML",
      shortDescription: "Predictive classification system forecasting entrepreneurial venture longevity based on funding trajectories and operational metrics.",
      fullDescription: "Machine learning classification model assessing business viability metrics across thousands of historical startup records. Implements ensemble methods, SMOTE for imbalanced classes, and SHAP explainability values.",
      technologies: ["Python", "Pandas", "Scikit-Learn", "Random Forest", "SHAP", "Matplotlib"],
      image: "/images/projects/startup-survival.svg",
      altText: "Startup Survival Prediction viability metrics and risk trajectory",
      githubUrl: "https://github.com",
      liveUrl: "https://github.com",
      featured: false,
      highlights: [
        "Identified top 5 survival indicators for early-stage ventures",
        "Feature contribution analysis via SHAP values",
        "Comprehensive model comparison against baseline logistics",
      ],
    },
    {
      id: "documind-ai",
      title: "DocuMind AI",
      category: "Generative AI",
      shortDescription: "Document intelligence platform automating semantic entity extraction, summarization, and key risk clause synthesis.",
      fullDescription: "Combines multimodal document parsers with language models to extract complex tables, metadata, and contractual obligations into structured schemas.",
      technologies: ["Python", "Transformers", "FastAPI", "React", "TypeScript", "Tailored Prompts"],
      image: "/images/projects/documind.svg",
      altText: "DocuMind AI layout parsing and extracted contractual insights",
      githubUrl: "https://github.com",
      liveUrl: "https://github.com",
      featured: false,
      highlights: [
        "Automated extraction of multi-table structures into JSON",
        "Contextual summary generation with customizable depth",
        "Zero-shot clause compliance verification",
      ],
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
      highlights: [
        "18.4 KB SRAM footprint for strict MCU deployment",
        "12ms edge inference without network roundtrips",
        "99.1% anomaly detection accuracy on CAN bus test vectors",
      ],
    },
    {
      id: "student-performance-prediction",
      title: "Student Performance Prediction",
      category: "AI / ML",
      shortDescription: "Academic analytics engine identifying early educational risk indicators to facilitate timely academic interventions.",
      fullDescription: "Leverages demographic, socio-economic, and historical academic data to predict exam trajectories. Incorporates correlation analysis and decision tree ensembles to assist institutional advisors.",
      technologies: ["Python", "Scikit-Learn", "Seaborn", "Statsmodels", "Streamlit"],
      image: "/images/projects/student-performance.svg",
      altText: "Student Performance Prediction academic analytics and distribution graphs",
      githubUrl: "https://github.com",
      liveUrl: "https://github.com",
      featured: false,
      highlights: [
        "Early-term warning trigger with 93.6% precision",
        "Multi-variable correlation analysis across study habits",
        "Interactive advisor dashboard for targeted student support",
      ],
    },
  ],
};
