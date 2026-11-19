import express from 'express';
import cookieParser from 'cookie-parser';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import dotenv from 'dotenv';
import { adminRouter } from './router';

dotenv.config();

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const app = express();
const PORT = process.env.PORT || 3001;

// Body & Cookie parsing
app.use(express.json());
app.use(cookieParser());

// Mount Admin API router
app.use('/api/admin', adminRouter);

// In production, serve frontend build from dist
const distPath = path.resolve(__dirname, '../dist');
app.use(express.static(distPath));

// Fallback to SPA index.html for client-side routing
app.get('*', (_req, res) => {
  res.sendFile(path.join(distPath, 'index.html'));
});

// Start listening if run directly
if (process.env.NODE_ENV !== 'test') {
  app.listen(PORT, () => {
    console.log(`[Admin Auth Server] Listening on http://localhost:${PORT}`);
  });
}

export default app;
