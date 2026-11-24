import React, { useMemo } from 'react';
import { motion } from 'framer-motion';
import { aboutData } from './about';
import { useEducations, useProfile } from '../../context/PortfolioContext';
import { SectionHeading } from '../../components/SectionHeading';
import '../../styles/about.css';

export const About: React.FC = () => {
  const {
    header,
    profile: staticProfile,
    educationSection,
    technicalBackground: staticTechnicalBackground,
    interests: staticInterests,
    journey: staticJourney,
  } = aboutData;

  const cmsEducations = useEducations();
  const cmsProfile = useProfile();

  const educationItems = useMemo(() => {
    if (cmsEducations && cmsEducations.length > 0) {
      return cmsEducations;
    }
    return educationSection.items;
  }, [cmsEducations, educationSection.items]);

  const profile = useMemo(() => {
    if (cmsProfile) {
      return {
        image: cmsProfile.imageUrl || staticProfile.image,
        altText: cmsProfile.altText || staticProfile.altText,
        headline: cmsProfile.headline || staticProfile.headline,
        bioParagraphs: (cmsProfile.bioParagraphs && cmsProfile.bioParagraphs.length > 0)
          ? cmsProfile.bioParagraphs
          : staticProfile.bioParagraphs,
      };
    }
    return staticProfile;
  }, [cmsProfile, staticProfile]);

  const pillars = useMemo(() => {
    if (cmsProfile?.technicalPillars && cmsProfile.technicalPillars.length > 0) {
      return cmsProfile.technicalPillars;
    }
    return staticTechnicalBackground.pillars;
  }, [cmsProfile, staticTechnicalBackground.pillars]);

  const interestsList = useMemo(() => {
    if (cmsProfile?.interests && cmsProfile.interests.length > 0) {
      return cmsProfile.interests;
    }
    return staticInterests.list;
  }, [cmsProfile, staticInterests.list]);

  const milestones = useMemo(() => {
    if (cmsProfile?.journeyMilestones && cmsProfile.journeyMilestones.length > 0) {
      return cmsProfile.journeyMilestones;
    }
    return staticJourney.milestones;
  }, [cmsProfile, staticJourney.milestones]);

  return (
    <div className="about-page">
      {/* 1. Header & Hero Profile */}
      <section className="section-pad container" aria-label="About Introduction">
        <SectionHeading
          tag={header.tag}
          title={header.title}
          subtitle={header.subtitle}
        />

        <div className="about-hero-grid">
          <motion.div
            className="about-photo-frame"
            initial={{ opacity: 0, x: -30 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.7, ease: [0.16, 1, 0.3, 1] }}
          >
            <img
              src={profile.image}
              alt={profile.altText}
              className="about-photo-img"
              width="500"
              height="750"
            />
          </motion.div>

          <motion.div
            className="about-bio-content"
            initial={{ opacity: 0, x: 30 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.7, delay: 0.15, ease: [0.16, 1, 0.3, 1] }}
          >
            <blockquote className="about-headline-quote">
              "{profile.headline}"
            </blockquote>
            <div className="about-bio-text">
              {profile.bioParagraphs.map((para, idx) => (
                <p key={idx}>{para}</p>
              ))}
            </div>
          </motion.div>
        </div>
      </section>

      {/* 2. Education Section */}
      <section className="section-pad container" aria-label="Education Background">
        <SectionHeading
          tag={educationSection.tag}
          title={educationSection.title}
          centered={false}
        />

        <div className="education-list">
          {educationItems.map((item: any, idx: number) => (
            <div key={item.id || idx} className="education-card">
              <div className="education-header">
                <div>
                  <h3 className="education-degree">{item.degree} — {item.field}</h3>
                  <div className="education-inst">{item.institution}</div>
                </div>
                <span className="education-period">{item.period}</span>
              </div>
              <ul className="education-details">
                {(item.details || []).map((detail: string, dIdx: number) => (
                  <li key={dIdx}>{detail}</li>
                ))}
              </ul>
            </div>
          ))}
        </div>
      </section>

      {/* 3. Technical Background & Engineering Pillars */}
      <section className="section-pad container" aria-label="Technical Background">
        <SectionHeading
          tag={staticTechnicalBackground.tag}
          title={staticTechnicalBackground.title}
          subtitle={staticTechnicalBackground.description}
          centered={false}
        />

        <div className="pillars-grid">
          {pillars.map((pillar, idx) => (
            <motion.div
              key={idx}
              className="pillar-card"
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ duration: 0.5, delay: idx * 0.1 }}
            >
              <div className="pillar-number">0{idx + 1} / ARCHITECTURE</div>
              <h3 className="pillar-title">{pillar.title}</h3>
              <p className="pillar-body">{pillar.body}</p>
            </motion.div>
          ))}
        </div>
      </section>

      {/* 4. Professional Interests */}
      <section className="section-pad container" aria-label="Professional Interests">
        <SectionHeading
          tag={staticInterests.tag}
          title={staticInterests.title}
          centered={false}
        />

        <div className="interests-grid">
          {interestsList.map((interest, idx) => (
            <div key={idx} className="interest-item">
              <span className="interest-dot"></span>
              <span>{interest}</span>
            </div>
          ))}
        </div>
      </section>

      {/* 5. Personal Journey Timeline */}
      <section className="section-pad container" aria-label="Personal Journey">
        <SectionHeading
          tag={staticJourney.tag}
          title={staticJourney.title}
          centered={false}
        />

        <div className="journey-timeline">
          {milestones.map((m, idx) => (
            <div key={idx} className="journey-node">
              <div className="journey-year">{m.year}</div>
              <h3 className="journey-title">{m.title}</h3>
              <div className="journey-org">{m.organization}</div>
              <p className="journey-desc">{m.description}</p>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
};

export default About;
