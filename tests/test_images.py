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


@pytest.mark.parametrize("position", ["center", "left top", "right bottom"])
def test_set_background_accepts_known_positions(monkeypatch, position):
    monkeypatch.setattr(images.st, "markdown", lambda *args, **kwargs: None)

    images.set_background("bg_accueil", position=position)


@pytest.mark.parametrize("position", ["center; --x:1", "url(javascript:alert(1))", None])
def test_set_background_rejects_untrusted_positions(position):
    with pytest.raises(ValueError, match="Invalid background position"):
        images.set_background("bg_accueil", position=position)


@pytest.mark.parametrize("veil", [-0.1, 1.1, float("nan"), "0.5; --x:1", True])
def test_set_background_rejects_invalid_veil(veil):
    with pytest.raises(ValueError, match="veil"):
        images.set_background("bg_accueil", veil=veil)
