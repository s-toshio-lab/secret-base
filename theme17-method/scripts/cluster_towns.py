#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""町別クラスタ分析 (k-means, k=4, 標準化4変数).
入力: towns_risk_2026.csv (total26,aging,pop_change,hh_change)
出力: towns_cluster_2026.csv (town,cluster) + stdoutにクラスタ概要
方式: 変数を標準化→k-means(固定seed=42で再現性)。分類は仮説であり行政評価ではない。
再現: python cluster_towns.py
"""
import csv, random, pathlib

import sys
BASE = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(".")
rows = list(csv.DictReader(open(BASE/"towns_risk_2026.csv", encoding="utf-8-sig")))
assert len(rows) == 299

import math
FEATS = ["total26", "aging", "pop_change", "hh_change"]
X = [[float(r[f]) for f in FEATS] for r in rows]
# 対数化: 人口は桁が違うためlog
X = [[math.log(v[0]), v[1], v[2], v[3]] for v in X]
mu = [sum(c)/len(c) for c in zip(*X)]
sd = [(sum((v-m)**2 for v in c)/len(c))**0.5 for c, m in zip(zip(*X), mu)]
Z = [[(v-m)/s for v, m, s in zip(row, mu, sd)] for row in X]

K, SEED = 4, 42
rng = random.Random(SEED)
cent = [Z[i] for i in rng.sample(range(len(Z)), K)]
for _ in range(100):
    assign = [min(range(K), key=lambda k: sum((z-c)**2 for z, c in zip(zv, cent[k]))) for zv in Z]
    new = []
    for k in range(K):
        members = [Z[i] for i, a in enumerate(assign) if a == k]
        new.append([sum(c)/len(c) for c in zip(*members)] if members else cent[k])
    if all(all(abs(a-b) < 1e-9 for a, b in zip(x, y)) for x, y in zip(new, cent)):
        cent = new; break
    cent = new

for r, a in zip(rows, assign):
    r["cluster"] = a
with open(BASE/"towns_cluster_2026.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=["town","total26","aging","pop_change","hh_change","cluster"])
    w.writeheader()
    for r in rows:
        w.writerow({k: r[k] for k in ["town","total26","aging","pop_change","hh_change","cluster"]})

sizes = [assign.count(k) for k in range(K)]
assert sum(sizes) == 299
print("sizes:", sizes)
for k in range(K):
    m = [rows[i] for i, a in enumerate(assign) if a == k]
    avg = {f: round(sum(float(r[f]) for r in m)/len(m), 1) for f in ["total26","aging","pop_change","hh_change"]}
    top = sorted(m, key=lambda r: float(r["total26"]), reverse=True)[:3]
    print(f"C{k}: n={len(m)} 平均={avg} 大きい順={[t['town'] for t in top]}")
