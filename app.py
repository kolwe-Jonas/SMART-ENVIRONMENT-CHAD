import json
from pathlib import Path

import streamlit as st

from config.theme import DARK_GREEN, GREEN, LIGHT_GRAY, WATER_BLUE, WHITE

PROJECT_ROOT: Path = Path(__file__).resolve().parent
TRANSLATIONS_PATH: Path = PROJECT_ROOT / "modules" / "i18n" / "fr.json"
APP_TITLE: str = json.loads(TRANSLATIONS_PATH.read_text(encoding="utf-8"))["app_title"]
FAVICON_PATH: Path = PROJECT_ROOT / "static" / "images" / "favicon.png"

st.set_page_config(page_title=APP_TITLE, page_icon=str(FAVICON_PATH))
st.markdown(
    f"""<style>
    .stApp {{
        background-color: {WHITE};
        color: {DARK_GREEN};
    }}
    [data-testid="stSidebar"] {{
        background-color: {LIGHT_GRAY};
    }}
    button[kind="primary"] {{
        background-color: {GREEN};
        border-color: {GREEN};
    }}
    a {{
        color: {WATER_BLUE};
    }}
    </style>""",
    unsafe_allow_html=True,
)
st.title(APP_TITLE)
