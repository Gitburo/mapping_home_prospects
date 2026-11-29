# Captures d'écran — application carte

PNG générés par `scripts/snapshot_ui.py` (Playwright/Chromium headless, 1680×1000)
sur le build `apps/web/dist` — contrôle visuel des vues, ne sont pas utilisés par
l'application.

| Fichier | Vue |
|---|---|
| `orientation-municipale.png` | Mode « Orientation municipale » (défaut) |
| `score-adequation.png` | Mode « Score d'adéquation » (réglettes Orientation de vote / Stabilité politique dissociées, sélecteur « Orientation politique recherchée ») |
| `stabilite-du-vote.png` | Mode « Stabilité du vote » |
| `georisques.png` | Mode « Géorisques » |
| `climat-temperature.png` | Mode « Climat (T° moy.) » |
| `acces-train.png` | Mode « Accès train » (couleurs par temps de trajet) |
| `train-isochrone.png` | Isochrone : départ Paris Gare de Lyon, 2 h 30 porte-à-porte (176 communes) |
| `reglettes-filtres.png` | Panneau réglettes : marché immobilier (DVF), population, accès train |
| `fiche-commune.png` | Fiche commune (Ollainville, 91 — LDVG) avec section « Forêt » (taux de boisement 33 %, Feuillus/Chênes) |
| `fiche-foret.png` | Fiche — section « Forêt (Inventaire forestier · BD Forêt v2) » (Ollainville : 33 %, 382 ha, Feuillus 65,6 %, Chênes 27 %) |
| `fiche-oso.png` | Fiche — section « Occupation du sol (CES-Bio/THEIA OSO 2023) » (Ollainville : Naturelle 55,1 %, Artificialisée 25,3 %, Cultures 19,3 %) |
| `fiche-rpg.png` | Fiche — section « Cultures déclarées (RPG 2025) » (Ollainville : 277,6 ha, 24,3 % — Maïs grain 19,5 %, Orge 19,1 %, Gel 18,3 %) |
| `fiche-marche-dvf.png` | Fiche — section « Marché immobilier (DVF) » : 3 200 €/m² (DVF 2025), maisons 3 180 €, appartements 4 426 €, 306 ventes, −4,1 %/an |

Pour régénérer : `python3 scripts/snapshot_ui.py` (voir l'en-tête du script pour
les pré-requis Playwright/Chromium sans root et les options).
