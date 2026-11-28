# -*- coding: utf-8 -*-
"""Couche population : populations légales + centre administratif par commune.

Source : API geo.api.gouv.fr (diffusion INSEE, populations légales du
recensement millésimées + centre de la commune). Une seule requête couvre
toutes les communes ; la réponse est mise en cache.

Sortie : scripts/data/communes_population.csv (insee, population, lat, lon)

Usage :
  python3 scripts/build_population.py
"""
import csv
import json
import os
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, 'scripts', '.cache')
URL = 'https://geo.api.gouv.fr/communes?fields=nom,code,population,centre&format=json'
DST = os.path.join(CACHE, 'communes_geoapi.json')
UA = {'User-Agent': 'mapping-home-prospects/1.0 (open data snapshot)'}


def main():
    os.makedirs(CACHE, exist_ok=True)
    if not os.path.exists(DST):
        print('téléchargement :', URL, flush=True)
        req = urllib.request.Request(URL, headers=UA)
        for attempt in range(3):
            try:
                with urllib.request.urlopen(req, timeout=180) as r:
                    data = json.loads(r.read())
                with open(DST, 'w', encoding='utf-8') as f:
                    json.dump(data, f, ensure_ascii=False, separators=(',', ':'))
                break
            except Exception:
                if attempt == 2:
                    raise
                import time
                time.sleep(2 * (attempt + 1))
    else:
        with open(DST, encoding='utf-8') as f:
            data = json.load(f)

    with open(os.path.join(ROOT, 'scripts', 'data', 'communes_electorat.csv'), encoding='utf-8', newline='') as f:
        insee_list = [r['insee'] for r in csv.DictReader(f)]
    wanted = set(insee_list)
    by_code = {c['code']: c for c in data}

    out = os.path.join(ROOT, 'scripts', 'data', 'communes_population.csv')
    rows = []
    for i in insee_list:
        c = by_code.get(i)
        pop = c.get('population') if c else None
        centre = c.get('centre') if c else None
        rows.append([
            i,
            pop if pop is not None else '',
            round(centre['coordinates'][1], 5) if centre else '',
            round(centre['coordinates'][0], 5) if centre else '',
        ])
    with open(out, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['insee', 'population', 'lat', 'lon'])
        w.writerows(rows)
    print('écrit :', out, '(', len(rows), 'communes, ',
          sum(1 for r in rows if not r[1]), 'sans population )', flush=True)
    return 0


if __name__ == '__main__':
    sys.exit(main())
