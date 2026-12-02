"""The catalog must cover exactly the indicators produced by the data pipeline."""
from modules.analysis import dataset
from modules.analysis.catalog import THEMES
from modules.services import sdg


def test_catalog_covers_every_indicator():
    produced = {pair[0] for pair in dataset.WB_MAP.values()} | set(sdg.SERIES)
    cataloged = {indicator for items in THEMES.values() for indicator in items}
    assert cataloged == produced
