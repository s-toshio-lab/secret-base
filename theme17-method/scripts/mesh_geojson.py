#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""3次メッシュ別建物棟数の塗り分け用GeoJSON.
入力: plateau_bldg_summary.json (per_mesh_counts, 169メッシュ)
方式: 8桁メッシュコード→緯度経度矩形(JGD2011≒WGS84、差は無視できる範囲と明記)
出力: mesh_bldg.geojson (169 features, property count)
再現: python mesh_geojson.py
"""
import json, pathlib

import sys
BASE = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(".")
sj = json.loads(open(BASE/"plateau_bldg_summary.json", encoding="utf-8").read())
pm = sj["per_mesh_counts"]

def bounds(code):
    p, u = int(code[0:2]), int(code[2:4])
    q, v = int(code[4]), int(code[5])
    r, w = int(code[6]), int(code[7])
    lat0 = p*2/3 + q*(2/3)/8 + r*(2/3)/80
    lon0 = 100 + u + v/8 + w/80
    return lon0, lat0, lon0+1/80, lat0+(2/3)/80

feats, total = [], 0
for k, cnt in pm.items():
    code = k.split("\\")[-1]
    assert len(code) == 8 and code.isdigit(), k
    x0, y0, x1, y1 = bounds(code)
    assert 137.7 < x0 < 138.0 and 34.6 < y0 < 34.9, (code, x0, y0)
    total += cnt
    feats.append({"type": "Feature", "properties": {"mesh": code, "count": cnt},
                  "geometry": {"type": "Polygon", "coordinates": [[[x0,y0],[x1,y0],[x1,y1],[x0,y1],[x0,y0]]]}})
assert len(feats) == 169 and total == 89329, (len(feats), total)
open(BASE/"mesh_bldg.geojson", "w", encoding="utf-8").write(
    json.dumps({"type": "FeatureCollection", "features": feats}, separators=(",", ":")))
print("meshes:", len(feats), "total:", total)
