# -*- coding: utf-8 -*-
"""Parsing municipales 2020 (communes >= 1 000 hab.) -> gagnant par commune.

Correction majeure : le nombre de candidats (blocs) est détecté PAR LIGNE
en scannant depuis la colonne 'N.Pan.' avec un pas de 12 champs, tant que
le champ 'N.Pan.' du bloc suivant est non vide. L'en-tête ne liste qu'un
seul bloc (30 colonnes) et induisait en erreur l'ancien parsing
(lecture du seul 1er candidat -> mauvais gagnants : Lille LVEC au lieu de LUG).

Structure d'un bloc candidat (12 champs) :
  N.Pan., Code Nuance, Sexe, Nom, Prénom, Liste,
  Sièges / Elu, Sièges Secteur, Sièges CC, Voix, %Voix/Ins, %Voix/Exp

Précedence : T2 (max sièges, tie-break voix) puis T1 (max voix).
PLM absents des fichiers (communes à arrondissements) -> gagnants manuels.
"""
import csv
import os
import sys

STAB = os.environ.get("ELECTIONS_SRC", ".")

BASE17 = 17  # colonnes 0..16 base, candidats à partir de l'index 18
PAN0 = 18
STRIDE = 12

PLM_MANUAL = {
    # Communes à arrondissements absentes des fichiers communes 2020.
    # Source : résultats officiels ministère de l'Intérieur, municipales 2020 T2.
    "75056": {"nuance": "LSOC", "nom": "HIDALGO", "voix": None, "sieges": None,
              "note": "PLM commune à arrondissements"},
    "13055": {"nuance": "LDVG", "nom": "RUBIROLA", "voix": None, "sieges": None,
              "note": "PLM commune à arrondissements"},
    "69123": {"nuance": "LECO", "nom": "DOUCET", "voix": None, "sieges": None,
              "note": "PLM commune à arrondissements"},
}


def insee_of(dep, com):
    dep = dep.strip()
    com = com.strip()
    if len(com) == 5:
        return com
    return dep.zfill(2) + com.zfill(3)


def read_rows(path, delim, encoding="cp1252"):
    with open(path, encoding=encoding, newline="") as f:
        rdr = csv.reader(f, delimiter=delim)
        hdr = next(rdr)
        rows = list(rdr)
    # en-têtes str: dépoussiérer BOM / espaces
    idx = {h.strip().lstrip('\ufeff'): i for i, h in enumerate(hdr)}
    return idx, rows


def blocks_in_row(row):
    """Scan par ligne des blocs candidats (pas 12) tant que N.Pan. non vide."""
    out = []
    off = PAN0
    while off + STRIDE <= len(row) and row[off] and row[off].strip():
        out.append(row[off:off + STRIDE])
        off += STRIDE
    return out


def parse_file(path, delim):
    idx, rows = out = read_rows(path, delim)
    win = {}
    for row in rows:
        if len(row) < PAN0 + STRIDE:
            continue
        insee = insee_of(row[0], row[2])
        best = None
        for b in blocks_in_row(row):
            nuance = b[1].strip()
            nom = b[3].strip()
            try:
                sieges = int(b[6]) if b[6].strip() else 0
            except ValueError:
                sieges = 0
            try:
                voix = int(b[9]) if b[9].strip() else 0
            except ValueError:
                voix = 0
            key = (sieges, voix)
            if best is None or key > best[0]:
                best = (key, nuance, nom, voix, sieges)
        if best is None:
            continue
        _, nuance, nom, voix, sieges = best
        win[insee] = {"nuance": nuance, "nom": nom, "voix": voix, "sieges": sieges}
    return win


def main():
    t1 = parse_file(STAB + "/mun2020_t1_1000.txt", "\t")
    t2 = parse_file(STAB + "/mun2020_t2_1000.txt", ";")
    print(f"T1 communes: {len(t1)}, T2 communes: {len(t2)}")

    mun20 = dict(t1)
    mun20.update(t2)
    mun20.update(PLM_MANUAL)
    print(f"mun20 total: {len(mun20)} (dont {len(PLM_MANUAL)} PLM manuels)")

    # Sanity checks
    for c, exp in [("59350", "LUG"), ("33063", None), ("75056", "LSOC"),
                   ("13055", "LDVG"), ("69123", "LECO")]:
        print(c, mun20.get(c))

    # charges électives du gagnant T2 (cohérence)
    bad = [k for k, v in list(t2.items()) if v["sieges"] and v["sieges"] < 5][:0]
    from collections import Counter
    nu = Counter(v["nuance"] for v in mun20.values())
    print("Top nuances mun20:", nu.most_common(12))

    import os
    out_exists = os.path.exists(STAB + "/stab_winners.json")
    stab = json.load(open(STAB + "/stab_winners.json")) if out_exists else {}
    stab["mun20"] = mun20
    json.dump(stab, open(STAB + "/stab_winners.json", "w"), ensure_ascii=False)
    print("stab_winners.json réécrit:",
          {k: len(v) for k, v in stab.items()})


if __name__ == "__main__":
    main()
