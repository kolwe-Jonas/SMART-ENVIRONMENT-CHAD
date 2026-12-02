"""Tests for the i18n helper."""
import json

from modules.i18n import I18N_DIR, SUPPORTED_LANGUAGES, is_rtl, t


def _keys(lang: str) -> set[str]:
    return set(json.loads((I18N_DIR / f"{lang}.json").read_text(encoding="utf-8")))


def test_all_languages_have_same_keys() -> None:
    reference = _keys("fr")
    for lang in SUPPORTED_LANGUAGES:
        assert _keys(lang) == reference, f"Key mismatch in {lang}.json"


def test_t_translates_and_falls_back() -> None:
    assert t("app_title", "en")
    assert t("unknown_key_xyz", "ar") == "unknown_key_xyz"
    assert t("app_title", "xx") == t("app_title", "fr")


def test_is_rtl() -> None:
    assert is_rtl("ar")
    assert not is_rtl("fr")
    assert not is_rtl("en")


def test_every_catalog_indicator_has_a_translation() -> None:
    from modules.analysis.catalog import THEMES

    reference = _keys("fr")
    for indicators in THEMES.values():
        for indicator in indicators:
            assert f"ind_{indicator}" in reference
