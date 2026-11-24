import React from 'react';
import { motion } from 'framer-motion';
import { skillsData } from './skills';
import { useSkillCategories } from '../../context/PortfolioContext';
import { SectionHeading } from '../../components/SectionHeading';
import '../../styles/skills.css';

export const Skills: React.FC = () => {
  const { header } = skillsData;
  const categories = useSkillCategories();

  return (
    <div className="skills-page">
      <section className="section-pad container" aria-label="Technical Skills Inventory">
        <SectionHeading
          tag={header.tag}
          title={header.title}
          subtitle={header.subtitle}
        />

        <div className="skills-categories-grid">
          {categories.map((category, idx) => (
            <motion.div
              key={category.id}
              className="skill-category-card"
              initial={{ opacity: 0, y: 25 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true, margin: '-40px' }}
              transition={{ duration: 0.5, delay: idx * 0.08, ease: [0.16, 1, 0.3, 1] }}
            >
              <span className="skill-category-number">0{idx + 1} / CAPABILITY</span>
              <h3 className="skill-category-title">{category.title}</h3>
              <p className="skill-category-desc">{category.description}</p>

              <div className="skill-items-container">
                {category.skills.map((skill) => (
                  <span key={skill.name} className="skill-pill">
                    <span>{skill.name}</span>
                    {skill.level && (
                      <span className="skill-level-indicator">&bull; {skill.level}</span>
                    )}
                  </span>
                ))}
              </div>
            </motion.div>
          ))}
        </div>
      </section>
    </div>
  );
};

export default Skills;
