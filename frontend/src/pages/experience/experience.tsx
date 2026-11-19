import React, { useMemo } from 'react';
import { motion } from 'framer-motion';
import { experienceData } from './experience';
import { useExperiences } from '../../context/PortfolioContext';
import { SectionHeading } from '../../components/SectionHeading';
import '../../styles/experience.css';

export const ExperiencePage: React.FC = () => {
  const { header, timeline: staticTimeline } = experienceData;
  const cmsExperiences = useExperiences();

  const timeline = useMemo(() => {
    if (cmsExperiences && cmsExperiences.length > 0) {
      return cmsExperiences;
    }
    return staticTimeline;
  }, [cmsExperiences, staticTimeline]);

  return (
    <div className="experience-page">
      <section className="section-pad container" aria-label="Professional Experience Timeline">
        <SectionHeading
          tag={header.tag}
          title={header.title}
          subtitle={header.subtitle}
        />

        <div className="timeline-container">
          {timeline.map((item, idx) => (
            <motion.div
              key={item.id}
              className="timeline-item"
              initial={{ opacity: 0, x: 20 }}
              whileInView={{ opacity: 1, x: 0 }}
              viewport={{ once: true, margin: '-50px' }}
              transition={{ duration: 0.5, delay: idx * 0.1, ease: [0.16, 1, 0.3, 1] }}
            >
              <div className="timeline-dot" aria-hidden="true"></div>

              <div className="timeline-card">
                <div className="timeline-card-header">
                  <div>
                    <h3 className="timeline-role">{item.role}</h3>
                    <div className="timeline-org">
                      {item.organization} &bull; {item.location}
                    </div>
                  </div>
                  <span className="timeline-period-badge">{item.period}</span>
                </div>

                <ul className="timeline-desc-list">
                  {item.description.map((point, pIdx) => (
                    <li key={pIdx}>{point}</li>
                  ))}
                </ul>

                <div className="timeline-tech-row">
                  {item.technologies.map((tech) => (
                    <span key={tech} className="tech-tag">
                      {tech}
                    </span>
                  ))}
                </div>
              </div>
            </motion.div>
          ))}
        </div>
      </section>
    </div>
  );
};

export default ExperiencePage;
