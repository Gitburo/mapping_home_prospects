# mapping_home_prospects

Utilisation des données **open source / open access de data.gouv.fr** pour identifier des **prospects d'habitation**, en croisant quatre familles de données : électorales, géographiques, économiques et démographiques.

## 1. Objectif

Produire un **score de prospect communal** : classer les communes françaises selon leur attractivité et leur profil, afin de prioriser les actions commerciales et de prospection immobilière. Le socle déjà en place est la cartographie politique issue des élections municipales de 2026 ; les briques suivantes l'enrichissent progressivement.

## 2. Données mobilisées (toutes open data)

| Famille | Jeu de données | Source | Statut |
|---|---|---|---|
| Électoral | Résultats municipales 2026 – 1er et 2e tour (communes, candidats élus, candidatures, secteurs PLM) | Ministère de l'Intérieur, data.gouv.fr | **intégré** |
| Électoral | Répertoire national des élus | data.gouv.fr | à intégrer |
| Géographique | Admin Express – contours des communes (code INSEE = clé de jointure) | IGN / data.gouv.fr | **intégrée** (géométries simplifiées) |
| Géographique | QPV (quartiers prioritaires), ZRR, distances et accessibilité | INSEE / ANCTS | à intégrer |
| Économique | Revenus, pauvreté et coût de la vie (FILosofi, revenu médian, taux de pauvreté) | INSEE | à intégrer |
| Économique | Demandes de valeurs foncières (DVF) – prix médian au m² par commune + évolution (TCAM) | DGFiP / data.gouv.fr | **intégrée** |
| Démographique | Populations légales du recensement, évolution démographique | INSEE | **intégrée** (population + centre) |
| Démographique | Pyramide des âges, ménages, résidences principales vs secondaires | INSEE (BdTopo / infracommunal) | à intégrer |

### Livrables

