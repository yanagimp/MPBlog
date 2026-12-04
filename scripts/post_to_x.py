#!/usr/bin/env python3
"""新しく追加された日記を X にポストする。

使い方: python3 scripts/post_to_x.py _posts/2026-12-05-diary.md [...]

環境変数（GitHub の Secrets に入れる）:
  X_API_KEY, X_API_SECRET, X_ACCESS_TOKEN, X_ACCESS_TOKEN_SECRET
キーが揃っていなければ、投稿せずに文面を表示するだけ（お試し）。
"""
import base64
import hashlib
import hmac
import json
import os
import pathlib
import re
import secrets
import sys
import time
import urllib.parse
import urllib.request

SITE = "https://yanagimp.github.io/MPBlog"
ENDPOINT = os.environ.get("X_API_URL", "https://api.x.com/2/tweets")


def q(s):
    return urllib.parse.quote(str(s), safe="~-._")


def oauth1_header(method, url, keys, extra_params=None, nonce=None, ts=None):
    oauth = {
        "oauth_consumer_key": keys["api_key"],
        "oauth_nonce": nonce or secrets.token_hex(16),
        "oauth_signature_method": "HMAC-SHA1",
        "oauth_timestamp": str(ts or int(time.time())),
        "oauth_token": keys["token"],
        "oauth_version": "1.0",
    }
    params = {**oauth, **(extra_params or {})}
    pstr = "&".join(f"{k}={v}" for k, v in sorted((q(k), q(v)) for k, v in params.items()))
    base = "&".join([method.upper(), q(url), q(pstr)])
    key = f"{q(keys['api_secret'])}&{q(keys['token_secret'])}"
    sig = base64.b64encode(hmac.new(key.encode(), base.encode(), hashlib.sha1).digest()).decode()
    oauth["oauth_signature"] = sig
    return "OAuth " + ", ".join(f'{q(k)}="{q(v)}"' for k, v in sorted(oauth.items()))


def post_info(path):
    p = pathlib.Path(path)
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})-(.+)\.md$", p.name)
    text = p.read_text(encoding="utf-8")
    head = re.match(r"---\n(.*?)\n---\n", text, re.S).group(1)
    title = re.search(r'^title:\s*"?(.*?)"?\s*$', head, re.M).group(1)
    y, mo, d, slug = m.groups()
    url = f"{SITE}/diary/{y}/{mo}/{d}/{slug}.html"
    return f"{int(mo)}/{int(d)}", title, url


def main(paths):
    keys = {
        "api_key": os.environ.get("X_API_KEY"),
        "api_secret": os.environ.get("X_API_SECRET"),
        "token": os.environ.get("X_ACCESS_TOKEN"),
        "token_secret": os.environ.get("X_ACCESS_TOKEN_SECRET"),
    }
    live = all(keys.values())
    failed = False
    for path in paths:
        date, title, url = post_info(path)
        text = f"日記を書きました（{date}）\n「{title}」\n{url}"
        print("---\n" + text)
        if not live:
            print("（X のキーが無いので、お試し表示だけ）")
            continue
        req = urllib.request.Request(
            ENDPOINT, data=json.dumps({"text": text}).encode(), method="POST",
            headers={"Authorization": oauth1_header("POST", ENDPOINT, keys),
                     "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req) as r:
                print("X:", r.status, r.read().decode()[:300])
        except urllib.error.HTTPError as e:
            print("X エラー:", e.code, e.read().decode()[:1000])
            failed = True
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main(sys.argv[1:])
