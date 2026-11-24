import React from 'react';
import { Link } from 'react-router-dom';
import { Github, Linkedin, Mail } from 'lucide-react';
import { navItems, sharedSocialLinks } from './navConfig';
import { useSocialLinks } from '../context/PortfolioContext';

export const Footer: React.FC = () => {
  const currentYear = new Date().getFullYear();
  const cmsSocialLinks = useSocialLinks();
  const socialLinks = (cmsSocialLinks && cmsSocialLinks.length > 0) ? cmsSocialLinks : sharedSocialLinks;

  const renderSocialIcon = (iconName: string) => {
    switch (iconName.toLowerCase()) {
      case 'github':
        return <Github size={19} />;
      case 'linkedin':
        return <Linkedin size={19} />;
      case 'mail':
      case 'email':
        return <Mail size={19} />;
      default:
        return <Mail size={19} />;
    }
  };

  return (
    <footer className="site-footer">
      <div className="container">
        <div className="footer-top">
          <div className="footer-brand">
            <Link to="/" className="footer-brand-title">
              <span>NITESH</span>
              <span className="brand-dot" aria-hidden="true"></span>
            </Link>
            <p className="footer-brand-desc">
              Engineering ideas into real-world solutions. Specialized in Software Engineering,
              Artificial Intelligence, and Machine Learning.
            </p>
          </div>

          <div className="footer-links-group">
            <div>
              <h4 className="footer-col-title">Navigation</h4>
              <ul className="footer-col-links">
                {navItems.slice(0, 4).map((item) => (
                  <li key={item.id}>
                    <Link to={item.path}>{item.label}</Link>
                  </li>
                ))}
              </ul>
            </div>

            <div>
              <h4 className="footer-col-title">Explore</h4>
              <ul className="footer-col-links">
                {navItems.slice(4).map((item) => (
                  <li key={item.id}>
                    <Link to={item.path}>{item.label}</Link>
                  </li>
                ))}
              </ul>
            </div>

            <div>
              <h4 className="footer-col-title">Connect</h4>
              <ul className="footer-col-links">
                {socialLinks.map((social) => (
                  <li key={social.platform}>
                    <a
                      href={social.url}
                      target="_blank"
                      rel="noopener noreferrer"
                      aria-label={social.label}
                    >
                      {social.platform}
                    </a>
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </div>

        <div className="footer-bottom">
          <p className="footer-copyright">
            &copy; {currentYear} Nitesh. Designed with precision & clean code.
          </p>

          <div className="footer-social-row">
            {socialLinks.map((social) => (
              <a
                key={social.platform}
                href={social.url}
                target="_blank"
                rel="noopener noreferrer"
                className="footer-social-icon"
                aria-label={social.label}
              >
                {renderSocialIcon(social.iconName)}
              </a>
            ))}
          </div>
        </div>
      </div>
    </footer>
  );
};

export default Footer;
