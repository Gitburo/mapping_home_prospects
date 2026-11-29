# Fichier de référence — jeux de données

Fiche de chaque donnée listée dans [`TODO.md`](TODO.md). Clé de jointure universelle : **Code INSEE**.

## REF-01 · Résultats municipales 2026 – 1er tour (communes)
- **Source :** Ministère de l'Intérieur, dataset `elections-municipales-2026-resultats-du-premier-tour` (data.gouv.fr)
- **Format :** CSV `;` / UTF-8-sig, 34 836 lignes (~14 Mo)
- **Vérification :** cf. [`../checks/2026-11-23_check-01-donnees-electorales.md`](../checks/2026-11-23_check-01-donnees-electorales.md)
- **Note :** nuances politiques publiées uniquement pour les communes ≥ 1 000 hab.

## REF-02 · Résultats municipales 2026 – 2e tour (communes + secteurs PLM)
- **Source :** dataset `elections-municipales-2026-resultats-du-second-tour` (data.gouv.fr)
- **Format :** CSV `;` / UTF-8-sig — 1 526 communes communes + 29 secteurs (Paris 14, Marseille 8, Lyon 7)
- **Vérification :** cf. check-01
- **Note :** résultats citywide des PLM dans le fichier communes ; mairies confirmées (Grégoire, Payan, Doucet).

## REF-03 · Candidatures 1er tour (têtes de liste)
- **Source :** dataset `elections-municipales-2026-listes-candidates-au-premier-tour` (data.gouv.fr)
- **Format :** CSV `;` / UTF-8-sig, colonne `Tête de liste` = `OUI` (~145 Mo)
- **Clé :** (Code département, Code circonscription = code INSEE, Numéro de panneau)
- **Vérification :** cf. check-01 (580 têtes de liste complétées)

## REF-04 · Répertoire national des élus (RNE)
- **Source :** data.gouv.fr, jeu `repertoire-national-des-elus`
- **Format :** CSV / JSON, mis à jour régulièrement
- **Usage :** parti d'appartenance, mandats, date de naissance.

## REF-05 · Historique électoral par bureau de vote
- **Source :** préfectures / précédents datasets du ministère (présidentielles 2022, législatives 2024)
- **Usage :** trajectoires politiques, mobilisation.

## REF-06 · Admin Express (IGN) — INTÉGRÉ (partiel)
- **Source :** data.gouv.fr, jeu `admin-express` (IGN) ; géométries communales utilisées par le snapshot (`communes-avec-outre-mer.geojson`, simplification shapely, 35 357 features ~30 Mo).
- **Format :** GeoPackage/Shapefile, clé `code INSEE`
- **Usage :** contours communes, cartes (choroplèthe) ; surfaces, densité, distances aux pôles : restants.

## REF-07 · QPV et ZRR
- **Source :** data.gouv.fr, jeu `quartiers-prioritaires-de-la-politique-de-la-ville` (ANCT) ; ZRR (INSEE)
- **Usage :** typologie socio-géographique de la commune.

## REF-08 · Base permanente des équipements (BPE)
- **Source :** INSEE, Jeu `base-permanente-des-equipements`
- **Usage :** commerce, santé, enseignement par commune (attractivité).

## REF-09 · FILosofi (revenus et pauvreté)
- **Source :** INSEE, jeu `filosofi` (grille communale de la dernière année disponible)
- **Champs utiles :** médiane du niveau de vie, taux de pauvreté, Gini.
- **Usage :** revenu médian des communes du score.

