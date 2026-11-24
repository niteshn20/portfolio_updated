import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const OUTPUT_PATH = path.resolve(__dirname, '../src/data/portfolio-content.json');
const API_BASE_URL = (process.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000').replace(/\/+$/, '');
const ENDPOINT = `${API_BASE_URL}/api/portfolio/content`;

const REQUIRED_ENTITIES = [
  'siteSettings',
  'profile',
  'projects',
  'experiences',
  'educations',
  'skillCategories',
  'certifications',
  'socialLinks',
];

async function generateContent() {
  console.log(`[Content Generator] Attempting to fetch published content from: ${ENDPOINT}`);
  let tempPath = null;

  try {
    const controller = new AbortController();
    // 30s timeout to allow Render free tier instances to complete cold starts
    const timeout = setTimeout(() => controller.abort(), 30000);

    const response = await fetch(ENDPOINT, {
      signal: controller.signal,
      headers: { Accept: 'application/json' },
    });
    clearTimeout(timeout);

    if (!response.ok) {
      throw new Error(`HTTP ${response.status}: ${response.statusText}`);
    }

    const data = await response.json();

    // Validate all eight required entities before proceeding
    for (const entity of REQUIRED_ENTITIES) {
      if (!data[entity] || (typeof data[entity] !== 'object')) {
        throw new Error(`Payload missing or invalid required entity: '${entity}'.`);
      }
    }

    if (!data.siteSettings.heroHeadline || !data.profile.name) {
      throw new Error('Payload missing critical fields (siteSettings.heroHeadline or profile.name).');
    }

    // Write atomically using a temporary file in the same directory
    tempPath = `${OUTPUT_PATH}.tmp.${Date.now()}`;
    fs.writeFileSync(tempPath, JSON.stringify(data, null, 2), 'utf-8');
    fs.renameSync(tempPath, OUTPUT_PATH);
    console.log(`[Content Generator] SUCCESS: Atomically updated bundled snapshot at ${OUTPUT_PATH}`);
  } catch (error) {
    if (tempPath && fs.existsSync(tempPath)) {
      try {
        fs.unlinkSync(tempPath);
      } catch {
        // ignore cleanup error
      }
    }

    console.warn(`[Content Generator] WARNING: Could not fetch valid snapshot from backend (${error.message}).`);
    if (fs.existsSync(OUTPUT_PATH)) {
      console.log('[Content Generator] Retaining existing valid bundled portfolio-content.json snapshot.');
    } else {
      console.error('[Content Generator] FATAL: No existing bundled content file found.');
      process.exit(1);
    }
  }
}

generateContent();
