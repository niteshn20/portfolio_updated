import React, { useState, useMemo, useEffect } from 'react';
import {
  Plus,
  Edit,
  Trash2,
  Star,
  Eye,
  EyeOff,
  ChevronUp,
  ChevronDown,
} from 'lucide-react';
import { ProjectItem } from '../../../types/cms';
import { Button } from '../../../components/Button';
import { FormDrawer } from '../components/FormDrawer';
import { ConfirmModal } from '../components/ConfirmModal';
import { TagInput } from '../components/TagInput';
import { ImageUploadInput } from '../components/ImageUploadInput';
import {
  DEFAULT_PROJECT_CATEGORIES,
  sanitizeCategoryName,
  validateCategoryName,
  resolveCanonicalCategory,
  getUniqueCategories,
} from '../../../utils/categoryUtils';

interface ProjectsSectionProps {
  projects: ProjectItem[];
  isLoading: boolean;
  onSaveProject: (data: Partial<ProjectItem>, isNew: boolean) => Promise<void>;
  onDeleteProject: (id: string) => Promise<void>;
  onReorderProjects: (orders: { id: string; display_order: number }[]) => Promise<void>;
}

const emptyProject: Partial<ProjectItem> = {
  id: '',
  title: '',
  category: 'AI / ML',
  short_description: '',
  full_description: '',
  technologies: [],
  image_url: '/images/projects/placeholder.svg',
  alt_text: '',
  github_url: 'https://github.com',
  live_url: '',
  is_featured: false,
  is_published: true,
  display_order: 0,
  highlights: [],
};

