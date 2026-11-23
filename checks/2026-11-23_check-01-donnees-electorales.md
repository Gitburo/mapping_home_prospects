# Check 01 — Données électorales municipales 2026 (REF-01, REF-02, REF-03)

**Date :** 23 novembre 2026 · **Statut :** ✅ validé · **Périmètre :** communes ≥ 1 000 hab.

## Vérifications effectuées

1. **Réplication de la méthodologie de référence** (Le Grand Continent, 25/03/2026) sur les nuances officielles :
   - RN + alliés d'extrême droite : **59 communes** (LRN 42 + LEXD 6 + LUXD 11) → identique à la source ;
   - gauche radicale ou fusion impliquant la gauche radicale : **33 communes** (7 LFI + 19 PCF + 7 fusions) → identique.
2. **Détermination du gagnant** : liste au plus de sièges au conseil municipal, à égalité le plus de voix, au tour décisif (2e tour si existant — 1 526 communes, sinon 1er tour).
3. **Cohérence PLM** :
   - Paris : liste LUG « Paris Est À Vous ! » 50,52 % (103 sièges), maire Emmanuel Grégoire (confirmé Wikipedia/Conseil de Paris du 29/03/2026) ;
   - Marseille : listes LUG Printemps marseillais / Pour Marseille 54,34 %, 6 secteurs gagnés sur 8, maire Benoît Payan ;
   - Lyon : liste LDVG « Pour vivre Lyon » 50,67 % (46 sièges), maire Grégory Doucet (réélu).
4. **Têtes de liste** : 580 noms manquants (vainqueurs du 1er tour) complétés depuis REF-03 — taux de complétion 100 %.
5. **Résultat agrégé** : 820 municipalités de gauche / extrême gauche (599 LDVG, 142 LUG, 41 LSOC, 19 LCOM, 9 LECO, 7 LFI, 3 LVEC) ; 580 élues au 1er tour, 240 au 2e tour.

## Anomalies et limites relevées

- Le ministère ne publie **aucune nuance pour les communes < 1 000 hab.** : elles sont hors périmètre (limité documentée dans le classeur et le README).
- Nuances non positionnées volontairement exclues : LDIV (divers), LREG (régionalistes).
- Un fichier de candidatures utilise le libellé « Code circonscription » pour porter le **code INSEE commune** (piège de jointure).

## Artifacts

- `municipalites_gauche_2026.xlsx` (820 lignes + 33 communes de gauche radicale + méthodologie)
- `municipalites_gauche_2026_resume.csv` (820 lignes)
- Codex sources : `elections-municipales-2026-resultats-du-premier-tour`, `...-du-second-tour`, `...-listes-candidates-au-premier-tour` (data.gouv.fr)
