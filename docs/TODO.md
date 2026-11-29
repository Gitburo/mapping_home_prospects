# To-do list — données nécessaires au workflow

Description des briques de données à implémenter pour le pipeline
**ingestion → croisement → scoring → export**. Chaque entrée pointe vers sa fiche dans
[`references.md`](references.md) et vers son journal de vérification dans [`../checks/`](../checks/).

Légende : ☐ à faire · ◐ en cours · ☑ fait et vérifié

## Courant électoral (socle)

- [x] **REF-01** — Résultats municipales 2026, 1er tour (communes) — socle posé du classement politique. ☑ vérifié (cf. [`checks/`](../checks/))
- [x] **REF-02** — Résultats municipales 2026, 2e tour (communes + secteurs Paris/Lyon/Marseille) — tour décisif. ☑ vérifié
- [x] **REF-03** — Candidatures 1er tour (têtes de liste) — identification des maires. ☑ vérifié
- [ ] **REF-04** — Répertoire national des élus (RNE) — enrichissement des maires des communes cartographiées (parti, mandats).
- [x] **REF-05** — Présidentielle 2022 + députés législatives 2024 (couches communes/circonscriptions) — indicateur de **stabilité politique** (municipales 2020 + prés. 2022 + lég. 2022 + lég. 2024, 4 scrutins, rien avant 2020). ☑ vérifié (cf. check-07)

## Courant géographique

- [◐] **REF-06** — Admin Express (IGN) — contours des communes : géométries simplifiées intégrées au snapshot (choroplèthe ~35k communes) ; densités et distances aux pôles : restants.
- [ ] **REF-07** — QPV (quartiers prioritaires) et ZRR — typologie socio-géographique.
- [ ] **REF-08** — BPE (Base permanente des équipements) — services et équipements par commune.

- [◐] **REF-15** — Découpages urbain/périurbain/rural (grille de densité INSEE) — code intégré ; source INSEE en erreur 500 au moment du check-02, à régénérer.

## Couche risques / climat / végétation (spec v1)

- [x] **REF-16** — Géorisques (BRGM, API v1) — sismique, radon, RGA, argiles BRGM/ClimaScore, GASPAR (risques + PPRn), cat'Nat, BDIFF incendies → score 0–100 « risque faible ». ☑ vérifié (cf. check-08)
- [x] **REF-17** — Climat & hygrométrie — normales mensuelles et annuelles 1991-2020 vs 1961-1990 par commune (TDN/TX moyennes et précipitations, source weatheo/CODELIO dérivé Météo-France). Hygrométrie relative : non disponible dans le jeu, à reprendre (voir check-09).
- [◐] **REF-18** — Végétation & biodiversité — ZNIEFF-1 (INPN/MNHN via WFS IGN) : présence/count par commune ✔ (cf. check-10) ; forêt : taux de boisement communal + surface forestière + composition feuillus/conifères/mixtes (Inventaire forestier IGN, `taux_boisement_communal`) et essences dominantes (BD Forêt® v2, `formation_vegetale`, intersections communes) via `build_forets.py` ✔ ; CES-Bio/OSO raster 2023 (parts de surface par poste : naturel, artificialisé, cultures, prairies, forêt, vergers/vignes, landes, eau — `build_oso.py`) et RPG 2025 (parts de cultures déclarées, `build_rpg.py`) intégrés en fiche + tooltip, sans changement de scoring ✔ ; restants : densités/distances aux espaces naturels (REF-06), intégration du végétal dans le sous-score (à l'étude).

## Courant mobilité (spec v1)

- [x] **REF-21** — Horaires SNCF national (GTFS « Réseau SNCF TGV, Intercités et TER », transport.data.gouv.fr) — graphe ferroviaire (gares parentes, trains seuls) → temps de parcours embarqués + isochrones côté client. ☑ vérifié (Lyon 1:56, Lille 1:03, Rennes 1:25, Strasbourg 1:43)

## Courant économique

- [ ] **REF-09** — FILosofi (INSEE) — revenu médian, taux de pauvreté par commune.
- [x] **REF-10** — DVF (DGFiP) — prix médian au m² par millésime annuel exploitable (≥ 5 ventes), volume de ventes, TCAM d'évolution (aucune médiane pluriannuelle : prix trop fluctuants). ☑ vérifié (Paris 10 286 €/m² 2025, Lyon 4 633, Bordeaux 4 694).
- [ ] **REF-11** — Demande d'emploi / chômage local — dynamique de l'emploi.

## Courant démographique

- [◐] **REF-12** — Populations légales du recensement — population + centre administratif intégrés via geo.api.gouv.fr (diffusion INSEE) ; évolution intercensitaire et pyramide : restants.
- [ ] **REF-13** — Pyramide des âges et ménages — profils d'habitants.
- [ ] **REF-14** — Parc de logement (RPLS / SIT@DEL2) — tension locative, part des propriétaires.

## Production

- [x] Score composite calculé côté application via **réglettes interactives** (pondérations + filtres, aucun seuil figé) — à calibrer avec les retours d'usage.
- [ ] Régénération planifiée du snapshot (workflow Mistral ou cron : scripts de couches → `build_snapshot.py` → commit/push → redéploiement).
