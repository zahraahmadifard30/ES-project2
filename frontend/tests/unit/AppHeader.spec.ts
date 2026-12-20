import { beforeEach, describe, expect, it, vi } from 'vitest'
import { render, screen, within } from '@testing-library/vue'
import userEvent from '@testing-library/user-event'

import AppHeader from '@/components/layout/AppHeader.vue'
import { useAuthStore } from '@/stores/auth'

const { pushSpy } = vi.hoisted(() => ({ pushSpy: vi.fn(async (_path: string) => {}) }))

vi.mock('vue-router', async (importOriginal) => {
  const actual = await importOriginal<typeof import('vue-router')>()
  return {
    ...actual,
    useRouter: () => ({ push: pushSpy, replace: vi.fn() }),
  }
})

const RouterLinkStub = {
  props: { to: { type: [String, Object], required: true } },
  template: `<a :href="typeof to === 'string' ? to : to.path"><slot /></a>`,
}

function renderHeader() {
  return render(AppHeader, {
    global: { stubs: { RouterLink: RouterLinkStub, SearchBox: true } },
  })
}

function mainNav() {
  return within(screen.getByRole('navigation', { name: 'منوی اصلی' }))
}

function accountNav() {
  return within(screen.getByRole('navigation', { name: 'حساب کاربری' }))
}

describe('AppHeader', () => {
  beforeEach(() => {
    pushSpy.mockClear()
  })

  it('shows the brand and the three main-menu links', () => {
    renderHeader()

    expect(screen.getByRole('link', { name: 'کتابخانه دیجیتال' }).getAttribute('href')).toBe('/')
    expect(mainNav().getByRole('link', { name: 'خانه' }).getAttribute('href')).toBe('/')
    expect(mainNav().getByRole('link', { name: 'درباره ما' }).getAttribute('href')).toBe('/about')
    expect(mainNav().getByRole('link', { name: 'ارتباط با ما' }).getAttribute('href')).toBe(
      '/contact',
    )
  })

  it('opens the category panel with every category and the full-catalog link', async () => {
    const user = userEvent.setup()
    renderHeader()

    const toggle = mainNav().getByRole('button', { name: 'دسته‌بندی‌ها' })
    expect(toggle.getAttribute('aria-expanded')).toBe('false')
    expect(mainNav().queryByText('رمان')).toBeNull()

    await user.click(toggle)

    expect(toggle.getAttribute('aria-expanded')).toBe('true')
    for (const name of ['رمان', 'روانشناسی', 'علمی', 'کودک', 'مجلات']) {
      expect(mainNav().getByRole('link', { name }).getAttribute('href')).toBe('/search')
    }
    expect(mainNav().getByRole('link', { name: 'همه کتاب‌ها' }).getAttribute('href')).toBe(
      '/search',
    )
  })

  it('closes the panel after a category is chosen', async () => {
    const user = userEvent.setup()
    renderHeader()

    const toggle = mainNav().getByRole('button', { name: 'دسته‌بندی‌ها' })
    await user.click(toggle)
    await user.click(mainNav().getByRole('link', { name: 'علمی' }))

    expect(toggle.getAttribute('aria-expanded')).toBe('false')
    expect(mainNav().queryByText('علمی')).toBeNull()
  })

  it('links «پنل من» to the dashboard and keeps the login entry for guests', () => {
    renderHeader()

    expect(screen.getByRole('link', { name: 'پنل من' }).getAttribute('href')).toBe('/dashboard')
    expect(accountNav().getByRole('link', { name: 'ورود' }).getAttribute('href')).toBe('/login')
  })

  it('shows the account name and signs out', async () => {
    const user = userEvent.setup()
    const auth = useAuthStore()
    auth.user = {
      id: 1,
      email: 'sara@example.com',
      fullName: 'سارا محمدی',
      role: 'user',
      createdAt: '',
    }
    auth.token = 'token'

    renderHeader()

    expect(screen.getByText('سارا محمدی')).toBeTruthy()
    expect(accountNav().queryByRole('link', { name: 'ورود' })).toBeNull()

    await user.click(accountNav().getByRole('button', { name: 'خروج' }))

    expect(auth.isAuthenticated).toBe(false)
    expect(pushSpy).toHaveBeenCalledWith('/')
  })
})
