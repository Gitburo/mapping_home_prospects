# -*- coding: utf-8 -*-
"""Couche RPG (REF-18 v2) : parts de cultures agricoles par commune.

Source : service WFS GeoPF (IGN) couche
IGNF_RPG_GRANDES-CATEGORIES-PARCELLES_2025:grandes_categories_parcelles
(Registre Parcellaire Graphique 2025, IGN / Ministère de l'Agriculture, licence
Ouverte). Chaque parcelle porte sa surface déclarée (surf_parc, ha) et son
groupe de culture (code_group : 1 blé tendre, 2 maïs, 16 fourrage,
17 estives et landes, 18 prairies permanentes, 20 vergers, 21 vignes, …).
Légende : WFS RPG.LATEST:codes_cultures (code_groupe_culture /
libelle_groupe_culture).

Méthode : requête paginée par commune (bbox, géométrie incluse), intersection
avec la géométrie (simplifiée) de la commune du snapshot, surfaces recalculées
en Lambert-93 (pyproj). La part agricole est rapportée à la surface communale
officielle (geo.api.gouv.fr, cache local ; repli : surface du polygone).

Sortie : scripts/data/communes_rpg.csv
  insee, rpg_ha, rpg_pct, rpg_g1, rpg_g1_pct, rpg_g2, rpg_g2_pct,
  rpg_g3, rpg_g3_pct
Cache/reprise : /workspace/elections_stab/cache_rpg/*.json
Usage : python3 scripts/build_rpg.py [--surface-cache chemin]
"""
import argparse
import csv
import json
import os
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
import urllib.error
import urllib.request

from pyproj import Transformer
import shapely
from shapely.geometry import shape
from shapely.ops import transform
from shapely.prepared import prep

REPO = "/workspace/github__Gitburo__mapping_home_prospects"
STAB = "/workspace/elections_stab"
CACHE = f"{STAB}/cache_rpg"
GEOJSON = f"{REPO}/apps/web/public/data/communes.geojson"
WFS = "https://data.geopf.fr/wfs/ows"

UA = {"User-Agent": "Mozilla/5.0 (mapping_home_prospects; open data snapshot)"}
LOCK = threading.Lock()
MIN_INTERVAL = 0.26
_last = [0.0]
TRANSFORM = Transformer.from_crs("EPSG:4326", "EPSG:2154", always_xy=True)

RPG_LAYER = "IGNF_RPG_GRANDES-CATEGORIES-PARCELLES_2025:grandes_categories_parcelles"
PAGE = 1000
MAX_PAGES = 60

# RPG millésime métropole : les DROM (97xxx/98xxx) sont hors périmètre et
# leurs bbox géantes (Guyane notamment) provoquent des requêtes démesurées.
DOM = ("97", "98")


def wfs_get(url, tries=8):
    last = None
    for attempt in range(tries):
        with LOCK:
            wait = _last[0] + MIN_INTERVAL - time.monotonic()
            if wait > 0:
                time.sleep(wait)
            _last[0] = time.monotonic()
        try:
            req = urllib.request.Request(url, headers=UA)
            return urllib.request.urlopen(req, timeout=60).read()
        except urllib.error.HTTPError as e:
            last = e
            pause = min(60.0, 4.0 * (2 ** attempt)) if e.code in (429, 502, 503, 504) else 2 ** attempt + 1
            time.sleep(pause)
        except Exception as e:
            last = e
            time.sleep(2 ** attempt + 1)
    raise RuntimeError(f"WFS indisponible après {tries} essais ({last}) : " + url[:120])


def groupe_labels():
    path = os.path.join(CACHE, "groupes.json")
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    url = (f"{WFS}?SERVICE=WFS&VERSION=2.0.0&REQUEST=GetFeature"
           f"&TYPENAMES=RPG.LATEST:codes_cultures&COUNT=500"
           f"&OUTPUTFORMAT=application/json&SRSNAME=urn:ogc:def:crs:EPSG::4326")
    j = json.loads(wfs_get(url))
    out = {}
    for ft in j.get("features", []):
        p = ft["properties"]
        out[str(p["code_groupe_culture"])] = p["libelle_groupe_culture"]
    tmp = path + ".tmp"
    json.dump(out, open(tmp, "w"))
    os.replace(tmp, path)
    return out


def surfaces_officielles(insee_list, boxes):
    path = os.path.join(CACHE, "surfaces.json")
    cache = {}
    if os.path.exists(path):
        with open(path) as f:
            cache = json.load(f)
    manquants = [c for c in insee_list if c not in cache]
    for c in manquants:
        try:
            url = f"https://geo.api.gouv.fr/communes/{c}?fields=surface"
            j = json.loads(wfs_get(url))
            cache[c] = j.get("surface")
        except Exception:
            cache[c] = None
        time.sleep(0.1)
    if manquants:
        tmp = path + ".tmp"
        json.dump(cache, open(tmp, "w"))
        os.replace(tmp, path)
    return cache


