import { fileURLToPath } from 'node:url'
import { defineConfig } from '@playwright/test'

export default defineConfig({
  testDir: '.',
  testMatch: 'catalog-preview.spec.ts',
  use: { baseURL: 'http://127.0.0.1:4318', browserName: 'chromium' },
  webServer: {
    command: 'pnpm exec vite --config tests/catalog-preview.config.ts',
    cwd: fileURLToPath(new URL('..', import.meta.url)),
    url: 'http://127.0.0.1:4318/cardapio',
    reuseExistingServer: false,
  },
})
