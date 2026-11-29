# -*- coding: utf-8 -*-
"""Captures d'écran de l'application carte (apps/web) : contrôle visuel des vues.

Construit (si besoin) et sert le build Vite en local, ouvre l'application dans
Chromium headless (Playwright), change de mode de couleurs, applique les filtres
(isochrone train, prix médian DVF, population), ouvre une fiche commune et
enregistre des PNG dans le dossier demandé.

Pré-requis (aucun droit root nécessaire) :
  pip install playwright
  python3 -m playwright install chromium

Sur un sandbox Debian sans bibliothèques système (LD_LIBRARY_PATH vide) :
extraire les paquets .deb manquants (libglib2.0-0t64, libnss3, libx11-6, …)
dans un répertoire local et lancer avec :
  LD_LIBRARY_PATH=<libs> FONTCONFIG_FILE=<fonts.conf> python3 scripts/snapshot_ui.py
Le script détecte l'échec de lancement et affiche cette aide.

Usage :
  python3 scripts/snapshot_ui.py [--out /tmp/snapshots] [--commune Ollainville]
      [--gare 'Paris Gare de Lyon Hall 1 - 2'] [--train-max 150]
      [--pm2-max 2500] [--modes orientation,score] [--no-build]

Sorties (dans --out) :
  01..0n-<mode>.png              un PNG par mode de couleurs de la carte
  train-isochrone.png            isochrone gare de départ + temps max
  reglettes-filtres.png          panneau réglettes (marché DVF, population, train)
  fiche-commune.png              fiche de la commune recherchée (vue entière)
  fiche-marche-dvf.png           section « Marché immobilier (DVF) » de la fiche

Le rendu Leaflet est en canvas (preferCanvas: true) : ne pas attendre des
éléments <path>, mais le compteur « N communes affichées » du bandeau.
"""
import argparse
import functools
import http.server
import os
import socket
import subprocess
import sys
import threading

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEB = os.path.join(ROOT, 'apps', 'web')

MODES = [
    ('Orientation municipale', 'orientation-municipale'),
    ('Score d\u2019ad\u00e9quation', 'score-adequation'),
    ('Stabilit\u00e9 du vote', 'stabilite-du-vote'),
    ('G\u00e9orisques', 'georisques'),
    ('Climat (T\u00b0 moy.)', 'climat-temperature'),
    ('Acc\u00e8s train', 'acces-train'),
]

SET_RANGE = """(el, v) => {
  const setter = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set
  setter.call(el, String(v))
  el.dispatchEvent(new Event('input', { bubbles: true }))
}"""


def build():
    print('build apps/web (bun run build) ...', flush=True)
    subprocess.run(['bun', 'run', 'build'], cwd=WEB, check=True)


def serve(dist, port):
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=dist)
    http.server.SimpleHTTPRequestHandler.log_message = lambda *a, **k: None
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', port), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def free_port():
    s = socket.socket()
    s.bind(('127.0.0.1', 0))
    port = s.getsockname()[1]
    s.close()
    return port


