import { apiRequest } from '@/api/client'

export interface AuthUser {
  id: number
  email: string
  fullName: string
  role: string
  createdAt: string
  /** RBAC role keys assigned to the account (FEAT-027). */
  roles?: string[]
  /** Effective permission keys, resolved by the API from those roles. */
  permissions?: string[]
}

export interface AuthSession {
  accessToken: string
  tokenType: string
  user: AuthUser
}

export function login(email: string, password: string): Promise<AuthSession> {
  return apiRequest<AuthSession>('/api/v1/auth/login', {
    method: 'POST',
    body: { email, password },
  })
}

export function register(
  fullName: string,
  email: string,
  password: string,
): Promise<AuthSession> {
  return apiRequest<AuthSession>('/api/v1/auth/register', {
    method: 'POST',
    body: { fullName, email, password },
  })
}

export function fetchCurrentUser(): Promise<AuthUser> {
  return apiRequest<AuthUser>('/api/v1/auth/me')
}
