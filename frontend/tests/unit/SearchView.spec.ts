import { beforeEach, describe, expect, it, vi } from 'vitest'
import { fireEvent, render, screen } from '@testing-library/vue'

import SearchView from '@/views/SearchView.vue'

const { replaceSpy, routeQuery } = vi.hoisted(() => ({
  replaceSpy: vi.fn(async (_to: unknown) => {}),
  routeQuery: {} as Record<string, string>,
}))

vi.mock('vue-router', async (importOriginal) => {
  const actual = await importOriginal<typeof import('vue-router')>()
  return {
    ...actual,
    useRouter: () => ({ push: vi.fn(), replace: replaceSpy }),
    useRoute: () => ({ query: routeQuery }),
  }
})

const RouterLinkStub = {
  props: { to: { type: [String, Object], required: true } },
  template: `<a :href="typeof to === 'string' ? to : to.path"><slot /></a>`,
}

function renderSearch() {
  return render(SearchView, { global: { stubs: { RouterLink: RouterLinkStub } } })
}

function bookLinks() {
  return screen
    .getAllByRole('link')
    .map((node) => node.getAttribute('href'))
    .filter((href): href is string => Boolean(href?.startsWith('/books/')))
}

describe('SearchView', () => {
  beforeEach(() => {
    replaceSpy.mockClear()
    for (const key of Object.keys(routeQuery)) delete routeQuery[key]
  })

  it('lists the whole catalog with a Persian result count', () => {
    renderSearch()

    expect(screen.getByRole('heading', { level: 1 }).textContent).toBe('جستجوی کتاب')
    expect(bookLinks()).toHaveLength(12)
    expect(screen.getByText('۱۲ کتاب یافت شد')).toBeTruthy()
  })

  it('shows only the matching book for a title query', () => {
    routeQuery.q = 'کیمیاگر'
    renderSearch()

    expect(bookLinks()).toEqual(['/books/b3'])
    expect(screen.getByText('۱ کتاب یافت شد')).toBeTruthy()
  })

  it('shows the empty state when nothing matches', () => {
    routeQuery.q = 'ناموجود'
    renderSearch()

    expect(bookLinks()).toEqual([])
    expect(screen.getByText('کتابی با این مشخصات پیدا نشد.')).toBeTruthy()
  })

  it('applies the category filter from the URL', () => {
    routeQuery.category = 'علمی'
    renderSearch()

    expect(bookLinks()).toEqual(['/books/b7', '/books/b8'])
  })

  it('writes filter changes back to the URL', async () => {
    routeQuery.q = 'هرمس'
    renderSearch()

    await fireEvent.update(screen.getByLabelText('موضوع'), 'کودک')

    expect(replaceSpy).toHaveBeenCalledWith({
      path: '/search',
      query: { q: 'هرمس', category: 'کودک' },
    })
  })
})
