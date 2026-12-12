import { test, expect } from '../../frontend/browser-fixture'

test('browser fixture works without an application server', async ({ page }) => {
  await page.setContent('<button>Probe</button>')
  await page.getByRole('button', { name: 'Probe' }).focus()
  await expect(page.getByRole('button')).toBeFocused()
})