def main():
    ap = argparse.ArgumentParser(description='Couche RPG (REF-18 v2)')
    ap.add_argument('--max', type=int, default=0,
                    help='traiter au plus N communes non cachées puis terminer')
    args = ap.parse_args()

    os.makedirs(CACHE, exist_ok=True)
    communes = []
    with open(f"{REPO}/scripts/data/communes_electorat.csv", encoding="utf-8") as f:
        communes = list(csv.DictReader(f))
    insee_list = [r["insee"] for r in communes]
    insee_set = set(insee_list)

    shapes, boxes = {}, {}
    with open(GEOJSON, encoding="utf-8") as f:
        gj = json.load(f)
    for ft in gj["features"]:
        c = ft["properties"].get("insee")
        if c in insee_set:
            g = shapely.make_valid(shape(ft["geometry"]))
            shapes[c] = g
            boxes[c] = g.bounds
    del gj
    print(f"{len(boxes)} communes", flush=True)

    labels = groupe_labels()
    surfaces = surfaces_officielles(insee_list, boxes)
    results = {}

    def work(c):
        path = os.path.join(CACHE, f"r_{c}.json")
        b = boxes[c]
        base = (f"{WFS}?SERVICE=WFS&VERSION=2.0.0&REQUEST=GetFeature"
                f"&TYPENAMES={RPG_LAYER}&OUTPUTFORMAT=application/json"
                f"&SRSNAME=urn:ogc:def:crs:EPSG::4326&COUNT={PAGE}"
                f"&BBOX={b[1]:.5f},{b[0]:.5f},{b[3]:.5f},{b[2]:.5f},urn:ogc:def:crs:EPSG::4326")
        geom = shapes[c]
        comm = prep(geom)
        areas, total_area = {}, 0.0
        for page in range(MAX_PAGES):
            raw = wfs_get(base + f"&STARTINDEX={page * PAGE}")
            feats = json.loads(raw).get("features", [])
            del raw
            for ft in feats:
                grp = str(ft["properties"].get("code_group") or "28")
                g = shape(ft["geometry"])
                if comm.contains(g):  # parcelle entièrement dans la commune
                    a = float(ft["properties"].get("surf_parc") or 0) * 10000.0
                else:
                    try:
                        if not g.intersects(geom):
                            continue
                        piece = transform(TRANSFORM.transform, g.intersection(geom))
                    except shapely.errors.GEOSException:
                        g = shapely.make_valid(g)
                        if not g.intersects(geom):
                            continue
                        piece = transform(TRANSFORM.transform, g.intersection(geom))
                    a = piece.area
                if a <= 0:
                    continue
                areas[grp] = areas.get(grp, 0.0) + a
                total_area += a
            if not feats:
                break
        res = {"ha": round(total_area / 10000, 1) if total_area else 0, "grp": []}
        if total_area > 0:
            ranked = sorted(areas.items(), key=lambda x: -x[1])[:3]
            res["grp"] = [[labels.get(k, k), round(100 * a / total_area, 1)] for k, a in ranked]
        tmp = path + ".tmp"
        json.dump(res, open(tmp, "w"))
        os.replace(tmp, path)
        return c, res

    todo = []
    for c in insee_list:
        if c not in boxes or c[:2] in DOM:
            continue
        path = os.path.join(CACHE, f"r_{c}.json")
        if os.path.exists(path):
            with open(path) as f:
                results[c] = json.load(f)
        else:
            todo.append(c)
    if args.max:
        todo = todo[:args.max]
    print(f"à traiter : {len(todo)}", flush=True)

    with ThreadPoolExecutor(max_workers=2) as ex:
        futs = [ex.submit(work, c) for c in todo]
        for done, fut in enumerate(as_completed(futs), 1):
            c, res = fut.result()
            results[c] = res
            if done % 25 == 0:
                print(f"rpg: {done}/{len(futs)}", flush=True)

    out = f"{REPO}/scripts/data/communes_rpg.csv"
    with open(out, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["insee", "rpg_ha", "rpg_pct", "rpg_g1", "rpg_g1_pct",
                    "rpg_g2", "rpg_g2_pct", "rpg_g3", "rpg_g3_pct"])
        for r in communes:
            c = r["insee"]
            fo = results.get(c, {"ha": None, "grp": []})
            grp = fo.get("grp") or []
            while len(grp) < 3:
                grp.append(["", ""])
            ha = fo.get("ha")
            surf = surfaces.get(c)
            pct = round(100 * ha / surf, 1) if (ha is not None and surf) else ""
            w.writerow([c, ha if ha is not None else "", pct,
                        grp[0][0], grp[0][1], grp[1][0], grp[1][1], grp[2][0], grp[2][1]])
    print("Écrit:", out)


if __name__ == "__main__":
    main()
