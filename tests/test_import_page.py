"""The import page renders in every language when no file is uploaded."""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

PAGE = str(Path(__file__).resolve().parent.parent / "pages" / "2_import.py")


@pytest.mark.parametrize("lang", ["fr", "ar", "en"])
def test_page_renders_without_file(lang):
    at = AppTest.from_file(PAGE, default_timeout=20)
    at.session_state["lang"] = lang
    at.run()
    assert not at.exception
