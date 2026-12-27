#!/usr/bin/env python3
"""テーマごとの文字数と数字の数を測り、薄いテーマを見つける。

使い方:
  python3 measure_themes.py <街のフォルダ>

theme01.html〜theme17.html と analysis01.html〜analysis05.html の
本文（タグとスクリプトを除く）の文字数、数字の数、グラフ・表の有無を出す。
"""
import os
import re
import sys

TAG_RE = re.compile(r"<[^>]+>")
SCRIPT_STYLE_RE = re.compile(r"<(script|style)[^>]*>.*?</\1>", re.S | re.I)
NUMBER_RE = re.compile(r"\d[\d,]*\.?\d*")


def measure(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        src = f.read()
    has_chart = "canvas" in src.lower()
    has_table = "<table" in src.lower()
    body = SCRIPT_STYLE_RE.sub(" ", src)
    text = TAG_RE.sub(" ", body)
    text = re.sub(r"\s+", " ", text).strip()
    return len(text), len(NUMBER_RE.findall(text)), has_chart, has_table


def main():
    if len(sys.argv) < 2:
        print("使い方: python3 measure_themes.py <街のフォルダ>", file=sys.stderr)
        sys.exit(1)
    folder = sys.argv[1]
    total_chars = 0
    total_numbers = 0
    thin = []
    for prefix, count in (("theme", 17), ("analysis", 5)):
        for i in range(1, count + 1):
            name = f"{prefix}{i:02d}.html"
            path = os.path.join(folder, name)
            if not os.path.isfile(path):
                print(f"{name}: なし")
                thin.append(name)
                continue
            chars, numbers, chart, table = measure(path)
            marks = []
            if chart:
                marks.append("グラフ")
            if table:
                marks.append("表")
            print(f"{name}: {chars}文字 数字{numbers}件 {'・'.join(marks) or 'グラフ・表なし'}")
            if prefix == "theme":
                total_chars += chars
                total_numbers += numbers
                if chars < 200 or numbers < 5 or not (chart or table):
                    thin.append(name)
    print(f"テーマ合計: {total_chars}文字 数字{total_numbers}件")
    if thin:
        print("薄い・不足: " + ", ".join(thin))
    else:
        print("薄いテーマはありません")


if __name__ == "__main__":
    main()
