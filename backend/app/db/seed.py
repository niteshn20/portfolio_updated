import sys
from pathlib import Path

# Add backend directory to path
backend_dir = Path(__file__).resolve().parent.parent.parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

from app.db.session import SessionLocal
from app.core.config import settings
from app.core.security import hash_password
from app.models.portfolio import (
    AdminUser,
    SiteSettings,
    Profile,
    Project,
    Experience,
    Education,
    SkillCategory,
    Skill,
    Certification,
    SocialLink,
)


def seed_database():
    db = SessionLocal()
    try:
        # 1. Seed Admin User
        admin = db.query(AdminUser).filter(AdminUser.username == settings.ADMIN_USERNAME).first()
        if not admin:
            admin = AdminUser(
                username=settings.ADMIN_USERNAME,
                password_hash=hash_password(settings.ADMIN_PASSWORD),
                is_active=True,
            )
            db.add(admin)
            print(f"[Seed] Created admin user: {settings.ADMIN_USERNAME}")
        else:
            print(f"[Seed] Admin user already exists: {settings.ADMIN_USERNAME}")

        # 2. Seed Site Settings
        settings_entry = db.query(SiteSettings).filter(SiteSettings.id == "default").first()
        if not settings_entry:
            settings_entry = SiteSettings(
                id="default",
                hero_headline="Machine Learning & Intelligent Systems Engineer",
                hero_subtitle="Building high-performance predictive systems, Retrieval-Augmented Generation architectures, and embedded edge intelligence with mathematical rigor.",
                cta_primary_text="Explore Projects",
                cta_primary_link="/projects",
                cta_secondary_text="Start Conversation",
                cta_secondary_link="/contact",
                supporting_text="B.Tech in Artificial Intelligence & Data Science with hands-on industrial research in predictive modeling and generative intelligence.",
                availability_status="Available",
                showcase_image="/images/hero/hero-showcase.svg",
                showcase_alt="Interactive telemetry and model architecture visualization",
                stats=[
                    {"number": "96.8%", "label": "Model Prediction Accuracy"},
                    {"number": "6+", "label": "Engineered Production Projects"},
                    {"number": "3", "label": "Industrial Traineeships & Fellowships"},
                    {"number": "1st", "label": "Prize — ZENFOX'25 National Symposium"},
                ],
            )
            db.add(settings_entry)
            print("[Seed] Created site settings")

        # 3. Seed Profile
        profile = db.query(Profile).first()
        if not profile:
            profile = Profile(
                name="Nitesh",
                role="Machine Learning Engineer & Applied AI Developer",
                image_url="/images/about/profile-monochrome.svg",
                alt_text="Nitesh — Machine Learning & Software Engineer",
                headline="Bridging Algorithmic Theory and Production Software Engineering",
                bio_paragraphs=[
                    "I am a passionate software and machine learning engineer focused on designing intelligent, resilient systems. My engineering ethos blends algorithmic rigor with pragmatic full-stack architecture.",
                    "Pursuing my B.Tech in Artificial Intelligence & Data Science, I have developed end-to-end predictive engines, agentic retrieval workflows, and hardware-constrained TinyML architectures across industrial internships and academic research laboratories.",
                    "My technical appointments include Software Engineer Trainee at Venpep Solutions, Research Fellow at IIIT Kottayam's Medical Online Research & Analytics Lab (MORAL), and industrial training at the Siemens Centre of Excellence.",
                ],
                technical_pillars=[
                    {
                        "title": "Machine Learning & Statistical Generalization",
                        "body": "Developing predictive pipelines with gradient boosting, neural architectures, feature attribution, and empirical loss minimization.",
                    },
                    {
                        "title": "Retrieval-Augmented Intelligence & Agentic AI",
                        "body": "Constructing high-recall hybrid retrieval systems, vector store pipelines, semantic embeddings, and LLM reasoning workflows.",
                    },
                    {
                        "title": "Clean Software Architecture & Production Standards",
                        "body": "Authoring strongly typed, test-driven, decoupled systems utilizing modern Python (FastAPI), React 19, TypeScript, and SQL engines.",
                    },
                ],
                interests=[
                    "Retrieval-Augmented Generation (RAG)",
                    "Edge Computing & TinyML",
                    "Mathematical Optimization",
                    "Clean Software Architecture",
                    "Autonomous Agentic Workflows",
                ],
                journey_milestones=[
                    {
                        "year": "2026",
                        "title": "Software Engineer Trainee",
                        "organization": "Venpep Solutions",
                        "description": "Contributed to full-stack modular architectures, component typing, and backend API design.",
                    },
                    {
                        "year": "2025",
                        "title": "Research Internship at MORAL",
                        "organization": "IIIT Kottayam",
                        "description": "Formulated predictive healthcare models and computational loss functions under faculty supervision.",
                    },
                    {
                        "year": "2025",
                        "title": "1st Place Winner",
                        "organization": "ZENFOX'25 Symposium",
                        "description": "Presented original technical paper on novel neural architecture efficiency.",
                    },
                    {
                        "year": "2024",
                        "title": "Industrial Training",
                        "organization": "Siemens Centre of Excellence",
                        "description": "Studied embedded automation, sensor telemetry, and SCADA architectures.",
                    },
                ],
            )
            db.add(profile)
            print("[Seed] Created profile")

        # 4. Seed Projects
        projects_data = [
            {
                "id": "carvalue-ai",
                "title": "CarValue.ai — Used Car Price Predictor",
                "category": "AI / ML",
                "short_description": "High-precision valuation engine predicting secondary automobile market prices using gradient boosting regression and feature analysis.",
                "full_description": "An end-to-end machine learning system trained on extensive vehicle market transactions. Leverages XGBoost and Random Forest algorithms with custom feature engineering on mileage degradation, year deprecation, and brand sentiment.",
                "technologies": ["Python", "XGBoost", "Scikit-Learn", "FastAPI", "React", "Docker"],
                "image_url": "/images/projects/carvalue.svg",
                "alt_text": "CarValue.ai dashboard and regression analysis",
                "github_url": "https://github.com/niteshn20",
                "live_url": "https://github.com/niteshn20",
                "is_featured": True,
                "display_order": 1,
                "highlights": [
                    "96.8% regression accuracy with low mean absolute error",
                    "Sub-40ms inference latency through optimized vector pipelines",
                    "Interactive real-time market value sensitivity analysis",
                ],
            },
            {
                "id": "documind",
                "title": "DocuMind — Agentic RAG Document Assistant",
                "category": "Generative AI",
                "short_description": "Multimodal conversational intelligence system querying unstructured enterprise documents using LangChain and hybrid vector retrieval.",
                "full_description": "Advanced retrieval-augmented generation platform incorporating hybrid dense-sparse semantic retrieval, contextual reranking, and source attribution verification. Ingests complex PDFs and delivers hallucination-resistant answers.",
                "technologies": ["Python", "LangChain", "ChromaDB", "FastAPI", "OpenAI", "React"],
                "image_url": "/images/projects/documind.svg",
                "alt_text": "DocuMind RAG document assistant interface",
                "github_url": "https://github.com/niteshn20",
                "live_url": "https://github.com/niteshn20",
                "is_featured": True,
                "display_order": 2,
                "highlights": [
                    "Contextual chunking pipeline preserving tabular structure",
                    "Exact citation grounding with page-level reference attribution",
                    "Multi-turn conversational memory with session isolation",
                ],
            },
            {
                "id": "tinyml-ids",
                "title": "TinyML Real-Time Intrusion Detection System",
                "category": "Embedded Systems",
                "short_description": "Resource-constrained network intrusion detection running on edge microcontrollers with 8-bit quantized neural weights.",
                "full_description": "Ultra-lightweight edge cybersecurity system designed for microcontrollers with sub-256KB RAM budgets. Employs 8-bit integer post-training quantization to classify malicious network packets at line rate without cloud reliance.",
                "technologies": ["C++", "TensorFlow Lite Micro", "Python", "Edge Impulse", "C"],
                "image_url": "/images/projects/tinyml-ids.svg",
                "alt_text": "TinyML Edge Intrusion Detection System",
                "github_url": "https://github.com/niteshn20",
                "live_url": "https://github.com/niteshn20",
                "is_featured": True,
                "display_order": 3,
                "highlights": [
                    "Fits inside 180KB RAM footprint with zero cloud dependencies",
                    "94.2% binary classification accuracy across standard attack vectors",
                    "Sub-12ms per-packet inference latency on ARM Cortex-M4",
                ],
            },
            {
                "id": "rag-qa",
                "title": "Intelligent Legal Document Analysis Engine",
                "category": "Generative AI",
                "short_description": "Automated clause classification, risk identification, and summarization engine for commercial contract review.",
                "full_description": "Domain-adapted legal language analysis system utilizing transformer attention mechanisms to extract obligations, flag high-risk liability clauses, and generate executive summaries from complex legal agreements.",
                "technologies": ["Python", "Hugging Face", "PyTorch", "FastAPI", "TypeScript"],
                "image_url": "/images/projects/rag-qa.svg",
                "alt_text": "Legal Document Analysis Engine interface",
                "github_url": "https://github.com/niteshn20",
                "live_url": "https://github.com/niteshn20",
                "is_featured": True,
                "display_order": 4,
                "highlights": [
                    "Custom fine-tuned legal NER model with 91.5% F1-score",
                    "Automated risk scoring across indemnification and termination clauses",
                    "Interactive side-by-side clause comparison and audit trail",
                ],
            },
            {
                "id": "startup-survival",
                "title": "VenturePulse — Startup Survival Predictor",
                "category": "AI / ML",
                "short_description": "Predictive investment risk model forecasting early-stage venture viability from funding rounds and industry signals.",
                "full_description": "Statistical modeling framework utilizing ensemble classification algorithms to evaluate startup survival probability over 3-year and 5-year horizons using Crunchbase and funding dataset signals.",
                "technologies": ["Python", "Scikit-Learn", "Pandas", "Streamlit", "XGBoost"],
                "image_url": "/images/projects/startup-survival.svg",
                "alt_text": "VenturePulse startup survival predictor dashboard",
                "github_url": "https://github.com/niteshn20",
                "live_url": "https://github.com/niteshn20",
                "is_featured": True,
                "display_order": 5,
                "highlights": [
                    "Feature attribution analysis using SHAP values",
                    "Balanced handling of heavy class imbalance across failure datasets",
                    "Interactive venture risk assessment calculator",
                ],
            },
            {
                "id": "student-performance",
                "title": "EduInsight — Academic Performance Analytics",
                "category": "Software Development",
                "short_description": "Full-stack educational analytics platform identifying at-risk academic indicators and recommending targeted study interventions.",
                "full_description": "Comprehensive academic tracking application combining statistical performance prediction with an interactive instructor dashboard. Analyzes historical engagement signals to forecast student outcomes.",
                "technologies": ["React", "TypeScript", "Node.js", "Python", "Chart.js"],
                "image_url": "/images/projects/student-performance.svg",
                "alt_text": "EduInsight academic performance analytics dashboard",
                "github_url": "https://github.com/niteshn20",
                "live_url": "https://github.com/niteshn20",
                "is_featured": False,
                "display_order": 6,
                "highlights": [
                    "Early warning indicator flagging at-risk performance drops",
                    "Interactive progress visualization across course cohorts",
                    "Role-based instructor and student dashboard views",
                ],
            },
        ]

        for p_data in projects_data:
            existing = db.query(Project).filter(Project.id == p_data["id"]).first()
            if not existing:
                proj = Project(**p_data)
                db.add(proj)
        print(f"[Seed] Verified/created {len(projects_data)} projects")

        # 5. Seed Experience
        exp_data = [
            {
                "id": "venpep-solutions",
                "role": "Software Engineer Trainee",
                "organization": "Venpep Solutions",
                "location": "Chennai, India",
                "period": "April 2026 — September 2026",
                "description": [
                    "Participated as a Software Engineer Trainee delivering modular, maintainable full-stack software solutions.",
                    "Collaborated with senior software architects on writing clean, type-safe TypeScript code and modular components.",
                    "Contributed to frontend web interfaces and backend API integration following industry software engineering patterns.",
                    "Engaged in standard Agile development sprints, code reviews, and version control best practices.",
                ],
                "technologies": ["TypeScript", "React", "Node.js", "Web Development", "Git", "Clean Architecture"],
                "display_order": 1,
            },
            {
                "id": "iiit-kottayam",
                "role": "Research Internship",
                "organization": "IIIT Kottayam / MORAL (Medical Online Research & Analytics Lab)",
                "location": "Kottayam, Kerala",
                "period": "May 2025 — September 2025",
                "description": [
                    "Conducted structured research in applied machine learning under faculty supervision at MORAL.",
                    "Explored predictive classification algorithms, loss function formulations, and feature representation techniques.",
                    "Analyzed empirical computational datasets to evaluate model generalization and convergence rates.",
                    "Contributed to technical documentation, research experimental pipelines, and quantitative findings.",
                ],
                "technologies": ["Machine Learning", "Python", "Data Analysis", "Applied Research", "Statistical Evaluation"],
                "display_order": 2,
            },
            {
                "id": "siemens-coe",
                "role": "Centre of Excellence Trainee",
                "organization": "Siemens Centre of Excellence",
                "location": "Industrial Automation Wing",
                "period": "December 2024 — January 2025",
                "description": [
                    "Completed hands-on industrial training in modern automation architectures and embedded controllers.",
                    "Studied sensor telemetry integration, industrial communication protocols, and programmable hardware interfacing.",
                    "Acquired practical exposure to SCADA workflows, programmable logic controllers (PLCs), and edge sensor networks.",
                ],
                "technologies": ["Industrial Automation", "PLCs", "Sensors & Actuators", "SCADA", "Embedded Systems"],
                "display_order": 3,
            },
        ]

        for e_data in exp_data:
            existing = db.query(Experience).filter(Experience.id == e_data["id"]).first()
            if not existing:
                db.add(Experience(**e_data))
        print(f"[Seed] Verified/created {len(exp_data)} experience entries")

        # 6. Seed Education
        if not db.query(Education).first():
            edu = Education(
                degree="Bachelor of Technology (B.Tech)",
                field="Artificial Intelligence and Data Science",
                institution="Sri Krishna College of Engineering and Technology (SKCET)",
                period="2023 — 2027",
                grade="First Class with Distinction",
                details=[
                    "Specialized coursework in Deep Learning, Natural Language Processing, Linear Algebra, and Algorithms.",
                    "Active contributor to technical symposiums and academic machine learning research initiatives.",
                    "Consistent academic merit across mathematical foundations, data structures, and statistical computation.",
                ],
                display_order=1,
            )
            db.add(edu)
            print("[Seed] Created education record")

        # 7. Seed Skills
        categories = [
            {
                "id": "programming-languages",
                "title": "Programming Languages",
                "description": "Core languages utilized for software development, performance-critical computational routines, and data transformations.",
                "display_order": 1,
                "skills": [
                    {"name": "Python", "level": "Advanced"},
                    {"name": "C++", "level": "Proficient"},
                    {"name": "TypeScript", "level": "Proficient"},
                    {"name": "JavaScript (ES6+)", "level": "Proficient"},
                    {"name": "SQL", "level": "Proficient"},
                    {"name": "C", "level": "Academic"},
                ],
            },
            {
                "id": "ai-machine-learning",
                "title": "AI and Machine Learning",
                "description": "Mathematical modeling, predictive analytics, and deep learning architectures for structured and unstructured signals.",
                "display_order": 2,
                "skills": [
                    {"name": "PyTorch", "level": "Proficient"},
                    {"name": "Scikit-Learn", "level": "Advanced"},
                    {"name": "TensorFlow", "level": "Intermediate"},
                    {"name": "Pandas & NumPy", "level": "Advanced"},
                    {"name": "OpenCV", "level": "Intermediate"},
                    {"name": "XGBoost & LightGBM", "level": "Advanced"},
                    {"name": "Feature Engineering", "level": "Advanced"},
                ],
            },
            {
                "id": "generative-ai",
                "title": "Generative AI",
                "description": "Architectures for augmented contextual intelligence, semantic search, and large language model orchestration.",
                "display_order": 3,
                "skills": [
                    {"name": "Retrieval-Augmented Generation (RAG)", "level": "Proficient"},
                    {"name": "LangChain", "level": "Proficient"},
                    {"name": "Vector Databases (ChromaDB / FAISS)", "level": "Proficient"},
                    {"name": "Dense & Sparse Embeddings", "level": "Proficient"},
                    {"name": "Prompt Engineering & Few-Shot Learning", "level": "Proficient"},
                    {"name": "Hugging Face Transformers", "level": "Intermediate"},
                ],
            },
            {
                "id": "software-web",
                "title": "Software & Web Development",
                "description": "Clean, scalable full-stack development patterns across decoupled web services and user interfaces.",
                "display_order": 4,
                "skills": [
                    {"name": "React 19 & Next.js", "level": "Proficient"},
                    {"name": "FastAPI", "level": "Advanced"},
                    {"name": "Node.js & Express", "level": "Proficient"},
                    {"name": "PostgreSQL & SQLAlchemy", "level": "Proficient"},
                    {"name": "RESTful API Architecture", "level": "Advanced"},
                    {"name": "Git & Version Control", "level": "Advanced"},
                ],
            },
            {
                "id": "systems-embedded",
                "title": "Embedded Systems & Edge AI",
                "description": "Deploying machine intelligence onto resource-constrained microcontrollers and edge hardware platforms.",
                "display_order": 5,
                "skills": [
                    {"name": "TensorFlow Lite for Microcontrollers", "level": "Proficient"},
                    {"name": "Edge Impulse", "level": "Proficient"},
                    {"name": "Industrial Automation (Siemens SCADA)", "level": "Intermediate"},
                    {"name": "Embedded Hardware Interfacing", "level": "Proficient"},
                    {"name": "Model Quantization & Pruning", "level": "Proficient"},
                ],
            },
        ]

        for cat_data in categories:
            cat = db.query(SkillCategory).filter(SkillCategory.id == cat_data["id"]).first()
            if not cat:
                cat = SkillCategory(
                    id=cat_data["id"],
                    title=cat_data["title"],
                    description=cat_data["description"],
                    display_order=cat_data["display_order"],
                )
                db.add(cat)
                db.flush()

                for idx, sk in enumerate(cat_data["skills"], 1):
                    db.add(
                        Skill(
                            category_id=cat.id,
                            name=sk["name"],
                            level=sk.get("level"),
                            display_order=idx,
                        )
                    )
        print(f"[Seed] Verified/created {len(categories)} skill categories and skills")

        # 8. Seed Certifications
        certs = [
            {
                "id": "nptel-python-ds",
                "title": "Python for Data Science",
                "issuer": "NPTEL (National Programme on Technology Enhanced Learning)",
                "date": "Certified",
                "type": "Certification",
                "description": "Rigorous evaluation covering algorithmic data manipulation, NumPy arrays, Pandas DataFrames, and statistical data science computation.",
                "display_order": 1,
            },
            {
                "id": "nptel-intro-ml",
                "title": "Introduction to Machine Learning",
                "issuer": "NPTEL (IIT Kharagpur / Madras)",
                "date": "Certified",
                "type": "Certification",
                "description": "Comprehensive study of supervised learning, decision boundaries, neural representations, dimensionality reduction, and Bayesian methods.",
                "display_order": 2,
            },
            {
                "id": "zenfox-25-winner",
                "title": "ZENFOX'25 Paper Presentation — Winner",
                "issuer": "ZENFOX National Level Technical Symposium",
                "date": "2025",
                "type": "Award",
                "description": "Awarded 1st Place for presenting original technical research on innovative machine learning architectures and implementation feasibility.",
                "display_order": 3,
            },
            {
                "id": "kct-yugam-25",
                "title": "KCT Yugam'25 Paper Presentation — Third Place",
                "issuer": "Kumaraguru College of Technology (KCT Yugam)",
                "date": "2025",
                "type": "Competition",
                "description": "Recognized with 3rd Place among regional and national competitors for research paper presentation in advanced applied technology.",
                "display_order": 4,
            },
            {
                "id": "linguaskill-business-english",
                "title": "Linguaskill Business English",
                "issuer": "Cambridge Assessment English",
                "date": "Certified",
                "type": "Certification",
                "description": "Certified proficiency in international business communication, technical writing, listening comprehension, and professional discourse.",
                "display_order": 5,
            },
        ]

        for c_data in certs:
            existing = db.query(Certification).filter(Certification.id == c_data["id"]).first()
            if not existing:
                db.add(Certification(**c_data))
        print(f"[Seed] Verified/created {len(certs)} certifications")

        # 9. Seed Social Links
        socials = [
            {"platform": "GitHub", "url": "https://github.com/niteshn20", "icon_name": "github", "label": "github.com/niteshn20", "display_order": 1},
            {"platform": "LinkedIn", "url": "https://www.linkedin.com/in/nnitesh/", "icon_name": "linkedin", "label": "linkedin.com/in/nnitesh", "display_order": 2},
            {"platform": "Direct Email", "url": "mailto:niteshn1235@gmail.com", "icon_name": "mail", "label": "niteshn1235@gmail.com", "display_order": 3},
        ]

        for s_data in socials:
            existing = db.query(SocialLink).filter(SocialLink.platform == s_data["platform"]).first()
            if not existing:
                db.add(SocialLink(**s_data))
        print(f"[Seed] Verified/created {len(socials)} social links")

        db.commit()
        print("\n[SUCCESS] PostgreSQL Database Seeded Successfully!")
    except Exception as e:
        db.rollback()
        print(f"[ERROR] Database seeding failed: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
