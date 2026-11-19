import { Request, Response, NextFunction } from 'express';
import { verifySessionToken, COOKIE_NAME, SessionPayload } from './auth';

export interface AuthenticatedRequest extends Request {
  user?: SessionPayload;
}

// In-memory sliding-window rate limiter for login
interface RateLimitRecord {
  attempts: number;
  resetTime: number;
}

const loginAttempts = new Map<string, RateLimitRecord>();
const MAX_ATTEMPTS = 5;
const WINDOW_MS = 15 * 60 * 1000; // 15 minutes

export function checkLoginRateLimit(ip: string): { allowed: boolean; retryAfterMs: number } {
  const now = Date.now();
  const record = loginAttempts.get(ip);

  if (!record || now > record.resetTime) {
    return { allowed: true, retryAfterMs: 0 };
  }

  if (record.attempts >= MAX_ATTEMPTS) {
    return { allowed: false, retryAfterMs: record.resetTime - now };
  }

  return { allowed: true, retryAfterMs: 0 };
}

export function recordFailedLoginAttempt(ip: string): void {
  const now = Date.now();
  const record = loginAttempts.get(ip);

  if (!record || now > record.resetTime) {
    loginAttempts.set(ip, {
      attempts: 1,
      resetTime: now + WINDOW_MS,
    });
  } else {
    record.attempts += 1;
  }
}

export function clearLoginRateLimit(ip: string): void {
  loginAttempts.delete(ip);
}

/**
 * Middleware ensuring incoming requests hold a valid HttpOnly session cookie
 */
export function requireAuth(req: AuthenticatedRequest, res: Response, next: NextFunction): void {
  const token = req.cookies?.[COOKIE_NAME];
  const payload = verifySessionToken(token);

  if (!payload) {
    res.status(401).json({ error: 'Unauthorized. Invalid or expired session.' });
    return;
  }

  req.user = payload;
  next();
}
