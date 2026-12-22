"""Cuts the three Anek files down for the website: only the widths, weights and letters the page uses, as woff2.
Kannada and Hindi are cut to the words in i18n/strings.json, so run this again whenever a translation changes:
    pip install fonttools brotli uharfbuzz
    python site/tools/fonts.py
Each word is shaped with the full font and again with the cut one; the run fails if any letter comes out different, or moves by more than 5 of the 1,000 or 2,000 units in an em.
The full files stay in site/fonts-full (SIL Open Font License)."""
import io, pathlib, re, sys
from concurrent.futures import ProcessPoolExecutor
from fontTools.subset import Options, Subsetter
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

HERE = pathlib.Path(__file__).resolve().parents[1]
FULL, OUT = HERE / "fonts-full", HERE / "web/public/fonts"
LATIN = [*range(0x20, 0x7F), 0xA0, 0xB7, 0xD7, 0x2013, 0x2018, 0x2019, 0x201C, 0x201D, 0x2026, 0x20B9, 0x2192, 0x2212]
LOOKS = [(480, 100), (560, 84), (740, 84), (760, 78)]

def shape(data, runs, seen=None):
    import uharfbuzz as hb
    order, font, out = TTFont(io.BytesIO(data)).getGlyphOrder(), hb.Font(hb.Face(data)), {}
    for look in LOOKS:
        font.set_variations(dict(zip(("wght", "wdth"), look)))
        for r in runs:
            b = hb.Buffer(); b.add_str(r); b.guess_segment_properties()
            if seen is not None: b.set_message_func(lambda m, _b=b: seen.update(order[i.codepoint] for i in _b.glyph_infos if i.codepoint < len(order)) or True)  # letters that only exist halfway through
            hb.shape(font, b)
            out[look, r] = [(order[i.codepoint], p.x_advance, p.x_offset, p.y_offset) for i, p in zip(b.glyph_infos, b.glyph_positions)]
    return out

def cut(job):
    name, a, b = job
    full = (FULL / f"{name}.ttf").read_bytes(); f = TTFont(io.BytesIO(full)); o = Options(); o.layout_features = ["*"]; o.hinting = False; o.glyph_names = True; s = Subsetter(o)
    if a:
        runs = sorted(set(re.findall(f"[{chr(a)}-{chr(b)}\u200c\u200d]+", (HERE / "web/src/i18n/strings.json").read_text(encoding="utf-8"))))
        seen = set(); want = shape(full, runs, seen); o.layout_closure = False
        s.populate(unicodes={ord(c) for r in runs for c in r}, glyphs=seen | {g[0] for w in want.values() for g in w})
    else: s.populate(unicodes=LATIN)
    s.subset(f); f = instantiateVariableFont(f, {"wght": (480, 760), "wdth": (78, 100)})
    if a:
        m = io.BytesIO(); f.save(m); got = shape(m.getvalue(), runs)
        bad = [k for k in want if [g[0] for g in want[k]] != [g[0] for g in got[k]] or any(abs(x - y) > 5 for p, q in zip(want[k], got[k]) for x, y in zip(p[1:], q[1:]))]
        if bad: raise SystemExit(f"{name}: {len(bad)} words come out different, first {bad[0]}\n{want[bad[0]]}\n{got[bad[0]]}\n{sorted({k[1] for k in bad})}")
    f["post"].formatType = 3.0; f.flavor = "woff2"; p = OUT / f"{name}.woff2"; f.save(p)
    return f"{p.name}: {p.stat().st_size // 1024} KB" + (f", {len(runs)} words checked at {len(LOOKS)} looks" if a else f", {len(LATIN)} letters")

if __name__ == "__main__":
    with ProcessPoolExecutor(3) as pool:
        for line in pool.map(cut, [("AnekLatin", 0, 0), ("AnekKannada", 0xC80, 0xCFF), ("AnekDevanagari", 0x900, 0x97F)]): print(line)
