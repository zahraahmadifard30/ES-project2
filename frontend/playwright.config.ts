import { defineConfig, devices } from '@playwright/test'

const API_PORT = 8001
const WEB_PORT = 5175

// ADR-0016: the backend and the dev server start on dedicated ports with a
// throwaway database, so the normal dev setup (8000 / 5174 / dev.db) is safe.
export default defineConfig({
  testDir: './e2e',
  fullyParallel: false,
  workers: 1,
  retries: 0,
  timeout: 30_000,
  expect: { timeout: 10_000 },
  reporter: [['list'], ['html', { outputFolder: 'e2e-report', open: 'never' }]],
  use: {
    baseURL: `http://127.0.0.1:${WEB_PORT}`,
    trace: 'retain-on-failure',
    screenshot: 'only-on-failure',
  },
  projects: [
    {
      name: 'chromium',
      use: {
        ...devices['Desktop Chrome'],
        // The Playwright browser CDN is blocked on some networks; use the
        // installed browser by default. Override with E2E_BROWSER=chromium
        // once `npx playwright install chromium` has succeeded.
        channel: process.env.E2E_BROWSER === 'chromium' ? undefined : (process.env.E2E_CHANNEL ?? 'chrome'),
      },
    },
  ],
  webServer: [
    {
      command: 'node e2e/start-backend.mjs',
      url: `http://127.0.0.1:${API_PORT}/health/ready`,
      reuseExistingServer: false,
      timeout: 60_000,
      stdout: 'pipe',
      stderr: 'pipe',
    },
    {
      command: `npm run dev -- --port ${WEB_PORT} --strictPort`,
      url: `http://127.0.0.1:${WEB_PORT}`,
      reuseExistingServer: false,
      timeout: 60_000,
      env: { VITE_API_URL: `http://127.0.0.1:${API_PORT}` },
    },
  ],
})
