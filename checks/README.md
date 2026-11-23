# Journalisation des checks de la to-do list

Un fichier par vérification, nommé `AAAA-MM-JJ_check-NN-objet.md`. Traçabilité :
chaque check confirme (ou infirme) un bloc de données de [`docs/TODO.md`](../docs/TODO.md) et signale
les anomalies observées avant intégration au workflow.

| N° | Date | Objet | Référence données | Statut |
|---|---|---|---|---|
| 01 | 2026-11-23 | Données électorales municipales 2026 | REF-01 / REF-02 / REF-03 | ✅ validé |
| 02 | 2026-11-23 | Snapshot carte (géométries + socle électoral + build web) | REF-01/03 + france-geojson | ✅ validé |
| 07 | 2026-11-23 | Stabilité politique (mun2020 corrigé + prés22 + lég22 + lég24) | REF-05 | ✅ validé |
| 08 | 2026-11-23 | Géorisques (API v1 + ClimaScore) | REF-16 | ✅ validé |
| 09 | 2026-11-23 | Climat & hygrométrie (weatheo/CODELIO) | REF-17 | ✅ validé (hygrométrie à reprendre) |
| 10 | 2026-11-23 | Végétation (ZNIEFF-1 via WFS IGN/GeoPF) | REF-18 (partie ZNIEFF) | ✅ validé (proxy) |
