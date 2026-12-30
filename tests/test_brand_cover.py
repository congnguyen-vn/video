import sys
import tempfile
from pathlib import Path
from unittest import mock

from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine import brand_cover


def test_badge_exists_and_has_alpha():
    assert brand_cover.BADGE_PATH.is_file(), "Missing engine/assets/brand_cover.png"
    with Image.open(brand_cover.BADGE_PATH) as im:
        assert im.mode == "RGBA"
        assert im.width >= 300 and im.height >= 80
        assert im.getchannel("A").getbbox() is not None


def test_apply_vertical_and_horizontal():
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        for name, size, orient in [
            ("v.jpg", (1080, 1920), "vertical"),
            ("h.jpg", (1920, 1080), "horizontal"),
        ]:
            src = tmp_path / name
            dst = tmp_path / f"out_{name}"
            Image.new("RGB", size, (240, 240, 240)).save(src)
            brand_cover.apply_brand_cover(src, out_path=dst, position="top_left", orientation=orient)
            assert dst.is_file()
            with Image.open(src) as a, Image.open(dst) as b:
                assert b.size == size
                diff = ImageChops.difference(a, b)
                assert diff.getbbox() is not None, f"Cover {name} was not modified"


def test_missing_logo_raises():
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "v.jpg"
        Image.new("RGB", (1080, 1920), (200, 200, 200)).save(src)
        with mock.patch.object(brand_cover, "LOGO_PATH", Path(tmp) / "missing.png"):
            try:
                brand_cover.apply_brand_cover(src)
            except FileNotFoundError:
                return
            raise AssertionError("Expected FileNotFoundError when logo is missing")


if __name__ == "__main__":
    test_badge_exists_and_has_alpha()
    test_apply_vertical_and_horizontal()
    test_missing_logo_raises()
    print("OK: all brand cover tests passed")
