"""Writes the shared brand file for the app and the website from brand/tokens.json.
    python brand/build.py           write both
    python brand/build.py --check   fail if either is out of date
The colours are set in OKLCH and written out as plain hex, so an older phone browser shows the same colour as a new one."""
import json, math, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
TARGETS = [ROOT / "frontend/src/styles/brand.css", ROOT / "site/web/src/styles/brand.css"]

def to_hex(L, C, H):
    a, b = C * math.cos(math.radians(H)), C * math.sin(math.radians(H))
    l, m, s = ((L + .3963377774 * a + .2158037573 * b) ** 3, (L - .1055613458 * a - .0638541728 * b) ** 3, (L - .0894841775 * a - 1.2914855480 * b) ** 3)
    rgb = (4.0767416621 * l - 3.3077115913 * m + .2309699292 * s, -1.2684380046 * l + 2.6097574011 * m - .3413193965 * s, -.0041960863 * l - .7034186147 * m + 1.7076147010 * s)
    return "#" + "".join(f"{round(255 * (12.92 * v if v <= .0031308 else 1.055 * v ** (1 / 2.4) - .055)):02X}" for v in (min(1, max(0, x)) for x in rgb))

def to_oklch(hex_):
    r, g, b = (((v / 12.92) if v <= .04045 else ((v + .055) / 1.055) ** 2.4) for v in (int(hex_[i:i + 2], 16) / 255 for i in (1, 3, 5)))
    l, m, s = (x ** (1 / 3) for x in (.4122214708 * r + .5363325363 * g + .0514459929 * b, .2119034982 * r + .6806995451 * g + .1073969566 * b, .0883024619 * r + .2817188376 * g + .6299787005 * b))
    L, A, B = .2104542553 * l + .7936177850 * m - .0040720468 * s, 1.9779984951 * l - 2.4285922050 * m + .4505937099 * s, .0259040371 * l + .7827717662 * m - .8086757660 * s
    return round(L, 4), round(math.hypot(A, B), 4), round(math.degrees(math.atan2(B, A)) % 360, 2)

def css():
    t = json.loads((ROOT / "brand/tokens.json").read_text(encoding="utf-8")); out = ["/* Written by brand/build.py from brand/tokens.json. Do not edit here. */", ":root {"]
    out += [f"  --{k}: {to_hex(L, C, H)}; /* oklch({L} {C} {H}) {why} */" for k, (L, C, H, why) in t["colour"].items()]
    out += [f"  --{p}-{k}: {v};" for p, group in (("corner", "corner"), ("t", "time"), ("ease", "ease"), ("lh", "line")) for k, v in t[group].items()]
    return "\n".join(out + ["}", ""])

if __name__ == "__main__":
    text = css()
    if "--check" in sys.argv:
        old = [str(p.relative_to(ROOT)) for p in TARGETS if not p.exists() or p.read_text(encoding="utf-8") != text]
        print("brand files: 2 passed" if not old else f"failed, out of date: {', '.join(old)}. Run python brand/build.py"); raise SystemExit(bool(old))
    for p in TARGETS: p.write_text(text, encoding="utf-8", newline="\n")
    print(text)
