"""Fetch CC0 assets from Poly Haven (polyhaven.com/license) and write a manifest."""
import json, sys, os, time, urllib.error, hashlib, urllib.request, concurrent.futures as cf
OUT = sys.argv[1]
UA = {"User-Agent": "asset-fetch/1.0"}
MODELS = """overhead_crane modular_factory_facade drill_press_01 old_drill_press bench_vice_01 steel_frame_shelves_01
steel_frame_shelves_03 worn_metal_rack hand_truck power_box_01 utility_box_01 rollershutter_door hanging_industrial_lamp
metal_office_desk wall_clock clipboard binder_notebook metal_stool_01 portable_welding_cart tool_cart industrial_storage_cart
exterior_aircon_unit modular_industrial_pipes_01 modular_electric_cables mounted_fluorescent_lights fire_alarm
korean_fire_extinguisher_01 metal_tool_chest wooden_crate_02 Barrel_01 ladder_sectioned_01 WetFloorSign_01 office_notepads
vintage_telephone_wall_clock metal_trash_can""".split()
TEX = """box_profile_metal_sheet corrugated_iron_02 painted_plaster_wall white_plaster_02 hangar_concrete_floor
concrete_floor_worn_001 green_metal_rust metal_plate painted_metal_shutter rusty_metal_02 blue_metal_plate worn_plaster_wall""".split()
HDRI = "empty_warehouse_01 small_workshop studio_small_08 industrial_sunset_02_puresky".split()
def get(u):
    for n in range(6):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=120).read()
        except urllib.error.HTTPError: raise
        except Exception:
            if n == 5: raise
            time.sleep(1.5 * (n + 1))
jobs, info = [], {}
def add(url, path, md5=None): jobs.append((url, path, md5))
for m in MODELS:
    try:
        f = json.loads(get(f"https://api.polyhaven.com/files/{m}")); i = json.loads(get(f"https://api.polyhaven.com/info/{m}"))
    except Exception as e: print("MISS", m, e); continue
    res = "2k" if "2k" in f["gltf"] else "1k"; g = f["gltf"][res]["gltf"]; d = f"{OUT}/models/{m}"
    add(g["url"], f"{d}/{m}.gltf", g.get("md5"))
    for k, v in g.get("include", {}).items(): add(v["url"], f"{d}/{k}", v.get("md5"))
    info[m] = dict(kind="model", dims_mm=i.get("dimensions"), polys=i.get("polycount"), authors=list(i.get("authors", {})))
for t in TEX:
    try: f = json.loads(get(f"https://api.polyhaven.com/files/{t}")); i = json.loads(get(f"https://api.polyhaven.com/info/{t}"))
    except Exception as e: print("MISS", t, e); continue
    for mp in ("Diffuse", "nor_gl", "Rough", "Displacement", "AO"):
        if mp in f:
            r = f[mp].get("2k") or f[mp]["1k"]; x = r.get("jpg") or r.get("png")
            add(x["url"], f"{OUT}/textures/{t}/{t}_{mp}{os.path.splitext(x['url'])[1]}", x.get("md5"))
    info[t] = dict(kind="texture", dims_mm=i.get("dimensions"), authors=list(i.get("authors", {})))
for h in HDRI:
    f = json.loads(get(f"https://api.polyhaven.com/files/{h}")); x = f["hdri"]["2k"]["hdr"]
    add(x["url"], f"{OUT}/hdri/{h}.hdr", x.get("md5")); info[h] = dict(kind="hdri")
def dl(j):
    u, p, md5 = j
    if os.path.exists(p): return 0
    os.makedirs(os.path.dirname(p), exist_ok=True); b = get(u)
    if md5 and hashlib.md5(b).hexdigest() != md5: raise RuntimeError("md5 mismatch " + u)
    open(p, "wb").write(b); return len(b)
with cf.ThreadPoolExecutor(4) as ex: n = sum(ex.map(dl, jobs))
json.dump(info, open(f"{OUT}/MANIFEST.json", "w"), indent=1)
print(len(jobs), "files", n // 2**20, "MB")
for k, v in info.items():
    if v["kind"] == "model": print(k, v["dims_mm"], v["polys"])
