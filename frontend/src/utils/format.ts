const numberFormatter = new Intl.NumberFormat('fa-IR')
const decimalFormatter = new Intl.NumberFormat('fa-IR', { maximumFractionDigits: 1 })

export function formatNumber(value: number): string {
  return numberFormatter.format(Math.round(value))
}

/** Persian number that keeps one decimal (ratings, scores). */
export function formatDecimal(value: number): string {
  return decimalFormatter.format(value)
}

/** Final price in whole Toman, rounded to the nearest 1000. */
export function finalPrice(book: { price: number; discountPercent?: number }): number {
  const percent = book.discountPercent ?? 0
  if (percent <= 0) return book.price
  return Math.round((book.price * (100 - percent)) / 100 / 1000) * 1000
}

/** «رایگان» for zero, otherwise Persian digits plus the Toman suffix. */
export function formatPrice(value: number): string {
  return value === 0 ? 'رایگان' : `${formatNumber(value)} تومان`
}

const dateFormatter = new Intl.DateTimeFormat('fa-IR', {
  year: 'numeric',
  month: 'long',
  day: 'numeric',
})

/** Persian calendar date for API timestamps; «—» when absent or invalid. */
export function formatDate(value: string | null | undefined): string {
  if (!value) return '—'
  const date = new Date(value)
  return Number.isNaN(date.getTime()) ? '—' : dateFormatter.format(date)
}
