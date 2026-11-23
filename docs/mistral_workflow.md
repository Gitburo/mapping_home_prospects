# Setup workflow Mistral — mapping_home_prospects

Objectif : exécuter de bout en bout, sur la plateforme Mistral (Workflows), le pipeline
**ingestion data.gouv → croisement multi-sources → scoring → export CSV/Excel sur ce dépôt**.

## 1. Architecture du workflow

```
[Trigger : cron 1er du mois / webhook / manuel]
        │
        ▼
[Étape 1 — Ingestion]         télécharge les jeux de données (HTTP, cf. §4), met en cache le code INSEE
        │
        ▼
[Étape 2 — Normalisation]     harmonise les colonnes (Code INSEE, libellé, département), déduplique
        │
        ▼
[Étape 3 — Croisement]        joint électoral × géographique × économique × démographique sur Code INSEE
        │
        ▼
[Étape 4 — Scoring]           calcule le score composite et les segments de prospects
        │
        ▼
[Étape 5 — Export]            écrit CSV (résumé) + XLSX (détail) et pousse sur GitHub (connector GitHub)
        │
        ▼
[Notification]                résumé exécutif (top N communes, évolutions vs run précédent)
```

## 2. Dépendances et connecteurs

| Besoin | Solution Mistral |
|---|---|
| Téléchargement data.gouv | étape HTTP du workflow (datasets publics, pas d'authentification) |
| Calcul / scoring | étape de code (Python + pandas) |
| Push des livrables | connecteur **GitHub** (déjà activé dans cette session) |
| Secrets (token GitHub fin-grained, limité à ce dépôt, contenu lecture/écriture) | Mistral Secrets — ne jamais stocker le token dans le code ni dans le dépôt |
| Déclencheur périodique | trigger planifié (mistral trigger) |

## 3. Articulation (yml indicatif)

```yaml
workflow: mapping_home_prospects
name: prospect-scoring
on:
  schedule: "0 6 1 * *"     # chaque 1er du mois à 6h
  manual: true
steps:
  - id: fetch
    type: http
    config:
      urls: ${sources}       # cf. §4
  - id: cross
    type: code
    runtime: python3
    entrypoint: cross.py     # jointure sur Code INSEE + calculs
  - id: score
    type: code
    runtime: python3
    entrypoint: score.py     # score composite pondéré + segments
  - id: export
    type: github
    config:
      repo: Gitburo/mapping_home_prospects
      branch: data/villes-score
      files: ["prospects_score.csv", "prospects_score.xlsx"]
  - id: notify
    type: mistral
    config:
      prompt: "Résume les évolutions du scoring des communes (top 20, hausses notables)."
```

## 4. Sources (données officielles à télécharger)

Déposés data.gouv (les URL exactes de ressources sont retrouvables via l'API
`https://www.data.gouv.fr/api/1/datasets/<slug>/` — les fichiers des municipales 2026 font
plus de 200 Mo au total, ne pas les committer) :

- `elections-municipales-2026-resultats-du-premier-tour`
- `elections-municipales-2026-resultats-du-second-tour` (inclut Paris / Lyon / Marseille par secteurs)
- `elections-municipales-2026-listes-candidates-au-premier-tour`
- `demandes-de-valeurs-foncieres` (DVF – prix immobiliers)
- `insee-filosofi` (revenus / pauvreté par commune)
- `populations-legales` (INSEE)
- `admin-express` (IGN – géométries des communes)
- `quartiers-prioritaires-de-la-politique-de-la-ville` (QPV)

## 5. Méthode de scoring (cible)

Score 0–100 par commune :

- échantillon : orientation municipale (820 communes connues), marge du vainqueur, abstention ;
- géographie : densité, accessibilité, QPV/ZRR ;
- économie : revenu médian FILosofi, taux de pauvreté, emploi ;
- démographie : évolution de population, âge médian, part des ménages ;
- marché immobilier : prix médian au m² (DVF), volume de transactions.

Segments : `A – prioritaire`, `B – à fort potentiel`, `C – à surveiller`, `D – secondaire`.

## 6. Bonnes pratiques

- Ne **jamais committer** les gros sources (~200 Mo) ni les tokens : cache via l'étape d'ingestion.
- Versionner les sorties sur une branche dédiée (`data/villes-score`) et ouvrir une PR configurable.
- Journaliser les SHA des datasets consommés pour la reproductibilité.
