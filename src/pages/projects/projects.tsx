import React, { useState, useMemo } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { projectsData } from './projects';
import { ProjectCategory } from '../../types';
import { SectionHeading } from '../../components/SectionHeading';
import { ProjectCard } from '../../components/ProjectCard';
import { getUniqueCategories } from '../../utils/categoryUtils';
import '../../styles/projects.css';

export const Projects: React.FC = () => {
  const { header, projects } = projectsData;
  const [selectedCategory, setSelectedCategory] = useState<ProjectCategory>('All');

  // Only categories that currently have projects are seen
  const categories = useMemo<string[]>(() => {
    const fromProjects = projects.map((p) => p.category).filter(Boolean);
    const unique = getUniqueCategories(fromProjects);
    return ['All', ...unique];
  }, [projects]);

  const filteredProjects = useMemo(() => {
    if (selectedCategory === 'All') {
      return projects;
    }
    return projects.filter((project) => project.category === selectedCategory);
  }, [selectedCategory, projects]);

  return (
    <div className="projects-page">
      <section className="section-pad container" aria-label="Projects Showcase">
        <SectionHeading
          tag={header.tag}
          title={header.title}
          subtitle={header.subtitle}
        />

        {/* Filter Navigation Tabs - Horizontal Scroll Container */}
        <div className="projects-filter-wrapper">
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
