# Mistral & déploiement en ligne — mapping_home_prospects

Le produit est une **carte statique** (Vite + React + Leaflet) servie avec son snapshot
`apps/web/public/data/communes.geojson` (~31 Mo) et son graphe ferroviaire
`reseau_train.json` : aucun backend ni base de données n'est nécessaire. Deux voies de
déploiement en ligne sont documentées ici, plus un workflow Mistral **optionnel** pour
rafraîchir les données à intervalle régulier.

## 1. Déploiement Vercel (recommandé, 100 % statique)

1. Importer le dépôt GitHub sur Vercel (framework « **Other** ») : le build est déjà décrit
   dans `vercel.json` (compile `apps/web/` et sert `dist/` en statique) ;
2. aucune variable d'environnement ni configuration requise — la carte entière
   (choroplèthe, isochrones train côté client, fiche commune) fonctionne sur fichiers statiques ;
3. chaque push sur `main` redéploie automatiquement (build Vite `bun run build` /
   `npm run build`, < 1 min) ;
4. pour régénérer le snapshot après mise à jour des couches : voir §5 du README
   (`parse_mun2020.py` → `build_stabilite.py` → … → `build_rpg.py` → `build_snapshot.py`),
   committer le `.geojson` et pousser.

## 2. Déploiement Mistral Apps (`mistral deploy`)

Le dépôt est prêt pour `mistral deploy` (CLI v0.18+, session authentifiée ou `MISTRAL_API_KEY`) :

1. `mistral deploy --from-disk` depuis la racine du dépôt (premier déploiement :
   `--organization <org>` requis) ;
2. l'image `deploy/docker/Dockerfile.api` compile le frontend (stage `node:22`,
   `npm ci && npm run build`) puis sert `apps/web/dist` (StaticFiles, `html=True`) à `/` —
   la carte, avec `/data/communes.geojson`, est servie par l'app ; `/api/health/*`
   (FastAPI, `apps/api`) reste disponible ;
3. le premier déploiement écrit un binding `deployment` dans `mistral.json` à committer ;
4. suivi : `mistral apps list`, runs de déploiement et logs via le MCP Studio en cas d'échec.

## 3. Workflow Mistral optionnel : régénération planifiée du snapshot

Le pipeline de données est **locales-first** : les scripts Python de `scripts/` exécutés
depuis le dépôt (sandbox, machine locale ou runner) téléchargent les sources data.gouv,
construisent les couches en cache/reprise, puis fusionnent le snapshot. Un workflow Mistral
peut automatiser ce cycle :

```
[Trigger : cron (1er du mois) / manuel]
        │
        ▼
[Étape 1 — Ingestion]      télécharge les jeux data.gouv (étapes HTTP publiques, cf. §5)
        │
        ▼
[Étape 2 — Couches]        exécute les scripts de couches (cache/reprise) :
        │                  parse_mun2020, build_stabilite, build_climat, fetch_georisques,
        │                  build_znieff, build_train, build_population, fetch_dvf,
        │                  build_forets, build_oso, build_rpg
        ▼
[Étape 3 — Snapshot]       build_snapshot.py → communes.geojson (+ reseau_train.json si GTFS neuf)
        │
        ▼
[Étape 4 — Publication]    connecteur GitHub : commit du .geojson sur une branche dédiée
        │                  (ex. data/snapshot-<date>) + PR vers main
        ▼
[Notification]             résumé (taille du snapshot, couches rafraîchies, anomalies)
```

Après merge de la PR, Vercel redéploie automatiquement (§1.3).

## 4. Dépendances et connecteurs

| Besoin | Solution Mistral |
|---|---|
| Téléchargement data.gouv | étape HTTP du workflow (datasets publics, pas d'authentification) |
| Exécution des scripts | étape de code (Python 3.12 + shapely/pyproj/rasterio) ou runner avec le dépôt cloné |
| Push du snapshot | connecteur **GitHub** (PR, jamais de push direct sur `main`) |
| Secrets (token GitHub fine-grained, limité à ce dépôt, contenu lecture/écriture) | Mistral Secrets — ne jamais stocker le token dans le code ni dans le dépôt |
| Déclencheur périodique | trigger planifié (mistral trigger) |

## 5. Sources (datasets data.gouv consommés par les scripts)

Les URL exactes de ressources sont retrouvables via l'API
`https://www.data.gouv.fr/api/1/datasets/<slug>/` ; les gros fichiers (~200 Mo municipales,
~5,6 Go OSO) ne sont **jamais committés** :

- `elections-municipales-2026-resultats-du-premier-tour` / `…-second-tour` (secteurs PLM inclus) / `…-listes-candidates-au-premier-tour`
- `admin-express` (IGN — géométries des communes)
- `demandes-de-valeurs-foncieres` (DGFiP — prix médians, TCAM)
- populations légales + geo.api.gouv.fr (population, surface, centre)
- GTFS « Réseau SNCF TGV, Intercités et TER » (transport.data.gouv.fr)
- WFS GeoPF/IGN : ZNIEFF-1, `taux_boisement_communal`, BD Forêt v2, RPG 2025
- CES-Bio/THEIA OSO 2023 (entrepot.recherche.data.gouv.fr, doi:10.57745/UZ2NJ7)

Détail par couche : [docs/references.md](references.md).

## 6. Bonnes pratiques

- Ne **jamais committer** les sources brutes (~200 Mo à ~5,6 Go) ni les tokens : caches locaux
  (`/workspace/elections_stab/cache_*`, exclus du dépôt) ;
- publier les sorties via une branche dédiée + PR (jamais de push direct sur `main`) ;
- journaliser les SHA/millésimes des datasets consommés (cf. docs/references.md) pour la
  reproductibilité.
