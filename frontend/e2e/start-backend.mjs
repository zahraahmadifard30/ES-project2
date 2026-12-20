// Starts a throwaway FastAPI backend for the Playwright run (ADR-0016).
// It uses its own database file (backend/e2e.db) so dev.db stays untouched.
import { spawn } from 'node:child_process'
import { rmSync } from 'node:fs'
import { dirname, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

const here = dirname(fileURLToPath(import.meta.url))
const backendDir = resolve(here, '../../backend')
const dbFile = resolve(backendDir, 'e2e.db')

for (const suffix of ['', '-journal', '-wal', '-shm']) {
  rmSync(dbFile + suffix, { force: true })
}

const child = spawn(
  'py',
  ['-m', 'uvicorn', 'app.main:app', '--host', '127.0.0.1', '--port', '8001'],
  {
    cwd: backendDir,
    stdio: 'inherit',
    env: {
      ...process.env,
      DATABASE_URL: 'sqlite+aiosqlite:///./e2e.db',
      CORS_ORIGINS: 'http://127.0.0.1:5175',
      SECRET_KEY: 'e2e-only-secret',
      DEBUG: 'false',
    },
  },
)

child.on('exit', (code) => process.exit(code ?? 0))
for (const signal of ['SIGINT', 'SIGTERM']) {
  process.on(signal, () => child.kill())
}
