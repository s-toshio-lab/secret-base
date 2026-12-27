#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ホットスポット分析 (Getis-Ord Gi*, n=169メッシュ).
入力: mesh_bldg.geojson (count付き)
方式: 二値重み(自己含む、中心間1.5km未満)。z値で hot/cold 判定。因果の断定なし。
出力: getis_mesh.json (全升のz + 上下位10)
再現: python getis_mesh.py
"""
import json, math, pathlib

import sys
BASE = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(".")
gj = json.loads(open(BASE/"mesh_bldg.geojson", encoding="utf-8").read())
assert len(gj["features"]) == 169

pts = []
for f in gj["features"]:
    ring = f["geometry"]["coordinates"][0]
    pts.append((f["properties"]["mesh"],
                sum(p[0] for p in ring[:4])/4, sum(p[1] for p in ring[:4])/4,
                f["properties"]["count"]))
n = len(pts)
X = [p[3] for p in pts]; mx = sum(X)/n
S = (sum((x-mx)**2 for x in X)/n)**0.5

def km(a, b):
    la1, lo1, la2, lo2 = map(math.radians, [a[1], a[0], b[1], b[0]])
    h = math.sin((la2-la1)/2)**2 + math.cos(la1)*math.cos(la2)*math.sin((lo2-lo1)/2)**2
    return 2*6371*math.asin(math.sqrt(h))

res = []
for i in range(n):
    nb = [j for j in range(n) if km((pts[i][1], pts[i][2]), (pts[j][1], pts[j][2])) < 1.5]  # 自己含む
    wsum = len(nb); w2 = len(nb)
    num = sum(X[j] for j in nb) - mx*wsum
    den = S*((n*w2 - wsum*wsum)/(n-1))**0.5
    res.append({"mesh": pts[i][0], "count": X[i], "z": round(num/den, 2), "neighbors": wsum})
res.sort(key=lambda r: r["z"], reverse=True)
out = {"n": n, "hot10": res[:10], "cold10": res[-10:][::-1],
       "hot5pct": sum(1 for r in res if r["z"] > 1.96),
       "cold5pct": sum(1 for r in res if r["z"] < -1.96)}
open(BASE/"getis_mesh.json", "w", encoding="utf-8").write(json.dumps(out, ensure_ascii=False))
print("hot top3:", [(r["mesh"], r["z"], r["count"]) for r in res[:3]])
print("cold top3:", [(r["mesh"], r["z"], r["count"]) for r in res[-3:]])
print("5%有意 hot:", out["hot5pct"], "cold:", out["cold5pct"])
