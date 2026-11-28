# -*- coding: utf-8 -*-
"""Couche accès train : graphe ferroviaire national + gare de proximité par commune.

Source : GTFS SNCF « Réseau SNCF TGV, Intercités et TER » publié sur
transport.data.gouv.fr (https://eu.ftp.opendatasoft.com/sncf/plandata/
Export_OpenData_SNCF_GTFS_NewTripId.zip, licence ODbL). Seules les circulations
ferroviaires (route_type=2) sont retenues : les cars TER (route_type=3) sont
exclus. Les quais d'une même gare sont agrégés via parent_station. Le temps de
parcours entre deux gares est le plus court chemin (Dijkstra) sur les arêtes
embarquement -> débarquement des trains actifs à la date de service choisie
(vendredi par défaut) : temps embarqué, hors attente/correspondance.

Sorties :
  - apps/web/public/data/reseau_train.json : graphe (stations, arêtes, gares
    parisiennes) -> calcul d'isochrones et de temps de trajet côté client
    (app statique Vercel), origine quelconque ;
  - scripts/data/communes_train.csv : gare de proximité de chaque commune du
    socle électoral, temps de train depuis Paris (précalcul) et accès à la
    gare (km à vol d'oiseau).

Usage :
  python3 scripts/build_train.py [--date AAAAMMJJ]

Cache : scripts/.cache/sncf_gtfs_voyages.zip, scripts/.cache/centres_communes.json
"""
import argparse
import csv
import math
import datetime as dt
import heapq
import json
import os
import sys
import urllib.request
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, 'scripts', '.cache')
GTFS_URL = 'https://eu.ftp.opendatasoft.com/sncf/plandata/Export_OpenData_SNCF_GTFS_NewTripId.zip'
GTFS_DST = os.path.join(CACHE, 'sncf_gtfs_voyages.zip')
CENTRES_DST = os.path.join(CACHE, 'centres_communes.json')
CENTRES_URL = 'https://geo.api.gouv.fr/communes?fields=nom,code,centre&format=json'
UA = {'User-Agent': 'mapping-home-prospects/1.0 (open data snapshot)'}


def download(url, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if os.path.exists(dst):
        return dst
    print('téléchargement :', url, flush=True)
    req = urllib.request.Request(url, headers=UA)
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=180) as r, open(dst, 'wb') as f:
                while True:
                    chunk = r.read(1 << 20)
                    if not chunk:
                        break
                    f.write(chunk)
            return dst
        except Exception:
            if attempt == 2:
                raise
            import time
            time.sleep(2 * (attempt + 1))


def default_service_date(zf):
    with zf.open('feed_info.txt') as f:
        row = next(csv.DictReader((l.decode('utf-8-sig') for l in f)))
    start = dt.datetime.strptime(row['feed_start_date'], '%Y%m%d').date()
    end = dt.datetime.strptime(row['feed_end_date'], '%Y%m%d').date()
    d = dt.date.today()
    if d < start:
        d = start
    if d > end:
        d = end
    d += dt.timedelta((4 - d.weekday()) % 7)  # vendredi suivant
    return min(d, end)


def build_graph(zf, date_str):
    active = set()
    with zf.open('calendar_dates.txt') as f:
        for r in csv.DictReader((l.decode('utf-8-sig') for l in f)):
            if r['date'] == date_str:
                if r['exception_type'] == '1':
                    active.add(r['service_id'])
                elif r['exception_type'] == '2':
                    active.discard(r['service_id'])
    print('services actifs :', len(active), 'à la date', date_str, flush=True)

    route_type = {}
    with zf.open('routes.txt') as f:
        for r in csv.DictReader((l.decode('utf-8-sig') for l in f)):
            route_type[r['route_id']] = r['route_type']

    trips = set()
    with zf.open('trips.txt') as f:
        for r in csv.DictReader((l.decode('utf-8-sig') for l in f)):
            if r['service_id'] in active and route_type.get(r['route_id']) == '2':
                trips.add(r['trip_id'])
    print('trains actifs :', len(trips), flush=True)

    stops = {}
    stop2parent = {}
    parents = {}
    with zf.open('stops.txt') as f:
        for r in csv.DictReader((l.decode('utf-8-sig') for l in f)):
            try:
                stops[r['stop_id']] = (r['stop_name'], float(r['stop_lat']), float(r['stop_lon']))
                stop2parent[r['stop_id']] = r.get('parent_station') or r['stop_id']
                if r.get('location_type') == '1':
                    parents[r['stop_id']] = [r['stop_name'], float(r['stop_lat']), float(r['stop_lon'])]
            except (ValueError, KeyError):
                continue

    def sec(t):
        h, m, s = t.split(':')
        return int(h) * 3600 + int(m) * 60 + int(s)

    edges = {}
    cur = []

    def flush():
        prev = None
        for sid, dep, arr in cur:
            if prev:
                w = arr - dep_prev
                for key in ((prev, sid), (sid, prev)):
                    if w > 0 and (key not in edges or w < edges[key]):
                        edges[key] = w
            prev = sid
            dep_prev = dep
        cur.clear()

    with zf.open('stop_times.txt') as f:
        rd = csv.DictReader((l.decode('utf-8-sig') for l in f))
        cur_trip = None
        for r in rd:
            if r['trip_id'] not in trips:
                continue
            if r['trip_id'] != cur_trip:
                flush()
                cur_trip = r['trip_id']
            cur.append((r['stop_id'], sec(r['departure_time']), sec(r['arrival_time'])))
    flush()

    # Arêtes remontées au niveau des gares (parent_station) : une gare
    # multi-quais doit rester traversable, quel que soit le quai utilisé.
    pedges = {}
    for (a, b), w in edges.items():
        pa, pb = stop2parent[a], stop2parent[b]
        if pa == pb:
            continue
        for key in ((pa, pb), (pb, pa)):
            if key not in pedges or w < pedges[key]:
                pedges[key] = w
    edges = pedges
    print('arêtes du graphe :', len(edges), flush=True)

    stations = {}
    for sid, (name, lat, lon) in stops.items():
        p = stop2parent[sid]
        stations.setdefault(p, [name, lat, lon])
    stations.update(parents)

    paris = sorted({stop2parent[s] for s, (n, _, _) in stops.items() if n.startswith('Paris')})
    print('gares parisiennes :', len(paris), flush=True)
    return stations, edges, paris, stops, stop2parent


