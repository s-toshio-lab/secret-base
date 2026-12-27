#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""町別リスク試算 (仮配点・パーセンタイル方式).
入力: raw/town_20210331.csv(LinkData 2021-03) + towns_202609.csv + towns_age_202609.csv
出力: towns_risk_2026.csv
方式: 各指標を市内パーセンタイル(0-100)に換算し仮配点で加重。
  高齢化率(20)・人口減少率(15)・世帯減少率(10)のみ実測あり(45点満点)。
  高齢単身・空き家率・災害・交通は未取得→欠損(0扱いせず、満点から除外して明記)。
再現: python risk_towns.py
"""
import csv, re, pathlib

import sys
BASE = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(".")
OUT = BASE / "towns_risk_2026.csv"

def clean(s): return re.sub(r"\s+", "", str(s)).strip()

old = {}
with open(BASE/"raw"/"town_20210331.csv", encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        old[clean(r["town"])] = (int(r["total_population"]), int(r["households"]))

new, aging = {}, {}
with open(BASE/"towns_202609.csv", encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        new[clean(r["town"])] = (r["town"], int(r["total"]), int(r["households"]))
with open(BASE/"towns_age_202609.csv", encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        aging[clean(r["town"])] = float(r["高齢化率"])

assert set(old) == set(new) == set(aging), "町名不一致あり"
rows = []
for k, (disp, tot26, hh26) in new.items():
    tot21, hh21 = old[k]
    pc = (tot26 - tot21) / tot21 * 100
    hc = (hh26 - hh21) / hh21 * 100
    rows.append({"town": disp, "total26": tot26, "aging": aging[k],
                 "pop_change": round(pc, 1), "hh_change": round(hc, 1)})

def pctile(vals, higher_worse=True):
    s = sorted(vals)
    n = len(s)
    out = {}
    for v in set(vals):
        rank = sum(1 for x in s if x < v) + sum(1 for x in s if x == v) / 2
        p = rank / n * 100
        out[v] = p if higher_worse else 100 - p
    return [out[v] for v in vals]

pa = pctile([r["aging"] for r in rows], True)
pp = pctile([-r["pop_change"] for r in rows], True)
ph = pctile([-r["hh_change"] for r in rows], True)
for r, a, p, h in zip(rows, pa, pp, ph):
    r["score45"] = round(20*a/100 + 15*p/100 + 10*h/100, 1)

rows.sort(key=lambda r: r["score45"], reverse=True)
for i, r in enumerate(rows, 1): r["rank"] = i

with open(OUT, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=["rank","town","total26","aging","pop_change","hh_change","score45"])
    w.writeheader(); w.writerows(rows)
print("towns:", len(rows), "max:", rows[0], "min:", rows[-1])
