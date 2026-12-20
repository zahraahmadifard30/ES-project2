import type { Book, CategoryName } from '@/data/books'

export type PriceFilter = 'all' | 'free' | 'paid'
export type CategoryFilter = CategoryName | 'all'

export interface SearchFilters {
  query?: string
  price?: PriceFilter
  category?: CategoryFilter
}

const LETTER_FOLDS: Record<string, string> = {
  'ي': 'ی',
  'ك': 'ک',
  'ۀ': 'ه',
  'ة': 'ه',
  'أ': 'ا',
  'إ': 'ا',
  'آ': 'ا',
  'ٱ': 'ا',
}

/**
 * Search-safe form of a Persian string: no harakat, no ZWNJ/bidi marks,
 * folded Arabic letter variants, collapsed whitespace.
 */
export function normalizeText(value: string): string {
  return value
    .replace(/[\u064B-\u065F\u0670]/g, '')
    .replace(/[\u200B-\u200F\u202A-\u202E\uFEFF]/g, '')
    .replace(/[يكۀةأإآٱ]/g, (letter) => LETTER_FOLDS[letter] ?? letter)
    .replace(/\s+/g, ' ')
    .trim()
    .toLowerCase()
}

/**
 * Text tokens are AND-ed and may span title, author and publisher.
 * Filters are AND-ed with the text query; `all` disables a filter.
 */
export function searchBooks(books: Book[], filters: SearchFilters = {}): Book[] {
  const tokens = normalizeText(filters.query ?? '')
    .split(' ')
    .filter(Boolean)
  const price = filters.price ?? 'all'
  const category = filters.category ?? 'all'

  return books.filter((book) => {
    if (category !== 'all' && book.category !== category) return false
    if (price === 'free' && book.price !== 0) return false
    if (price === 'paid' && book.price === 0) return false
    if (tokens.length === 0) return true

    const haystack = normalizeText(`${book.title} ${book.author} ${book.publisher}`)
    return tokens.every((token) => haystack.includes(token))
  })
}
