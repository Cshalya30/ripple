"""Fetch extra Poly Haven CC0 models by name: python fetch_more.py <outdir> <model>..."""
import json, sys, os, hashlib, urllib.request, concurrent.futures as cf
OUT, names = sys.argv[1], sys.argv[2:]; get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'asset-fetch/1.0'}), timeout=60).read()
jobs = []; man = json.load(open(f'{OUT}/MANIFEST.json'))
for m in names:
    f = json.loads(get(f'https://api.polyhaven.com/files/{m}'))['gltf']; g = f['2k' if '2k' in f else '1k']['gltf']; d = f'{OUT}/models/{m}'; i = json.loads(get(f'https://api.polyhaven.com/info/{m}'))
    jobs += [(g['url'], f'{d}/{m}.gltf', g.get('md5'))] + [(v['url'], f'{d}/{k}', v.get('md5')) for k, v in g.get('include', {}).items()]; man[m] = dict(kind='model', dims_mm=i.get('dimensions'), polys=i.get('polycount'), authors=list(i.get('authors', {})))
def dl(j):
    u, p, md5 = j; b = get(u)
    if md5 and hashlib.md5(b).hexdigest() != md5: raise RuntimeError('md5 mismatch ' + u)
    os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(b); return len(b)
with cf.ThreadPoolExecutor(4) as ex: print(sum(ex.map(dl, jobs)) // 2**20, 'MB')
json.dump(man, open(f'{OUT}/MANIFEST.json', 'w'), indent=1)
