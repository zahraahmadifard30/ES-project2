"""Demo catalog and demo account used by the running app and the tests."""

from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.permissions import PERMISSION_CATALOG, ROLE_CATALOG, default_permissions_for
from app.core.security import hash_password
from app.models import (
    Book,
    Favorite,
    LibraryItem,
    Permission,
    Role,
    User,
    Wallet,
    WalletTransaction,
)
from app.services.search import normalize_text

DEMO_EMAIL = "sara@example.com"
DEMO_PASSWORD = "password123"
ADMIN_EMAIL = "admin@example.com"
ADMIN_PASSWORD = "admin12345"
# A staff member holding two roles (content management + support).
STAFF_EMAIL = "reza@example.com"
STAFF_PASSWORD = "password123"
STAFF_ROLES = ["content_manager", "support_agent"]

# Mirrors frontend/src/data/books.ts so the seeded API answers with the same catalog.
_BOOKS: list[dict] = [
    {
        "id": "b1",
        "title": "صد سال تنهایی",
        "author": "گابریل گارسیا مارکز",
        "translator": "بهمن فرزانه",
        "publisher": "نشر نی",
        "category": "رمان",
        "price": 189000,
        "discount_percent": 20,
        "description": (
            "داستان خانوادهٔ بوئندیا در دهکدهٔ ماکوندو؛ روایتی از هفت نسل "
            "که با تولد، عشق، جنگ و تنهایی پیش می‌رود."
        ),
        "toc": ["فصل اول: ماکوندو", "فصل دوم: سرهنگ آئورلیانو", "فصل سوم: جنگ و افتخار"],
        "sample": (
            "سال‌ها بعد، در برابر جوخهٔ اعدام، سرهنگ آئورلیانو بوئندیا به یاد آن بعدازظهری "
            "افتاد که پدرش او را برای دیدن یخ به بازار برد."
        ),
        "rating": 4.6,
        "rating_count": 412,
    },
    {
        "id": "b2",
        "title": "ملت عشق",
        "author": "الیف شافاک",
        "translator": "ارسلان فصیحی",
        "publisher": "نشر ققنوس",
        "category": "رمان",
        "price": 245000,
        "is_bestseller": True,
        "description": (
            "دو روایت موازی: زندگی امروزی یک زن خانه‌دار آمریکایی و داستان شمس و مولانا در قرن هفتم."
        ),
        "toc": ["بخش اول: زن خانه‌دار", "بخش دوم: شمس تبریزی", "بخش سوم: چهل قاعده"],
        "sample": (
            "هر کسی که به دنبال عشق می‌رود، باید اول آماده باشد که خودش را تغییر دهد؛ "
            "عشق آینه است، نه پناهگاه."
        ),
        "rating": 4.4,
        "rating_count": 538,
    },
    {
        "id": "b3",
        "title": "کیمیاگر",
        "author": "پائولو کوئلیو",
        "translator": "آرش حجازی",
        "publisher": "نشر ثالث",
        "category": "رمان",
        "price": 120000,
        "is_new": True,
        "description": "سفر سانتیاگو، چوپان اندلسی، به سوی گنجی که در خواب دیده است.",
        "toc": ["بخش اول: رؤیا", "بخش دوم: صحرا", "بخش سوم: کیمیاگر"],
        "sample": (
            "وقتی چیزی را از ته دل بخواهی، تمام کائنات دست به دست هم می‌دهند تا آن را به دست بیاوری."
        ),
        "rating": 4.2,
        "rating_count": 301,
    },
    {
        "id": "b4",
        "title": "قلعه حیوانات",
        "author": "جورج اورول",
        "translator": "امیر امیرشاهی",
        "publisher": "نشر امیرکبیر",
        "category": "رمان",
        "price": 95000,
        "discount_percent": 15,
        "description": (
            "حیوانات یک مزرعه علیه صاحبش شورش می‌کنند و جامعه‌ای برابر می‌سازند، "
            "اما قدرت به‌سرعت آن را تغییر می‌دهد."
        ),
        "toc": ["فصل اول: سخنرانی شبانه", "فصل دوم: شورش", "فصل سوم: هفت فرمان"],
        "sample": "همهٔ حیوانات برابرند، اما بعضی حیوانات از بعضی دیگر برابرترند.",
        "rating": 4.3,
        "rating_count": 214,
    },
    {
        "id": "b5",
        "title": "اثر مرکب",
        "author": "دارن هاردی",
        "translator": "لیلا هاشمی",
        "publisher": "نشر آموخته",
        "category": "روانشناسی",
        "price": 165000,
        "is_bestseller": True,
        "description": (
            "دربارهٔ قدرت عادت‌های کوچک و تصمیم‌های روزانه‌ای که در طول سال‌ها نتایج بزرگ می‌سازند."
        ),
        "toc": ["مقدمه: انتخاب‌ها", "عادت‌ها: نیمهٔ پنهان", "جمع‌بندی"],
        "sample": "یک درصد بهتر شدن هر روز، در پایان سال تو را سی‌وهفت برابر بهتر می‌کند.",
        "rating": 4.1,
        "rating_count": 187,
    },
    {
        "id": "b6",
        "title": "قدرت الآن",
        "author": "اکهارت تله",
        "translator": "نگین مردمی",
        "publisher": "نشر ذهن آویز",
        "category": "روانشناسی",
        "price": 132000,
        "is_new": True,
        "description": (
            "راهنمایی برای رها شدن از نشخوار فکری دربارهٔ گذشته و آینده و توجه به لحظهٔ حال."
        ),
        "toc": ["فصل اول: شما ذهن خود نیستید", "فصل دوم: رنج و رهایی", "فصل سوم: پذیرش حال"],
        "sample": "هرگاه در لحظهٔ حال کاملاً حاضر باشی، از ذهن بیرون می‌آیی؛ آن‌جا آرامش است.",
        "rating": 3.9,
        "rating_count": 96,
    },
    {
        "id": "b7",
        "title": "تاریخچه زمان",
        "author": "استیون هاوکینگ",
        "translator": "محمدرضا محجوب",
        "publisher": "نشر علمی و فرهنگی",
        "category": "علمی",
        "price": 210000,
        "is_special_offer": True,
        "description": (
            "از انفجار بزرگ تا سیاه‌چاله‌ها؛ روایتی خواندنی از کیهان‌شناسی برای خوانندگان غیرمتخصص."
        ),
        "toc": ["فصل اول: تصویر ما از جهان", "فصل دوم: فضا و زمان", "فصل سوم: سیاه‌چاله‌ها"],
        "sample": "اگر جهان روزی آغاز شده باشد، شاید این پرسش باقی بماند که پیش از آن چه بوده است.",
        "rating": 4.5,
        "rating_count": 143,
    },
    {
        "id": "b8",
        "title": "جهان‌های موازی",
        "author": "میچیو کاکو",
        "publisher": "نشر مازیار",
        "category": "علمی",
        "price": 178000,
        "is_new": True,
        "description": "سفری به کیهان‌شناسی مدرن و فرضیهٔ جهان‌های موازی، با زبانی ساده.",
        "toc": ["فصل اول: جهان‌های نامرئی", "فصل دوم: نظریهٔ ریسمان", "فصل سوم: چندجهانی"],
        "sample": "شاید جهان ما تنها یکی از بی‌شمار جهان‌هایی باشد که در کنار هم شناورند.",
        "rating": 4.0,
        "rating_count": 58,
    },
    {
        "id": "b9",
        "title": "شازده کوچولو",
        "author": "آنتوان دو سنت‌اگزوپری",
        "translator": "احمد شاملو",
        "publisher": "نشر هرمس",
        "category": "کودک",
        "price": 0,
        "is_special_offer": True,
        "description": (
            "داستان خلبانی که در صحرا با شازده کوچولو آشنا می‌شود؛ روایتی دربارهٔ دوستی و مسئولیت."
        ),
        "toc": ["فصل اول: نقاشی شمارهٔ یک", "فصل دوم: صحرا", "فصل سوم: روباه"],
        "sample": "فقط با دل می‌توان درست دید؛ چیزهای مهم را نمی‌توان با چشم دید.",
        "rating": 4.7,
        "rating_count": 486,
    },
    {
        "id": "b10",
        "title": "قصه‌های خوب برای بچه‌های خوب",
        "author": "مهدی آذریزدی",
        "publisher": "نشر امیرکبیر",
        "category": "کودک",
        "price": 88000,
        "is_new": True,
        "description": "بازنویسی داستان‌های کهن ایرانی و کلاسیک جهان برای کودکان.",
        "toc": ["قصهٔ اول", "قصهٔ سندباد", "قصهٔ ماهی سیاه"],
        "sample": "یکی بود، یکی نبود؛ در روزگاری که کتاب‌ها حرف می‌زدند و بچه‌ها گوش می‌دادند.",
        "rating": 4.2,
        "rating_count": 77,
    },
    {
        "id": "b11",
        "title": "دانشمند — شماره ۷۴۰",
        "author": "تحریریه دانشمند",
        "publisher": "نشر دانشمند",
        "category": "مجلات",
        "price": 45000,
        "discount_percent": 10,
        "description": "پروندهٔ این شماره به فناوری‌های نوظهور و آیندهٔ انرژی اختصاص دارد.",
        "toc": ["سرمقاله", "پروندهٔ ویژه: انرژی آینده", "فناوری", "سلامت"],
        "sample": "در دههٔ آینده، ذخیره‌سازی انرژی به همان اندازهٔ تولید آن اهمیت پیدا می‌کند.",
        "rating": 3.6,
        "rating_count": 24,
    },
    {
        "id": "b12",
        "title": "دنیای سوفی",
        "author": "یوستین گردر",
        "translator": "حسن کامشاد",
        "publisher": "نشر هرمس",
        "category": "رمان",
        "price": 156000,
        "is_new": True,
        "description": (
            "دختری نوجوان نامه‌هایی مرموز دریافت می‌کند و از خلال آن‌ها با تاریخ فلسفه آشنا می‌شود."
        ),
        "toc": ["باغ عدن", "کلاه شگفت‌انگیز", "سقراط و افلاطون"],
        "sample": "شگفت‌انگیزترین چیز در جهان این است که کسی از وجود خودش شگفت‌زده می‌شود.",
        "rating": 4.4,
        "rating_count": 265,
    },
]

