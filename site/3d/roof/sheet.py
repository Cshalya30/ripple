"""A contact sheet: python sheet.py <folder> <out.png> <columns> <tile width>"""
import sys, glob; from PIL import Image, ImageDraw
f = sorted(glob.glob(sys.argv[1] + '/[0-9][0-9][0-9].png')); c, w = int(sys.argv[3]), int(sys.argv[4]); a = Image.open(f[0]); h = round(w * a.height / a.width); o = Image.new('RGB', (c * w, -(-len(f) // c) * h)); d = ImageDraw.Draw(o)
for i, p in enumerate(f): o.paste(Image.open(p).convert('RGB').resize((w, h)), (i % c * w, i // c * h)); d.text((i % c * w + 6, i // c * h + 4), p[-7:-4], fill='white')
o.save(sys.argv[2])
