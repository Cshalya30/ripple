"""Blender pictures to web pictures. python film.py stills | film <folder with a/ and p/>
The light pass ("white") holds only light and shadow; multiplied by a paint colour it looks like that paint under the same light."""
import json, os, re, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageChops, ImageDraw, ImageFilter
import numpy as np
site = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); T, R = site + '/3d/renders/take/', site + '/3d/renders/'
O, D = site + '/web/public/img/', site + '/web/src/data/'
PAINT = dict(green=(24, 92, 66), gold=(255, 186, 72), red=(176, 34, 16), cream=(255, 246, 226)); jobs, sizes = [], {}
def save(im, name, q, w=None):
    if w and w != im.width: im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    jobs.append((im, O + name + '.avif', q)); return im
def write(job): im, path, q = job; im.save(path, quality=q, speed=3); return os.path.basename(path), os.path.getsize(path) // 1024
def light(path, w, top):
    im = Image.open(path).convert('L'); im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    v = sorted(im.resize((144, 90)).tobytes()); hi = v[int(len(v) * top)]; return im.point(lambda q: min(255, int(q * 255 / hi))).convert('RGB')
def paints(path, w, top, prefix, colours, q=48):
    im = light(path, w, top)
    for n in colours: save(ImageChops.multiply(im, Image.new('RGB', im.size, PAINT[n])), f'{prefix}{n}', q)
def unbrand(im):
    """The clipboard model has a made-up maker's name stamped on its clip: fill it from the bare steel just below."""
    k = im.width / 1440; b = [round(v * k) for v in (1130, 174, 1218, 198)]; pad = im.crop(b).filter(ImageFilter.MinFilter(9)).filter(ImageFilter.MinFilter(9)).filter(ImageFilter.GaussianBlur(5 * k))
    m = Image.new('L', pad.size, 0); ImageDraw.Draw(m).rounded_rectangle([4 * k, 3 * k, pad.width - 4 * k, pad.height - 3 * k], 6 * k, fill=255); im.paste(pad, b[:2], m.filter(ImageFilter.GaussianBlur(2 * k))); return im
def stills():
    cuts = dict(wide=[], phone=[], px=[])
    for k, w in (('a', 1440), ('p', 780)):
        for n, q in (('bg', 52), ('fg', 58)):
            im = Image.open(T + f'{k}_{n}.png'); save(im, f'{k}_{n}', q, w)
            if k == 'a': save(im, f'{k}_{n}@2', q - 4)
        for i in range(1, 5):
            im = Image.open(T + f'{k}_s{i}.png'); x0, y0, x1, y1 = im.getchannel('A').getbbox(); cut = im.crop((x0, y0, x1, y1))
            cuts['wide' if k == 'a' else 'phone'].append([round(v, 3) for v in (x0 / im.width * 100, y0 / im.height * 100, (x1 - x0) / im.width * 100, (y1 - y0) / im.height * 100)])
            save(cut, f'{k}_s{i}', 62)
            if k == 'a': cuts['px'].append(list(cut.size))
        paints(R + f'{k}_white.png', w, .97, 'paint_' if k == 'a' else 'ppaint_', PAINT)
    for k, w in (('h', 1440), ('hp', 780)):
        for n in ('on', 'off'):
            im = save(Image.open(T + f'{k}_{n}.png').convert('RGB'), f'{k}_{n}', 52, w); sizes[f'{k}_{n}'] = list(im.size)
            if k == 'h': save(Image.open(T + f'{k}_{n}.png').convert('RGB'), f'{k}_{n}@2', 48)
        paints(T + f'{k}_white.png', w, .6, f'{k}_', ('gold', 'red', 'cream'))
    for n in ('c', 'd'):
        im = Image.open(R + n + '.png').convert('RGB'); im = unbrand(im) if n == 'd' else im
        sizes[n] = list(save(im, n, 54, 1440).size); save(im, n + '@2', 50, 2160)
        sizes[n + 'p'] = list(save(Image.open(R + n + 'p.png').convert('RGB'), n + 'p', 52, 780).size)
    im = light(T + 'h_white.png', 1440, .6).crop((0, 20, 1000, 270)).resize((1440, 330), Image.LANCZOS); save(ImageChops.multiply(im, Image.new('RGB', im.size, PAINT['cream'])), 'mark', 45)  # bare plaster for the big name in the footer
    json.dump(cuts, open(D + 'signs.json', 'w')); json.dump(sizes, open(D + 'pictures.json', 'w'))
def film(src):
    for k, w in (('a', 1280), ('p', 600)):
        os.makedirs(site + f'/web/public/film/{k}', exist_ok=True)
        for f in sorted(os.listdir(f'{src}/{k}')):
            n = int(re.search(r'\d+', f)[0])
            if k == 'p' and n % 2: continue  # a phone loads every second frame
            out = site + f'/web/public/film/{k}/{n:03d}.avif'
            if not os.path.exists(out) or os.path.getmtime(out) < os.path.getmtime(f'{src}/{k}/{f}'): jobs.append((f'{src}/{k}/{f}', out, 42))
def marigold(im):
    """Sunlight bleaches the painted line to peach in the render. Bring only that line back to the page's marigold; the plaster is far paler, so it is left alone."""
    a = np.asarray(im, np.float32); r, g, b = a[..., 0], a[..., 1], a[..., 2]; top = np.maximum(a.max(2), 1); spread = np.maximum(r - b, 1); hue, sat = 60 * (g - b) / spread, spread / top
    w = np.clip((hue - 17) / 5, 0, 1) * np.clip((46 - hue) / 5, 0, 1) * np.clip((sat - .34) / .1, 0, 1) * np.clip((r - 130) / 40, 0, 1) * (r >= g) * (g >= b)
    for c, k in ((1, .70), (2, .25)): a = a if a.flags.writeable else a.copy(); a[..., c] += (r * k - a[..., c]) * w
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def frame(job): p, out, q = job; marigold(Image.open(p).convert('RGB')).save(out, quality=q, speed=6); return os.path.getsize(out)
if sys.argv[1] == 'stills':
    stills()
    with ThreadPoolExecutor(4) as ex: done = list(ex.map(write, jobs))
    print(*(f'{n} {k}' for n, k in done), '| KB in all', sum(k for _, k in done))
else:
    film(sys.argv[2])
    with ThreadPoolExecutor(4) as ex: s = list(ex.map(frame, jobs))
    print(len(s), 'frames,', sum(s) // 1024, 'KB')
