#!/usr/bin/env python3
"""全ページの題名と見出しから検索索引を作る。

使い方:
  python3 build_search_index.py <リポジトリのフォルダ> <公開アドレス>

例:
  python3 build_search_index.py ./site https://example.github.io/site/

索引を埋め込んだ単一HTML（search.html）を、カレントフォルダに生成する。
外部読み込みなし。ページが増えたら作り直す。
"""
import html as html_mod
import json
import os
import re
import sys

TAG_RE = re.compile(r"<[^>]+>")
TITLE_RE = re.compile(r"<title[^>]*>(.*?)</title>", re.S | re.I)
H_RE = re.compile(r"<h([12])[^>]*>(.*?)</h\1>", re.S | re.I)
SCRIPT_STYLE_RE = re.compile(r"<(script|style)[^>]*>.*?</\1>", re.S | re.I)


def clean(text):
    text = TAG_RE.sub(" ", text)
    text = html_mod.unescape(text)
    return re.sub(r"\s+", " ", text).strip()


def extract(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        src = f.read()
    src = SCRIPT_STYLE_RE.sub(" ", src)
    m = TITLE_RE.search(src)
    title = clean(m.group(1)) if m else ""
    headings = []
    for _level, inner in H_RE.findall(src):
        h = clean(inner)
        if h and h not in headings:
            headings.append(h)
    return title, headings


def build_index(root, base_url):
    index = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d != ".git"]
        for fn in sorted(filenames):
            if not fn.lower().endswith(".html"):
                continue
            full = os.path.join(dirpath, fn)
            rel = os.path.relpath(full, root).replace(os.sep, "/")
            title, headings = extract(full)
            if not title:
                title = fn
            folder = os.path.dirname(rel)
            index.append({
                "t": title,
                "h": headings,
                "w": folder or "(トップ)",
                "u": base_url.rstrip("/") + "/" + rel,
            })
    return index


TEMPLATE = """<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>全ページ検索</title>
<style>
body{font-family:sans-serif;margin:24px;line-height:1.7;color:#333}
input[type="search"]{width:100%;min-height:44px;font-size:16px;padding:8px 12px}
ul{list-style:none;padding:0}
li{border-top:1px solid #949494;padding:12px 8px}
.where{display:block;font-size:.875rem;color:#595959}
</style>
</head>
<body>
<h1>全ページ検索</h1>
<p>題名と見出しで引けます。空白で区切ると、両方の言葉を含むページだけに絞れます。</p>
<input type="search" id="q" placeholder="例: 空き家 洪水" autocomplete="off">
<p id="count"></p>
<ul id="results"></ul>
<script>
"use strict";
var INDEX = __INDEX_JSON__;
function searchIndex(index, query){
  var words = String(query).split(/[\\s\\u3000]+/).filter(function(w){ return w.length > 0; });
  if(words.length === 0) return [];
  return index.filter(function(p){
    return words.every(function(w){
      return p.t.indexOf(w) >= 0 || p.h.some(function(h){ return h.indexOf(w) >= 0; });
    });
  });
}
var input = document.getElementById("q");
function esc(s){
  return String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;")
    .replace(/"/g,"&quot;");
}
function render(){
  var hits = searchIndex(INDEX, input.value);
  document.getElementById("count").textContent =
    input.value.trim() === "" ? "全 " + INDEX.length + " ページが対象です" : hits.length + " 件";
  document.getElementById("results").innerHTML = hits.slice(0, 100).map(function(p){
    return '<li><a href="' + esc(p.u) + '">' + esc(p.t) + "</a>" +
      '<span class="where">' + esc(p.w) + "</span></li>";
  }).join("");
}
input.addEventListener("input", render);
render();
</script>
</body>
</html>
"""


def main():
    if len(sys.argv) < 3:
        print("使い方: python3 build_search_index.py <フォルダ> <公開アドレス>",
              file=sys.stderr)
        sys.exit(1)
    index = build_index(sys.argv[1], sys.argv[2])
    index_json = json.dumps(index, ensure_ascii=False, separators=(",", ":"))
    index_json = index_json.replace("</", "<\\/")
    with open("search.html", "w", encoding="utf-8") as f:
        f.write(TEMPLATE.replace("__INDEX_JSON__", index_json))
    print(f"total: {len(index)}")
    print(f"search_html_bytes: {os.path.getsize('search.html')}")


if __name__ == "__main__":
    main()
