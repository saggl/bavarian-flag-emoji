"""Inspect direct subdivision ligatures in Noto Color Emoji TTFs, offline."""
import argparse
from collections import Counter
import hashlib
from pathlib import Path
import re

from fontTools.ttLib import TTFont


def subdivision(sequence):
    if sequence[0] != 0x1F3F4 or sequence[-1] != 0xE007F:
        return None
    tags = sequence[1:-1]
    if not all(0xE0030 <= cp <= 0xE007A for cp in tags):
        return None
    code = "".join(chr(cp - 0xE0000) for cp in tags)
    if re.fullmatch(r"[a-z]{2}[a-z0-9]{1,3}", code):
        return code


def rgi_codes(path):
    codes = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        fields = line.partition("#")[0].split(";")
        if len(fields) > 1 and fields[1].strip() == "RGI_Emoji_Tag_Sequence":
            code = subdivision([int(cp, 16) for cp in fields[0].split()])
            if code:
                codes.add(code)
    if not codes:
        raise ValueError(f"No RGI subdivision sequences in {path}")
    return codes


def noto_codes(font):
    cmap = font.getBestCmap()
    tags = {glyph: cp for cp, glyph in cmap.items() if 0xE0030 <= cp <= 0xE007F}
    codes = set()
    for lookup in font["GSUB"].table.LookupList.Lookup:
        for table in lookup.SubTable:
            if lookup.LookupType == 7:
                table = table.ExtSubTable
            rules = getattr(table, "ligatures", {}).get(cmap[0x1F3F4], [])
            for rule in rules:
                code = subdivision([0x1F3F4] + [tags.get(g, -1) for g in rule.Component])
                if code:
                    codes.add(code)
    return codes


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("emoji_sequences", type=Path)
    parser.add_argument("fonts", type=Path, nargs="+")
    args = parser.parse_args()
    rgi = rgi_codes(args.emoji_sequences)
    print("RGI subdivisions:", *sorted(rgi))
    for path in args.fonts:
        with TTFont(path) as font:
            print(path.name, font["name"].getDebugName(5))
            print("SHA-256", hashlib.sha256(path.read_bytes()).hexdigest())
            codes = noto_codes(font)
            regions = Counter(code[:2].upper() for code in codes)
            print(len(codes), "total,", len(codes - rgi), "non-RGI,", dict(sorted(regions.items())))
            print(*sorted(codes))
