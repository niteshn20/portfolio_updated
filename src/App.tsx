import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { Navbar } from './components/Navbar';
import { Footer } from './components/Footer';
import { ScrollToTop } from './components/ScrollToTop';

// Colocated Page Components
import Home from './pages/home/home.tsx';
import About from './pages/about/about.tsx';
import Projects from './pages/projects/projects.tsx';
import ExperiencePage from './pages/experience/experience.tsx';
import Skills from './pages/skills/skills.tsx';
import Certifications from './pages/certifications/certifications.tsx';
import Contact from './pages/contact/contact.tsx';

// Styles
import './styles/global.css';
import './styles/navbar.css';
import './styles/components.css';
import './styles/animations.css';

export const App: React.FC = () => {
  return (
    <Router>
      <ScrollToTop />
      <Navbar />
      <main>
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/about" element={<About />} />
          <Route path="/projects" element={<Projects />} />
          <Route path="/experience" element={<ExperiencePage />} />
          <Route path="/skills" element={<Skills />} />
          <Route path="/certifications" element={<Certifications />} />
          <Route path="/contact" element={<Contact />} />
          {/* Fallback to Home */}
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </main>
      <Footer />
    </Router>
  );
};

export default App;
