"""Turn the Blender passes into web layers. The 'white wall' pass holds only light and shadow; multiplying it by a paint colour gives real-looking paint."""
import sys, os
from PIL import Image, ImageChops
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); R, O = root + '/3d/renders/', root + '/site/public/img/'
def save(im, n, q=86): im.convert('RGB').save(O + n, quality=q, optimize=True, progressive=True); print(n, os.path.getsize(O + n) // 1024, 'KB')
for k, size, pre in (('a', (1440, 900), ''), ('p', (780, 1688), 'p')):
    if not all(os.path.exists(R + f'{k}_{n}.png') for n in ('bg', 'fg', 'white')): continue
    save(Image.open(R + k + '_bg.png'), k + '_bg.jpg'); Image.open(R + k + '_fg.png').save(O + k + '_fg.webp', quality=88, method=6); print(k + '_fg.webp', os.path.getsize(O + k + '_fg.webp') // 1024, 'KB')
    w = Image.open(R + k + '_white.png').convert('L').convert('RGB').resize(size, Image.LANCZOS)
    # lift the light so sunlit paint reaches full colour
    v = sorted(w.convert('L').resize((144, 90)).tobytes()); hi = v[int(len(v) * .97)]; w = w.point(lambda q: min(255, int(q * 255 / hi)))
    for n, c in dict(green=(24, 92, 66), gold=(255, 186, 72), red=(176, 34, 16), cream=(255, 246, 226)).items(): save(ImageChops.multiply(w, Image.new('RGB', w.size, c)), f'{pre}paint_{n}.jpg', 82)
for k, size in (('h', (1440, 860)), ('hp', (780, 1440))):
    if not all(os.path.exists(R + f'{k}_{n}.png') for n in ('on', 'off', 'white')): continue
    for n in ('on', 'off'): save(Image.open(R + f'{k}_{n}.png').convert('RGB'), f'{k}_{n}.jpg')
    w = Image.open(R + k + '_white.png').convert('L').convert('RGB').resize(size, Image.LANCZOS)
    v = sorted(w.convert('L').resize((144, 90)).tobytes()); hi = v[int(len(v) * .6)]; w = w.point(lambda q: min(255, int(q * 255 / hi)))
    for n, c in dict(gold=(255, 186, 72), red=(176, 34, 16), cream=(255, 246, 226)).items(): save(ImageChops.multiply(w, Image.new('RGB', w.size, c)), f'{k}_{n}.jpg', 80)
def burn(im, start, full, k):
    # darkroom burn: the floor falls off to k of its brightness so the headline stays readable on it
    w, h = im.size; g = Image.new('L', (1, h)); g.putdata([int(255 * (1 - (1 - k) * min(1, max(0, (y / h - start) / (full - start))))) for y in range(h)])
    return ImageChops.multiply(im.convert('RGB'), Image.merge('RGB', [g.resize((w, h))] * 3))
for a, b in (('b_full', (.62, .80, .66)), ('b_port', (.58, .70, .58))):
    if os.path.exists(R + a + '.png'): save(burn(Image.open(R + a + '.png'), *b), a + '.jpg', 87)
def unbrand(im):
    """The clipboard model has a made-up maker's name stamped on its clip: fill it from the bare steel just below."""
    from PIL import ImageFilter, ImageDraw
    k = im.width / 1440; b = [round(v * k) for v in (1130, 174, 1218, 198)]; pad = im.crop(b).filter(ImageFilter.MinFilter(9)).filter(ImageFilter.MinFilter(9)).filter(ImageFilter.GaussianBlur(5 * k))
    m = Image.new('L', pad.size, 0); ImageDraw.Draw(m).rounded_rectangle([4 * k, 3 * k, pad.width - 4 * k, pad.height - 3 * k], 6 * k, fill=255); im.paste(pad, b[:2], m.filter(ImageFilter.GaussianBlur(2 * k))); return im
for n in ('d', 'dp'):
    if os.path.exists(R + n + '.png'): im = Image.open(R + n + '.png').convert('RGB'); save(unbrand(im) if n == 'd' else im, n + '.jpg')
for n in ('c', 'cp'):
    if os.path.exists(R + n + '.png'): save(Image.open(R + n + '.png'), n + '.jpg')
