"""Draws every Ripple mark from numbers, so nothing is redrawn by hand twice.
    pip install fonttools uharfbuzz skia-pathops
    python brand/draw_mark.py            writes brand/mark/*.svg

The stamp: an office date stamp on a 48-unit grid. The band holds the day money runs short. Two versions: "solid" (the kit's drawing) and "open".
The wordmark: "ripple" cut from Anek (SIL Open Font License) with four changes: slanted brush ends on r, i and l, flat tops on both p's,
short p tails joined by one bar (the limit line), and a square dot turned 45 degrees. The Kannada and Hindi words carry the same bar."""
import math, pathlib, sys
import pathops, uharfbuzz as hb
from fontTools.misc.transform import Transform
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

HERE = pathlib.Path(__file__).resolve().parent
FONTS, OUT = HERE.parent / "site/fonts-full", HERE / "mark"
EM, SLANT = 2000, math.tan(math.radians(15))
GREEN, RED, CREAM = "#14503B", "#A92B17", "#F6EFDF"

def font(name, wght=800, wdth=75):
    f = instantiateVariableFont(TTFont(FONTS / f"{name}.ttf"), {"wght": wght, "wdth": wdth})
    p = OUT / f".{name}.ttf"; f.save(p); data = p.read_bytes(); p.unlink()
    return f, hb.Font(hb.Face(data))

def word(face, text, features=None):
    f, h = face; b = hb.Buffer(); b.add_str(text); b.guess_segment_properties(); hb.shape(h, b, features or {})
    order, glyphs, x, out = f.getGlyphOrder(), f.getGlyphSet(), 0, []
    for i, p in zip(b.glyph_infos, b.glyph_positions):
        path = pathops.Path(); glyphs[order[i.codepoint]].draw(TransformPen(path.getPen(glyphSet=glyphs), Transform(1, 0, 0, 1, x + p.x_offset, p.y_offset)))
        path.simplify(fix_winding=True); out.append(path); x += p.x_advance
    return out, x

def poly(*pts):
    p = pathops.Path(); pen = p.getPen(); pen.moveTo(pts[0]); [pen.lineTo(q) for q in pts[1:]]; pen.closePath(); return p

def rect(a, b, c, d): return poly((a, b), (c, b), (c, d), (a, d))
def minus(a, b): return pathops.op(a, b, pathops.PathOp.DIFFERENCE)
def plus(*ps):
    out = ps[0]
    for p in ps[1:]: out = pathops.op(out, p, pathops.PathOp.UNION)
    return out
def keep(a, b): return pathops.op(a, b, pathops.PathOp.INTERSECTION)
def ys(p): b = p.bounds; return b[1], b[3]

def stem(p, y):
    """Left and right edge of the first upright stroke at height y."""
    b = keep(p, rect(-9999, y - 4, 99999, y + 4)); c = min((s.bounds for s in contours(b)), key=lambda s: s[0]); return c[0], c[2]

def contours(p):
    out = []
    for c in p.contours:
        q = pathops.Path(); pen = q.getPen(); c.draw(pen); out.append(q)
    return out

def brush(p, x0, x1, top):
    """Cut the top of a stroke at the 15 degree angle of a flat sign brush, high on the right."""
    return minus(p, poly((x0 - 2, top + 50), (x1 + 2, top + 50), (x1 + 2, top), (x0 - 2, top - (x1 - x0 + 4) * SLANT)))

def latin(face):
    (r, i, p1, p2, l, e), adv = word(face, "ripple")
    base = -.18 * EM; bar = .06 * EM
    x0, x1 = stem(r, 300); r = brush(r, x0, x1, ys(stemcol(r, x0, x1))[1])
    dot, body = sorted(contours(i), key=lambda c: -c.bounds[1])[:2]
    x0, x1 = stem(body, 300); body = brush(body, x0, x1, ys(body)[1])
    c, h = (x0 + x1) / 2, (x1 - x0) * .68; y = ys(body)[1] + h + 78
    i = plus(body, poly((c - h, y), (c, y - h), (c + h, y), (c, y + h)))
    x0, x1 = stem(l, 300); l = brush(l, x0, x1, ys(l)[1])
    a, _ = stem(p1, -250); _, z = stem(p2, -250)
    out = []
    for p in (p1, p2):
        lo, hi = ys(p); flat = hi - .030 * EM
        out.append(keep(p, rect(-9999, base, 99999, flat)))
    return plus(r, i, *out, l, e, rect(a, base, z, base + bar)), adv

