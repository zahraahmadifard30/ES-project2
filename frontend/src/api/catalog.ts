import { apiRequest, queryString } from '@/api/client'
import { books as mockBooks, homeSections as mockSections, type Book } from '@/data/books'
import { searchBooks, type CategoryFilter, type PriceFilter } from '@/utils/search'

export interface ApiBook extends Book {
  content?: string | null
  isOwned?: boolean
  isFavorite?: boolean
}

export interface BookPage {
  items: ApiBook[]
  total: number
  page: number
  pageSize: number
}

export interface HomeSection {
  id: string
  title: string
  books: ApiBook[]
}

export interface CatalogQuery {
  query?: string
  category?: string
  price?: string
  page?: number
  pageSize?: number
}

/**
 * The public catalog keeps working from the bundled data when the API is
 * offline (ADR-0013), so the marketing pages never render empty.
 */
function localSearch({ query, category, price }: CatalogQuery): BookPage {
  const items = searchBooks(mockBooks, {
    query,
    category: (category ?? 'all') as CategoryFilter,
    price: (price ?? 'all') as PriceFilter,
  })
  return { items, total: items.length, page: 1, pageSize: items.length }
}

export async function fetchBooks(query: CatalogQuery = {}): Promise<BookPage> {
  try {
    return await apiRequest<BookPage>(
      `/api/v1/books${queryString({
        q: query.query,
        category: query.category && query.category !== 'all' ? query.category : undefined,
        price: query.price && query.price !== 'all' ? query.price : undefined,
        page: query.page,
        pageSize: query.pageSize,
      })}`,
    )
  } catch {
    return localSearch(query)
  }
}

export async function fetchBook(id: string): Promise<ApiBook | null> {
  try {
    return await apiRequest<ApiBook>(`/api/v1/books/${encodeURIComponent(id)}`)
  } catch {
    return mockBooks.find((book) => book.id === id) ?? null
  }
}

export async function fetchHomeSections(): Promise<HomeSection[]> {
  try {
    const payload = await apiRequest<{ sections: HomeSection[] }>('/api/v1/home')
    return payload.sections
  } catch {
    return mockSections
  }
}
