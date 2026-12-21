"""Compare a DE-BY build with its unmodified Debian 2.051 font."""
from collections import Counter
import hashlib
from pathlib import Path
import sys

from fontTools.ttLib import TTFont
from PIL import ImageFont, features
import uharfbuzz as hb

from noto_coverage import noto_codes
from render import samples, subdivision, render, same_pixels

if not __debug__:
    raise SystemExit("Run without Python optimization to enable all checks.")

original, pilot, test_data = map(Path, sys.argv[1:])
baselines = {
    "dac5c27651082d6c53dab5081f50d2022ddf6877d730fa919cf6a4fc2af22de0": "2.051-0+deb13u1",
    "4fb036f372153c0eb66122b76783bd4aa8c3972f0cb9bd9d0a58bd8a16521540": "2.051-1",
}
digest = hashlib.sha256(original.read_bytes()).hexdigest()
if digest not in baselines:
    raise SystemExit(f"Unrecognized Debian baseline SHA-256: {digest}")
print(f"Debian baseline: {baselines[digest]}")
assert hashlib.sha256(test_data.read_bytes()).hexdigest() == "1d8a944f88d7952f7ef7c5167fef3c67995bcae24543949710231b03a201acda"
assert features.check("raqm")
fonts = [TTFont(path) for path in (original, pilot)]
old, new = fonts
before, after = map(noto_codes, fonts)
assert len(before) == 100 and after == before | {"deby"}
assert len(new.getGlyphOrder()) == 1 + len(old.getGlyphOrder())
assert old.getBestCmap().keys() == new.getBestCmap().keys()
print("Subdivision ligatures 100 -> 101. Only deby added. No new code points.")


def bitmaps(font):
    return Counter(bitmap.imageData for bitmap in font["CBDT"].strikeData[0].values())


stock, changed = map(bitmaps, fonts)
assert stock <= changed
extra, = (changed - stock).elements()
print(f"Bitmaps {stock.total()} -> {changed.total()}. All original PNG bytes preserved.")
renderers = [ImageFont.truetype(path, 109, layout_engine=ImageFont.Layout.RAQM)
             for path in (original, pilot)]
shaper = hb.Font(hb.Face(pilot.read_bytes()))


def shape(text, shaper):
    buffer = hb.Buffer()
    buffer.add_str(text)
    buffer.guess_segment_properties()
    hb.shape(shaper, buffer)
    return [g.codepoint for g in buffer.glyph_infos]


flag = samples()["Bavaria"]
assert flag == subdivision("deby")
glyph, = shape(flag, shaper)
assert new["CBDT"].strikeData[0][new.getGlyphName(glyph)].imageData == extra
assert not same_pixels(*(render(flag, font) for font in renderers))
print(f"Bavaria shapes to one glyph (GID {glyph}), exactly the added bitmap.")


def compare(text):
    assert renderers[0].getbbox(text) == renderers[1].getbbox(text), repr(text)
    rasters = [render(text, font, crop=False) for font in renderers]
    assert same_pixels(*rasters), repr(text)
    assert renderers[0].getlength(text) == renderers[1].getlength(text), repr(text)


for code in sorted(before):
    compare(subdivision(code))
for text in (samples()["Black flag"], flag[:-1], subdivision("dehe"), subdivision("debx")):
    compare(text)
print("All 100 existing subdivisions, the plain black flag, an incomplete tag sequence")
print("and two unsupported sequences have identical pixels and advances.")

counts = Counter()
for line in test_data.read_text(encoding="utf-8").splitlines():
    body = line.partition("#")[0].strip()
    if not body:
        continue
    codes, status = body.split(";")
    compare("".join(chr(int(cp, 16)) for cp in codes.split()))
    counts[status.strip()] += 1
assert counts["fully-qualified"] == 3944
print(f"All {counts.total()} Emoji 17 test entries have identical pixels and advances.")
print(dict(counts))
