import React, { useMemo, useEffect, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { useSearchParams } from 'react-router-dom';
import { projectsData } from './projects';
import { useProjects } from '../../context/PortfolioContext';
import { SectionHeading } from '../../components/SectionHeading';
import { ProjectCard } from '../../components/ProjectCard';
import { getUniqueCategories, sanitizeCategoryName } from '../../utils/categoryUtils';
import '../../styles/projects.css';

export const Projects: React.FC = () => {
  const { header } = projectsData;
  const cmsProjects = useProjects();
  const [searchParams, setSearchParams] = useSearchParams();
  const filterBarRef = useRef<HTMLDivElement>(null);

  // Strictly filter out any projects that are hidden or unpublished
  const visibleProjects = useMemo(() => {
    return cmsProjects.filter(
      (p: any) => p.is_published !== false && p.isPublished !== false && p.published !== false
    );
  }, [cmsProjects]);

  // Dynamically derive categories strictly from visible, published projects.
  // Categories with no published projects automatically vanish from public view.
  const categories = useMemo<string[]>(() => {
    const publishedCategories = visibleProjects
      .map((p) => p.category)
      .filter(Boolean);
    const unique = getUniqueCategories(publishedCategories);
    return ['All', ...unique];
  }, [visibleProjects]);

  // Synchronize category state with URL query parameter (?category=...)
  const categoryParam = searchParams.get('category');
  const selectedCategory = useMemo(() => {
    if (!categoryParam) return 'All';
    const match = categories.find(
      (c) => c.toLowerCase() === categoryParam.trim().toLowerCase()
    );
    return match || 'All';
  }, [categoryParam, categories]);

  // Clean URL if categoryParam was present but no longer exists (e.g. after project unpublishing)
  useEffect(() => {
    if (categoryParam && selectedCategory === 'All') {
      setSearchParams(
        (prev) => {
          const next = new URLSearchParams(prev);
          next.delete('category');
          return next;
        },
        { replace: true }
      );
    }
  }, [categoryParam, selectedCategory, setSearchParams]);

  const handleSelectCategory = (cat: string) => {
    setSearchParams(
      (prev) => {
        const next = new URLSearchParams(prev);
        if (cat === 'All') {
          next.delete('category');
        } else {
          next.set('category', cat);
        }
        return next;
      },
      { replace: true }
    );
  };

  // Convert vertical mouse wheel events to horizontal scroll when hovering over filter bar
  const handleWheel = (e: React.WheelEvent<HTMLDivElement>) => {
    const container = filterBarRef.current;
    if (!container) return;
    if (e.deltaY !== 0 && container.scrollWidth > container.clientWidth) {
      container.scrollLeft += e.deltaY;
    }
  };

  const filteredProjects = useMemo(() => {
    if (selectedCategory === 'All') {
      return visibleProjects;
    }
    return visibleProjects.filter(
      (project) =>
        sanitizeCategoryName(project.category).toLowerCase() === selectedCategory.toLowerCase()
    );
  }, [selectedCategory, visibleProjects]);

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
          <div
            ref={filterBarRef}
            className="projects-filter-bar"
            role="tablist"
            aria-label="Filter projects by category"
            onWheel={handleWheel}
          >
            {categories.map((cat) => (
              <button
                key={cat}
                type="button"
                role="tab"
                aria-selected={selectedCategory === cat}
                className={`filter-pill-btn ${selectedCategory === cat ? 'active' : ''}`}
                onClick={() => handleSelectCategory(cat)}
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
