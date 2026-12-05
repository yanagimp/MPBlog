#!/usr/bin/env python3
"""その週（月〜日, 日本時間）の日記をまとめて Buttondown に送る。

環境変数:
  BUTTONDOWN_API_KEY  … 無ければ送らずに中身を表示するだけ（お試し）
  NEWSLETTER_MODE     … "draft"（下書き保存・既定）か "send"（本当に送る）
  WEEK_OF             … 任意。YYYY-MM-DD を入れるとその日を含む週をまとめる
"""
import datetime as dt
import json
import os
import pathlib
import re
import sys
import urllib.request

SITE = "https://yanagimp.github.io/MPBlog"
JST = dt.timezone(dt.timedelta(hours=9))
POSTS = pathlib.Path(__file__).resolve().parent.parent / "_posts"


def week_range():
    day = os.environ.get("WEEK_OF")
    d = dt.date.fromisoformat(day) if day else dt.datetime.now(JST).date()
    mon = d - dt.timedelta(days=d.weekday())
    return mon, mon + dt.timedelta(days=6)


def diary_posts(mon, sun):
    out = []
    for f in sorted(POSTS.glob("*.md")):
        m = re.match(r"(\d{4}-\d{2}-\d{2})-(.+)\.md$", f.name)
        if not m:
            continue
        date = dt.date.fromisoformat(m.group(1))
        if not (mon <= date <= sun):
            continue
        text = f.read_text(encoding="utf-8")
        fm = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S)
        if not fm:
            continue
        head, body = fm.groups()
        if not re.search(r"^categories:.*\bdiary\b", head, re.M):
            continue
        t = re.search(r'^title:\s*"?(.*?)"?\s*$', head, re.M)
        title = t.group(1) if t else m.group(2)
        url = f"{SITE}/diary/{date:%Y/%m/%d}/{m.group(2)}.html"
        out.append((date, title, url, body.strip()))
    return out


def build(mon, sun, posts):
    subject = f"むっぽの日記 {mon:%m/%d}〜{sun:%m/%d}"
    parts = [f"今週（{mon:%m/%d}〜{sun:%m/%d}）の日記です。"]
    for _, title, url, body in posts:
        parts.append(f"## [{title}]({url})\n\n{body}")
    parts.append(f"---\n\nブログ: {SITE}/diary/")
    return subject, "\n\n".join(parts)


def main():
    mon, sun = week_range()
    posts = diary_posts(mon, sun)
    if not posts:
        print(f"{mon}〜{sun} の日記はありません。送りません。")
        return
    subject, body = build(mon, sun, posts)
    key = os.environ.get("BUTTONDOWN_API_KEY")
    mode = os.environ.get("NEWSLETTER_MODE", "draft")
    print(f"件名: {subject}\n日記 {len(posts)} 本 / モード: {mode}\n")
    if not key:
        print("（APIキーが無いので、お試し表示だけ）\n\n" + body)
        return
    payload = {"subject": subject,
               # Markdown として扱ってもらう
               "body": "<!-- buttondown-editor-mode: plaintext -->" + body,
               "status": "about_to_send" if mode == "send" else "draft"}
    req = urllib.request.Request(
        os.environ.get("BUTTONDOWN_API_URL", "https://api.buttondown.com/v1/emails"),
        data=json.dumps(payload).encode(),
        headers={"Authorization": f"Token {key}",
                 "Content-Type": "application/json"},
        method="POST")
    try:
        with urllib.request.urlopen(req) as r:
            print("Buttondown:", r.status, r.read().decode()[:500])
    except urllib.error.HTTPError as e:
        print("Buttondown エラー:", e.code, e.read().decode()[:1000])
        sys.exit(1)


if __name__ == "__main__":
    main()
