"""Check the distributed TTF and WOFF2 using actual shaped text."""
from io import BytesIO
from pathlib import Path
import tempfile
import unittest

from fontTools.ttLib import TTFont
from PIL import ImageFont, features

from build_font import ROOT, STEM, build
from render import BLACK, render, samples, subdivision

FONTS = [ROOT / "fonts" / f"{STEM}.{ext}" for ext in ("ttf", "woff2")]
FLAG = samples()["Bavaria"]


def load_font(path, size):
    # Reconstruct the sfnt for FreeType builds without a WOFF2 decoder.
    if path.suffix == ".woff2":
        data = BytesIO()
        with TTFont(path) as font:
            font.flavor = None
            font.save(data)
        data.seek(0)
        path = data
    return ImageFont.truetype(path, size, layout_engine=ImageFont.Layout.RAQM)


class FontTests(unittest.TestCase):
    def test_distributed_fonts_match_build(self):
        with tempfile.TemporaryDirectory() as output:
            build(Path(output))
            for path in FONTS:
                self.assertEqual(path.read_bytes(), (Path(output) / path.name).read_bytes(),
                                 f"Rebuild {path.name} with the pinned dependencies")

    def test_ligature_and_layers(self):
        for path in FONTS:
            with self.subTest(font=path.name), TTFont(path) as font:
                cmap = font.getBestCmap()
                base, *tags = [cmap[ord(c)] for c in FLAG]
                self.assertTrue(all(font["hmtx"][tag][0] == 0 for tag in tags))
                gsub = font["GSUB"].table
                self.assertEqual(gsub.FeatureList.FeatureRecord[0].FeatureTag, "rlig")
                rules = gsub.LookupList.Lookup[0].SubTable[0].ligatures[base]
                self.assertEqual([(r.Component, r.LigGlyph) for r in rules], [(tags, "bavaria")])
                self.assertEqual(font["COLR"].version, 0)
                layers = font["COLR"].ColorLayers["bavaria"]
                self.assertEqual([layer.name for layer in layers], ["edge", "cloth", "blue"])
                self.assertGreater(font["glyf"]["bavaria"].numberOfContours, 0)

    def test_rendered_colors_and_width(self):
        self.assertTrue(features.check("raqm"), "Install Pillow with libraqm enabled")
        for size in (24, 96, 256):
            for path in FONTS:
                with self.subTest(font=path.name, size=size):
                    font = load_font(path, size)
                    self.assertAlmostEqual(font.getlength(FLAG), size, delta=0.1)
                    self.assertAlmostEqual(font.getlength(FLAG * 2), 2 * size, delta=0.1)
                    image = render(FLAG, font)
                    self.assertGreater(image.width, image.height)
                    colors = {color: n for n, color in image.getcolors(size**2)}
                    for color in [(0, 159, 227, 255), (255, 255, 255, 255)]:
                        self.assertGreater(colors.get(color, 0), .1 * size**2)

    def test_incomplete_and_other_flags_do_not_render_bavaria(self):
        for path in FONTS:
            font = load_font(path, 96)
            for text in [BLACK, FLAG[:-1], subdivision("deyb"), subdivision("debe"),
                         subdivision("gbsct"), subdivision("gbeng"), subdivision("gbwls")]:
                with self.subTest(font=path.name, points=[hex(ord(c)) for c in text]):
                    self.assertEqual(render(text, font).getchannel("B").getextrema(), (0, 0))

    def test_web_font_scope(self):
        page = (ROOT / "index.html").read_text(encoding="utf-8")
        for path in FONTS:
            self.assertIn(f'download href="fonts/{path.name}"', page)
        self.assertIn('url("fonts/BavarianFlagEmoji.woff2")', page)
        self.assertIn('#custom { font-family:"Bavarian Flag Emoji"', page)


if __name__ == "__main__":
    unittest.main()
