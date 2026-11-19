import React, { useState } from 'react';
import { Plus, Edit, Trash2, GraduationCap, Calendar } from 'lucide-react';
import { EducationItem } from '../../../types/cms';
import { Button } from '../../../components/Button';
import { FormDrawer } from '../components/FormDrawer';
import { ConfirmModal } from '../components/ConfirmModal';
import { BulletListInput } from '../components/BulletListInput';

interface EducationSectionProps {
  educations: EducationItem[];
  isLoading: boolean;
  onSaveEducation: (data: Partial<EducationItem>, isNew: boolean) => Promise<void>;
  onDeleteEducation: (id: string) => Promise<void>;
}

const emptyEducation: Partial<EducationItem> = {
  degree: '',
  field: '',
  institution: '',
  period: '',
  grade: '',
  details: [],
  display_order: 0,
  is_published: true,
};

export const EducationSection: React.FC<EducationSectionProps> = ({
  educations,
  isLoading,
  onSaveEducation,
  onDeleteEducation,
}) => {
  const [drawerOpen, setDrawerOpen] = useState(false);
  const [isNew, setIsNew] = useState(true);
  const [formData, setFormData] = useState<Partial<EducationItem>>(emptyEducation);
  const [isSaving, setIsSaving] = useState(false);

  const [deleteModalOpen, setDeleteModalOpen] = useState(false);
  const [itemToDelete, setItemToDelete] = useState<EducationItem | null>(null);
  const [isDeleting, setIsDeleting] = useState(false);

  const handleOpenAdd = () => {
    setIsNew(true);
    setFormData({ ...emptyEducation });
    setDrawerOpen(true);
  };

  const handleOpenEdit = (edu: EducationItem) => {
    setIsNew(false);
    setFormData({ ...edu });
    setDrawerOpen(true);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!formData.degree || !formData.institution || !formData.period) {
      alert('Please fill out Degree, Institution, and Period.');
      return;
    }

    setIsSaving(true);
    try {
      await onSaveEducation(formData, isNew);
      setDrawerOpen(false);
    } finally {
      setIsSaving(false);
    }
  };

  const handleConfirmDelete = async () => {
    if (!itemToDelete) return;
    setIsDeleting(true);
    try {
      await onDeleteEducation(itemToDelete.id);
      setDeleteModalOpen(false);
      setItemToDelete(null);
    } finally {
      setIsDeleting(false);
    }
  };

  return (
    <div className="cms-section-container">
      <div className="cms-action-bar">
        <div>
          <span style={{ fontSize: '0.9rem', color: '#6B7280' }}>
            Academic degrees, specializations, grade milestones, and coursework.
          </span>
        </div>
        <Button variant="primary" onClick={handleOpenAdd} icon={<Plus size={16} />}>
          Add Education
        </Button>
      </div>

      {isLoading ? (
        <div style={{ textAlign: 'center', padding: '3rem', color: '#6B7280' }}>Loading academic records...</div>
      ) : educations.length === 0 ? (
        <div className="admin-panel" style={{ textAlign: 'center', padding: '3rem' }}>
          <p style={{ color: '#6B7280' }}>No education records added yet.</p>
          <Button variant="outline" onClick={handleOpenAdd} icon={<Plus size={15} />}>
            Add education degree
          </Button>
        </div>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
          {educations.map((edu) => (
            <div key={edu.id} className="admin-panel" style={{ display: 'flex', justifyContent: 'space-between', gap: '1rem', alignItems: 'flex-start' }}>
              <div style={{ flex: 1 }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '4px' }}>
                  <GraduationCap size={18} color="#059669" />
                  <h3 style={{ margin: 0, fontSize: '1.1rem', fontWeight: 600 }}>{edu.degree}</h3>
                  <span style={{ color: '#6B7280' }}>in</span>
                  <span style={{ fontWeight: 500, color: '#111827' }}>{edu.field}</span>
                </div>

                <div style={{ fontSize: '0.95rem', color: '#374151', marginBottom: '6px' }}>
                  {edu.institution}
                </div>

                <div style={{ display: 'flex', gap: '16px', color: '#6B7280', fontSize: '0.85rem', marginBottom: '12px' }}>
                  <span style={{ display: 'flex', alignItems: 'center', gap: '4px' }}>
                    <Calendar size={13} /> {edu.period}
                  </span>
                  {edu.grade && (
                    <span style={{ fontWeight: 600, color: '#059669' }}>
                      Grade: {edu.grade}
                    </span>
                  )}
                </div>

                {edu.details && edu.details.length > 0 && (
                  <ul style={{ margin: 0, paddingLeft: '1rem', fontSize: '0.85rem', color: '#4B5563' }}>
                    {edu.details.map((d, dIdx) => (
                      <li key={dIdx}>{d}</li>
                    ))}
                  </ul>
                )}
              </div>

              <div style={{ display: 'flex', gap: '6px' }}>
                <button
                  type="button"
                  onClick={() => handleOpenEdit(edu)}
                  className="cms-icon-btn"
                  title="Edit education"
                >
                  <Edit size={15} />
                </button>
                <button
                  type="button"
                  onClick={() => {
                    setItemToDelete(edu);
                    setDeleteModalOpen(true);
                  }}
                  className="cms-icon-btn delete"
                  title="Delete education"
                >
                  <Trash2 size={15} />
                </button>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Drawer */}
      <FormDrawer
        isOpen={drawerOpen}
        title={isNew ? 'Add Education Record' : `Edit: ${formData.degree}`}
        isSaving={isSaving}
        onClose={() => setDrawerOpen(false)}
        onSubmit={handleSubmit}
      >
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px' }}>
          <div className="admin-form-group">
            <label className="admin-label">Degree *</label>
            <input
              type="text"
              className="admin-input"
              value={formData.degree || ''}
              onChange={(e) => setFormData({ ...formData, degree: e.target.value })}
              placeholder="e.g. B.Tech"
              required
            />
          </div>
          <div className="admin-form-group">
            <label className="admin-label">Field of Study *</label>
            <input
              type="text"
              className="admin-input"
              value={formData.field || ''}
              onChange={(e) => setFormData({ ...formData, field: e.target.value })}
              placeholder="e.g. Artificial Intelligence & Data Science"
              required
            />
          </div>
        </div>

        <div className="admin-form-group">
          <label className="admin-label">Institution / University *</label>
          <input
            type="text"
            className="admin-input"
            value={formData.institution || ''}
            onChange={(e) => setFormData({ ...formData, institution: e.target.value })}
            placeholder="e.g. Anna University"
            required
          />
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px' }}>
          <div className="admin-form-group">
            <label className="admin-label">Period *</label>
            <input
              type="text"
              className="admin-input"
              value={formData.period || ''}
              onChange={(e) => setFormData({ ...formData, period: e.target.value })}
              placeholder="e.g. 2022 — 2026"
              required
            />
          </div>
          <div className="admin-form-group">
            <label className="admin-label">Grade / GPA</label>
            <input
              type="text"
              className="admin-input"
              value={formData.grade || ''}
              onChange={(e) => setFormData({ ...formData, grade: e.target.value })}
              placeholder="e.g. CGPA 8.7 / 10"
            />
          </div>
        </div>

        <BulletListInput
          label="Coursework / Honors / Key Highlights"
          bullets={formData.details || []}
          onChange={(details) => setFormData({ ...formData, details })}
          placeholder="e.g. Core Coursework: Advanced Deep Learning, Distributed Systems, Computer Vision..."
          helperText="Each highlight bullet can be directly edited, reordered with up/down arrows, or deleted."
        />
      </FormDrawer>

      <ConfirmModal
        isOpen={deleteModalOpen}
        title="Delete Education Record?"
        message={`Delete "${itemToDelete?.degree} at ${itemToDelete?.institution}"?`}
        confirmLabel="Delete Record"
        isProcessing={isDeleting}
        onConfirm={handleConfirmDelete}
        onCancel={() => setDeleteModalOpen(false)}
      />
    </div>
  );
};
