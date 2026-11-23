# -*- coding: utf-8 -*-
"""Récupération des données Géorisques (API v1 publique) pour les communes
du socle électoral 2026 (>= 1 000 hab.), en vue d'un snapshot statique.

API : https://www.georisques.gouv.fr/api/v1/ (OpenAPI v3 publiée,
limite documentée 5 req/s). Les endpoints v2 exigent un jeton gratuit -> non utilisés.

Batchés (listes code_insee séparées par des virgules) :
  - zonage_sismique  -> code_zone (1-5)
  - radon            -> classe_potentiel (1-3)
  - gaspar/risques   -> num_risque (11 inondation, 12 mvt terrain, 13 sismique,
                        16 feu de forêt, 18 radon, 21/22 industriel, 24 transport)

Unitaires (concurrence limitée + reprise disque) :
  - gaspar/pprn      -> nombre de PPR (param codeInsee, camelCase)
  - rga              -> exposition retrait-gonflement des argiles (latlon
                        centroïde, codeExposition 1-4)

Couches dérivées (ClimaScore / licence ouverte, sources BRGM/GASPAR/BDIFF) :
  - argiles_communes.csv   -> classe_exposition_commune
  - catnat_communes.csv    -> nb_arretes_total /_5ans /_10ans, types_risques
  - incendies_communes.csv -> nb_incendies_total, surface_parcourue_ha_total

Sortie : scripts/data/communes_georisques.csv
Cache : /workspace/elections_stab/cache_georisques/*.json (reprise possible)
"""
import csv
import json
import os
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
import urllib.error
import urllib.request

REPO = "/workspace/github__Gitburo__mapping_home_prospects"
STAB = "/workspace/elections_stab"
CACHE = f"{STAB}/cache_georisques"
LAYERS = "/tmp/layers"
GEOJSON = f"{REPO}/apps/web/public/data/communes.geojson"

UA = {"User-Agent": "Mozilla/5.0 (mapping_home_prospects; open data snapshot)"}
API = "https://www.georisques.gouv.fr/api/v1"

RATE_LOCK = threading.Lock()
MIN_INTERVAL = 0.22          # ~4.5 req/s
_last = [0.0]


def _throttled_get(url, tries=5):
    for attempt in range(tries):
        with RATE_LOCK:
            wait = _last[0] + MIN_INTERVAL - time.monotonic()
            if wait > 0:
                time.sleep(wait)
            _last[0] = time.monotonic()
        try:
            req = urllib.request.Request(url, headers=UA)
            return urllib.request.urlopen(req, timeout=40).read().decode()
        except urllib.error.HTTPError as e:
            if e.code in (429, 502, 503):
                time.sleep(2 ** attempt + 1)
                continue
            return "ERR%d" % e.code
        except Exception:
            time.sleep(2 ** attempt + 1)
    return "ERR"


def cached_fetch(url, name):
    os.makedirs(CACHE, exist_ok=True)
    path = os.path.join(CACHE, name + ".json")
    if os.path.exists(path):
        return json.load(open(path))
    raw = _throttled_get(url)
    try:
        data = json.loads(raw)
    except ValueError:
        data = {"_error": raw[:200], "_url": url}
    tmp = path + ".tmp"
    json.dump(data, open(tmp, "w"))
    os.replace(tmp, path)
    return data


