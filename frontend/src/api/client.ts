import { ApiError } from '../types/api';

export const BASE_URL = (import.meta.env.VITE_API_BASE_URL || '').replace(/\/+$/, '');

// Utility to read a cookie value by name from document.cookie
export function getCookie(name: string): string | null {
  if (typeof document === 'undefined') return null;
  const match = document.cookie.match(new RegExp('(^|;\\s*)(' + name + ')=([^;]*)'));
  return match ? decodeURIComponent(match[3]) : null;
}

let cachedCsrfToken: string | null = null;

export function setCachedCsrfToken(token: string | null): void {
  cachedCsrfToken = token;
}

export function getActiveCsrfToken(): string | null {
  return getCookie('csrf_token') || cachedCsrfToken;
}

interface RequestOptions extends RequestInit {
  skipCsrf?: boolean;
}

export async function apiClient<T>(endpoint: string, options: RequestOptions = {}): Promise<T> {
  const url = `${BASE_URL}${endpoint.startsWith('/') ? endpoint : `/${endpoint}`}`;
  const method = (options.method || 'GET').toUpperCase();
  const headers = new Headers(options.headers || {});

  headers.set('Accept', 'application/json');

  const isStateChanging = ['POST', 'PUT', 'DELETE', 'PATCH'].includes(method);

  // Attach CSRF token for state-changing requests unless explicitly skipped
  if (isStateChanging && !options.skipCsrf) {
    let token = getActiveCsrfToken();

    // If no token exists in cookie or cache, fetch one prior to request
    if (!token) {
      try {
        const csrfRes = await fetch(`${BASE_URL}/api/admin/auth/csrf`, {
          method: 'GET',
          headers: { Accept: 'application/json' },
          credentials: 'include',
        });
        if (csrfRes.ok) {
          const data = await csrfRes.json();
          token = data.csrf_token;
          if (token) setCachedCsrfToken(token);
        }
      } catch {
        // Fallback: proceed, server will reject if CSRF is required
      }
    }

    if (token) {
      headers.set('X-CSRF-Token', token);
    }
  }

  // Handle JSON body
  if (options.body && typeof options.body === 'object' && !(options.body instanceof FormData)) {
    headers.set('Content-Type', 'application/json');
    options.body = JSON.stringify(options.body);
  }

  const response = await fetch(url, {
    ...options,
    headers,
    credentials: 'include', // Ensure cookies are sent in both same-origin and cross-origin
  });

  const contentType = response.headers.get('content-type') || '';
  const data = contentType.includes('application/json')
    ? await response.json().catch(() => ({}))
    : await response.text();

  if (!response.ok) {
    let errorMessage = `Request failed with status ${response.status}`;
    if (typeof data === 'object' && data !== null) {
      if (typeof data.error === 'string') {
        errorMessage = data.error;
      } else if (typeof data.message === 'string') {
        errorMessage = data.message;
      } else if (typeof data.detail === 'string') {
        errorMessage = data.detail;
      } else if (Array.isArray(data.detail)) {
        errorMessage = data.detail
          .map((item: any) => {
            const field = item.loc ? item.loc.filter((x: string) => x !== 'body').join('.') : '';
            return field ? `${field}: ${item.msg}` : item.msg;
          })
          .join('; ');
      }
    } else if (typeof data === 'string' && data.length > 0) {
      errorMessage = data;
    }
    throw new ApiError(response.status, errorMessage, data);
  }

  return data as T;
}