## REF-10 · DVF (Demandes de valeurs foncières) — INTÉGRÉ
- **Source :** DGFiP via data.gouv.fr, jeu `demandes-de-valeurs-foncieres` ; exports statiques géoréférencés `https://files.data.gouv.fr/geo-dvf/latest/csv/ANNEE/full.csv.gz` (2021-2025, ~92-130 Mo gz par millésime, aussi disponibles par département). Les API historiques (api.cquest.org/dvf, apimobile.dvf.etalab.gouv.fr) sont hors service.
- **Champs utilisés :** nature_mutation, valeur_fonciere, surface_reelle_bati, type_local, code_commune.
- **Règles de calcul :** ventes seules (`nature_mutation=Vente`), maisons/appartements, surface réelle bâtie ≥ 9 m², valeur > 1 000 € ; arrondissements PLM rattachés à la commune mère (75056, 69123, 13055) ; un millésime annuel n'est exploitable qu'avec ≥ 5 ventes.
- **Indicateur évolution :** volontairement AUCUNE médiane pluriannuelle (les prix fluctuent trop pour qu'un lissage sur toute la période soit fiable). À la place : TCAM (%/an) entre le premier et le dernier millésime exploitables de la fenêtre (2021-2025 par défaut).
- **Sorties :** `scripts/data/communes_dvf.csv` (prix médian du dernier millésime + déclinaison maisons/appartements, volume, TCAM, fenêtre) fusionné dans le snapshot (dvn, dvan, dvp, dvpm, dvpa, dvad, dvpd, dve, dvper).
- **Limites :** millésime 2025 partiel (export du 18 mai 2026) ; terrains nus exclus ; petites communes sous le seuil de 5 ventes/an sans prix.

## REF-11 · Demande d'emploi / chômage local
- **Source :** France Travail via data.gouv, INSEE (taux de chômage communal)
- **Usage :** dynamique de l'emploi dans le scoring.

## REF-12 · Populations légales du recensement — INTÉGRÉ (partiel)
- **Source :** API geo.api.gouv.fr (diffusion INSEE) : population légale + centre administratif par commune, une requête pour toute la France ; réponse mise en cache (`scripts/.cache/communes_geoapi.json`)
- **Champs conservés :** population, lat, lon (centre)
- **Usage :** filtres démographiques (population min/max) de la carte ; évolution intercensitaire : restant (INSEE série intercensitaire).

## REF-13 · Pyramide des âges et ménages
- **Source :** INSEE (recensement, IRIS communal)
- **Usage :** âge médian, taille des ménages, part des ménages propriétaires.

## REF-14 · Parc de logement (RPLS / SIT@DEL2)
- **Source :** data.gouv (`repertoire-des-logements-locatifs-des-bailleurs-sociaux`), SIT@DEL2 (DGALN)
- **Usage :** part de logement social, tension locative.

## REF-15 · Segmentation urbain / périurbain / rural
- **Source :** INSEE (unité urbaine 2020, aires d'attraction des villes 2020, grille de densité)
- **Usage :** filtre de segment des communes sur la carte.

## REF-16 · Géorisques (BRGM) — INTÉGRÉ
- **Source :** API publique https://www.georisques.gouv.fr/api/v1/ (OpenAPI v3 publiée, ~5 req/s, pas de jeton ; les endpoints v2 exigent un jeton gratuit -> non utilisés)
  - `zonage_sismique` (batch ≤ 10 codes), `radon`, `gaspar/risques`, `gaspar/pprn`, `rga?latlon=lon,lat`
  - couches dérivées ClimaScore (argiles BRGM / GASPAR cat'Nat / BDIFF incendies) déjà structurées par commune
- **Pièges :** batch renvoyant seulement les 10 derniers codes (API tronque à 10) ; Paris (75056) absent, arrondissements 75101+ ; WMS/WFS bloqués en sandbox, HTTP OK.
- **Usage :** score géorisques 0-100 (« risque faible ») + détail affiché dans la fiche ; fiche officielle par commune : https://www.georisques.gouv.fr/mes-risques/connaitre-les-risques-pres-de-chez-moi/rapport?code_insee=INSEE

## REF-19 · Climat par commune (weatheo/CODELIO) — INTÉGRÉ
- **Source :** https://weatheo.com (jeu ouvert « données climatologiques par commune », dérivé Météo-France, licence ouverte) — CSV mensuel + annuel 1961-1990 vs 1991-2020 (T° moyenne, précipitations, évolutions)
- **Champs conservés :** t_ann, t_shift, precip_ann, precip_shift_pct, t_jan, t_jul + URL de fiche par commune
- **Usage :** sous-score climat (réglette « température idéale ») + filtres de fourchette T°/précipitations.

## REF-20 · ZNIEFF de type 1 (INPN/MNHN via GeoPF/IGN) — INTÉGRÉ
- **Source :** WFS https://data.geopf.fr/wfs/ows couche `patrinat_znieff1:znieff1` (proxy du shapefile INPN, 403 en sandbox)
- **Piège :** ordre des axes BBOX = lat,lon (URN EPSG::4326) — pas lon,lat.
- **Usage :** présence de ZNIEFF de type 1 (bbox de la commune, approximation géométrie simplifiée) → sous-score végétation + filtre « exiger ZNIEFF-1 ».

## REF-21 · Horaires SNCF national (TGV, Intercités, TER) — INTÉGRÉ
- **Source :** GTFS « Réseau SNCF TGV, Intercités et TER » (transport.data.gouv.fr, SNCF Voyageurs, licence ODbL) : https://eu.ftp.opendatasoft.com/sncf/plandata/Export_OpenData_SNCF_GTFS_NewTripId.zip (~5,5 Mo compressé, ~85 Mo décompressé)
- **Pièges :** dates AAAAMMJJ sans tirets (`calendar_dates.txt` seul, pas de calendar.txt) ; ne garder que `route_type=2` (les cars TER sont `route_type=3`) ; agréger les quais par `parent_station` avant de construire les arêtes (sinon une gare multi-quais n'est pas traversable) ; utiliser les lignes `location_type=1` pour le nommage des gares.
- **Sorties :** `apps/web/public/data/reseau_train.json` (graphe ~0,6 Mo : stations, arêtes, gares parisiennes → Dijkstra + isochrones côté client, origine quelconque) et `scripts/data/communes_train.csv` (gare de proximité, temps depuis Paris, accès km).
- **Limites :** temps embarqués uniquement (attente/correspondance non comptées) ; accès gare estimé à vol d'oiseau ×1,3 à 50 km/h + 10 min ; couverture francilienne partielle (toutes les stations RER/Transilien de proximité ne sont pas dans le GTFS national).

## REF-17 · Climat & hygrométrie (Météo-France)
- **Source :** Météo-France ouvertes — données climatologiques de base (RR, TN, TX, HU), normales 1991–2020 ; assoc stations→commune
- **Usage :** grille « climat doux/humidité » 0–100 (20 % du score).

## REF-18 · Végétation & biodiversité — INTÉGRÉ (forêt + ZNIEFF + OSO + RPG)
- **Sources intégrées :**
  - ZNIEFF-1 (INPN/MNHN via WFS GeoPF/IGN) : présence + nombre de sites par commune (cf. check-10).
  - Forêt — `taux_boisement_communal` (Observatoire des forêts / Inventaire forestier IGN, WFS GeoPF) : surface forestière (ha), taux de boisement (%), composition feuillus / conifères / mixtes / sans couvert (ha), millésime photo (`annee_pva`) — 31 675 communes métropole + Corse ; trou source : dpts 01 et 07 absents de la table.
  - Forêt — BD Forêt® v2, couche `LANDCOVER.FORESTINVENTORY.V2:formation_vegetale` (WFS GeoPF/IGN) : formations forestières (codes FF*/FO*, ≥ 0,5 ha) décrites par type (`tfv`) et essence prépondérante ; intersection avec la géométrie (simplifiée) des communes, surfaces recalculées en Lambert-93 → essences dominantes (top 3, part des surfaces forestières) — hexagone + Corse, DROM non couverts.
- **Script :** `scripts/build_forets.py` (cache/reprise `cache_forets/`, WFS plafonné à 20 000 features : pagination par département, CQL `dpt='xx'`) → `scripts/data/communes_forets.csv` (14 colonnes `foret_*`).
- **Repli :** pour les communes sans taux officiel (01, 07) : taux estimé = surface BD Forêt v2 intersectée / surface communale officielle (geo.api.gouv.fr), sans millésime photo.
- **Résultat :** 3 282 communes traitées ; 3 162 avec un taux de boisement (3 011 officiels + 151 estimés), 3 127 avec essences dominantes. Exemples vérifiés : Ollainville (91) 33 % — Feuillus 65,6 %, Chênes décidus 27,0 % ; Barcelonnette (04) 56 %, 938,6 ha — Pin sylvestre 44,8 % ; Paris 10 % (bois) — Feuillus 97,6 %.
- **Usage :** fiche commune section « Forêt (Inventaire forestier · BD Forêt v2) » + ligne tooltip « Forêt : x % — essence ». Le sous-score végétation reste fondé sur la présence ZNIEFF-1 (pondération 15 %) ; l'intégration du taux de boisement dans le score est à l'étude.
- **Occupation du sol — CES-Bio/THEIA OSO 2023** (entrepot.recherche.data.gouv.fr, doi:10.57745/UZ2NJ7, raster 10 m Lambert-93, licence Ouverte) : nomenclature 24 postes agrégée en 8 groupes — artificialisé (classes 1-4), cultures (5-12), prairies (13), vergers/vignes/serres (14-15+24), forêt (16-17), pelouses/landes ligneuses (18-19), eau/minéral/plages/neige (20-23) ; « naturelle » = forêt + prairies + landes + eau. Statistique zonale par commune (`geometry_mask` + décompte de pixels, `scripts/build_oso.py`, cache/reprise `cache_oso/`) → `scripts/data/communes_oso.csv` (`oso_art`, `oso_cul`, `oso_pra`, `oso_vvg`, `oso_for`, `oso_plo`, `oso_eau`, `oso_nat`). Résultat : 3 162/3 282 communes couvertes (métropole ; DROM hors emprise raster → ligne « n/d »). Cohérence : Ollainville (91) somme 99,9 % ; Paris artificialisé 79,9 % ; écart médian forêt OSO vs Inventaire forestier 5,2 pts (3 088 communes, géométries simplifiées + millésimes différents).
- **Cultures déclarées — RPG 2025** (Registre Parcellaire Graphique, IGN/Ministère de l'Agriculture, WFS GeoPF `IGNF_RPG_GRANDES-CATEGORIES-PARCELLES_2025:grandes_categories_parcelles`, licence Ouverte) : par commune, bbox paginée (COUNT 1000), parcelles entièrement contenues comptées via leur surface déclarée (`surf_parc`, ha), parcelles à cheval intersectées et recalculées en Lambert-93 ; part agricole rapportée à la surface communale officielle (geo.api.gouv.fr) ; top 3 des groupes de culture (légende WFS `RPG.LATEST:codes_cultures` : 1 blé tendre, 2 maïs, 18 prairies permanentes, 17 estives et landes, 21 vignes, 20 vergers…). `scripts/build_rpg.py` (cache/reprise `cache_rpg/`, DROM exclus — millésime métropole) → `scripts/data/communes_rpg.csv` (`rpg_ha`, `rpg_pct`, top 3 groupes + %). Résultat : 3 162/3 282 communes avec parcelles déclarées (120 vides : DROM + 2 communes hors snapshot) ; médiane 27,4 % de la commune en surface agricole ; maximum 104,3 % (généralement < 100 %, excès dus aux géométries simplifiées) ; exemple Arles (13) 44 096 ha (58,3 %) — Estives et landes 29,2 %.
- **Usage (OSO + RPG) :** fiche commune sections « Occupation du sol (CES-Bio/THEIA OSO 2023) » et « Cultures déclarées (RPG 2025) » + lignes tooltip « Nature : x % · Artificialisé : y % (OSO) » et « Agriculture : z % (RPG) ». Sans effet sur le scoring (validé).
- **Restants :** densités/distances aux espaces naturels (REF-06).
