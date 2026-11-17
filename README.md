# NITESH — Premium Developer Portfolio

A responsive, multi-page personal developer portfolio built with React, TypeScript, and Vite. Inspired by the minimalist visual language of the Wix homepage.

## 🌟 Key Features

- **Wix Homepage Inspiration**: Large centered typography, generous whitespace, pure `#FFFFFF` background, subtle mint-green gradient accents (`#E9FFF2` to `#B7EFD0`), and rounded black pill CTAs.
- **Strict Colocation Architecture**: Every page (`home`, `about`, `projects`, `experience`, `skills`, `certifications`, `contact`) isolates its component (`.tsx`) and data file (`.ts`) within its own directory.
- **Zero Hardcoded Content**: All editable copy, headings, metrics, project descriptions, image paths, and navigation items are declared in strongly typed TypeScript data files.
- **100% Type-Safe**: Centralized interfaces in `src/types/index.ts` with TypeScript strict mode enabled across `tsconfig.json` and `tsconfig.app.json`.
- **Fluid & Accessible**: Fully responsive layouts across desktop, tablet, and mobile with animated mobile drawer navigation, `ScrollToTop` router synchronization, and `prefers-reduced-motion` compliance.

---

## 🚀 Getting Started

### Prerequisites

- Node.js (v18+)
- npm or pnpm

### Installation

```bash
npm install
```

### Development Server

```bash
npm run dev
```

### Production Build & Type Checking

```bash
npm run build
```

---

## 📁 Colocated Project Structure

```text
nitesh-portfolio/
│
├── public/
│   ├── images/
│   │   ├── hero/
│   │   ├── about/
│   │   ├── projects/
│   │   └── backgrounds/
│   ├── animations/
│   │   └── hero-animation.gif
│   └── favicon.svg
│
├── src/
│   ├── components/
│   │   ├── Navbar.tsx
│   │   ├── Footer.tsx
│   │   ├── Button.tsx
│   │   ├── ProjectCard.tsx
│   │   ├── SectionHeading.tsx
│   │   └── ScrollToTop.tsx
│   │
│   ├── pages/
│   │   ├── home/ (home.tsx, home.ts)
│   │   ├── about/ (about.tsx, about.ts)
│   │   ├── projects/ (projects.tsx, projects.ts)
│   │   ├── experience/ (experience.tsx, experience.ts)
│   │   ├── skills/ (skills.tsx, skills.ts)
│   │   ├── certifications/ (certifications.tsx, certifications.ts)
│   │   └── contact/ (contact.tsx, contact.ts)
│   │
│   ├── styles/
│   │   ├── global.css
│   │   ├── variables.css
│   │   ├── navbar.css
│   │   ├── components.css
│   │   ├── animations.css
│   │   ├── home.css
│   │   ├── about.css
│   │   ├── projects.css
│   │   ├── experience.css
│   │   ├── skills.css
│   │   └── contact.css
│   │
│   ├── types/
│   │   └── index.ts
│   │
│   ├── App.tsx
│   └── main.tsx
│
├── tsconfig.json
├── tsconfig.app.json
├── package.json
└── vite.config.ts
```

---

## 🛠 Tech Stack

- **Framework**: React 19 + TypeScript
- **Bundler**: Vite
- **Routing**: React Router DOM (v7)
- **Animation**: Framer Motion
- **Icons**: Lucide React
- **Styles**: Pure Modular CSS3
"# portfolio_updated" 