export const ProjectsSection: React.FC<ProjectsSectionProps> = ({
  projects,
  isLoading,
  onSaveProject,
  onDeleteProject,
  onReorderProjects,
}) => {
  const [selectedCategory, setSelectedCategory] = useState('All');
  const [drawerOpen, setDrawerOpen] = useState(false);
  const [isNew, setIsNew] = useState(true);
  const [formData, setFormData] = useState<Partial<ProjectItem>>(emptyProject);
  const [isSaving, setIsSaving] = useState(false);

  // In-session pool of newly created categories for immediate reusability
  const [sessionCategories, setSessionCategories] = useState<string[]>([]);
  const [isCustomCategory, setIsCustomCategory] = useState(false);
  const [customCategoryInput, setCustomCategoryInput] = useState('');

  // Deletion modal state
  const [deleteModalOpen, setDeleteModalOpen] = useState(false);
  const [projectToDelete, setProjectToDelete] = useState<ProjectItem | null>(null);
  const [isDeleting, setIsDeleting] = useState(false);

  // Status filter state: 'all' | 'published' | 'hidden'
  const [statusFilter, setStatusFilter] = useState<'all' | 'published' | 'hidden'>('all');

  // Available categories for the Project Add/Edit form drawer
  const formCategories = useMemo<string[]>(() => {
    const fromProjects = projects.map((p) => p.category).filter(Boolean);
    const pooled = [...DEFAULT_PROJECT_CATEGORIES, ...fromProjects, ...sessionCategories];
    return getUniqueCategories(pooled);
  }, [projects, sessionCategories]);

  // ONLY categories that currently have at least one project should be seen in filter tabs
  const filterTabs = useMemo<string[]>(() => {
    const categoriesWithProjects = projects
      .map((p) => p.category)
      .filter(Boolean);
    const unique = getUniqueCategories(categoriesWithProjects);
    return ['All', ...unique];
  }, [projects]);

  // Reset selected category to 'All' if selected tab no longer has any projects
  useEffect(() => {
    if (selectedCategory !== 'All' && !filterTabs.includes(selectedCategory)) {
      setSelectedCategory('All');
    }
  }, [filterTabs, selectedCategory]);

  const filteredProjects = useMemo(() => {
    return projects.filter((p) => {
      // Category filter
      if (
        selectedCategory !== 'All' &&
        sanitizeCategoryName(p.category).toLowerCase() !== selectedCategory.toLowerCase()
      ) {
        return false;
      }
      // Status filter
      if (statusFilter === 'published' && !p.is_published) return false;
      if (statusFilter === 'hidden' && p.is_published) return false;
      return true;
    });
  }, [projects, selectedCategory, statusFilter]);

  const publishedCount = useMemo(() => projects.filter((p) => p.is_published).length, [projects]);
  const hiddenCount = projects.length - publishedCount;

  const featuredCount = projects.filter((p) => p.is_featured).length;
  const isCurrentlyFeatured = !isNew && Boolean(projects.find((p) => p.id === formData.id)?.is_featured);
  const isFeatureCheckboxDisabled = !isCurrentlyFeatured && featuredCount >= 5;

  const handleOpenAdd = () => {
    setIsNew(true);
    setIsCustomCategory(false);
    setCustomCategoryInput('');
    setFormData({
      ...emptyProject,
      category: formCategories[0] || 'AI / ML',
      display_order: projects.length + 1,
    });
    setDrawerOpen(true);
  };

  const handleOpenEdit = (project: ProjectItem) => {
    setIsNew(false);
    setIsCustomCategory(false);
    setCustomCategoryInput('');
    setFormData({ ...project });
    setDrawerOpen(true);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    const slug = formData.id?.trim().toLowerCase() || '';
    if (!slug || slug.length < 2 || !/^[a-z0-9-]+$/.test(slug)) {
      alert('Project Slug / ID must be 2-100 characters and contain only lowercase letters, numbers, and hyphens (e.g. "carvalue-ai").');
      return;
    }

    const title = formData.title?.trim() || '';
    if (!title || title.length < 2) {
      alert('Project Title must be at least 2 characters long.');
      return;
    }

    const rawCategory = isCustomCategory ? customCategoryInput : formData.category;
    const validation = validateCategoryName(rawCategory);
    if (!validation.valid) {
      alert(validation.error || 'Please enter a valid category name (2-100 characters).');
      return;
    }

    const shortDesc = formData.short_description?.trim() || '';
    if (!shortDesc || shortDesc.length < 5) {
      alert('Short Description must be at least 5 characters long.');
      return;
    }

    const fullDesc = formData.full_description?.trim() || '';
    if (!fullDesc || fullDesc.length < 5) {
      alert('Full Technical Description must be at least 5 characters long.');
      return;
    }

    // Resolve canonical category casing against existing categories
    const canonicalCategory = resolveCanonicalCategory(validation.sanitized, formCategories);

    // Save to session pool for immediate reusability in future project forms
    setSessionCategories((prev) => getUniqueCategories([...prev, canonicalCategory]));

    const projectPayload: Partial<ProjectItem> = {
      ...formData,
      id: slug,
      title,
      category: canonicalCategory,
      short_description: shortDesc,
      full_description: fullDesc,
      technologies: formData.technologies || [],
      highlights: formData.highlights || [],
      image_url: formData.image_url?.trim() || '/images/projects/placeholder.svg',
      alt_text: formData.alt_text?.trim() || title,
      github_url: formData.github_url?.trim() || '',
      live_url: formData.live_url?.trim() || null,
      is_featured: Boolean(formData.is_featured),
      is_published: formData.is_published ?? true,
      display_order: Number(formData.display_order) || 0,
    };

    setIsSaving(true);
    try {
      await onSaveProject(projectPayload, isNew);
      setDrawerOpen(false);
    } finally {
      setIsSaving(false);
    }
  };

  const handleOpenDelete = (project: ProjectItem) => {
    setProjectToDelete(project);
    setDeleteModalOpen(true);
  };

  const handleConfirmDelete = async () => {
    if (!projectToDelete) return;
    setIsDeleting(true);
    try {
      await onDeleteProject(projectToDelete.id);
      setDeleteModalOpen(false);
      setProjectToDelete(null);
    } finally {
      setIsDeleting(false);
    }
  };

  const handleMoveOrder = async (index: number, direction: 'up' | 'down') => {
    const targetIndex = direction === 'up' ? index - 1 : index + 1;
    if (targetIndex < 0 || targetIndex >= projects.length) return;

    const updated = [...projects];
    const temp = updated[index];
    updated[index] = updated[targetIndex];
    updated[targetIndex] = temp;

    const orders = updated.map((p, idx) => ({ id: p.id, display_order: idx + 1 }));
    await onReorderProjects(orders);
  };

  return (
    <div className="cms-section-container">
      {/* Action Header Bar */}
      <div className="cms-action-bar">
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px', flexWrap: 'wrap' }}>
          <div className="cms-filter-tabs">
            {filterTabs.map((cat) => (
              <button
                key={cat}
                type="button"
                className={`cms-filter-btn ${selectedCategory === cat ? 'active' : ''}`}
                onClick={() => setSelectedCategory(cat)}
              >
                {cat}
              </button>
            ))}
          </div>

          <select
            className="admin-input"
            style={{ width: 'auto', padding: '0.35rem 0.75rem', fontSize: '0.825rem', borderRadius: '9999px', cursor: 'pointer' }}
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value as any)}
            title="Filter by visibility status"
          >
            <option value="all">All ({projects.length})</option>
            <option value="published">Visible ({publishedCount})</option>
            <option value="hidden">Hidden ({hiddenCount})</option>
          </select>
        </div>

        <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
          <div
            className={`cms-featured-counter-badge ${
              featuredCount > 5 ? 'overlimit' : featuredCount === 5 ? 'full' : 'normal'
            }`}
            title={
              featuredCount > 5
                ? 'Existing database records exceed the 5-project limit. Please unfeature an existing project.'
                : featuredCount === 5
                ? 'Maximum of 5 featured projects reached.'
                : `${5 - featuredCount} featured slots remaining.`
            }
          >
            <Star size={13} fill={featuredCount > 5 ? '#DC2626' : featuredCount === 5 ? '#D97706' : '#059669'} />
            <span>
              {featuredCount}/5 Featured
              {featuredCount > 5 ? ' (Over Limit)' : featuredCount === 5 ? ' (Full)' : ''}
            </span>
          </div>

          <Button variant="primary" onClick={handleOpenAdd} icon={<Plus size={16} />}>
            Add Project
          </Button>
        </div>
      </div>

      {/* Projects List */}
      {isLoading ? (
        <div style={{ textAlign: 'center', padding: '3rem', color: '#6B7280' }}>
          Loading projects from database...
        </div>
      ) : filteredProjects.length === 0 ? (
        <div className="admin-panel" style={{ textAlign: 'center', padding: '3rem' }}>
          <p style={{ color: '#6B7280', fontSize: '0.95rem' }}>No projects found in this category.</p>
          <Button variant="outline" onClick={handleOpenAdd} icon={<Plus size={15} />}>
            Create your first project
          </Button>
        </div>
      ) : (
        <div className="cms-card-grid">
          {filteredProjects.map((project, idx) => (
            <div key={project.id} className="cms-card">
              {/* Card Header & Badges */}
              <div className="cms-card-top">
                <span className="cms-category-pill">{project.category}</span>
                <div style={{ display: 'flex', gap: '6px', alignItems: 'center' }}>
                  {project.is_featured && (
                    <span className="cms-badge-featured" title="Featured on home page">
                      <Star size={11} fill="#D97706" /> Featured
                    </span>
                  )}
                  <span className={`cms-badge-status ${project.is_published ? 'published' : 'draft'}`}>
                    {project.is_published ? 'Published' : 'Draft'}
                  </span>
                </div>
              </div>

              {/* Title & Description */}
              <h3 className="cms-card-title">{project.title}</h3>
              <p className="cms-card-desc">{project.short_description}</p>

              {/* Tech Tags */}
              <div className="cms-card-tags">
                {project.technologies.slice(0, 4).map((tech) => (
                  <span key={tech} className="tech-tag">{tech}</span>
                ))}
                {project.technologies.length > 4 && (
                  <span className="tech-tag" style={{ color: '#6B7280' }}>
                    +{project.technologies.length - 4}
                  </span>
                )}
              </div>

              {/* Card Actions Footer */}
              <div className="cms-card-footer">
                <div className="cms-order-controls">
                  <button
                    type="button"
                    onClick={() => handleMoveOrder(idx, 'up')}
                    disabled={idx === 0}
                    className="cms-icon-btn"
                    title="Move up"
                  >
                    <ChevronUp size={15} />
                  </button>
                  <span className="cms-order-num">#{project.display_order}</span>
                  <button
                    type="button"
                    onClick={() => handleMoveOrder(idx, 'down')}
                    disabled={idx === projects.length - 1}
                    className="cms-icon-btn"
                    title="Move down"
                  >
                    <ChevronDown size={15} />
                  </button>
                </div>

                <div className="cms-card-btn-group">
                  <button
                    type="button"
                    onClick={() => onSaveProject({ id: project.id, is_published: !project.is_published }, false)}
                    className="cms-icon-btn"
                    title={project.is_published ? 'Hide project from public site (Unpublish)' : 'Show project on public site (Publish)'}
                  >
                    {project.is_published ? <Eye size={15} /> : <EyeOff size={15} color="#DC2626" />}
                  </button>
                  <button
                    type="button"
                    onClick={() => handleOpenEdit(project)}
                    className="cms-icon-btn"
                    title="Edit project"
                  >
                    <Edit size={15} />
                  </button>
                  <button
                    type="button"
                    onClick={() => handleOpenDelete(project)}
                    className="cms-icon-btn delete"
                    title="Delete project"
                  >
                    <Trash2 size={15} />
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Add / Edit Project Drawer */}
      <FormDrawer
        isOpen={drawerOpen}
        title={isNew ? 'Create New Project' : `Edit: ${formData.title}`}
        subtitle="Saved changes persist to PostgreSQL and trigger automated snapshot sync."
        isSaving={isSaving}
        onClose={() => setDrawerOpen(false)}
        onSubmit={handleSubmit}
        submitLabel={isNew ? 'Create Project' : 'Save Changes'}
      >
        {/* Project Slug */}
        <div className="admin-form-group">
          <label className="admin-label">Unique Slug / ID *</label>
          <input
            type="text"
            className="admin-input"
            value={formData.id || ''}
            onChange={(e) => setFormData({ ...formData, id: e.target.value.toLowerCase().replace(/[^a-z0-9-]/g, '') })}
            disabled={!isNew}
            placeholder="e.g. carvalue-ai"
            required
          />
          <span style={{ fontSize: '0.75rem', color: '#6B7280' }}>
            Lowercase alphanumeric slug used in routes and database primary key.
          </span>
        </div>

        {/* Project Title */}
        <div className="admin-form-group">
          <label className="admin-label">Project Title *</label>
          <input
            type="text"
            className="admin-input"
            value={formData.title || ''}
            onChange={(e) => setFormData({ ...formData, title: e.target.value })}
            placeholder="e.g. CarValue.ai — Used Car Price Predictor"
            required
          />
        </div>

        {/* Category */}
        <div className="admin-form-group">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '6px' }}>
            <label className="admin-label" style={{ margin: 0 }}>Category *</label>
            <button
              type="button"
              onClick={() => {
                setIsCustomCategory(!isCustomCategory);
                setCustomCategoryInput('');
              }}
              className="cms-text-link-btn"
              style={{
                background: 'none',
                border: 'none',
                color: '#2563EB',
                fontSize: '0.8rem',
                fontWeight: 500,
                cursor: 'pointer',
                padding: '2px 4px',
              }}
            >
              {isCustomCategory ? '← Choose Existing' : '+ New Category'}
            </button>
          </div>

          {isCustomCategory ? (
            <div>
              <input
                type="text"
                className="admin-input"
                value={customCategoryInput}
                onChange={(e) => setCustomCategoryInput(e.target.value)}
                placeholder="e.g. Robotics, Cloud Architecture..."
                maxLength={100}
                required
                autoFocus
              />
              <span style={{ fontSize: '0.75rem', color: '#6B7280', display: 'block', marginTop: '4px' }}>
                Leading/trailing spaces will be trimmed; case variations automatically match existing categories.
              </span>
            </div>
          ) : (
            <select
              className="admin-input"
              value={formData.category || formCategories[0] || 'AI / ML'}
              onChange={(e) => {
                if (e.target.value === '__NEW__') {
                  setIsCustomCategory(true);
                  setCustomCategoryInput('');
                } else {
                  setFormData({ ...formData, category: e.target.value });
                }
              }}
              required
            >
              {formCategories.map((c) => (
                <option key={c} value={c}>{c}</option>
              ))}
              <option value="__NEW__">+ Add Custom Category...</option>
            </select>
          )}
        </div>

        {/* Short Description */}
        <div className="admin-form-group">
          <label className="admin-label">Short Description *</label>
          <textarea
            className="admin-input"
            rows={2}
            value={formData.short_description || ''}
            onChange={(e) => setFormData({ ...formData, short_description: e.target.value })}
            placeholder="Concise overview shown in cards..."
            required
          />
        </div>

        {/* Full Description */}
        <div className="admin-form-group">
          <label className="admin-label">Full Technical Description *</label>
          <textarea
            className="admin-input"
            rows={4}
            value={formData.full_description || ''}
            onChange={(e) => setFormData({ ...formData, full_description: e.target.value })}
            placeholder="In-depth explanation of system architecture, loss functions, benchmarks..."
            required
          />
        </div>

        {/* Technologies TagInput */}
        <TagInput
          label="Technologies & Frameworks"
          tags={formData.technologies || []}
          onChange={(techs) => setFormData({ ...formData, technologies: techs })}
          placeholder="Type e.g. PyTorch and press Enter..."
          helperText="Press Enter or comma to create technology badges."
        />

        {/* Highlights TagInput */}
        <TagInput
          label="Key Engineering Highlights"
          tags={formData.highlights || []}
          onChange={(hl) => setFormData({ ...formData, highlights: hl })}
          placeholder="Add highlight bullet point..."
          helperText="Bullet points displayed on project detail views."
        />

        {/* Image Upload Input */}
        <ImageUploadInput
          label="Project Visual Asset (SVG / WebP / PNG)"
          value={formData.image_url || ''}
          onChange={(url) => setFormData({ ...formData, image_url: url })}
          folder="projects"
          defaultPlaceholder="/images/projects/placeholder.svg"
          helperText="Upload image asset to Cloudflare R2 or enter an existing asset path."
        />

        {/* External Links */}
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px' }}>
          <div className="admin-form-group">
            <label className="admin-label">GitHub Repository URL</label>
            <input
              type="url"
              className="admin-input"
              value={formData.github_url || ''}
              onChange={(e) => setFormData({ ...formData, github_url: e.target.value })}
              placeholder="https://github.com/..."
            />
          </div>
          <div className="admin-form-group">
            <label className="admin-label">Live Demo / Paper URL</label>
            <input
              type="url"
              className="admin-input"
              value={formData.live_url || ''}
              onChange={(e) => setFormData({ ...formData, live_url: e.target.value })}
              placeholder="https://..."
            />
          </div>
        </div>

        {/* Status Toggles */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '10px', padding: '1rem', backgroundColor: '#F9FAFB', borderRadius: '8px' }}>
          <div style={{ display: 'flex', gap: '2rem' }}>
            <label
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '8px',
                cursor: isFeatureCheckboxDisabled ? 'not-allowed' : 'pointer',
                fontSize: '0.9rem',
                fontWeight: 500,
                color: isFeatureCheckboxDisabled ? '#9CA3AF' : 'inherit',
              }}
            >
              <input
                type="checkbox"
                checked={formData.is_featured ?? false}
                disabled={isFeatureCheckboxDisabled}
                onChange={(e) => setFormData({ ...formData, is_featured: e.target.checked })}
              />
              Feature on Home Page
            </label>
            <label style={{ display: 'flex', alignItems: 'center', gap: '8px', cursor: 'pointer', fontSize: '0.9rem', fontWeight: 500 }}>
              <input
                type="checkbox"
                checked={formData.is_published ?? true}
                onChange={(e) => setFormData({ ...formData, is_published: e.target.checked })}
              />
              Published
            </label>
          </div>

          {isFeatureCheckboxDisabled && (
            <p style={{ margin: 0, fontSize: '0.78rem', color: '#D97706', lineHeight: 1.4 }}>
              Featured slots full ({featuredCount}/5). Unfeature an existing featured project to feature this project.
            </p>
          )}
        </div>
      </FormDrawer>

      {/* Confirmation Modal for Delete */}
      <ConfirmModal
        isOpen={deleteModalOpen}
        title="Delete Project?"
        message={`Are you sure you want to permanently delete "${projectToDelete?.title}"? This change will be recorded in the audit log and removed from public snapshots.`}
        confirmLabel="Delete Project"
        isProcessing={isDeleting}
        onConfirm={handleConfirmDelete}
        onCancel={() => setDeleteModalOpen(false)}
      />
    </div>
  );
};
