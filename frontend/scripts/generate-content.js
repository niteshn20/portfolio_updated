import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const OUTPUT_PATH = path.resolve(__dirname, '../src/data/portfolio-content.json');
const API_BASE_URL = (process.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000').replace(/\/+$/, '');
const ENDPOINT = `${API_BASE_URL}/api/portfolio/content`;

async function generateContent() {
  console.log(`[Content Generator] Attempting to fetch published content from: ${ENDPOINT}`);

  try {
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 10000); // 10s timeout

    const response = await fetch(ENDPOINT, {
      signal: controller.signal,
      headers: { Accept: 'application/json' },
    });
    clearTimeout(timeout);

    if (!response.ok) {
      throw new Error(`HTTP ${response.status}: ${response.statusText}`);
    }

    const data = await response.json();

    // Validate essential fields before overwriting
    if (!data.projects || !data.profile || !data.siteSettings) {
      throw new Error('Received payload missing required root keys.');
    }

    fs.writeFileSync(OUTPUT_PATH, JSON.stringify(data, null, 2), 'utf-8');
    console.log(`[Content Generator] SUCCESS: Updated bundled snapshot at ${OUTPUT_PATH}`);
  } catch (error) {
    console.warn(`[Content Generator] WARNING: Could not fetch from backend (${error.message}).`);
    if (fs.existsSync(OUTPUT_PATH)) {
      console.log('[Content Generator] Using existing bundled portfolio-content.json snapshot.');
    } else {
      console.error('[Content Generator] FATAL: No existing bundled content file found.');
      process.exit(1);
    }
  }
}

generateContent();
