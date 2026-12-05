"""Real-browser end-to-end coverage for the Streamlit app."""
from __future__ import annotations

import re
from pathlib import Path

import pytest

pytest.importorskip("playwright")

from playwright.sync_api import Browser, Page, Playwright, expect


def _select_language(page: Page, language_label: str) -> None:
    """Select a language through the visible Streamlit language control."""
    page.get_by_role("combobox", name="Langue").click(no_wait_after=True)
    page.get_by_role("option", name=language_label, exact=True).click(no_wait_after=True)


def _open_app(page: Page, url: str) -> None:
    """Wait for the app document without waiting for Streamlit's persistent connection."""
    page.goto(url, wait_until="domcontentloaded")


def _assert_no_streamlit_exception(page: Page) -> None:
    """Assert the rendered page contains no Streamlit exception block."""
    expect(page.locator('[data-testid="stException"]')).to_have_count(0)


@pytest.mark.e2e
def test_french_home_has_navigation_metrics_and_no_exception(page: Page, app_url: str) -> None:
    pytest.importorskip("playwright")

    _open_app(page, app_url)
    expect(page.get_by_role("heading", name="SMART ENVIRONMENT CHAD", exact=True)).to_be_visible()
    for label in ("Accueil", "Tableau de bord", "Importer mes données"):
        expect(page.get_by_text(label, exact=True)).to_be_visible()
    metric_values = page.locator('[data-testid="stMetricValue"]').filter(has_text="%")
    expect(metric_values.first).to_be_visible()
    assert metric_values.count() >= 3
    _assert_no_streamlit_exception(page)


@pytest.mark.e2e
def test_arabic_home_uses_rtl_and_arabic_navigation(page: Page, app_url: str) -> None:
    pytest.importorskip("playwright")

    _open_app(page, app_url)
    _select_language(page, "العربية")
    expect(page.get_by_text("الرئيسية", exact=True)).to_be_visible()
    expect(page.locator('[data-testid="stMain"]')).to_have_css("direction", "rtl")
    _assert_no_streamlit_exception(page)


@pytest.mark.e2e
def test_hygiene_dashboard_chart_and_projection_note(page: Page, app_url: str) -> None:
    pytest.importorskip("playwright")

    _open_app(page, app_url)
    # All three home cards share one label; hygiene is the third card in source order.
    page.get_by_role("button", name="Voir le détail", exact=True).nth(2).click()
    expect(page.get_by_role("heading", name="Tableau de bord")).to_be_visible()
    expect(page.get_by_role("radio", name="Hygiène")).to_be_checked()
    expect(page.locator(".js-plotly-plot").first).to_be_visible()
    expect(page.get_by_role("button", name="Stop")).to_have_count(0)

    projection_toggle = page.get_by_role("switch", name="Afficher la projection de tendance").first
    page.get_by_text("Afficher la projection de tendance", exact=True).click()
    expect(projection_toggle).to_be_checked()
    expect(page.get_by_text(re.compile(r"^Projection de la tendance linéaire récente"))).to_be_visible()
    _assert_no_streamlit_exception(page)


@pytest.mark.e2e
def test_iphone_has_no_horizontal_overflow_on_home_and_dashboard(
    browser: Browser, playwright: Playwright, app_url: str
) -> None:
    pytest.importorskip("playwright")

    context = browser.new_context(**playwright.devices["iPhone 13"])
    try:
        page = context.new_page()
        _open_app(page, app_url)
        expect(page.get_by_role("heading", name="SMART ENVIRONMENT CHAD")).to_be_visible()
        home_overflow = page.evaluate(
            "document.documentElement.scrollWidth <= document.documentElement.clientWidth + 1"
        )
        assert home_overflow

        _open_app(page, f"{app_url}/dashboard")
        expect(page.get_by_role("heading", name="Tableau de bord")).to_be_visible()
        dashboard_overflow = page.evaluate(
            "document.documentElement.scrollWidth <= document.documentElement.clientWidth + 1"
        )
        assert dashboard_overflow
        _assert_no_streamlit_exception(page)
    finally:
        context.close()


@pytest.mark.e2e
def test_import_report_and_pdf_download(page: Page, app_url: str, tmp_path: Path) -> None:
    pytest.importorskip("playwright")

    csv_path = tmp_path / "import-e2e.csv"
    csv_path.write_text(
        "annee;acces_eau\n"
        "2018;41,5\n"
        "2019;43\n"
        "2020;44,8\n"
        "2020;45,2\n"
        "2021;abc\n"
        ";60\n"
        "2022;140\n",
        encoding="utf-8",
    )
    _open_app(page, f"{app_url}/import")
    expect(page.get_by_text("Mode développement local", exact=False)).to_be_visible()
    page.locator('input[type="file"]').set_input_files(csv_path)

    input_metric = page.locator('[data-testid="stMetric"]').filter(has_text="Observations lues")
    output_metric = page.locator('[data-testid="stMetric"]').filter(has_text="Observations conservées")
    expect(input_metric).to_contain_text("7")
    expect(output_metric).to_contain_text("3")

    with page.expect_download() as download_info:
        page.get_by_role("button", name="Télécharger le rapport (PDF)").click()
    pdf_path = download_info.value.path()
    assert pdf_path is not None
    assert Path(pdf_path).read_bytes().startswith(b"%PDF")
    _assert_no_streamlit_exception(page)


@pytest.mark.e2e
def test_import_page_stays_closed_without_local_bypass(page: Page, closed_app_url: str) -> None:
    pytest.importorskip("playwright")

    _open_app(page, closed_app_url)
    expect(page.get_by_role("heading", name="SMART ENVIRONMENT CHAD")).to_be_visible()
    page.get_by_role("link", name="Importer mes données").click()
    expect(page.get_by_text(re.compile(r"Connexion requise|La connexion n'est pas encore configurée")).first).to_be_visible()
    expect(page.locator('input[type="file"]')).to_have_count(0)
    _assert_no_streamlit_exception(page)
