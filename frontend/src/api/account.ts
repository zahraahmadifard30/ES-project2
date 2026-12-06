import { apiRequest } from '@/api/client'
import type { ApiBook } from '@/api/catalog'

export interface LibraryItem {
  bookId: string
  progress: number
  purchasedAt: string
  lastReadAt: string
  book: ApiBook
}

export interface WalletTransaction {
  id: number
  title: string
  amount: number
  createdAt: string
}

export interface Wallet {
  balance: number
  transactions: WalletTransaction[]
}

export interface Order {
  id: number
  code: string
  total: number
  status: 'paid' | 'pending'
  createdAt: string
  bookIds: string[]
}

export interface PurchaseResult {
  order: Order
  balance: number
}

export interface BookContent {
  bookId: string
  title: string
  content: string
  progress: number
}

export function fetchLibrary(): Promise<LibraryItem[]> {
  return apiRequest<LibraryItem[]>('/api/v1/me/library')
}

export function fetchFavorites(): Promise<ApiBook[]> {
  return apiRequest<ApiBook[]>('/api/v1/me/favorites')
}

export function addFavorite(bookId: string): Promise<ApiBook> {
  return apiRequest<ApiBook>('/api/v1/me/favorites', { method: 'POST', body: { bookId } })
}

export function removeFavorite(bookId: string): Promise<void> {
  return apiRequest<void>(`/api/v1/me/favorites/${encodeURIComponent(bookId)}`, {
    method: 'DELETE',
  })
}

export function fetchWallet(): Promise<Wallet> {
  return apiRequest<Wallet>('/api/v1/me/wallet')
}

export function topUp(amount: number): Promise<Wallet> {
  return apiRequest<Wallet>('/api/v1/me/wallet/topup', { method: 'POST', body: { amount } })
}

export function fetchOrders(): Promise<Order[]> {
  return apiRequest<Order[]>('/api/v1/me/orders')
}

export function purchase(bookIds: string[]): Promise<PurchaseResult> {
  return apiRequest<PurchaseResult>('/api/v1/me/orders', {
    method: 'POST',
    body: { bookIds },
  })
}

export function saveProgress(bookId: string, progress: number): Promise<LibraryItem> {
  return apiRequest<LibraryItem>(
    `/api/v1/me/library/${encodeURIComponent(bookId)}/progress`,
    { method: 'PUT', body: { progress } },
  )
}

export function fetchBookContent(bookId: string): Promise<BookContent> {
  return apiRequest<BookContent>(`/api/v1/me/books/${encodeURIComponent(bookId)}/content`)
}
