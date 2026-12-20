import { describe, expect, it } from 'vitest'
import { render, screen } from '@testing-library/vue'

import BookCard from '@/components/book/BookCard.vue'
import type { Book } from '@/data/books'

const RouterLinkStub = {
  props: { to: { type: [String, Object], required: true } },
  template: `<a :href="typeof to === 'string' ? to : to.path"><slot /></a>`,
}

function renderCard(book: Book) {
  return render(BookCard, {
    props: { book },
    global: { stubs: { RouterLink: RouterLinkStub } },
  })
}

const textBook: Book = {
  id: 'b1',
  title: 'صد سال تنهایی',
  author: 'گابریل گارسیا مارکز',
  publisher: 'نشر نی',
  category: 'رمان',
  price: 189000,
  description: 'خلاصه',
  toc: ['فصل اول'],
  sample: 'نمونه',
  rating: 4.5,
  ratingCount: 100,
}

describe('BookCard', () => {
  it('shows title, author and a Toman price, and links to the book', () => {
    renderCard(textBook)

    expect(screen.getByRole('link').getAttribute('href')).toBe('/books/b1')
    expect(screen.getByRole('heading', { level: 3 }).textContent).toBe('صد سال تنهایی')
    expect(screen.getAllByText('گابریل گارسیا مارکز').length).toBeGreaterThan(0)
    expect(screen.getByText('۱۸۹٬۰۰۰ تومان')).toBeTruthy()
  })

  it('shows the discount badge and the pre-discount price', () => {
    renderCard({ ...textBook, price: 189000, discountPercent: 20 })

    expect(screen.getByText('۲۰٪ تخفیف')).toBeTruthy()
    expect(screen.getByText('۱۸۹٬۰۰۰ تومان')).toBeTruthy()
    expect(screen.getByText('۱۵۱٬۰۰۰ تومان')).toBeTruthy()
  })

  it('shows «رایگان» instead of a Toman amount for free books', () => {
    renderCard({ ...textBook, price: 0 })

    expect(screen.getByText('رایگان')).toBeTruthy()
    expect(screen.queryByText(/تومان/)).toBeNull()
  })
})