# 50 titles whose bibliographic facts (title, author, list price) were observed on
# ketabrah.com on 2026-11-29 (FEAT-026). Descriptions, ratings, covers and the text
# edition are demo content written for this project; no Ketabrah text or cover art is
# stored. Tuples are (title, author, category, price, discount_percent, description).
_KETABRAH: list[tuple[str, str, str, int, int | None, str]] = [
    (
        "بیوه",
        "جان گریشام",
        "رمان",
        398_000,
        None,
        "رمانی حقوقی از جان گریشام دربارهٔ یک خانوادهٔ مرفه، یک وصیت جنجالی و وکیلی که "
        "باید بین حقیقت و وفاداری انتخاب کند. کشمکش پرونده آرام‌آرام به گذشتهٔ پنهان "
        "خانواده سرک می‌کشد.",
    ),
    (
        "غذاهای ظاهراً سالم اما سمی",
        "سالی نورتون",
        "علمی",
        145_000,
        None,
        "مروری بر خوراکی‌هایی که سالم به نظر می‌رسند اما ترکیب‌شان می‌تواند برای بدن مضر "
        "باشد. نویسنده با شواهد پژوهشی نشان می‌دهد چطور برچسب‌های تبلیغاتی انتخاب ما را "
        "جهت می‌دهند.",
    ),
    (
        "او دختر ما نیست",
        "ماری کوبیکا",
        "رمان",
        210_000,
        None,
        "زوجی در جست‌وجوی دختر گم‌شده‌شان به دختری می‌رسند که ادعا می‌کند همان است. "
        "رمانی روان‌شناختی دربارهٔ فقدان، اعتماد و مرزهای خانواده.",
    ),
    (
        "سایه‌نویس",
        "جولی کلارک",
        "رمان",
        330_000,
        None,
        "نویسندهٔ گمنامی که برای دیگران کتاب می‌نویسد ناگهان در ماجرای یک قتل گرفتار "
        "می‌شود. داستانی دربارهٔ شهرت، جعل هویت و بهای دیده‌شدن.",
    ),
    (
        "به خودت نگیر",
        "دنیل چیدیاک",
        "روانشناسی",
        175_000,
        None,
        "راهنمایی برای رهایی از حساسیت بیش از حد به قضاوت دیگران. کتاب با تمرین‌های ساده "
        "نشان می‌دهد چطور نقد را بشنویم بدون اینکه عزت نفس‌مان را از دست بدهیم.",
    ),
    (
        "بیگانه",
        "آلبر کامو",
        "رمان",
        80_000,
        50,
        "مورسو، کارمند معمولی الجزیره، پس از مرگ مادرش درگیر اتفاقی می‌شود که زندگی‌اش "
        "را دگرگون می‌کند. کلاسیک کامو دربارهٔ پوچی، بی‌تفاوتی و داوری جامعه.",
    ),
    (
        "گفت‌وگو: آن‌طور که باید باشد",
        "آلیسون وود بروکس",
        "روانشناسی",
        168_000,
        None,
        "الگوهایی برای گفت‌وگویی که به فهم مشترک می‌رسد، نه به پیروزی یکی از طرف‌ها. "
        "تمرین‌ها بر شنیدن، پرسش‌گری و مدیریت لحظه‌های دشوار تکیه دارند.",
    ),
    (
        "جادوگر",
        "فریدا مک‌فادن",
        "رمان",
        219_000,
        None,
        "داستانی پرکشش از فریدا مک‌فادن دربارهٔ رازهایی که یک خانواده سال‌ها پنهان کرده "
        "است. روایتی روان‌شناختی با تعلیقی که تا صفحهٔ آخر ادامه دارد.",
    ),
    (
        "چگونه آدم‌ها را بخوانیم؟",
        "پاتریک کینگ",
        "روانشناسی",
        148_000,
        None,
        "پاتریک کینگ نشان می‌دهد چطور از زبان بدن، لحن و جزئیات روزمره به انگیزه‌های "
        "آدم‌ها نزدیک شویم. کتابی کاربردی برای گفت‌وگو، مذاکره و روابط کاری.",
    ),
    (
        "قدرت سکوت",
        "سوزان کین",
        "روانشناسی",
        135_000,
        70,
        "سوزان کین از ارزش درون‌گرایی در جهانی می‌گوید که بلندترین صدا را پاداش می‌دهد. "
        "ترکیبی از پژوهش و روایت شخصی دربارهٔ تمرکز، خلاقیت و رهبری آرام.",
    ),
    (
        "مرگ بر زمین",
        "جولز هاوارد",
        "رمان",
        245_000,
        None,
        "زنی در آستانهٔ فروپاشی خانوادگی به سفری غیرمنتظره می‌رود. رمانی دربارهٔ سوگ، "
        "بقا و چیزهایی که برای ادامه دادن لازم داریم.",
    ),
    (
        "ذات‌الریه",
        "استیو تولتز",
        "رمان",
        775_000,
        None,
        "استیو تولتز داستان سه نسل از یک خانوادهٔ عجیب را با طنزی تلخ روایت می‌کند. "
        "رمانی دربارهٔ میراث، تصادف و تلاش برای فهمیدن پدر.",
    ),
    (
        "قرارمان گرگ و میش",
        "سارا سوک",
        "رمان",
        189_000,
        None,
        "دو غریبه در شهری کوچک قرار می‌گذارند هر غروب همدیگر را ببینند. داستانی آرام "
        "دربارهٔ تنهایی، اعتماد و شروع دوباره.",
    ),
    (
        "زنده باد محدودیت",
        "دیوید اپستین",
        "روانشناسی",
        199_000,
        80,
        "دیوید اپستین نشان می‌دهد محدودیت‌های ناخواسته گاهی بهترین ایده‌ها را می‌سازند. "
        "روایت‌هایی از ورزش، هنر و کسب‌وکار که فشار را به خلاقیت تبدیل کرده‌اند.",
    ),
    (
        "تمرکز حداکثری",
        "کریس بیلی",
        "روانشناسی",
        145_000,
        None,
        "کریس بیلی چارچوبی ساده برای انتخاب اولویت‌ها و رها کردن کارهای بی‌اهمیت پیشنهاد "
        "می‌کند. کتاب پر از تمرین‌های کوتاه برای ساختن روز کاری متمرکز است.",
    ),
    (
        "فلسفه خانه",
        "امانوئل کوچیا",
        "روانشناسی",
        132_000,
        70,
        "امانوئل کوچیا از معنا و حس تعلق در خانه می‌نویسد. ترکیبی از فلسفه و خاطره "
        "دربارهٔ فضا، وسایل و زندگی روزمره.",
    ),
    (
        "ناخوانده",
        "فریدا مک‌فادن",
        "رمان",
        195_000,
        None,
        "مهمانی غریبه‌ای وارد زندگی یک زوج می‌شود و تعادل خانه را به هم می‌زند. تریلری "
        "روان‌شناختی دربارهٔ راز، سوءظن و کنترل.",
    ),
    (
        "دوستدار",
        "فریدا مک‌فادن",
        "رمان",
        180_000,
        None,
        "دوستی قدیمی وقتی یکی از دو نفر به آدمی خطرناک تبدیل می‌شود به کابوس بدل می‌شود. "
        "فریدا مک‌فادن داستان وسواس و مرزهای دوستی را می‌گوید.",
    ),
    (
        "جرقه شعله ابدی",
        "پن کول",
        "رمان",
        180_000,
        None,
        "رمانی فانتزی دربارهٔ نوجوانی که کشف می‌کند آتش درونش به نیرویی بزرگ وصل است. "
        "سفری پرحادثه دربارهٔ شجاعت و مسئولیت.",
    ),
    (
        "خانواده‌ی ووردالاک",
        "آلکسی کانستانتینوویچ تولستوی",
        "رمان",
        260_000,
        70,
        "طنزی گروتسک از آلکسی تولستوی دربارهٔ خانواده‌ای عجیب و ماجراهایش در روسیهٔ قرن "
        "نوزدهم. روایتی پرجزئیات با طنزی که سال‌ها خوانده شده است.",
    ),
    (
        "تاریکی مطلق",
        "استیون کینگ",
        "رمان",
        320_000,
        None,
        "استیون کینگ در این رمان تعلیق را تا مرز وحشت پیش می‌برد. داستان آدم‌هایی که در "
        "برابر نیرویی تاریک ناچار به انتخاب می‌شوند.",
    ),
    (
        "اولین بار که او را دیدم",
        "لورا دیو",
        "رمان",
        175_000,
        70,
        "زنی با گذشته‌ای پنهان وارد شهر کوچکی می‌شود و همه‌چیز را تغییر می‌دهد. رمانی "
        "دربارهٔ عشق، دروغ و فرصت دوباره.",
    ),
    (
        "وقتی آماده باشی",
        "برایانا ویست",
        "رمان",
        165_000,
        70,
        "داستانی دربارهٔ آدم‌هایی که همدیگر را در بدترین زمان ممکن پیدا می‌کنند. روایتی "
        "گرم از صبر، امید و انتخاب‌های کوچک.",
    ),
    (
        "قطار نیمه شب",
        "مت هیگ",
        "رمان",
        199_000,
        70,
        "مت هیگ داستانی دربارهٔ کتابخانه‌ای می‌گوید که در آن هر کتاب یک زندگی ممکن است. "
        "سفری میان انتخاب‌ها، پشیمانی و پذیرش زندگی فعلی.",
    ),
    (
        "تجارت توجه",
        "گری وینرچاک",
        "روانشناسی",
        158_000,
        None,
        "گری وینرچاک توضیح می‌دهد چطور توجه مخاطب به ارزش تبدیل می‌شود و بازاریابی چگونه "
        "آن را می‌سازد. مثال‌های کتاب از برندهای شناخته‌شده گرفته شده‌اند.",
    ),
    (
        "تجربه‌های کوچک رهایی‌بخش",
        "آن لور لکانف",
        "روانشناسی",
        129_000,
        None,
        "آن لور لکانف نشان می‌دهد رهایی از عادت‌های قدیمی با قدم‌های کوچک آغاز می‌شود. "
        "کتابی کوتاه با تمرین‌های روزانه و زبان ساده.",
    ),
    (
        "الآن شروع کن، بعداً کاملش کن",
        "راب مور",
        "روانشناسی",
        139_000,
        None,
        "راب مور دربارهٔ پشت گوش انداختن و راه‌های شکستن چرخهٔ تعویق می‌نویسد. تمرکز "
        "کتاب بر شروع کردن است، نه کامل کردن.",
    ),
    (
        "غلبه بر تعلل",
        "مکس گلدوال",
        "روانشناسی",
        142_000,
        None,
        "مکس گلدوال ریشه‌های تعلل را در ترس و کمال‌گرایی می‌جوید. راهکارها بر ساختن "
        "عادت و کاهش اصطکاک تکیه دارند.",
    ),
    (
        "در باب امیدواری",
        "آلن دوباتن",
        "روانشناسی",
        118_000,
        None,
        "آلن دوباتن امید را نه شعار، بلکه مهارتی برای زندگی روزمره می‌بیند. جستاری کوتاه "
        "دربارهٔ ناامیدی، انتظار و سازگاری.",
    ),
    (
        "دل نگران فاجعه‌ها",
        "گراهام دیوی",
        "روانشناسی",
        98_000,
        50,
        "گراهام دیوی نشان می‌دهد نگرانی مزمن چگونه ذهن را فرسوده می‌کند. کتاب با "
        "تمرین‌های شناختی راهی برای کاهش اضطراب پیشنهاد می‌دهد.",
    ),
    (
        "دبی عزیز",
        "فریدا مک‌فادن",
        "رمان",
        185_000,
        None,
        "فریدا مک‌فادن داستان زنی را می‌گوید که برای فرار از گذشته به شهری دور می‌رود. "
        "تعلیق روان‌شناختی با رازی که آرام‌آرام باز می‌شود.",
    ),
    (
        "سمی نباشیم",
        "تام استوکس",
        "روانشناسی",
        155_000,
        None,
        "تام استوکس دربارهٔ رفتارهایی می‌نویسد که بدون اینکه بدانیم به دیگران آسیب "
        "می‌زنند. راهنمایی برای رابطهٔ سالم‌تر در کار و خانواده.",
    ),
    (
        "جنگ و صلح",
        "لئو تولستوی",
        "رمان",
        650_000,
        None,
        "حماسهٔ تولستوی دربارهٔ جنگ‌های ناپلئونی و زندگی خانواده‌های اشرافی روسیه. روایتی "
        "گسترده از عشق، افتخار و بی‌معنایی جنگ.",
    ),
    (
        "چه کار کردی؟!",
        "شاری لاپنا",
        "رمان",
        178_000,
        None,
        "شاری لاپنا راز یک مهمانی را با تعلیقی روان‌شناختی دنبال می‌کند. رمانی دربارهٔ "
        "سوءظن، دروغ‌های کوچک و پیامدهایشان.",
    ),
    (
        "یازده عدد",
        "لی چایلد",
        "رمان",
        59_000,
        50,
        "لی چایلد در این رمان معمایی، ماجرایی پرپیچ‌وخم با محاسباتی دقیق می‌سازد. داستانی "
        "دربارهٔ قدرت، انتقام و نقشه‌ای که سال‌ها در انتظار مانده است.",
    ),
    (
        "تو اینجایی",
        "دیوید نیکولز",
        "رمان",
        168_000,
        None,
        "دیوید نیکولز داستان زوجی را می‌گوید که در سفر به گذشتهٔ رابطه‌شان برمی‌گردند. "
        "روایتی دربارهٔ زمان، حسرت و انتخاب دوباره.",
    ),
    (
        "دالان بهشت",
        "نازی صفوی",
        "رمان",
        99_000,
        None,
        "نازی صفوی در این رمان به زندگی زنی می‌پردازد که میان سنت و خواسته‌های خود گرفتار "
        "است. روایتی فارسی دربارهٔ خانواده، عشق و رهایی.",
    ),
    (
        "راز داوینچی",
        "دن براون",
        "رمان",
        230_000,
        None,
        "دن براون معمایی دربارهٔ نمادها، نقاشی‌های مشهور و رازی تاریخی می‌سازد. تعلیقی "
        "سریع با معماهایی که در طول کتاب حل می‌شوند.",
    ),
    (
        "چیزهای تیز",
        "گیلین فلین",
        "رمان",
        205_000,
        None,
        "گیلین فلین داستان خبرنگاری را می‌گوید که به شهر زادگاهش برمی‌گردد و پرونده‌ای "
        "قدیمی را می‌گشاید. روایتی تاریک دربارهٔ خانواده، حافظه و خشونت.",
    ),
    (
        "نابخشوده",
        "آرزو جوشن",
        "رمان",
        80_000,
        50,
        "آرزو جوشن در این رمان به زخم‌های کهنه و امکان بخشش می‌پردازد. داستانی فارسی "
        "دربارهٔ انتقام، عشق و انتخاب مسیر تازه.",
    ),
    (
        "تنگنا",
        "لئونید آندریف",
        "رمان",
        76_000,
        None,
        "لئونید آندریف در این داستان فشار روانی را تا آخرین لحظه نگه می‌دارد. روایتی "
        "کوتاه دربارهٔ ترس، تنهایی و تصمیم‌های سخت.",
    ),
    (
        "یهودای عاشق",
        "آرزو جوشن",
        "رمان",
        82_000,
        None,
        "آرزو جوشن داستان عشقی را روایت می‌کند که با خیانت و انتخاب‌های دشوار آزموده می‌شود. "
        "رمانی فارسی دربارهٔ وفاداری و رها کردن.",
    ),
    (
        "آشوب آفاق",
        "فاطمه مشایخی",
        "رمان",
        115_000,
        None,
        "فاطمه مشایخی در این رمان به زندگی آدم‌هایی می‌پردازد که در تلاطم روزگار گرفتار "
        "شده‌اند. روایتی دربارهٔ امید، ترس و جست‌وجوی معنا.",
    ),
    (
        "سازندگان",
        "دنیل پولانسکی",
        "رمان",
        158_000,
        None,
        "دنیل پولانسکی داستان گروهی از آدم‌ها را می‌گوید که می‌خواهند چیزی از نو بسازند. "
        "رمانی دربارهٔ قدرت، فریب و بهای ساختن.",
    ),
    (
        "الانتریس",
        "برندون سندرسون",
        "رمان",
        290_000,
        None,
        "برندون سندرسون دنیایی تازه با قواعد جادویی دقیق می‌سازد. ماجراجویی پرکشش "
        "دربارهٔ قدرت، مسئولیت و انتخاب‌های بزرگ.",
    ),
    (
        "پیوند ۱۳",
        "کلوئی والش",
        "رمان",
        160_000,
        70,
        "کلوئی والش داستان نوجوانانی را می‌گوید که پیوندی میان‌شان شکل می‌گیرد. رمانی "
        "دربارهٔ دوستی، وفاداری و رویارویی با ترس.",
    ),
    (
        "بادها",
        "ماریو بارگاس یوسا",
        "رمان",
        240_000,
        None,
        "ماریو بارگاس یوسا در این رمان به خاطره، سیاست و زندگی روزمرهٔ آمریکای لاتین "
        "می‌پردازد. روایتی چندلایه با نثری پرجزئیات.",
    ),
    (
        "وداع نمی‌کنیم",
        "هان کانگ",
        "رمان",
        148_000,
        None,
        "هان کانگ داستانی دربارهٔ فقدان و حافظه می‌گوید. روایتی شاعرانه از سوگ، سکوت و "
        "راه‌های ادامه دادن.",
    ),
    (
        "بازگشت الی",
        "امیکو جین",
        "رمان",
        170_000,
        None,
        "امیکو جین داستان زنی را روایت می‌کند که پس از سال‌ها به خانه برمی‌گردد. رمانی "
        "دربارهٔ خانواده، گذشته و آشتی.",
    ),
    (
        "حکم تخلیه",
        "متیو دزموند",
        "علمی",
        168_000,
        None,
        "متیو دزموند زندگی خانواده‌هایی را روایت می‌کند که در آستانهٔ بی‌خانمانی‌اند. "
        "پژوهشی روایی دربارهٔ فقر، اجاره و سیاست مسکن.",
    ),
]

