import React, { useState, useMemo } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { projectsData } from './projects';
import { useProjects } from '../../context/PortfolioContext';
import { SectionHeading } from '../../components/SectionHeading';
import { ProjectCard } from '../../components/ProjectCard';
import '../../styles/projects.css';

export const Projects: React.FC = () => {
  const { header } = projectsData;
  const cmsProjects = useProjects();
  const [selectedCategory, setSelectedCategory] = useState<string>('All');

  // Dynamically derive category tabs from published CMS projects, keeping 'All' as the primary tab
  const categories = useMemo<string[]>(() => {
    const projectCategories = cmsProjects.map((p) => p.category).filter(Boolean);
    const unique = Array.from(new Set(projectCategories));
    return ['All', ...unique];
  }, [cmsProjects]);

  const filteredProjects = useMemo(() => {
    if (selectedCategory === 'All') {
      return cmsProjects;
    }
    return cmsProjects.filter((project) => project.category === selectedCategory);
  }, [selectedCategory, cmsProjects]);

  return (
    <div className="projects-page">
      <section className="section-pad container" aria-label="Projects Showcase">
        <SectionHeading
          tag={header.tag}
          title={header.title}
          subtitle={header.subtitle}
        />

        {/* Filter Navigation Tabs */}
        <div className="projects-filter-bar" role="tablist" aria-label="Filter projects by category">
          {categories.map((cat) => (
            <button
              key={cat}
              type="button"
              role="tab"
              aria-selected={selectedCategory === cat}
              className={`filter-pill-btn ${selectedCategory === cat ? 'active' : ''}`}
              onClick={() => setSelectedCategory(cat)}
            >
              {cat}
            </button>
          ))}
        </div>

        {/* Projects Grid */}
        <motion.div layout className="projects-masonry-grid">
          <AnimatePresence>
            {filteredProjects.map((project, idx) => (
              <ProjectCard key={project.id} project={project} index={idx} />
            ))}
          </AnimatePresence>
        </motion.div>

        {filteredProjects.length === 0 && (
          <div className="projects-empty-state">
            <p>No projects currently listed in this category.</p>
          </div>
        )}
      </section>
    </div>
  );
};

export default Projects;
