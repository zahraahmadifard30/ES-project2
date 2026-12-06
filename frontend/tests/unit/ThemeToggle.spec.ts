import { describe, expect, it } from 'vitest'
import { render, screen } from '@testing-library/vue'
import userEvent from '@testing-library/user-event'

import ThemeToggle from '@/components/ui/ThemeToggle.vue'

function setPrefersDark(matches: boolean) {
  Object.defineProperty(window, 'matchMedia', {
    writable: true,
    configurable: true,
    value: () => ({
      matches,
      media: '(prefers-color-scheme: dark)',
      onchange: null,
      addListener: () => {},
      removeListener: () => {},
      addEventListener: () => {},
      removeEventListener: () => {},
      dispatchEvent: () => false,
    }),
  })
}

describe('ThemeToggle', () => {
  it('switches the document between light and dark and persists the choice', async () => {
    setPrefersDark(false)
    const user = userEvent.setup()
    render(ThemeToggle)

    const button = screen.getByRole('button', { name: 'تغییر تم' })
    expect(document.documentElement.classList.contains('dark')).toBe(false)

    await user.click(button)
    expect(document.documentElement.classList.contains('dark')).toBe(true)
    expect(localStorage.getItem('theme')).toBe('dark')

    await user.click(button)
    expect(document.documentElement.classList.contains('dark')).toBe(false)
    expect(localStorage.getItem('theme')).toBe('light')
  })

  it('starts in dark mode when the stored theme is dark', () => {
    localStorage.setItem('theme', 'dark')
    render(ThemeToggle)

    expect(document.documentElement.classList.contains('dark')).toBe(true)
    expect(screen.getByRole('button', { name: 'تغییر تم' })).toBeTruthy()
  })

  it('keeps the same accessible name in both modes', async () => {
    const user = userEvent.setup()
    render(ThemeToggle)

    await user.click(screen.getByRole('button', { name: 'تغییر تم' }))

    expect(screen.getAllByRole('button', { name: 'تغییر تم' })).toHaveLength(1)
  })
})