def stemcol(p, x0, x1): return keep(p, rect(x0, 0, x1, 9999))

def d(path, scale=1, dx=0, dy=0):
    pen = SVGPathPen(None, ntos=lambda v: f"{v:.2f}".rstrip("0").rstrip(".")); path.draw(TransformPen(pen, Transform(scale, 0, 0, -scale, dx, dy))); return pen.getCommands()

def svg(name, w, h, body, title="Ripple"):
    (OUT / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:g} {h:g}" role="img" aria-label="{title}">{body}</svg>\n', encoding="utf-8")

def stamp(ink="currentColor", hole=CREAM, dot=RED, date=None, face=None, x=0, y=0, s=1):
    """48 x 48 grid. Frame 44 x 30, 3 thick. Band 44 x 9, solid, running to the outer edge. Two ticks stand for day and month, the dot is the day."""
    g = f'<rect x="3.500" y="10.500" width="41" height="27" rx="13.500" fill="none" stroke="{ink}" stroke-width="3"/><path fill="{ink}" d="M0 19.500h48v9H0z"/>'.replace(".500", ".5")
    if date:
        glyphs, adv = word(face, date, {"tnum": True}); p = plus(*glyphs); b = p.bounds; k = 6.2 / (b[3] - b[1])
        g = g.replace("19.5h48v9", "18.500h48v11".replace(".500", ".5")); g += f'<path fill="{hole}" d="{d(p, k, 24 - (b[0] + b[2]) / 2 * k, 24 + (b[1] + b[3]) / 2 * k)}"/>'
    else: g += f'<path fill="{hole}" d="M9.500 21.300h1.800v5.400H9.500zM15.500 21.300h1.800v5.400h-1.800z"/>'.replace(".500", ".5").replace(".300", ".3").replace(".800", ".8").replace(".400", ".4") + f'<circle cx="33" cy="24" r="2.7" fill="{dot}"/>'
    return g if not (x or y or s != 1) else f'<g transform="translate({x:g} {y:g}) scale({s:g})">{g}</g>'

def open_stamp(ink="currentColor", dot=RED, date=None, face=None, x=0, y=0, s=1):
    """The same stamp with the band left open: two rules inside the frame, as an oval office stamp prints. No solid bar breaks the ring, so it does not resemble the London Underground sign."""
    g = f'<rect x="3.5" y="8.5" width="41" height="31" rx="15.5" fill="none" stroke="{ink}" stroke-width="3"/><path fill="{ink}" d="M5 17h38v2.4H5zM5 28.6h38V31H5z"/>'
    if date:
        glyphs, adv = word(face, date, {"tnum": True}); p = plus(*glyphs); b = p.bounds; k = 6.4 / (b[3] - b[1])
        g += f'<path fill="{dot}" d="{d(p, k, 24 - (b[0] + b[2]) / 2 * k, 24 + (b[1] + b[3]) / 2 * k)}"/>'
    else: g += f'<path fill="{ink}" d="M12 21.200h2.6v5.600H12zM18 21.200h2.6v5.600H18z"/>'.replace("00h", "h").replace("00H", "H") + f'<circle cx="33" cy="24" r="3" fill="{dot}"/>'
    return g if not (x or y or s != 1) else f'<g transform="translate({x:g} {y:g}) scale({s:g})">{g}</g>'