_KETABRAH_TOC = ["دربارهٔ کتاب", "فصل اول", "فصل دوم"]


def _ketabrah_rows() -> list[dict]:
    """Build the 50 imported catalog rows with deterministic demo metadata."""
    rows = []
    for index, (title, author, category, price, discount, description) in enumerate(
        _KETABRAH, start=1
    ):
        rows.append(
            {
                "id": f"kb{index:02d}",
                "title": title,
                "author": author,
                "translator": None,
                "publisher": "انتشارات کتابراه",
                "category": category,
                "price": price,
                "discount_percent": discount,
                "is_new": index % 4 == 0,
                "is_bestseller": index % 5 == 0,
                "is_special_offer": index % 7 == 0,
                "description": description,
                "toc": list(_KETABRAH_TOC),
                "sample": description.split(". ")[0],
                "rating": round(3.9 + (index * 7 % 10) / 10, 1),
                "rating_count": 60 + (index * 53) % 900,
            }
        )
    return rows


_DEMO_LIBRARY = {"b1": 45, "b9": 100, "b3": 12}
_DEMO_FAVORITES = ["b2", "b7", "b12"]
_DEMO_TRANSACTIONS = [
    ("شارژ کیف پول", 200000),
    ("خرید کتاب «صد سال تنهایی»", -151000),
    ("شارژ کیف پول", 271000),
]


