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
| `fiche-foret.png` | Fiche — section « Forêt (Inventaire forestier · BD Forêt v2) » (Barcelonnette : 56 %, 938,6 ha, Pin sylvestre 44,8 %) |
| `fiche-marche-dvf.png` | Fiche — section « Marché immobilier (DVF) » : 3 200 €/m² (DVF 2025), maisons 3 180 €, appartements 4 426 €, 306 ventes, −4,1 %/an |

Pour régénérer : `python3 scripts/snapshot_ui.py` (voir l'en-tête du script pour
les pré-requis Playwright/Chromium sans root et les options).
