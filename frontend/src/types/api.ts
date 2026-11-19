export interface LoginRequest {
  username: string;
  password: string;
}

export interface LoginResponse {
  success: boolean;
  message: string;
  csrf_token: string;
}

export interface AuthMeResponse {
  authenticated: boolean;
  username?: string | null;
}

export interface CsrfResponse {
  csrf_token: string;
}

export interface MessageResponse {
  success: boolean;
  message: string;
}

export interface ServerStatsResponse {
  status: string;
  serverTime: string;
  uptime: number;
  pythonVersion: string;
  memoryUsage: {
    rss: number;
    vms: number;
  };
  features: {
    rateLimiting: boolean;
    timingSafeAuth: boolean;
    httpOnlyCookies: boolean;
    csrfProtection: boolean;
  };
}

export class ApiError extends Error {
  status: number;
  data: any;

  constructor(status: number, message: string, data?: any) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
    this.data = data;
  }
}
