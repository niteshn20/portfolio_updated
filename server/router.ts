import { Router, Request, Response } from 'express';
import {
  timingSafeCompare,
  createSessionToken,
  verifySessionToken,
  COOKIE_NAME,
  getCookieOptions,
} from './auth';
import {
  checkLoginRateLimit,
  recordFailedLoginAttempt,
  clearLoginRateLimit,
  requireAuth,
  AuthenticatedRequest,
} from './middleware';

export const adminRouter = Router();

/**
 * POST /api/admin/auth/login
 * Validates credentials exclusively against server-side environment variables.
 */
adminRouter.post('/auth/login', (req: Request, res: Response) => {
  const clientIp = (req.headers['x-forwarded-for'] as string) || req.socket.remoteAddress || '127.0.0.1';

  // 1. Rate limiting check
  const rateLimit = checkLoginRateLimit(clientIp);
  if (!rateLimit.allowed) {
    const minutesRemaining = Math.ceil(rateLimit.retryAfterMs / 60000);
    res.status(429).json({
      error: `Too many failed attempts. Account temporarily locked for ${minutesRemaining} minutes.`,
    });
    return;
  }

  // 2. Validate payload
  const { username, password } = req.body || {};
  if (!username || !password || typeof username !== 'string' || typeof password !== 'string') {
    res.status(400).json({ error: 'Username and password are required.' });
    return;
  }

  // 3. Obtain server credentials exclusively from process.env
  const configuredUser = process.env.ADMIN_USERNAME;
  const configuredPass = process.env.ADMIN_PASSWORD;

  if (!configuredUser || !configuredPass) {
    // Server configuration error - do not reveal details to client
    res.status(500).json({ error: 'Server authentication configuration error.' });
    return;
  }

  // 4. Timing-safe comparison
  const userMatches = timingSafeCompare(username.trim(), configuredUser.trim());
  const passMatches = timingSafeCompare(password, configuredPass);

  if (userMatches && passMatches) {
    // Success: Clear failed rate limit attempts
    clearLoginRateLimit(clientIp);

    // Issue secure session token and set HttpOnly cookie
    const token = createSessionToken(configuredUser);
    res.cookie(COOKIE_NAME, token, getCookieOptions());

    res.status(200).json({
      success: true,
      message: 'Authenticated successfully',
    });
    return;
  }

  // Failure: Record failed attempt and return exact generic error
  recordFailedLoginAttempt(clientIp);
  res.status(401).json({
    error: 'Wrong username or password.',
  });
});

/**
 * GET /api/admin/auth/me
 * Checks if current request carries a valid session
 */
adminRouter.get('/auth/me', (req: Request, res: Response) => {
  const token = req.cookies?.[COOKIE_NAME];
  const payload = verifySessionToken(token);

  if (!payload) {
    res.status(401).json({ authenticated: false });
    return;
  }

  res.status(200).json({
    authenticated: true,
    username: payload.username,
  });
});

/**
 * POST /api/admin/auth/logout
 * Invalidates session by clearing HttpOnly cookie
 */
adminRouter.post('/auth/logout', (_req: Request, res: Response) => {
  res.clearCookie(COOKIE_NAME, {
    httpOnly: true,
    sameSite: 'strict',
    path: '/',
  });

  res.status(200).json({
    success: true,
    message: 'Logged out successfully',
  });
});

/**
 * GET /api/admin/stats
 * Protected endpoint returning portfolio statistics for the CMS
 */
adminRouter.get('/stats', requireAuth, (_req: AuthenticatedRequest, res: Response) => {
  res.status(200).json({
    status: 'online',
    serverTime: new Date().toISOString(),
    uptime: process.uptime(),
    nodeVersion: process.version,
    memoryUsage: process.memoryUsage(),
    features: {
      rateLimiting: true,
      timingSafeAuth: true,
      httpOnlyCookies: true,
    },
  });
});
