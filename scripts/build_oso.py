# -*- coding: utf-8 -*-
"""Couche OSO (REF-18 v2) : occupation du sol CES-Bio/THEIA par commune.

Source : carte raster OSO 2023 (CES-Bio/THEIA/CNES, chaîne iota2, Sentinel-2,
10 m, Lambert-93, 24 classes, kappa 0,847) — dupliquée en accès direct sans
compte sur entrepot.recherche.data.gouv.fr (doi:10.57745/UZ2NJ7 ; portail
officiel theia.cnes.fr). Archive locale :
/workspace/elections_stab/oso/OSO_20230101_RASTER/DATA/OCS_2023.tif
(préalable : télécharger OSO_20230101_RASTER.tar.gz puis extraire).

Classes (métadonnées du produit) :
  1-4  artificialisé (bâtis denses/diffus, zones ind/com, routes)
  5-12 cultures (colza, céréales, protéagineux, soja, tournesol, maïs, riz,
       tubercules/racines)
  13   prairies
  14-15, 24 vergers, vignes, serres
  16-17 forêts feuillus / conifères
  18-19 pelouses, landes ligneuses
  20-23 surfaces minérales, plages/dunes, glaciers/neiges, eau

Méthode : pour chaque commune, fenêtre raster sur l'emprise (géométrie
simplifiée du snapshot reprojetée en EPSG:2154), masque par rasterisation de la
géométrie, comptage des classes -> parts en % de la surface communale.

Sortie : scripts/data/communes_oso.csv
  insee, oso_art, oso_cul, oso_pra, oso_vvg, oso_for, oso_plo, oso_eau, oso_nat
  (% de la commune ; oso_nat = forêt + prairies + pelouses/landes + eau/minéral)
Cache/reprise : /workspace/elections_stab/cache_oso/*.json
Usage : python3 scripts/build_oso.py [--raster chemin]
"""
import argparse
import csv
import json
import os
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

import numpy
import rasterio
from pyproj import Transformer
from rasterio.features import geometry_mask
from rasterio.windows import from_bounds
from shapely.geometry import shape
from shapely.ops import transform

REPO = "/workspace/github__Gitburo__mapping_home_prospects"
STAB = "/workspace/elections_stab"
CACHE = f"{STAB}/cache_oso"
GEOJSON = f"{REPO}/apps/web/public/data/communes.geojson"
RASTER = f"{STAB}/oso/OSO_20230101_RASTER/DATA/OCS_2023.tif"
LOCK = threading.Lock()
TRANSFORM = Transformer.from_crs("EPSG:4326", "EPSG:2154", always_xy=True)
RB = None

GROUPES = {
    "art": [1, 2, 3, 4],
    "cul": [5, 6, 7, 8, 9, 10, 11, 12],
    "pra": [13],
    "vvg": [14, 15, 24],
    "for": [16, 17],
    "plo": [18, 19],
    "eau": [20, 21, 22, 23],
}


def compte(commune_2154, src):
    minx, miny, maxx, maxy = commune_2154.bounds
    if not (minx < RB[2] and maxx > RB[0] and miny < RB[3] and maxy > RB[1]):
        return None
    win = from_bounds(minx, miny, maxx, maxy, transform=src.transform)
    win = rasterio.windows.Window(int(win.col_off), int(win.row_off),
                                  max(1, int(numpy.ceil(win.width))),
                                  max(1, int(numpy.ceil(win.height))))
    if win.width <= 0 or win.height <= 0:
        return None
    data = src.read(1, window=win)
    mask = geometry_mask([commune_2154], out_shape=(data.shape[0], data.shape[1]),
                         transform=src.window_transform(win), invert=True)
    vals, counts = numpy.unique(data[mask], return_counts=True)
    return dict(zip(vals.tolist(), counts.tolist()))


def main():
    ap = argparse.ArgumentParser(description='Couche OSO (REF-18 v2)')
    ap.add_argument('--raster', default=RASTER)
    args = ap.parse_args()

    os.makedirs(CACHE, exist_ok=True)
    communes = []
    with open(f"{REPO}/scripts/data/communes_electorat.csv", encoding="utf-8") as f:
        communes = list(csv.DictReader(f))
    insee_list = [r["insee"] for r in communes]
    insee_set = set(insee_list)

    geoms = {}
    with open(GEOJSON, encoding="utf-8") as f:
        gj = json.load(f)
    for ft in gj["features"]:
        c = ft["properties"].get("insee")
        if c in insee_set:
            geoms[c] = transform(TRANSFORM.transform, shape(ft["geometry"]))
    print(f"{len(geoms)} communes", flush=True)

    src = rasterio.open(args.raster)
    global RB
    RB = tuple(src.bounds)
    results = {}

    def work(c):
        path = os.path.join(CACHE, f"o_{c}.json")
        if os.path.exists(path):
            with open(path) as f:
                return c, json.load(f)
        counts = compte(geoms[c], src)
        res = {}
        if counts:
            total = sum(counts.values())
            agg = {}
            for cle, classes in GROUPES.items():
                agg[cle] = sum(counts.get(v, 0) for v in classes)
            for cle, n in agg.items():
                res[cle] = round(100 * n / total, 1)
            res["nat"] = round(100 * (agg["for"] + agg["pra"] + agg["plo"] + agg["eau"]) / total, 1)
        tmp = path + ".tmp"
        json.dump(res, open(tmp, "w"))
        os.replace(tmp, path)
        return c, res

    with ThreadPoolExecutor(max_workers=1) as ex:
        futs = [ex.submit(work, c) for c in insee_list if c in geoms]
        for done, fut in enumerate(as_completed(futs), 1):
            c, res = fut.result()
            results[c] = res
            if done % 200 == 0:
                print(f"oso: {done}/{len(futs)}", flush=True)
    src.close()

    out = f"{REPO}/scripts/data/communes_oso.csv"
    with open(out, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["insee", "oso_art", "oso_cul", "oso_pra", "oso_vvg",
                    "oso_for", "oso_plo", "oso_eau", "oso_nat"])
        for r in communes:
            res = results.get(r["insee"], {})
            w.writerow([r["insee"]] + [res.get(k, "") for k in
                        ("art", "cul", "pra", "vvg", "for", "plo", "eau", "nat")])
    print("Écrit:", out)


if __name__ == "__main__":
    main()
