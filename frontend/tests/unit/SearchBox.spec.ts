import { beforeEach, describe, expect, it, vi } from 'vitest'
import { fireEvent, render, screen } from '@testing-library/vue'
import userEvent from '@testing-library/user-event'

import SearchBox from '@/components/search/SearchBox.vue'

const { pushSpy, routeQuery } = vi.hoisted(() => ({
  pushSpy: vi.fn(async (_to: unknown) => {}),
  routeQuery: { q: '' } as Record<string, string>,
}))

vi.mock('vue-router', async (importOriginal) => {
  const actual = await importOriginal<typeof import('vue-router')>()
  return {
    ...actual,
    useRouter: () => ({ push: pushSpy, replace: vi.fn() }),
    useRoute: () => ({ query: routeQuery }),
  }
})

describe('SearchBox', () => {
  beforeEach(() => {
    pushSpy.mockClear()
    routeQuery.q = ''
  })

  it('pushes the query to the search route on submit', async () => {
    const user = userEvent.setup()
    render(SearchBox)

    await user.type(screen.getByRole('searchbox'), 'کیمیاگر')
    await fireEvent.submit(screen.getByRole('search', { name: 'جستجوی کتاب' }))

    expect(pushSpy).toHaveBeenCalledWith({ path: '/search', query: { q: 'کیمیاگر' } })
  })

  it('navigates without a query when the box is empty', async () => {
    render(SearchBox)

    await fireEvent.submit(screen.getByRole('search', { name: 'جستجوی کتاب' }))

    expect(pushSpy).toHaveBeenCalledWith({ path: '/search' })
  })

  it('prefills the input from the current ?q value', () => {
    routeQuery.q = 'هاوکینگ'
    render(SearchBox)

    expect((screen.getByRole('searchbox') as HTMLInputElement).value).toBe('هاوکینگ')
  })
})
