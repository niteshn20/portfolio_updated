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
  categories: [
    {
      id: "programming-languages",
      title: "Programming Languages",
      description: "Core languages utilized for software development, performance-critical computational routines, and data transformations.",
      skills: [
        { name: "Python", level: "Advanced" },
        { name: "C++", level: "Proficient" },
        { name: "TypeScript", level: "Proficient" },
        { name: "JavaScript (ES6+)", level: "Proficient" },
        { name: "SQL", level: "Proficient" },
        { name: "C", level: "Academic" },
      ],
    },
    {
      id: "ai-machine-learning",
      title: "AI and Machine Learning",
      description: "Mathematical modeling, predictive analytics, and deep learning architectures for structured and unstructured signals.",
      skills: [
        { name: "PyTorch", level: "Proficient" },
        { name: "Scikit-Learn", level: "Advanced" },
        { name: "TensorFlow", level: "Intermediate" },
        { name: "Pandas & NumPy", level: "Advanced" },
        { name: "OpenCV", level: "Intermediate" },
        { name: "XGBoost & LightGBM", level: "Advanced" },
        { name: "Feature Engineering", level: "Advanced" },
      ],
    },
    {
      id: "generative-ai",
      title: "Generative AI",
      description: "Architectures for augmented contextual intelligence, semantic search, and large language model orchestration.",
      skills: [
        { name: "Retrieval-Augmented Generation (RAG)", level: "Proficient" },
        { name: "LangChain", level: "Proficient" },
        { name: "Vector Databases (ChromaDB / FAISS)", level: "Proficient" },
        { name: "Dense & Sparse Embeddings", level: "Proficient" },
        { name: "Prompt Engineering & Few-Shot Learning", level: "Proficient" },
        { name: "Hugging Face Transformers", level: "Intermediate" },
      ],
    },
    {
      id: "frameworks-libraries",
      title: "Frameworks and Libraries",
      description: "Modern web application stacks, reactive client libraries, and high-throughput asynchronous API backends.",
      skills: [
        { name: "React.js", level: "Advanced" },
        { name: "FastAPI", level: "Proficient" },
        { name: "Node.js & Express", level: "Intermediate" },
        { name: "Vite", level: "Proficient" },
        { name: "Flask", level: "Proficient" },
        { name: "Framer Motion", level: "Proficient" },
        { name: "CSS3 / Modern CSS", level: "Advanced" },
      ],
    },
    {
      id: "developer-tools",
      title: "Developer Tools",
      description: "Tooling and environments ensuring deterministic compilation, reproducible builds, and efficient version control.",
      skills: [
        { name: "Git & GitHub", level: "Advanced" },
        { name: "Docker & Containerization", level: "Intermediate" },
        { name: "Linux / POSIX Shell", level: "Proficient" },
        { name: "VS Code & Neovim", level: "Advanced" },
        { name: "Postman & API Testing", level: "Proficient" },
        { name: "Jupyter Notebooks", level: "Advanced" },
      ],
    },
    {
      id: "embedded-systems",
      title: "Embedded Systems",
      description: "Constrained hardware platforms, real-time sensor loops, and quantized neural inference on microcontrollers.",
      skills: [
        { name: "TinyML (TensorFlow Lite for Microcontrollers)", level: "Intermediate" },
        { name: "ESP32 & Arduino Hardware", level: "Proficient" },
        { name: "Edge Impulse Platform", level: "Intermediate" },
        { name: "CAN Bus & Serial Protocols", level: "Intermediate" },
        { name: "Sensor Telemetry & GPIO", level: "Proficient" },
      ],
    },
  ],
};
