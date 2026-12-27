#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""建物棟数の空間的自己相関 (Moran's I, n=169メッシュ).
入力: mesh_bldg.geojson (count付き169升)
方式: 重み=中心間1.5km未満で1(行標準化)、正規近似でz・p。因果の断定なし。
出力: moran_mesh.json / stdout
再現: python moran_mesh.py
"""
import json, math, pathlib

import sys
BASE = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(".")
gj = json.loads(open(BASE/"mesh_bldg.geojson", encoding="utf-8").read())
assert len(gj["features"]) == 169

pts = []
for f in gj["features"]:
    ring = f["geometry"]["coordinates"][0]
    xs = [p[0] for p in ring[:4]]; ys = [p[1] for p in ring[:4]]
    pts.append((sum(xs)/4, sum(ys)/4, f["properties"]["count"]))
n = len(pts)
X = [p[2] for p in pts]; mx = sum(X)/n
z = [x-mx for x in X]
D2 = sum(v*v for v in z)

def km(a, b):
    la1, lo1, la2, lo2 = map(math.radians, [a[1], a[0], b[1], b[0]])
    h = math.sin((la2-la1)/2)**2 + math.cos(la1)*math.cos(la2)*math.sin((lo2-lo1)/2)**2
    return 2*6371*math.asin(math.sqrt(h))

W = []
for i in range(n):
    row = [1.0 if i != j and km(pts[i], pts[j]) < 1.5 else 0.0 for j in range(n)]
    s = sum(row)
    W.append([v/s for v in row] if s else row)
S0 = sum(sum(r) for r in W)
I = (n/S0) * sum(W[i][j]*z[i]*z[j] for i in range(n) for j in range(n)) / D2
EI = -1/(n-1)
# 分散(正規近似, Cliff-Ord): 簡略式
S1 = sum((W[i][j]+W[j][i])**2 for i in range(n) for j in range(n))/2
S2 = sum((sum(W[i])+sum(W[j][i] for j in range(n)))**2 for i in range(n))
m2 = D2/n; m4 = sum(v**4 for v in z)/n; b2 = m4/m2**2
VI = (n*((n*n-3*n+3)*S1 - n*S2 + 3*S0*S0) - b2*((n*n-n)*S1 - 2*n*S2 + 6*S0*S0))/((n-1)*(n-2)*(n-3)*S0*S0) - EI*EI
Z = (I-EI)/math.sqrt(VI)
import statistics
p = 2*(1-statistics.NormalDist().cdf(abs(Z)))
out = {"n": n, "threshold_km": 1.5, "I": round(I, 4), "E": round(EI, 4),
       "z": round(Z, 2), "p": round(p, 4)}
open(BASE/"moran_mesh.json", "w", encoding="utf-8").write(json.dumps(out, ensure_ascii=False))
print(out)
print("解釈:", "正の集中あり" if I > 0.1 and p < 0.01 else "要確認")
