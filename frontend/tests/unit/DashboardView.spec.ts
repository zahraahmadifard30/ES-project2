import { beforeEach, describe, expect, it, vi } from 'vitest'
import { render, screen, within } from '@testing-library/vue'
import userEvent from '@testing-library/user-event'
import { createPinia } from 'pinia'

import { getBook } from '@/data/books'
import { useAuthStore } from '@/stores/auth'
import DashboardView from '@/views/DashboardView.vue'

const {
  fetchLibraryMock,
  fetchFavoritesMock,
  fetchWalletMock,
  fetchOrdersMock,
  topUpMock,
  pushMock,
} = vi.hoisted(() => ({
  fetchLibraryMock: vi.fn(),
  fetchFavoritesMock: vi.fn(),
  fetchWalletMock: vi.fn(),
  fetchOrdersMock: vi.fn(),
  topUpMock: vi.fn(),
  pushMock: vi.fn(),
}))

vi.mock('vue-router', async (importOriginal) => {
  const actual = await importOriginal<typeof import('vue-router')>()
  return { ...actual, useRouter: () => ({ push: pushMock }) }
})

vi.mock('@/api/account', () => ({
  fetchLibrary: fetchLibraryMock,
  fetchFavorites: fetchFavoritesMock,
  fetchWallet: fetchWalletMock,
  fetchOrders: fetchOrdersMock,
  topUp: topUpMock,
  purchase: vi.fn(),
  addFavorite: vi.fn(),
  removeFavorite: vi.fn(),
  saveProgress: vi.fn(),
  fetchBookContent: vi.fn(),
}))

const RouterLinkStub = {
  props: { to: { type: [String, Object], required: true } },
  template: `<a :href="typeof to === 'string' ? to : to.path"><slot /></a>`,
}

const libraryFixture = [
  {
    bookId: 'b1',
    progress: 45,
    purchasedAt: '2026-01-01T10:00:00Z',
    lastReadAt: '2026-01-02T10:00:00Z',
    book: getBook('b1')!,
  },
  {
    bookId: 'b9',
    progress: 100,
    purchasedAt: '2026-01-01T10:00:00Z',
    lastReadAt: '2026-01-03T10:00:00Z',
    book: getBook('b9')!,
  },
  {
    bookId: 'b3',
    progress: 12,
    purchasedAt: '2026-01-01T10:00:00Z',
    lastReadAt: '2026-01-04T10:00:00Z',
    book: getBook('b3')!,
  },
]

const walletFixture = {
  balance: 320000,
  transactions: [
    { id: 3, title: 'شارژ کیف پول', amount: 271000, createdAt: '2026-01-05T10:00:00Z' },
    { id: 2, title: 'خرید کتاب «صد سال تنهایی»', amount: -151000, createdAt: '2026-01-04T10:00:00Z' },
    { id: 1, title: 'شارژ کیف پول', amount: 200000, createdAt: '2026-01-03T10:00:00Z' },
  ],
}

const ordersFixture = [
  {
    id: 43,
    code: 'ORD-1043',
    total: 276000,
    status: 'pending' as const,
    createdAt: '2026-01-05T10:00:00Z',
    bookIds: ['b3', 'b12'],
  },
  {
    id: 42,
    code: 'ORD-1042',
    total: 151000,
    status: 'paid' as const,
    createdAt: '2026-01-02T10:00:00Z',
    bookIds: ['b1'],
  },
]

function renderDashboard() {
  const pinia = createPinia()
  const auth = useAuthStore(pinia)
  auth.user = {
    id: 1,
    email: 'sara@example.com',
    fullName: 'سارا محمدی',
    role: 'user',
    createdAt: '2026-01-01T10:00:00Z',
  }
  auth.token = 'token'

  const view = render(DashboardView, {
    global: { plugins: [pinia], stubs: { RouterLink: RouterLinkStub, SearchBox: true } },
  })

  return { ...view, pinia }
}

function menu() {
  return within(screen.getByRole('navigation', { name: 'منوی داشبورد' }))
}

function bookLinks() {
  return screen
    .getAllByRole('link')
    .map((node) => node.getAttribute('href'))
    .filter((href): href is string => Boolean(href?.startsWith('/books/')))
}

