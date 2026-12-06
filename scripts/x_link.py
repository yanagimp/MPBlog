#!/usr/bin/env python3
"""日記から、文面入りの X 投稿画面へのリンクを作る。

使い方: python3 scripts/x_link.py _posts/2026-12-05-diary.md
"""
import pathlib
import re
import sys
import urllib.parse

SITE = "https://yanagimp.github.io/MPBlog"

for path in sys.argv[1:]:
    p = pathlib.Path(path)
    y, mo, d, slug = re.match(r"(\d{4})-(\d{2})-(\d{2})-(.+)\.md$", p.name).groups()
    head = re.match(r"---\n(.*?)\n---\n", p.read_text(encoding="utf-8"), re.S).group(1)
    title = re.search(r'^title:\s*"?(.*?)"?\s*$', head, re.M).group(1)
    url = f"{SITE}/diary/{y}/{mo}/{d}/{slug}.html"
    text = f"日記を書きました（{int(mo)}/{int(d)}）\n「{title}」\n{url}"
    print("https://x.com/intent/post?text=" + urllib.parse.quote(text))
