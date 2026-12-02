from pathlib import Path

from config import theme
from modules.ui import images


def test_theme_imports() -> None:
    assert theme.COLORWAY == [theme.WATER_BLUE, theme.GREEN, theme.DARK_GREEN]


def test_static_images_are_resolvable() -> None:
    project_root: Path = Path(__file__).resolve().parents[1]
    image_directory: Path = project_root / images.IMG_DIR

    assert image_directory.is_dir()
    image_paths: list[Path] = [
        path
        for path in image_directory.iterdir()
        if path.suffix.lower() in images.EXTS
    ]
    assert image_paths

    for image_path in image_paths:
        resolved_image: Path | None = images._find(image_path.stem)
        assert resolved_image is not None
        assert resolved_image.is_file()
