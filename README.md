<img src="artwork/bavaria-128.png" width="88" alt="Waving white and blue Bavarian flag">

# Bavarian flag emoji

[Compare the fonts live](https://saggl.github.io/bavarian-flag-emoji/) · [Download TTF](https://saggl.github.io/bavarian-flag-emoji/fonts/BavarianFlagEmoji.ttf) · [Download WOFF2](https://saggl.github.io/bavarian-flag-emoji/fonts/BavarianFlagEmoji.woff2)

**Bavarian Flag Emoji** draws Bavaria’s six-code-point flag sequence as a
single color glyph. Both samples on the test page are real Unicode text.
The browser shapes the right sample using the included web font. No image
replacement or JavaScript substitution is involved.

## Try it

1. [Open the rendering test](https://saggl.github.io/bavarian-flag-emoji/). Compare your device’s emoji font on the left with Bavarian Flag Emoji on the right.
2. Check the control flags. They always use your device’s font.
3. Choose **Copy flag text**, send it through a messaging app, then copy the received message back into the test page.

The font stays on the page. Recipients see whatever their app and fonts support.
Installing the TTF lets you select it in compatible apps. It does not add a
keyboard entry or guarantee system-wide support.

The page checks each code point locally. A match means the text survived. A
black flag or question mark alongside a match points to a rendering problem.
If only `U+1F3F4` comes back, the tags were lost somewhere in the round trip.

## Use the font

**Desktop** · Install [BavarianFlagEmoji.ttf](fonts/BavarianFlagEmoji.ttf),
paste the sample into a document and select **Bavarian Flag Emoji** for just
that sequence. Color requires a renderer with COLR v0 and CPAL support.
The font also contains a monochrome outline.

**Web** · Copy [BavarianFlagEmoji.woff2](fonts/BavarianFlagEmoji.woff2)
to your site's `fonts/` folder. Scope the font to Bavaria. Applying it
to all text can mask other flags that share the black flag base.

```html
<style>
  @font-face {
    font-family: "Bavarian Flag Emoji";
    src: url("fonts/BavarianFlagEmoji.woff2") format("woff2");
  }
  .bavaria { font-family: "Bavarian Flag Emoji", sans-serif; }
</style>
<span class="bavaria" role="img" aria-label="Flag of Bavaria">&#x1F3F4;&#xE0064;&#xE0065;&#xE0062;&#xE0079;&#xE007F;</span>
```

[build_font.py](build_font.py) reads the SVG pattern, clips the blue lozenges
to the flag and curves the outlines. An OpenType required ligature
(`GSUB/rlig`) maps the sequence in `bavaria.txt` to a single glyph. The
color layers draw a thin rim, white cloth and blue lozenges. This is a
single-purpose font with a separate black flag glyph.

## The six code points

[Bavaria as plain UTF-8](bavaria.txt) contains exactly 24 bytes, with no BOM or trailing newline.
Most of the sequence is invisible. This JavaScript expression produces the same string.

```js
const bavaria = String.fromCodePoint(0x1F3F4, 0xE0064, 0xE0065, 0xE0062, 0xE0079, 0xE007F);
```

| Part | Code points | Meaning |
| --- | --- | --- |
| Base | `U+1F3F4` | Black flag |
| Subdivision | `U+E0064 U+E0065 U+E0062 U+E0079` | Tag letters d, e, b, y |
| End | `U+E007F` | Cancel tag |

Unicode lists Bavaria as [`deby` in CLDR](https://www.unicode.org/cldr/charts/46/supplemental/territory_subdivisions.html).
[Unicode Technical Standard #51, Annex C](https://www.unicode.org/reports/tr51/)
allows this flag tag sequence. Platforms decide which subdivisions to draw.
The [Emoji 18.0 data](https://www.unicode.org/Public/18.0.0/emoji/emoji-sequences.txt)
lists England, Scotland and Wales as the only subdivision flags recommended for
general interchange (RGI). Bavaria has no RGI designation.

## Reference artwork

| Flat reference | Waving emoji |
| :---: | :---: |
| <img src="artwork/bavaria.svg" width="144" alt="Flat lozenge flag"> | <img src="artwork/bavaria-512.png" width="116" alt="Waving lozenge flag"> |
| [SVG](artwork/bavaria.svg) | [128 px PNG](artwork/bavaria-128.png) · [512 px PNG](artwork/bavaria-512.png) |

Bavaria has two equally official state flags. We chose the **Rautenflagge**.
[Section 1 of the Bavarian flag regulation](https://www.gesetze-bayern.de/Content/Document/BayVwAoFlag-1)
sets the minimum at 21 lozenges, including those cut by the edges. The
[Ministry of the Interior](https://www.stmi.bayern.de/staat-und-verfassung/staatssymbole/)
explains that heraldic right is the viewer’s left and publishes a
[reference drawing](https://www.stmi.bayern.de/media/01_staat_und_verfassung/Wappen_und_Symbole/oea_staatsflagge-rautenflagge_pdf.pdf).

| Feature | Our artwork |
| --- | --- |
| White and blue lozenges | 31 including partial ones, 15 white and 16 blue |
| Upper left as viewed | Partial white lozenge |
| State coat of arms | Absent from both official flag designs and our illustrations |

The 3∶2 canvas and screen colors `#FFFFFF` and `#009FE3` are our design choices.
Section 1 specifies neither a fixed aspect ratio nor a numerical shade of blue.
The transparent PNGs add a wave and shading. The sequence identifies Bavaria,
so a renderer may also choose the white-over-blue striped flag.

## Build and test

Use Python 3.10+ and Node.js 20+ from the repository root. The browser test
above needs neither. For the font test, use a Pillow build with libraqm and a
local emoji font. The example uses Noto Color Emoji on Debian.

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 build_font.py
export EMOJI_FONT=/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf
python3 -m unittest discover -s tests -v
node --test tests/page.test.mjs
python3 tests/render.py "$EMOJI_FONT"
```

The build writes both files under `fonts/`. The suite rebuilds them in a
temporary directory, checks the bytes, and tests shaping, color and fallback
behavior at multiple sizes. Use the pinned FontTools and Brotli versions.
`EMOJI_FONT` is an optional system font for the four controls. Leave it unset
if you only want to test the bundled fonts.

Open `rendered/comparison.png` to inspect the glyphs. The script draws from
the specified font alone. For a different strike size, set `EMOJI_SIZE` for
the tests and pass the same value to the script with `--size`. Without
`EMOJI_FONT`, the Python suite skips the font check. The Node tests use a
simulated clipboard.

**Observed on 16 December 2026** · Debian 13, Noto Color Emoji 2.051,
Pillow 13.0.0, libraqm 0.11.0, 109 px. Bavaria rendered as a flag with a
question mark. The three UK flags and the plain black flag were distinct.
A pixel difference from the black flag alone would have given a false positive.

## Report a result

Open an issue with the test date, OS, app or browser version, font version if
known, and what you saw for Bavaria and the four controls. Include the
round-trip result if you tested messaging. Crop screenshots to the flags and
remove personal messages. A correct rendering in one app establishes support
only for the configuration tested.

## Publishing

GitHub Pages serves the root of `gh-pages`. After testing a release on `main`,
fast-forward `gh-pages` to the same commit with `git push origin main:gh-pages`.
Commit the generated fonts with source changes. Pages serves them directly.

## License

The [MIT License](LICENSE) covers this project’s code, documentation and original
artwork. External references retain their own terms.

This is an independent project. It has no affiliation with the Bavarian
government or the Unicode Consortium.
