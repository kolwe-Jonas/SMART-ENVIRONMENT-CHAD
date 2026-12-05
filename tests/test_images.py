"""Tests for safe image-name lookup."""
import pytest

from modules.ui import images


@pytest.mark.parametrize("name", ["bg_accueil", "logo_symbole", "illus_eau"])
def test_find_accepts_existing_image_names(name):
    image_path = images._find(name)

    assert image_path is not None
    assert image_path.is_file()
    assert image_path.parent == images.IMG_DIR


@pytest.mark.parametrize("name", ["../secret", "a b", "x';}", ""])
def test_find_rejects_invalid_image_names(name):
    with pytest.raises(ValueError):
        images._find(name)


def test_find_rejects_valid_but_missing_image():
    with pytest.raises(ValueError, match="Image not found"):
        images._find("image_inexistante")