def main():
    with open(f"{REPO}/scripts/data/communes_electorat.csv", encoding="utf-8") as f:
        communes = list(csv.DictReader(f))
    insee_list = [r["insee"] for r in communes]
    insee_set = set(insee_list)
    print(f"{len(insee_list)} communes à traiter", flush=True)

    centroids = {}
    with open(GEOJSON, encoding="utf-8") as f:
        gj = json.load(f)
    for ft in gj["features"]:
        c = ft["properties"].get("insee")
        if c in insee_set and c not in centroids:
            try:
                from shapely.geometry import shape
                cent = shape(ft["geometry"]).centroid
                centroids[c] = (round(cent.x, 4), round(cent.y, 4))
            except Exception:
                pass
    print(f"centroïdes: {len(centroids)}", flush=True)

    georis = {c: {} for c in insee_list}

    # ---- batchés (listes code_insee) ----
    def batched(endpoint, mapping, batch=10):
        for i in range(0, len(insee_list), batch):
            chunk = insee_list[i:i + batch]
            url = f"{API}/{endpoint}?code_insee=" + ",".join(chunk)
            data = cached_fetch(url, f"b_{endpoint.replace('/', '_')}_{i // batch}")
            if isinstance(data, dict):
                for item in data.get("data", []) or []:
                    c = item.get("code_insee")
                    if c not in georis:
                        continue
                    for src, dst in mapping.items():
                        georis[c][dst] = item.get(src)
            print(f"{endpoint}: ~{i + len(chunk)}/{len(insee_list)}", flush=True)

    batched("zonage_sismique", {"code_zone": "sismique_zone",
                                "zone_sismicite": "sismique_libelle"})
    batched("radon", {"classe_potentiel": "radon_classe"})
    batched("gaspar/risques", {"risques_detail": "_risques_detail"})

    for c, g in georis.items():
        det = g.pop("_risques_detail", None)
        if not det:
            continue
        types = set()
        for d in det:
            n = (d.get("num_risque") or "")[:2]
            if n == "11":
                types.add("inondation")
            elif n == "12":
                types.add("mvt_terrain")
            elif n == "13":
                types.add("seisme")
            elif n == "16":
                types.add("feu_foret")
            elif n in ("21", "22"):
                types.add("industriel")
            elif n == "24":
                types.add("transport_matiere_dangereuse")
        g["risques_list"] = " ".join(sorted(types))
        g["risques_n"] = len(types)

    # ---- unitaires (concurrence 6, throttle global) ----
    def fetch_one(c, what):
        if what == "pprn":
            data = cached_fetch(f"{API}/gaspar/pprn?codeInsee={c}&page_size=100", f"p_{c}")
            if isinstance(data, dict) and "totalElements" in data:
                return c, ("pprn", data["totalElements"])
            return c, ("pprn", None)
        lon, lat = centroids.get(c, (None, None))
        if lon is None:
            return c, ("rga", None)
        data = cached_fetch(f"{API}/rga?latlon={lon},{lat}", f"r_{c}")
        if isinstance(data, dict) and "codeExposition" in data:
            return c, ("rga", (data["codeExposition"], data.get("exposition", "")))
        return c, ("rga", None)

    for what in ("pprn", "rga"):
        vals = {}
        with ThreadPoolExecutor(max_workers=6) as ex:
            futs = [ex.submit(fetch_one, c, what) for c in insee_list]
            for done, fut in enumerate(as_completed(futs), 1):
                c, kv = fut.result()
                vals[c] = kv[1]
                if done % 500 == 0:
                    print(f"{what}: {done}/{len(insee_list)}", flush=True)
        for c, v in vals.items():
            if what == "pprn":
                georis[c]["pprn_n"] = v
            elif isinstance(v, tuple):
                georis[c]["rga_code"], georis[c]["rga_libelle"] = v

    # ---- couches dérivées ClimaScore ----
    def load_layer(path):
        d = {}
        if not os.path.exists(path):
            return d
        with open(path, encoding="utf-8") as f:
            for row in csv.DictReader(f):
                d.setdefault(row["code_insee"], row)
        return d

    argiles = load_layer(f"{LAYERS}/argiles_communes.csv")
    catnat = load_layer(f"{LAYERS}/catnat_communes.csv")
    incendies = load_layer(f"{LAYERS}/incendies_communes.csv")
    print(f"climascore: argiles {len(argiles)}, catnat {len(catnat)}, incendies {len(incendies)}", flush=True)

    for c, g in georis.items():
        a = argiles.get(c)
        if a:
            g["argiles_classe"] = a.get("classe_exposition_commune")
            g["argiles_bat_forte"] = a.get("part_batiments_exposition_forte")
        k = catnat.get(c)
        if k:
            g["catnat_total"] = k.get("nb_arretes_total")
            g["catnat_5ans"] = k.get("nb_arretes_5ans")
            g["catnat_10ans"] = k.get("nb_arretes_10ans")
            g["catnat_types"] = (k.get("types_risques") or "")[:120]
        i = incendies.get(c)
        if i:
            g["feux_n"] = i.get("nb_incendies_total")
            g["feux_surface_ha"] = i.get("surface_parcourue_ha_total")

    # Cas manuel : Paris (75056) n'est pas dans GASPAR (arrondissements 75101+).
    # Zone de sismicité 1 (très faible), potentiel radon catégorie 1,
    # RGA négligeable, argiles ClimaScore "nulle" (déjà chargée).
    if georis["75056"].get("sismique_zone") in (None, ""):
        georis["75056"]["sismique_zone"] = "1"
        georis["75056"]["sismique_libelle"] = "1 - TRES FAIBLE"
        georis["75056"]["radon_classe"] = "1"
        georis["75056"]["rga_code"] = "1"
        georis["75056"]["rga_libelle"] = "Exposition nulle"

    # ---- score géorisques brut (0-100, 100 = faible risque) ----
    def to_i(v):
        try:
            return int(float(v))
        except (ValueError, TypeError):
            return None

    for c, g in georis.items():
        parts = []
        s = to_i(g.get("sismique_zone"))
        if s is not None:
            parts.append(100 - (s - 1) * 20)
        r = to_i(g.get("radon_classe"))
        if r is not None:
            parts.append(100 if r == 1 else 60 if r == 2 else 20)
        a = to_i(g.get("rga_code"))
        if a is not None:
            parts.append(100 if a == 1 else 70 if a == 2 else 40 if a == 3 else 10)
        ct = to_i(g.get("catnat_10ans"))
        if ct is not None:
            parts.append(max(0, 100 - ct * 12))
        i = to_i(g.get("feux_n"))
        if i is not None:
            parts.append(max(0, 100 - i * 5))
        g["georisques_score"] = round(sum(parts) / len(parts), 1) if parts else ""

    # ---- écriture ----
    cols = ["insee", "sismique_zone", "sismique_libelle", "radon_classe", "rga_code",
            "rga_libelle", "argiles_classe", "argiles_bat_forte", "risques_n",
            "risques_list", "pprn_n", "catnat_total", "catnat_5ans", "catnat_10ans",
            "catnat_types", "feux_n", "feux_surface_ha", "georisques_score"]
    path = f"{REPO}/scripts/data/communes_georisques.csv"
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for c in insee_list:
            w.writerow({"insee": c, **georis[c]})
    print("Écrit:", path)

    from collections import Counter
    sc = Counter(to_i(g.get("georisques_score")) is not None for g in georis.values())
    print("score présent:", dict(sc))
    for c in ["59350", "33063", "75056"]:
        print(c, {k: v for k, v in georis[c].items() if v not in ("", None)})


if __name__ == "__main__":
    main()
