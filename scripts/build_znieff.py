# -*- coding: utf-8 -*-
"""Couche végétation/biodiversité : présence de ZNIEFF de type 1 par commune.

Source : service WFS GeoPF (IGN) couche patrinat_znieff1:znieff1 (INPN/MNHN,
17 206 sites ZNIEFF de type 1 métropole). Le téléchargement du shapefile INPN
est bloqué (403) ; on interroge le WFS avec un filtre bbox par commune et
COUNT=1 : nombreMatched > 0 => au moins une ZNIEFF-1 intersecte la boîte
englobante de la commune (approximation, géométrie simplifiée du snapshot).

Sortie : scripts/data/communes_znieff.csv (insee, znieff_n, znieff_presence)
Cache : /workspace/elections_stab/cache_znieff/*.json
Attention : les réponses WFS incluent la géométrie du site ; on estime la
taille du cache à ~1 Go -> on n'écrit pas les géométries, on ne conserve que
le compte (requête limitée à COUNT=1).
"""
import csv
import json
import os
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
import urllib.request

REPO = "/workspace/github__Gitburo__mapping_home_prospects"
STAB = "/workspace/elections_stab"
CACHE = f"{STAB}/cache_znieff"
GEOJSON = f"{REPO}/apps/web/public/data/communes.geojson"
WFS = "https://data.geopf.fr/wfs/ows"

UA = {"User-Agent": "Mozilla/5.0 (mapping_home_prospects; open data snapshot)"}
LOCK = threading.Lock()
MIN_INTERVAL = 0.26
_last = [0.0]


def wfs_count(minx, miny, maxx, maxy, tries=4):
    url = (f"{WFS}?SERVICE=WFS&VERSION=2.0.0&REQUEST=GetFeature"
           f"&TYPENAMES=patrinat_znieff1:znieff1&COUNT=1"
           f"&OUTPUTFORMAT=application/json"
           f"&SRSNAME=urn:ogc:def:crs:EPSG::4326"
           f"&BBOX={miny:.5f},{minx:.5f},{maxy:.5f},{maxx:.5f},urn:ogc:def:crs:EPSG::4326")
    for attempt in range(tries):
        with LOCK:
            wait = _last[0] + MIN_INTERVAL - time.monotonic()
            if wait > 0:
                time.sleep(wait)
            _last[0] = time.monotonic()
        try:
            req = urllib.request.Request(url, headers=UA)
            raw = urllib.request.urlopen(req, timeout=60).read()
            j = json.loads(raw)
            v = j.get("numberMatched") or j.get("totalFeatures")
            return int(v) if v is not None else 0
        except Exception:
            time.sleep(2 ** attempt + 1)
    return -1


def main():
    communes = []
    with open(f"{REPO}/scripts/data/communes_electorat.csv", encoding="utf-8") as f:
        communes = list(csv.DictReader(f))
    insee_list = [r["insee"] for r in communes]
    insee_set = set(insee_list)
    boxes = {}
    with open(GEOJSON, encoding="utf-8") as f:
        gj = json.load(f)
    for ft in gj["features"]:
        c = ft["properties"].get("insee")
        if c in insee_set:
            try:
                from shapely.geometry import shape
                boxes[c] = shape(ft["geometry"]).bounds
            except Exception:
                pass
    print(f"{len(boxes)} bbox de communes", flush=True)

    os.makedirs(CACHE, exist_ok=True)
    results = {}
    def work(c):
        path = os.path.join(CACHE, f"z_{c}.json")
        if os.path.exists(path):
            with open(path) as f:
                return c, json.load(f)["n"]
        b = boxes[c]
        n = wfs_count(b[0], b[1], b[2], b[3])
        tmp = path + ".tmp"
        json.dump({"n": n}, open(tmp, "w"))
        os.replace(tmp, path)
        return c, n

    with ThreadPoolExecutor(max_workers=4) as ex:
        futs = [ex.submit(work, c) for c in insee_list if c in boxes]
        for done, fut in enumerate(as_completed(futs), 1):
            c, n = fut.result()
            results[c] = n
            if done % 250 == 0:
                print(f"znieff: {done}/{len(futs)}", flush=True)

    out = f"{REPO}/scripts/data/communes_znieff.csv"
    with open(out, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["insee", "znieff_n", "znieff_presence"])
        for r in communes:
            c = r["insee"]
            n = results.get(c, "")
            if n == "":
                pres = ""
            elif n < 0:
                pres = "ERR"
            else:
                pres = "1" if n > 0 else "0"
            w.writerow([c, n, pres])
    print("Écrit:", out)


if __name__ == "__main__":
    main()
