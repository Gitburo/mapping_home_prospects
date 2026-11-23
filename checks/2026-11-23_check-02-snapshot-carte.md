# Check 02 — Snapshot de la carte (génération + intégration web)

**Date :** 23 novembre 2026 · **Statut :** ✅ validé · **Périmètre :** France entière (géométries) + électoral ≥ 1 000 hab.

## Vérifications effectuées

1. **Géométries** : france-geojson (gregoiredavid, master) `communes-avec-outre-mer.geojson` — 35 357 communes chargées, simplification shapely (tolérance 0,002°, coordonnées arrondies à 5 décimales), snapshot final 22,8 Mo (compressé ~5 Mo par Vercel).
2. **Jointure électoral ↔ géométries** (clé code INSEE) : 3 267/3 282 appariées (99,5 %).
3. **Socle électoral** : CSV régénéré avec têtes de liste complétées pour **toutes** nuances (0 manquant, cf. check-01) + score électoral 0–100 (base par nuance, ajustée par la marge du vainqueur). PLM vérifiés : Grégoire (Paris), Payan (Marseille), Doucet (Lyon) bien portés.
4. **Non-appariées (15)** : communes nouvelles du fichier électoral (Orée d'Anjou, Porte des Pierres Dorées), Saint-Pierre-et-Miquelon et communes de Nouvelle-Calédonie (988xx) absentes du GeoJSON source — sans impact fonctionnel, à documenter.
5. **Grille de densité INSEE** (segments urbain/périurbain/rural) : URL INSEE en erreur 500 au 23/11/2026 → segments vides, script tolérant, à reprendre (TODO REF-15).
6. **Build web** : `npm run build` (Vite) OK — 35 357 features servies, vue choroplèthe score/orientation, filtres et fiche testés via `vite preview` (HTTP 200 sur `/` et `/data/communes.geojson`).

## Artifacts

- `apps/web/public/data/communes.geojson` (snapshot committé)
- `scripts/build_snapshot.py` (régénérable à la demande)
- `scripts/data/communes_electorat.csv` (3 282 lignes, 0 tête de liste manquante)
