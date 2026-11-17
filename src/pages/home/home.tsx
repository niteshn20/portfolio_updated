import React from 'react';
import { motion } from 'framer-motion';
import { ArrowRight, Sparkles } from 'lucide-react';
import { homeData } from './home';
import { Button } from '../../components/Button';
import { SectionHeading } from '../../components/SectionHeading';
import { ProjectCard } from '../../components/ProjectCard';
import '../../styles/home.css';

export const Home: React.FC = () => {
  const {
    hero,
    featuredProjectsHeading,
    featuredProjects,
    aboutIntro,
    expertiseSection,
    experiencePreviewHeading,
    experiencePreview,
    ctaBanner,
  } = homeData;

  return (
    <div className="home-page">
      {/* 1. HERO SECTION */}
      <section className="hero-section" aria-label="Hero Introduction">
        <div className="hero-mint-mesh" aria-hidden="true"></div>

        <div className="container hero-content">
          <motion.div
            initial={{ opacity: 0, y: 16 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5, ease: [0.16, 1, 0.3, 1] }}
            className="hero-pill-badge"
          >
            <span className="hero-pill-indicator"></span>
            <span>Available for innovative engineering roles</span>
          </motion.div>

          <motion.h1
            initial={{ opacity: 0, y: 24 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.7, delay: 0.1, ease: [0.16, 1, 0.3, 1] }}
            className="hero-headline"
          >
            {hero.headline}
          </motion.h1>

          <motion.p
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6, delay: 0.2, ease: [0.16, 1, 0.3, 1] }}
            className="hero-subtitle"
          >
            {hero.subtitle}
          </motion.p>

          <motion.p
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6, delay: 0.25, ease: [0.16, 1, 0.3, 1] }}
            className="hero-supporting"
          >
            {hero.supportingText}
          </motion.p>

          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6, delay: 0.35, ease: [0.16, 1, 0.3, 1] }}
            className="hero-actions"
          >
            <Button to={hero.ctaLink} variant="primary" icon={<ArrowRight size={16} />}>
              {hero.ctaText}
            </Button>
            <Button to={hero.secondaryCtaLink} variant="secondary">
              {hero.secondaryCtaText}
            </Button>
          </motion.div>

          {/* Visual Showcase Card */}
          <motion.div
            initial={{ opacity: 0, y: 40 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.85, delay: 0.45, ease: [0.16, 1, 0.3, 1] }}
            className="hero-showcase-container floating-element"
          >
            <img
              src={hero.showcaseImage}
              alt={hero.showcaseAlt}
              className="hero-showcase-img"
              width="1200"
              height="680"
            />
          </motion.div>
        </div>
      </section>

      {/* 2. FEATURED PROJECTS SECTION */}
      <section className="section-pad container" aria-label="Featured Projects">
        <SectionHeading
          tag={featuredProjectsHeading.tag}
          title={featuredProjectsHeading.title}
          subtitle={featuredProjectsHeading.subtitle}
        />

        <div className="featured-projects-grid">
          {featuredProjects.map((project, idx) => (
            <ProjectCard key={project.id} project={project} index={idx} />
          ))}
        </div>

        <div className="section-footer-action">
          <Button to={featuredProjectsHeading.viewAllLink} variant="outline" icon={<ArrowRight size={16} />}>
            {featuredProjectsHeading.viewAllText}
          </Button>
        </div>
      </section>

      {/* 3. ABOUT INTRODUCTION */}
      <section className="section-pad container" aria-label="About Introduction">
        <div className="about-intro-box">
          <div className="about-intro-grid">
            <div className="about-intro-text">
              <span className="section-tag">{aboutIntro.tag}</span>
              <h2 className="section-title" style={{ fontSize: 'clamp(1.8rem, 3.5vw, 2.75rem)' }}>
                {aboutIntro.title}
              </h2>
              <p>{aboutIntro.paragraph1}</p>
              <p>{aboutIntro.paragraph2}</p>
              <Button to={aboutIntro.readMoreLink} variant="primary" icon={<ArrowRight size={16} />}>
                {aboutIntro.readMoreText}
              </Button>
            </div>

            <div className="about-intro-stats">
              {aboutIntro.stats.map((stat) => (
                <div key={stat.label} className="stat-item">
                  <div className="stat-item-number">{stat.number}</div>
                  <div className="stat-item-label">{stat.label}</div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </section>

      {/* 4. TECHNICAL EXPERTISE SECTION */}
      <section className="section-pad container" aria-label="Technical Expertise">
        <SectionHeading
          tag={expertiseSection.tag}
          title={expertiseSection.title}
          subtitle={expertiseSection.subtitle}
        />

        <div className="expertise-grid">
          {expertiseSection.items.map((item, idx) => (
            <motion.div
              key={item.id}
              className="expertise-card"
              initial={{ opacity: 0, y: 25 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true, margin: '-40px' }}
              transition={{ duration: 0.5, delay: idx * 0.1, ease: [0.16, 1, 0.3, 1] }}
            >
              <span className="expertise-card-tag">{item.tag}</span>
              <h3 className="expertise-card-title">{item.title}</h3>
              <p className="expertise-card-desc">{item.description}</p>
              <div className="expertise-card-tech">
                {item.technologies.map((tech) => (
                  <span key={tech} className="tech-tag">
                    {tech}
                  </span>
                ))}
              </div>
            </motion.div>
          ))}
        </div>
      </section>

      {/* 5. EXPERIENCE PREVIEW */}
      <section className="section-pad container" aria-label="Experience Preview">
        <SectionHeading
          tag={experiencePreviewHeading.tag}
          title={experiencePreviewHeading.title}
          subtitle={experiencePreviewHeading.subtitle}
        />

        <div className="experience-preview-list">
          {experiencePreview.map((item) => (
            <div key={item.id} className="experience-preview-item">
              <div>
                <h3 className="experience-preview-title">{item.role}</h3>
                <div className="experience-preview-org">{item.organization} — {item.location}</div>
                <div className="expertise-card-tech">
                  {item.technologies.map((t) => (
                    <span key={t} className="tech-tag">{t}</span>
                  ))}
                </div>
              </div>
              <span className="experience-preview-period">{item.period}</span>
            </div>
          ))}
        </div>

        <div className="section-footer-action">
          <Button to={experiencePreviewHeading.viewAllLink} variant="outline" icon={<ArrowRight size={16} />}>
            {experiencePreviewHeading.viewAllText}
          </Button>
        </div>
      </section>

      {/* 6. CALL TO ACTION BANNER */}
      <section className="section-pad container" aria-label="Get in Touch">
        <div className="cta-banner-wrapper">
          <div className="cta-banner-aura" aria-hidden="true"></div>
          <div className="cta-banner-content">
            <span className="section-tag" style={{ display: 'inline-flex', alignItems: 'center', gap: '0.4rem' }}>
              <Sparkles size={14} color="#094A26" /> CONNECT WITH ME
            </span>
            <h2 className="cta-banner-title">{ctaBanner.title}</h2>
            <p className="cta-banner-subtitle">{ctaBanner.subtitle}</p>
            <div className="cta-banner-actions">
              <Button to={ctaBanner.primaryButtonLink} variant="primary" icon={<ArrowRight size={16} />}>
                {ctaBanner.primaryButtonText}
              </Button>
              <Button to={ctaBanner.secondaryButtonLink} variant="secondary">
                {ctaBanner.secondaryButtonText}
              </Button>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
};

export default Home;
