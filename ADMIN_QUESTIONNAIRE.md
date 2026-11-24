# Developer Portfolio CMS — Admin Data Questionnaire & Specification

This document details all the fields, settings, content items, and questions that an administrator or portfolio owner must provide to fully configure the portfolio. It is divided into logical sections matching the backend database schema (`SQLAlchemy`/`PostgreSQL`), the FastAPI validation layer (`Pydantic`), and the React CMS Admin Dashboard.

---

## Table of Contents

1. [Initial System & Infrastructure Setup](#1-initial-system--infrastructure-setup)
2. [Site Settings & Homepage Hero](#2-site-settings--homepage-hero)
3. [Personal Profile & About Section](#3-personal-profile--about-section)
4. [Projects Portfolio](#4-projects-portfolio)
5. [Work Experience & Traineeships](#5-work-experience--traineeships)
6. [Education & Academic Milestones](#6-education--academic-milestones)
7. [Certifications, Awards & Honors](#7-certifications-awards--honors)
8. [Technical Skills & Domain Categories](#8-technical-skills--domain-categories)
9. [Social & Communication Channels](#9-social--communication-channels)
10. [Contact Page Information](#10-contact-page-information)
11. [Account Security & Credentials](#11-account-security--credentials)
12. [Content Preparation Checklist (Copy-Paste Ready)](#12-content-preparation-checklist-copy-paste-ready)

---

## 1. Initial System & Infrastructure Setup

These environment variables are required on the server side (`backend/.env`) and frontend (`frontend/.env`) for the CMS and automated deployment to function.

| Field Name | Type | Constraints / Default | Description |
| :--- | :--- | :--- | :--- |
| `ADMIN_USERNAME` | String | Default: `nitesh` | The primary administrator login username. |
| `ADMIN_PASSWORD` | String | Min 8 characters | The administrator password (hashed with Argon2id). |
| `SESSION_SECRET` | String | Min 32 characters | Cryptographic secret for signing session HMAC-SHA256 tokens. |
| `DATABASE_URL` | String | PostgreSQL URI | Connection string (e.g., `postgresql://user:pass@host:5432/dbname`). |
| `CLOUDFLARE_DEPLOY_HOOK_URL` | URL | Optional / Recommended | Webhook URL to trigger Cloudflare Pages rebuild upon deployment. |
| `R2_ACCOUNT_ID` | String | Required for production media | Cloudflare R2 Account ID. |
| `R2_ACCESS_KEY_ID` | String | Required for production media | Cloudflare R2 S3-compatible Access Key. |
| `R2_SECRET_ACCESS_KEY`| String | Required for production media | Cloudflare R2 S3-compatible Secret Key. |
| `R2_BUCKET_NAME` | String | Required for production media | Name of the Cloudflare R2 storage bucket. |
| `R2_PUBLIC_URL` | URL | Optional | Public CDN URL serving uploaded project and profile assets. |
| `VITE_ADMIN_PATH` | Path | Default: `/admin` | Frontend URL route path to the admin dashboard. |
| `VITE_API_BASE_URL` | URL | Empty in dev, URL in prod | Backend API endpoint URL. |

---

## 2. Site Settings & Homepage Hero

Managed via: **Admin Dashboard → Settings**  
Database Model: `SiteSettings`  
Target File: `frontend/src/pages/home/home.ts`

### Questions to Fill:

1. **Professional Availability Status** *(Required)*
   - **Options:** `Available`, `Unavailable`, `Open to Work`, `Open to Opportunities`, `Freelancing`, `Currently Working`
   - **Description:** Sets the status badge and pulsating indicator dot at the top of the homepage hero.
2. **Hero Main Headline** *(Required — max 255 chars)*
   - *Example:* `"Machine Learning & Intelligent Systems Engineer"`
   - **Description:** The primary title displayed in large typography on the hero section.
3. **Hero Subtitle** *(Required — multiline text)*
   - *Example:* `"Building high-performance predictive systems, Retrieval-Augmented Generation architectures, and embedded edge intelligence with mathematical rigor."`
   - **Description:** 1–2 sentences explaining your core value proposition and technical focus.
4. **Hero Supporting Text** *(Required — single line text)*
   - *Example:* `"B.Tech in Artificial Intelligence & Data Science with hands-on industrial research in predictive modeling and generative intelligence."`
   - **Description:** Concise sentence highlighting current status, education, or specialized appointment.
5. **Primary Call-To-Action (CTA)** *(Required)*
   - **Label:** e.g., `"Explore Projects"` (max 100 chars)
   - **Destination Link:** e.g., `"/projects"` (max 255 chars)
6. **Secondary Call-To-Action (CTA)** *(Required)*
   - **Label:** e.g., `"Start Conversation"` (max 100 chars)
   - **Destination Link:** e.g., `"/contact"` (max 255 chars)
7. **Hero Metric Statistics** *(List of metrics, recommended 3–4 items)*
   - Each item requires:
     - **Metric Number / Value:** e.g., `"96.8%"`, `"6+"`, `"3"`, `"1st"`
     - **Metric Label:** e.g., `"Model Prediction Accuracy"`, `"Engineered Production Projects"`, `"Industrial Traineeships & Fellowships"`, `"Prize — ZENFOX'25 National Symposium"`
8. **Showcase Visual Asset**
   - **Showcase Image Path / URL:** e.g., `"/images/hero/hero-showcase.svg"`
   - **Image Alt Text:** e.g., `"Interactive telemetry and model architecture visualization"`

---

## 3. Personal Profile & About Section

Managed via: **Admin Dashboard → Profile**  
Database Model: `Profile`  
Target File: `frontend/src/pages/about/about.ts`

### Questions to Fill:

1. **Full Name** *(Required — max 100 chars)*
   - *Example:* `"Nitesh"`
2. **Professional Role / Headline** *(Required — max 100 chars)*
   - *Example:* `"Machine Learning Engineer & Applied AI Developer"`
3. **Page Sub-Headline** *(Required — max 255 chars)*
   - *Example:* `"Bridging Algorithmic Theory and Production Software Engineering"`
4. **Monochrome Portrait Image Asset**
   - **Image URL or File Upload:** Upload via Cloudflare R2 or asset path (e.g., `"/images/about/profile-monochrome.svg"`)
   - **Alt Text:** e.g., `"Nitesh — Machine Learning & Software Engineer"`
5. **Bio Paragraphs** *(List of narrative paragraphs)*
   - Paragraph 1: Core engineering ethos and primary focus areas.
   - Paragraph 2: Educational background, research experiences, and technical scope.
   - Paragraph 3: Industry appointments, laboratory traineeships, and practical achievements.
6. **Technical Pillars** *(List of core capability cards, typically 3 items)*
   - For each pillar:
     - **Pillar Title:** e.g., `"Machine Learning & Statistical Generalization"`
     - **Pillar Body Description:** Comprehensive breakdown of methodologies, algorithms, and loss optimization applied.
7. **Research & Engineering Interests** *(List of tags)*
   - *Examples:* `"Retrieval-Augmented Generation (RAG)"`, `"Edge Computing & TinyML"`, `"Mathematical Optimization"`, `"Clean Software Architecture"`, `"Autonomous Agentic Workflows"`
8. **Journey Milestones** *(Chronological career & education milestones)*
   - For each milestone:
     - **Year:** e.g., `"2026"`
     - **Title:** e.g., `"Software Engineer Trainee"`
     - **Organization:** e.g., `"Venpep Solutions"`
     - **Description:** Summary of key responsibilities and technical deliverables.

---

## 4. Projects Portfolio

Managed via: **Admin Dashboard → Projects**  
Database Model: `Project`  
Target File: `frontend/src/pages/projects/projects.ts`

### For each Project entry, the Admin must provide:

1. **Unique Slug / ID** *(Required — 2 to 100 chars)*
   - Format: Lowercase letters, numbers, and hyphens only (`^[a-z0-9-]+$`).
   - *Example:* `"carvalue-ai"`, `"documind"`, `"tinyml-ids"`
2. **Project Title** *(Required — 2 to 255 chars)*
   - *Example:* `"CarValue.ai — Used Car Price Predictor"`
3. **Category** *(Required — 2 to 100 chars)*
   - Choose from existing categories (`"AI / ML"`, `"Generative AI"`, `"Software Development"`, `"Embedded Systems"`) or enter a custom category name.
4. **Short Description** *(Required — min 5 chars)*
   - Concise 1–2 sentence summary displayed on homepage cards and project grids.
5. **Full Technical Description** *(Required — min 5 chars)*
   - In-depth architectural explanation: problem statement, dataset, model design, inference benchmarks, and deployment setup.
6. **Technologies & Frameworks** *(List of tags)*
   - *Example:* `["Python", "XGBoost", "Scikit-Learn", "FastAPI", "React", "Docker"]`
7. **Key Engineering Highlights** *(List of bullet points)*
   - *Example:*
     - `"96.8% regression accuracy with low mean absolute error"`
     - `"Sub-40ms inference latency through optimized vector pipelines"`
     - `"Interactive real-time market value sensitivity analysis"`
8. **Visual Asset / Project Image** *(Required)*
   - Upload file to Cloudflare R2 (SVG, WebP, PNG) or specify public image path (e.g., `"/images/projects/carvalue.svg"`).
9. **Image Alt Text** *(Recommended)*
   - Descriptive text for accessibility and SEO.
10. **GitHub Repository URL** *(Optional/Recommended)*
    - *Example:* `"https://github.com/niteshn20/project-repo"`
11. **Live Demo / Paper URL** *(Optional)*
    - Deployed web application or published research paper link.
12. **Featured on Homepage Flag (`is_featured`)** *(Boolean)*
    - > [!IMPORTANT]
    - > **Hard Rule:** A maximum of **5 projects** can be marked as `is_featured` at any time. If 5 are already featured, the CMS prevents checking this box until one is unfeatured.
13. **Publication Status (`is_published`)** *(Boolean)*
    - `true` for public visibility, `false` to keep in draft/hidden state.
14. **Display Order** *(Integer)*
    - Determines ordering sequence in lists and grids (can be reordered with up/down arrows).

---

## 5. Work Experience & Traineeships

Managed via: **Admin Dashboard → Experience**  
Database Model: `Experience`  
Target File: `frontend/src/pages/experience/experience.ts`

### For each Experience entry:

1. **Unique Slug / ID** *(Required — 2 to 100 chars, regex `^[a-z0-9-]+$`)*
   - *Example:* `"venpep-solutions"`, `"iiit-kottayam"`, `"siemens-coe"`
2. **Role Title** *(Required — 2 to 255 chars)*
   - *Example:* `"Software Engineer Trainee"`, `"Research Fellow"`
3. **Organization / Company** *(Required — 2 to 255 chars)*
   - *Example:* `"Venpep Solutions"`, `"IIIT Kottayam / MORAL"`
4. **Location** *(Optional/Recommended — max 255 chars)*
   - *Example:* `"Chennai, India"`, `"Kottayam, Kerala"`
5. **Period of Employment** *(Required — 2 to 100 chars)*
   - *Example:* `"April 2026 — September 2026"`, `"2025 — Present"`
6. **Achievement & Responsibility Bullets** *(List of strings)*
   - List of concrete engineering deliverables, architectural decisions, and measured impacts.
7. **Technologies Utilized** *(List of tags)*
   - *Example:* `["TypeScript", "React", "Node.js", "Clean Architecture", "Git"]`
8. **Publication Status (`is_published`)** *(Boolean)*
   - Set to `true` (Visible) or `false` (Hidden).
9. **Display Order** *(Integer, reorderable)*

---

## 6. Education & Academic Milestones

Managed via: **Admin Dashboard → Education**  
Database Model: `Education`

### For each Education entry:

1. **Degree** *(Required — 2 to 255 chars)*
   - *Example:* `"Bachelor of Technology (B.Tech)"`
2. **Field of Study** *(Required — 2 to 255 chars)*
   - *Example:* `"Artificial Intelligence and Data Science"`
3. **Institution / University** *(Required — 2 to 255 chars)*
   - *Example:* `"Sri Krishna College of Engineering and Technology (SKCET)"`
4. **Period** *(Required — 2 to 100 chars)*
   - *Example:* `"2023 — 2027"`
5. **Grade / GPA / Honors** *(Optional — max 50 chars)*
   - *Example:* `"First Class with Distinction"` or `"CGPA 8.7 / 10"`
6. **Key Coursework & Honors Highlights** *(List of strings)*
   - *Example:*
     - `"Specialized coursework in Deep Learning, Natural Language Processing, Linear Algebra, and Algorithms."`
     - `"Active contributor to technical symposiums and academic machine learning research initiatives."`
7. **Publication Status (`is_published`)** *(Boolean)*
8. **Display Order** *(Integer)*

---

## 7. Certifications, Awards & Honors

Managed via: **Admin Dashboard → Certifications**  
Database Model: `Certification`  
Target File: `frontend/src/pages/certifications/certifications.ts`

### For each Certification or Award:

1. **Unique Slug / ID** *(Required — 2 to 100 chars, regex `^[a-z0-9-]+$`)*
   - *Example:* `"zenfox-25-winner"`, `"nptel-python-ds"`
2. **Title / Distinction** *(Required — 2 to 255 chars)*
   - *Example:* `"ZENFOX'25 Paper Presentation — Winner"`
3. **Issuing Body / Institution** *(Required — 2 to 255 chars)*
   - *Example:* `"ZENFOX National Level Technical Symposium"`
4. **Date / Year** *(Required — 2 to 100 chars)*
   - *Example:* `"2025"` or `"Certified"`
5. **Credential Type** *(Dropdown select)*
   - Options:
     - `Award` (Symposium or hackathon win)
     - `Certification` (Accredited industry certificate)
     - `Fellowship` (Academic / research fellowship)
     - `Honor` (Merit citation)
     - `Competition`
6. **Description / Summary** *(Text)*
   - Context on paper topic, evaluation metrics, competitive tier, or verified syllabus.
7. **Publication Status (`is_published`)** *(Boolean)*
8. **Display Order** *(Integer, reorderable)*

---

## 8. Technical Skills & Domain Categories

Managed via: **Admin Dashboard → Skills**  
Database Models: `SkillCategory` & `Skill`  
Target File: `frontend/src/pages/skills/skills.ts`

### Step A: Skill Categories

1. **Category Slug / ID** *(Required — 2 to 100 chars, regex `^[a-z0-9-]+$`)*
   - *Examples:* `"programming-languages"`, `"ai-machine-learning"`, `"generative-ai"`, `"software-web"`, `"systems-embedded"`
2. **Category Title** *(Required — 2 to 255 chars)*
   - *Examples:* `"Programming Languages"`, `"AI and Machine Learning"`, `"Generative AI"`
3. **Category Description** *(Text)*
   - Brief explanation of the domain capability (e.g., *"Core languages utilized for software development, performance-critical computational routines..."*).
4. **Display Order** *(Integer)*

### Step B: Individual Skills (Nested under a Category)

1. **Skill Name** *(Required — 1 to 100 chars)*
   - *Examples:* `"Python"`, `"PyTorch"`, `"FastAPI"`, `"TypeScript"`, `"LangChain"`, `"ChromaDB"`
2. **Proficiency Level** *(Optional / Recommended — max 50 chars)*
   - *Examples:* `"Advanced"`, `"Proficient"`, `"Intermediate"`, `"Academic"`
3. **Display Order** *(Integer)*

---

## 9. Social & Communication Channels

Managed via: **Admin Dashboard → Social Links**  
Database Model: `SocialLink`

### For each Social Link:

1. **Platform Name** *(Required — 1 to 100 chars)*
   - *Examples:* `"GitHub"`, `"LinkedIn"`, `"Direct Email"`, `"Twitter / X"`
2. **Destination URL** *(Required — 3 to 255 chars)*
   - *Examples:* `"https://github.com/niteshn20"`, `"https://www.linkedin.com/in/nnitesh/"`, `"mailto:niteshn1235@gmail.com"`
3. **Icon Identifier** *(Dropdown select)*
   - Options: `Github`, `Linkedin`, `Mail`, `Twitter`, `Globe`
4. **Display Handle / Label** *(Optional — max 255 chars)*
   - *Examples:* `"github.com/niteshn20"`, `"linkedin.com/in/nnitesh"`, `"niteshn1235@gmail.com"`
5. **Display Order** *(Integer)*

---

## 10. Contact Page Information

Managed via: `frontend/src/pages/contact/contact.ts` & CMS Social Links

1. **Contact Heading** *(e.g., `"Let's Build Something Exceptional Together"`)*
2. **Contact Subtitle** *(e.g., `"Whether you have an inquiry regarding engineering roles, research collaborations..."`)*
3. **Invitation Text** *(e.g., `"Available for full-time engineering appointments, research initiatives, and ambitious technical projects."`)*
4. **Direct Primary Email Address** *(e.g., `"contact@nitesh.dev"` or `"niteshn1235@gmail.com"`)*
5. **Location / Relocation Availability** *(e.g., `"India & Open to Remote Globally"`)*

---

## 11. Account Security & Credentials

Managed via: **Admin Dashboard → Security**  
Database Model: `AdminUser`

1. **Current Admin Password** *(Required for authentication)*
2. **New Admin Password** *(Required — 8 to 128 characters)*
3. **Confirm New Password** *(Must match New Password)*
   - Verified on server and hashed with **Argon2id** (memory: 64MB, iterations: 3, parallelism: 4).

---

## 12. Content Preparation Checklist (Copy-Paste Ready)

Use this quick-fill checklist to collect all text before entering it into the CMS:

```markdown
### 1. SITE & HERO
- [ ] Availability Status (Available / Open to Work / etc.): 
- [ ] Hero Headline: 
- [ ] Hero Subtitle: 
- [ ] Supporting Text: 
- [ ] CTA 1 Text: 
- [ ] CTA 1 Link: 
- [ ] CTA 2 Text: 
- [ ] CTA 2 Link: 
- [ ] Metric 1: Value = [        ], Label = [                       ]
- [ ] Metric 2: Value = [        ], Label = [                       ]
- [ ] Metric 3: Value = [        ], Label = [                       ]
- [ ] Metric 4: Value = [        ], Label = [                       ]

### 2. ABOUT & PROFILE
- [ ] Full Name: 
- [ ] Professional Role: 
- [ ] Headline: 
- [ ] Bio Paragraph 1: 
- [ ] Bio Paragraph 2: 
- [ ] Bio Paragraph 3: 
- [ ] Pillar 1: Title = [                       ], Description = [          ]
- [ ] Pillar 2: Title = [                       ], Description = [          ]
- [ ] Pillar 3: Title = [                       ], Description = [          ]
- [ ] Research Interests (comma-separated): 
- [ ] Portrait Image File: 

### 3. FOR EACH PROJECT (Max 5 Featured)
- [ ] Project Slug (e.g. my-project): 
- [ ] Title: 
- [ ] Category: 
- [ ] Short Summary: 
- [ ] Full Technical Writeup: 
- [ ] Technologies (comma-separated): 
- [ ] Key Highlight 1: 
- [ ] Key Highlight 2: 
- [ ] Key Highlight 3: 
- [ ] GitHub URL: 
- [ ] Live Demo URL: 
- [ ] Featured on Homepage (Yes/No): 
- [ ] Project Image File: 

### 4. FOR EACH WORK EXPERIENCE
- [ ] Experience Slug: 
- [ ] Role Title: 
- [ ] Company / Organization: 
- [ ] Location: 
- [ ] Period (e.g. 2025 - Present): 
- [ ] Achievement Bullet 1: 
- [ ] Achievement Bullet 2: 
- [ ] Achievement Bullet 3: 
- [ ] Technologies Used: 

### 5. FOR EACH EDUCATION RECORD
- [ ] Degree: 
- [ ] Field of Study: 
- [ ] Institution: 
- [ ] Period (e.g. 2023 - 2027): 
- [ ] Grade / GPA / Distinction: 
- [ ] Highlights & Key Coursework: 

### 6. FOR EACH CERTIFICATION / AWARD
- [ ] Slug: 
- [ ] Title / Award: 
- [ ] Issuing Organization: 
- [ ] Date / Year: 
- [ ] Type (Award / Certification / Fellowship / Honor): 
- [ ] Summary / Description: 

### 7. SKILL CATEGORIES & SKILLS
- [ ] Category Title: 
  - [ ] Skill: [ Name ], Level: [ Advanced / Proficient / Intermediate ]
  - [ ] Skill: [ Name ], Level: [ Advanced / Proficient / Intermediate ]

### 8. SOCIAL LINKS
- [ ] Platform (GitHub / LinkedIn / Mail / X): 
  - URL: 
  - Handle Label: 
```
