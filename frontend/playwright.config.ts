import { defineConfig } from '@playwright/test'

export default defineConfig({
  testDir: '../tests/e2e',
  forbidOnly: true,
  use: {
    browserName: 'chromium',
    channel: process.env.PLAYWRIGHT_CHANNEL || 'chrome',
    trace: 'off',
  },
})
