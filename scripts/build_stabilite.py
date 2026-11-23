# -*- coding: utf-8 -*-
"""Couche stabilité politique par commune (2020+, conformément à la demande
utilisateur : aucun scrut avant 2020).

4 checks comparés à l'orientation municipale 2026 :
  1. mun20   : municipales 2020 (nuance gagnante -> bloc gauche/centre/...)
  2. pres22  : présidentielle 2022 T1 (candidat arrivé 1er dans la commune)
  3. leg22   : législatives 2022 T2 (nuance gagnante de la circonscription)
  4. leg24   : législatives 2024 (nuance du député élu, T2 sinon T1)

Sortie : scripts/data/communes_stabilite.csv
  insee, mun20_nuance, mun20_bloc, pres22_cand, pres22_bloc, pres22_pct,
  leg22_nuance, leg22_bloc, leg24_nuance, leg24_bloc, dep_circo,
  stab_matches (0-4), stab_pct (0-100)

Caveat documenté : LNC (liste non cadrée) domine les communes < ~10 000 hab
en 2020 -> bloc 'autre/div' considéré comme non-match.
"""
import csv
import os
import sys

REPO = os.environ.get("MHP_REPO", os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
STAB = os.environ.get("ELECTIONS_SRC", ".")

# Nuances -> blocs (statut §3)
BLOC = {}
for n in ["LFI", "PCF", "LCOM", "LUG", "LSOC", "LDVG", "LECO", "LVEC",
          "RDG", "PRG", "EXG", "NUP", "UG", "DVG"]:
    BLOC[n] = "gauche"
for n in ["ENS", "REM", "MODEM", "HOR", "UDI", "UC", "LREM", "LMDM",
          "LDVC", "DVC", "LUDI", "LUC", "LTD"]:
    BLOC[n] = "centre"
for n in ["LR", "LLR", "LDVD", "LUD", "DVD"]:
    BLOC[n] = "droite"
for n in ["RN", "LRN", "LEXD", "LUXD", "UXD", "EXD"]:
    BLOC[n] = "extrême droite"
for n in ["DIV", "LDIV", "LNC", "REG", "POL", "DSV", "UED", "LEC"]:
    BLOC[n] = "autre/div"

# Présidentielle 2022 T1 : candidat -> bloc
PRES_BLOC = {}
for c in ["MÉLENCHON", "ROUSSEL", "HIDALGO", "JADOT", "POUTOU", "ARTHAUD"]:
    PRES_BLOC[c] = "gauche"
PRES_BLOC["MACRON"] = "centre"
PRES_BLOC["PÉCRESSE"] = "droite"
PRES_BLOC["DUPONT-AIGNAN"] = "droite"
PRES_BLOC["LE PEN"] = "extrême droite"
PRES_BLOC["ZEMMOUR"] = "extrême droite"
PRES_BLOC["LASSALLE"] = "autre/div"


def nuance_bloc(n):
    if not n:
        return ""
    n = n.strip().upper()
    return BLOC.get(n, "autre/div")


def main():
    stab = json.load(open(f"{STAB}/stab_winners.json"))
    leg22 = {k: v for k, v in stab["leg22"].items()}
    leg24 = {k: v for k, v in stab["leg24"].items()}
    mun20 = stab["mun20"]
    pres22 = json.load(open(f"{STAB}/pres22_t1_communes.json"))

    with open(f"{REPO}/scripts/data/communes_electorat.csv", encoding="utf-8") as f:
        elect = list(csv.DictReader(f))

    out = []
    for r in elect:
        insee = r["insee"]
        orient26 = r["orientation"]  # 'gauche' | 'extrême droite' | 'droite/centre' | 'autre/div'
        m20 = mun20.get(insee)
        m20_nu = m20["nuance"] if m20 else ""
        m20_bl = nuance_bloc(m20_nu)

        p22 = pres22.get(insee)
        p22_cand = p22["cand"] if p22 else ""
        p22_bl = p22["bloc"] if p22 else (PRES_BLOC.get(p22_cand, "autre/div") if p22_cand else "")
        p22_pct = p22["pct"] if p22 else ""
        circo = (p22["circo"] if p22 else "")
        dep = r["dep"]
        ckey = dep.zfill(2) + "-" + circo.zfill(3)

        l22_nu = leg22.get(ckey, "")
        l22_bl = nuance_bloc(l22_nu)
        l24_nu = leg24.get(ckey, "")
        l24_bl = nuance_bloc(l24_nu)

        checks = [m20_bl, p22_bl, l22_bl, l24_bl]
        matches = sum(1 for b in checks if b and b == orient26)
        known = sum(1 for b in checks if b and b not in ("autre/div",))

        out.append({
            "insee": insee,
            "mun20_nuance": m20_nu, "mun20_bloc": m20_bl,
            "pres22_cand": p22_cand, "pres22_bloc": p22_bl, "pres22_pct": p22_pct,
            "leg22_nuance": l22_nu, "leg22_bloc": l22_bl,
            "leg24_nuance": l24_nu, "leg24_bloc": l24_bl,
            "dep_circo": ckey,
            "stab_matches": matches, "stab_known": known,
            "stab_pct": round(100 * matches / known, 1) if known else "",
        })

    path = f"{REPO}/scripts/data/communes_stabilite.csv"
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)

    from collections import Counter
    mf = Counter(r["stab_matches"] for r in out)
    print("Répartition stab_matches:", sorted(mf.items()))
    # cohérence gauche 2026 avec stabilité
    g = [r for r in out if r["mun20_bloc"] == "gauche"]
    print("mun20 bloc gauche:", len(g), "| orient26 gauche:",
          sum(1 for r in out if r["stab_matches"] >= 0 and True))
    # exemples
    for i in ["59350", "33063", "75056"]:
        m = next((r for r in out if r["insee"] == i), None)
        if m:
            print(i, m["dep_circo"], "mun20:", m["mun20_nuance"], "pres22:", m["pres22_cand"],
                  "leg22:", m["leg22_nuance"], "leg24:", m["leg24_nuance"],
                  "stab:", m["stab_matches"])


if __name__ == "__main__":
    main()
