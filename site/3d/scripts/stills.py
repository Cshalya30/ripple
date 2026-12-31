"""The still pictures of the website, in the same air and with the same bank as the film. python stills.py <img/v folder> [open] [places]
open: the first picture of the flight, drawn large (renders/valley2/flight_big, flight_bigtall). places: bank, road and orders with the new bank laid in (renders/valley2/places, patch_places.py)."""
import sys, pathlib, tempfile, subprocess
import numpy as np
from PIL import Image, ImageFilter
HERE = pathlib.Path(__file__).resolve().parent; R = HERE.parent / 'renders/valley2'; OUT = pathlib.Path(sys.argv[1]); WHAT = sys.argv[2:]
code = (HERE / 'film_files.py').read_text(encoding='utf-8').split("if __name__ == '__main__'")[0]
def save(im, name, w, q):
    im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS); im.save(OUT / f'{name}.avif', quality=q, speed=2, subsampling='4:2:0'); print(name, im.size, (OUT / f'{name}.avif').stat().st_size // 1000, 'KB')
if 'open' in WHAT:
    for tail, name, w, q in (('_big', 'wide-2000', 2000, 50), ('_bigtall', 'tall-1000', 1000, 48)):
        env = {'__file__': str(HERE / 'film_files.py'), '__name__': 'part'}; keep = sys.argv; sys.argv = ['x', str(R / f'flight{tail}'), '.', '.']; exec(code, env); sys.argv = keep; n = '000'
        with tempfile.TemporaryDirectory() as t:
            im = env['whole'](n); im.save(f'{t}/{n}.png', compress_level=1); np.save(f'{t}/{n}_dist.npy', np.stack(env['deep'](n, *im.size)[:3])); e = {'src': t, 'out': t, 'todo': {n: n}}; exec(env['BODY'], e)
        save(Image.fromarray((np.clip(env['air'](e['a'], n), 0, 1) * 255 + .5).astype(np.uint8)), name, w, q)
if 'places' in WHAT:
    for name in ('bank', 'road', 'orders'):
        box = R / f'places/{name}_new.box'
        if not box.exists(): continue
        im = Image.open(R / f'places/{name}.png').convert('RGB'); w, h = im.size; x0, y0, x1, y1 = [float(v) for v in box.read_text().split()]; b = [round(x0 * w) + 6, round(y0 * h) + 6, round(x1 * w) - 6, round(y1 * h) - 6]
        b = [0 if x0 <= 0 else b[0], 0 if y0 <= 0 else b[1], w if x1 >= 1 else b[2], h if y1 >= 1 else b[3]]; m = Image.new('L', im.size, 0); m.paste(255, b); im.paste(Image.open(R / f'places/{name}_new.png').convert('RGB'), (0, 0), m.filter(ImageFilter.GaussianBlur(2)))
        with tempfile.TemporaryDirectory() as t:
            im.save(f'{t}/{name}.png', compress_level=1); (pathlib.Path(t) / 'out').mkdir(); [(pathlib.Path(t) / f).write_bytes((R / 'places' / f).read_bytes()) for f in (f'{name}_dist.npy', f'{name}.json')]
            subprocess.run([sys.executable, str(HERE.parents[2] / 'design/valley/grade.py'), t, f'{t}/out', f'{name}={name}'], check=True, stdout=subprocess.DEVNULL); g = Image.open(f'{t}/out/{name}.webp').convert('RGB'); g.load()
        save(g, f'{name}-2000', 2000, 50); save(g, f'{name}-1000', 1000, 48)
