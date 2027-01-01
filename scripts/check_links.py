#!/usr/bin/env python3
"""サイト内の内部リンク点検と、全ページ検索の索引との照合。

何をするか:
  1. フォルダ内のHTMLから href / src を集め、内部リンクの行き先ファイルが
     実在するか確かめる（内部リンク404の検出）。外部リンクは数えるだけで
     開かない（通信しない）。
  2. search.html に埋め込まれた検索索引（var INDEX = [...]）を読み、
     索引のURLが実ファイルを指しているか、URLの重複がないか確かめる。
     索引に載っていないHTMLファイルは参考として件数を出す
     （--strict-index を付けると不一致として扱う）。

使い方:
  python3 scripts/check_links.py <サイトのフォルダ>
  python3 scripts/check_links.py <サイトのフォルダ> \
      --base-url https://example.github.io/secret-base/

  --base-url は、絶対URLで書かれた内部リンクと検索索引のURLを
  フォルダ内の相対パスへ直すために使う。省略時は索引のURLから
  共通の接頭辞を推測する。

終了コード: 0=問題なし、1=切れた内部リンクか索引の不一致あり。
依存は標準ライブラリのみ。
"""
import argparse
import json
import os
import re
import sys
from html.parser import HTMLParser
from urllib.parse import unquote, urlparse

SKIP_SCHEMES = {"mailto", "tel", "javascript", "data", "blob"}


class LinkCollector(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links = []

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if name in ("href", "src") and value:
                self.links.append(value.strip())


def html_files(root):
    found = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d != ".git"]
        for fn in sorted(filenames):
            if fn.lower().endswith((".html", ".htm")):
                found.append(os.path.join(dirpath, fn))
    return found


def target_exists(root, rel_path):
    """相対パス（フォルダ区切りは /）の行き先があるか。フォルダは index.html で判定。"""
    rel_path = rel_path.strip("/")
    if not rel_path:
        return os.path.isfile(os.path.join(root, "index.html"))
    full = os.path.join(root, *rel_path.split("/"))
    if os.path.isdir(full):
        return os.path.isfile(os.path.join(full, "index.html"))
    return os.path.isfile(full)


def resolve_internal(root, page_rel, link, base_url):
    """内部リンクならフォルダ相対パスを、外部・対象外なら None を返す。"""
    if not link or link.startswith("#"):
        return None
    parsed = urlparse(link)
    if parsed.scheme in SKIP_SCHEMES:
        return None
    path = unquote(parsed.path)
    if parsed.scheme in ("http", "https") or link.startswith("//"):
        if base_url and link.startswith(base_url):
            return unquote(urlparse(link[len(base_url):]).path)
        return None  # 外部リンクは開かない
    if not path:
        return None  # ?query や #fragment だけのリンク
    if path.startswith("/"):
        # サイトのルート相対。base_url のパス部分を取り除いてから判定する
        if base_url:
            base_path = urlparse(base_url).path
            if path.startswith(base_path):
                path = path[len(base_path):]
            else:
                path = path.lstrip("/")
        else:
            path = path.lstrip("/")
        return path
    page_dir = os.path.dirname(page_rel)
    joined = os.path.normpath(os.path.join(page_dir, path))
    return joined.replace(os.sep, "/")


def read_search_index(search_path):
    """search.html の var INDEX = [...] を読む。無ければ None。"""
    try:
        with open(search_path, encoding="utf-8", errors="replace") as f:
            text = f.read()
    except OSError:
        return None
    m = re.search(r"var\s+INDEX\s*=\s*", text)
    if not m:
        return None
    try:
        index, _ = json.JSONDecoder().raw_decode(text[m.end():])
    except json.JSONDecodeError:
        return None
    return index if isinstance(index, list) else None


def guess_base_url(index):
    """索引URLの共通接頭辞（スキーム＋ホスト＋最初のパス要素）から推測する。"""
    urls = [e.get("u", "") for e in index if isinstance(e, dict) and e.get("u")]
    if not urls:
        return None
    first = urlparse(urls[0])
    parts = [p for p in first.path.split("/") if p]
    if not parts:
        return None
    return f"{first.scheme}://{first.netloc}/{parts[0]}/"


