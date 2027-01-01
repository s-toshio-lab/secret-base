#!/usr/bin/env python3
"""空き家・地域ストック横展開 品質ゲート（実際に使ったスクリプト）

何をするか:
  街ごとの空き家パッケージ（index.html / gis/index.html /
  gis_data.geojson / data/ のCSVとJSON / SOURCES.md）を公開前に点検する。
  項目は7つ: 1.構成 2.数値の三方照合（ページ・CSV・JSON・GeoJSON）
  3.表示名 4.出典 5.GeoJSON属性 6.混入スキャン（個人情報・キー・
  ローカルパス） 7.禁止事項。
  判定できない項目は無理にPASSにせず UNKNOWN と出す。

使い方: python3 akiya-method/scripts/gate_check.py <パッケージのディレクトリ>
項目ごとに PASS / FAIL / UNKNOWN を出し、最後に総合判定を出す。
終了コード: 0=PASS, 1=FAIL。依存は標準ライブラリのみ。

注意: 項目3（表示名）は、横展開当時の「仮想街」表記の仕様で書かれている。
現在の入口の表記とは合わない場合がある。項目の意味は
akiya-method/README.md を参照。
"""
import csv
import io
import json
import os
import re
import sys

CITY_NAMES = ["磐田市", "袋井市", "掛川市", "湖西市", "御前崎市", "菊川市",
              "藤枝市", "島田市", "森町"]
SPEC_PROPS = {"mesh", "flood", "land", "jr"}
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp"}

PASS, FAIL, UNKNOWN = "PASS", "FAIL", "UNKNOWN"


