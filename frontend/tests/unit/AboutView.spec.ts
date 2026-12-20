import { describe, expect, it } from 'vitest'
import { render, screen } from '@testing-library/vue'

import AboutView from '@/views/AboutView.vue'

const RouterLinkStub = {
  props: { to: { type: [String, Object], required: true } },
  template: `<a :href="typeof to === 'string' ? to : to.path"><slot /></a>`,
}

function renderAbout() {
  return render(AboutView, {
    global: { stubs: { RouterLink: RouterLinkStub, SearchBox: true } },
  })
}

describe('AboutView', () => {
  it('renders one h1 and the three content sections', () => {
    renderAbout()

    expect(screen.getAllByRole('heading', { level: 1 })).toHaveLength(1)
    expect(screen.getByRole('heading', { level: 1 }).textContent).toBe('درباره ما')
    expect(screen.getByRole('heading', { name: 'ما کی هستیم؟' })).toBeTruthy()
    expect(screen.getByRole('heading', { name: 'ارزش‌های ما' })).toBeTruthy()
    expect(screen.getByRole('heading', { name: 'کتابخانه دیجیتال در یک نگاه' })).toBeTruthy()
  })

  it('renders the three value cards and the four-cell statistics strip', () => {
    renderAbout()

    expect(screen.getByText('دسترسی همیشگی')).toBeTruthy()
    expect(screen.getByText('کاتالوگ گزیده')).toBeTruthy()
    expect(screen.getByText('قیمت روشن')).toBeTruthy()
    expect(screen.getAllByRole('listitem')).toHaveLength(4)
  })

  it('offers a way to the contact page and to the catalog', () => {
    renderAbout()

    const hrefs = screen.getAllByRole('link').map((node) => node.getAttribute('href'))

    expect(hrefs).toContain('/contact')
    expect(hrefs).toContain('/search')
  })
})