- **Carte interactive** (`apps/web`) — choroplèthe des ~35 000 communes : score d'adéquation (pondérations ajustables en direct, application généraliste : l'utilisateur·rice choisit son bloc politique — gauche, droite/centre, extrême droite, autre — dans les réglettes), orientation politique, filtres (recherche, département, orientation, segment, score minimum) et fiche commune (liste gagnante, maire, % voix, sièges, Wikipédia).
- **`municipalites_gauche_2026.xlsx`** — 820 communes de 1 000 hab. et plus dont la liste gagnante porte une nuance de gauche / extrême gauche (ministère de l'Intérieur), avec tête de liste (maire), scores, sièges, tour décisif, lien Wikipédia, et feuille dédiée aux 33 communes de gauche radicale.
- **`municipalites_gauche_2026_resume.csv`** — résumé CSV (séparateur `;`, UTF-8 BOM) des mêmes 820 municipalités.

### Méthode électorale (déjà appliquée)

1. Résultats du **tour décisif** (2e tour si la commune en a connu un).
2. Gagnante = liste aux **plus de sièges** au conseil municipal, à égalité le plus de voix.
3. Classement par **nuance officielle** : LSOC, LDVG, LUG, LCOM, LFI, LEXG, LECO, LVEC → gauche / extrême gauche ; nuances de droite, d'extrême droite et non positionnées (LDIV, LREG…) exclues.
4. Limite connue : le ministère ne publie de nuance que pour les communes **≥ 1 000 hab.** (scrutin de liste).

## 3. Articulation du scoring prospect (cible)

Score composite par commune (pondérations à calibrer) :

```
score = w_e·électoral + w_g·géographique + w_ec·économique + w_d·démographique + w_m·marché
```

- **Électoral** : orientation municipale, marge du vainqueur, abstention, participation au 2e tour (proxy de mobilisation civile).
- **Géographique** : densité, distance aux pôles urbains, accessibilité transports, QPV/ZRR.
- **Économique** : revenu médian, taux de pauvreté, emploi, dynamisme.
- **Démographique** : croissance de population, part des ménages propriétaires, âge médian, migrance résidentielle.
- **Marché** : prix médian au m² du dernier millésime DVF exploitable, volume de ventes, évolution moyenne annuelle (TCAM, aucune médiane pluriannuelle) ; tension locative : restant.

Clé de jointure universelle : **Code INSEE** (tous les jeux de données ci-dessus la portent).

## 4. Structure du dépôt

```
├── apps/web/                       # application carte (Vite + React + Leaflet), style Unistra
│   ├── public/data/communes.geojson  # snapshot statique fusionné (~35k communes : électoral,
│   │                                   stabilité, géorisques, climat, ZNIEFF, train, population)
│   └── public/data/reseau_train.json # graphe ferroviaire national (~0,6 Mo : stations, arêtes)
│                                       → isochrones & temps de trajet calculés côté client
│   └── src/                        # App.jsx (carte-nav + réglettes + recherche), Map.jsx
│                                   #   (choroplèthe + tooltips), Fiche.jsx (panneau #local_dessus)
├── apps/screenshots/              # captures PNG des vues de la carte (scripts/snapshot_ui.py)
├── apps/api/                      # backend FastAPI (scaffold Mistral Apps) : /api/health/*
│                                   #   + service du SPA (apps/web/dist) à la racine
├── mistral.json                   # manifeste de l'app Mistral (module api, route /, port 3000)
├── deploy/docker/Dockerfile.api   # image de déploiement : build Vite (node:22) + runtime Python/uv
├── packages/py/, tools/, nx.json  # tooling du scaffold Mistral (workspace uv, helpers)
├── scripts/
│   ├── build_snapshot.py           # génère le snapshot (géométries + 4 couches fusionnées)
│   ├── parse_mun2020.py            # municipales 2020 officielles → gagnant/commune (bug blocs corrigé)
│   ├── build_stabilite.py          # stabilité politique 2020→2024 (4 scrutins, cf. REF-05)
│   ├── build_climat.py             # climat par commune (weatheo/CODELIO, REF-19)
│   ├── fetch_georisques.py         # API géorisques v1 + ClimaScore (REF-16, cache reprise)
│   ├── build_znieff.py             # ZNIEFF-1 via WFS IGN/GeoPF (REF-18, cache reprise)
│   ├── build_train.py              # GTFS SNCF national → graphe rail + gare de proximité (REF-21)
│   ├── build_population.py         # populations légales + centre (geo.api.gouv.fr, REF-12)
│   ├── fetch_dvf.py                # DVF DGFiP : prix médian annuel + TCAM (REF-10, cache reprise)
│   ├── build_forets.py             # forêt : taux de boisement + essences (REF-18, WFS IGN, cache reprise)
│   ├── build_oso.py                # occupation du sol CES-Bio/OSO 2023 raster 10 m (REF-18)
│   ├── build_rpg.py                # cultures déclarées RPG 2025 via WFS IGN (REF-18, cache reprise)
│   ├── snapshot_ui.py              # captures PNG des vues de la carte (Playwright/Chromium)
│   └── data/                       # CSV par couche (communes_electorat, stabilite, climat,
│                                   #   georisques, znieff, train, population, dvf, forets,
│                                   #   oso, rpg)
├── checks/                         # journalisation des vérifications de la to-do
├── docs/
│   ├── TODO.md, references.md      # données nécessaires et fiches de référence
│   ├── mistral_workflow.md         # setup du workflow Mistral
│   └── spec_v1.md                  # spécification du produit final
├── vercel.json                     # build monorepo pour Vercel
├── journal.md                      # log des modifications par commit
├── croisement_gauche_nat_moins10k.csv     # 522 communes de gauche < 10 000 hab. :
│                                           #   4 NAT, stabilité, train, population (tri train)
├── municipalites_gauche_2026.xlsx         # livrable principal (3 feuilles)
├── municipalites_gauche_2026_resume.csv   # résumé CSV des 820 municipalités
└── README.md
```

## 5. Déploiement Vercel (aucune configuration requise)

1. Importer ce dépôt sur Vercel (framework « Other », le build est déjà décrit dans `vercel.json`) ;
2. le build compile `apps/web/` (Vite) et la carte est servie en statique ;
3. pour régénérer le snapshot après mise à jour des données :
   `python3 scripts/parse_mun2020.py` → `build_stabilite.py` → `build_climat.py` →
   `fetch_georisques.py` (≈ 30 min, cache/reprise) → `build_znieff.py` (≈ 45 min, cache/reprise) →
   `build_train.py` (GTFS SNCF national, ≈ 2 min, cache) → `build_population.py` (geo.api.gouv.fr) →
   `fetch_dvf.py` (exports DVF 2021-2025, ≈ 10 min, cache/reprise) →
   `build_forets.py` (taux de boisement Inventaire forestier + essences BD Forêt v2 via WFS IGN,
   ≈ 40 min, cache/reprise) → `build_oso.py` (raster CES-Bio/OSO 2023 10 m, ≈ 1 h une fois le
   raster téléchargé, cache/reprise) → `build_rpg.py` (parcelles RPG 2025 via WFS IGN,
   ≈ 40 min, cache/reprise) →
   `python3 scripts/build_snapshot.py`, puis commit du `.geojson` et de `reseau_train.json`.
4. dans la carte : bandeau de navigation (modes de couleurs : orientation, score, stabilité,
   géorisques, climat), panneau flottant d'information au clic avec liens officiels
   (fiche Géorisques par commune, Wikipédia, fiche climat weatheo, INPN, data.gouv),
   bulle au survol, recherche en bas de carte, et **réglettes** (pondérations du score
   + seuils de filtre) dans le panneau de gauche — aucun seuil figé dans le code.
   Orientation de vote et stabilité sont **dissociées** : deux réglettes de pondération
   distinctes, et un sélecteur « Orientation politique recherchée » (tous / gauche /
   droite-centre / extrême droite / autre) filtre la carte selon le bloc choisi —
   l'application est généraliste, utilisable depuis la gauche comme depuis la droite.
   Mode « Accès train » : choisir une gare de départ (TGV/Intercités/TER, GTFS SNCF) et
   un temps maximum porte-à-porte → isochrone : les communes hors périmètre sont filtrées,
   le temps de trajet départ → commune s'affiche au survol et dans la fiche. Filtres
démographiques (population min/max) et marché immobilier (prix médian max, DVF)
disponibles dans les réglettes. La fiche commune affiche le prix médian au m² du
dernier millésime DVF exploitable (maisons/appartements) et son évolution moyenne
annuelle (TCAM, ex. fenêtre 2021-2025) — pas de médiane pluriannuelle, les prix
fluctuant trop sur l'ensemble de la période. Section « Forêt » : taux de boisement
et surface forestière (Inventaire forestier IGN, table taux_boisement_communal),
composition feuillus/conifères/mixtes, et essences dominantes (BD Forêt v2,
part des surfaces intersectées) — couverture hexagone + Corse (DROM non cartographiés).
   Sections « Occupation du sol » (CES-Bio/THEIA OSO 2023 : naturelle, artificialisée,
cultures, prairies, forêt, vergers/vignes/serres, landes, eau) et « Cultures déclarées »
(RPG 2025 : surface agricole déclarée et top 3 des groupes de cultures) dans la fiche,
et lignes correspondantes au survol — données indicatives, sans effet sur le scoring.
5. contrôle visuel : `python3 scripts/snapshot_ui.py` génère des captures PNG de
   chaque vue (modes de couleurs, isochrone train, réglettes DVF, fiche commune)
   via Chromium headless (Playwright) ; voir l'en-tête du script pour les
   pré-requis et les options.

## 6. Déploiement Mistral Apps

Le dépôt est prêt pour `mistral deploy` (CLI v0.18+, session authentifiée ou `MISTRAL_API_KEY`) :

1. `mistral deploy --from-disk` depuis la racine du dépôt (premier déploiement :
   `--organization <org>` requis) ;
2. l'image `deploy/docker/Dockerfile.api` compile le frontend (stage `node:22`, `npm ci && npm run build`)
   puis sert `apps/web/dist` (StaticFiles, `html=True`) à `/` — la carte entière, avec
   `/data/communes.geojson`, est servie par l'app ; `/api/health/*` reste disponible ;
3. le premier déploiement écrit un binding `deployment` dans `mistral.json` à committer ;
4. suivi : `mistral apps list`, runs de déploiement et logs via le MCP Studio en cas d'échec.

## 6. Setup Mistral

Voir **[docs/mistral_workflow.md](docs/mistral_workflow.md)** : pipeline d'ingestion → croisement → scoring → export, déployable comme workflow Mistral (déclencheurs manuel ou planifié), avec conventions de secrets et de connecteurs (GitHub, data.gouv via HTTP).

## 7. Développement local

```bash
cd apps/web && npm install && npm run dev   # http://localhost:5173
python3 scripts/build_snapshot.py           # régénère apps/web/public/data/communes.geojson
```
