export interface Review {
  id: string
  bookId: string
  author: string
  rating: number
  text: string
  /** Jalali display date; the API will expose ISO timestamps later. */
  date: string
}

/** Mock reviews (FEAT-005 read-only slice; writing belongs to FEAT-011). */
export const reviews: Review[] = [
  {
    id: 'r1',
    bookId: 'b1',
    author: 'سارا محمدی',
    rating: 5,
    text: 'ترجمه روان است و روایت نسل‌ها را بدون سردرگمی دنبال می‌کند. یکی از بهترین رمان‌هایی که خوانده‌ام.',
    date: '۱۴۰۵/۰۸/۱۲',
  },
  {
    id: 'r2',
    bookId: 'b1',
    author: 'امیر رضایی',
    rating: 4,
    text: 'شروعش کمی کند است، اما از میانهٔ کتاب دیگر نمی‌توانی زمینش بگذاری. اسم‌های شبیه هم کمی گیج‌کننده‌اند.',
    date: '۱۴۰۵/۰۷/۳۰',
  },
  {
    id: 'r3',
    bookId: 'b3',
    author: 'نگار حسینی',
    rating: 4,
    text: 'کوتاه و خواندنی؛ برای شروع کتاب‌خوانی انتخاب خوبی است. بندهای انگیزشی‌اش شاید برای بعضی تکراری باشد.',
    date: '۱۴۰۵/۰۸/۰۲',
  },
  {
    id: 'r4',
    bookId: 'b9',
    author: 'پویا کریمی',
    rating: 5,
    text: 'با بچه‌ام بلندخوانی کردیم؛ هم متن ساده است هم ترجمه دلنشین. رایگان بودنش هم واقعاً ارزشمند است.',
    date: '۱۴۰۵/۰۶/۱۸',
  },
  {
    id: 'r5',
    bookId: 'b9',
    author: 'مریم صادقی',
    rating: 4,
    text: 'هر بار که می‌خوانم چیز تازه‌ای پیدا می‌کنم. فقط کاش فونت نسخهٔ متنی کمی بزرگ‌تر بود.',
    date: '۱۴۰۵/۰۵/۲۷',
  },
  {
    id: 'r6',
    bookId: 'b5',
    author: 'حسین نوری',
    rating: 4,
    text: 'متن روان و مثال‌هایش کاربردی است. بخش عادت‌های خطرناک بهترین قسمت کتاب بود.',
    date: '۱۴۰۵/۰۸/۰۵',
  },
]

export function reviewsFor(bookId: string): Review[] {
  return reviews.filter((review) => review.bookId === bookId)
}
