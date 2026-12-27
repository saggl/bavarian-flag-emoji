<img src="artwork/bavaria-128.png" width="88" alt="Waving white and blue Bavarian flag">

# Bavarian flag emoji

[Compare the fonts live](https://saggl.github.io/bavarian-flag-emoji/) · [Download TTF](https://saggl.github.io/bavarian-flag-emoji/fonts/BavarianFlagEmoji.ttf) · [Download WOFF2](https://saggl.github.io/bavarian-flag-emoji/fonts/BavarianFlagEmoji.woff2) · [Releases](https://github.com/saggl/bavarian-flag-emoji/releases)

**Bavarian Flag Emoji** renders Bavaria’s existing Unicode sequence (`DE-BY`)
as one color glyph. The demo shows the same text twice so you can compare
your device’s emoji font with this standalone font.

## Try it

1. [Open the rendering test](https://saggl.github.io/bavarian-flag-emoji/). Look for the white and blue lozenges on each side.
2. Check whether your device draws England, Scotland and Wales under **Control flags**.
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

Unicode lists Bavaria as [`deby` in CLDR](https://www.unicode.org/cldr/charts/49/supplemental/territory_subdivisions.html).
[Unicode Technical Standard #51, Annex C](https://www.unicode.org/reports/tr51/#valid-emoji-tag-sequences)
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

Our SVG follows the drawing’s two diagonal slopes and places a partial white
lozenge at the upper left. We chose a 3∶2 canvas, 15 white and 16 blue lozenges
(including partial ones), and the screen colors `#FFFFFF` and `#009FE3`.
The PNG previews show the waving glyph rendered from the TTF.

## Noto Color Emoji coverage

The font version alone cannot tell you which flags will render.
[Debian’s patch](https://sources.debian.org/src/fonts-noto-color-emoji/2.051-0%2Bdeb13u1/debian/patches/build-all-flags.patch/)
builds every available flag instead of the [upstream selection](https://github.com/googlefonts/noto-emoji/blob/f3ae03f5e9b3b8516fa151f7168159ca1a3e7515/Makefile#L101-L103).

| Tested binary | Subdivision ligatures in GSUB | Non-RGI |
| --- | ---: | ---: |
| [Debian 13, 2.051-0+deb13u1](https://packages.debian.org/trixie/fonts-noto-color-emoji) | 100 (US 51, MX 32, CA 13, GB 4) | 97 |
| [Upstream 2.051](https://github.com/googlefonts/noto-emoji/tree/f3ae03f5e9b3b8516fa151f7168159ca1a3e7515/fonts) | 3 | 0 |
| [Upstream 2.057](https://github.com/googlefonts/noto-emoji/tree/3f09871afd5de7289104b2feb6192f5c196af32a/2D/fonts) | 3 | 0 |

On 21 December 2026 we rendered each font separately on Debian 13 with
Pillow 13.0.0 and libraqm 0.11.0 at 109 px. England rendered in all three.
Northern Ireland, California, Quebec and Jalisco rendered only in the Debian
build. All three showed a question-mark flag for Bavaria. A difference from
the plain black flag alone can give a false positive.

[Reproduce the Debian experiment](experiments/noto/README.md) to build a full
emoji font with Bavaria as its 101st subdivision flag and compare the results.
The [proposed Debian patch](https://bugs.debian.org/1158715) targets the
separate `2.051-1` package.

## Build and test

Use Python 3.10+, Pillow with libraqm and Node.js 20+ from the repository
root. The example uses Debian’s Noto Color Emoji for comparison.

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

The build writes the TTF and WOFF2 under `fonts/` and both PNG previews under
`artwork/`. The tests rebuild the fonts and compare their bytes, check the
lozenge pattern, exercise shaping at multiple sizes and simulate the clipboard.
To test only the bundled fonts, omit the `export` and `tests/render.py` steps.

[GitHub Actions](https://github.com/saggl/bavarian-flag-emoji/actions/workflows/build.yml)
uses Python 3.13, Pillow 13.0.0 and Node.js 24 with upstream Noto Color Emoji
2.051 as the control. It checks the rebuilt fonts and previews against the
committed files byte for byte before packaging them with the SVG, text sample
and license.

Open `rendered/comparison.png` to inspect the glyphs. The script draws from
the specified font alone. For a different strike size, set `EMOJI_SIZE` for
the tests and pass the same value to the script with `--size`.

## Report a result

Open an issue with the test date, OS, app or browser version, font version if
known, and what you saw for Bavaria and the four controls. Include the
round-trip result if you tested messaging. Crop screenshots to the flags and
remove personal messages. A correct rendering in one app establishes support
only for the configuration tested.

## Publishing

GitHub Pages serves the root of `gh-pages`. After testing a release on `main`,
fast-forward `gh-pages` to the same commit with `git push origin main:gh-pages`.
Commit the generated fonts and previews with source changes. Pages serves them directly.

## License

The [MIT License](LICENSE) covers this project’s code, documentation and original
artwork. External references retain their own terms.

This is an independent project. It has no affiliation with the Bavarian
government or the Unicode Consortium.

## Support

If you find this project useful, you can [support my open-source work through GitHub Sponsors](https://github.com/sponsors/saggl).
