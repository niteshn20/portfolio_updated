import crypto from 'node:crypto';
import dotenv from 'dotenv';

// Ensure environment variables are loaded
dotenv.config();

export interface SessionPayload {
  username: string;
  iat: number;
  exp: number;
}

const DEFAULT_SECRET = 'c8e7b4194f4a3c18b7625de02d8471c6e1a9035fd792e3458bfa792415d86214';

export function getSessionSecret(): string {
  const secret = process.env.SESSION_SECRET;
  if (!secret || secret.trim().length === 0) {
    if (process.env.NODE_ENV === 'production') {
      throw new Error('FATAL: SESSION_SECRET must be configured in production environment.');
    }
    return DEFAULT_SECRET;
  }
  return secret.trim();
}

/**
 * Timing-safe string comparison using SHA-256 digest
 * Hashing both values guarantees identical buffer lengths for crypto.timingSafeEqual,
 * eliminating both timing side-channels and length leakage.
 */
export function timingSafeCompare(input: string, expected: string): boolean {
  if (!input || !expected) {
    return false;
  }
  const hashA = crypto.createHash('sha256').update(input).digest();
  const hashB = crypto.createHash('sha256').update(expected).digest();
  return crypto.timingSafeEqual(hashA, hashB);
}

/**
 * Creates a cryptographically signed session token (HMAC-SHA256)
 */
export function createSessionToken(username: string, durationMs = 8 * 60 * 60 * 1000): string {
  const secret = getSessionSecret();
  const now = Date.now();
  const payload: SessionPayload = {
    username,
    iat: now,
    exp: now + durationMs,
  };

  const payloadString = Buffer.from(JSON.stringify(payload)).toString('base64url');
  const signature = crypto
    .createHmac('sha256', secret)
    .update(payloadString)
    .digest('base64url');

  return `${payloadString}.${signature}`;
}

/**
 * Verifies a signed session token, checking cryptographic signature and expiration.
 */
export function verifySessionToken(token: string | undefined): SessionPayload | null {
  if (!token || typeof token !== 'string') {
    return null;
  }

  const parts = token.split('.');
  if (parts.length !== 2) {
    return null;
  }

  const [payloadString, signature] = parts;
  if (!payloadString || !signature) {
    return null;
  }

  const secret = getSessionSecret();
  const expectedSignature = crypto
    .createHmac('sha256', secret)
    .update(payloadString)
    .digest('base64url');

  const sigBuffer = Buffer.from(signature);
  const expectedBuffer = Buffer.from(expectedSignature);

  if (sigBuffer.length !== expectedBuffer.length) {
    return null;
  }

  if (!crypto.timingSafeEqual(sigBuffer, expectedBuffer)) {
    return null;
  }

  try {
    const payloadJson = Buffer.from(payloadString, 'base64url').toString('utf-8');
    const payload: SessionPayload = JSON.parse(payloadJson);

    // Expiration check
    if (!payload.exp || Date.now() > payload.exp) {
      return null;
    }

    return payload;
  } catch {
    return null;
  }
}

export const COOKIE_NAME = 'admin_session';

export function getCookieOptions() {
  const isProd = process.env.NODE_ENV === 'production';
  return {
    httpOnly: true,
    secure: isProd,
    sameSite: 'strict' as const,
    maxAge: 8 * 60 * 60 * 1000, // 8 hours
    path: '/',
  };
}
