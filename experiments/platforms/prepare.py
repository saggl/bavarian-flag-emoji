"""Write the same plain text for every renderer. No font is installed or loaded here."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tests"))
from render import samples, subdivision

flags = samples()
assert flags["Bavaria"] == subdivision("deby")
flags["Northern Ireland"] = subdivision("gbnir")
flags["Germany"] = "🇩🇪"
flags["Grinning face"] = "😀"

out = Path("results")
out.mkdir(exist_ok=True)
(out / "samples.txt").write_bytes("\n".join(flags.values()).encode())
for name, text in flags.items():
    print(name, *(f"U+{ord(c):04X}" for c in text))

# Use the browser's system fallback. This page has no external assets.
html = """<!doctype html><meta charset="utf-8">
<style>
body { margin:0; display:flex; background:white; color:black }
div { flex:none; width:160px; font:80px/160px system-ui; text-align:center }
</style>
"""
Path("flags.html").write_text(html + "".join(f"<div>{s}</div>" for s in flags.values()),
                              encoding="utf-8")