def main():
    ap = argparse.ArgumentParser(description='Captures PNG des vues de la carte')
    ap.add_argument('--dist', default=os.path.join(WEB, 'dist'))
    ap.add_argument('--out', default='/tmp/snapshots')
    ap.add_argument('--commune', default='Ollainville')
    ap.add_argument('--gare', default='Paris Gare de Lyon Hall 1 - 2')
    ap.add_argument('--train-max', type=int, default=150)
    ap.add_argument('--pm2-max', type=int, default=2500)
    ap.add_argument('--width', type=int, default=1680)
    ap.add_argument('--height', type=int, default=1000)
    ap.add_argument('--modes', default='tous',
                    help='liste de mots-clés parmi orientation,score,stabilite,'
                         'georisques,climat,train, ou « tous »')
    ap.add_argument('--no-build', action='store_true')
    args = ap.parse_args()

    if not args.no_build or not os.path.isdir(args.dist):
        build()
    if not os.path.isfile(os.path.join(args.dist, 'index.html')):
        print('build introuvable :', args.dist)
        return 1

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print('Playwright manquant : pip install playwright '
              '&& python3 -m playwright install chromium')
        return 1

    os.makedirs(args.out, exist_ok=True)
    if args.modes.strip().lower() == 'tous':
        selection = MODES
    else:
        clefs = {m[1].split('-')[0]: m for m in MODES}
        selection = [clefs[k] for k in args.modes.split(',') if k.strip() in clefs]

    port = free_port()
    srv = serve(args.dist, port)
    url = f'http://127.0.0.1:{port}/'
    try:
        with sync_playwright() as pw:
            try:
                browser = pw.chromium.launch()
            except Exception as e:
                print('échec de lancement de Chromium :', e)
                print('sans root, extraire les .deb manquants (libglib2.0-0t64, libnss3,')
                print('libx11-6, libgbm1, libasound2t64, ...) vers un dossier local puis :')
                print('  LD_LIBRARY_PATH=<dossier>/usr/lib/x86_64-linux-gnu '
                      'FONTCONFIG_FILE=<fonts.conf> python3 scripts/snapshot_ui.py')
                return 1
            page = browser.new_page(viewport={'width': args.width, 'height': args.height})
            page.goto(url, wait_until='domcontentloaded')
            page.wait_for_function(
                "() => { const el = document.querySelector('.nav-compteur');"
                " return el && /^\\d+ communes/.test(el.innerText)"
                " && parseInt(el.innerText) > 0 }",
                timeout=180000)
            page.wait_for_timeout(4000)

            def set_range(label, value):
                page.locator('.reglette', has_text=label).locator(
                    'input[type=range]').first.evaluate(SET_RANGE, value)

            for label, slug in selection:
                page.get_by_role('button', name=label, exact=True).click()
                page.wait_for_timeout(2500)
                page.screenshot(path=os.path.join(args.out, f'{slug}.png'))
                print('capture :', slug + '.png', flush=True)

            if any(slug == 'acces-train' for _, slug in selection):
                origin = page.locator('input[list="gares-list"]')
                origin.scroll_into_view_if_needed()
                origin.fill(args.gare)
                set_range('Temps de train maximum porte-\u00e0-porte', args.train_max)
                page.get_by_role('button', name='Acc\u00e8s train', exact=True).click()
                page.wait_for_timeout(4000)
                page.screenshot(path=os.path.join(args.out, 'train-isochrone.png'))
                print('capture : train-isochrone.png', flush=True)

            set_range('Prix m\u00e9dian maximum au m\u00b2', args.pm2_max)
            page.wait_for_timeout(2500)
            page.locator('.local_gauche').screenshot(
                path=os.path.join(args.out, 'reglettes-filtres.png'))
            print('capture : reglettes-filtres.png', flush=True)

            page.locator('input[type=search]').fill(args.commune)
            page.wait_for_timeout(1500)
            page.locator('.local_bas_results button', has_text=args.commune).first.click()
            page.wait_for_timeout(4000)
            page.screenshot(path=os.path.join(args.out, 'fiche-commune.png'))
            h = page.locator('#local_dessus h4', has_text='March\u00e9 immobilier')
            h.scroll_into_view_if_needed()
            page.wait_for_timeout(800)
            page.locator('#local_dessus').screenshot(
                path=os.path.join(args.out, 'fiche-marche-dvf.png'))
            print('capture : fiche-commune.png, fiche-marche-dvf.png', flush=True)

            for titre, nom in [('For\u00eat', 'fiche-foret'),
                               ('Occupation du sol', 'fiche-oso'),
                               ('Cultures d\u00e9clar\u00e9es', 'fiche-rpg')]:
                h = page.locator('#local_dessus h4', has_text=titre)
                if not h.count():
                    continue
                h.scroll_into_view_if_needed()
                page.wait_for_timeout(400)
                page.locator('#local_dessus').screenshot(
                    path=os.path.join(args.out, f'{nom}.png'))
                print('capture :', nom + '.png', flush=True)

            browser.close()
    finally:
        srv.shutdown()
    print('captures écrites dans :', args.out, flush=True)
    return 0


if __name__ == '__main__':
    sys.exit(main())
