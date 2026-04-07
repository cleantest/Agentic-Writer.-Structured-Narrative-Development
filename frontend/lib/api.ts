import {
  GenerateOutlineRequest,
  GenerateOutlineResponse,
  GenerateSceneRequest,
  GenerateSceneResponse,
  ReviseSceneRequest,
  ReviseSceneResponse,
} from '@/types/story';
import type { AuthTokenResponse, AuthUser, LoginRequest, RegisterRequest } from '@/types/auth';
import { getAccessToken } from '@/lib/authStorage';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000';

export class APIRequestError extends Error {
  status: number;

  constructor(message: string, status: number) {
    super(message);
    this.name = 'APIRequestError';
    this.status = status;
  }
}

type FetchOptions = RequestInit & { skipAuth?: boolean; timeoutMs?: number };
const DEFAULT_REQUEST_TIMEOUT_MS = 60000;

async function apiFetch<T>(endpoint: string, options: FetchOptions = {}): Promise<T> {
  const url = `${API_BASE_URL}${endpoint}`;
  const { skipAuth, timeoutMs, ...init } = options;

  const headers: Record<string, string> = {
    'Content-Type': 'application/json',
    ...(init.headers as Record<string, string>),
  };

  if (!skipAuth) {
    const token = getAccessToken();
    if (token) headers['Authorization'] = `Bearer ${token}`;
  }

  const controller = new AbortController();
  const timeout = setTimeout(
    () => controller.abort(),
    timeoutMs ?? DEFAULT_REQUEST_TIMEOUT_MS
  );

  try {
    const response = await fetch(url, { ...init, headers, signal: controller.signal });
    if (!response.ok) {
      let errorMessage = `API request failed: ${response.statusText}`;
      try {
        const errorData: { detail?: string | { msg: string }[] } = await response.json();
        const d = errorData.detail;
        if (typeof d === 'string') errorMessage = d;
        else if (Array.isArray(d)) errorMessage = d.map((x) => x.msg || JSON.stringify(x)).join(' ');
      } catch {}
      throw new APIRequestError(errorMessage, response.status);
    }
    return await response.json();
  } catch (error) {
    if (error instanceof APIRequestError) throw error;
    if (error instanceof DOMException && error.name === 'AbortError') {
      throw new APIRequestError('Request timed out. Please check backend/Mongo connection.', 0);
    }
    throw new APIRequestError(
      `Network error: ${error instanceof Error ? error.message : 'Unknown error'}`,
      0,
    );
  } finally {
    clearTimeout(timeout);
  }
}

export async function checkHealth(): Promise<{ status: string }> {
  return apiFetch<{ status: string }>('/health', { method: 'GET', skipAuth: true });
}

export async function authRegister(body: RegisterRequest): Promise<AuthTokenResponse> {
  return apiFetch<AuthTokenResponse>('/auth/register', {
    method: 'POST',
    body: JSON.stringify(body),
    skipAuth: true,
    timeoutMs: 120000,
  });
}

export async function authLogin(body: LoginRequest): Promise<AuthTokenResponse> {
  return apiFetch<AuthTokenResponse>('/auth/login', {
    method: 'POST',
    body: JSON.stringify(body),
    skipAuth: true,
    timeoutMs: 120000,
  });
}

export async function authMe(): Promise<AuthUser> {
  return apiFetch<AuthUser>('/auth/me', { method: 'GET' });
}

export async function generateOutline(request: GenerateOutlineRequest): Promise<GenerateOutlineResponse> {
  return apiFetch<GenerateOutlineResponse>('/generate/outline', {
    method: 'POST',
    body: JSON.stringify(request),
  });
}

export async function generateScene(request: GenerateSceneRequest): Promise<GenerateSceneResponse> {
  return apiFetch<GenerateSceneResponse>('/generate/scene', {
    method: 'POST',
    body: JSON.stringify(request),
  });
}

export async function reviseScene(request: ReviseSceneRequest): Promise<ReviseSceneResponse> {
  return apiFetch<ReviseSceneResponse>('/revise/scene', {
    method: 'POST',
    body: JSON.stringify(request),
  });
}
