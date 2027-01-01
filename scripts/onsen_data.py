#!/usr/bin/env python3
"""温泉40件データ（shizuoka-onsen-40）の点検と変換。

何をするか:
  地図ページは同じデータを2か所に持っています。
  data/shizuoka_onsen.json（実ファイル）と、index.html に埋め込んだ
  スナップショット（<script type="application/json">）です。
  片方だけ直すと食い違うため、このスクリプトで照合と同期をします。

使い方:
  # 点検: 必須項目・idの重複・座標・件数と、JSONと埋め込みの照合
  python3 scripts/onsen_data.py check \
      shizuoka-onsen-40/data/shizuoka_onsen.json \
      --html shizuoka-onsen-40/index.html

  # 変換: JSONをCSVにする（表計算で眺める用）
  python3 scripts/onsen_data.py to-csv \
      shizuoka-onsen-40/data/shizuoka_onsen.json onsen.csv

  # 同期: JSONの内容で index.html の埋め込みを置き換えたものを書き出す
  # （元のファイルは変えない。--in-place を付けたときだけ上書きする）
  python3 scripts/onsen_data.py embed \
      shizuoka-onsen-40/data/shizuoka_onsen.json \
      shizuoka-onsen-40/index.html --out index-new.html

終了コード: 0=問題なし、1=点検で問題あり。
official_url と spring_quality は、素材に無い施設では null が正しい形です。
null は警告として数えますが、問題にはしません。数字やURLを作って埋めません。
依存は標準ライブラリのみ。
"""
import argparse
import csv
import json
import re
import sys

FIELDS = ["id", "name", "area", "city", "type", "lat", "lng",
          "spring_quality", "summary", "official_url", "verification_note"]
REQUIRED = ["id", "name", "area", "city", "type", "lat", "lng",
            "summary", "verification_note"]
AREAS = {"西部", "中部", "東部", "伊豆"}
# 静岡県のおよその範囲（座標の取り違え・桁違いを見つけるための目安）
LAT_RANGE = (34.0, 35.8)
LNG_RANGE = (137.0, 139.5)
EMBED_RE = re.compile(
    r'(<script[^>]*type="application/json"[^>]*>)(.*?)(</script>)',
    re.S | re.I)


def load_json(path):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, list):
        raise ValueError("JSONの最上位が配列ではありません")
    return data


def load_embedded(html_path):
    with open(html_path, encoding="utf-8", errors="replace") as f:
        text = f.read()
    m = EMBED_RE.search(text)
    if not m:
        return None
    return json.loads(m.group(2))


def check_records(data, expect):
    problems, warnings = [], []
    if expect is not None and len(data) != expect:
        problems.append(f"件数が {len(data)}件（期待 {expect}件）")
    ids = [r.get("id") for r in data if isinstance(r, dict)]
    for rid in sorted({i for i in ids if ids.count(i) > 1}):
        problems.append(f"idが重複: {rid}")
    area_counts = {}
    for r in data:
        if not isinstance(r, dict):
            problems.append(f"レコードがオブジェクトでない: {r!r:.60}")
            continue
        label = r.get("id") or r.get("name") or "?"
        for field in REQUIRED:
            if r.get(field) in (None, ""):
                problems.append(f"{label}: 必須項目 {field} が空")
        for field in ("official_url", "spring_quality"):
            if r.get(field) in (None, ""):
                warnings.append(f"{label}: {field} が null（素材に無い場合はこの形でよい）")
        url = r.get("official_url")
        if url and not str(url).startswith(("http://", "https://")):
            problems.append(f"{label}: official_url がURLでない: {url}")
        area = r.get("area")
        if area:
            area_counts[area] = area_counts.get(area, 0) + 1
            if area not in AREAS:
                problems.append(f"{label}: area が想定外: {area}")
        for field, (lo, hi) in (("lat", LAT_RANGE), ("lng", LNG_RANGE)):
            value = r.get(field)
            if isinstance(value, (int, float)) and not lo <= value <= hi:
                problems.append(f"{label}: {field}={value} が静岡県の範囲外")
    return problems, warnings, area_counts


