#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""最終検証: 品質10項目 + 完成8条件の機械検査.
再現: python verify_final.py (結果はOK/NG+未確認で報告)
"""
import csv, json, re, pathlib

import sys
BASE = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(".")
H = (BASE/"dashboard.html").read_text(encoding="utf-8")
D = json.loads(re.search(r'<script[^>]*id="DATA"[^>]*>(.*?)</script>', H, re.S).group(1))
G = json.loads(re.search(r'<script[^>]*id="OOAZA"[^>]*>(.*?)</script>', H, re.S).group(1))
M = json.loads(re.search(r'<script[^>]*id="MESH"[^>]*>(.*?)</script>', H, re.S).group(1))
ok = []
def check(name, cond):
    ok.append((name, bool(cond))); print(("OK " if cond else "NG ") + name)

# 1 件数照合
t1 = list(csv.DictReader(open(BASE/"towns_202609.csv", encoding="utf-8-sig")))
ta = list(csv.DictReader(open(BASE/"towns_age_202609.csv", encoding="utf-8-sig")))
ag = list(csv.DictReader(open(BASE/"age_202609.csv", encoding="utf-8-sig")))
check("1 件数照合(町299・合計162983×3)", len(t1)==299 and sum(int(r["total"]) for r in t1)==162983
      and sum(int(r["総数"]) for r in ta)==162983 and sum(int(r["total"]) for r in ag)==162983)
# 2 欠損
check("2 欠損(町名空欄なし・座標欠測なし)", all(r["town"].strip() for r in t1)
      and all(f["lat"] and f["lon"] for f in D["facilities"]+D["stations"]+D["chika"]))
# 3 重複
check("3 重複(町299ユニーク・メッシュ169)", len({r["town"] for r in t1})==299 and len(M["features"])==169
      and len(G["features"])==188)
# 4 座標系
def inb(lon, lat): return 137.7<lon<138.0 and 34.6<lat<34.9
pts = [(f["lon"],f["lat"]) for f in D["facilities"]+D["stations"]+D["chika"]]
check("4 座標系(全点市域内・WGS84)", all(inb(lo,la) for lo,la in pts))
# 5 統計再計算(清水町・リスク1位の手計算値と一致)
rk = list(csv.DictReader(open(BASE/"towns_risk_2026.csv", encoding="utf-8-sig")))
check("5 統計再計算(清水町1位44.4)", rk[0]["town"]=="清水町" and rk[0]["score45"]=="44.4")
# 6 地域コード整合
tn = {r["town"] for r in t1}
check("6 地域名整合(3CSV一致)", tn=={r["town"] for r in ta} and tn=={r["town"] for r in rk})
# 7 グラフ元データ一致
fh = D["fuhai"]
check("7 図表一致(腐朽1110+6730=7840・Moran0.5129)", fh["ari"]+fh["nasi"]==7840
      and D["moran"]["I"]==0.5129 and len(D["scatter"])==299 and len(D["cluster"])==4)
# 8 スマホ表示(viewportのみ機械確認、実機は未確認)
check("8 viewport+レスポンシブ宣言", 'name="viewport"' in H)
print("   ※実機表示は未確認")
# 9 出典・ライセンス
check("9 出典・条件記載", all(k in str(D["meta"]) for k in ["CC-BY","LinkData","国土数値","PLATEAU","総務省"]))
# 10 未取得時処理
check("10 未取得表示(推測なし)", "未取得" in H and "推測表示しない" in H)
print("---")
print("NG:", [n for n,c in ok if not c] or "なし")
