#!/usr/bin/env python3
"""公開前の走査。個人情報、キー、トークン、保存先パスの残りを見つける。

使い方:
  python3 check_publish.py <フォルダ>

1件でも見つかれば、その場所を表示して終了コード1で終わる。
公開を止めて、中身を確かめること。
"""
import os
import re
import sys

PATTERNS = [
    ("メールアドレス", re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")),
    ("電話番号らしき並び", re.compile(r"\b0\d{1,4}-\d{1,4}-\d{4}\b")),
    ("キー・トークンらしき文字列", re.compile(
        r"(?i)(api[_-]?key|access[_-]?token|secret|password|passwd)\s*[:=]\s*\S+")),
    ("GitHubトークンらしき文字列", re.compile(r"\b(ghp|gho|github_pat)_[A-Za-z0-9_]{20,}")),
    ("ローカルパス", re.compile(r"(/home/|/Users/|[A-Za-z]:\\Users\\)")),
    ("素材の保存先", re.compile(r"\braw/")),
]
TEXT_EXT = {".html", ".md", ".js", ".css", ".json", ".txt", ".py", ".csv"}


def scan(folder):
    hits = []
    for dirpath, dirnames, filenames in os.walk(folder):
        dirnames[:] = [d for d in dirnames if d != ".git"]
        for fn in sorted(filenames):
            if os.path.splitext(fn)[1].lower() not in TEXT_EXT:
                continue
            path = os.path.join(dirpath, fn)
            with open(path, encoding="utf-8", errors="replace") as f:
                for lineno, line in enumerate(f, 1):
                    for label, pattern in PATTERNS:
                        if pattern.search(line):
                            rel = os.path.relpath(path, folder)
                            hits.append(f"{rel}:{lineno} {label}")
    return hits


def main():
    if len(sys.argv) < 2:
        print("使い方: python3 check_publish.py <フォルダ>", file=sys.stderr)
        sys.exit(1)
    hits = scan(sys.argv[1])
    if hits:
        print(f"疑わしい箇所 {len(hits)}件。公開を止めて確かめてください。")
        for hit in hits:
            print(hit)
        sys.exit(1)
    print("疑わしい箇所はありません")


if __name__ == "__main__":
    main()
