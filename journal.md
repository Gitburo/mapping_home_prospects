# Journal des modifications

Log chronologique de chaque commit du dépôt (du plus récent au plus ancien).
Convention : une entrée par commit ; l'entrée du commit qui modifie le journal lui-même
est finalisée au commit suivant (hash certain, pas de placeholder).

| Hash | Date | Objet | Fichiers |
|---|---|---|---|
| `1d50a96` | 2026-11-23 | Finalisation de la journalisation des couches territoire : entrée du commit `e70c2a9` (convention « finalisée au commit suivant ») + regroupement des checks 01/07-10 dans le README du dossier checks | `journal.md`, `checks/README.md` |
| `e70c2a9` | 2026-11-23 | Intégration des 4 couches territoire : stabilité (bug mun2020 corrigé : parsing blocs par ligne + PLM manuels — Lille/Bordeaux faux gagnants), géorisques (api v1 + ClimaScore, troncature batch 10 + Paris injecté), climat (weatheo/CODELIO) et ZNIEFF-1 (WFS IGN, axes bbox lat/lon corrigés) ; snapshot fusionné 29,2 Mo ; checks 07-10, REF-19/20 | `scripts/**`, `scripts/data/*.csv`, `apps/web/public/data/communes.geojson`, `checks/`, `docs/`, `README.md`, `journal.md` |
| `ebd203c` | 2026-11-23 | Couche stabilité (mun2020 corrigé + prés22/lég22/lég24), refonte UI style Unistra (carte-nav, panneau flottant, réglettes, tooltips), scripts fetch géorisques & ZNIEFF | `scripts/parse_mun2020.py`, `scripts/build_stabilite.py`, `scripts/build_climat.py`, `scripts/fetch_georisques.py`, `scripts/build_znieff.py`, `apps/web/src/**`, `scripts/data/communes_stabilite.csv`, `scripts/data/communes_climat.csv` |
| `4852e70` | 2026-11-23 | Spécification du produit final v1 (résultats des échanges : usage résidence personnelle, carte France entière, 4 critères pondérés 35/30/20/15, stabilité politique 2020+, segmentation urbain/périurbain/rural, snapshots statiques, Vite+React+Leaflet sur Vercel) + extension TODO/references (REF-15 à REF-18) | `docs/spec_v1.md`, `docs/TODO.md`, `docs/references.md`, `journal.md` |
| `75a79cc` | 2026-11-23 | Échafaudage applications : carte Vercel (apps/web Vite+React+Leaflet, choroplèthe, filtres, fiche), scripts/build_snapshot.py + socle électoral 3 282 communes, snapshot 22,8 Mo committé, vercel.json, spec v1 liée | `apps/web/**`, `scripts/**`, `apps/web/public/data/communes.geojson`, `vercel.json`, `.gitignore`, `README.md`, `journal.md` |
| `dc3fdcc` | 2026-11-23 | Ajout du journal des modifications (ce fichier, initialisé avec les 3 entrées précédentes) | `journal.md` |
| `553eea6` | 2026-11-23 | To-do list des données (`docs/TODO.md`), fichier de référence des jeux data.gouv (`docs/references.md`), dossier `checks/` avec journalisation des vérifications (check-01 électoral validé) | `docs/TODO.md`, `docs/references.md`, `checks/README.md`, `checks/2026-11-23_check-01-donnees-electorales.md` |
| `d0c64f6` | 2026-11-23 | Résumé CSV des 820 municipalités de gauche, README descriptif du projet (objectif, sources open data, scoring prospect), setup du workflow Mistral | `municipalites_gauche_2026_resume.csv`, `README.md`, `docs/mistral_workflow.md` |
| `0d388ce` | 2026-11-23 | Commit initial : livrable Excel (820 municipalités de gauche / extrême gauche, municipales 2026, feuilles « Municipalités de gauche », « Gauche radicale (33 communes) », « Méthodologie », liens Wikipédia vérifiés) | `municipalites_gauche_2026.xlsx` |
