import { describe, expect, it } from 'vitest'
import { render } from '@testing-library/vue'

import BookCover from '@/components/book/BookCover.vue'
import type { Book } from '@/data/books'

const baseBook: Book = {
  id: 'b1',
  title: 'صد سال تنهایی',
  author: 'گابریل گارسیا مارکز',
  publisher: 'نشر نی',
  category: 'رمان',
  price: 189000,
  description: 'خلاصه',
  toc: ['فصل اول'],
  sample: 'نمونه',
  rating: 4.6,
  ratingCount: 100,
}

function coverOf(container: Element) {
  return container.querySelector<HTMLElement>('.cover') as HTMLElement
}

describe('BookCover', () => {
  it('paints a generated cover with the category, title and author', () => {
    const { container } = render(BookCover, { props: { book: baseBook } })
    const cover = coverOf(container)

    expect(cover).toBeTruthy()
    expect(cover.getAttribute('aria-hidden')).toBe('true')
    expect(cover.textContent).toContain('رمان')
    expect(cover.textContent).toContain('صد سال تنهایی')
    expect(cover.textContent).toContain('گابریل گارسیا مارکز')
    expect(cover.style.backgroundImage).toContain('linear-gradient')
    expect(cover.style.getPropertyValue('--cover-accent')).toBeTruthy()
  })

  it('gives each subject its own palette', () => {
    const { container: novel } = render(BookCover, { props: { book: baseBook } })
    const { container: science } = render(BookCover, {
      props: { book: { ...baseBook, category: 'علمی' } },
    })

    expect(coverOf(novel).style.backgroundImage).not.toBe(coverOf(science).style.backgroundImage)
  })

  it('keeps the artwork stable for the same book and switches to the large variant', () => {
    const { container: first } = render(BookCover, { props: { book: baseBook } })
    const { container: second } = render(BookCover, { props: { book: baseBook, large: true } })

    expect(coverOf(first).className).toBe(coverOf(second).className.replace(' cover-large', ''))
    expect(coverOf(second).classList.contains('cover-large')).toBe(true)
    expect(coverOf(first).classList.contains('cover-large')).toBe(false)
  })
})