def main(argv=None):
    parser = argparse.ArgumentParser(description="内部リンク点検と検索索引の照合")
    parser.add_argument("folder", help="サイトのフォルダ")
    parser.add_argument("--base-url", help="公開アドレス（末尾の / まで）")
    parser.add_argument("--search", help="検索ページのパス（省略時 <folder>/search.html）")
    parser.add_argument("--strict-index", action="store_true",
                        help="索引に載っていないHTMLも不一致として扱う")
    args = parser.parse_args(argv)

    root = os.path.abspath(args.folder)
    if not os.path.isdir(root):
        print(f"フォルダがありません: {args.folder}", file=sys.stderr)
        return 2
    base_url = args.base_url
    if base_url and not base_url.endswith("/"):
        base_url += "/"

    search_path = args.search or os.path.join(root, "search.html")
    index = read_search_index(search_path)
    if index is not None and not base_url:
        base_url = guess_base_url(index)

    problems = []

    # 1. 内部リンク
    pages = html_files(root)
    checked = external = 0
    for page in pages:
        page_rel = os.path.relpath(page, root).replace(os.sep, "/")
        collector = LinkCollector()
        with open(page, encoding="utf-8", errors="replace") as f:
            collector.feed(f.read())
        for link in collector.links:
            rel = resolve_internal(root, page_rel, link, base_url)
            if rel is None:
                if urlparse(link).scheme in ("http", "https"):
                    external += 1
                continue
            checked += 1
            if rel.startswith("../") or not target_exists(root, rel):
                problems.append(f"切れた内部リンク: {page_rel} -> {link}")
    print(f"HTML {len(pages)}件 / 内部リンク {checked}件を点検"
          f"（外部リンク {external}件は開いていません）")

    # 2. 検索索引との照合
    if index is None:
        print("検索索引: 読み取れませんでした（search.html が無いか形式が違います）")
    else:
        urls = [e.get("u", "") for e in index if isinstance(e, dict)]
        seen, duplicates = set(), set()
        for url in urls:
            if url in seen:
                duplicates.add(url)
            seen.add(url)
        indexed_paths = set()
        missing = 0
        for url in urls:
            rel = resolve_internal(root, "search.html", url, base_url)
            if rel is None:
                problems.append(f"索引のURLを内部パスに直せない: {url}")
                missing += 1
                continue
            rel = rel.strip("/") or "index.html"
            if rel.endswith("/") or "." not in os.path.basename(rel):
                rel = (rel.rstrip("/") + "/index.html").lstrip("/")
            indexed_paths.add(rel)
            if not target_exists(root, rel):
                problems.append(f"索引の行き先ファイルが無い: {url} -> {rel}")
                missing += 1
        for url in sorted(duplicates):
            problems.append(f"索引のURLが重複: {url}")
        page_rels = {os.path.relpath(p, root).replace(os.sep, "/") for p in pages}
        not_indexed = sorted(page_rels - indexed_paths)
        print(f"検索索引 {len(urls)}件 / 行き先なし {missing}件 / 重複 {len(duplicates)}件"
              f" / 索引に載っていないHTML {len(not_indexed)}件")
        if not_indexed:
            shown = not_indexed if args.strict_index else not_indexed[:10]
            for rel in shown:
                line = f"索引に載っていないHTML: {rel}"
                if args.strict_index:
                    problems.append(line)
                else:
                    print(f"  参考: {line}")
            if not args.strict_index and len(not_indexed) > 10:
                print(f"  参考: ほか {len(not_indexed) - 10}件")

    if problems:
        print(f"\n問題 {len(problems)}件:")
        for problem in problems:
            print(f"  - {problem}")
        return 1
    print("問題はありません")
    return 0


if __name__ == "__main__":
    sys.exit(main())
