#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""地価公示点の最寄り駅距離と価格の関係 (n=30).
入力: chika_2025.csv, stations_iwata.csv
方式: haversine最寄り駅距離(km) + Pearson r(価格×距離)。因果の断定なし。
出力: chika_station.csv (std_no,price,station,dist_km)
再現: python station_dist.py
"""
import csv, math, pathlib

import sys
BASE = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(".")

def hav(a1, o1, a2, o2):
    r = 6371.0
    p1, p2 = math.radians(a1), math.radians(a2)
    d = math.sin((p2-p1)/2)**2 + math.cos(p1)*math.cos(p2)*math.sin(math.radians(o2-o1)/2)**2
    return 2*r*math.asin(math.sqrt(d))

st = list(csv.DictReader(open(BASE/"stations_iwata.csv", encoding="utf-8-sig")))
ck = list(csv.DictReader(open(BASE/"chika_2025.csv", encoding="utf-8-sig")))
assert len(st) == 6 and len(ck) == 30
rows = []
for c in ck:
    la, lo = float(c["lat"]), float(c["lon"])
    name, d = min(((s["name"], hav(la, lo, float(s["lat"]), float(s["lon"]))) for s in st), key=lambda t: t[1])
    rows.append({"std_no": c["std_no"], "price": int(c["price"]), "use": c["use"],
                 "station": name, "dist_km": round(d, 2)})
xs = [r["price"] for r in rows]; ys = [r["dist_km"] for r in rows]
n = len(rows); mx, my = sum(xs)/n, sum(ys)/n
r = sum((x-mx)*(y-my) for x, y in zip(xs, ys))/((sum((x-mx)**2 for x in xs)*sum((y-my)**2 for y in ys))**0.5)
print(f"n=30 価格×駅距離 r={r:.3f}")
print("nearest counts:", {s["name"]: sum(1 for x in rows if x["station"] == s["name"]) for s in st})
with open(BASE/"chika_station.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=["std_no","price","use","station","dist_km"])
    w.writeheader(); w.writerows(rows)
