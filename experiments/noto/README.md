# Bavaria in Debian’s Noto Color Emoji

This experiment adds one subdivision flag to Debian 13’s
`fonts-noto-color-emoji` version `2.051-0+deb13u1`. The output is a local
font named **Bavaria Emoji Pilot**. Debian and Google do not ship this build.

| Debian’s packaged font | With DE-BY |
| --- | --- |
| 100 subdivision flags | 101 subdivision flags |
| 4,082 color bitmaps | 4,083 color bitmaps |
| Question-mark flag for Bavaria | One white and blue flag for Bavaria |

**Before**

![A question-mark flag followed by England, California, Germany, a black flag and a rocket](before.png)

**After**

![Bavaria’s lozenges followed by the same five controls](after.png)

The screenshots show the same plain text in Linux Chromium 161.0.8219.4.
Each run used an isolated Fontconfig setup with DejaVu Sans and one emoji
font. Chromium reported one platform glyph per sample. Only the pixels in
the Bavaria cell changed. The page loaded no web font.

## How it works

Debian’s [build-all-flags.patch](https://sources.debian.org/src/fonts-noto-color-emoji/2.051-0%2Bdeb13u1/debian/patches/build-all-flags.patch/)
selects every available flag. Noto’s existing `flag_glyph_name.py` maps
`DE-BY` to the [six code points](../../bavaria.txt). No mapping changes
are needed.

1. [Restore](reuse.py) Debian’s compressed PNGs from its packaged font.
   Rebuild the font tables and require a byte-for-byte match with that font.
2. Convert the [flat SVG](../../artwork/bavaria.svg) to `DE-BY.png`.
   Feed only the new artwork through Noto’s wave, resize and compression
   steps. Reusing the existing PNGs keeps every other bitmap unchanged.
3. Rebuild the full font with a distinct family name. Like Debian, the
   build sets `BYPASS_SEQUENCE_CHECK=true`. The pilot uses CBDT/CBLC at
   109 ppem. The [standalone font](../../README.md) uses COLR/CPAL.

## Build

Run from the repository root in Bash using Debian 13’s system Python.
The script downloads about 160 MB, verifies SHA-256 hashes and works in
a new directory. It leaves installed fonts alone. The tests below use
a separate virtual environment.

```sh
sudo apt install build-essential pkg-config libcairo2-dev libpng-dev imagemagick \
  librsvg2-bin pngquant zopfli fonttools python3-nototools python3-venv curl xz-utils
work=$(mktemp -d)
bash experiments/noto/build.sh "$work/build"
```

The output is `$work/build/BavariaEmojiPilot.ttf`. Two independent builds
using Debian 13 tools on Linux produced SHA-256
`f02fa99024f541c11dce72670955e0392747efb00b11945532b87d84af575350`.
The modified font is subject to the SIL Open Font License 1.1. The build
copies its license, Debian’s copyright notice and the project’s MIT license
beside the output.

## Verify

Keep the same shell and working directory. Use Python 3.13 for the checks.
Installing uharfbuzz in the standalone font’s build environment can change
how FontTools serializes GSUB and break the byte comparison there.

```sh
python3 -m venv "$work/check"
py="$work/check/bin/python"
"$py" -m pip install fonttools==4.57.0 Pillow==13.0.0 uharfbuzz==0.57.0
curl -fsSLo "$work/emoji-test.txt" https://www.unicode.org/Public/17.0.0/emoji/emoji-test.txt
curl -fsSLo "$work/emoji-sequences.txt" https://www.unicode.org/Public/18.0.0/emoji/emoji-sequences.txt
original="$work/build/Debian.ttf"
pilot="$work/build/BavariaEmojiPilot.ttf"
PYTHONPATH=tests "$py" experiments/noto/verify.py "$original" "$pilot" "$work/emoji-test.txt"
"$py" experiments/noto/noto_coverage.py "$work/emoji-sequences.txt" "$original" "$pilot"
"$py" tests/render.py "$pilot" --output "$work/rendered"
```

[Verification](verify.py) checks that the original bitmaps survive, that
Bavaria shapes to the one new bitmap and that no code points are added.
At 109 px with Pillow 13.0.0 and libraqm 0.11.0, all 100 previous subdivision
flags and all 5,225 entries in the Emoji 17.0 test file retained identical
pixels and advances. The rendering corpus matches the font’s Emoji version.
The [coverage script](noto_coverage.py) uses Emoji 18.0 for the RGI list.
It counts direct GSUB ligatures and cannot predict platform support.

Inspect `$work/rendered/comparison.png` for the actual design.
A question-mark flag also shapes to one glyph.
