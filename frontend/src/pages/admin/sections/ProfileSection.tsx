import React, { useState, useEffect } from 'react';
import { Plus, Trash2, Save } from 'lucide-react';
import { ProfileData } from '../../../types/cms';
import { Button } from '../../../components/Button';
import { TagInput } from '../components/TagInput';
import { ImageUploadInput } from '../components/ImageUploadInput';

interface ProfileSectionProps {
  profile: ProfileData | null;
  isLoading: boolean;
  onSaveProfile: (data: Partial<ProfileData>) => Promise<void>;
}

export const ProfileSection: React.FC<ProfileSectionProps> = ({
  profile,
  isLoading,
  onSaveProfile,
}) => {
  const [formData, setFormData] = useState<Partial<ProfileData>>({});
  const [isSaving, setIsSaving] = useState(false);

  useEffect(() => {
    if (profile) {
      setFormData({ ...profile });
    }
  }, [profile]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsSaving(true);
    try {
      await onSaveProfile(formData);
    } finally {
      setIsSaving(false);
    }
  };

  const handleAddBioParagraph = () => {
    const current = formData.bio_paragraphs || [];
    setFormData({ ...formData, bio_paragraphs: [...current, ''] });
  };

  const handleUpdateBioParagraph = (idx: number, val: string) => {
    const current = [...(formData.bio_paragraphs || [])];
    current[idx] = val;
    setFormData({ ...formData, bio_paragraphs: current });
  };

  const handleRemoveBioParagraph = (idx: number) => {
    const current = (formData.bio_paragraphs || []).filter((_, i) => i !== idx);
    setFormData({ ...formData, bio_paragraphs: current });
  };

  const handleAddPillar = () => {
    const current = formData.technical_pillars || [];
    setFormData({
      ...formData,
      technical_pillars: [...current, { title: 'New Pillar', body: '' }],
    });
  };

  const handleUpdatePillar = (idx: number, field: 'title' | 'body', val: string) => {
    const current = [...(formData.technical_pillars || [])];
    current[idx] = { ...current[idx], [field]: val };
    setFormData({ ...formData, technical_pillars: current });
  };

  const handleRemovePillar = (idx: number) => {
    const current = (formData.technical_pillars || []).filter((_, i) => i !== idx);
    setFormData({ ...formData, technical_pillars: current });
  };

  if (isLoading && !profile) {
    return <div style={{ textAlign: 'center', padding: '3rem', color: '#6B7280' }}>Loading profile information...</div>;
  }

  return (
    <form onSubmit={handleSubmit} className="cms-section-container">
      {/* Top Save Action Bar */}
      <div className="cms-action-bar">
        <div>
          <span style={{ fontSize: '0.9rem', color: '#6B7280' }}>
            All edits update PostgreSQL and regenerate the static public snapshot.
          </span>
        </div>
        <Button type="submit" variant="primary" disabled={isSaving} icon={<Save size={16} />}>
          {isSaving ? 'Saving Profile...' : 'Save Profile Changes'}
        </Button>
      </div>

      {/* Basic Identity Card */}
      <div className="admin-panel">
        <div className="admin-panel-title">Basic Information</div>
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
          <div className="admin-form-group">
            <label className="admin-label">Full Name *</label>
            <input
              type="text"
              className="admin-input"
              value={formData.name || ''}
              onChange={(e) => setFormData({ ...formData, name: e.target.value })}
              required
            />
          </div>
          <div className="admin-form-group">
            <label className="admin-label">Professional Role / Title *</label>
            <input
              type="text"
              className="admin-input"
              value={formData.role || ''}
              onChange={(e) => setFormData({ ...formData, role: e.target.value })}
              required
            />
          </div>
        </div>

        <div className="admin-form-group" style={{ marginTop: '16px' }}>
          <label className="admin-label">Hero Headline *</label>
          <input
            type="text"
            className="admin-input"
            value={formData.headline || ''}
            onChange={(e) => setFormData({ ...formData, headline: e.target.value })}
            placeholder="e.g. Bridging Algorithmic Theory and Production Software Engineering"
            required
          />
        </div>

        <div style={{ marginTop: '16px' }}>
          <ImageUploadInput
            label="Profile Monochrome Portrait Image"
            value={formData.image_url || ''}
            onChange={(url) => setFormData({ ...formData, image_url: url })}
            folder="profile"
            defaultPlaceholder="/images/about/profile-monochrome.svg"
            helperText="Upload your portrait or avatar. Stored on Cloudflare R2."
          />
        </div>
      </div>

      {/* Bio Paragraphs */}
      <div className="admin-panel">
        <div className="admin-panel-title">
          <span>About Bio Paragraphs</span>
          <Button type="button" variant="outline" onClick={handleAddBioParagraph} icon={<Plus size={14} />}>
            Add Paragraph
          </Button>
        </div>

        <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
          {(formData.bio_paragraphs || []).map((para, idx) => (
            <div key={idx} style={{ display: 'flex', gap: '8px', alignItems: 'flex-start' }}>
              <textarea
                className="admin-input"
                rows={3}
                value={para}
                onChange={(e) => handleUpdateBioParagraph(idx, e.target.value)}
                placeholder={`Paragraph ${idx + 1}...`}
              />
              <button
                type="button"
                onClick={() => handleRemoveBioParagraph(idx)}
                className="cms-icon-btn delete"
                title="Remove paragraph"
              >
                <Trash2 size={16} />
              </button>
            </div>
          ))}
        </div>
      </div>

      {/* Technical Pillars */}
      <div className="admin-panel">
        <div className="admin-panel-title">
          <span>Technical Pillars</span>
          <Button type="button" variant="outline" onClick={handleAddPillar} icon={<Plus size={14} />}>
            Add Pillar
          </Button>
        </div>

        <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
          {(formData.technical_pillars || []).map((pillar, idx) => (
            <div key={idx} style={{ padding: '16px', border: '1px solid #EBEBEB', borderRadius: '8px', position: 'relative' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '8px' }}>
                <span style={{ fontWeight: 600, fontSize: '0.85rem', color: '#374151' }}>Pillar #{idx + 1}</span>
                <button
                  type="button"
                  onClick={() => handleRemovePillar(idx)}
                  className="cms-icon-btn delete"
                  title="Remove pillar"
                >
                  <Trash2 size={14} />
                </button>
              </div>

              <div className="admin-form-group">
                <input
                  type="text"
                  className="admin-input"
                  value={pillar.title}
                  onChange={(e) => handleUpdatePillar(idx, 'title', e.target.value)}
                  placeholder="Pillar title (e.g. Machine Learning & Statistical Generalization)"
                  style={{ marginBottom: '8px' }}
                />
                <textarea
                  className="admin-input"
                  rows={2}
                  value={pillar.body}
                  onChange={(e) => handleUpdatePillar(idx, 'body', e.target.value)}
                  placeholder="Pillar explanation and methodologies..."
                />
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Interests */}
      <div className="admin-panel">
        <TagInput
          label="Research & Engineering Interests"
          tags={formData.interests || []}
          onChange={(newTags) => setFormData({ ...formData, interests: newTags })}
          placeholder="Type interest e.g. TinyML and press Enter..."
        />
      </div>
    </form>
  );
};
