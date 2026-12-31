"""Colours the flight's raw frames, writes them as small AVIF files, and puts where every place is on every frame in one file for the website.
python film_files.py <frames> <film folder> <data json> [quality: 36 for the laptop film, 50 for the phone film] [workers 3] [only: 67,40]
Beside <frames> it looks for two folders and uses them if they are there: bank... (shoot_bank.py, the new bank) and depth... (shoot_depth.py, distance, sky, and what hides the routes)."""
import json, sys, pathlib, tempfile
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageFilter
SRC, OUT, DATA = map(pathlib.Path, sys.argv[1:4]); Q = int(sys.argv[4]) if len(sys.argv) > 4 else 46; W = int(sys.argv[5]) if len(sys.argv) > 5 else 3; ONLY = sys.argv[6].split(',') if len(sys.argv) > 6 else None
TAIL = SRC.name.replace('flight', ''); BANK, DEEP = SRC.parent / f'bank{TAIL}', SRC.parent / f'depth{TAIL}'
GRADE = (pathlib.Path(__file__).resolve().parents[3] / 'design/valley/grade.py').read_text(encoding='utf-8')
# The same air and colour as the still pictures (design/valley/grade.py), but with one fixed haze and no grain, so nothing shimmers between frames.
BODY = GRADE.replace("src, out = sys.argv[1:3]; todo = dict(p.split('=') for p in sys.argv[3:]) or {'wide': 'wide', 'tall': 'tall'}; rng = np.random.default_rng(3)", "rng = np.random.default_rng(3)")
BODY = BODY.replace("rng.normal(0, .008, (h, w, 1))", "0").split("    Image.fromarray((a * 255)")[0]
assert 'sys.argv' not in BODY and 'rng.normal' not in BODY
ramp = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def ridge(az, seed, freq):   # one line of hills, fixed to the compass so it stays put while the camera turns
    r = np.random.default_rng(seed); y = np.zeros_like(az)
    for k in range(6): y += np.sin(az * freq * 1.9 ** k + r.uniform(0, 6.28)) / 1.75 ** k
    return y / 2.2
