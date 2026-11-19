import React, { useState } from 'react';
import { Plus, Edit, Trash2, ExternalLink } from 'lucide-react';
import { SocialLinkItem } from '../../../types/cms';
import { Button } from '../../../components/Button';
import { FormDrawer } from '../components/FormDrawer';
import { ConfirmModal } from '../components/ConfirmModal';

interface SocialLinksSectionProps {
  links: SocialLinkItem[];
  isLoading: boolean;
  onSaveLink: (data: Partial<SocialLinkItem>, isNew: boolean) => Promise<void>;
  onDeleteLink: (id: string) => Promise<void>;
}

const emptyLink: Partial<SocialLinkItem> = {
  platform: '',
  url: '',
  icon_name: 'Github',
  label: '',
  display_order: 0,
};

export const SocialLinksSection: React.FC<SocialLinksSectionProps> = ({
  links,
  isLoading,
  onSaveLink,
  onDeleteLink,
}) => {
  const [drawerOpen, setDrawerOpen] = useState(false);
  const [isNew, setIsNew] = useState(true);
  const [formData, setFormData] = useState<Partial<SocialLinkItem>>(emptyLink);
  const [isSaving, setIsSaving] = useState(false);

  const [deleteModalOpen, setDeleteModalOpen] = useState(false);
  const [itemToDelete, setItemToDelete] = useState<SocialLinkItem | null>(null);
  const [isDeleting, setIsDeleting] = useState(false);

  const handleOpenAdd = () => {
    setIsNew(true);
    setFormData({ ...emptyLink, display_order: links.length + 1 });
    setDrawerOpen(true);
  };

  const handleOpenEdit = (item: SocialLinkItem) => {
    setIsNew(false);
    setFormData({ ...item });
    setDrawerOpen(true);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!formData.platform || !formData.url) {
      alert('Platform and URL are required.');
      return;
    }

    setIsSaving(true);
    try {
      await onSaveLink(formData, isNew);
      setDrawerOpen(false);
    } finally {
      setIsSaving(false);
    }
  };

  const handleConfirmDelete = async () => {
    if (!itemToDelete) return;
    setIsDeleting(true);
    try {
      await onDeleteLink(itemToDelete.id);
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
            External profiles, social accounts, and direct communication channels.
          </span>
        </div>
        <Button variant="primary" onClick={handleOpenAdd} icon={<Plus size={16} />}>
          Add Social Link
        </Button>
      </div>

      {isLoading ? (
        <div style={{ textAlign: 'center', padding: '3rem', color: '#6B7280' }}>Loading social links...</div>
      ) : links.length === 0 ? (
        <div className="admin-panel" style={{ textAlign: 'center', padding: '3rem' }}>
          <p style={{ color: '#6B7280' }}>No social links configured yet.</p>
          <Button variant="outline" onClick={handleOpenAdd} icon={<Plus size={15} />}>
            Add link
          </Button>
        </div>
      ) : (
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(320px, 1fr))', gap: '16px' }}>
          {links.map((link) => (
            <div key={link.id} className="admin-panel" style={{ padding: '16px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <div>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <span style={{ fontWeight: 600, fontSize: '1rem', color: '#111827' }}>{link.platform}</span>
                  {link.label && (
                    <span style={{ fontSize: '0.75rem', color: '#6B7280', backgroundColor: '#F3F4F6', padding: '2px 8px', borderRadius: '4px' }}>
                      {link.label}
                    </span>
                  )}
                </div>
                <a
                  href={link.url}
                  target="_blank"
                  rel="noopener noreferrer"
                  style={{ fontSize: '0.8rem', color: '#2563EB', textDecoration: 'none', display: 'flex', alignItems: 'center', gap: '4px', marginTop: '4px' }}
                >
                  <span style={{ maxWidth: '220px', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                    {link.url}
                  </span>
                  <ExternalLink size={12} />
                </a>
              </div>

              <div style={{ display: 'flex', gap: '6px' }}>
                <button
                  type="button"
                  onClick={() => handleOpenEdit(link)}
                  className="cms-icon-btn"
                  title="Edit link"
                >
                  <Edit size={15} />
                </button>
                <button
                  type="button"
                  onClick={() => {
                    setItemToDelete(link);
                    setDeleteModalOpen(true);
                  }}
                  className="cms-icon-btn delete"
                  title="Delete link"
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
        title={isNew ? 'Add Social Link' : `Edit: ${formData.platform}`}
        isSaving={isSaving}
        onClose={() => setDrawerOpen(false)}
        onSubmit={handleSubmit}
      >
        <div className="admin-form-group">
          <label className="admin-label">Platform Name *</label>
          <input
            type="text"
            className="admin-input"
            value={formData.platform || ''}
            onChange={(e) => setFormData({ ...formData, platform: e.target.value })}
            placeholder="e.g. GitHub, LinkedIn, Email, X..."
            required
          />
        </div>

        <div className="admin-form-group">
          <label className="admin-label">Destination URL *</label>
          <input
            type="text"
            className="admin-input"
            value={formData.url || ''}
            onChange={(e) => setFormData({ ...formData, url: e.target.value })}
            placeholder="https://... or mailto:..."
            required
          />
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px' }}>
          <div className="admin-form-group">
            <label className="admin-label">Icon Name</label>
            <select
              className="admin-input"
              value={formData.icon_name || 'Github'}
              onChange={(e) => setFormData({ ...formData, icon_name: e.target.value })}
            >
              <option value="Github">Github</option>
              <option value="Linkedin">Linkedin</option>
              <option value="Mail">Mail</option>
              <option value="Twitter">Twitter / X</option>
              <option value="Globe">Globe / Website</option>
            </select>
          </div>
          <div className="admin-form-group">
            <label className="admin-label">Display Handle / Label</label>
            <input
              type="text"
              className="admin-input"
              value={formData.label || ''}
              onChange={(e) => setFormData({ ...formData, label: e.target.value })}
              placeholder="e.g. @niteshn20"
            />
          </div>
        </div>
      </FormDrawer>

      <ConfirmModal
        isOpen={deleteModalOpen}
        title="Delete Social Link?"
        message={`Delete link to "${itemToDelete?.platform}"?`}
        confirmLabel="Delete Link"
        isProcessing={isDeleting}
        onConfirm={handleConfirmDelete}
        onCancel={() => setDeleteModalOpen(false)}
      />
    </div>
  );
};
