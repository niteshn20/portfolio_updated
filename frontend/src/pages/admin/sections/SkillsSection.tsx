import React, { useState } from 'react';
import { Plus, Trash2, Edit2, Check, X } from 'lucide-react';
import { CategoryWithSkills, SkillItem } from '../../../types/cms';
import { Button } from '../../../components/Button';
import { ConfirmModal } from '../components/ConfirmModal';

interface SkillsSectionProps {
  categories: CategoryWithSkills[];
  isLoading: boolean;
  onCreateCategory: (data: { id: string; title: string; description?: string }) => Promise<void>;
  onCreateSkill: (data: { category_id: string; name: string; level?: string }) => Promise<void>;
  onUpdateSkill: (id: string, data: Partial<SkillItem>) => Promise<void>;
  onDeleteSkill: (id: string) => Promise<void>;
}

export const SkillsSection: React.FC<SkillsSectionProps> = ({
  categories,
  isLoading,
  onCreateCategory,
  onCreateSkill,
  onUpdateSkill,
  onDeleteSkill,
}) => {
  // Adding skill state: category_id -> skillName
  const [activeAddCat, setActiveAddCat] = useState<string | null>(null);
  const [newSkillName, setNewSkillName] = useState('');
  const [newSkillLevel, setNewSkillLevel] = useState('Proficient');

  // New Category modal state
  const [showAddCat, setShowAddCat] = useState(false);
  const [newCatId, setNewCatId] = useState('');
  const [newCatTitle, setNewCatTitle] = useState('');
  const [newCatDesc, setNewCatDesc] = useState('');

  // Editing skill state
  const [editingSkillId, setEditingSkillId] = useState<string | null>(null);
  const [editName, setEditName] = useState('');
  const [editLevel, setEditLevel] = useState('');

  // Delete modal state
  const [skillToDelete, setSkillToDelete] = useState<SkillItem | null>(null);
  const [isDeleting, setIsDeleting] = useState(false);

  const handleSaveNewSkill = async (categoryId: string) => {
    if (!newSkillName.trim()) return;
    await onCreateSkill({
      category_id: categoryId,
      name: newSkillName.trim(),
      level: newSkillLevel,
    });
    setNewSkillName('');
    setActiveAddCat(null);
  };

  const handleSaveCategory = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newCatId || !newCatTitle) return;
    await onCreateCategory({
      id: newCatId.toLowerCase().replace(/[^a-z0-9-]/g, ''),
      title: newCatTitle,
      description: newCatDesc,
    });
    setNewCatId('');
    setNewCatTitle('');
    setNewCatDesc('');
    setShowAddCat(false);
  };

  const handleStartEdit = (skill: SkillItem) => {
    setEditingSkillId(skill.id);
    setEditName(skill.name);
    setEditLevel(skill.level || 'Proficient');
  };

  const handleSaveEdit = async (skillId: string) => {
    if (!editName.trim()) return;
    await onUpdateSkill(skillId, { name: editName.trim(), level: editLevel });
    setEditingSkillId(null);
  };

  const handleConfirmDelete = async () => {
    if (!skillToDelete) return;
    setIsDeleting(true);
    try {
      await onDeleteSkill(skillToDelete.id);
      setSkillToDelete(null);
    } finally {
      setIsDeleting(false);
    }
  };

  return (
    <div className="cms-section-container">
      {/* Action Header */}
      <div className="cms-action-bar">
        <div>
          <span style={{ fontSize: '0.9rem', color: '#6B7280' }}>
            Group technical proficiencies into distinct domains with badges.
          </span>
        </div>
        <Button variant="outline" onClick={() => setShowAddCat(!showAddCat)} icon={<Plus size={15} />}>
          {showAddCat ? 'Cancel' : 'Add Skill Category'}
        </Button>
      </div>

      {/* New Category Box */}
      {showAddCat && (
        <form onSubmit={handleSaveCategory} className="admin-panel" style={{ border: '2px solid #059669' }}>
          <div className="admin-panel-title">Add New Skill Category</div>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 2fr', gap: '12px' }}>
            <div className="admin-form-group">
              <label className="admin-label">Category Slug / ID *</label>
              <input
                type="text"
                className="admin-input"
                placeholder="e.g. cloud-infra"
                value={newCatId}
                onChange={(e) => setNewCatId(e.target.value)}
                required
              />
            </div>
            <div className="admin-form-group">
              <label className="admin-label">Category Title *</label>
              <input
                type="text"
                className="admin-input"
                placeholder="e.g. Cloud Infrastructure & DevOps"
                value={newCatTitle}
                onChange={(e) => setNewCatTitle(e.target.value)}
                required
              />
            </div>
          </div>
          <div className="admin-form-group" style={{ marginTop: '12px' }}>
            <label className="admin-label">Description</label>
            <input
              type="text"
              className="admin-input"
              placeholder="Brief description of this capability domain..."
              value={newCatDesc}
              onChange={(e) => setNewCatDesc(e.target.value)}
            />
          </div>
          <div style={{ marginTop: '16px', display: 'flex', justifyContent: 'flex-end', gap: '8px' }}>
            <Button variant="outline" type="button" onClick={() => setShowAddCat(false)}>Cancel</Button>
            <Button variant="primary" type="submit">Create Category</Button>
          </div>
        </form>
      )}

      {/* Categories & Skills Grid */}
      {isLoading ? (
        <div style={{ textAlign: 'center', padding: '3rem', color: '#6B7280' }}>Loading skills from database...</div>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
          {categories.map((cat) => (
            <div key={cat.id} className="admin-panel">
              <div className="admin-panel-title">
                <div>
                  <span>{cat.title}</span>
                  <span style={{ fontSize: '0.8rem', fontWeight: 400, color: '#6B7280', marginLeft: '10px' }}>
                    ({cat.skills.length} skills)
                  </span>
                </div>
                <Button
                  variant="outline"
                  onClick={() => setActiveAddCat(activeAddCat === cat.id ? null : cat.id)}
                  icon={<Plus size={13} />}
                >
                  Add Skill
                </Button>
              </div>

              {cat.description && (
                <p style={{ fontSize: '0.85rem', color: '#6B7280', marginTop: '-8px', marginBottom: '1rem' }}>
                  {cat.description}
                </p>
              )}

              {/* Inline Add Skill Box */}
              {activeAddCat === cat.id && (
                <div
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    gap: '8px',
                    padding: '10px',
                    backgroundColor: '#F3F4F6',
                    borderRadius: '8px',
                    marginBottom: '1rem',
                  }}
                >
                  <input
                    type="text"
                    className="admin-input"
                    placeholder="Skill name (e.g. PyTorch)..."
                    value={newSkillName}
                    onChange={(e) => setNewSkillName(e.target.value)}
                    style={{ flex: 2, padding: '0.5rem 0.75rem' }}
                    autoFocus
                  />
                  <select
                    className="admin-input"
                    value={newSkillLevel}
                    onChange={(e) => setNewSkillLevel(e.target.value)}
                    style={{ flex: 1, padding: '0.5rem' }}
                  >
                    <option value="Proficient">Proficient</option>
                    <option value="Advanced">Advanced</option>
                    <option value="Expert">Expert</option>
                  </select>
                  <Button variant="primary" onClick={() => handleSaveNewSkill(cat.id)}>
                    Add
                  </Button>
                  <Button variant="outline" onClick={() => setActiveAddCat(null)}>
                    Cancel
                  </Button>
                </div>
              )}

              {/* Skill Badges */}
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px' }}>
                {cat.skills.map((skill) => {
                  const isEditing = editingSkillId === skill.id;
                  if (isEditing) {
                    return (
                      <div
                        key={skill.id}
                        style={{
                          display: 'inline-flex',
                          alignItems: 'center',
                          gap: '6px',
                          padding: '4px 8px',
                          backgroundColor: '#FEF3C7',
                          border: '1px solid #F59E0B',
                          borderRadius: '8px',
                        }}
                      >
                        <input
                          type="text"
                          value={editName}
                          onChange={(e) => setEditName(e.target.value)}
                          style={{
                            border: '1px solid #D97706',
                            borderRadius: '4px',
                            padding: '2px 6px',
                            fontSize: '0.85rem',
                          }}
                        />
                        <button
                          type="button"
                          onClick={() => handleSaveEdit(skill.id)}
                          className="cms-icon-btn"
                          title="Save"
                        >
                          <Check size={14} color="#059669" />
                        </button>
                        <button
                          type="button"
                          onClick={() => setEditingSkillId(null)}
                          className="cms-icon-btn"
                          title="Cancel"
                        >
                          <X size={14} />
                        </button>
                      </div>
                    );
                  }

                  return (
                    <div
                      key={skill.id}
                      style={{
                        display: 'inline-flex',
                        alignItems: 'center',
                        gap: '6px',
                        padding: '6px 12px',
                        backgroundColor: '#FFFFFF',
                        border: '1px solid #E5E7EB',
                        borderRadius: '9999px',
                        fontSize: '0.85rem',
                        fontWeight: 500,
                        boxShadow: '0 1px 3px rgba(0,0,0,0.03)',
                      }}
                    >
                      <span>{skill.name}</span>
                      {skill.level && (
                        <span style={{ fontSize: '0.7rem', color: '#6B7280' }}>
                          &bull; {skill.level}
                        </span>
                      )}
                      <button
                        type="button"
                        onClick={() => handleStartEdit(skill)}
                        style={{
                          background: 'none',
                          border: 'none',
                          cursor: 'pointer',
                          padding: '2px',
                          color: '#9CA3AF',
                          display: 'flex',
                        }}
                        title="Edit skill"
                      >
                        <Edit2 size={11} />
                      </button>
                      <button
                        type="button"
                        onClick={() => setSkillToDelete(skill)}
                        style={{
                          background: 'none',
                          border: 'none',
                          cursor: 'pointer',
                          padding: '2px',
                          color: '#DC2626',
                          display: 'flex',
                        }}
                        title="Delete skill"
                      >
                        <Trash2 size={11} />
                      </button>
                    </div>
                  );
                })}
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Delete Confirmation Modal */}
      <ConfirmModal
        isOpen={Boolean(skillToDelete)}
        title="Delete Skill?"
        message={`Delete "${skillToDelete?.name}" from this skill category?`}
        confirmLabel="Delete Skill"
        isProcessing={isDeleting}
        onConfirm={handleConfirmDelete}
        onCancel={() => setSkillToDelete(null)}
      />
    </div>
  );
};