def _build_content(description: str, sample: str, toc: list[str]) -> str:
    paragraphs = [sample, description]
    for chapter in toc:
        paragraphs.append(f"{chapter}\n\n{description}")
    return "\n\n".join(paragraphs)


def book_rows() -> list[dict]:
    rows = []
    for raw in _BOOKS + _ketabrah_rows():
        row = dict(raw)
        row.setdefault("translator", None)
        row.setdefault("discount_percent", None)
        row.setdefault("is_new", False)
        row.setdefault("is_bestseller", False)
        row.setdefault("is_special_offer", False)
        row["content"] = _build_content(row["description"], row["sample"], row["toc"])
        row["search_text"] = normalize_text(f"{row['title']} {row['author']} {row['publisher']}")
        rows.append(row)
    return rows


async def seed_catalog(session: AsyncSession) -> int:
    """Insert catalog rows that are missing. Returns the number added."""
    existing = set((await session.scalars(select(Book.id))).all())
    added = 0
    for row in book_rows():
        if row["id"] in existing:
            continue
        session.add(Book(**row))
        added += 1
    if added:
        await session.commit()
    return added


async def ensure_demo_user(session: AsyncSession) -> User:
    user = await session.scalar(select(User).where(User.email == DEMO_EMAIL))
    if user is not None:
        return user

    user = User(
        email=DEMO_EMAIL,
        full_name="سارا محمدی",
        password_hash=hash_password(DEMO_PASSWORD),
        role="user",
    )
    wallet = Wallet(balance=320000)
    user.wallet = wallet
    wallet.transactions = [
        WalletTransaction(title=title, amount=amount) for title, amount in _DEMO_TRANSACTIONS
    ]
    user.library = [
        LibraryItem(book_id=book_id, progress=progress)
        for book_id, progress in _DEMO_LIBRARY.items()
    ]
    user.favorites = [Favorite(book_id=book_id) for book_id in _DEMO_FAVORITES]
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return user


