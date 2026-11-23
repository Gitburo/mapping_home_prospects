# To-do list — données nécessaires au workflow

Description des briques de données à implémenter pour le pipeline
**ingestion → croisement → scoring → export**. Chaque entrée pointe vers sa fiche dans
[`references.md`](references.md) et vers son journal de vérification dans [`../checks/`](../checks/).

Légende : ☐ à faire · ◐ en cours · ☑ fait et vérifié

## Courant électoral (socle)

- [x] **REF-01** — Résultats municipales 2026, 1er tour (communes) — socle posé du classement politique. ☑ vérifié (cf. [`checks/`](../checks/))
- [x] **REF-02** — Résultats municipales 2026, 2e tour (communes + secteurs Paris/Lyon/Marseille) — tour décisif. ☑ vérifié
- [x] **REF-03** — Candidatures 1er tour (têtes de liste) — identification des maires. ☑ vérifié
- [ ] **REF-04** — Répertoire national des élus (RNE) — enrichissement des 820 maires (parti, mandats).
- [ ] **REF-05** — Historique électoral (présidentielles/législatives par bureau de vote) — dynamiques de terrain.

## Courant géographique

- [ ] **REF-06** — Admin Express (IGN) — contours des communes : densités, cartes, distances aux pôles.
- [ ] **REF-07** — QPV (quartiers prioritaires) et ZRR — typologie socio-géographique.
- [ ] **REF-08** — BPE (Base permanente des équipements) — services et équipements par commune.

## Courant économique

- [ ] **REF-09** — FILosofi (INSEE) — revenu médian, taux de pauvreté par commune.
- [ ] **REF-10** — DVF (DGFiP) — prix de vente, volumes de transactions via code INSEE.
- [ ] **REF-11** — Demande d'emploi / chômage local — dynamique de l'emploi.

## Courant démographique

- [ ] **REF-12** — Populations légales du recensement — évolution de population.
- [ ] **REF-13** — Pyramide des âges et ménages — profils d'habitants.
- [ ] **REF-14** — Parc de logement (RPLS / SIT@DEL2) — tension locative, part des propriétaires.

## Production

- [ ] Score composite (méthode décrite dans README §3) et calibrage des pondérations.
- [ ] Export automatique CSV + XLSX vers une branche `data/score-communes`.
