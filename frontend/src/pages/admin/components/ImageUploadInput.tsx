import React, { useState, useRef } from 'react';
import {
  UploadCloud,
  ImageOff,
  RefreshCw,
  Trash2,
  Link as LinkIcon,
  AlertCircle,
} from 'lucide-react';
import { adminApi } from '../../../api/adminApi';

interface ImageUploadInputProps {
  label: string;
  value: string;
  onChange: (val: string) => void;
  folder?: 'projects' | 'profile' | 'settings';
  placeholder?: string;
  defaultPlaceholder?: string;
  helperText?: string;
}

const MAX_FILE_SIZE_BYTES = 5 * 1024 * 1024; // 5 MB
const ACCEPTED_EXTENSIONS = ['.png', '.jpg', '.jpeg', '.webp', '.svg'];

export const ImageUploadInput: React.FC<ImageUploadInputProps> = ({
  label,
  value,
  onChange,
  folder = 'projects',
  placeholder = '/images/projects/sample.svg or https://...',
  defaultPlaceholder = '/images/projects/placeholder.svg',
  helperText,
}) => {
  const [activeTab, setActiveTab] = useState<'upload' | 'url'>('upload');
  const [isDragging, setIsDragging] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const [uploadError, setUploadError] = useState<string | null>(null);
  const [hasImageError, setHasImageError] = useState(false);
  const [localPreview, setLocalPreview] = useState<string | null>(null);

  const fileInputRef = useRef<HTMLInputElement>(null);

  // Validate file client-side before sending
  const validateFile = (file: File): string | null => {
    const ext = '.' + file.name.split('.').pop()?.toLowerCase();
    if (!ACCEPTED_EXTENSIONS.includes(ext)) {
      return `Unsupported file format. Please upload PNG, JPG, WebP, or SVG.`;
    }
    if (file.size > MAX_FILE_SIZE_BYTES) {
      const sizeMb = (file.size / (1024 * 1024)).toFixed(1);
      return `File size (${sizeMb} MB) exceeds the maximum allowed 5 MB limit.`;
    }
    return null;
  };

  const handleUploadFile = async (file: File) => {
    setUploadError(null);
    const errorMsg = validateFile(file);
    if (errorMsg) {
      setUploadError(errorMsg);
      return;
    }

    // Instant local preview
    const previewUrl = URL.createObjectURL(file);
    setLocalPreview(previewUrl);
    setHasImageError(false);
    setIsUploading(true);

    try {
      const res = await adminApi.uploadMedia(file, folder);
      onChange(res.url);
      setLocalPreview(null);
    } catch (err: any) {
      setUploadError(err.message || 'Image upload failed. Please try again.');
      setLocalPreview(null);
    } finally {
      setIsUploading(false);
      if (fileInputRef.current) {
        fileInputRef.current.value = '';
      }
    }
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = e.target.files;
    if (files && files.length > 0) {
      handleUploadFile(files[0]);
    }
  };

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(true);
  };

  const handleDragLeave = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(false);
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(false);

    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      handleUploadFile(e.dataTransfer.files[0]);
    }
  };

  const handleRemove = () => {
    setUploadError(null);
    setLocalPreview(null);
    onChange(defaultPlaceholder);
  };

  const displayUrl = localPreview || value;
  const isCustomImage = value && value !== defaultPlaceholder;

  const getSourceBadge = () => {
    if (!value) return null;
    if (value.includes('r2.dev') || value.includes('r2.cloudflarestorage.com') || value.includes('pub-')) {
      return <span className="cms-badge-source cloud">Cloudflare R2</span>;
    }
    if (value.startsWith('/images/uploads/')) {
      return <span className="cms-badge-source local">Local Dev Storage</span>;
    }
    if (value.startsWith('/images/')) {
      return <span className="cms-badge-source bundled">Bundled Asset</span>;
    }
    if (value.startsWith('http')) {
      return <span className="cms-badge-source external">External URL</span>;
    }
    return null;
  };

  return (
    <div className="image-upload-wrapper">
      {/* Label and Tab Switcher */}
      <div className="image-upload-header">
        <label className="admin-label">{label}</label>
        <div className="image-tab-pills">
          <button
            type="button"
            className={`image-tab-pill ${activeTab === 'upload' ? 'active' : ''}`}
            onClick={() => {
              setActiveTab('upload');
              setUploadError(null);
            }}
          >
            <UploadCloud size={13} />
            <span>Upload File</span>
          </button>
          <button
            type="button"
            className={`image-tab-pill ${activeTab === 'url' ? 'active' : ''}`}
            onClick={() => {
              setActiveTab('url');
              setUploadError(null);
            }}
          >
            <LinkIcon size={13} />
            <span>Direct URL</span>
          </button>
        </div>
      </div>

      {helperText && (
        <p style={{ fontSize: '0.8rem', color: '#6B7280', margin: '-4px 0 8px 0' }}>{helperText}</p>
      )}

      {/* Tab 1: Drag & Drop Upload Zone */}
      {activeTab === 'upload' && (
        <div>
          <input
            ref={fileInputRef}
            type="file"
            accept=".png,.jpg,.jpeg,.webp,.svg"
            onChange={handleFileChange}
            style={{ display: 'none' }}
          />

          <div
            className={`image-dropzone ${isDragging ? 'dragging' : ''} ${isUploading ? 'uploading' : ''}`}
            onDragOver={handleDragOver}
            onDragLeave={handleDragLeave}
            onDrop={handleDrop}
            onClick={() => !isUploading && fileInputRef.current?.click()}
            role="button"
            tabIndex={0}
            onKeyDown={(e) => {
              if (e.key === 'Enter' || e.key === ' ') {
                e.preventDefault();
                fileInputRef.current?.click();
              }
            }}
          >
            {isUploading ? (
              <div className="dropzone-content uploading">
                <RefreshCw size={24} className="spin-icon" color="#059669" />
                <span className="dropzone-primary-text">Uploading to Cloudflare R2...</span>
                <span className="dropzone-sub-text">Validating MIME types & sanitizing SVG</span>
              </div>
            ) : (
              <div className="dropzone-content">
                <div className="dropzone-icon-bubble">
                  <UploadCloud size={20} color="#059669" />
                </div>
                <div className="dropzone-text-group">
                  <span className="dropzone-primary-text">
                    <strong>Click to browse</strong> or drag & drop image here
                  </span>
                  <span className="dropzone-sub-text">
                    Supports PNG, JPG, JPEG, WebP, SVG (Max 5 MB)
                  </span>
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Tab 2: Manual URL Entry */}
      {activeTab === 'url' && (
        <div style={{ marginTop: '4px' }}>
          <input
            type="text"
            className="admin-input"
            value={value}
            onChange={(e) => {
              setHasImageError(false);
              onChange(e.target.value);
            }}
            placeholder={placeholder}
          />
        </div>
      )}

      {/* Inline Error Notice */}
      {uploadError && (
        <div className="image-error-notice">
          <AlertCircle size={15} color="#DC2626" />
          <span>{uploadError}</span>
        </div>
      )}

      {/* Active Asset Preview Card */}
      {displayUrl && (
        <div className="image-preview-card">
          <div className="image-preview-thumbnail">
            {!hasImageError ? (
              <img
                src={displayUrl}
                alt="Asset preview"
                onError={() => setHasImageError(true)}
                onLoad={() => setHasImageError(false)}
              />
            ) : (
              <ImageOff size={22} color="#9CA3AF" />
            )}
          </div>

          <div className="image-preview-details">
            <div className="image-preview-top-row">
              <span className="image-url-text" title={displayUrl}>
                {displayUrl}
              </span>
              {getSourceBadge()}
            </div>

            <div className="image-preview-actions">
              <button
                type="button"
                className="image-action-btn"
                onClick={() => fileInputRef.current?.click()}
                disabled={isUploading}
              >
                <RefreshCw size={13} />
                <span>Replace</span>
              </button>

              {isCustomImage && (
                <button
                  type="button"
                  className="image-action-btn delete"
                  onClick={handleRemove}
                  disabled={isUploading}
                  title="Reset to default placeholder"
                >
                  <Trash2 size={13} />
                  <span>Remove</span>
                </button>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default ImageUploadInput;