async def ensure_admin_user(session: AsyncSession) -> User:
    """Idempotently create the demo administrator (FEAT-012, ADR-0014)."""
    user = await session.scalar(select(User).where(User.email == ADMIN_EMAIL))
    if user is not None:
        return user

    user = User(
        email=ADMIN_EMAIL,
        full_name="مدیر کتابخانه",
        password_hash=hash_password(ADMIN_PASSWORD),
        role="admin",
    )
    user.wallet = Wallet(balance=0)
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return user


async def ensure_staff_user(session: AsyncSession) -> User:
    """Demo staff account so the RBAC matrix can be tried without setup."""
    user = await session.scalar(select(User).where(User.email == STAFF_EMAIL))
    if user is not None:
        return user

    user = User(
        email=STAFF_EMAIL,
        full_name="رضا کاظمی",
        password_hash=hash_password(STAFF_PASSWORD),
        role="admin",
    )
    user.wallet = Wallet(balance=0)
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return user


async def seed_rbac(session: AsyncSession) -> None:
    """Idempotently mirror the code catalog into the database (ADR-0015)."""
    existing = set((await session.scalars(select(Permission.key))).all())
    for item in PERMISSION_CATALOG:
        if item["key"] in existing:
            continue
        session.add(
            Permission(
                key=item["key"],
                label=item["label"],
                group_name=item["group"],
                description=item["description"],
            )
        )
    await session.flush()

    permissions = {row.key: row for row in (await session.scalars(select(Permission))).all()}
    known_roles = set((await session.scalars(select(Role.key))).all())
    for definition in ROLE_CATALOG:
        if definition["key"] in known_roles:
            continue
        role = Role(
            key=definition["key"],
            name=definition["name"],
            description=definition["description"],
            is_system=True,
        )
        role.permission_rows = [
            permissions[key]
            for key in default_permissions_for(definition["key"])
            if key in permissions
        ]
        session.add(role)
    await session.commit()

    roles = {row.key: row for row in (await session.scalars(select(Role))).all()}
    users = (
        await session.scalars(select(User).options(selectinload(User.assigned_roles)))
    ).all()
    changed = False
    for user in users:
        if user.assigned_roles:
            continue
        keys = STAFF_ROLES if user.email == STAFF_EMAIL else None
        if keys is None:
            keys = ["super_admin"] if user.role == "admin" else ["member"]
        user.assigned_roles = [roles[key] for key in keys if key in roles]
        changed = True
    if changed:
        await session.commit()


async def seed_database(session: AsyncSession) -> None:
    await seed_catalog(session)
    await ensure_demo_user(session)
    await ensure_admin_user(session)
    await ensure_staff_user(session)
    await seed_rbac(session)


async def catalog_count(session: AsyncSession) -> int:
    return int(await session.scalar(select(func.count()).select_from(Book)) or 0)
