"""Persian-safe text normalization shared by the catalog search (FEAT-004)."""

import re

LETTER_FOLDS = {
    "ي": "ی",
    "ك": "ک",
    "ۀ": "ه",
    "ة": "ه",
    "أ": "ا",
    "إ": "ا",
    "آ": "ا",
    "ٱ": "ا",
}


def normalize_text(value: str) -> str:
    """Remove harakat and bidi marks, fold Arabic letter variants, collapse spaces."""
    cleaned = re.sub(r"[\u064b-\u065f\u0670]", "", value)
    for source, target in LETTER_FOLDS.items():
        cleaned = cleaned.replace(source, target)
    for char in ("\u200b", "\u200c", "\u200d", "\u200e", "\u200f", "\ufeff"):
        cleaned = cleaned.replace(char, "")
    cleaned = " ".join(cleaned.split())
    return cleaned.lower()


def search_tokens(query: str | None) -> list[str]:
    if not query:
        return []
    return [token for token in normalize_text(query).split(" ") if token]
