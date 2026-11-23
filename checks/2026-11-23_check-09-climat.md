# Check 09 — Couche climat & hygrométrie

**Date :** 23 novembre 2026 · **Statut :** ✅ validé (hygrométrie à reprendre) · **Périmètre :** 34 734 communes (source) / 3 282 (socle)

## Vérifications effectuées

1. **Source** : jeu weatheo/CODELIO « données climatologiques par commune » (tiré de Météo-France, licence ouverte) — 34 734 communes, 13 lignes/commune (12 mois + ligne `annual`).
2. **Agrégation** : la ligne `annual` contient directement moyennes annuelles et évolutions → utilisées telles quelles ; t_jan / t_jul extraits des lignes mensuelles 1 et 7 ; URL de fiche weatheo conservée par commune (lien dans la fiche UI).
3. **Contrôles** : Lille 10,8 °C / 769 mm ; Bordeaux 13,8 °C / 826 mm ; Paris 11,7 °C / 734 mm (plausibles vs normales publiées) ; évolutions positives (changement climatique) partout ou presque.
4. **Non couvert** : humidité relative renvoie à station Météo-France non résolue en v1 → reprise TO-DO (REF-17).

## Artifacts

- `scripts/data/communes_climat.csv` (34 734 lignes, 9 colonnes)
- `scripts/build_climat.py`
