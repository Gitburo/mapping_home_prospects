# Check 08 — Couche géorisques (API v1 + ClimaScore)

**Date :** 23 novembre 2026 · **Statut :** ✅ validé · **Périmètre :** 3 282 communes

## Vérifications effectuées

1. **API v1 publique** (pas de jeton, OpenAPI v3 publiée) : `zonage_sismique`, `radon`, `gaspar/risques` batchés ; `gaspar/pprn` et `rga` unitaires (concurrence 6, throttle ~4,5 req/s, cache disque reprise).
2. **Le batch des endpoints sismique/radon tronque la liste à 10 codes** (renvoie seulement 10 des 20 demandés, ordre inverse) → batch réduit à 10, 2e passe complète (1640→3282 sismique, 1558→3282 radon).
3. **Paris (75056) absent de GASPAR** (arrondissements 75101+ aux seuils) : valeurs injectées manuellement (sismicité 1 très faible, radon catégorie 1, RGA « nulle »), noté dans scripts/fetch_georisques.py.
4. **Complétude finale** : sismique 3 282 (3 273 + Paris injecté… refait), radon 3 282, rga 2 633, argiles ClimaScore 3 147, ppn 3 282, catNat 3 267, incendies 1 424, score géorisques 3 282 (3 273 + Paris).
5. **Contrôles de bon sens** : Lille 84,5/100 (zone 2, radon 1, RGA moyenne, 1 cat'Nat/10 a.), Bordeaux 59,2 (argiles fortes, 7 cat'Nat/10 a.), Paris 91,0 (argiles nulles). Répartition 0→100 continue, médiane ≈ 71.
6. Fiche commentaire officielle par commune vérifiée : https://www.georisques.gouv.fr/mes-risques/connaitre-les-risques-pres-de-chez-moi/rapport?code_insee=INSEE (slug exact « mes-risques/connaitre-les-risques-pres-de-chez-moi », les autres slugs renvoyaient 404).

## Artifacts

- `scripts/data/communes_georisques.csv` (3 282 lignes, 18 colonnes)
- `scripts/fetch_georisques.py` (cache : /workspace/elections_stab/cache_georisques)
