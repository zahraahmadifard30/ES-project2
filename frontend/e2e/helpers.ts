import { expect, type APIRequestContext, type Page } from '@playwright/test'

export const API_URL = 'http://127.0.0.1:8001'

export const ACCOUNTS = {
  admin: { email: 'admin@example.com', password: 'admin12345' },
  staff: { email: 'reza@example.com', password: 'password123' },
  member: { email: 'sara@example.com', password: 'password123' },
}

/** Fill the login form and wait for the role-based redirect to finish. */
export async function login(page: Page, email: string, password: string): Promise<void> {
  await page.goto('/login')
  await page.getByLabel('ایمیل', { exact: true }).fill(email)
  await page.getByLabel('رمز عبور', { exact: true }).fill(password)
  await page.getByRole('button', { name: 'ورود', exact: true }).click()
}

/** Log in through the API and return the access token (for direct 403 checks). */
export async function apiLogin(
  request: APIRequestContext,
  email: string,
  password: string,
): Promise<string> {
  const response = await request.post(`${API_URL}/api/v1/auth/login`, {
    data: { email, password },
  })
  expect(response.status(), `login ${email}`).toBe(200)
  const body = (await response.json()) as { accessToken: string }
  return body.accessToken
}

export function authHeaders(token: string): Record<string, string> {
  return { Authorization: `Bearer ${token}` }
}
