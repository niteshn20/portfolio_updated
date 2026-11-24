export interface ContactDraft {
  name: string;
  email: string;
  subject: string;
  message: string;
  idempotencyKey: string;
  lastSavedAt: number;
}

const DRAFT_STORAGE_KEY = 'portfolio_contact_draft_v2';
const LEGACY_STORAGE_KEY = 'portfolio_contact_draft_v1';
export const DRAFT_TTL_MS = 24 * 60 * 60 * 1000; // 24-hour expiration window

export function generateUUID(): string {
  if (typeof crypto !== 'undefined' && crypto.randomUUID) {
    return crypto.randomUUID();
  }
  // Fallback UUID v4 generator
  return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, (c) => {
    const r = (Math.random() * 16) | 0;
    const v = c === 'x' ? r : (r & 0x3) | 0x8;
    return v.toString(16);
  });
}

export const contactDraftStorage = {
  isAvailable(): boolean {
    try {
      if (typeof window === 'undefined' || !window.localStorage) return false;
      const testKey = '__contact_storage_test__';
      window.localStorage.setItem(testKey, '1');
      window.localStorage.removeItem(testKey);
      return true;
    } catch {
      return false;
    }
  },

  getDraft(): ContactDraft | null {
    if (!this.isAvailable()) return null;
    try {
      // Check modern localStorage first, fallback to legacy sessionStorage
      let serialized = window.localStorage.getItem(DRAFT_STORAGE_KEY);
      if (!serialized && typeof window.sessionStorage !== 'undefined') {
        serialized = window.sessionStorage.getItem(LEGACY_STORAGE_KEY);
      }
      if (!serialized) return null;

      const parsed = JSON.parse(serialized);
      if (typeof parsed === 'object' && parsed !== null) {
        const lastSavedAt = typeof parsed.lastSavedAt === 'number' ? parsed.lastSavedAt : 0;
        // 24-hour automatic TTL expiration check
        if (Date.now() - lastSavedAt > DRAFT_TTL_MS) {
          this.clearDraft();
          return null;
        }

        return {
          name: typeof parsed.name === 'string' ? parsed.name : '',
          email: typeof parsed.email === 'string' ? parsed.email : '',
          subject: typeof parsed.subject === 'string' ? parsed.subject : '',
          message: typeof parsed.message === 'string' ? parsed.message : '',
          idempotencyKey:
            typeof parsed.idempotencyKey === 'string' && parsed.idempotencyKey
              ? parsed.idempotencyKey
              : generateUUID(),
          lastSavedAt,
        };
      }
      return null;
    } catch {
      return null;
    }
  },

  saveDraft(data: {
    name: string;
    email: string;
    subject: string;
    message: string;
    idempotencyKey?: string;
  }): void {
    if (!this.isAvailable()) return;
    try {
      const existing = this.getDraft();
      const draft: ContactDraft = {
        name: data.name,
        email: data.email,
        subject: data.subject,
        message: data.message,
        idempotencyKey: data.idempotencyKey || existing?.idempotencyKey || generateUUID(),
        lastSavedAt: Date.now(),
      };
      window.localStorage.setItem(DRAFT_STORAGE_KEY, JSON.stringify(draft));
    } catch (e) {
      console.warn('Failed to save contact draft to localStorage:', e);
    }
  },

  clearDraft(): void {
    try {
      if (typeof window !== 'undefined') {
        if (window.localStorage) window.localStorage.removeItem(DRAFT_STORAGE_KEY);
        if (window.sessionStorage) window.sessionStorage.removeItem(LEGACY_STORAGE_KEY);
      }
    } catch {
      // Graceful error ignore on storage failure
    }
  },
};
