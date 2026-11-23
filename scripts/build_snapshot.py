#!/usr/bin/env python3
"""Génère apps/web/public/data/communes.geojson (snapshot statique de la carte).

Entrées :
  - scripts/data/communes_electorat.csv (socle électoral municipales 2026, communes >= 1000 hab.)
  - France GeoJSON (gregoiredavid/france-geojson, master) : contours communes simplifiés

Optionnel (échec toléré) :
  - grille de densité INSEE -> segment urbain/périurbain/rural

Usage :
  python3 scripts/build_snapshot.py
"""
import csv
import json
import os
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, 'scripts', '.cache')
OUT = os.path.join(ROOT, 'apps', 'web', 'public', 'data', 'communes.geojson')

GEO_URL = 'https://raw.githubusercontent.com/gregoiredavid/france-geojson/master/communes-avec-outre-mer.geojson'
DENSITE_URL = 'https://www.insee.fr/fr/statistiques/fichier/2114596/table-passages-2024-grille-densite.csv'

SEG_MAP = {
    '1': 'urbain', '2': 'urbain', '3': 'périurbain',
    '4': 'rural', '5': 'rural', '6': 'rural', '7': 'rural',
}


def download(url, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if os.path.exists(dst):
        return dst
    print('téléchargement :', url)
    req = urllib.request.Request(url, headers={'User-Agent': 'mapping-home-prospects/1.0'})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=120) as r, open(dst, 'wb') as f:
                while True:
                    chunk = r.read(1 << 20)
                    if not chunk:
                        break
                    f.write(chunk)
            return dst
        except Exception as e:
            if attempt == 2:
                raise
            import time
            time.sleep(2 * (attempt + 1))


def load_electorat():
    rows = {}
    with open(os.path.join(ROOT, 'scripts', 'data', 'communes_electorat.csv'), encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f):
            r['score_elect'] = float(r['score_elect']) if r['score_elect'] else None
            r['voix'] = int(r['voix']) if r['voix'] else None
            r['sieges'] = int(r['sieges']) if r['sieges'] else None
            rows[r['insee']] = r
    return rows


def load_densite():
    try:
        path = download(DENSITE_URL, os.path.join(CACHE, 'densite_insee.csv'))
    except Exception as e:
        print('grille de densité indisponible, segments ignorés :', e)
        return {}
    seg = {}
    try:
        with open(path, encoding='utf-8-sig', newline='') as f:
            rd = csv.reader(f, delimiter=',')
            hdr = next(rd)
            try:
                ic = hdr.index('CODGEO')
                il = hdr.index('CLASSEMENT_COMMUNE_DENS')
            except ValueError:
                return {}
            for row in rd:
                seg[row[ic].zfill(5)] = SEG_MAP.get(row[il], 'autre')
    except Exception as e:
        print('lecture grille densité impossible :', e)
    return seg


def simplify_geometry(geom, tolerance=0.002):
    try:
        from shapely.geometry import shape, mapping
    except ImportError:
        return geom
    try:
        g = shape(geom)
        if geom.get('type') in ('MultiPolygon', 'Polygon'):
            gg = g.simplify(tolerance, preserve_topology=True)
            if not gg.is_empty:
                g = gg
        return round_coords(json.loads(json.dumps(mapping(g))))
    except Exception:
        return geom


def round_coords(o, nd=5):
    if isinstance(o, (int, float)):
        return round(o, nd) if isinstance(o, float) else o
    if isinstance(o, list):
        return [round_coords(x, nd) for x in o]
    return o


def main():
    electorat = load_electorat()
    densite = load_densite()
    print('communes électoral :', len(electorat), '| segments :', len(densite))

    geo_path = download(GEO_URL, os.path.join(CACHE, 'communes-avec-outre-mer.geojson'))
    print('chargement géométries...')
    with open(geo_path, encoding='utf-8') as f:
        geo = json.load(f)

    feats = []
    seen = set()
    for f in geo['features']:
        code = (f.get('properties') or {}).get('code', '')
        if not code or code in seen:
            continue
        seen.add(code)
        e = electorat.get(code)
        props = {
            'insee': code,
            'nom': e['commune'] if e else (f['properties'].get('nom') or code),
            'dep': e['dep'] if e else '',
            'deplab': e['deplab'] if e else '',
            'tour': e['tour'] if e else '',
            'nuance': e['nuance'] if e else '',
            'orientation': e['orientation'] if e else '',
            'score_elect': e['score_elect'] if e else None,
            'liste': e['liste'] if e else '',
            'head': e['head'] if e else '',
            'voix': e['voix'] if e else None,
            'pexpr': e['pexpr'] if e else '',
            'sieges': e['sieges'] if e else None,
            'wiki': e['wiki'] if e else '',
            'segment': densite.get(code, ''),
        }
        f['properties'] = props
        f['geometry'] = simplify_geometry(f.get('geometry'))
        feats.append(f)
    print('communes géométries :', len(feats), '| avec électoral :', sum(1 for f in feats if f['properties']['score_elect'] is not None))

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump({'type': 'FeatureCollection', 'features': feats}, f, ensure_ascii=False, separators=(',', ':'))
    print('écrit :', OUT, '(', round(os.path.getsize(OUT) / 1e6, 1), 'Mo )')


if __name__ == '__main__':
    sys.exit(main())
