import { describe, expect, it } from 'vitest'
import { render, screen, within } from '@testing-library/vue'

import HomeView from '@/views/HomeView.vue'

const RouterLinkStub = {
  props: { to: { type: [String, Object], required: true } },
  template: `<a :href="typeof to === 'string' ? to : to.path"><slot /></a>`,
}

function renderHome() {
  return render(HomeView, {
    global: { stubs: { RouterLink: RouterLinkStub, SearchBox: true } },
  })
}

describe('HomeView', () => {
  it('renders the brand, the sign-in link and a single h1', () => {
    renderHome()

    expect(screen.getByRole('heading', { level: 1 }).textContent).toContain('کتابخانه دیجیتال')
    expect(screen.getByRole('link', { name: 'کتابخانه دیجیتال' }).getAttribute('href')).toBe('/')
    expect(screen.getByRole('link', { name: 'ورود' }).getAttribute('href')).toBe('/login')
    expect(screen.getAllByRole('heading', { level: 1 })).toHaveLength(1)
  })

  it('renders the four curated sections and the full catalog in order', async () => {
    renderHome()

    await screen.findByRole('heading', { name: 'همهٔ کتاب‌ها' })
    const headings = screen.getAllByRole('heading', { level: 2 }).map((node) => node.textContent)

    expect(headings).toEqual([
      'تازه‌ها',
      'پرفروش‌ها',
      'تخفیف‌دار',
      'پیشنهاد ویژه',
      'همهٔ کتاب‌ها',
    ])
  })

  it('fills the full catalog grid with book cards', async () => {
    renderHome()

    const section = (await screen.findByRole('heading', { name: 'همهٔ کتاب‌ها' })).closest(
      'section',
    )

    expect(section).not.toBeNull()
    expect(section?.querySelectorAll('.book-card').length).toBeGreaterThanOrEqual(12)
  })

  it('caps each curated row at eight cards', async () => {
    renderHome()

    for (const title of ['تازه‌ها', 'پرفروش‌ها', 'تخفیف‌دار', 'پیشنهاد ویژه']) {
      const section = screen.getByRole('heading', { name: title }).closest('section')
      expect(section?.querySelectorAll('.book-card').length).toBeLessThanOrEqual(8)
    }
  })

  it('places new books in the new section and discounted books in the discounted section', () => {
    renderHome()

    const newSection = screen.getByRole('heading', { name: 'تازه‌ها' }).closest('section')
    const discountSection = screen.getByRole('heading', { name: 'تخفیف‌دار' }).closest('section')

    expect(newSection).not.toBeNull()
    expect(discountSection).not.toBeNull()
    expect(within(newSection as HTMLElement).getAllByText('کیمیاگر').length).toBeGreaterThan(0)
    expect(
      within(discountSection as HTMLElement).getAllByText('صد سال تنهایی').length,
    ).toBeGreaterThan(0)
    expect(within(discountSection as HTMLElement).getByText('۲۰٪ تخفیف')).toBeTruthy()
  })

  it('renders every book as a link to its detail route and never an empty grid', () => {
    renderHome()

    const links = screen.getAllByRole('link').map((node) => node.getAttribute('href'))
    const bookLinks = links.filter((href) => href?.startsWith('/books/'))

    expect(bookLinks.length).toBeGreaterThanOrEqual(12)
    for (const section of screen.getAllByRole('heading', { level: 2 })) {
      const grid = section.closest('section')?.querySelector('.book-grid')
      expect(grid?.children.length).toBeGreaterThan(0)
    }
  })
})
