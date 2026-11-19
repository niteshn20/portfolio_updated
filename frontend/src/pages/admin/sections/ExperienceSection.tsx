import React, { useState } from 'react';
import { Plus, Edit, Trash2, MapPin, Calendar, ChevronUp, ChevronDown } from 'lucide-react';
import { ExperienceItem } from '../../../types/cms';
import { Button } from '../../../components/Button';
import { FormDrawer } from '../components/FormDrawer';
import { ConfirmModal } from '../components/ConfirmModal';
import { TagInput } from '../components/TagInput';
import { BulletListInput } from '../components/BulletListInput';

interface ExperienceSectionProps {
  experiences: ExperienceItem[];
  isLoading: boolean;
  onSaveExperience: (data: Partial<ExperienceItem>, isNew: boolean) => Promise<void>;
  onDeleteExperience: (id: string) => Promise<void>;
  onReorderExperiences: (orders: { id: string; display_order: number }[]) => Promise<void>;
}

const emptyExperience: Partial<ExperienceItem> = {
  id: '',
  role: '',
  organization: '',
  location: '',
  period: '',
  description: [],
  technologies: [],
  display_order: 0,
  is_published: true,
};

export const ExperienceSection: React.FC<ExperienceSectionProps> = ({
  experiences,
  isLoading,
  onSaveExperience,
  onDeleteExperience,
  onReorderExperiences,
}) => {
  const [drawerOpen, setDrawerOpen] = useState(false);
  const [isNew, setIsNew] = useState(true);
  const [formData, setFormData] = useState<Partial<ExperienceItem>>(emptyExperience);
  const [isSaving, setIsSaving] = useState(false);

  const [deleteModalOpen, setDeleteModalOpen] = useState(false);
  const [itemToDelete, setItemToDelete] = useState<ExperienceItem | null>(null);
  const [isDeleting, setIsDeleting] = useState(false);

  const handleOpenAdd = () => {
    setIsNew(true);
    setFormData({
      ...emptyExperience,
      display_order: experiences.length + 1,
    });
    setDrawerOpen(true);
  };

  const handleOpenEdit = (exp: ExperienceItem) => {
    setIsNew(false);
    setFormData({ ...exp });
    setDrawerOpen(true);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!formData.id || !formData.role || !formData.organization || !formData.period) {
      alert('Please fill out ID, Role, Organization, and Period.');
      return;
    }

    setIsSaving(true);
    try {
      await onSaveExperience(formData, isNew);
      setDrawerOpen(false);
    } finally {
      setIsSaving(false);
    }
  };

  const handleConfirmDelete = async () => {
    if (!itemToDelete) return;
    setIsDeleting(true);
    try {
      await onDeleteExperience(itemToDelete.id);
      setDeleteModalOpen(false);
      setItemToDelete(null);
    } finally {
      setIsDeleting(false);
    }
  };

  const handleMove = async (index: number, direction: 'up' | 'down') => {
    const target = direction === 'up' ? index - 1 : index + 1;
    if (target < 0 || target >= experiences.length) return;

    const updated = [...experiences];
    const temp = updated[index];
    updated[index] = updated[target];
    updated[target] = temp;

    const orders = updated.map((e, idx) => ({ id: e.id, display_order: idx + 1 }));
    await onReorderExperiences(orders);
  };

  return (
    <div className="cms-section-container">
      <div className="cms-action-bar">
        <div>
          <span style={{ fontSize: '0.9rem', color: '#6B7280' }}>
            Chronological career appointments, research appointments, and industrial traineeships.
          </span>
        </div>
        <Button variant="primary" onClick={handleOpenAdd} icon={<Plus size={16} />}>
          Add Experience
        </Button>
      </div>

      {isLoading ? (
        <div style={{ textAlign: 'center', padding: '3rem', color: '#6B7280' }}>Loading experience entries...</div>
      ) : experiences.length === 0 ? (
        <div className="admin-panel" style={{ textAlign: 'center', padding: '3rem' }}>
          <p style={{ color: '#6B7280' }}>No experience records created yet.</p>
          <Button variant="outline" onClick={handleOpenAdd} icon={<Plus size={15} />}>
            Create your first entry
          </Button>
        </div>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
          {experiences.map((exp, idx) => (
            <div key={exp.id} className="admin-panel" style={{ display: 'flex', justifyContent: 'space-between', gap: '1rem', alignItems: 'flex-start' }}>
              <div style={{ flex: 1 }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '4px' }}>
                  <h3 style={{ margin: 0, fontSize: '1.1rem', fontWeight: 600 }}>{exp.role}</h3>
                  <span style={{ color: '#6B7280' }}>&bull;</span>
                  <span style={{ fontWeight: 500, color: '#111827' }}>{exp.organization}</span>
                </div>

                <div style={{ display: 'flex', gap: '16px', color: '#6B7280', fontSize: '0.85rem', marginBottom: '12px' }}>
                  <span style={{ display: 'flex', alignItems: 'center', gap: '4px' }}>
                    <Calendar size={13} /> {exp.period}
                  </span>
                  {exp.location && (
                    <span style={{ display: 'flex', alignItems: 'center', gap: '4px' }}>
                      <MapPin size={13} /> {exp.location}
                    </span>
                  )}
                </div>

                <ul style={{ margin: '0 0 12px 1rem', padding: 0, fontSize: '0.875rem', color: '#4B5563', lineHeight: 1.5 }}>
                  {exp.description.map((bullet, bIdx) => (
                    <li key={bIdx}>{bullet}</li>
                  ))}
                </ul>

                <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px' }}>
                  {exp.technologies.map((tech) => (
                    <span key={tech} className="tech-tag">{tech}</span>
                  ))}
                </div>
              </div>

              {/* Order and Action buttons */}
              <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'flex-end', gap: '12px' }}>
                <div className="cms-order-controls">
                  <button
                    type="button"
                    onClick={() => handleMove(idx, 'up')}
                    disabled={idx === 0}
                    className="cms-icon-btn"
                  >
                    <ChevronUp size={15} />
                  </button>
                  <span className="cms-order-num">#{exp.display_order}</span>
                  <button
                    type="button"
                    onClick={() => handleMove(idx, 'down')}
                    disabled={idx === experiences.length - 1}
                    className="cms-icon-btn"
                  >
                    <ChevronDown size={15} />
                  </button>
                </div>

                <div style={{ display: 'flex', gap: '6px' }}>
                  <button
                    type="button"
                    onClick={() => handleOpenEdit(exp)}
                    className="cms-icon-btn"
                    title="Edit experience"
                  >
                    <Edit size={15} />
                  </button>
                  <button
                    type="button"
                    onClick={() => {
                      setItemToDelete(exp);
                      setDeleteModalOpen(true);
                    }}
                    className="cms-icon-btn delete"
                    title="Delete experience"
                  >
                    <Trash2 size={15} />
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Add / Edit Drawer */}
      <FormDrawer
        isOpen={drawerOpen}
        title={isNew ? 'Add Experience Record' : `Edit: ${formData.role}`}
        isSaving={isSaving}
        onClose={() => setDrawerOpen(false)}
        onSubmit={handleSubmit}
        submitLabel={isNew ? 'Create Record' : 'Save Changes'}
      >
        <div className="admin-form-group">
          <label className="admin-label">Slug / ID *</label>
          <input
            type="text"
            className="admin-input"
            value={formData.id || ''}
            onChange={(e) => setFormData({ ...formData, id: e.target.value.toLowerCase().replace(/[^a-z0-9-]/g, '') })}
            disabled={!isNew}
            placeholder="e.g. venpep-solutions"
            required
          />
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px' }}>
          <div className="admin-form-group">
            <label className="admin-label">Role Title *</label>
            <input
              type="text"
              className="admin-input"
              value={formData.role || ''}
              onChange={(e) => setFormData({ ...formData, role: e.target.value })}
              placeholder="e.g. Software Engineer Trainee"
              required
            />
          </div>
          <div className="admin-form-group">
            <label className="admin-label">Organization / Company *</label>
            <input
              type="text"
              className="admin-input"
              value={formData.organization || ''}
              onChange={(e) => setFormData({ ...formData, organization: e.target.value })}
              placeholder="e.g. Venpep Solutions"
              required
            />
          </div>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px' }}>
          <div className="admin-form-group">
            <label className="admin-label">Period *</label>
            <input
              type="text"
              className="admin-input"
              value={formData.period || ''}
              onChange={(e) => setFormData({ ...formData, period: e.target.value })}
              placeholder="e.g. 2026 — Present"
              required
            />
          </div>
          <div className="admin-form-group">
            <label className="admin-label">Location</label>
            <input
              type="text"
              className="admin-input"
              value={formData.location || ''}
              onChange={(e) => setFormData({ ...formData, location: e.target.value })}
              placeholder="e.g. Chennai, India"
            />
          </div>
        </div>

        <BulletListInput
          label="Bullet Achievements / Responsibilities"
          bullets={formData.description || []}
          onChange={(desc) => setFormData({ ...formData, description: desc })}
          placeholder="Add achievement bullet (supports commas, formatting, and full sentences)..."
          helperText="Each bullet point can be directly edited, reordered with up/down arrows, or deleted."
        />

        <TagInput
          label="Technologies Utilized"
          tags={formData.technologies || []}
          onChange={(techs) => setFormData({ ...formData, technologies: techs })}
          placeholder="e.g. TypeScript..."
        />
      </FormDrawer>

      {/* Delete Confirmation Modal */}
      <ConfirmModal
        isOpen={deleteModalOpen}
        title="Delete Experience?"
        message={`Delete "${itemToDelete?.role} at ${itemToDelete?.organization}"?`}
        confirmLabel="Delete Record"
        isProcessing={isDeleting}
        onConfirm={handleConfirmDelete}
        onCancel={() => setDeleteModalOpen(false)}
      />
    </div>
  );
};
