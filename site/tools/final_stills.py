"""Cuts the raw pictures from final_stills.mjs into ones a person can look at.   python final_stills.py <folder>"""
import pathlib, sys
from PIL import Image
OUT = pathlib.Path(sys.argv[1]); RAW = OUT / 'raw'; GREY = (120, 120, 120)
def side(ims, gap=12):
    o = Image.new('RGB', (sum(i.width for i in ims) + gap * (len(ims) - 1), max(i.height for i in ims)), GREY); x = 0
    for i in ims: o.paste(i, (x, 0)); x += i.width + gap
    return o
for f in sorted(RAW.glob('*.jpg')):
    n = f.stem
    if n[-2:] in ('_2', '_3') and 'phone' in n: continue
    im = Image.open(f).convert('RGB')
    if n.startswith('site-laptop-2'):
        for i, y in enumerate(range(0, im.height, 1350)): im.crop((0, y, im.width, min(y + 1350, im.height))).save(OUT / f'{n}-{i:02}.jpg', quality=86)
        continue
    if n.startswith('site-phone-2'):
        for i, y in enumerate(range(0, im.height, 1500 * 5)): side([im.crop((0, y + k * 1500, im.width, min(y + k * 1500 + 1500, im.height))) for k in range(5) if y + k * 1500 < im.height]).save(OUT / f'{n}-{i}.jpg', quality=86)
        continue
    if 'app-phone' in n: im = side([im] + [Image.open(RAW / f'{n}_{k}.jpg').convert('RGB') for k in (2, 3) if (RAW / f'{n}_{k}.jpg').exists()])
    im.save(OUT / f'{n}.jpg', quality=88)
print(len(list(OUT.glob('*.jpg'))), 'pictures')
