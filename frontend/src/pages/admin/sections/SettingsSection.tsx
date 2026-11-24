import React, { useState, useEffect } from 'react';
import { Save, Plus, Trash2, Globe } from 'lucide-react';
import { SiteSettingsData } from '../../../types/cms';
import { Button } from '../../../components/Button';
import { AVAILABILITY_STATUSES, getStatusMeta } from '../../../utils/status';

interface SettingsSectionProps {
  settings: SiteSettingsData | null;
  isLoading: boolean;
  onSaveSettings: (data: Partial<SiteSettingsData>) => Promise<void>;
}

export const SettingsSection: React.FC<SettingsSectionProps> = ({
  settings,
  isLoading,
  onSaveSettings,
}) => {
  const [formData, setFormData] = useState<Partial<SiteSettingsData>>({});
  const [isSaving, setIsSaving] = useState(false);

  useEffect(() => {
    if (settings) {
      setFormData({ ...settings });
    }
  }, [settings]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsSaving(true);
    try {
      await onSaveSettings(formData);
    } finally {
      setIsSaving(false);
    }
  };

  const handleAddStat = () => {
    const current = formData.stats || [];
    setFormData({
      ...formData,
      stats: [...current, { number: '100%', label: 'Metric Label' }],
    });
  };

  const handleUpdateStat = (idx: number, field: 'number' | 'label', val: string) => {
    const current = [...(formData.stats || [])];
    current[idx] = { ...current[idx], [field]: val };
    setFormData({ ...formData, stats: current });
  };

  const handleRemoveStat = (idx: number) => {
    const current = (formData.stats || []).filter((_, i) => i !== idx);
    setFormData({ ...formData, stats: current });
  };

  if (isLoading && !settings) {
    return <div style={{ textAlign: 'center', padding: '3rem', color: '#6B7280' }}>Loading site settings...</div>;
  }

  return (
    <form onSubmit={handleSubmit} className="cms-section-container">
      <div className="cms-action-bar">
        <div>
          <span style={{ fontSize: '0.9rem', color: '#6B7280' }}>
            Hero section headline, call-to-action routing, metric statistics, and SEO metadata.
          </span>
        </div>
        <Button type="submit" variant="primary" disabled={isSaving} icon={<Save size={16} />}>
          {isSaving ? 'Saving Settings...' : 'Save Settings'}
        </Button>
      </div>

      {/* Hero Headline & Subtitle */}
      <div className="admin-panel">
        <div className="admin-panel-title">Hero Section Copy</div>

        {/* Professional Availability Status */}
        <div className="admin-form-group" style={{ marginBottom: '16px' }}>
          <label className="admin-label">Professional Availability Status *</label>
          <div style={{ display: 'flex', alignItems: 'center', gap: '16px', flexWrap: 'wrap' }}>
            <select
              className="admin-input"
              value={formData.availability_status || 'Available'}
              onChange={(e) => setFormData({ ...formData, availability_status: e.target.value })}
              style={{ maxWidth: '320px', cursor: 'pointer' }}
            >
              {AVAILABILITY_STATUSES.map((st) => (
                <option key={st} value={st}>
                  {st}
                </option>
              ))}
            </select>

            {/* Live Indicator Preview */}
            <div
              className="hero-pill-badge"
              style={{ margin: 0, padding: '0.45rem 1rem', display: 'inline-flex' }}
              title="Live Homepage Hero Indicator Preview"
            >
              <span
                className={`hero-pill-indicator ${getStatusMeta(formData.availability_status).cssClass}`}
                aria-hidden="true"
              />
              <span>{getStatusMeta(formData.availability_status).label}</span>
            </div>
          </div>
          <p className="admin-helper-text" style={{ marginTop: '6px' }}>
            Controls the interactive indicator dot, color, and work status label displayed at the top of your homepage hero.
          </p>
        </div>

        <div className="admin-form-group">
          <label className="admin-label">Hero Headline *</label>
          <input
            type="text"
            className="admin-input"
            value={formData.hero_headline || ''}
            onChange={(e) => setFormData({ ...formData, hero_headline: e.target.value })}
            placeholder="e.g. Machine Learning & Intelligent Systems Engineer"
            required
          />
        </div>

        <div className="admin-form-group" style={{ marginTop: '12px' }}>
          <label className="admin-label">Hero Subtitle</label>
          <textarea
            className="admin-input"
            rows={2}
            value={formData.hero_subtitle || ''}
            onChange={(e) => setFormData({ ...formData, hero_subtitle: e.target.value })}
            placeholder="High-level engineering value proposition..."
          />
        </div>

        <div className="admin-form-group" style={{ marginTop: '12px' }}>
          <label className="admin-label">Supporting Text</label>
          <input
            type="text"
            className="admin-input"
            value={formData.supporting_text || ''}
            onChange={(e) => setFormData({ ...formData, supporting_text: e.target.value })}
            placeholder="Educational degree or current appointment highlight..."
          />
        </div>
      </div>

      {/* CTAs & Navigation */}
      <div className="admin-panel">
        <div className="admin-panel-title">Call To Action Routing</div>

        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
          <div className="admin-form-group">
            <label className="admin-label">Primary CTA Label</label>
            <input
              type="text"
              className="admin-input"
              value={formData.cta_primary_text || ''}
              onChange={(e) => setFormData({ ...formData, cta_primary_text: e.target.value })}
            />
          </div>
          <div className="admin-form-group">
            <label className="admin-label">Primary CTA Destination Link</label>
            <input
              type="text"
              className="admin-input"
              value={formData.cta_primary_link || ''}
              onChange={(e) => setFormData({ ...formData, cta_primary_link: e.target.value })}
            />
          </div>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px', marginTop: '12px' }}>
          <div className="admin-form-group">
            <label className="admin-label">Secondary CTA Label</label>
            <input
              type="text"
              className="admin-input"
              value={formData.cta_secondary_text || ''}
              onChange={(e) => setFormData({ ...formData, cta_secondary_text: e.target.value })}
            />
          </div>
          <div className="admin-form-group">
            <label className="admin-label">Secondary CTA Destination Link</label>
            <input
              type="text"
              className="admin-input"
              value={formData.cta_secondary_link || ''}
              onChange={(e) => setFormData({ ...formData, cta_secondary_link: e.target.value })}
            />
          </div>
        </div>
      </div>

      {/* Metrics Counters */}
      <div className="admin-panel">
        <div className="admin-panel-title">
          <span>Hero Metric Statistics ({formData.stats?.length || 0})</span>
          <Button type="button" variant="outline" onClick={handleAddStat} icon={<Plus size={14} />}>
            Add Metric
          </Button>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(240px, 1fr))', gap: '12px' }}>
          {(formData.stats || []).map((st, idx) => (
            <div key={idx} style={{ padding: '12px', border: '1px solid #EBEBEB', borderRadius: '8px', backgroundColor: '#F9FAFB' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '6px' }}>
                <span style={{ fontSize: '0.75rem', fontWeight: 600, color: '#6B7280' }}>Metric #{idx + 1}</span>
                <button
                  type="button"
                  onClick={() => handleRemoveStat(idx)}
                  className="cms-icon-btn delete"
                  title="Remove metric"
                >
                  <Trash2 size={13} />
                </button>
              </div>

              <input
                type="text"
                className="admin-input"
                style={{ marginBottom: '6px', fontWeight: 700 }}
                value={st.number}
                onChange={(e) => handleUpdateStat(idx, 'number', e.target.value)}
                placeholder="e.g. 96.8%"
              />
              <input
                type="text"
                className="admin-input"
                value={st.label}
                onChange={(e) => handleUpdateStat(idx, 'label', e.target.value)}
                placeholder="e.g. Model Accuracy"
              />
            </div>
          ))}
        </div>
      </div>

      {/* SEO Preview Box */}
      <div className="admin-panel">
        <div className="admin-panel-title">
          <span style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Globe size={18} color="#2563EB" />
            <span>Search Engine Result Preview</span>
          </span>
        </div>

        <div style={{ padding: '16px', backgroundColor: '#FFFFFF', border: '1px solid #E5E7EB', borderRadius: '8px', maxWidth: '580px' }}>
          <div style={{ fontSize: '0.85rem', color: '#202124', marginBottom: '2px' }}>https://nitesh.dev</div>
          <div style={{ fontSize: '1.2rem', color: '#1A0DAB', fontWeight: 500, lineHeight: 1.3 }}>
            {formData.hero_headline || 'Nitesh — Machine Learning Engineer'}
          </div>
          <div style={{ fontSize: '0.85rem', color: '#4D5156', marginTop: '4px', lineHeight: 1.4 }}>
            {formData.hero_subtitle || 'Building high-performance predictive systems, Retrieval-Augmented Generation architectures, and embedded edge intelligence.'}
          </div>
        </div>
      </div>
    </form>
  );
};