describe('DashboardView', () => {
  beforeEach(() => {
    pushMock.mockReset()
    fetchLibraryMock.mockReset().mockResolvedValue(libraryFixture)
    fetchFavoritesMock
      .mockReset()
      .mockResolvedValue([getBook('b2')!, getBook('b7')!, getBook('b12')!])
    fetchWalletMock.mockReset().mockResolvedValue(walletFixture)
    fetchOrdersMock.mockReset().mockResolvedValue(ordersFixture)
    topUpMock
      .mockReset()
      .mockImplementation(async (amount: number) => ({
        balance: walletFixture.balance + amount,
        transactions: [
          { id: 4, title: 'شارژ کیف پول', amount, createdAt: '2026-01-06T10:00:00Z' },
          ...walletFixture.transactions,
        ],
      }))
  })

  it('renders one h1 and the six sidebar entries in order', () => {
    renderDashboard()

    expect(screen.getAllByRole('heading', { level: 1 })).toHaveLength(1)
    expect(screen.getByRole('heading', { level: 1 }).textContent).toBe('داشبورد من')
    expect(menu().getAllByRole('button').map((node) => node.textContent?.trim())).toEqual([
      'خلاصه',
      'کتابخانه من',
      'علاقه‌مندی‌ها',
      'کیف پول',
      'سفارش‌ها',
      'حساب کاربری',
    ])
  })

  it('shows the overview counters from the API', async () => {
    renderDashboard()

    expect(await screen.findByText('صد سال تنهایی')).toBeTruthy()

    const cards = Array.from(document.querySelectorAll('.stat-card')).map(
      (node) => node.textContent ?? '',
    )
    expect(cards).toHaveLength(4)
    expect(cards[0]).toContain('۳')
    expect(cards[1]).toContain('۲')
    expect(cards[2]).toContain('۳')
    expect(cards[3]).toContain('۳۲۰٬۰۰۰ تومان')
  })

  it('lists owned books with reading progress and a reader link', async () => {
    const user = userEvent.setup()
    renderDashboard()

    await user.click(menu().getByRole('button', { name: 'کتابخانه من' }))

    expect(await screen.findByText('۴۵٪')).toBeTruthy()
    expect(screen.getByText('۱۰۰٪')).toBeTruthy()
    expect(document.querySelectorAll('.library-item')).toHaveLength(3)
    expect(
      screen.getAllByRole('link').some((link) => link.getAttribute('href') === '/read/b1'),
    ).toBe(true)
  })

  it('shows only the favorited books in the favorites section', async () => {
    const user = userEvent.setup()
    renderDashboard()

    await user.click(menu().getByRole('button', { name: 'علاقه‌مندی‌ها' }))

    expect(await screen.findByRole('heading', { name: 'علاقه‌مندی‌ها' })).toBeTruthy()
    expect(bookLinks()).toEqual(['/books/b2', '/books/b7', '/books/b12'])
  })

  it('shows the wallet balance and the transaction history', async () => {
    const user = userEvent.setup()
    renderDashboard()

    await user.click(menu().getByRole('button', { name: 'کیف پول' }))

    expect(await screen.findByText('خرید کتاب «صد سال تنهایی»')).toBeTruthy()
    expect(screen.getAllByText('شارژ کیف پول').length).toBeGreaterThan(0)
    expect(screen.getByText('۳۲۰٬۰۰۰ تومان')).toBeTruthy()
    expect(screen.getByText('−۱۵۱٬۰۰۰ تومان')).toBeTruthy()
  })

  it('tops up the wallet through the form', async () => {
    const user = userEvent.setup()
    renderDashboard()

    await user.click(menu().getByRole('button', { name: 'کیف پول' }))
    await screen.findByLabelText('مبلغ شارژ (تومان)')

    await user.click(screen.getByRole('button', { name: 'شارژ کیف پول' }))

    expect(topUpMock).toHaveBeenCalledWith(100000)
    expect(await screen.findByText('کیف پول شارژ شد.')).toBeTruthy()
    expect(screen.getByText('۴۲۰٬۰۰۰ تومان')).toBeTruthy()
  })

  it('shows the orders with Persian status labels', async () => {
    const user = userEvent.setup()
    renderDashboard()

    await user.click(menu().getByRole('button', { name: 'سفارش‌ها' }))

    expect(await screen.findByText('ORD-1042')).toBeTruthy()
    expect(screen.getByText('ORD-1043')).toBeTruthy()
    expect(screen.getByText('پرداخت شده')).toBeTruthy()
    expect(screen.getByText('در انتظار پرداخت')).toBeTruthy()
  })

  it('shows the signed-in account details', async () => {
    const user = userEvent.setup()
    renderDashboard()

    await user.click(menu().getByRole('button', { name: 'حساب کاربری' }))

    expect((await screen.findAllByText('sara@example.com')).length).toBeGreaterThan(0)
    expect(screen.getAllByText('سارا محمدی').length).toBeGreaterThan(0)
    expect(screen.getAllByRole('button', { name: 'تغییر تم' }).length).toBeGreaterThan(0)
  })

  it('groups the panel menu and shows the account chip', async () => {
    renderDashboard()

    const panel = within(screen.getByRole('complementary', { name: 'پنل کاربری' }))

    expect(panel.getByText('کتابخانه')).toBeTruthy()
    expect(panel.getByText('خرید')).toBeTruthy()
    expect(panel.getByText('حساب')).toBeTruthy()
    expect(panel.getByText('سارا محمدی')).toBeTruthy()
    expect(panel.getByText('کاربر کتابخانه')).toBeTruthy()
    expect(panel.getByRole('link', { name: 'بازگشت به سایت' }).getAttribute('href')).toBe('/')
  })

  it('shows live counters as badges on the panel entries', async () => {
    renderDashboard()

    const panel = within(screen.getByRole('complementary', { name: 'پنل کاربری' }))

    await screen.findByText('صد سال تنهایی')
    expect(panel.getByRole('button', { name: /کتابخانه من/ }).textContent).toContain('۳')
    expect(panel.getByRole('button', { name: /علاقه‌مندی‌ها/ }).textContent).toContain('۳')
    expect(panel.getByRole('button', { name: /سفارش‌ها/ }).textContent).toContain('۲')
  })

  it('signs out from the panel footer', async () => {
    const user = userEvent.setup()
    const { pinia } = renderDashboard()

    await user.click(screen.getByRole('button', { name: 'خروج از حساب' }))

    expect(pushMock).toHaveBeenCalledWith('/')
    expect(useAuthStore(pinia).token).toBeNull()
  })

  it('moves aria-current to the active sidebar entry', async () => {
    const user = userEvent.setup()
    renderDashboard()

    expect(menu().getByRole('button', { name: 'خلاصه' }).getAttribute('aria-current')).toBe('page')

    await user.click(menu().getByRole('button', { name: 'کیف پول' }))

    expect(menu().getByRole('button', { name: 'کیف پول' }).getAttribute('aria-current')).toBe(
      'page',
    )
    expect(menu().getByRole('button', { name: 'خلاصه' }).getAttribute('aria-current')).toBeNull()
  })
})