def compare_embedded(data, embedded):
    problems = []
    by_id = {r.get("id"): r for r in data if isinstance(r, dict)}
    emb_by_id = {r.get("id"): r for r in embedded if isinstance(r, dict)}
    for rid in sorted(set(by_id) - set(emb_by_id)):
        problems.append(f"埋め込みに無いid: {rid}")
    for rid in sorted(set(emb_by_id) - set(by_id)):
        problems.append(f"JSONに無いid（埋め込みだけにある）: {rid}")
    for rid in sorted(set(by_id) & set(emb_by_id)):
        for field in sorted(set(by_id[rid]) | set(emb_by_id[rid])):
            if by_id[rid].get(field) != emb_by_id[rid].get(field):
                problems.append(
                    f"{rid}: {field} がJSONと埋め込みで違う"
                    f"（JSON={by_id[rid].get(field)!r:.50} / "
                    f"埋め込み={emb_by_id[rid].get(field)!r:.50}）")
    return problems


def cmd_check(args):
    data = load_json(args.json)
    problems, warnings, area_counts = check_records(data, args.expect)
    print(f"レコード {len(data)}件 / 地域別 {area_counts}")
    if args.html:
        embedded = load_embedded(args.html)
        if embedded is None:
            problems.append("index.html に埋め込みJSONが見つからない")
        else:
            print(f"埋め込み {len(embedded)}件と照合します")
            problems += compare_embedded(data, embedded)
    for warning in warnings:
        print(f"  警告: {warning}")
    if problems:
        print(f"問題 {len(problems)}件:")
        for problem in problems:
            print(f"  - {problem}")
        return 1
    print("問題はありません（警告は素材に無い項目の null です）")
    return 0


def cmd_to_csv(args):
    data = load_json(args.json)
    with open(args.out, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
        writer.writeheader()
        for record in data:
            writer.writerow({k: ("" if record.get(k) is None else record.get(k))
                             for k in FIELDS})
    print(f"{len(data)}件を {args.out} に書き出しました")
    return 0


def cmd_embed(args):
    if not args.out and not args.in_place:
        print("--out か --in-place のどちらかが必要です", file=sys.stderr)
        return 2
    data = load_json(args.json)
    with open(args.html, encoding="utf-8") as f:
        text = f.read()
    if not EMBED_RE.search(text):
        print("index.html に埋め込みJSONが見つかりません", file=sys.stderr)
        return 1
    payload = json.dumps(data, ensure_ascii=False)
    new_text = EMBED_RE.sub(lambda m: m.group(1) + payload + m.group(3),
                            text, count=1)
    out = args.html if args.in_place else args.out
    with open(out, "w", encoding="utf-8") as f:
        f.write(new_text)
    print(f"埋め込みをJSON（{len(data)}件）で置き換えて {out} に書き出しました")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description="温泉40件データの点検と変換")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("check", help="必須項目・件数・座標と埋め込みとの照合")
    p.add_argument("json")
    p.add_argument("--html", help="埋め込みを持つ index.html")
    p.add_argument("--expect", type=int, default=40, help="期待する件数（既定40）")
    p.set_defaults(func=cmd_check)

    p = sub.add_parser("to-csv", help="JSONをCSVに変換")
    p.add_argument("json")
    p.add_argument("out")
    p.set_defaults(func=cmd_to_csv)

    p = sub.add_parser("embed", help="JSONで index.html の埋め込みを置き換える")
    p.add_argument("json")
    p.add_argument("html")
    p.add_argument("--out", help="書き出し先（元のファイルは変えない）")
    p.add_argument("--in-place", action="store_true", help="index.html を直接上書きする")
    p.set_defaults(func=cmd_embed)

    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except (OSError, ValueError, json.JSONDecodeError) as e:
        print(f"読み取りに失敗しました: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
