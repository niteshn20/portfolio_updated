export const DEFAULT_PROJECT_CATEGORIES = [
  'AI / ML',
  'Generative AI',
  'Software Development',
  'Embedded Systems',
] as const;

export type DefaultProjectCategory = (typeof DEFAULT_PROJECT_CATEGORIES)[number];

/**
 * Trims leading/trailing whitespace and collapses internal multiple spaces into one.
 */
export function sanitizeCategoryName(name: string | null | undefined): string {
  if (!name) return '';
  return name.trim().replace(/\s+/g, ' ');
}

/**
 * Validates a category name according to schema rules (2 to 100 characters).
 */
export function validateCategoryName(name: string | null | undefined): {
  valid: boolean;
  sanitized: string;
  error?: string;
} {
  const sanitized = sanitizeCategoryName(name);
  if (!sanitized) {
    return { valid: false, sanitized: '', error: 'Category name cannot be empty.' };
  }
  if (sanitized.length < 2) {
    return { valid: false, sanitized, error: 'Category name must be at least 2 characters long.' };
  }
  if (sanitized.length > 100) {
    return { valid: false, sanitized, error: 'Category name cannot exceed 100 characters.' };
  }
  return { valid: true, sanitized };
}

/**
 * Matches an input string against existing categories case-insensitively.
 * If a match exists, returns the existing canonical display name.
 * Otherwise, returns the sanitized input.
 */
export function resolveCanonicalCategory(
  input: string | null | undefined,
  existingCategories: readonly string[] | string[]
): string {
  const sanitized = sanitizeCategoryName(input);
  if (!sanitized) return '';

  const lower = sanitized.toLowerCase();
  const match = existingCategories.find((cat) => cat.trim().toLowerCase() === lower);
  return match ? match.trim() : sanitized;
}

/**
 * Returns a deduplicated array of categories, matching case-insensitively.
 * Preserves the canonical casing of the first matching entry found.
 */
export function getUniqueCategories(categories: (string | null | undefined)[]): string[] {
  const map = new Map<string, string>(); // lower -> canonical display

  for (const cat of categories) {
    const sanitized = sanitizeCategoryName(cat);
    if (!sanitized) continue;

    const lower = sanitized.toLowerCase();
    if (!map.has(lower)) {
      map.set(lower, sanitized);
    }
  }

  return Array.from(map.values());
}
