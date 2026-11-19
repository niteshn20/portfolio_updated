import React, { useState } from 'react';
import { Plus, Edit, Trash2, Award, Calendar, ChevronUp, ChevronDown } from 'lucide-react';
import { CertificationItem } from '../../../types/cms';
import { Button } from '../../../components/Button';
import { FormDrawer } from '../components/FormDrawer';
import { ConfirmModal } from '../components/ConfirmModal';

interface CertificationsSectionProps {
  certifications: CertificationItem[];
  isLoading: boolean;
  onSaveCertification: (data: Partial<CertificationItem>, isNew: boolean) => Promise<void>;
  onDeleteCertification: (id: string) => Promise<void>;
  onReorderCertifications: (orders: { id: string; display_order: number }[]) => Promise<void>;
}

const emptyCert: Partial<CertificationItem> = {
  id: '',
  title: '',
  issuer: '',
  date: '',
  type: 'Award',
  description: '',
  display_order: 0,
  is_published: true,
};

export const CertificationsSection: React.FC<CertificationsSectionProps> = ({
  certifications,
  isLoading,
  onSaveCertification,
  onDeleteCertification,
  onReorderCertifications,
}) => {
  const [drawerOpen, setDrawerOpen] = useState(false);
  const [isNew, setIsNew] = useState(true);
  const [formData, setFormData] = useState<Partial<CertificationItem>>(emptyCert);
  const [isSaving, setIsSaving] = useState(false);

  const [deleteModalOpen, setDeleteModalOpen] = useState(false);
  const [itemToDelete, setItemToDelete] = useState<CertificationItem | null>(null);
  const [isDeleting, setIsDeleting] = useState(false);

  const handleOpenAdd = () => {
    setIsNew(true);
    setFormData({ ...emptyCert, display_order: certifications.length + 1 });
    setDrawerOpen(true);
  };

  const handleOpenEdit = (cert: CertificationItem) => {
    setIsNew(false);
    setFormData({ ...cert });
    setDrawerOpen(true);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!formData.id || !formData.title || !formData.issuer || !formData.date) {
      alert('Please fill out all required fields (ID, Title, Issuer, Date).');
      return;
    }

    setIsSaving(true);
    try {
      await onSaveCertification(formData, isNew);
      setDrawerOpen(false);
    } finally {
      setIsSaving(false);
    }
  };

  const handleConfirmDelete = async () => {
    if (!itemToDelete) return;
    setIsDeleting(true);
    try {
      await onDeleteCertification(itemToDelete.id);
      setDeleteModalOpen(false);
      setItemToDelete(null);
    } finally {
      setIsDeleting(false);
    }
  };

  const handleMove = async (index: number, direction: 'up' | 'down') => {
    const target = direction === 'up' ? index - 1 : index + 1;
    if (target < 0 || target >= certifications.length) return;

    const updated = [...certifications];
    const temp = updated[index];
    updated[index] = updated[target];
    updated[target] = temp;

    const orders = updated.map((c, idx) => ({ id: c.id, display_order: idx + 1 }));
    await onReorderCertifications(orders);
  };

  return (
    <div className="cms-section-container">
      <div className="cms-action-bar">
        <div>
          <span style={{ fontSize: '0.9rem', color: '#6B7280' }}>
            Technical symposium awards, hackathon prizes, and accredited industry credentials.
          </span>
        </div>
        <Button variant="primary" onClick={handleOpenAdd} icon={<Plus size={16} />}>
          Add Certification
        </Button>
      </div>

      {isLoading ? (
        <div style={{ textAlign: 'center', padding: '3rem', color: '#6B7280' }}>Loading certifications...</div>
      ) : certifications.length === 0 ? (
        <div className="admin-panel" style={{ textAlign: 'center', padding: '3rem' }}>
          <p style={{ color: '#6B7280' }}>No credentials or awards listed yet.</p>
          <Button variant="outline" onClick={handleOpenAdd} icon={<Plus size={15} />}>
            Add first certification
          </Button>
        </div>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
          {certifications.map((cert, idx) => (
            <div key={cert.id} className="admin-panel" style={{ display: 'flex', justifyContent: 'space-between', gap: '1rem', alignItems: 'center' }}>
              <div style={{ flex: 1 }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '4px' }}>
                  <Award size={18} color="#D97706" />
                  <h3 style={{ margin: 0, fontSize: '1.05rem', fontWeight: 600 }}>{cert.title}</h3>
                  <span className="cms-badge-action" style={{ backgroundColor: '#FEF3C7', color: '#92400E' }}>
                    {cert.type}
                  </span>
                </div>

                <div style={{ display: 'flex', gap: '16px', color: '#6B7280', fontSize: '0.85rem' }}>
                  <span>Issuer: <strong style={{ color: '#374151' }}>{cert.issuer}</strong></span>
                  <span style={{ display: 'flex', alignItems: 'center', gap: '4px' }}>
                    <Calendar size={13} /> {cert.date}
                  </span>
                </div>

                {cert.description && (
                  <p style={{ margin: '8px 0 0 0', fontSize: '0.85rem', color: '#4B5563' }}>
                    {cert.description}
                  </p>
                )}
              </div>

              {/* Order and Actions */}
              <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                <div className="cms-order-controls">
                  <button
                    type="button"
                    onClick={() => handleMove(idx, 'up')}
                    disabled={idx === 0}
                    className="cms-icon-btn"
                  >
                    <ChevronUp size={15} />
                  </button>
                  <span className="cms-order-num">#{cert.display_order}</span>
                  <button
                    type="button"
                    onClick={() => handleMove(idx, 'down')}
                    disabled={idx === certifications.length - 1}
                    className="cms-icon-btn"
                  >
                    <ChevronDown size={15} />
                  </button>
                </div>

                <button
                  type="button"
                  onClick={() => handleOpenEdit(cert)}
                  className="cms-icon-btn"
                  title="Edit certification"
                >
                  <Edit size={15} />
                </button>
                <button
                  type="button"
                  onClick={() => {
                    setItemToDelete(cert);
                    setDeleteModalOpen(true);
                  }}
                  className="cms-icon-btn delete"
                  title="Delete certification"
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
        title={isNew ? 'Add Certification / Award' : `Edit: ${formData.title}`}
        isSaving={isSaving}
        onClose={() => setDrawerOpen(false)}
        onSubmit={handleSubmit}
      >
        <div className="admin-form-group">
          <label className="admin-label">Slug / ID *</label>
          <input
            type="text"
            className="admin-input"
            value={formData.id || ''}
            onChange={(e) => setFormData({ ...formData, id: e.target.value.toLowerCase().replace(/[^a-z0-9-]/g, '') })}
            disabled={!isNew}
            placeholder="e.g. zenfox-paper-1st"
            required
          />
        </div>

        <div className="admin-form-group">
          <label className="admin-label">Title / Distinction *</label>
          <input
            type="text"
            className="admin-input"
            value={formData.title || ''}
            onChange={(e) => setFormData({ ...formData, title: e.target.value })}
            placeholder="e.g. 1st Place — ZENFOX'25 National Research Symposium"
            required
          />
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px' }}>
          <div className="admin-form-group">
            <label className="admin-label">Issuing Body / Institution *</label>
            <input
              type="text"
              className="admin-input"
              value={formData.issuer || ''}
              onChange={(e) => setFormData({ ...formData, issuer: e.target.value })}
              placeholder="e.g. Sri Venkateswaraa College of Engineering"
              required
            />
          </div>
          <div className="admin-form-group">
            <label className="admin-label">Date *</label>
            <input
              type="text"
              className="admin-input"
              value={formData.date || ''}
              onChange={(e) => setFormData({ ...formData, date: e.target.value })}
              placeholder="e.g. 2025"
              required
            />
          </div>
        </div>

        <div className="admin-form-group">
          <label className="admin-label">Credential Type</label>
          <select
            className="admin-input"
            value={formData.type || 'Award'}
            onChange={(e) => setFormData({ ...formData, type: e.target.value })}
          >
            <option value="Award">Award / Competition Win</option>
            <option value="Certification">Industry Certification</option>
            <option value="Fellowship">Fellowship / Research</option>
            <option value="Honor">Academic Honor</option>
          </select>
        </div>

        <div className="admin-form-group">
          <label className="admin-label">Description / Summary</label>
          <textarea
            className="admin-input"
            rows={3}
            value={formData.description || ''}
            onChange={(e) => setFormData({ ...formData, description: e.target.value })}
            placeholder="Paper topic, symposium tier, achievement details..."
          />
        </div>
      </FormDrawer>

      <ConfirmModal
        isOpen={deleteModalOpen}
        title="Delete Certification?"
        message={`Delete "${itemToDelete?.title}"?`}
        confirmLabel="Delete Record"
        isProcessing={isDeleting}
        onConfirm={handleConfirmDelete}
        onCancel={() => setDeleteModalOpen(false)}
      />
    </div>
  );
};
