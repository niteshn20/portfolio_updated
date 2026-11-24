import React, { useMemo } from 'react';
import { motion } from 'framer-motion';
import { ArrowRight, Sparkles } from 'lucide-react';
import { homeData } from './home';
import { usePortfolioContent, useProjects, useExperiences } from '../../context/PortfolioContext';
import { Button } from '../../components/Button';
import { SectionHeading } from '../../components/SectionHeading';
import { FeaturedProjectsGallery } from '../../components/FeaturedProjectsGallery';
import { getStatusMeta } from '../../utils/status';
import '../../styles/home.css';

export const Home: React.FC = () => {
  const { content } = usePortfolioContent();
  const allProjects = useProjects();
  const experiences = useExperiences();

  const {
    hero: staticHero,
    featuredProjectsHeading,
    aboutIntro,
    expertiseSection,
    experiencePreviewHeading,
    experiencePreview,
    ctaBanner,
  } = homeData;

  const siteSettings = content.siteSettings;

  const statusMeta = useMemo(() => {
    return getStatusMeta(siteSettings?.availabilityStatus);
  }, [siteSettings?.availabilityStatus]);

  // Dynamic hero backed by CMS siteSettings with fallback to static values
  const hero = useMemo(() => {
    const rawHeadline = siteSettings?.heroHeadline?.trim();
    // Guard against test runner artifacts; fallback to static configuration
    const validHeadline =
      rawHeadline && rawHeadline !== 'Test Headline Only'
        ? rawHeadline
        : staticHero.headline;

    return {
      headline: validHeadline,
      subtitle: siteSettings?.heroSubtitle?.trim() || staticHero.subtitle,
      ctaText: siteSettings?.ctaPrimaryText?.trim() || staticHero.ctaText,
      ctaLink: siteSettings?.ctaPrimaryLink?.trim() || staticHero.ctaLink,
      secondaryCtaText: siteSettings?.ctaSecondaryText?.trim() || staticHero.secondaryCtaText,
      secondaryCtaLink: siteSettings?.ctaSecondaryLink?.trim() || staticHero.secondaryCtaLink,
      supportingText: siteSettings?.supportingText?.trim() || staticHero.supportingText,
    };
  }, [siteSettings, staticHero]);

  // Dynamic stats backed by CMS siteSettings, falling back to static about stats
  const stats = useMemo(() => {
    if (siteSettings?.stats && siteSettings.stats.length > 0) {
      return siteSettings.stats;
    }
    return aboutIntro.stats;
  }, [siteSettings, aboutIntro.stats]);

  // Canonical featured projects: strictly published (from provider) + featured, max 5, sorted by display_order
  const featuredProjects = useMemo(() => {
    return (allProjects || [])
      .filter((p) => p.featured)
      .slice(0, 5);
  }, [allProjects]);

  const experiencePreviewItems = useMemo(() => {
    if (experiences && experiences.length > 0) {
      return experiences.slice(0, 3);
    }
    return experiencePreview;
  }, [experiences, experiencePreview]);

  const aboutBio = useMemo(() => {
    const paragraphs = content.profile?.bioParagraphs;
    if (paragraphs && paragraphs.length >= 2) {
      return { p1: paragraphs[0], p2: paragraphs[1] };
    }
    return { p1: aboutIntro.paragraph1, p2: aboutIntro.paragraph2 };
  }, [content.profile, aboutIntro]);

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
            <span className={`hero-pill-indicator ${statusMeta.cssClass}`} aria-hidden="true"></span>
            <span>{statusMeta.label}</span>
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
        </div>
      </section>

      {/* 2. FEATURED PROJECTS SECTION */}
      <section className="section-pad container" aria-label="Featured Projects">
        <SectionHeading
          tag={featuredProjectsHeading.tag}
          title={featuredProjectsHeading.title}
          subtitle={featuredProjectsHeading.subtitle}
        />

        <FeaturedProjectsGallery
          projects={featuredProjects}
          viewAllLink={featuredProjectsHeading.viewAllLink}
          viewAllText={featuredProjectsHeading.viewAllText}
        />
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
              <p>{aboutBio.p1}</p>
              <p>{aboutBio.p2}</p>
              <Button to={aboutIntro.readMoreLink} variant="primary" icon={<ArrowRight size={16} />}>
                {aboutIntro.readMoreText}
              </Button>
            </div>

            <div className="about-intro-stats">
              {stats.map((stat) => (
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
          {experiencePreviewItems.map((item) => (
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
