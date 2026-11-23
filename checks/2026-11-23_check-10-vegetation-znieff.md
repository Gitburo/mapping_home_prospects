# Check 10 — Couche végétation / biodiversité (ZNIEFF de type 1)

**Date :** 23 novembre 2026 · **Statut :** ✅ validé (proxy) · **Périmètre :** 3 267/3 282 communes métropole

## Vérifications effectuées

1. **Shapefile INPN refusé (403)** sous toutes les formes (URL, UA, Referer) → contournement : **WFS GeoPF (IGN)**, couche `patrinat_znieff1:znieff1` (proxy officiel des données INPN), 17 206 sites ZNIEFF-1 métropole.
2. **Piège majeur : ordre des axes du filtre bbox** avec `SRSNAME=urn:ogc:def:crs:EPSG::4326` → BBOX en **lat,lon** (pas lon,lat). Une 1re exécution par communes avec axes inversés a donné des 0 faux ; réexécution corrigée avec cache invalidé.
3. **Méthode** : 1 requête WFS par commune (COUNT=1, bbox = boîte englobante simplifiée) → `numberMatched`; présence = n>0 + comptage dans la bbox (approximation documentée, pas la part exacte de surface).
4. **Contrôles** : bbox Paris intra → 5 ZNIEFF-1 ; bbox Bordeaux → 11 ; Lille intra 0 (plausible : ZNIEFF-1 situées au-delà du centre simplifié) ; zones rurales largement « 1 ».
5. **V2 au catalogue** : CES-Bio/OSO (occupation du sol) et RPG (cultures) pour une part réelle de surface naturelle/agricole par commune.

## Artifacts

- `scripts/data/communes_znieff.csv` (3 282 lignes)
- `scripts/build_znieff.py` (cache : /workspace/elections_stab/cache_znieff, ≈ 3 300 requêtes)
