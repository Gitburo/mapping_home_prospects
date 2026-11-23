# Check 07 — Couche stabilité politique (2020 → 2024)

**Date :** 23 novembre 2026 · **Statut :** ✅ validé · **Périmètre :** 3 282 communes (socle ≥ 1 000 hab.)

## Vérifications effectuées

1. **Bug majeur corrigé (parsing municipales 2020)** : l'en-tête du fichier ministère de l'Intérieur ne liste qu'un seul bloc candidat ; l'ancien parsing lisait donc le seul 1er candidat et donnait des gagnants faux (Lille « LVEC » au lieu de LUG). Le nouveau parsing (`scripts/parse_mun2020.py`) scanne les blocs **par ligne** (pas de 12 champs depuis « N.Pan. », tant que N.Pan. est non vide) sur T1 (onglet, cp1252) et T2 (« ; », cp1252). Précédence T2 (max sièges, tie-break voix) puis T1 (max voix).
   - Contrôles : Lille → LUG/AUBRY (43 si.), Bordeaux → LUG/HURMIC (48 si.), Versailles → LDVD, Saint-Denis → LDVG.
2. **PLM (Paris/Lyon/Marseille)** absents des fichiers « communes » (arrondissements) : gagnants manuels injectés — Paris 75056 LSOC/Hidalgo, Marseille 13055 LDVG/Rubirola, Lyon 69123 LECO/Doucet (résultats officiels T2 2020).
3. **Total : 9 989 fichiers + 3 PLM = 9 992 nuances gagnantes** ; 1 429 communes au T2.
4. **4 scrutins croisés** par commune : mun20 (nuance→bloc), prés22 T1 (candidat 1er + bloc), lég22 (circonscription), lég24 (député élu). Clé circo = dep-pad + ordre circo agrégée de la prés.
5. **Concordance avec l'orientation 2026** : 96 communes 4/4, 173 3/4, 178 2/4, 571 1/4, 2 264 0/4 (majorité non cadrée LNC dominante hors grandes communes — caveat documenté).
6. **Caveat** : LNC (liste non cadrée), DIV, REG → bloc « autre/div », non compté comme alignement.

## Artifacts

- `scripts/data/communes_stabilite.csv` (3 282 lignes)
- `scripts/parse_mun2020.py`, `scripts/build_stabilite.py`
- Fichiers sources bruts : ministère de l'Intérieur (data.gouv), municipales 2020 communes ≥ 1 000 hab.
