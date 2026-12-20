import { beforeEach, describe, expect, it, vi } from 'vitest'
import { fireEvent, render, screen } from '@testing-library/vue'
import userEvent from '@testing-library/user-event'

import { ApiError } from '@/api/client'
import ReaderView from '@/views/ReaderView.vue'

const { routeState, contentMock, saveMock } = vi.hoisted(() => ({
  routeState: { params: { id: 'b1' }, query: {} as Record<string, string> },
  contentMock: vi.fn(),
  saveMock: vi.fn(),
}))

vi.mock('vue-router', async (importOriginal) => {
  const actual = await importOriginal<typeof import('vue-router')>()
  return {
    ...actual,
    useRoute: () => routeState,
    useRouter: () => ({ push: vi.fn(), replace: vi.fn() }),
  }
})

vi.mock('@/api/account', () => ({
  fetchBookContent: contentMock,
  saveProgress: saveMock,
  fetchLibrary: vi.fn(),
  fetchFavorites: vi.fn(),
  fetchWallet: vi.fn(),
  fetchOrders: vi.fn(),
  topUp: vi.fn(),
  purchase: vi.fn(),
  addFavorite: vi.fn(),
  removeFavorite: vi.fn(),
}))

const RouterLinkStub = {
  props: { to: { type: [String, Object], required: true } },
  template: `<a :href="typeof to === 'string' ? to : to.path"><slot /></a>`,
}

function renderReader() {
  return render(ReaderView, {
    global: { stubs: { RouterLink: RouterLinkStub, SearchBox: true } },
  })
}

describe('ReaderView', () => {
  beforeEach(() => {
    routeState.params = { id: 'b1' }
    contentMock.mockReset()
    saveMock.mockReset()
    contentMock.mockResolvedValue({
      bookId: 'b1',
      title: 'صد سال تنهایی',
      content: 'بند نخست.\n\nبند دوم.',
      progress: 40,
    })
    saveMock.mockResolvedValue({
      bookId: 'b1',
      progress: 60,
      purchasedAt: '',
      lastReadAt: '',
      book: {},
    })
  })

  it('renders the book title and every paragraph', async () => {
    renderReader()

    expect(await screen.findByRole('heading', { level: 1 })).toHaveProperty(
      'textContent',
      'صد سال تنهایی',
    )
    expect(screen.getByText('بند نخست.')).toBeTruthy()
    expect(screen.getByText('بند دوم.')).toBeTruthy()
  })

  it('changes the reading font size', async () => {
    const user = userEvent.setup()
    renderReader()

    await screen.findByText('بند نخست.')
    const article = screen.getByText('بند نخست.').closest('.reader-content') as HTMLElement

    await user.click(screen.getByRole('button', { name: 'بزرگ' }))

    expect(article.getAttribute('style')).toContain('font-size: 22px')
    expect(screen.getByRole('button', { name: 'بزرگ' }).getAttribute('aria-pressed')).toBe('true')
  })

  it('saves the reading progress', async () => {
    const user = userEvent.setup()
    renderReader()

    await screen.findByText('بند نخست.')
    const slider = screen.getByLabelText('پیشرفت') as HTMLInputElement
    await fireEvent.update(slider, '60')
    await user.click(screen.getByRole('button', { name: 'ذخیرهٔ پیشرفت' }))

    expect(saveMock).toHaveBeenCalledWith('b1', 60)
    expect(await screen.findByText('پیشرفت مطالعه ذخیره شد.')).toBeTruthy()
  })

  it('explains why a locked book cannot be opened', async () => {
    contentMock.mockRejectedValue(new ApiError('برای خواندن این کتاب باید آن را خریداری کنید.', 403))
    renderReader()

    expect(await screen.findByText('امکان خواندن این کتاب نیست.')).toBeTruthy()
    expect(screen.getByText('برای خواندن این کتاب باید آن را خریداری کنید.')).toBeTruthy()
  })
})
