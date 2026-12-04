"""The Streamlit config must keep the public-deployment safeguards."""
import tomllib
from pathlib import Path

CONFIG = tomllib.loads(
    (Path(__file__).resolve().parent.parent / ".streamlit" / "config.toml").read_text(encoding="utf-8")
)


def test_public_deployment_safeguards():
    assert CONFIG["server"]["maxUploadSize"] <= 10
    assert CONFIG["server"]["enableStaticServing"] is True
    assert CONFIG["client"]["showErrorDetails"] == "none"
    assert CONFIG["browser"]["gatherUsageStats"] is False