def dijkstra(edges, sources):
    adj = {}
    for (a, b), w in edges.items():
        adj.setdefault(a, []).append((b, w))
    dist = {}
    pq = [(0, s) for s in sources]
    heapq.heapify(pq)
    for s in sources:
        dist[s] = 0
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist.get(u, 1 << 60):
            continue
        for v, w in adj.get(u, []):
            nd = d + w
            if nd < dist.get(v, 1 << 60):
                dist[v] = nd
                heapq.heappush(pq, (nd, v))
    return dist


def load_centres():
    if os.path.exists(CENTRES_DST):
        with open(CENTRES_DST, encoding='utf-8') as f:
            return json.load(f)
    req = urllib.request.Request(CENTRES_URL, headers=UA)
    with urllib.request.urlopen(req, timeout=180) as r:
        comms = json.loads(r.read())
    centres = {
        c['code']: [round(c['centre']['coordinates'][1], 5), round(c['centre']['coordinates'][0], 5)]
        for c in comms if c.get('centre')
    }
    os.makedirs(CACHE, exist_ok=True)
    with open(CENTRES_DST, 'w', encoding='utf-8') as f:
        json.dump(centres, f, ensure_ascii=False, separators=(',', ':'))
    return centres


def great_circle_km(a, b):
    (la1, lo1), (la2, lo2) = a, b
    la1, lo1, la2, lo2 = map(math.radians, (la1, lo1, la2, lo2))
    x = math.sin((la2 - la1) / 2) ** 2 + \
        math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(x))


def main():
    ap = argparse.ArgumentParser(description='Couche accès train (GTFS SNCF national)')
    ap.add_argument('--date', help='date de service AAAAMMJJ (vendredi par défaut)')
    args = ap.parse_args()

    path = download(GTFS_URL, GTFS_DST)
    zf = zipfile.ZipFile(path)
    date_str = args.date or default_service_date(zf).strftime('%Y%m%d')

    stations, edges, paris, stops, stop2parent = build_graph(zf, date_str)

    dist = dijkstra(edges, [p for p in paris if p in stations])
    st_min = {s: round(d / 60) for s, d in dist.items()}
    print('gares atteintes :', len(st_min), flush=True)

    net = {
        'meta': {'date': date_str, 'source': GTFS_URL, 'note': 'temps embarqués (hors correspondance), trains route_type=2'},
        'stations': {p: stations[p] for p in st_min},
        'edges': [[a, b, w] for (a, b), w in sorted(edges.items())],
        'paris': [p for p in paris if p in stations],
    }
    out_net = os.path.join(ROOT, 'apps', 'web', 'public', 'data', 'reseau_train.json')
    os.makedirs(os.path.dirname(out_net), exist_ok=True)
    with open(out_net, 'w', encoding='utf-8') as f:
        json.dump(net, f, ensure_ascii=False, separators=(',', ':'))
    print('écrit :', out_net, '(', round(os.path.getsize(out_net) / 1e6, 2), 'Mo )', flush=True)

    centres = load_centres()
    out_csv = os.path.join(ROOT, 'scripts', 'data', 'communes_train.csv')
    rows = []
    with open(os.path.join(ROOT, 'scripts', 'data', 'communes_electorat.csv'), encoding='utf-8', newline='') as f:
        electorat = list(csv.DictReader(f))
    not_served = 0
    for e in electorat:
        c = centres.get(e['insee'])
        if e['insee'][:2] in ('97', '98') or not c:
            rows.append([e['insee'], e['commune'], '', '', '', ''])
            not_served += 1
            continue
        km, p = min(((great_circle_km(c, stations[s][1:3]), s) for s in st_min), key=lambda t: t[0])
        rows.append([e['insee'], e['commune'], p, stations[p][0], st_min[p], round(km, 1)])
    with open(out_csv, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['insee', 'commune', 'gare_id', 'gare', 'train_paris_min', 'access_km'])
        w.writerows(rows)
    print('écrit :', out_csv, '(', len(rows), 'communes, ', not_served, 'non desservies )', flush=True)
    return 0


if __name__ == '__main__':
    sys.exit(main())
