import { defineConfig } from '@playwright/test'

export default defineConfig({
  testDir: '../tests/e2e',
  webServer: {command: 'PYTHONPATH=../backend python ../tests/e2e/server.py', url:'http://127.0.0.1:5199/', reuseExistingServer:false},
  forbidOnly: true,
  use: {
    browserName: 'chromium',
    channel: process.env.PLAYWRIGHT_CHANNEL || 'chrome',
    trace: 'off',
  },
})
