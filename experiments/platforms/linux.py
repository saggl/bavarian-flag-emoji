"""Render with the default sans-serif family and system font fallback."""
import json
from pathlib import Path

import cairo
import gi

gi.require_version("Pango", "1.0")
gi.require_version("PangoCairo", "1.0")
from gi.repository import Pango, PangoCairo

print("Pango", Pango.version_string(), "Cairo", cairo.cairo_version_string())
samples = Path("results/samples.txt").read_text(encoding="utf-8").splitlines()
surface = cairo.ImageSurface(cairo.FORMAT_RGB24, 160 * len(samples), 160)
ctx = cairo.Context(surface)
ctx.set_source_rgb(1, 1, 1)
ctx.paint()
ctx.set_source_rgb(0, 0, 0)
layout = PangoCairo.create_layout(ctx)
layout.set_font_description(Pango.FontDescription.from_string("sans-serif 80px"))
for i, sample in enumerate(samples):
    layout.set_text(sample, -1)
    width, height = layout.get_pixel_size()
    ctx.move_to(i * 160 + (160 - width) // 2, (160 - height) // 2)
    PangoCairo.show_layout(ctx, layout)
    description = layout.serialize(Pango.LayoutSerializeFlags.OUTPUT)
    for line in json.loads(description.get_data())["output"]["lines"]:
        for run in line["runs"]:
            print(i, run["font"], len(run["glyphs"]), "glyphs")
surface.write_to_png("results/linux.png")
