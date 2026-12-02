"""Minimal i18n helper: one JSON dictionary per language, French fallback."""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

I18N_DIR = Path(__file__).resolve().parent
DEFAULT_LANG = "fr"
SUPPORTED_LANGUAGES: dict[str, str] = {"fr": "Français", "ar": "العربية", "en": "English"}
RTL_LANGUAGES = {"ar"}


@lru_cache(maxsize=None)
def _load(lang: str) -> dict[str, str]:
    """Load the dictionary of one language."""
    return json.loads((I18N_DIR / f"{lang}.json").read_text(encoding="utf-8"))


def t(key: str, lang: str = DEFAULT_LANG, **kwargs: object) -> str:
    """Translate a key; fall back to French, then to the key itself. kwargs fill {placeholders}."""
    lang = lang if lang in SUPPORTED_LANGUAGES else DEFAULT_LANG
    text = _load(lang).get(key) or _load(DEFAULT_LANG).get(key) or key
    return text.format(**kwargs) if kwargs else text


def is_rtl(lang: str) -> bool:
    """Return True for right-to-left languages."""
    return lang in RTL_LANGUAGES
