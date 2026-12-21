"""Populate the Noto build cache with the exact PNGs already shipped by Debian."""
from pathlib import Path
import sys
from fontTools.ttLib import TTFont

# Run from the patched Noto source directory.
sys.path.insert(0, str(Path.cwd()))
from flag_glyph_name import flag_code_to_glyph_name

with TTFont(sys.argv[1]) as font:
    cmap = font.getBestCmap()
    lookups = font["GSUB"].table.LookupList.Lookup
    rules = lookups[0].SubTable[0].ligatures
    bitmaps = font["CBDT"].strikeData[0]
    directory = Path("build/compressed_pngs")
    directory.mkdir(parents=True, exist_ok=True)
    names = {path.stem for path in Path("png/128").glob("emoji_u*.png")}
    names.update("emoji_" + flag_code_to_glyph_name(path.stem)
                 for path in Path("third_party/region-flags/png").glob("*.png")
                 if path.stem != "DE-BY")
    found = set()
    for name in sorted(names):
        codes = [int(x, 16) for x in name.removeprefix("emoji_u").split("_")]
        if codes == [0xfe82b]:
            # Noto removes this temporary mapping from the final font.
            glyph = lookups[-1].SubTable[0].mapping[cmap[0x1f1e6]]
        elif len(codes) == 1:
            glyph = cmap[codes[0]]
        else:
            rest = [cmap[cp] for cp in codes[1:]]
            glyph, = (r.LigGlyph for r in rules[cmap[codes[0]]] if r.Component == rest)
        (directory / (name + ".png")).write_bytes(bitmaps[glyph].imageData)
        found.add(glyph)
    assert found == set(bitmaps), set(bitmaps) - found
    print(f"Restored {len(found)} distinct bitmaps for {len(names)} image names.")
