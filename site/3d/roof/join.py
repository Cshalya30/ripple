"""Colours the factory frames, writes them as AVIF and joins them into the website's film.
python join.py <wide|tall> <out folder> [workers 2] [only: 12,30]     writes <out>/<wide|tall>/NNN.avif and <out>/<wide|tall>.json
The film before the factory is read from site/archive/opening-before-roof/film, which is never changed."""
import os, sys, json, shutil, pathlib
KIND, OUT, WK, ONLY = json.loads(os.environ['JOIN']) if 'JOIN' in os.environ else (sys.argv[1:] + ['2', '', ''])[:2] + [(sys.argv + ['2'])[3] if len(sys.argv) > 3 else '2', sys.argv[4] if len(sys.argv) > 4 else '']
os.environ['JOIN'] = json.dumps([KIND, OUT, WK, ONLY]); HERE = pathlib.Path(__file__).resolve().parent; R = HERE.parent / 'renders/valley2'; OUT = pathlib.Path(OUT); TALL = KIND == 'tall'; SRC, DEEP = R / f"flight_roof{'tall' if TALL else ''}", R / f"depth_roof{'tall' if TALL else ''}"
sys.path.insert(0, str(HERE.parent / 'scripts')); sys.argv = ['film_files.py', str(SRC), str(OUT / KIND / 'new'), str(OUT / 'x.json'), '50' if TALL else '36', WK]
import film_files as F, numpy as np
from PIL import Image
OUT0, IN0, LAST, IN_, OUT_ = (25, 28, 46, 22, 30) if TALL else (50, 56, 55, 24, 35); OLD = HERE.parents[1] / 'archive/opening-before-roof/film'
def one(i):
    n = f'{i:03d}'; to = OUT / KIND / f'{OUT0 + i:03d}.avif'
    if to.exists() and to.stat().st_mtime > (SRC / f'{n}.png').stat().st_mtime: return to.stat().st_size
    import tempfile
    with tempfile.TemporaryDirectory() as t:
        F.whole(n).save(f'{t}/{n}.png', compress_level=1); w, h = Image.open(SRC / f'{n}.png').size; np.save(f'{t}/{n}_dist.npy', np.stack(F.deep(n, w, h)[:3])); env = {'src': t, 'out': t, 'todo': {n: n}}; exec(F.BODY, env)
    a = np.clip(F.air(env['a'], n), 0, 1); s = lambda x: (lambda v: v * v * (3 - 2 * v))(min(1, max(0, x)))
    near = min(s((i - IN_ * .3) / (IN_ * .7)), s((LAST - i - (LAST - OUT_) * .3) / ((LAST - OUT_) * .7))); a = a ** (1 + (.22 if TALL else .1) * near)   # the pale floor close up is a little darker, as in the approved picture
    still = IN_ - 1 <= i <= OUT_; q = (50 if TALL else 36) + (6 if still else -4); Image.fromarray((a * 255 + .5).astype(np.uint8)).save(to, quality=q, speed=3, subsampling='4:2:0'); return to.stat().st_size
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    (OUT / KIND).mkdir(parents=True, exist_ok=True); todo = [int(k) for k in ONLY.split(',')] if ONLY else range(1, LAST)
    with ProcessPoolExecutor(int(WK)) as ex: sizes = list(ex.map(one, todo))
    print(KIND, len(sizes), 'factory frames', round(sum(sizes) / 1e6, 2), 'MB, largest', max(sizes) // 1000, 'KB')
    if ONLY: sys.exit()
    old = json.loads((OLD / f'{KIND}.json').read_text()); a, b = range(OUT0 + 1), range(IN0, old['n'])
    for f in a: shutil.copy2(OLD / KIND / f'{f:03d}.avif', OUT / KIND / f'{f:03d}.avif')
    for f in b: shutil.copy2(OLD / KIND / f'{f:03d}.avif', OUT / KIND / f'{f - IN0 + OUT0 + LAST:03d}.avif')
    r = lambda p: [round(p[0], 4), round(p[1], 4)] if p and max(map(abs, p)) < 50 else None; maps = [json.loads((DEEP / f'{i:03d}.json').read_text()) for i in range(1, LAST)]; N = len(a) + LAST - 1 + len(b)
    places = {k: [*[old['places'].get(k, [None] * old['n'])[f] for f in a], *[r(m['places'][k]) for m in maps], *[old['places'].get(k, [None] * old['n'])[f] for f in b]] for k in maps[0]['places']}; routes = {}
    for k in maps[0]['routes']:
        t = len(maps[0]['routes'][k]); pick = range(t) if k == 'hall' else sorted({*range(0, t, 2), t - 1}); seen = [[1] * t if k == 'hall' else F.shown(f'{i:03d}', k, t) for i in range(1, LAST)]; new = [[r(m['routes'][k][j]) if s[j] else None for j in pick] for m, s in zip(maps, seen)]; none = [None] * len(pick)
        routes[k] = [*[old['routes'].get(k, {f: none})[f] if k in old['routes'] else none for f in a], *new, *[old['routes'][k][f] if k in old['routes'] else none for f in b]]
        assert k == 'hall' or len(old['routes'][k][0]) == len(pick)
    (OUT / f'{KIND}.json').write_text(json.dumps({'n': N, 'size': old['size'], 'places': places, 'routes': routes}, separators=(',', ':')) + '\n'); missing = [i for i in range(N) if not (OUT / KIND / f'{i:03d}.avif').exists()]; print('film', N, 'frames', 'missing', missing, round(sum(p.stat().st_size for p in (OUT / KIND).glob('*.avif')) / 1e6, 2), 'MB')