def read_text(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return None


def strip_tags(html):
    html = re.sub(r"<script.*?</script>", " ", html, flags=re.S | re.I)
    html = re.sub(r"<style.*?</style>", " ", html, flags=re.S | re.I)
    return re.sub(r"<[^>]+>", " ", html)


def strip_scripts(html):
    return re.sub(r"<script.*?</script>", " ", html, flags=re.S | re.I)


def num(s):
    return int(str(s).replace(",", "").replace("，", "").strip())


def find_numbers_near(text, keyword_patterns, value_patterns):
    """キーワードの直後にある数値を探す。見つかった値のリストを返す。
    キーワード自体のキャプチャ群に数値があればそれも候補にする。
    （キーワードより前の数値は、無関係な別項目の数値を拾うため使わない）"""
    found = []
    for kw in keyword_patterns:
        for m in re.finditer(kw, text):
            if m.groups() and m.group(1):
                try:
                    found.append(num(m.group(1)))
                    continue
                except ValueError:
                    pass
            window = text[m.start(): m.end() + 30]
            for vp in value_patterns:
                vm = re.search(vp, window)
                if vm:
                    try:
                        found.append(num(vm.group(1)))
                    except ValueError:
                        pass
                    break
    return found


class Package:
    def __init__(self, root):
        self.root = root
        self.all_files = []
        for dirpath, _dirs, files in os.walk(root):
            for fn in files:
                self.all_files.append(os.path.join(dirpath, fn))
        self.index = self._pick("index.html")
        # index.html が無ければルート直下の html をページとして使う（注記つき）
        self.page_fallback = False
        if self.index is None:
            cands = [f for f in self.all_files
                     if f.endswith(".html") and os.path.dirname(f) == root]
            if cands:
                self.index = sorted(cands)[0]
                self.page_fallback = True
        self.gis_index = self._pick(os.path.join("gis", "index.html"))
        self.geojson_root = self._pick("gis_data.geojson")
        self.geojsons = sorted(f for f in self.all_files if f.endswith(".geojson"))
        data_dir = os.path.join(root, "data")
        self.csvs = sorted(f for f in self.all_files
                           if f.endswith(".csv") and os.path.dirname(f) == data_dir) \
            or sorted(f for f in self.all_files if f.endswith(".csv"))
        self.jsons = sorted(f for f in self.all_files
                            if f.endswith(".json") and os.path.dirname(f) == data_dir) \
            or sorted(f for f in self.all_files if f.endswith(".json"))
        self.sources_md = self._pick("SOURCES.md")
        self.page_html = read_text(self.index) if self.index else None
        self.page_text = strip_tags(self.page_html) if self.page_html else ""
        gis_text = read_text(self.gis_index) if self.gis_index else None
        self.gis_text = strip_tags(gis_text) if gis_text else ""

    def _pick(self, rel):
        p = os.path.join(self.root, rel)
        return p if os.path.isfile(p) else None


# ---------- 項目1: 構成 ----------
def check_structure(pkg):
    items = []
    def need(cond, label):
        items.append((PASS if cond else FAIL, label))
    need(pkg._pick("index.html") is not None, "index.html がある")
    need(pkg.gis_index is not None, "gis/index.html がある")
    need(pkg.geojson_root is not None, "gis_data.geojson がある（ルート）")
    need(bool(pkg.csvs), "data/ にCSVがある")
    need(bool(pkg.jsons), "data/ にJSONがある")
    need(pkg.sources_md is not None, "SOURCES.md がある")
    verdict = FAIL if any(v == FAIL for v, _ in items) else PASS
    return verdict, [f"{v}: {label}" for v, label in items]


# ---------- データ抽出（項目2用） ----------
def csv_stats(pkg):
    """(地区数, 総人口, 低信頼数) を返す。取れなければ None 混じり。"""
    for path in pkg.csvs:
        text = read_text(path)
        if text is None:
            continue
        try:
            rows = list(csv.DictReader(io.StringIO(text.lstrip("\ufeff"))))
        except Exception:
            continue
        if not rows:
            continue
        cols = rows[0].keys()
        total_col = next((c for c in cols if c and c.strip().lower() in
                          ("total", "pop", "population", "人口", "総人口", "total_pop")), None)
        if total_col is None:
            nums = [c for c in cols if c and all(
                str(r[c]).replace(",", "").strip().isdigit() for r in rows[:5] if r[c])]
            total_col = nums[0] if nums else None
        low_col = next((c for c in cols if c and ("low_conf" in c or "低信頼" in c)), None)
        total = None
        if total_col:
            try:
                total = sum(num(r[total_col]) for r in rows if str(r[total_col]).strip())
            except ValueError:
                total = None
        low = None
        if low_col:
            low = sum(1 for r in rows
                      if str(r[low_col]).strip() not in ("", "0", "false", "False", "なし", "-"))
        return len(rows), total, low
    return None, None, None


def json_stats(pkg):
    """data/ JSON から (地区数, 総人口, 低信頼数, 市名) を再帰的に探す。"""
    towns = total = low = city = None
    def walk(obj):
        nonlocal towns, total, low, city
        if isinstance(obj, dict):
            for k, v in obj.items():
                kl = str(k).lower()
                if isinstance(v, int):
                    if kl in ("towns", "town_count", "地区数") and towns is None:
                        towns = v
                    elif kl in ("total_pop", "population", "総人口") and total is None:
                        total = v
                    elif "low_conf" in kl and low is None:
                        low = v
                if kl == "city" and isinstance(v, str) and city is None:
                    city = v
                walk(v)
        elif isinstance(obj, list):
            for v in obj:
                walk(v)
    for path in pkg.jsons:
        text = read_text(path)
        if text is None:
            continue
        try:
            walk(json.loads(text))
        except Exception:
            continue
    return towns, total, low, city


def page_stats(pkg):
    """ページ本文から (地区数, 総人口, 低信頼数, 升数) を探す。"""
    text = pkg.page_text + " " + pkg.gis_text
    embedded_towns = embedded_total = embedded_low = None
    if pkg.page_html:
        for m in re.finditer(r'<script[^>]*type="application/json"[^>]*>(.*?)</script>',
                             pkg.page_html, flags=re.S | re.I):
            try:
                obj = json.loads(m.group(1))
            except Exception:
                continue
            def walk(o):
                nonlocal embedded_towns, embedded_total, embedded_low
                if isinstance(o, dict):
                    for k, v in o.items():
                        kl = str(k).lower()
                        if isinstance(v, int):
                            if kl in ("towns", "town_count") and embedded_towns is None:
                                embedded_towns = v
                            elif kl in ("total_pop", "population") and embedded_total is None:
                                embedded_total = v
                            elif "low_conf" in kl and embedded_low is None:
                                embedded_low = v
                        walk(v)
                elif isinstance(o, list):
                    for v in o:
                        walk(v)
            walk(obj)
    towns_vals = find_numbers_near(
        text, [r"地区数", r"町丁数"],
        [r"([\d,]+)"])
    if not towns_vals:
        towns_vals = find_numbers_near(
            text, [r"(\d[\d,]*)\s*(?:町|地区)(?:\b|・|、|。|，)"],
            [r"([\d,]+)"])
    total_vals = [v for v in find_numbers_near(
        text, [r"総人口", r"人口総数"],
        [r"([\d,]+)"]) if v >= 100]
    if not total_vals:
        # 「人口 162,983人」「人口：162983」形式
        total_vals = [num(m.group(1)) for m in
                      re.finditer(r"人口[^0-9]{0,6}([\d,]{4,})", text)]
    low_vals = find_numbers_near(
        text, [r"低信頼"],
        [r"低信頼[^0-9]{0,10}?([\d,]+)", r"([\d,]+)[^0-9]{0,4}低信頼"])
    mesh_vals = find_numbers_near(
        text, [r"升", r"区画", r"メッシュ"],
        [r"([\d,]+)\s*(?:升|区画)"])
    def pick(vals, embedded):
        if embedded is not None:
            return embedded
        if vals:
            # 最頻値を採用
            return max(set(vals), key=vals.count)
        return None
    return (pick(towns_vals, embedded_towns), pick(total_vals, embedded_total),
            pick(low_vals, embedded_low), (mesh_vals[0] if mesh_vals else None))


def geojson_count(pkg):
    path = pkg.geojson_root
    if path is None:
        # 属性が仕様4項目のものを主データとみなす
        for f in pkg.geojsons:
            try:
                d = json.loads(read_text(f))
                props = set(d["features"][0]["properties"].keys()) if d.get("features") else set()
                if props == SPEC_PROPS:
                    path = f
                    break
            except Exception:
                continue
    if path is None:
        return None
    try:
        d = json.loads(read_text(path))
        return len(d.get("features", []))
    except Exception:
        return None


# ---------- 項目2: 三方照合 ----------
def check_numbers(pkg):
    c_towns, c_total, c_low = csv_stats(pkg)
    j_towns, j_total, j_low, _city = json_stats(pkg)
    p_towns, p_total, p_low, p_mesh = page_stats(pkg)
    g_mesh = geojson_count(pkg)
    metrics = [
        ("地区数", {"ページ": p_towns, "CSV": c_towns, "JSON": j_towns}),
        ("総人口", {"ページ": p_total, "CSV": c_total, "JSON": j_total}),
        ("低信頼数", {"ページ": p_low, "CSV": c_low, "JSON": j_low}),
        ("升数", {"ページ": p_mesh, "GeoJSON": g_mesh}),
    ]
    lines, verdicts = [], []
    for name, sources in metrics:
        known = {k: v for k, v in sources.items() if v is not None}
        detail = " / ".join(f"{k}={v:,}" if isinstance(v, int) else f"{k}={v}"
                             for k, v in sources.items())
        if len(known) < 2:
            verdicts.append(UNKNOWN)
            lines.append(f"{UNKNOWN}: {name} は照合できる情報源が{len(known)}つだけ（{detail}）")
        elif len(set(known.values())) == 1:
            verdicts.append(PASS)
            lines.append(f"{PASS}: {name} 一致（{detail}）")
        else:
            verdicts.append(FAIL)
            lines.append(f"{FAIL}: {name} 不一致（{detail}）")
    if FAIL in verdicts:
        verdict = FAIL
    elif UNKNOWN in verdicts:
        verdict = UNKNOWN
    else:
        verdict = PASS
    return verdict, lines


# ---------- 項目3: 表示名 ----------
def check_display_name(pkg):
    if pkg.page_html is None:
        return FAIL, ["ページが無いため判定できない"]
    lines = []
    verdicts = []
    # 市名の特定: JSON meta.city → ページ内出現 の順
    _t, _p, _l, city = json_stats(pkg)
    if city is None:
        counts = {c: pkg.page_text.count(c) for c in CITY_NAMES}
        counts = {c: n for c, n in counts.items() if n}
        city = max(counts, key=counts.get) if counts else None
    body = strip_scripts(pkg.page_html)
    text = strip_tags(body)
    # 仮想街表記
    if re.search(r"仮想街", text):
        verdicts.append(PASS)
        lines.append(f"{PASS}: 仮想街表記がある")
    else:
        verdicts.append(FAIL)
        lines.append(f"{FAIL}: 仮想街表記がページに無い")
    if city:
        # 表示位置（title / h1 / h2）に実名
        disp = []
        for tag in ("title", "h1", "h2"):
            for m in re.finditer(rf"<{tag}[^>]*>(.*?)</{tag}>", body, flags=re.S | re.I):
                if city in re.sub(r"<[^>]+>", "", m.group(1)):
                    disp.append(tag)
        if disp:
            verdicts.append(FAIL)
            lines.append(f"{FAIL}: 実名「{city}」が見出し等に残っている（{', '.join(sorted(set(disp)))}）")
        # 出典行以外の本文に実名
        stray = 0
        for line in body.splitlines():
            plain = re.sub(r"<[^>]+>", "", line)
            if city in plain and not re.search(r"出典|ソース|資料|出典：|出典:", plain):
                stray += plain.count(city)
        if stray:
            verdicts.append(FAIL)
            lines.append(f"{FAIL}: 出典表記以外の本文に実名「{city}」が{stray}件")
        if not disp and not stray:
            verdicts.append(PASS)
            lines.append(f"{PASS}: 実名「{city}」は出典表記の中だけ")
    else:
        verdicts.append(UNKNOWN)
        lines.append(f"{UNKNOWN}: 対象市の実名を特定できなかった")
    verdict = FAIL if FAIL in verdicts else (UNKNOWN if UNKNOWN in verdicts else PASS)
    return verdict, lines


# ---------- 項目4: 出典 ----------
def check_sources(pkg):
    lines, verdicts = [], []
    if pkg.sources_md is None:
        verdicts.append(FAIL)
        lines.append(f"{FAIL}: SOURCES.md が無い（OSM記載も確認不能）")
        src = None
    else:
        src = read_text(pkg.sources_md) or ""
    bad_patterns = [(r"_work/", "作業パス（_work/）"),
                    (r"\.gpkg\b", "生ファイル名（.gpkg）"),
                    (r"\.shp\b", "生ファイル名（.shp）"),
                    (r"要確認", "「要確認」")]
    hits = []
    for path in pkg.all_files:
        if not path.endswith((".md", ".html", ".json", ".csv", ".txt")):
            continue
        t = read_text(path)
        if t is None:
            continue
        for pat, label in bad_patterns:
            if re.search(pat, t):
                hits.append(f"{label} が {os.path.relpath(path, pkg.root)} にある")
    if hits:
        verdicts.append(FAIL)
        lines += [f"{FAIL}: {h}" for h in sorted(set(hits))]
    else:
        verdicts.append(PASS)
        lines.append(f"{PASS}: 作業パス・生ファイル名・「要確認」なし")
    # OSM 記載（SOURCES.md がある場合のみ）
    if src is not None:
        osm_checks = [
            ("Nominatim" in src, "Nominatim の記載"),
            (bool(re.search(r"\d{4}-\d{2}-\d{2}|\d{4}年\d{1,2}月", src)), "取得日の記載"),
            ("OpenStreetMap contributors" in src, "© OpenStreetMap contributors の記載"),
        ]
        for ok, label in osm_checks:
            verdicts.append(PASS if ok else FAIL)
            lines.append(f"{PASS if ok else FAIL}: SOURCES.md に{label}が{'ある' if ok else 'ない'}")
    verdict = FAIL if FAIL in verdicts else PASS
    return verdict, lines


# ---------- 項目5: GeoJSON属性 ----------
def check_geojson(pkg):
    if not pkg.geojsons:
        return FAIL, [f"{FAIL}: GeoJSON が無い"]
    lines, verdicts = [], []
    for path in pkg.geojsons:
        rel = os.path.relpath(path, pkg.root)
        try:
            d = json.loads(read_text(path))
            feats = d.get("features", [])
        except Exception:
            verdicts.append(FAIL)
            lines.append(f"{FAIL}: {rel} をJSONとして読めない")
            continue
        if not feats:
            verdicts.append(UNKNOWN)
            lines.append(f"{UNKNOWN}: {rel} に feature が無い")
            continue
        all_props = set()
        bad_vals = set()
        for f in feats:
            props = f.get("properties", {})
            all_props |= set(props.keys())
            for k in ("flood", "land"):
                if k in props and props[k] not in (0, 1, True, False):
                    bad_vals.add((k, repr(props[k])))
        extra = all_props - SPEC_PROPS
        missing = SPEC_PROPS - all_props
        if not extra and not missing and not bad_vals:
            verdicts.append(PASS)
            lines.append(f"{PASS}: {rel} 属性は仕様4項目のみ、flood/land は0/1のみ（{len(feats)}件）")
        else:
            verdicts.append(FAIL)
            msg = f"{FAIL}: {rel}"
            if extra:
                msg += f" 仕様外の属性 {sorted(extra)}"
            if missing:
                msg += f" 欠けている属性 {sorted(missing)}"
            if bad_vals:
                msg += f" flood/land の0/1以外の値 {sorted(bad_vals)[:3]}"
            lines.append(msg)
    verdict = FAIL if FAIL in verdicts else (UNKNOWN if UNKNOWN in verdicts else PASS)
    return verdict, lines


# ---------- 項目6: 混入スキャン ----------
def check_contamination(pkg):
    patterns = [
        (r"[\w.+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}", "メールアドレスらしき文字列"),
        (r"\b0\d{1,4}-\d{1,4}-\d{4}\b", "電話番号らしき文字列"),
        (r"sk-[A-Za-z0-9]{16,}|ghp_[A-Za-z0-9]{16,}|AKIA[0-9A-Z]{12,}|AIza[A-Za-z0-9_\-]{16,}",
         "APIキーらしき文字列"),
        (r"(?i)(password|passwd|api[_-]?key|secret|token)\s*[:=]\s*[\"']?\S{6,}",
         "認証情報らしき代入"),
        (r"/home/[\w\-]+|/Users/[\w\-]+|[A-Za-z]:\\|file://", "ローカルパス"),
    ]
    hits = []
    for path in pkg.all_files:
        if path.endswith((".geojson", ".png", ".jpg", ".jpeg", ".gif", ".webp")):
            continue
        t = read_text(path)
        if t is None:
            continue
        rel = os.path.relpath(path, pkg.root)
        for pat, label in patterns:
            for m in re.finditer(pat, t):
                hits.append(f"{label}: {rel} …{m.group(0)[:40]}…")
    if hits:
        return FAIL, [f"{FAIL}: {h}" for h in sorted(set(hits))[:10]]
    return PASS, [f"{PASS}: 個人情報・キー・ローカルパスの混入なし"]


# ---------- 項目7: 禁止事項 ----------
def check_prohibitions(pkg):
    lines, verdicts = [], []
    images = [os.path.relpath(f, pkg.root) for f in pkg.all_files
              if os.path.splitext(f)[1].lower() in IMAGE_EXTS]
    if images:
        verdicts.append(FAIL)
        lines.append(f"{FAIL}: 画像ファイルが含まれている（{', '.join(images)}）")
    else:
        verdicts.append(PASS)
        lines.append(f"{PASS}: 画像ファイルなし")
    if pkg.page_html is not None:
        if "空き家バンク" in pkg.page_html:
            verdicts.append(FAIL)
            lines.append(f"{FAIL}: 「空き家バンク」の痕跡がページにある")
        else:
            verdicts.append(PASS)
            lines.append(f"{PASS}: 「空き家バンク」の痕跡なし")
        if "政策" in pkg.page_text:
            verdicts.append(FAIL)
            lines.append(f"{FAIL}: 「政策」タブ相当の痕跡がページにある")
        else:
            verdicts.append(PASS)
            lines.append(f"{PASS}: 「政策」タブの痕跡なし")
    verdict = FAIL if FAIL in verdicts else PASS
    return verdict, lines


CHECKS = [
    ("1. 構成", check_structure),
    ("2. 数値の三方照合", check_numbers),
    ("3. 表示名", check_display_name),
    ("4. 出典", check_sources),
    ("5. GeoJSON属性", check_geojson),
    ("6. 混入スキャン", check_contamination),
    ("7. 禁止事項", check_prohibitions),
]


def main(argv):
    if len(argv) != 2:
        print("使い方: python3 gate_check.py <パッケージのディレクトリ>")
        return 2
    root = os.path.abspath(argv[1])
    if not os.path.isdir(root):
        print(f"ディレクトリがありません: {root}")
        return 2
    pkg = Package(root)
    print(f"対象: {argv[1]}")
    if pkg.page_fallback:
        print(f"注記: index.html が無いため {os.path.basename(pkg.index)} をページとして判定")
    print(f"使用ファイル: ページ={os.path.relpath(pkg.index, root) if pkg.index else 'なし'}"
          f" / CSV={[os.path.relpath(f, root) for f in pkg.csvs]}"
          f" / JSON={[os.path.relpath(f, root) for f in pkg.jsons]}"
          f" / GeoJSON={[os.path.relpath(f, root) for f in pkg.geojsons]}")
    print("=" * 60)
    results = []
    for title, fn in CHECKS:
        verdict, lines = fn(pkg)
        results.append(verdict)
        print(f"[{verdict}] {title}")
        for line in lines:
            print(f"    - {line}")
    print("=" * 60)
    overall = FAIL if FAIL in results else PASS
    unknown_items = [t for (t, _), v in zip(CHECKS, results) if v == UNKNOWN]
    print(f"総合判定: {overall}" + (f"（判定不能の項目: {', '.join(unknown_items)}）" if unknown_items else ""))
    return 0 if overall == PASS else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
