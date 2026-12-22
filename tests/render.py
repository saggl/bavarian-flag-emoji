"""Render a local emoji font without browser fallback. Compare by eye as well."""
import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BLACK = "\U0001f3f4"


def subdivision(code):
    return BLACK + "".join(chr(0xE0000 + ord(c)) for c in code) + "\U000e007f"


def samples():
    return {
        "Bavaria": (ROOT / "bavaria.txt").read_text(encoding="utf-8"),
        "Black flag": BLACK,
        "England": subdivision("gbeng"),
        "Scotland": subdivision("gbsct"),
        "Wales": subdivision("gbwls"),
    }


def render(text, font, *, crop=True):
    from PIL import Image, ImageDraw

    x0, y0, x1, y1 = font.getbbox(text)
    canvas = Image.new("RGBA", (max(1, x1 - x0), max(1, y1 - y0)))
    ImageDraw.Draw(canvas).text((-x0, -y0), text, font=font, embedded_color=True, fill="black")
    box = canvas.getbbox()
    if box is None:
        raise ValueError("No visible pixels. Check the font and its supported sizes.")
    return canvas.crop(box) if crop else canvas


def same_pixels(left, right):
    return left.size == right.size and left.tobytes() == right.tobytes()


def main():
    from PIL import Image, ImageDraw, ImageFont, features

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("font", type=Path)
    parser.add_argument("--size", type=int, default=109, help="Pixel size supported by the font")
    parser.add_argument("--output", type=Path, default=ROOT / "rendered")
    args = parser.parse_args()
    if not features.check("raqm"):
        parser.error("Use a Pillow build with libraqm for text shaping.")
    font = ImageFont.truetype(str(args.font), args.size, layout_engine=ImageFont.Layout.RAQM)
    images = {name: render(text, font) for name, text in samples().items()}
    reference = Image.open(ROOT / "artwork/bavaria-512.png").convert("RGBA")
    cells = {"Reference PNG": reference, **images}
    width = max(160, max(img.width for img in images.values()) + 24)
    height = max(172, max(img.height for img in images.values()) + 52)
    sheet = Image.new("RGB", (width * 3, height * 2), "#f2f5f8")
    draw = ImageDraw.Draw(sheet)
    for i, (name, image) in enumerate(cells.items()):
        if image is reference:
            image.thumbnail((width - 24, height - 46))
        x, y = (i % 3) * width, (i // 3) * height
        sheet.paste(image, (x + (width - image.width) // 2, y + (height - 28 - image.height) // 2), image)
        draw.text((x + width // 2, y + height - 20), name, fill="#192638", anchor="mm", font_size=15)
    args.output.mkdir(parents=True, exist_ok=True)
    sheet.save(args.output / "comparison.png")
    print(font.getname(), "RAQM", features.version("raqm"))
    print("Bavaria matches the plain black flag:", same_pixels(images["Bavaria"], images["Black flag"]))
    print("Inspect", args.output / "comparison.png", "for a flag, missing glyph or other fallback.")
    print("A pixel difference alone cannot establish support.")


if __name__ == "__main__":
    main()
