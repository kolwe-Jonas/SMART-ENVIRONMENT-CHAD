"""Tests for the shared CSS and the loading indicator."""
from streamlit.testing.v1 import AppTest


def _css_blocks(at: AppTest) -> str:
    return " ".join(element.value for element in at.markdown)


def test_global_css_defines_loading_mobile_and_reduced_motion_rules():
    def app():
        from modules.ui.style import inject_global_css

        inject_global_css()

    at = AppTest.from_function(app).run()
    assert not at.exception
    css = _css_blocks(at)
    assert "smart-spinner-circle" in css
    assert "prefers-reduced-motion" in css
    assert "max-width: 640px" in css
    assert "crosshair" in css


def test_loading_context_runs_and_clears():
    def app():
        from modules.ui.loading import loading

        with loading("Working"):
            pass

    at = AppTest.from_function(app).run()
    assert not at.exception
