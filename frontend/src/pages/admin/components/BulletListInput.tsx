import React, { useState } from 'react';
import { Plus, Trash2, ChevronUp, ChevronDown } from 'lucide-react';
import { Button } from '../../../components/Button';

interface BulletListInputProps {
  label: string;
  bullets: string[];
  onChange: (updatedBullets: string[]) => void;
  placeholder?: string;
  helperText?: string;
}

export const BulletListInput: React.FC<BulletListInputProps> = ({
  label,
  bullets = [],
  onChange,
  placeholder = 'Add new bullet point...',
  helperText,
}) => {
  const [newBullet, setNewBullet] = useState('');

  const handleAdd = () => {
    const trimmed = newBullet.trim();
    if (!trimmed) return;
    onChange([...bullets, trimmed]);
    setNewBullet('');
  };

  const handleUpdate = (index: number, value: string) => {
    const updated = [...bullets];
    updated[index] = value;
    onChange(updated);
  };

  const handleRemove = (index: number) => {
    onChange(bullets.filter((_, i) => i !== index));
  };

  const handleMove = (index: number, direction: 'up' | 'down') => {
    const target = direction === 'up' ? index - 1 : index + 1;
    if (target < 0 || target >= bullets.length) return;
    const updated = [...bullets];
    const temp = updated[index];
    updated[index] = updated[target];
    updated[target] = temp;
    onChange(updated);
  };

  return (
    <div className="admin-form-group" style={{ marginBottom: '16px' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '8px' }}>
        <label className="admin-label" style={{ margin: 0, fontWeight: 600 }}>
          {label} ({bullets.length})
        </label>
      </div>

      {/* Existing Bullets List (Editable In-Place) */}
      {bullets.length > 0 && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', marginBottom: '10px' }}>
          {bullets.map((bullet, idx) => (
            <div
              key={idx}
              style={{
                display: 'flex',
                gap: '8px',
                alignItems: 'flex-start',
                backgroundColor: 'var(--bg-secondary)',
                padding: '6px 8px',
                borderRadius: 'var(--radius-sm)',
                border: '1px solid var(--border-light)',
              }}
            >
              <span
                style={{
                  color: 'var(--text-muted, #6B7280)',
                  fontSize: '0.85rem',
                  fontWeight: 600,
                  paddingTop: '6px',
                  minWidth: '20px',
                  userSelect: 'none',
                }}
              >
                {idx + 1}.
              </span>
              <textarea
                className="admin-input"
                rows={2}
                value={bullet}
                onChange={(e) => handleUpdate(idx, e.target.value)}
                placeholder={`Bullet ${idx + 1}...`}
                style={{
                  flex: 1,
                  resize: 'vertical',
                  fontSize: '0.875rem',
                  lineHeight: '1.4',
                  backgroundColor: '#FFFFFF',
                }}
              />
              <div style={{ display: 'flex', flexDirection: 'column', gap: '2px' }}>
                <button
                  type="button"
                  onClick={() => handleMove(idx, 'up')}
                  disabled={idx === 0}
                  className="cms-icon-btn"
                  title="Move bullet up"
                  style={{ opacity: idx === 0 ? 0.3 : 1 }}
                >
                  <ChevronUp size={13} />
                </button>
                <button
                  type="button"
                  onClick={() => handleMove(idx, 'down')}
                  disabled={idx === bullets.length - 1}
                  className="cms-icon-btn"
                  title="Move bullet down"
                  style={{ opacity: idx === bullets.length - 1 ? 0.3 : 1 }}
                >
                  <ChevronDown size={13} />
                </button>
              </div>
              <button
                type="button"
                onClick={() => handleRemove(idx)}
                className="cms-icon-btn delete"
                title="Delete bullet"
                style={{ marginTop: '2px' }}
              >
                <Trash2 size={15} />
              </button>
            </div>
          ))}
        </div>
      )}

      {/* New Bullet Quick-Add */}
      <div style={{ display: 'flex', gap: '8px', alignItems: 'flex-start' }}>
        <textarea
          className="admin-input"
          rows={2}
          value={newBullet}
          onChange={(e) => setNewBullet(e.target.value)}
          placeholder={placeholder}
          onKeyDown={(e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
              e.preventDefault();
              handleAdd();
            }
          }}
          style={{ flex: 1, resize: 'vertical', fontSize: '0.875rem', lineHeight: '1.4' }}
        />
        <Button
          type="button"
          variant="outline"
          onClick={handleAdd}
          icon={<Plus size={15} />}
          disabled={!newBullet.trim()}
        >
          Add
        </Button>
      </div>
      {helperText && (
        <p className="admin-helper-text" style={{ marginTop: '6px', fontSize: '0.8rem', color: '#6B7280' }}>
          {helperText}
        </p>
      )}
    </div>
  );
};
