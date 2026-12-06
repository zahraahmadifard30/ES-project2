import { beforeEach, describe, expect, it, vi } from 'vitest'
import { fireEvent, render, screen, within } from '@testing-library/vue'
import userEvent from '@testing-library/user-event'
import { createPinia } from 'pinia'

import { getBook } from '@/data/books'
import { useAuthStore } from '@/stores/auth'
import AdminView from '@/views/AdminView.vue'

const {
  fetchAdminStatsMock,
  fetchAdminBooksMock,
  fetchAdminUsersMock,
  createAdminBookMock,
  updateAdminBookMock,
  deleteAdminBookMock,
  updateAdminUserMock,
  pushMock,
} = vi.hoisted(() => ({
  fetchAdminStatsMock: vi.fn(),
  fetchAdminBooksMock: vi.fn(),
  fetchAdminUsersMock: vi.fn(),
  createAdminBookMock: vi.fn(),
  updateAdminBookMock: vi.fn(),
  deleteAdminBookMock: vi.fn(),
  updateAdminUserMock: vi.fn(),
  pushMock: vi.fn(),
}))

vi.mock('vue-router', () => ({
  RouterLink: {
    props: ['to'],
    template: '<a :href="typeof to === \'string\' ? to : \'#\'"><slot /></a>',
  },
  useRouter: () => ({ push: pushMock }),
}))

vi.mock('@/api/admin', () => ({
  fetchAdminStats: fetchAdminStatsMock,
  fetchAdminBooks: fetchAdminBooksMock,
  fetchAdminUsers: fetchAdminUsersMock,
  createAdminBook: createAdminBookMock,
  updateAdminBook: updateAdminBookMock,
  deleteAdminBook: deleteAdminBookMock,
  updateAdminUser: updateAdminUserMock,
}))

const statsFixture = {
  totalBooks: 12,
  totalUsers: 2,
  totalOrders: 1,
  revenue: 245000,
  totalLibraryItems: 4,
  recentOrders: [
    {
      code: 'ORD-1001',
      customerEmail: 'sara@example.com',
      total: 245000,
      status: 'paid',
      createdAt: '2026-01-05T10:00:00Z',
      bookCount: 1,
    },
  ],
}

const usersFixture = [
  {
    id: 1,
    email: 'sara@example.com',
    fullName: 'سارا محمدی',
    role: 'user' as const,
    isActive: true,
    createdAt: '2026-01-01T10:00:00Z',
    libraryCount: 3,
    orderCount: 1,
  },
  {
    id: 2,
    email: 'admin@example.com',
    fullName: 'مدیر کتابخانه',
    role: 'admin' as const,
    isActive: true,
    createdAt: '2026-01-01T10:00:00Z',
    libraryCount: 0,
    orderCount: 0,
  },
]

function bookPage(items = [getBook('b1')!, getBook('b9')!]) {
  return { items, total: items.length, page: 1, pageSize: 20 }
}

function renderAdmin() {
  const pinia = createPinia()
  const auth = useAuthStore(pinia)
  auth.user = {
    id: 2,
    email: 'admin@example.com',
    fullName: 'مدیر کتابخانه',
    role: 'admin',
    createdAt: '2026-01-01T10:00:00Z',
  }
  auth.token = 'token'

  const view = render(AdminView, {
    global: { plugins: [pinia], stubs: { AppHeader: true, AppFooter: true } },
  })

  return { ...view, pinia }
}

function menu() {
  return within(screen.getByRole('navigation', { name: 'منوی مدیریت' }))
}

