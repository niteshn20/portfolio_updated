/**
 * Centralized dynamic admin route configuration.
 * Resolves and normalizes the route path configured via VITE_ADMIN_PATH.
 *
 * Examples:
 *   VITE_ADMIN_PATH="/nitesh"   -> "/nitesh"
 *   VITE_ADMIN_PATH="admin/"    -> "/admin"
 *   undefined                   -> "/admin"
 */
export function normalizeAdminPath(rawPath?: string): string {
  if (!rawPath || typeof rawPath !== 'string') {
    return '/admin';
  }

  let cleaned = rawPath.trim();
  if (cleaned.length === 0) {
    return '/admin';
  }

  // Ensure leading slash
  if (!cleaned.startsWith('/')) {
    cleaned = '/' + cleaned;
  }

  // Strip trailing slashes unless it's just "/"
  while (cleaned.length > 1 && cleaned.endsWith('/')) {
    cleaned = cleaned.slice(0, -1);
  }

  return cleaned;
}

export const ADMIN_BASE_PATH = normalizeAdminPath(import.meta.env.VITE_ADMIN_PATH);
export const ADMIN_LOGIN_PATH = ADMIN_BASE_PATH;
export const ADMIN_DASHBOARD_PATH = `${ADMIN_BASE_PATH}/dashboard`;
