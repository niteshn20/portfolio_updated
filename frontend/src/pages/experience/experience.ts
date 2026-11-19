import { Experience } from '../../types';

export interface ExperienceData {
  header: {
    tag: string;
    title: string;
    subtitle: string;
  };
  introNote: string;
  timeline: Experience[];
}

export const experienceData: ExperienceData = {
  header: {
    tag: "CAREER TIMELINE",
    title: "Verified Professional Experience",
    subtitle: "A chronology of industry engineering internships, academic research fellowships, and industrial training.",
  },
  introNote: "Every entry reflects verified technical appointments, formal internships, and research institutions.",
  timeline: [
    {
      id: "venpep-solutions",
      role: "Software Engineer Trainee",
      organization: "Venpep Solutions",
      location: "Chennai, India",
      period: "April 2026 — September 2026",
      description: [
        "Participated as a Software Engineer Trainee delivering modular, maintainable full-stack software solutions.",
        "Collaborated with senior software architects on writing clean, type-safe TypeScript code and modular components.",
        "Contributed to frontend web interfaces and backend API integration following industry software engineering patterns.",
        "Engaged in standard Agile development sprints, code reviews, and version control best practices.",
      ],
      technologies: ["TypeScript", "React", "Node.js", "Web Development", "Git", "Clean Architecture"],
    },
    {
      id: "iiit-kottayam",
      role: "Research Internship",
      organization: "IIIT Kottayam / MORAL (Medical Online Research & Analytics Lab)",
      location: "Kottayam, Kerala",
      period: "May 2025 — September 2025",
      description: [
        "Conducted structured research in applied machine learning under faculty supervision at MORAL.",
        "Explored predictive classification algorithms, loss function formulations, and feature representation techniques.",
        "Analyzed empirical computational datasets to evaluate model generalization and convergence rates.",
        "Contributed to technical documentation, research experimental pipelines, and quantitative findings.",
      ],
      technologies: ["Machine Learning", "Python", "Data Analysis", "Applied Research", "Statistical Evaluation"],
    },
    {
      id: "siemens-coe",
      role: "Centre of Excellence Trainee",
      organization: "Siemens Centre of Excellence",
      location: "Industrial Automation Wing",
      period: "December 2024 — January 2025",
      description: [
        "Completed hands-on industrial training in modern automation architectures and embedded controllers.",
        "Studied sensor telemetry integration, industrial communication protocols, and programmable hardware interfacing.",
        "Acquired practical exposure to SCADA workflows, programmable logic controllers (PLCs), and edge sensor networks.",
      ],
      technologies: ["Industrial Automation", "PLCs", "Sensors & Actuators", "SCADA", "Embedded Systems"],
    },
    {
      id: "southern-railway",
      role: "In-Plant Trainee",
      organization: "Southern Railway S&T (Signal & Telecommunication) Workshop",
      location: "Podanur, Coimbatore",
      period: "June 2024 — July 2024",
      description: [
        "Underwent extensive in-plant technical training at one of India's premier railway engineering workshops.",
        "Studied critical signal interlocking systems, optical communication backbones, and fail-safe safety relays.",
        "Gained practical understanding of safety-critical telecommunication protocols and hardware reliability engineering.",
      ],
      technologies: ["Signal Engineering", "Telecommunication Systems", "Fail-Safe Infrastructure", "Hardware Reliability"],
    },
  ],
};
