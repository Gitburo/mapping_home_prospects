# mapping_home_prospects

Utilisation des données **open source / open access de data.gouv.fr** pour identifier des **prospects d'habitation**, en croisant quatre familles de données : électorales, géographiques, économiques et démographiques.

## 1. Objectif

Produire un **score de prospect communal** : classer les communes françaises selon leur attractivité et leur profil, afin de prioriser les actions commerciales et de prospection immobilière. Le socle déjà en place est la cartographie politique issue des élections municipales de 2026 ; les briques suivantes l'enrichissent progressivement.

## 2. Données mobilisées (toutes open data)

| Famille | Jeu de données | Source | Statut |
|---|---|---|---|
| Électoral | Résultats municipales 2026 – 1er et 2e tour (communes, candidats élus, candidatures, secteurs PLM) | Ministère de l'Intérieur, data.gouv.fr | **intégré** |
| Électoral | Répertoire national des élus | data.gouv.fr | à intégrer |
| Géographique | Admin Express – contours des communes (code INSEE = clé de jointure) | IGN / data.gouv.fr | à intégrer |
| Géographique | QPV (quartiers prioritaires), ZRR, distances et accessibilité | INSEE / ANCTS | à intégrer |
| Économique | Revenus, pauvreté et coût de la vie (FILosofi, revenu médian, taux de pauvreté) | INSEE | à intégrer |
| Économique | Demandes de valeurs foncières (DVF) – prix de vente immobiliers au niveau communal | DGFiP / data.gouv.fr | à intégrer |
| Démographique | Populations légales du recensement, évolution démographique | INSEE | à intégrer |
| Démographique | Pyramide des âges, ménages, résidences principales vs secondaires | INSEE (BdTopo / infracommunal) | à intégrer |

### Livrable déjà produit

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
- **Marché** : prix moyen au m² (DVF), volume de transactions, tension locative.

Clé de jointure universelle : **Code INSEE** (tous les jeux de données ci-dessus la portent).

## 4. Structure du dépôt

```
├── municipalites_gauche_2026.xlsx         # livrable principal (3 feuilles)
├── municipalites_gauche_2026_resume.csv   # résumé CSV des 820 municipalités
├── docs/
│   └── mistral_workflow.md                # setup du workflow Mistral
└── README.md
```

## 5. Setup Mistral

Voir **[docs/mistral_workflow.md](docs/mistral_workflow.md)** : pipeline d'ingestion → croisement → scoring → export, déployable comme workflow Mistral (déclencheurs manuel ou planifié), avec conventions de secrets et de connectors (GitHub, data.gouv via HTTP).

## 6. Démarrage rapide (local)

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install pandas openpyxl
# les fichiers sources data.gouv (≈ 200 Mo) sont décrits dans docs/mistral_workflow.md#sources
```
