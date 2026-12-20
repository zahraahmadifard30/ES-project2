export type CategoryName = 'رمان' | 'روانشناسی' | 'علمی' | 'کودک' | 'مجلات'

export interface Book {
  id: string
  title: string
  author: string
  /** Absent for Persian-authored works. */
  translator?: string
  publisher: string
  category: CategoryName
  /** Original price in whole Toman; 0 means free. */
  price: number
  discountPercent?: number
  isNew?: boolean
  isBestseller?: boolean
  isSpecialOffer?: boolean
  description: string
  toc: string[]
  sample: string
  /** Average user rating, 0–5. */
  rating: number
  ratingCount: number
}

export const categories: CategoryName[] = [
  'رمان',
  'روانشناسی',
  'علمی',
  'کودک',
  'مجلات',
]

/**
 * Mock catalog for the public pages (FEAT-003, FEAT-004, FEAT-005).
 * FEAT-006 replaces this module with the catalog API; the `Book`
 * interface is the boundary type and must not change shape casually.
 */
export const books: Book[] = [
  {
    id: 'b1',
    title: 'صد سال تنهایی',
    author: 'گابریل گارسیا مارکز',
    translator: 'بهمن فرزانه',
    publisher: 'نشر نی',
    category: 'رمان',
    price: 189000,
    discountPercent: 20,
    description:
      'داستان خانوادهٔ بوئندیا در دهکدهٔ ماکوندو؛ روایتی از هفت نسل که با تولد، عشق، جنگ و تنهایی پیش می‌رود. یکی از مهم‌ترین رمان‌های آمریکای لاتین که واقعیت و افسانه را در هم می‌آمیزد.',
    toc: [
      'فصل اول: ماکوندو',
      'فصل دوم: سرهنگ آئورلیانو',
      'فصل سوم: جنگ و افتخار',
      'فصل چهارم: باران و فراموشی',
      'فصل پنجم: آخرین نسل',
    ],
    sample:
      'سال‌ها بعد، در برابر جوخهٔ اعدام، سرهنگ آئورلیانو بوئندیا به یاد آن بعدازظهری افتاد که پدرش او را برای دیدن یخ به بازار برد.',
    rating: 4.6,
    ratingCount: 412,
  },
  {
    id: 'b2',
    title: 'ملت عشق',
    author: 'الیف شافاک',
    translator: 'ارسلان فصیحی',
    publisher: 'نشر ققنوس',
    category: 'رمان',
    price: 245000,
    isBestseller: true,
    description:
      'دو روایت موازی: زندگی امروزی یک زن خانه‌دار آمریکایی و داستان شمس و مولانا در قرن هفتم. رمانی دربارهٔ عشق، رها شدن و یافتن خود.',
    toc: [
      'بخش اول: زن خانه‌دار',
      'بخش دوم: شمس تبریزی',
      'بخش سوم: چهل قاعده',
      'بخش چهارم: بازگشت',
    ],
    sample:
      'هر کسی که به دنبال عشق می‌رود، باید اول آماده باشد که خودش را تغییر دهد؛ عشق آینه است، نه پناهگاه.',
    rating: 4.4,
    ratingCount: 538,
  },
  {
    id: 'b3',
    title: 'کیمیاگر',
    author: 'پائولو کوئلیو',
    translator: 'آرش حجازی',
    publisher: 'نشر ثالث',
    category: 'رمان',
    price: 120000,
    isNew: true,
    description:
      'سفر سانتیاگو، چوپان اندلسی، به سوی گنجی که در خواب دیده است. روایتی کوتاه دربارهٔ رؤیاها، نشانه‌ها و گوش دادن به دل.',
    toc: [
      'بخش اول: رؤیا',
      'بخش دوم: صحرا',
      'بخش سوم: کیمیاگر',
      'بخش چهارم: گنج',
    ],
    sample:
      'وقتی چیزی را از ته دل بخواهی، تمام کائنات دست به دست هم می‌دهند تا آن را به دست بیاوری.',
    rating: 4.2,
    ratingCount: 301,
  },
  {
    id: 'b4',
    title: 'قلعه حیوانات',
    author: 'جورج اورول',
    translator: 'امیر امیرشاهی',
    publisher: 'نشر امیرکبیر',
    category: 'رمان',
    price: 95000,
    discountPercent: 15,
    description:
      'حیوانات یک مزرعه علیه صاحبش شورش می‌کنند و جامعه‌ای برابر می‌سازند، اما قدرت به‌سرعت آن را تغییر می‌دهد. رمانی کوتاه و تیز دربارهٔ استبداد.',
    toc: [
      'فصل اول: سخنرانی شبانه',
      'فصل دوم: شورش',
      'فصل سوم: هفت فرمان',
      'فصل چهارم: آسیاب بادی',
      'فصل پنجم: خوک‌ها',
    ],
    sample:
      'همهٔ حیوانات برابرند، اما بعضی حیوانات از بعضی دیگر برابرترند.',
    rating: 4.3,
    ratingCount: 214,
  },
  {
    id: 'b5',
    title: 'اثر مرکب',
    author: 'دارن هاردی',
    translator: 'لیلا هاشمی',
    publisher: 'نشر آموخته',
    category: 'روانشناسی',
    price: 165000,
    isBestseller: true,
    description:
      'دربارهٔ قدرت عادت‌های کوچک و تصمیم‌های روزانه‌ای که در طول سال‌ها نتایج بزرگ می‌سازند و مسیر رسیدن به هدف را هموار می‌کنند.',
    toc: [
      'مقدمه: انتخاب‌ها',
      'عادت‌ها: نیمهٔ پنهان',
      'مسیر: از کجا شروع کنیم',
      'عادت‌های خطرناک',
      'جمع‌بندی',
    ],
    sample:
      'یک درصد بهتر شدن هر روز، در پایان سال تو را سی‌وهفت برابر بهتر می‌کند؛ انتخاب‌های کوچک، نتایج بزرگ دارند.',
    rating: 4.1,
    ratingCount: 187,
  },
  {
    id: 'b6',
    title: 'قدرت الآن',
    author: 'اکهارت تله',
    translator: 'نگین مردمی',
    publisher: 'نشر ذهن آویز',
    category: 'روانشناسی',
    price: 132000,
    isNew: true,
    description:
      'راهنمایی برای رها شدن از نشخوار فکری دربارهٔ گذشته و آینده و توجه به لحظهٔ حال. کتابی دربارهٔ حضور و آگاهی.',
    toc: [
      'فصل اول: شما ذهن خود نیستید',
      'فصل دوم: رنج و رهایی',
      'فصل سوم: پذیرش حال',
      'فصل چهارم: حضور در روابط',
    ],
    sample:
      'هرگاه در لحظهٔ حال کاملاً حاضر باشی، از ذهن بیرون می‌آیی؛ آن‌جا آرامش است.',
    rating: 3.9,
    ratingCount: 96,
  },
  {
    id: 'b7',
    title: 'تاریخچه زمان',
    author: 'استیون هاوکینگ',
    translator: 'محمدرضا محجوب',
    publisher: 'نشر علمی و فرهنگی',
    category: 'علمی',
    price: 210000,
    isSpecialOffer: true,
    description:
      'از انفجار بزرگ تا سیاه‌چاله‌ها؛ روایتی خواندنی از کیهان‌شناسی برای خوانندگان غیرمتخصص.',
    toc: [
      'فصل اول: تصویر ما از جهان',
      'فصل دوم: فضا و زمان',
      'فصل سوم: سیاه‌چاله‌ها',
      'فصل چهارم: نظریهٔ همه‌چیز',
    ],
    sample:
      'اگر جهان روزی آغاز شده باشد، شاید این پرسش باقی بماند که پیش از آن چه بوده است.',
    rating: 4.5,
    ratingCount: 143,
  },
  {
    id: 'b8',
    title: 'جهان‌های موازی',
    author: 'میچیو کاکو',
    publisher: 'نشر مازیار',
    category: 'علمی',
    price: 178000,
    isNew: true,
    description:
      'سفری به کیهان‌شناسی مدرن و فرضیهٔ جهان‌های موازی، با زبانی ساده و مثال‌های روزمره.',
    toc: [
      'فصل اول: جهان‌های نامرئی',
      'فصل دوم: نظریهٔ ریسمان',
      'فصل سوم: چندجهانی',
      'فصل چهارم: آیندهٔ کیهان',
    ],
    sample:
      'شاید جهان ما تنها یکی از بی‌شمار جهان‌هایی باشد که در کنار هم شناورند و هرگز یکدیگر را نمی‌بینند.',
    rating: 4.0,
    ratingCount: 58,
  },
  {
    id: 'b9',
    title: 'شازده کوچولو',
    author: 'آنتوان دو سنت‌اگزوپری',
    translator: 'احمد شاملو',
    publisher: 'نشر هرمس',
    category: 'کودک',
    price: 0,
    isSpecialOffer: true,
    description:
      'داستان خلبانی که در صحرا با شازده کوچولو آشنا می‌شود؛ روایتی دربارهٔ دوستی، مسئولیت و دیدن با دل. این نسخه رایگان است.',
    toc: [
      'فصل اول: نقاشی شمارهٔ یک',
      'فصل دوم: صحرا',
      'فصل سوم: سیاره‌ها',
      'فصل چهارم: روباه',
      'فصل پنجم: بازگشت',
    ],
    sample:
      'فقط با دل می‌توان درست دید؛ چیزهای مهم را نمی‌توان با چشم دید.',
    rating: 4.7,
    ratingCount: 486,
  },
  {
    id: 'b10',
    title: 'قصه‌های خوب برای بچه‌های خوب',
    author: 'مهدی آذریزدی',
    publisher: 'نشر امیرکبیر',
    category: 'کودک',
    price: 88000,
    isNew: true,
    description:
      'بازنویسی داستان‌های کهن ایرانی و کلاسیک جهان برای کودکان؛ مجموعه‌ای چندجلدی که نسل‌ها با آن بزرگ شده‌اند.',
    toc: [
      'قصهٔ اولین',
      'قصهٔ سندباد',
      'قصهٔ ماهی سیاه',
      'قصهٔ آخر',
    ],
    sample:
      'یکی بود، یکی نبود؛ در روزگاری که کتاب‌ها حرف می‌زدند و بچه‌ها گوش می‌دادند.',
    rating: 4.2,
    ratingCount: 77,
  },
  {
    id: 'b11',
    title: 'دانشمند — شماره ۷۴۰',
    author: 'تحریریه دانشمند',
    publisher: 'نشر دانشمند',
    category: 'مجلات',
    price: 45000,
    discountPercent: 10,
    description:
      'پروندهٔ این شماره به فناوری‌های نوظهور و آیندهٔ انرژی اختصاص دارد، همراه با گزارش‌های علمی کوتاه.',
    toc: [
      'سرمقاله',
      'پروندهٔ ویژه: انرژی آینده',
      'فناوری',
      'سلامت',
      'ماهنامهٔ علمی',
    ],
    sample:
      'در دههٔ آینده، ذخیره‌سازی انرژی به همان اندازهٔ تولید آن اهمیت پیدا می‌کند.',
    rating: 3.6,
    ratingCount: 24,
  },
  {
    id: 'b12',
    title: 'دنیای سوفی',
    author: 'یوستین گردر',
    translator: 'حسن کامشاد',
    publisher: 'نشر هرمس',
    category: 'رمان',
    price: 156000,
    isNew: true,
    description:
      'دختری نوجوان نامه‌هایی مرموز دریافت می‌کند و از خلال آن‌ها با تاریخ فلسفه از سقراط تا امروز آشنا می‌شود.',
    toc: [
      'باغ عدن',
      'کلاه شگفت‌انگیز',
      'سقراط و افلاطون',
      'دکارت و اسپینوزا',
      'کانت و هگل',
    ],
    sample:
      'شگفت‌انگیزترین چیز در جهان این است که کسی از وجود خودش شگفت‌زده می‌شود.',
    rating: 4.4,
    ratingCount: 265,
  },
]

/** Catalog lookup for account data and detail routes. */
export function getBook(id: string): Book | undefined {
  return books.find((book) => book.id === id)
}

export interface HomeSection {
  id: string
  title: string
  books: Book[]
}

/** REQ-GEN-01: New, Bestsellers, Discounted, Special Offers — in that order. */
export const homeSections: HomeSection[] = [
  { id: 'new', title: 'تازه‌ها', books: books.filter((book) => book.isNew) },
  { id: 'bestsellers', title: 'پرفروش‌ها', books: books.filter((book) => book.isBestseller) },
  {
    id: 'discounted',
    title: 'تخفیف‌دار',
    books: books.filter((book) => (book.discountPercent ?? 0) > 0),
  },
  { id: 'offers', title: 'پیشنهاد ویژه', books: books.filter((book) => book.isSpecialOffer) },
]
