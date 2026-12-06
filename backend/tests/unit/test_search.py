from app.services.search import normalize_text, search_tokens


def test_folds_arabic_letter_variants():
    assert normalize_text("كيمياگر") == "کیمیاگر"


def test_removes_zwnj_and_harakat():
    assert normalize_text("جهان‌های موازی") == "جهانهای موازی"
    assert normalize_text("كِتَاب") == "کتاب"


def test_collapses_whitespace_and_lowercases():
    assert normalize_text("  Hello   World  ") == "hello world"


def test_tokens_drop_empties():
    assert search_tokens("  صد   سال  ") == ["صد", "سال"]
    assert search_tokens(None) == []
    assert search_tokens("   ") == []
