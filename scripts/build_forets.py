# -*- coding: utf-8 -*-
"""Couche forêt (REF-18) : densité de boisement + essences dominantes par commune.

Deux sources WFS GeoPF (IGN, Licence Ouverte / Etalab), correspondant aux
tables ouvertes « forêt » de data.gouv :

1. ObsForets.Ressources.TxBoisement:taux_boisement_communal (Observatoire des
   forêts / Inventaire forestier national) : surface forestière (ha), taux de
   boisement (%), déclinaison feuillus / conifères / mixtes / sans couvert (ha),
   millésime photo (annee_pva). Téléchargement en masse paginé, sans géométrie.

2. LANDCOVER.FORESTINVENTORY.V2:formation_vegetale (BD Forêt® v2) : formations
   forestières décrites par type (tfv) et essence prépondérante. Requête par
   commune (bbox paginée, géométrie incluse), puis intersection avec la
   géométrie (simplifiée) de la commune du snapshot : surfaces par essence ->
   essences dominantes (top 3). Seuls les codes FF* (forêt fermée) et FO*
   (forêt ouverte) sont comptés comme forêt ; les landes (LA*) sont écartées.

Précision : les surfaces BD Forêt v2 sont recalculées en Lambert-93 (pyproj)
par intersection avec la géométrie simplifiée du snapshot ; le taux officiel
de l'Inventaire forestier (colonne foret_pct) reste la référence.

Sortie : scripts/data/communes_forets.csv
  insee, foret_ha, foret_pct, foret_feuillus, foret_coniferes, foret_mixtes,
  foret_sans_couvert, foret_an, foret_ess1, foret_ess1_pct,
  foret_ess2, foret_ess2_pct, foret_ess3, foret_ess3_pct
Cache/reprise : /workspace/elections_stab/cache_forets/*.json
Usage : python3 scripts/build_forets.py [--phase all|boisement|formations]
"""
import argparse
import csv
import json
import os
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
import urllib.request

from pyproj import Transformer
from shapely.geometry import shape
from shapely.ops import transform

REPO = "/workspace/github__Gitburo__mapping_home_prospects"
STAB = "/workspace/elections_stab"
CACHE = f"{STAB}/cache_forets"
GEOJSON = f"{REPO}/apps/web/public/data/communes.geojson"
WFS = "https://data.geopf.fr/wfs/ows"

UA = {"User-Agent": "Mozilla/5.0 (mapping_home_prospects; open data snapshot)"}
LOCK = threading.Lock()
MIN_INTERVAL = 0.26
_last = [0.0]
TRANSFORM = Transformer.from_crs("EPSG:4326", "EPSG:2154", always_xy=True)

BOISEMENT_LAYER = "ObsForets.Ressources.TxBoisement:taux_boisement_communal"
FORMATION_LAYER = "LANDCOVER.FORESTINVENTORY.V2:formation_vegetale"
PAGE = 500
MAX_PAGES = 40


def wfs_get(url, tries=4):
    for attempt in range(tries):
        with LOCK:
            wait = _last[0] + MIN_INTERVAL - time.monotonic()
            if wait > 0:
                time.sleep(wait)
            _last[0] = time.monotonic()
        try:
            req = urllib.request.Request(url, headers=UA)
            return urllib.request.urlopen(req, timeout=120).read()
        except Exception:
            time.sleep(2 ** attempt + 1)
    raise RuntimeError("WFS indisponible après plusieurs essais : " + url[:120])


def phase_boisement():
    os.makedirs(CACHE, exist_ok=True)
    path = os.path.join(CACHE, "taux_boisement.json")
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    base = (f"{WFS}?SERVICE=WFS&VERSION=2.0.0&REQUEST=GetFeature"
            f"&TYPENAMES={BOISEMENT_LAYER}&OUTPUTFORMAT=application/json"
            f"&SRSNAME=urn:ogc:def:crs:EPSG::4326&COUNT={PAGE}"
            "&PROPERTYNAME=insee_commune,surface_foret,taux_boisement,"
            "feuillus,coniferes,mixtes,sans_couvert,annee_pva")
    depts = [f"{i:02d}" for i in range(1, 96) if i != 20] + ["2A", "2B"]
    out = {}
    for dpt in depts:
        rows, start, total = [], 0, None
        cql = f"&CQL_FILTER=dpt%3D%27{dpt}%27"
        for _ in range(MAX_PAGES):
            j = json.loads(wfs_get(base + cql + f"&STARTINDEX={start}"))
            feats = j.get("features", [])
            total = total or j.get("numberMatched")
            rows.extend(feats)
            start += len(feats)
            if not feats or start >= (total or 0) or len(rows) >= (total or 0):
                break
        for ft in rows:
            p = ft["properties"]
            if p.get("insee_commune"):
                out[p["insee_commune"]] = p
        print(f"taux_boisement: dpt {dpt} -> {total} (cumul {len(out)})", flush=True)
    tmp = path + ".tmp"
    json.dump(out, open(tmp, "w"))
    os.replace(tmp, path)
    print(f"taux_boisement: {len(out)} communes", flush=True)
    return out