def whole(n):   # the full frame with the new bank laid over the old one
    im = Image.open(SRC / f'{n}.png').convert('RGB'); p = BANK / f'{n}.png'
    if p.exists():
        w, h = im.size; x0, y0, x1, y1 = [float(v) for v in p.with_suffix('.box').read_text().split()]; box = [round(x0 * w) + 1, round(y0 * h) + 1, round(x1 * w) - 1, round(y1 * h) - 1]; m = Image.new('L', im.size, 0)
        e = 5; m.paste(255, [box[0] + e * (box[0] > 2), box[1] + e * (box[1] > 2), box[2] - e * (box[2] < w - 2), box[3] - e * (box[3] < h - 2)]); m = m.filter(ImageFilter.GaussianBlur(1.6)); im.paste(Image.open(p).convert('RGB'), (0, 0), m)
    if (DEEP / f'{n}.npz').exists():   # take the old sky out of the edges, or its brightness spills over the mountains
        k = np.load(DEEP / f'{n}.npz')['sky'].astype(np.float32) / 255; soft = lambda q: np.asarray(Image.fromarray((np.clip(q, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(14)), np.float32) / 255
        k = np.maximum(k, np.asarray(Image.fromarray((k * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)), np.float32) / 255 * .5); a = np.asarray(im, np.float32) / 255; pure = (k > .98).astype(np.float32); near = np.maximum(soft(pure), .02)
        for c in range(3): old = np.clip(soft(a[..., c] * pure) / near, 0, 1); a[..., c] = np.where(k > .9, .12, np.clip((a[..., c] - old * k * (near > .021)) / np.maximum(1 - k * (near > .021), .1), 0, 1))
        im = Image.fromarray((a * 255).astype(np.uint8))
    return im
def deep(n, w, h):   # for every point of the picture: how far, where on the map, how much is sky, and the way the camera looks through it
    z = np.load(DEEP / f'{n}.npz'); R = z['cam'][:3, :3]; org = z['cam'][:3, 3]; f = float(z['lens']) / 36 * max(w, h); y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.stack([(x + .5 - w / 2) / f, -(y + .5 - h / 2) / f, -np.ones_like(x)], -1) @ R.T; d /= np.linalg.norm(d, axis=2, keepdims=True); far = z['far'].astype(np.float32).repeat(2, 0).repeat(2, 1)[:h, :w]
    return np.minimum(far, 170), org[0] + far * d[..., 0], org[1] + far * d[..., 1], z['sky'].astype(np.float32) / 255, np.degrees(np.arcsin(d[..., 2])), np.arctan2(d[..., 0], d[..., 1]), f
def air(a, n):   # behind the land: a real sky, far hills, and a little mist on the mountains
    if not (DEEP / f'{n}.npz').exists(): return a
    h, w = a.shape[:2]; far, px, py, sky, el, az, f = deep(n, w, h); warm = np.clip(.5 - np.sin(az) * .9, 0, 1)[..., None]; MIST = np.array([.50, .61, .72]) * (1 - warm) + np.array([.70, .75, .77]) * warm
    m = (ramp(48, 150, far) * .24)[..., None]; a = a * (1 - m) + MIST * m
    up = ramp(-2, 30, el)[..., None]; s = (np.array([.86, .88, .86]) * (1 - up) + np.array([.47, .63, .77]) * up) * (1 - warm * .5) + (np.array([.95, .91, .82]) * (1 - up) + np.array([.60, .72, .80]) * up) * warm * .5
    deepen = (1 - ramp(-24, -1, el))[..., None]; s = s * (1 - deepen) + (np.array([.33, .43, .58]) * (1 - warm * .5) + np.array([.52, .60, .68]) * warm * .5) * deepen   # looking down through the gap in the mountains the air is bluer
    for top, amp, seed, freq, c in ((6.2, 2.0, 5, 2.1, (.70, .78, .81)), (3.6, 1.7, 11, 3.0, (.61, .71, .75))):
        line = top + amp * ridge(az, seed, freq); m = np.clip((line - el) * f / 57.3 / 1.3 + .5, 0, 1)[..., None]; low = ramp(0, 5.5, line - el)[..., None]; s = s * (1 - m) + (np.array(c) * (1 - low * .6) + MIST * low * .6) * m
    k = sky[..., None]; a = a * (1 - k) + s * k
    glow = (warm[..., 0] * ramp(-22, 6, el) * (.35 + .65 * ramp(30, 110, far)) * .20)[..., None]; return 1 - (1 - a) * (1 - glow * np.array([1, .95, .82]))   # light from the sun's side
# Slower parts of the flight are looked at longest, so they get more of the file size.
SLOW = [(0, .015), (.33, .385), (.52, .585), (.665, .77 if 'tall' in SRC.name else .725), (.95, 1)]
def frame(job):
    n, last = job; to = OUT / f'{n}.avif'; mine = [SRC / f'{n}.png', BANK / f'{n}.png', DEEP / f'{n}.npz']
    if to.exists() and to.stat().st_mtime > max(p.stat().st_mtime for p in mine if p.exists()): return to.stat().st_size
    with tempfile.TemporaryDirectory() as t:
        whole(n).save(f'{t}/{n}.png', compress_level=1); w, h = Image.open(SRC / f'{n}.png').size; np.save(f'{t}/{n}_dist.npy', np.stack(deep(n, w, h)[:3])) if (DEEP / f'{n}.npz').exists() else (pathlib.Path(t) / f'{n}_dist.npy').write_bytes((SRC / f'{n}_dist.npy').read_bytes()); env = {'src': t, 'out': t, 'todo': {n: n}}; exec(BODY, env)
    a = np.clip(air(env['a'], n), 0, 1); f = int(n) / last; q = Q + (9 if any(b - .006 <= f <= c + .006 for b, c in SLOW) else -3 if 'tall' in SRC.name else -5)
    Image.fromarray((a * 255 + .5).astype(np.uint8)).save(to, quality=q, speed=3, subsampling='4:2:0'); return to.stat().st_size
def shown(n, k, total):   # which points of a route can be seen; a gap or a glimpse of one or two points is ignored
    p = DEEP / f'{n}.npz'
    if not p.exists(): return [1] * total
    s = (np.load(p)[f'gap_{k}'] > -.3).astype(float); s = np.pad(s, 3, mode='edge'); return [int(v > .5) for v in np.convolve(s, np.ones(7) / 7, 'valid')]
if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True); names = sorted(p.stem for p in SRC.glob('[0-9][0-9][0-9].png') if (SRC / f'{p.stem}_dist.npy').exists() and (SRC / f'{p.stem}.json').exists()); last = max(1, len(names) - 1)
    with ProcessPoolExecutor(W) as ex: sizes = list(ex.map(frame, [(n, last) for n in names if not ONLY or n in ONLY]))
    print(len(sizes), 'frames', round(sum(sizes) / 1e6, 2), 'MB, largest', round(max(sizes) / 1e3), 'KB')
    if ONLY: sys.exit()
    r = lambda p: [round(p[0], 4), round(p[1], 4)] if p else None
    maps = [json.loads((SRC / f'{n}.json').read_text()) for n in names]; routes = {}
    for k in maps[0]['routes']:
        total = len(maps[0]['routes'][k]); pick = sorted({*range(0, total, 2), total - 1}); routes[k] = [[r(m['routes'][k][i]) if s[i] else None for i in pick] for m, s in ((m, shown(n, k, total)) for m, n in zip(maps, names))]
    data = {'n': len(names), 'size': list(Image.open(SRC / f'{names[0]}.png').size), 'places': {k: [r(m['places'].get(k)) for m in maps] for k in maps[0]['places']}, 'routes': routes}
    DATA.write_text(json.dumps(data, separators=(',', ':')) + '\n', encoding='utf-8'); print('map', DATA.stat().st_size // 1000, 'KB')
