import React, { useState, useEffect, useRef } from 'react';
import { NavLink, Link, useLocation } from 'react-router-dom';
import { Menu, X, ArrowRight } from 'lucide-react';
import { navItems } from './navConfig';
import { Button } from './Button';

export const Navbar: React.FC = () => {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [isVisible, setIsVisible] = useState(true);
  const [isScrolled, setIsScrolled] = useState(false);

  const lastScrollY = useRef(0);
  const rafId = useRef<number | null>(null);
  const ticking = useRef(false);
  const location = useLocation();

  // Reset visibility, scrolled state, and close mobile menu on route change
  useEffect(() => {
    setMobileMenuOpen(false);
    setIsVisible(true);
    const currentY = typeof window !== 'undefined' ? window.scrollY : 0;
    setIsScrolled(currentY > 15);
    lastScrollY.current = currentY;
  }, [location.pathname]);

  // Prevent background scroll when mobile menu is open
  useEffect(() => {
    if (mobileMenuOpen) {
      document.body.style.overflow = 'hidden';
    } else {
      document.body.style.overflow = '';
    }
    return () => {
      document.body.style.overflow = '';
    };
  }, [mobileMenuOpen]);

  // Handle mobile menu toggle ensuring navbar is not left hidden
  const handleToggleMobileMenu = () => {
    setMobileMenuOpen((prev) => {
      const next = !prev;
      if (!next) {
        setIsVisible(true);
        lastScrollY.current = window.scrollY;
      }
      return next;
    });
  };

  const handleCloseMobileMenu = () => {
    setMobileMenuOpen(false);
    setIsVisible(true);
    lastScrollY.current = window.scrollY;
  };

  // Scroll direction detection
  useEffect(() => {
    const SCROLL_THRESHOLD = 8; // px threshold to prevent micro-flicker
    const MIN_HIDE_SCROLL_Y = 80; // keep visible near page top

    const handleScroll = () => {
      if (ticking.current) return;
      ticking.current = true;

      rafId.current = requestAnimationFrame(() => {
        ticking.current = false;
        const currentScrollY = window.scrollY;

        // When mobile menu is open, navbar must remain locked in view
        if (mobileMenuOpen) {
          setIsVisible(true);
          lastScrollY.current = currentScrollY;
          rafId.current = null;
          return;
        }

        // At or near top of the page: restore original resting appearance
        if (currentScrollY <= 15) {
          setIsVisible(true);
          setIsScrolled(false);
          lastScrollY.current = currentScrollY;
          rafId.current = null;
          return;
        }

        // Past top: mark scrolled for floating shadow
        setIsScrolled(true);

        const deltaY = currentScrollY - lastScrollY.current;

        // Only react if scroll delta exceeds noise threshold
        if (Math.abs(deltaY) >= SCROLL_THRESHOLD) {
          if (deltaY > 0 && currentScrollY > MIN_HIDE_SCROLL_Y) {
            // Scrolling Down -> Smoothly hide
            setIsVisible(false);
          } else if (deltaY < 0) {
            // Scrolling Up -> Smoothly reveal
            setIsVisible(true);
          }
          lastScrollY.current = currentScrollY;
        }

        rafId.current = null;
      });
    };

    window.addEventListener('scroll', handleScroll, { passive: true });
    return () => {
      window.removeEventListener('scroll', handleScroll);
      if (rafId.current !== null) {
        cancelAnimationFrame(rafId.current);
      }
    };
  }, [mobileMenuOpen]);

  const isHidden = !isVisible && !mobileMenuOpen;

  return (
    <header
      className={`navbar-header ${isHidden ? 'navbar-hidden' : ''} ${
        isScrolled ? 'navbar-floating' : ''
      }`}
    >
      <div className="container navbar-container">
        {/* Brand */}
        <Link to="/" className="navbar-brand" aria-label="Nitesh Home">
          <span>NITESH</span>
          <span className="brand-dot" aria-hidden="true"></span>
        </Link>

        {/* Desktop Navigation */}
        <nav className="navbar-nav-desktop" aria-label="Main Navigation">
          <ul className="navbar-links-desktop">
            {navItems.map((item) => (
              <li key={item.id}>
                <NavLink
                  to={item.path}
                  end={item.path === '/'}
                  className={({ isActive }) =>
                    `nav-link-item ${isActive ? 'active' : ''}`
                  }
                >
                  {item.label}
                </NavLink>
              </li>
            ))}
          </ul>
        </nav>

        {/* Desktop CTA & Mobile Toggle */}
        <div className="navbar-actions">
          <div className="navbar-desktop-cta">
            <Button to="/contact" variant="primary" icon={<ArrowRight size={15} />}>
              Let's Talk
            </Button>
          </div>

          <button
            type="button"
            className="mobile-toggle-btn"
            onClick={handleToggleMobileMenu}
            aria-label={mobileMenuOpen ? 'Close navigation menu' : 'Open navigation menu'}
            aria-expanded={mobileMenuOpen}
          >
            {mobileMenuOpen ? <X size={26} /> : <Menu size={26} />}
          </button>
        </div>
      </div>

      {/* Mobile Drawer Overlay */}
      {mobileMenuOpen && (
        <div className="mobile-menu-overlay" role="dialog" aria-modal="true" aria-label="Mobile Navigation">
          <ul className="mobile-nav-list">
            {navItems.map((item) => (
              <li key={item.id} className="mobile-nav-item">
                <NavLink
                  to={item.path}
                  end={item.path === '/'}
                  className={({ isActive }) => (isActive ? 'active' : '')}
                  onClick={handleCloseMobileMenu}
                >
                  {item.label}
                </NavLink>
              </li>
            ))}
          </ul>

          <div className="mobile-menu-footer">
            <Button
              to="/contact"
              variant="primary"
              className="w-full"
              onClick={handleCloseMobileMenu}
              icon={<ArrowRight size={16} />}
            >
              Get in Touch
            </Button>
          </div>
        </div>
      )}
    </header>
  );
};

export default Navbar;