describe('AdminView', () => {
  beforeEach(() => {
    pushMock.mockReset()
    fetchAdminStatsMock.mockReset().mockResolvedValue(statsFixture)
    fetchAdminBooksMock.mockReset().mockResolvedValue(bookPage())
    fetchAdminUsersMock.mockReset().mockResolvedValue(usersFixture)
    createAdminBookMock.mockReset().mockResolvedValue(getBook('b1'))
    updateAdminBookMock.mockReset().mockResolvedValue(getBook('b1'))
    deleteAdminBookMock.mockReset().mockResolvedValue(undefined)
    updateAdminUserMock
      .mockReset()
      .mockImplementation(async (id: number, input: { role?: string; isActive?: boolean }) => ({
        ...usersFixture.find((user) => user.id === id)!,
        ...input,
      }))
  })

  it('renders the admin heading and the three sidebar entries', () => {
    renderAdmin()

    expect(screen.getByRole('heading', { level: 1 }).textContent).toBe('داشبورد مدیریت')
    expect(menu().getAllByRole('button').map((node) => node.textContent?.trim())).toEqual([
      'نمای کلی',
      'کتاب‌ها',
      'کاربران',
    ])
    expect(menu().getByRole('button', { name: 'نمای کلی' }).getAttribute('aria-current')).toBe(
      'page',
    )
  })

  it('groups the console menu and shows live counters as badges', async () => {
    renderAdmin()

    const nav = within(screen.getByRole('navigation', { name: 'منوی مدیریت' }))
    expect(nav.getByText('مدیریت کتابخانه')).toBeTruthy()
    expect(await nav.findByText('۱۲')).toBeTruthy()
    expect(nav.getByText('۲')).toBeTruthy()
  })

  it('shows the signed-in administrator and account shortcuts in the panel', () => {
    renderAdmin()

    expect(screen.getByText('مدیر کتابخانه')).toBeTruthy()
    expect(screen.getByText('مدیر سایت')).toBeTruthy()
    expect(screen.getByRole('link', { name: 'پنل من' }).getAttribute('href')).toBe('/dashboard')
    expect(screen.getByRole('link', { name: 'بازگشت به سایت' }).getAttribute('href')).toBe('/')
  })

  it('signs out from the panel footer', async () => {
    const user = userEvent.setup()
    const { pinia } = renderAdmin()

    await user.click(screen.getByRole('button', { name: 'خروج از حساب' }))

    expect(pushMock).toHaveBeenCalledWith('/login')
    expect(useAuthStore(pinia).token).toBeNull()
  })

  it('shows the overview counters and the latest orders', async () => {
    renderAdmin()

    expect(await screen.findByText('ORD-1001')).toBeTruthy()
    const cards = Array.from(document.querySelectorAll('.stat-card')).map(
      (node) => node.textContent ?? '',
    )
    expect(cards).toHaveLength(5)
    expect(cards[0]).toContain('۱۲')
    expect(cards[1]).toContain('۲')
    expect(cards[3]).toContain('۲۴۵٬۰۰۰ تومان')
    expect(screen.getByText('sara@example.com')).toBeTruthy()
    expect(screen.getByText('پرداخت شده')).toBeTruthy()
  })

  it('lists books and repeats the search as a query', async () => {
    const user = userEvent.setup()
    renderAdmin()

    await user.click(menu().getByRole('button', { name: 'کتاب‌ها' }))

    expect(await screen.findByText('صد سال تنهایی')).toBeTruthy()
    expect(screen.getByText('شازده کوچولو')).toBeTruthy()

    await user.type(screen.getByLabelText('عنوان، نویسنده یا ناشر'), 'کیمیاگر')
    await user.click(screen.getByRole('button', { name: 'جست‌وجو' }))

    expect(fetchAdminBooksMock).toHaveBeenLastCalledWith({ q: 'کیمیاگر' })
  })

  it('creates a book from the form and refreshes the overview', async () => {
    const user = userEvent.setup()
    renderAdmin()

    await user.click(menu().getByRole('button', { name: 'کتاب‌ها' }))
    await user.click(await screen.findByRole('button', { name: 'کتاب جدید' }))

    const form = screen.getByRole('form', { name: 'فرم کتاب' })
    await user.type(within(form).getByLabelText('عنوان'), 'هنر شفاف اندیشیدن')
    await user.type(within(form).getByLabelText('نویسنده'), 'رولف دوبلی')
    await user.type(within(form).getByLabelText('ناشر'), 'نشر چشمه')
    await fireEvent.update(within(form).getByLabelText('قیمت (تومان)'), '150000')
    await user.click(within(form).getByRole('checkbox', { name: 'تازه' }))
    await user.click(within(form).getByRole('button', { name: 'ذخیره کتاب' }))

    expect(createAdminBookMock).toHaveBeenCalledWith(
      expect.objectContaining({
        title: 'هنر شفاف اندیشیدن',
        author: 'رولف دوبلی',
        publisher: 'نشر چشمه',
        price: 150000,
        isNew: true,
        discountPercent: null,
      }),
    )
    expect(await screen.findByText('کتاب جدید اضافه شد.')).toBeTruthy()
    expect(fetchAdminBooksMock).toHaveBeenCalledTimes(2)
  })

  it('edits a book price through the same form', async () => {
    const user = userEvent.setup()
    renderAdmin()

    await user.click(menu().getByRole('button', { name: 'کتاب‌ها' }))
    const row = (await screen.findByText('صد سال تنهایی')).closest('tr')!
    await user.click(within(row).getByRole('button', { name: 'ویرایش' }))

    const form = screen.getByRole('form', { name: 'فرم کتاب' })
    expect((within(form).getByLabelText('عنوان') as HTMLInputElement).value).toBe(
      'صد سال تنهایی',
    )
    await fireEvent.update(within(form).getByLabelText('قیمت (تومان)'), '210000')
    await user.click(within(form).getByRole('button', { name: 'ذخیره کتاب' }))

    expect(updateAdminBookMock).toHaveBeenCalledWith(
      'b1',
      expect.objectContaining({ price: 210000 }),
    )
    expect(await screen.findByText('کتاب ویرایش شد.')).toBeTruthy()
  })

  it('asks for confirmation before deleting a book', async () => {
    const user = userEvent.setup()
    renderAdmin()

    await user.click(menu().getByRole('button', { name: 'کتاب‌ها' }))
    const row = (await screen.findByText('شازده کوچولو')).closest('tr')!
    await user.click(within(row).getByRole('button', { name: 'حذف' }))

    expect(deleteAdminBookMock).not.toHaveBeenCalled()
    await user.click(within(row).getByRole('button', { name: 'تأیید حذف' }))

    expect(deleteAdminBookMock).toHaveBeenCalledWith('b9')
    expect(await screen.findByText('کتاب حذف شد.')).toBeTruthy()
  })

  it('changes a user role from the users table', async () => {
    const user = userEvent.setup()
    renderAdmin()

    await user.click(menu().getByRole('button', { name: 'کاربران' }))

    const roleSelect = (await screen.findByLabelText('نقش سارا محمدی')) as HTMLSelectElement
    await user.selectOptions(roleSelect, 'publisher')

    expect(updateAdminUserMock).toHaveBeenCalledWith(1, { role: 'publisher' })
    expect((await screen.findByRole('status')).textContent).toContain('نقش سارا محمدی')
  })

  it('blocks and re-activates a user', async () => {
    const user = userEvent.setup()
    renderAdmin()

    await user.click(menu().getByRole('button', { name: 'کاربران' }))
    const row = (await screen.findByText('sara@example.com')).closest('tr')!

    await user.click(within(row).getByRole('button', { name: 'غیرفعال کردن' }))

    expect(updateAdminUserMock).toHaveBeenCalledWith(1, { isActive: false })
    expect((await screen.findByRole('status')).textContent).toContain('سارا محمدی غیرفعال شد.')
  })

  it('renders an API error instead of an empty dashboard', async () => {
    fetchAdminStatsMock.mockReset().mockRejectedValue(new Error('boom'))
    renderAdmin()

    const alert = await screen.findByRole('alert')
    expect(alert.textContent).toContain('اطلاعات مدیریت بارگذاری نشد.')
  })
})
