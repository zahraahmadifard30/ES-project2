import { describe, expect, it } from 'vitest'

import { finalPrice, formatDecimal, formatNumber, formatPrice } from '@/utils/format'

describe('format helpers', () => {
  it('formats numbers with Persian digits and separators', () => {
    expect(formatNumber(1200)).toBe('۱٬۲۰۰')
  })

  it('keeps one decimal for ratings', () => {
    expect(formatDecimal(4.6)).toBe('۴٫۶')
    expect(formatDecimal(5)).toBe('۵')
  })

  it('renders zero price as free', () => {
    expect(formatPrice(0)).toBe('رایگان')
  })

  it('renders a paid price with the Toman suffix', () => {
    expect(formatPrice(45000)).toBe('۴۵٬۰۰۰ تومان')
  })

  it('applies the discount and rounds to the nearest 1000 Toman', () => {
    expect(finalPrice({ price: 189000, discountPercent: 20 })).toBe(151000)
    expect(finalPrice({ price: 189000, discountPercent: 0 })).toBe(189000)
    expect(finalPrice({ price: 95000 })).toBe(95000)
  })
})
