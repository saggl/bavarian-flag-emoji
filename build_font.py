"""Build the color emoji fonts and render their PNG previews."""
from math import ceil, sin, tau
from pathlib import Path
from xml.etree import ElementTree

from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from PIL import Image, ImageDraw, ImageFont, features

ROOT = Path(__file__).resolve().parent
NAME = "Bavarian Flag Emoji"
STEM = NAME.replace(" ", "")
VERSION = "1.001"
EM = 2048
# OpenType timestamps use the 1904 epoch. Freeze both for repeatable builds.
EPOCH = 3880224000


def clip(points, axis, bound, sign):
    """Clip a convex polygon to one side of a flag edge."""
    result = []
    for p, q in zip(points, points[1:] + points[:1]):
        start, end = sign * (p[axis] - bound), sign * (q[axis] - bound)
        if start >= 0:
            result.append(p)
        if (start < 0) != (end < 0):
            t = start / (start - end)
            result.append(tuple(a + (b - a) * t for a, b in zip(p, q)))
    return result


def artwork():
    # The reference uses a two-by-two checkerboard under an affine transform.
    svg = ElementTree.parse(ROOT / "artwork/bavaria.svg").getroot()
    _, _, width, height = map(float, svg.get("viewBox").split())
    pattern = svg.find(".//{*}pattern")
    matrix = pattern.get("patternTransform").removeprefix("matrix(").removesuffix(")")
    a, b, c, d, tx, ty = map(float, matrix.split())
    color = bytes.fromhex(pattern.find("{*}path").get("fill").lstrip("#"))
    cells = []
    # Cell bounds of the four flag corners in pattern coordinates.
    for i in range(-2, 6):
        for j in range(-4, 3):
            if (i + j) % 2:
                continue
            points = [((a*u + c*v + tx)/width, (b*u + d*v + ty)/height)
                      for u, v in [(i, j), (i, j+1), (i+1, j+1), (i+1, j)]]
            for axis in (0, 1):
                points = clip(clip(points, axis, 0, 1), axis, 1, -1)
            if points:
                cells.append(points)
    if len(cells) != 16:
        raise ValueError("Check the blue cell bounds against artwork/bavaria.svg")
    return cells, tuple(n/255 for n in color) + (1.0,)


def wave(points):
    """Bend both the field and the lozenges along the same wave."""
    contour = []
    for (x, y), (x1, y1) in zip(points, points[1:] + points[:1]):
        steps = max(1, ceil(abs(x1 - x) * 64))
        for i in range(steps):
            u, v = x + (x1 - x)*i/steps, y + (y1 - y)*i/steps
            t = tau*u
            offset = .057*sin(t + .14) + .008*sin(2*t - .6) - .025*(u - .5)
            pt = (round(EM*(.02 + .96*u)), round(EM*(.62 - .64*v + offset)))
            if not contour or contour[-1] != pt:
                contour.append(pt)
    return contour


def outline(*contours):
    pen = TTGlyphPen(None)
    for contour in contours:
        pen.moveTo(contour[0])
        for point in contour[1:]:
            pen.lineTo(point)
        pen.closePath()
    return pen.glyph()


def build(destination):
    cells, blue = artwork()
    base = wave([(0, 0), (1, 0), (1, 1), (0, 1)])
    rim = wave([(-.006, -.009), (1.006, -.009), (1.006, 1.009), (-.006, 1.009)])
    diamonds = [wave(cell) for cell in cells]
    glyphs = {
        ".notdef": outline([(140, 0), (140, 1400), (900, 1400), (900, 0)],
                           [(230, 90), (810, 90), (810, 1310), (230, 1310)]),
        "space": outline(),
        "blackFlag": outline(base),
        # A renderer without COLR still has a monochrome lozenge outline.
        "bavaria": outline(rim, base[::-1], *diamonds),
        "edge": outline(rim),
        "cloth": outline(base),
        "blue": outline(*diamonds),
    }
    mapping = {32: "space", 0x1F3F4: "blackFlag"}
    sequence = (ROOT / "bavaria.txt").read_text(encoding="utf-8")
    for char in sequence[1:]:
        name = f"tag{ord(char):X}"
        mapping[ord(char)] = name
        glyphs[name] = outline()

    fb = FontBuilder(EM, isTTF=True)
    fb.font.recalcTimestamp = False
    fb.font["head"].fontRevision = float(VERSION)
    fb.font["head"].created = fb.font["head"].modified = EPOCH
    fb.setupGlyphOrder(list(glyphs))
    fb.setupCharacterMap(mapping)
    fb.setupGlyf(glyphs)
    metrics = {name: (EM if g.numberOfContours else 0, getattr(g, "xMin", 0))
               for name, g in glyphs.items()}
    metrics["space"] = (EM // 4, 0)
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=1638, descent=-410)
    fb.setupNameTable({
        "familyName": NAME, "styleName": "Regular", "fullName": NAME,
        "uniqueFontIdentifier": f"{VERSION};{STEM}", "psName": STEM,
        "version": f"Version {VERSION}", "copyright": "Copyright (c) 2026 Christian Sagstetter",
        "licenseDescription": (ROOT / "LICENSE").read_text(encoding="utf-8"),
        "licenseInfoURL": "https://github.com/saggl/bavarian-flag-emoji/blob/main/LICENSE",
    })
    fb.setupOS2(sTypoAscender=1638, sTypoDescender=-410, usWinAscent=1638,
                usWinDescent=410, fsType=0, fsSelection=0x40)
    fb.setupPost()
    fb.setupCPAL([[(.49, .63, .73, 1.), (1., 1., 1., 1.), blue, (0., 0., 0., 1.)]])
    fb.setupCOLR({"bavaria": [("edge", 0), ("cloth", 1), ("blue", 2)],
                  "blackFlag": [("cloth", 3)]}, version=0)
    components = " ".join(mapping[ord(c)] for c in sequence)
    addOpenTypeFeaturesFromString(fb.font, f"""
        languagesystem DFLT dflt;
        languagesystem latn dflt;
        feature rlig {{ sub {components} by bavaria; }} rlig;
    """)
    destination.mkdir(parents=True, exist_ok=True)
    for ext in ("ttf", "woff2"):
        fb.font.flavor = None if ext == "ttf" else ext
        fb.save(destination / f"{STEM}.{ext}")


def build_previews():
    """Render the same ligature as the demo, with antialiasing at both sizes."""
    font = ImageFont.truetype(ROOT / "fonts" / f"{STEM}.ttf", 1024,
                              layout_engine=ImageFont.Layout.RAQM)
    flag = (ROOT / "bavaria.txt").read_text(encoding="utf-8")
    image = Image.new("RGBA", (1024, 1024))
    ImageDraw.Draw(image).text((512, 512), flag, font=font, anchor="mm", embedded_color=True)
    for size in (128, 512):
        preview = image.resize((size, size), Image.Resampling.LANCZOS)
        preview.save(ROOT / "artwork" / f"bavaria-{size}.png")


if __name__ == "__main__":
    if not features.check("raqm"):
        raise SystemExit("Install Pillow with libraqm to render the previews.")
    build(ROOT / "fonts")
    build_previews()
