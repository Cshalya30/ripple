"""Turns the pngs from app_shots_v.mjs into the small files the website serves. python app_shots_v.py <folder of pngs> <site/web/public/img/app>"""
import sys, pathlib
from PIL import Image
src, out = map(pathlib.Path, sys.argv[1:3])
def save(name, im, width=None, q=58):
    if width: im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    im.convert('RGB').save(out / f'{name}.avif', quality=q); print(name, im.size, (out / f'{name}.avif').stat().st_size // 1024, 'KB')
t = Image.open(src / 'today.png'); save('today', t, 2200); save('today-s', t, 1100); save('phone', Image.open(src / 'phone.png')); save('chase', Image.open(src / 'chase.png').convert('RGB'))
for g in ('ahead', 'act', 'records', 'bank', 'ask'): save(f'g-{g}', Image.open(src / f'g-{g}.png'))
