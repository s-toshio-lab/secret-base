#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""町別3指標の相関分析 (n=299).
入力: towns_risk_2026.csv (town,total26,aging,pop_change,hh_change)
出力: corr_2026.csv (3x3行列) を stdout + dashboard payload用に print
方式: Pearson(statistics.correlation)。因果の断定なし、相関のみ。
再現: python corr_towns.py
"""
import csv, statistics, pathlib

import sys
BASE = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(".")
rows = list(csv.DictReader(open(BASE/"towns_risk_2026.csv", encoding="utf-8-sig")))
assert len(rows) == 299
A = [float(r["aging"]) for r in rows]
P = [float(r["pop_change"]) for r in rows]
H = [float(r["hh_change"]) for r in rows]
c_ap = statistics.correlation(A, P)
c_ah = statistics.correlation(A, H)
c_ph = statistics.correlation(P, H)
print(f"n=299 aging×pop変化 {c_ap:.3f} / aging×世帯変化 {c_ah:.3f} / pop変化×世帯変化 {c_ph:.3f}")
with open(BASE/"corr_2026.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["", "aging", "pop_change", "hh_change"])
    w.writerow(["aging", 1, round(c_ap, 3), round(c_ah, 3)])
    w.writerow(["pop_change", round(c_ap, 3), 1, round(c_ph, 3)])
    w.writerow(["hh_change", round(c_ah, 3), round(c_ph, 3), 1])
# 散布用(高齢化×人口変化)をTSVで
with open(BASE/"scatter_aging_pop.tsv", "w", encoding="utf-8") as f:
    for r in rows:
        f.write(f'{r["aging"]}\t{r["pop_change"]}\t{r["town"]}\n')
# 単回帰: 人口変化 = a*高齢化 + b (OLS)
n = len(rows)
mx = sum(A)/n; my = sum(P)/n
a = sum((x-mx)*(y-my) for x, y in zip(A, P))/sum((x-mx)**2 for x in A)
b = my - a*mx
r2 = c_ap**2
print(f"回帰: y={a:.3f}x+{b:.3f} R2={r2:.3f}")
with open(BASE/"regress_aging_pop.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f); w.writerow(["slope","intercept","r2","n"])
    w.writerow([round(a,4), round(b,3), round(r2,4), n])
print("wrote corr_2026.csv + scatter_aging_pop.tsv")
