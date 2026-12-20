import { beforeEach, describe, expect, it, vi } from 'vitest'
import { render, screen } from '@testing-library/vue'
import userEvent from '@testing-library/user-event'

import BookDetailView from '@/views/BookDetailView.vue'

const { routeState } = vi.hoisted(() => ({
  routeState: {
    params: { id: 'b1' } as Record<string, string>,
    query: {} as Record<string, string>,
  },
}))

vi.mock('vue-router', async (importOriginal) => {
  const actual = await importOriginal<typeof import('vue-router')>()
  return {
    ...actual,
    useRoute: () => routeState,
    useRouter: () => ({ push: vi.fn(), replace: vi.fn() }),
  }
})

const RouterLinkStub = {
  props: { to: { type: [String, Object], required: true } },
  template: `<a :href="typeof to === 'string' ? to : to.path"><slot /></a>`,
}

function renderDetail() {
  return render(BookDetailView, { global: { stubs: { RouterLink: RouterLinkStub } } })
}

describe('BookDetailView', () => {
  beforeEach(() => {
    routeState.params.id = 'b1'
  })

  it('renders the book identity, publisher, translator and rating', () => {
    renderDetail()

    expect(screen.getAllByRole('heading', { level: 1 })).toHaveLength(1)
    expect(screen.getByRole('heading', { level: 1 }).textContent).toBe('صد سال تنهایی')
    expect(screen.getAllByText(/گابریل گارسیا مارکز/).length).toBeGreaterThan(0)
    expect(screen.getByText(/نشر نی/)).toBeTruthy()
    expect(screen.getByText(/بهمن فرزانه/)).toBeTruthy()
    expect(screen.getByText('۴٫۶ از ۵')).toBeTruthy()
    expect(screen.getByText('(۴۱۲ امتیاز)')).toBeTruthy()
  })

  it('shows the discounted price and the original price', () => {
    renderDetail()

    expect(screen.getByText('۱۵۱٬۰۰۰ تومان')).toBeTruthy()
    expect(screen.getByText('۱۸۹٬۰۰۰ تومان')).toBeTruthy()
    expect(screen.getByText('۲۰٪ تخفیف')).toBeTruthy()
  })

  it('shows «رایگان» for a free book', () => {
    routeState.params.id = 'b9'
    renderDetail()

    expect(screen.getByRole('heading', { level: 1 }).textContent).toBe('شازده کوچولو')
    expect(screen.getByText('رایگان')).toBeTruthy()
  })

  it('links the category in the breadcrumb to the filtered search', () => {
    renderDetail()

    const link = screen.getByRole('link', { name: 'رمان' })

    expect(link.getAttribute('href')).toBe('/search')
  })

  it('toggles the sample panel with aria-expanded', async () => {
    const user = userEvent.setup()
    renderDetail()

    expect(screen.queryByRole('heading', { name: 'نمونه کتاب' })).toBeNull()

    const toggle = screen.getByRole('button', { name: 'نمونه' })
    expect(toggle.getAttribute('aria-expanded')).toBe('false')

    await user.click(toggle)

    expect(screen.getByRole('heading', { name: 'نمونه کتاب' })).toBeTruthy()
    expect(toggle.getAttribute('aria-expanded')).toBe('true')
    expect(screen.getByText(/جوخهٔ اعدام/)).toBeTruthy()
  })

  it('renders the description, table of contents and reviews', () => {
    renderDetail()

    expect(screen.getByRole('heading', { name: 'معرفی' })).toBeTruthy()
    expect(screen.getByRole('heading', { name: 'فهرست مطالب' })).toBeTruthy()
    expect(screen.getByText('فصل اول: ماکوندو')).toBeTruthy()
    expect(screen.getByRole('heading', { name: 'نظرات کاربران' })).toBeTruthy()
    expect(screen.getByText('سارا محمدی')).toBeTruthy()
    expect(screen.getByText('امیر رضایی')).toBeTruthy()
  })

  it('shows the empty review message when a book has no reviews', () => {
    routeState.params.id = 'b7'
    renderDetail()

    expect(screen.getByText('هنوز نظری برای این کتاب ثبت نشده است.')).toBeTruthy()
  })

  it('links the purchase entry point to the login page', () => {
    renderDetail()

    expect(screen.getByRole('link', { name: 'ورود برای خرید' }).getAttribute('href')).toBe('/login')
  })

  it('renders a not-found state for an unknown id', () => {
    routeState.params.id = 'zzz'
    renderDetail()

    expect(screen.getByRole('heading', { level: 1 }).textContent).toBe('کتاب پیدا نشد.')
    expect(screen.getByRole('link', { name: 'بازگشت به صفحه اصلی' }).getAttribute('href')).toBe('/')
  })
})
