"""Capture representative desktop and mobile screenshots of the local Streamlit app."""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

from playwright.sync_api import Browser, BrowserContext, Page, expect, sync_playwright

ROOT: Path = Path(__file__).resolve().parents[1]
OUTPUT_DIR: Path = ROOT / "data" / "samples" / "screenshots"
IMPORT_CSV: str = (
    "annee;acces_eau\n"
    "2018;41,5\n"
    "2019;43\n"
    "2020;44,8\n"
    "2020;45,2\n"
    "2021;abc\n"
    ";60\n"
    "2022;140\n"
)


def _choose_language(page: Page, language: str) -> None:
    """Choose a language using the visible language selector."""
    page.get_by_role("combobox").first.click()
    page.get_by_role("option", name=language, exact=True).click()


def _capture(page: Page, filename: str) -> Path:
    """Save a full-page screenshot at the requested relative path."""
    path = OUTPUT_DIR / filename
    page.screenshot(path=str(path), full_page=True)
    return path


def _first_load_metrics(page: Page, context: BrowserContext, url: str) -> tuple[int, int]:
    """Measure HTTP requests and encoded response bytes for the first home load."""
    cdp = context.new_cdp_session(page)
    request_ids: set[str] = set()
    totals = {"response_bytes": 0}
    cdp.on("Network.requestWillBeSent", lambda event: request_ids.add(event["requestId"]))
    cdp.on(
        "Network.loadingFinished",
        lambda event: totals.__setitem__(
            "response_bytes",
            totals["response_bytes"] + int(event.get("encodedDataLength", 0)),
        ),
    )
    cdp.send("Network.enable")
    page.goto(url)
    expect(page.get_by_role("heading", name="SMART ENVIRONMENT CHAD")).to_be_visible()
    expect(page.locator('[data-testid="stMetricValue"]').first).to_be_visible()
    expect(page.get_by_role("button", name="Stop")).to_have_count(0)
    return len(request_ids), totals["response_bytes"]


def _open_hygiene_dashboard(page: Page, url: str) -> None:
    """Navigate from home to the hygiene dashboard card."""
    page.goto(url)
    _choose_language(page, "Français")
    # The three cards share a button label; hygiene is third in source order.
    page.get_by_role("button", name="Voir le détail", exact=True).nth(2).click()
    expect(page.get_by_role("heading", name="Tableau de bord")).to_be_visible()
    expect(page.get_by_role("radio", name="Hygiène")).to_be_checked()
    expect(page.get_by_role("button", name="Stop")).to_have_count(0)


def _capture_mobile(
    browser: Browser, devices: dict[str, dict[str, object]], url: str
) -> Path:
    """Capture the French home page using Playwright's iPhone 13 emulation."""
    context = browser.new_context(**devices["iPhone 13"])
    try:
        page = context.new_page()
        page.goto(url)
        expect(page.get_by_role("heading", name="SMART ENVIRONMENT CHAD")).to_be_visible()
        return _capture(page, "03-accueil-fr-mobile.png")
    finally:
        context.close()


def main() -> None:
    """Run the app locally, capture seven pages, and report transfer metrics."""
    sys.path.insert(0, str(ROOT))
    from tests.e2e.server import BYPASS_ENV, run_app

    expect.set_options(timeout=20_000)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    screenshots: list[Path] = []
    with run_app({BYPASS_ENV: "1"}) as url, sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        try:
            desktop = browser.new_context(viewport={"width": 1366, "height": 900})
            try:
                page = desktop.new_page()
                request_count, transferred_bytes = _first_load_metrics(page, desktop, url)
                screenshots.append(_capture(page, "01-accueil-fr-bureau.png"))

                _choose_language(page, "العربية")
                expect(page.get_by_text("الرئيسية", exact=True)).to_be_visible()
                screenshots.append(_capture(page, "02-accueil-ar-bureau.png"))
            finally:
                desktop.close()

            screenshots.append(_capture_mobile(browser, playwright.devices, url))

            desktop = browser.new_context(viewport={"width": 1366, "height": 900})
            try:
                page = desktop.new_page()
                _open_hygiene_dashboard(page, url)
                screenshots.append(_capture(page, "04-tableau-de-bord-hygiene-fr.png"))

                page.get_by_text("Afficher la projection de tendance", exact=True).click()
                expect(page.get_by_text("Projection de la tendance linéaire récente", exact=False)).to_be_visible()
                expect(page.get_by_role("button", name="Stop")).to_have_count(0)
                screenshots.append(_capture(page, "05-tableau-de-bord-projection-fr.png"))

                _choose_language(page, "العربية")
                expect(page.get_by_text("الرئيسية", exact=True)).to_be_visible()
                expect(page.get_by_role("button", name="Stop")).to_have_count(0)
                screenshots.append(_capture(page, "06-tableau-de-bord-ar.png"))
            finally:
                desktop.close()

            with tempfile.TemporaryDirectory(prefix="smart-e2e-") as temp_dir:
                csv_path = Path(temp_dir) / "import-e2e.csv"
                csv_path.write_text(IMPORT_CSV, encoding="utf-8")
                desktop = browser.new_context(viewport={"width": 1366, "height": 900})
                try:
                    page = desktop.new_page()
                    page.goto(f"{url}/import")
                    expect(page.get_by_text("Mode développement local", exact=False)).to_be_visible()
                    page.locator('input[type="file"]').set_input_files(csv_path)
                    expect(
                        page.locator('[data-testid="stMetric"]').filter(has_text="Observations lues")
                    ).to_contain_text("7")
                    expect(
                        page.locator('[data-testid="stMetric"]').filter(
                            has_text="Observations conservées"
                        )
                    ).to_contain_text("3")
                    expect(page.get_by_role("button", name="Stop")).to_have_count(0)
                    screenshots.append(_capture(page, "07-import-rapport-fr.png"))
                finally:
                    desktop.close()
        finally:
            browser.close()

    print(f"Premier chargement de l'accueil : {request_count} requêtes, {transferred_bytes} octets transférés.")
    for path in screenshots:
        print(f"{path}: {path.stat().st_size} octets")


if __name__ == "__main__":
    main()
