import React from 'react';
import { motion } from 'framer-motion';
import { Award, BookOpen, Trophy } from 'lucide-react';
import { certificationsData } from './certifications';
import { useCertifications } from '../../context/PortfolioContext';
import { SectionHeading } from '../../components/SectionHeading';
import '../../styles/certifications.css';

export const Certifications: React.FC = () => {
  const { header } = certificationsData;
  const certifications = useCertifications();

  const renderTypeIcon = (type: string) => {
    switch (type) {
      case 'Award':
        return <Trophy size={18} color="#D97706" />;
      case 'Competition':
        return <Award size={18} color="#4F46E5" />;
      default:
        return <BookOpen size={18} color="#059669" />;
    }
  };

  return (
    <div className="certifications-page">
      <section className="section-pad container" aria-label="Certifications and Awards">
        <SectionHeading
          tag={header.tag}
          title={header.title}
          subtitle={header.subtitle}
        />

        <div className="certifications-grid">
          {certifications.map((cert, idx) => (
            <motion.div
              key={cert.id}
              className="cert-card"
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true, margin: '-40px' }}
              transition={{ duration: 0.5, delay: idx * 0.1, ease: [0.16, 1, 0.3, 1] }}
            >
              <div className="cert-top-row">
                <span className={`cert-badge cert-badge-${cert.type}`}>
                  <span style={{ display: 'inline-flex', alignItems: 'center', gap: '0.35rem' }}>
                    {renderTypeIcon(cert.type)}
                    {cert.type}
                  </span>
                </span>
                <span className="cert-date">{cert.date}</span>
              </div>

              <h3 className="cert-title">{cert.title}</h3>
              <div className="cert-issuer">{cert.issuer}</div>
              {cert.description && <p className="cert-desc">{cert.description}</p>}
            </motion.div>
          ))}
        </div>
      </section>
    </div>
  );
};

export default Certifications;
