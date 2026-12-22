"""Compare two folders made by states.mjs: python states_diff.py <before> <after>. A pixel counts as different when any channel moves by more than 8 of 255."""
import json, sys
from pathlib import Path
from PIL import Image, ImageChops
a, b = map(Path, sys.argv[1:3]); bad = 0; n = 0; worst = (0.0, "")
for f in sorted(a.glob("*.png")):
    x, y = Image.open(f).convert("RGB"), Image.open(b / f.name).convert("RGB"); n += 1
    if x.size != y.size:
        bad += 1; print("SIZE", f.name, x.size, y.size); continue
    r, g, c = ImageChops.difference(x, y).split()
    d = ImageChops.lighter(ImageChops.lighter(r, g), c).point(lambda v: 255 if v > 8 else 0); share = d.histogram()[255] / (x.width * x.height) * 100
    worst = max(worst, (share, f.name))
    if share > 0: bad += 1; print(f"PIXELS {f.name} {share:.4f}% in {d.getbbox()}")
for f in sorted(a.glob("*.json")):
    x, y = json.loads(f.read_text("utf-8")), json.loads((b / f.name).read_text("utf-8"))
    for k in x:
        if x[k] != y.get(k):
            bad += 1; p, q = x[k].split("\n"), y.get(k, "").split("\n"); print("TEXT", f.stem, k, [(i, j) for i, j in zip(p, q) if i != j][:3], len(p), len(q))
print(f"{n} pictures, {bad} differences, largest {worst[0]:.4f}% {worst[1]}")
