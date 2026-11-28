# Spécification du produit final — v1

## 1. End product

**Carte interactive de la France, commune par commune**, déployée sur **Vercel**, pour la
**recherche d'une résidence personnelle**. Chaque commune porte un **score d'adéquation** aux
préférences de l'utilisateur, calculé à partir de 4 familles pondérées, complété d'une fiche
d'information détaillée (faits, sans pondération).

## 2. Score des communes (pondérations proposées, à affiner)

| # | Critère | Poids v1 | Fondement |
|---|---|---|---|
| 1a | **Orientation de vote** (bloc choisi par l’utilisateur·rice) | 25 % | municipales 2026 (3 282 communes connues) — généraliste : gauche, droite/centre, extrême droite, autre |
| 1b | **Stabilité politique** (concordance des scrutins) | 10 % | municipales 2020 + prés. 2022 + lég. 2022/2024 |
| 2 | **Géorisques faibles** | 30 % | Géorisques (BRGM) : inondation, sécheresse/retrait-gonflement, feu de forêt, submersion |
| 3 | **Climat & hygrométrie** | 20 % | Météo-France : pluviométrie, températures, humidité relative |
| 4 | **Végétation & biodiversité** | 15 % | Occupation du sol (CES-Bio/OSO), RPG (types agricoles), ZNIEFF/INPN |

Conventions :
- **orientation de vote généraliste** : l’utilisateur·rice choisit son bloc (tous / gauche / droite-centre / extrême droite / autre) dans les réglettes ; l’adéquation vaut 100 si le bloc municipal correspond au bloc choisi, 0 sinon, et le critère est désactivé si « tous » ;
- communes **< 1 000 hab.** (pas de nuance électorale) : critères 1a/1b marqués « inconnus », leur poids est redistribué sur les autres ;
- le score est présenté 0–100 + classement national.

## 3. Fiche commune (compléments, sans pondération)

- **Électoral** : résultats détaillés municipales 2026 (liste gagnante, maire, %), **indicateur de
  stabilité** : même « caucus » politique aux législatives (député·e de la circonscription) et à la
  présidentielle, dans une fenêtre **2020 → aujourd'hui** (rien avant 2020) ;
- **Prix immobilier** : prix médian au m² des ventes DVF + volume de transactions ;
- **Démographie & services** : population, évolution, âge médian, équipements/santé/écoles (BPE) ;
- **Politique de la ville** : logement social (RPLS), QPV/ZRR, densité.

## 4. Segmentation (filtre latéral)

Tout afficher + un filtre par **segment** : *urbain / périurbain / rural*, dérivé des découpages
INSEE (unité urbaine, aire d'attraction des villes, densité de population).

## 5. Carte

- **Vite + React + Leaflet**, fond **OpenStreetMap** (tuiles libres), 100 % statique sur Vercel.
- Vue nationale : choroplèthe du score ; filtres latéraux (seuils par critère, segment, département).
- **Périmètre : France entière** (~34 000 communes).
- Clic commune → panneau latéral « fiche » (pas de routing complexe nécessaire en v1 : panneau + URL
  d'état `?insee=` partageable).

## 6. Données : snapshots statiques

- Un pipeline de génération (scripts Python) produit **`public/data/communes.geojson`** :
  geometry simplifiée (toposimplify + géométries dégradées : vue nationale et volet détaillé par département),
  properties = composantes du score + champs de fiche.
- Génération **à la demande** dans la v1 (pas de cron) — déclenchable depuis ce dépôt.
- Tous les snapshots sont régénérables ; les sources brutes (~200 Mo) ne sont jamais committées.

## 7. Sources par couche (fiches détaillées dans references.md)

| Couche | Sources |
|---|---|
| Électoral | municipales 2026 (REF-01/02/03 ✅), RNE (REF-04), présidentielle 2022 + législatives 2024 (REF-05), découpages urbain/rural (REF-15) |
| Géorisques | API Géorisques / BRGM : TRI, retrait-gonflement argiles, débroussaillage (REF-16) |
| Climat | Météo-France : données climatologiques de base, normales (REF-17) |
| Végétation & biodiversité | CES-Bio (Theia/CNES), RPG, ZNIEFF (INPN) (REF-18) |
| Compléments fiche | DVF (REF-10), FILosofi (REF-09), populations légales (REF-12), BPE (REF-08), RPLS (REF-14), QPV/ZRR (REF-07) |

## 8. Roadmap MVP

1. **Couche géo** : Admin Express → geometries + segments (REF-06, REF-15).
2. **Couche géorisques commune-par-commune** via API Géorisques → grille 0–100 (REF-16).
3. **Couche climat/hygrométrie** : stations/normales mesurées, associations municipales (REF-17).
4. **Couche végétation** : occupation du sol agrégée par commune (RPG part agricole, ZNIEFF surface) (REF-18).
5. **Stabilité politique** : raboutage présidentielle 2022 + députés législatives 2024 (REF-05).
6. **Compléments fiche** : DVF, BPE, démographie, RPLS (REF-08/09/10/12/14).
7. **Snapshot site** : build du GeoJSON + scores pondérés, carte choroplèthe filtrable.
8. **Déploiement Vercel** : import du dépôt, build statique (`npm run build`).
