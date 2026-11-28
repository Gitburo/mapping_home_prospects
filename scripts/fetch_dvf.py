# -*- coding: utf-8 -*-
"""Couche marché immobilier : prix médian au m² par commune (DVF, DGFiP).

Source : exports statiques geo-dvf (data.gouv.fr,
https://files.data.gouv.fr/geo-dvf/latest/csv/ANNEE/full.csv.gz, Licence
Ouverte). Volontairement, AUCUNE médiane n'est lissée sur l'ensemble de la
période : les prix fluctuent trop pour qu'un médian pluriannuel soit fiable.
Par millésime annuel, on calcule le médian prix/m² des ventes (nature « Vente »)
de maisons et d'appartements (surface réelle bâtie >= 9 m², valeur foncière
> 1 000 €). Un millésime n'est « exploitable » qu'à partir de 5 ventes.

Livrés par commune :
  - prix médian au m² du dernier millésime exploitable (référence « prix actuel »),
    décliné maisons / appartements ;
  - indicateur d'évolution : taux de croissance annuel moyen (TCAM, en %)
    entre le premier et le dernier millésime exploitables de la fenêtre
    (2021-2025 par défaut), pour la fiche commune.

Les codes arrondissements (Paris 751xx, Lyon 6938x, Marseille 132xx) sont
rattachés à la commune mère (75056, 69123, 13055).

Sortie : scripts/data/communes_dvf.csv
  (insee, dvf_n, dvf_an, dvf_pm2, dvf_pm2_maison, dvf_pm2_appt,
   dvf_an_deb, dvf_pm2_deb, dvf_evol, dvf_periode)

Usage :
  python3 scripts/fetch_dvf.py [--annees 2021,2022,2023,2024,2025]

Cache : scripts/.cache/geo-dvf-ANNEE.csv.gz
"""
import argparse
import csv
import gzip
import os
import statistics
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, 'scripts', '.cache')
BASE = 'https://files.data.gouv.fr/geo-dvf/latest/csv/{annee}/full.csv.gz'
UA = {'User-Agent': 'mapping-home-prospects/1.0 (open data snapshot)'}

MIN_VENTES = 5  # ventes/an minimum pour qu'un millésime soit exploitable

# Arrondissements -> commune mère (PLM)
PLM = {
    '75': '75056', '693': '69123', '132': '13055',
}


def insee_mere(code):
    if not code or len(code) != 5:
        return code
    if code.startswith('751'):
        return PLM['75']
    if code.startswith('6938'):
        return PLM['693']
    if code.startswith('132'):
        return PLM['132']
    return code


def download(annee):
    dst = os.path.join(CACHE, f'geo-dvf-{annee}.csv.gz')
    os.makedirs(CACHE, exist_ok=True)
    if os.path.exists(dst):
        return dst
    url = BASE.format(annee=annee)
    print('téléchargement :', url, flush=True)
    req = urllib.request.Request(url, headers=UA)
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=600) as r, open(dst, 'wb') as f:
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
            time.sleep(5 * (attempt + 1))


def main():
    ap = argparse.ArgumentParser(description='Couche DVF : prix médian annuel + évolution')
    ap.add_argument('--annees', default='2021,2022,2023,2024,2025')
    args = ap.parse_args()
    annees = [a.strip() for a in args.annees.split(',') if a.strip()]

    with open(os.path.join(ROOT, 'scripts', 'data', 'communes_electorat.csv'), encoding='utf-8', newline='') as f:
        insee_list = [r['insee'] for r in csv.DictReader(f)]
    wanted = set(insee_list)

    # {insee: {annee: {'all': [], 'maison': [], 'appt': []}}}
    par_annee = {}
    total_rows = 0
    for annee in annees:
        path = download(annee)
        print('agrégation', annee, '...', flush=True)
        with gzip.open(path, 'rt', encoding='utf-8', newline='') as f:
            rd = csv.DictReader(f)
            for r in rd:
                if r.get('nature_mutation') != 'Vente':
                    continue
                code = r.get('code_commune', '')
                commune = insee_mere(code)
                if commune not in wanted:
                    continue
                try:
                    val = float(r['valeur_fonciere'])
                    surf = float(r['surface_reelle_bati'] or 0)
                except (ValueError, TypeError):
                    continue
                if val <= 1000 or surf < 9:
                    continue
                t = r.get('type_local', '')
                if t not in ('Maison', 'Appartement'):
                    continue
                d = par_annee.setdefault(commune, {}).setdefault(
                    annee, {'all': [], 'maison': [], 'appt': []})
                d['all'].append(val / surf)
                d['maison' if t == 'Maison' else 'appt'].append(val / surf)
                total_rows += 1
        print('  ventes retenues (cumul) :', total_rows, flush=True)

    def med(lst):
        return round(statistics.median(lst)) if lst else ''

    out = os.path.join(ROOT, 'scripts', 'data', 'communes_dvf.csv')
    rows = []
    n_evol = 0
    for i in insee_list:
        par_an = par_annee.get(i, {})
        exploitables = sorted(a for a, d in par_an.items() if len(d['all']) >= MIN_VENTES)
        n_total = sum(len(d['all']) for d in par_an.values())
        if not exploitables:
            rows.append([i, n_total or '', '', '', '', '', '', '', '', f'{annees[0]}-{annees[-1]}'])
            continue
        fin, deb = exploitables[-1], exploitables[0]
        d_fin = par_an[fin]
        if len(exploitables) >= 2:
            d_deb = par_an[deb]
            p_deb = statistics.median(d_deb['all'])
            p_fin = statistics.median(d_fin['all'])
            if p_deb > 0 and fin > deb:
                evol = round(100 * ((p_fin / p_deb) ** (1 / (int(fin) - int(deb))) - 1), 1)
                n_evol += 1
            else:
                evol = ''
        else:
            p_deb = evol = ''
        rows.append([
            i, n_total, fin, med(d_fin['all']), med(d_fin['maison']), med(d_fin['appt']),
            deb, med(par_an[deb]['all']) if len(exploitables) >= 2 else '', evol,
            f'{annees[0]}-{annees[-1]}',
        ])
    with open(out, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['insee', 'dvf_n', 'dvf_an', 'dvf_pm2', 'dvf_pm2_maison', 'dvf_pm2_appt',
                    'dvf_an_deb', 'dvf_pm2_deb', 'dvf_evol', 'dvf_periode'])
        w.writerows(rows)
    print('écrit :', out, '(', len(rows), 'communes,',
          sum(1 for r in rows if r[3] != ''), 'avec prix,',
          n_evol, 'avec évolution )', flush=True)
    return 0


if __name__ == '__main__':
    sys.exit(main())
