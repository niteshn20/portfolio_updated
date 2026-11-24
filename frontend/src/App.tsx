import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate, useLocation } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';
import { PortfolioProvider } from './context/PortfolioContext';
import { Navbar } from './components/Navbar';
import { Footer } from './components/Footer';
import { ScrollToTop } from './components/ScrollToTop';
import { ProtectedRoute } from './components/ProtectedRoute';
import { ADMIN_LOGIN_PATH, ADMIN_DASHBOARD_PATH } from './config/adminRoute';

// Colocated Page Components
import Home from './pages/home/home.tsx';
import About from './pages/about/about.tsx';
import Projects from './pages/projects/projects.tsx';
import ExperiencePage from './pages/experience/experience.tsx';
import Skills from './pages/skills/skills.tsx';
import Certifications from './pages/certifications/certifications.tsx';
import Contact from './pages/contact/contact.tsx';
import AdminLogin from './pages/admin/AdminLogin.tsx';
import AdminDashboard from './pages/admin/AdminDashboard.tsx';

// Styles
import './styles/global.css';
import './styles/navbar.css';
import './styles/components.css';
import './styles/animations.css';

const AppLayout: React.FC = () => {
  const location = useLocation();
  // Exclude public footer on all dynamic admin dashboard routes (e.g. /admin/dashboard, /nitesh/dashboard)
  const isAdminDashboard = location.pathname.startsWith(ADMIN_DASHBOARD_PATH);

  return (
    <>
      <ScrollToTop />
      {!isAdminDashboard && <Navbar />}
      <main>
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/about" element={<About />} />
          <Route path="/projects" element={<Projects />} />
          <Route path="/experience" element={<ExperiencePage />} />
          <Route path="/skills" element={<Skills />} />
          <Route path="/certifications" element={<Certifications />} />
          <Route path="/contact" element={<Contact />} />

          {/* Configurable Dynamic Admin Routes */}
          <Route path={ADMIN_LOGIN_PATH} element={<AdminLogin />} />
          <Route
            path={ADMIN_DASHBOARD_PATH}
            element={
              <ProtectedRoute>
                <AdminDashboard />
              </ProtectedRoute>
            }
          />

          {/* Fallback to Home */}
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </main>
      {!isAdminDashboard && <Footer />}
    </>
  );
};

export const App: React.FC = () => {
  return (
    <AuthProvider>
      <PortfolioProvider>
        <Router>
          <AppLayout />
        </Router>
      </PortfolioProvider>
    </AuthProvider>
  );
};

export default App;
