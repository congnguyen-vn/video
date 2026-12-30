from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ASSETS = Path(__file__).resolve().parent / "assets"
LOGO_PATH = ASSETS / "logo.png"
FONT_PATH = ASSETS / "fonts" / "Montserrat.ttf"
BADGE_PATH = ASSETS / "brand_cover.png"
BRAND_NAME = "Du Lịch Phú Dũng"


def build_brand_badge(out_path=BADGE_PATH):
    """Render the RGBA brand badge and return its output path."""
    with Image.open(LOGO_PATH) as source:
        logo = source.convert("RGBA")
    logo_bounds = logo.getchannel("A").getbbox()
    if logo_bounds is None:
        raise ValueError(f"Logo is fully transparent: {LOGO_PATH}")
    logo = logo.crop(logo_bounds)
    logo_height = 76
    logo = logo.resize(
        (max(1, round(logo.width * logo_height / logo.height)), logo_height),
        Image.Resampling.LANCZOS,
    )

    font = ImageFont.truetype(str(FONT_PATH), 38)
    font.set_variation_by_name("Bold")
    left, top, right, bottom = font.getbbox(BRAND_NAME)
    text_width, text_height = right - left, bottom - top

    pad_x, pad_y, gap = 22, 14, 16
    content_height = max(logo.height, text_height)
    width = 2 * pad_x + logo.width + gap + text_width
    height = 2 * pad_y + content_height
    badge = Image.new("RGBA", (width, height))
    draw = ImageDraw.Draw(badge)
    draw.rounded_rectangle((0, 0, width - 1, height - 1), radius=24, fill=(15, 20, 28, 205))
    badge.alpha_composite(logo, (pad_x, (height - logo.height) // 2))
    draw.text(
        (pad_x + logo.width + gap - left, (height - text_height) // 2 - top),
        BRAND_NAME,
        font=font,
        fill="white",
    )

    out_path = Path(out_path)
    badge.save(out_path, format="PNG")
    return out_path


def apply_brand_cover(img_path, out_path=None, position="top_left", orientation="vertical"):
    """Place the badge at a safe-area corner and save in place by default."""
    if orientation not in {"vertical", "horizontal"}:
        raise ValueError(f"Unsupported cover orientation: {orientation}")
    if not LOGO_PATH.is_file():
        raise FileNotFoundError(f"Missing logo: {LOGO_PATH}")

    with Image.open(BADGE_PATH) as source:
        badge = source.convert("RGBA")
    with Image.open(img_path) as source:
        cover = source.convert("RGBA")

    margin_x = 48
    margin_y = 240 if orientation == "vertical" else 48
    right = cover.width - margin_x - badge.width
    bottom = cover.height - margin_y - badge.height
    if right < margin_x or bottom < margin_y:
        raise ValueError(f"Badge does not fit the safe area of the {cover.width}x{cover.height} cover")

    positions = {
        "top_left": (margin_x, margin_y),
        "top_right": (right, margin_y),
        "bottom_left": (margin_x, bottom),
        "bottom_right": (right, bottom),
    }
    if position not in positions:
        raise ValueError(f"Unsupported badge position: {position}")
    cover.alpha_composite(badge, positions[position])

    target = Path(img_path if out_path is None else out_path)
    if target.suffix.lower() in {".jpg", ".jpeg", ".jfif"}:
        cover = cover.convert("RGB")
    cover.save(target)
    return target


if __name__ == "__main__":
    print(build_brand_badge())