def main():
    OUT.mkdir(exist_ok=True); [x.unlink() for x in OUT.glob("*.svg")]
    lat, kan, dev = font("AnekLatin"), font("AnekKannada"), font("AnekDevanagari", 700)
    w, _ = latin(lat); b = w.bounds; k = 100 / EM
    W, H = (b[2] - b[0]) * k, (b[3] - b[1]) * k
    path = d(w, k, -b[0] * k, b[3] * k)
    svg("wordmark", round(W, 2), round(H, 2), f'<path fill="currentColor" d="{path}"/>')
    base = b[3] * k                                  # the baseline, from the top of the word
    xh = ys(word(lat, "x")[0][0])[1] * k
    # Lockup: the stamp is as tall as the word from the top of the l to the limit bar; its centre sits on the middle of the small letters.
    s = 1.02 * H / 34; sw = 48 * s; mid = base - xh * .5; gap = xh * .42
    up, down = max(0, 17 * s - mid), max(0, mid + 17 * s - H); height = H + up + down
    for name, make, args in (("lockup-solid", stamp, {}), ("lockup-solid-on-green", stamp, dict(ink=CREAM, hole=GREEN, dot="#F2A93B")), ("lockup-open", open_stamp, {}), ("lockup-open-on-green", open_stamp, dict(ink=CREAM, dot="#F2A93B")), ("lockup-open-one-ink", open_stamp, dict(dot="currentColor"))):
        svg(name, round(sw + gap + W, 2), round(height, 2), make(**args, x=0, y=round(mid + up - 24 * s, 2), s=round(s, 4)) + f'<path fill="{args.get("ink", "currentColor")}" transform="translate({sw + gap:.2f} {up:.2f})" d="{path}"/>')
    svg("stamp-open", 48, 48, open_stamp()); svg("stamp-open-one-ink", 48, 48, open_stamp(dot="currentColor")); svg("stamp-open-dated", 48, 48, open_stamp(date="18·01", face=lat), "Ripple, 18 January")
    svg("favicon-open", 16, 16, f'<rect width="16" height="16" rx="3" fill="{CREAM}"/><rect x="1" y="2" width="14" height="12" rx="6" fill="none" stroke="{GREEN}" stroke-width="2"/><path fill="{GREEN}" d="M2 5h12v1H2zM2 10h12v1H2z"/><circle cx="10.5" cy="8" r="1.5" fill="{RED}"/><path fill="{GREEN}" d="M4 7h1v2H4zM6 7h1v2H6z"/>')
    svg("stamp-solid", 48, 48, stamp()); svg("stamp-solid-dated", 48, 48, stamp(date="18·01", face=lat), "Ripple, 18 January")
    svg("favicon-solid", 16, 16, f'<rect width="16" height="16" rx="3" fill="{CREAM}"/><rect x="2" y="3" width="12" height="10" rx="5" fill="none" stroke="{GREEN}" stroke-width="2"/><path fill="{GREEN}" d="M0 6h16v4H0z"/><circle cx="11" cy="8" r="1.500" fill="#F2A93B"/>'.replace("1.500", "1.5"))
    for name, face, text in (("wordmark-kn", kan, "ರಿಪಲ್"), ("wordmark-hi", dev, "रिपल्")):
        gl, _ = word(face, text); p = plus(*gl); x0, y0, x1, y1 = p.bounds
        if name.endswith("kn"): p = plus(p, rect(x0, -.18 * EM - .06 * EM, x1, -.18 * EM))
        else:
            # the head line runs a quarter of an em past the word
            col = keep(p, rect(x0 + 20, -9999, x0 + 60, 9999)); hi, lo = ys(col)[1], None
            for y in range(int(hi), 0, -4):
                if keep(p, rect(x0 + 20, y - 4, x0 + 60, y)).area == 0: lo = y; break
            edge = keep(p, rect(x0, (lo + hi) / 2 - 4, 99999, (lo + hi) / 2 + 4)).bounds[2]; p = plus(p, rect(edge - 60, lo, edge + .25 * EM, hi))
        q = p.bounds; svg(name, round((q[2] - q[0]) * k, 2), round((q[3] - q[1]) * k, 2), f'<path fill="currentColor" d="{d(p, k, -q[0] * k, q[3] * k)}"/>')
    # Under 16 px: "rp" joined by the bar.
    (r, p), _ = word(lat, "rp"); lo, hi = ys(p); x0, x1 = stem(r, 300); a, z = stem(p, -250)
    rp = plus(brush(r, x0, x1, ys(stemcol(r, x0, x1))[1]), keep(p, rect(-9999, -.18 * EM, 99999, hi - .03 * EM)), rect(x0, -.18 * EM, z, -.12 * EM)); q = rp.bounds
    svg("rp", round((q[2] - q[0]) * k, 2), round((q[3] - q[1]) * k, 2), f'<path fill="currentColor" d="{d(rp, k, -q[0] * k, q[3] * k)}"/>')
    print(*sorted(x.name for x in OUT.glob("*.svg")), sep="\n")

if __name__ == "__main__": main()