def phase_formations(insee_list, boxes):
    os.makedirs(CACHE, exist_ok=True)
    results = {}

    def work(c):
        path = os.path.join(CACHE, f"f_{c}.json")
        if os.path.exists(path):
            with open(path) as f:
                return c, json.load(f)
        b = boxes[c]
        base = (f"{WFS}?SERVICE=WFS&VERSION=2.0.0&REQUEST=GetFeature"
                f"&TYPENAMES={FORMATION_LAYER}&OUTPUTFORMAT=application/json"
                f"&SRSNAME=urn:ogc:def:crs:EPSG::4326&COUNT={PAGE}"
                f"&BBOX={b[1]:.5f},{b[0]:.5f},{b[3]:.5f},{b[2]:.5f},urn:ogc:def:crs:EPSG::4326")
        geom = boxes[c]
        comm = shapes[c]
        areas, total_area = {}, 0.0
        for page in range(MAX_PAGES):
            raw = wfs_get(base + f"&STARTINDEX={page * PAGE}")
            feats = json.loads(raw).get("features", [])
            for ft in feats:
                p = ft["properties"]
                code = p.get("code_tfv") or ""
                if not (code.startswith("FF") or code.startswith("FO")):
                    continue
                g = shape(ft["geometry"])
                if not g.intersects(comm):
                    continue
                piece = transform(TRANSFORM.transform, g.intersection(comm))
                a = piece.area
                if a <= 0:
                    continue
                essence = (p.get("essence") or "").strip() or "n/r"
                areas[essence] = areas.get(essence, 0.0) + a
                total_area += a
            if not feats:
                break
        res = {"ha": round(total_area / 10000, 1) if total_area else 0,
               "ess": []}
        if total_area > 0:
            ranked = sorted(areas.items(), key=lambda x: -x[1])[:3]
            res["ess"] = [[e, round(100 * a / total_area, 1)] for e, a in ranked]
        tmp = path + ".tmp"
        json.dump(res, open(tmp, "w"))
        os.replace(tmp, path)
        return c, res

    with ThreadPoolExecutor(max_workers=4) as ex:
        futs = [ex.submit(work, c) for c in insee_list if c in boxes]
        for done, fut in enumerate(as_completed(futs), 1):
            c, res = fut.result()
            results[c] = res
            if done % 100 == 0:
                print(f"formations: {done}/{len(futs)}", flush=True)
    return results


def surfaces_manquantes(insee_list, bois):
    """Surface officielle (ha) via geo.api.gouv.fr pour les communes absentes de
taux_boisement (trou source : dpts 01 et 07) -> taux de boisement estimé
à partir de la surface BD Forêt v2 intersectée."""
    path = os.path.join(CACHE, "surfaces_manquantes.json")
    cache = {}
    if os.path.exists(path):
        with open(path) as f:
            cache = json.load(f)
    manquants = [c for c in insee_list if c not in bois and c not in cache]
    for c in manquants:
        try:
            url = f"https://geo.api.gouv.fr/communes/{c}?fields=surface"
            j = json.loads(wfs_get(url))
            cache[c] = j.get("surface")
        except Exception:
            cache[c] = None
        time.sleep(0.15)
    if manquants:
        tmp = path + ".tmp"
        json.dump(cache, open(tmp, "w"))
        os.replace(tmp, path)
    return cache


def main():
    ap = argparse.ArgumentParser(description='Couche forêt (REF-18)')
    ap.add_argument('--phase', default='all', choices=['all', 'boisement', 'formations'])
    args = ap.parse_args()

    communes = []
    with open(f"{REPO}/scripts/data/communes_electorat.csv", encoding="utf-8") as f:
        communes = list(csv.DictReader(f))
    insee_list = [r["insee"] for r in communes]
    insee_set = set(insee_list)

    global shapes
    shapes, boxes = {}, {}
    with open(GEOJSON, encoding="utf-8") as f:
        gj = json.load(f)
    for ft in gj["features"]:
        c = ft["properties"].get("insee")
        if c in insee_set:
            g = shape(ft["geometry"])
            shapes[c] = g
            boxes[c] = g.bounds
    print(f"{len(boxes)} communes", flush=True)

    bois = phase_boisement() if args.phase in ('all', 'boisement') else {}
    form = phase_formations(insee_list, boxes) if args.phase in ('all', 'formations') else {}
    if bois:
        surfaces = surfaces_manquantes(insee_list, bois)
    else:
        surfaces = {}

    out = f"{REPO}/scripts/data/communes_forets.csv"
    with open(out, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["insee", "foret_ha", "foret_pct", "foret_feuillus",
                    "foret_coniferes", "foret_mixtes", "foret_sans_couvert",
                    "foret_an", "foret_ess1", "foret_ess1_pct",
                    "foret_ess2", "foret_ess2_pct", "foret_ess3", "foret_ess3_pct"])
        for r in communes:
            c = r["insee"]
            b = bois.get(c, {})
            fo = form.get(c, {"ha": None, "ess": []}) if form else {"ha": None, "ess": []}
            ess = fo.get("ess") or []
            while len(ess) < 3:
                ess.append(["", ""])
            ha, pct, an = b.get("surface_foret", ""), b.get("taux_boisement", ""), b.get("annee_pva", "")
            if not b and fo.get("ha") and surfaces.get(c):
                ha, pct, an = fo["ha"], round(100 * fo["ha"] / surfaces[c]), ""
            w.writerow([c, ha, pct,
                        b.get("feuillus", ""),
                        b.get("coniferes", ""),
                        b.get("mixtes", ""),
                        b.get("sans_couvert", ""),
                        an,
                        ess[0][0], ess[0][1], ess[1][0], ess[1][1], ess[2][0], ess[2][1]])
    print("Écrit:", out)


if __name__ == "__main__":
    main()
