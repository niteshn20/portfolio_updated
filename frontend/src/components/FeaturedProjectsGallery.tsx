import React, { useState, useEffect, useRef } from 'react';
import { ArrowRight, Github, ExternalLink } from 'lucide-react';
import { gsap } from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import { Project } from '../types';
import { ProjectCard } from './ProjectCard';
import { Button } from './Button';
import '../styles/featured-gallery.css';

gsap.registerPlugin(ScrollTrigger);

interface FeaturedProjectsGalleryProps {
  projects: Project[];
  viewAllLink: string;
  viewAllText: string;
}

export const FeaturedProjectsGallery: React.FC<FeaturedProjectsGalleryProps> = ({
  projects,
  viewAllLink,
  viewAllText,
}) => {
  // Canonical dataset: strictly top 5 featured projects across all viewports
  const galleryProjects = projects.slice(0, 5);

  const [activeIndex, setActiveIndex] = useState(0);
  const [isDesktop, setIsDesktop] = useState(
    typeof window !== 'undefined' ? window.innerWidth >= 1024 : true
  );

  const pinnedSectionRef = useRef<HTMLDivElement>(null);
  const scrollTriggerRef = useRef<ScrollTrigger | null>(null);

  // Track window resize to toggle between desktop pinned gallery and mobile/tablet stream
  useEffect(() => {
    const handleResize = () => {
      const desktop = window.innerWidth >= 1024;
      setIsDesktop(desktop);
      if (!desktop && scrollTriggerRef.current) {
        scrollTriggerRef.current.kill();
        scrollTriggerRef.current = null;
      }
    };

    window.addEventListener('resize', handleResize);
    return () => window.removeEventListener('resize', handleResize);
  }, []);

  // Setup GSAP ScrollTrigger pinned 3D gallery for desktop
  useEffect(() => {
    if (!isDesktop || !pinnedSectionRef.current || galleryProjects.length === 0) {
      return;
    }

    // Kill any existing instance before initializing
    if (scrollTriggerRef.current) {
      scrollTriggerRef.current.kill();
      scrollTriggerRef.current = null;
    }

    const totalProjects = galleryProjects.length;

    const trigger = ScrollTrigger.create({
      trigger: pinnedSectionRef.current,
      start: 'top top+=80',
      end: '+=1600',
      pin: true,
      anticipatePin: 1,
      scrub: 0.6,
      onUpdate: (self) => {
        // Map scroll progress (0 to 1) to active index (0 to totalProjects - 1)
        const progress = Math.min(Math.max(self.progress, 0), 0.999);
        const index = Math.floor(progress * totalProjects);
        setActiveIndex(index);
      },
    });

    scrollTriggerRef.current = trigger;

    return () => {
      if (trigger) {
        trigger.kill();
      }
    };
  }, [isDesktop, galleryProjects.length]);

  /**
   * Calculate 3D transformation for each desktop card relative to activeIndex.
   * Distance d = (i - activeIndex)
   */
  const getCardStyle = (index: number) => {
    const d = index - activeIndex;

    if (d === 0) {
      // Center Active Card
      return {
        transform: 'translate3d(0, 0, 0) scale(1) rotateY(0deg)',
        zIndex: 10,
        opacity: 1,
        filter: 'brightness(1)',
        pointerEvents: 'auto' as const,
      };
    }

    if (d === -1) {
      // Immediate Left
      return {
        transform: 'translate3d(-340px, 0, -150px) scale(0.83) rotateY(24deg)',
        zIndex: 6,
        opacity: 0.78,
        filter: 'brightness(0.9)',
        pointerEvents: 'auto' as const,
      };
    }

    if (d === -2) {
      // Far Left
      return {
        transform: 'translate3d(-600px, 0, -300px) scale(0.68) rotateY(38deg)',
        zIndex: 3,
        opacity: 0.35,
        filter: 'brightness(0.75)',
        pointerEvents: 'auto' as const,
      };
    }

    if (d === 1) {
      // Immediate Right
      return {
        transform: 'translate3d(340px, 0, -150px) scale(0.83) rotateY(-24deg)',
        zIndex: 6,
        opacity: 0.78,
        filter: 'brightness(0.9)',
        pointerEvents: 'auto' as const,
      };
    }

    if (d === 2) {
      // Far Right
      return {
        transform: 'translate3d(600px, 0, -300px) scale(0.68) rotateY(-38deg)',
        zIndex: 3,
        opacity: 0.35,
        filter: 'brightness(0.75)',
        pointerEvents: 'auto' as const,
      };
    }

    // Hidden beyond view range
    const offscreenX = d < 0 ? -900 : 900;
    return {
      transform: `translate3d(${offscreenX}px, 0, -500px) scale(0.5)`,
      zIndex: 1,
      opacity: 0,
      pointerEvents: 'none' as const,
    };
  };

  // Graceful empty state when no projects are featured
  if (galleryProjects.length === 0) {
    return (
      <div className="featured-projects-empty-state" style={{ textAlign: 'center', padding: '3.5rem 1rem' }}>
        <p style={{ color: 'var(--text-muted, #6B7280)', fontSize: '1rem', marginBottom: '1.5rem' }}>
          No featured projects currently highlighted. Explore the full engineering portfolio below.
        </p>
        <Button to={viewAllLink} variant="primary" icon={<ArrowRight size={16} />}>
          {viewAllText}
        </Button>
      </div>
    );
  }

  return (
    <div className="featured-projects-gallery-section">
      {/* ==================================================
          1. DESKTOP 3D SCROLL-DRIVEN GALLERY (>= 1024px)
         ================================================== */}
      <div
        ref={pinnedSectionRef}
        className="desktop-gallery-pinned-container"
        aria-label="3D Featured Projects Gallery"
      >
        <div className="gallery-3d-stage-wrapper">
          <div className="gallery-3d-track">
            {galleryProjects.map((project, idx) => {
              const isActive = idx === activeIndex;
              const cardStyle = getCardStyle(idx);

              return (
                <div
                  key={project.id}
                  className={`browser-window-card ${isActive ? 'is-active' : ''}`}
                  style={cardStyle}
                  onClick={() => !isActive && setActiveIndex(idx)}
                  role="group"
                  aria-roledescription="slide"
                  aria-label={`${project.title} (${idx + 1} of ${galleryProjects.length})`}
                >
                  {/* Chrome Header */}
                  <div className="browser-header-bar">
                    <div className="browser-window-dots">
                      <span className="window-dot"></span>
                      <span className="window-dot"></span>
                      <span className="window-dot"></span>
                    </div>
                    <div className="browser-address-pill">
                      <span>{project.title.toLowerCase().replace(/[^a-z0-9]/g, '-')}.nitesh.dev</span>
                    </div>
                    <span className="browser-category-badge">{project.category}</span>
                  </div>

                  {/* Browser Viewport Image */}
                  <div className="browser-card-viewport">
                    <img
                      src={project.image}
                      alt={project.altText}
                      className="browser-card-img"
                      loading="lazy"
                    />
                  </div>

                  {/* Browser Details Footer */}
                  <div className="browser-card-footer">
                    <div className="browser-card-title-row">
                      <h3 className="browser-card-title">{project.title}</h3>
                    </div>

                    <p className="browser-card-desc">{project.shortDescription}</p>

                    <div className="browser-card-bottom">
                      <div className="browser-card-tech">
                        {project.technologies.slice(0, 4).map((tech) => (
                          <span key={tech} className="tech-tag">
                            {tech}
                          </span>
                        ))}
                      </div>

                      <div className="browser-card-links">
                        {project.githubUrl && (
                          <a
                            href={project.githubUrl}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="project-card-link"
                            aria-label={`View ${project.title} GitHub repository`}
                          >
                            <Github size={15} />
                            <span>Code</span>
                          </a>
                        )}
                        {project.liveUrl && (
                          <a
                            href={project.liveUrl}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="project-card-link"
                            aria-label={`View ${project.title} live demo`}
                          >
                            <ExternalLink size={15} />
                            <span>Live Demo</span>
                          </a>
                        )}
                      </div>
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* Desktop Gallery Controls & Persistent CTA Button */}
        <div className="desktop-gallery-controls">
          <div className="gallery-pagination-dots" role="tablist">
            {galleryProjects.map((_, idx) => (
              <button
                key={idx}
                type="button"
                className={`gallery-dot-btn ${idx === activeIndex ? 'active' : ''}`}
                onClick={() => setActiveIndex(idx)}
                aria-label={`Jump to project ${idx + 1}`}
                aria-selected={idx === activeIndex}
              />
            ))}
          </div>

          <div className="gallery-progress-counter">
            0{activeIndex + 1} / 0{galleryProjects.length}
          </div>

          <div className="gallery-cta-action-row">
            <Button to={viewAllLink} variant="outline" icon={<ArrowRight size={16} />}>
              {viewAllText}
            </Button>
          </div>
        </div>
      </div>

      {/* ==================================================
          2. TABLET & MOBILE STREAM (< 1024px)
          Unified responsive grid, no duplicated DOM nodes
         ================================================== */}
      <div className="mobile-tablet-gallery-container">
        <div className="responsive-featured-grid">
          {galleryProjects.map((project, idx) => (
            <ProjectCard key={project.id} project={project} index={idx} />
          ))}
        </div>

        {/* View All Projects Button immediately after stream */}
        <div className="gallery-cta-action-row">
          <Button to={viewAllLink} variant="outline" icon={<ArrowRight size={16} />}>
            {viewAllText}
          </Button>
        </div>
      </div>
    </div>
  );
};

export default FeaturedProjectsGallery;
