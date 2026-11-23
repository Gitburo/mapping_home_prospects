# -*- coding: utf-8 -*-
"""Couche climat par commune depuis le CSV CODELIO/weatheo (données
publiques dérivées de Météo-France, licence ouverte), fichier mensuel
1961-1990 vs 1991-2020.

Sortie : scripts/data/communes_climat.csv
  insee, t_ann (°C an 1991-2020), t_shift (écart 1961-90 -> 1991-2020, °C),
  precip_ann (mm/ an), precip_shift_pct, t_moyenne (°C du mois le plus
  froid jan), t_juillet (°C du mois le plus chaud juil)
"""
import csv
import os
from collections import defaultdict

SRC = os.environ.get("CLIMAT_SRC", "/tmp/layers/climat_communes.csv")
OUT = os.path.join(os.environ.get("MHP_REPO", os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "scripts", "data", "communes_climat.csv")


def main():
    comm = defaultdict(list)
    with open(SRC, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            comm[row["code"]].append(row)
    print("Communes:", len(comm))

    out = []
    for code, rows in comm.items():
        if not rows:
            continue
        name = rows[0]["name"]
        ann = next((r for r in rows if r["month"] == "annual"), None)
        bym = {int(r["month"]): r for r in rows if r["month"] != "annual" and r["month"].strip().isdigit()}
        if ann:
            t_ann = float(ann["tmean_1991_2020_c"])
            t_shift = float(ann["tmean_shift_c"])
            p_ann = float(ann["precip_1991_2020_mm"])
            p_shift = float(ann["precip_shift_pct"])
        else:
            moons = list(bym.values())
            if not moons:
                continue
            t_ann = sum(float(r["tmean_1991_2020_c"]) for r in moons) / len(moons)
            t_shift = sum(float(r["tmean_shift_c"]) for r in moons) / len(moons)
            p_ann = sum(float(r["precip_1991_2020_mm"]) for r in moons)
            p_shift = sum(float(r["precip_shift_pct"]) * float(r["precip_1991_2020_mm"]) for r in moons) / max(p_ann, 1e-9)
        t_jan = float(bym[1]["tmean_1991_2020_c"]) if 1 in bym else ""
        t_jul = float(bym[7]["tmean_1991_2020_c"]) if 7 in bym else ""
        out.append({
            "insee": code, "nom": name,
            "t_ann": round(t_ann, 1), "t_shift": round(t_shift, 1),
            "precip_ann": round(p_ann, 0), "precip_shift_pct": round(p_shift, 1),
            "t_jan": t_jan, "t_jul": t_jul,
        })

    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    print("Écrit:", OUT, len(out))

    # sanity
    for c in ["59350", "33063", "75056"]:
        m = next((r for r in out if r["insee"] == c), None)
        if m:
            print(c, m["nom"], m["t_ann"], "°C", m["precip_ann"], "mm")


if __name__ == "__main__":
    main()
