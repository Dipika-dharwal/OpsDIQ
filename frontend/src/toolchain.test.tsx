import { render, screen } from '@testing-library/react'
import { expect, test } from 'vitest'

test('React mounts into a DOM with accessible queries', () => {
  render(<output aria-label="probe">ready</output>)
  expect(screen.getByLabelText('probe').textContent).toBe('ready')
})
