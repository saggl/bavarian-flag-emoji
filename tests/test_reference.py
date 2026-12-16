"""Offline checks for the UTF-8 sample, browser fixtures and artwork."""
from html.parser import HTMLParser
import os
import unittest
from xml.etree import ElementTree

from PIL import Image, ImageFont

from render import ROOT, render, same_pixels, samples, subdivision


class Glyphs(HTMLParser):
    def __init__(self):
        super().__init__()
        self.values = {}
        self.current = None

    def handle_starttag(self, tag, attrs):
        if tag == "div":
            self.current = dict(attrs).get("id")

    def handle_data(self, data):
        if self.current:
            self.values[self.current] = self.values.get(self.current, "") + data

    def handle_endtag(self, tag):
        if tag == "div":
            self.current = None


class ReferenceTests(unittest.TestCase):
    def test_exact_utf8(self):
        flag = (ROOT / "bavaria.txt").read_bytes()
        self.assertEqual(len(flag), 24)
        self.assertEqual(list(map(ord, flag.decode("utf-8"))),
                         [0x1F3F4, 0xE0064, 0xE0065, 0xE0062, 0xE0079, 0xE007F])
        self.assertEqual(flag.decode("utf-8"), subdivision("deby"))

    def test_browser_matches_font_samples(self):
        page = Glyphs()
        page.feed((ROOT / "index.html").read_text(encoding="utf-8"))
        self.assertEqual(page.values, {
            name.split()[0].lower(): value for name, value in samples().items()
        })
        self.assertEqual(len(set(page.values.values())), 5)

    def test_vector(self):
        root = ElementTree.parse(ROOT / "artwork/bavaria.svg").getroot()
        self.assertEqual(root.get("viewBox"), "0 0 1440 960")
        colors = {node.get("fill") for node in root.iter()}
        self.assertTrue({"#fff", "#009fe3"} <= colors)

    def test_png_exports(self):
        for size in (128, 512):
            with self.subTest(size=size), Image.open(ROOT / f"artwork/bavaria-{size}.png") as image:
                self.assertEqual(image.size, (size, size))
                self.assertEqual(image.mode, "RGBA")
                self.assertEqual(image.getpixel((0, 0))[3], 0)
                self.assertEqual(image.getpixel((size // 2, size // 2))[3], 255)
                pixels = [image.getpixel((x, y))[:3] for x in range(0, size, 4)
                          for y in range(0, size, 4) if image.getpixel((x, y))[3] > 200]
                self.assertGreater(len(pixels), (size // 4)**2 / 2)
                self.assertGreater(sum(b > 170 and r < 50 for r, g, b in pixels), len(pixels) / 3)
                self.assertGreater(sum(min(p) > 200 for p in pixels), len(pixels) / 3)

    @unittest.skipUnless(os.getenv("EMOJI_FONT"), "Set EMOJI_FONT to a font with the three UK flags")
    def test_font_controls(self):
        font = ImageFont.truetype(os.environ["EMOJI_FONT"], int(os.getenv("EMOJI_SIZE", "109")),
                                  layout_engine=ImageFont.Layout.RAQM)
        images = {name: render(text, font) for name, text in samples().items()}
        controls = [images[name] for name in ("Black flag", "England", "Scotland", "Wales")]
        self.assertEqual(len({(im.size, im.tobytes()) for im in controls}), 4)
        self.assertTrue(same_pixels(images["Bavaria"], render(subdivision("deby"), font)))


if __name__ == "__main__":
    unittest.main()
