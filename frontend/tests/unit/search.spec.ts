import { describe, expect, it } from 'vitest'

import { books } from '@/data/books'
import { normalizeText, searchBooks } from '@/utils/search'

const ids = (filters: Parameters<typeof searchBooks>[1]) =>
  searchBooks(books, filters).map((book) => book.id)

describe('normalizeText', () => {
  it('folds Arabic letters to Persian and drops ZWNJ', () => {
    expect(normalizeText('كيمياگر')).toBe('کیمیاگر')
    expect(normalizeText('پرفروش‌ها')).toBe('پرفروشها')
    expect(normalizeText('  ملت   عشق ')).toBe('ملت عشق')
  })
})

describe('searchBooks', () => {
  it('returns the whole catalog when no filter is given', () => {
    expect(ids({})).toHaveLength(12)
  })

  it('matches on title, author and publisher', () => {
    expect(ids({ query: 'کیمیاگر' })).toEqual(['b3'])
    expect(ids({ query: 'هاوکینگ' })).toEqual(['b7'])
    expect(ids({ query: 'نشر هرمس' })).toEqual(['b9', 'b12'])
  })

  it('requires every token to match', () => {
    expect(ids({ query: 'گابریل مارکز' })).toEqual(['b1'])
    expect(ids({ query: 'گابریل ناموجود' })).toEqual([])
  })

  it('ignores Arabic/Persian letter variants in the query', () => {
    expect(ids({ query: 'كيمياگر' })).toEqual(['b3'])
  })

  it('filters by price', () => {
    expect(ids({ price: 'free' })).toEqual(['b9'])
    expect(ids({ price: 'paid' })).toHaveLength(11)
  })

  it('filters by category', () => {
    expect(ids({ category: 'علمی' })).toEqual(['b7', 'b8'])
  })

  it('combines query, price and category', () => {
    expect(ids({ query: 'هرمس', price: 'paid', category: 'رمان' })).toEqual(['b12'])
    expect(ids({ query: 'هرمس', category: 'کودک' })).toEqual(['b9'])
  })
})
