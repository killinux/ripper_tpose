# Bilibili video search through the WBI-signed endpoint (the plain one answers -1200 to scripts).
#   python bili_search.py "keyword" ["keyword" ...]
import hashlib
import http.cookiejar
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from functools import reduce

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
TAB = [46, 47, 18, 2, 53, 8, 23, 32, 15, 50, 10, 31, 58, 3, 45, 35, 27, 43, 5, 49, 33, 9, 42, 19, 29, 28, 14, 39, 12, 38,
       41, 13, 37, 48, 7, 16, 24, 55, 40, 61, 26, 17, 0, 1, 60, 51, 30, 4, 22, 25, 54, 21, 56, 59, 6, 63, 57, 62, 11, 36,
       20, 34, 44, 52]
jar = http.cookiejar.CookieJar()
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))


def get(url, ref="https://www.bilibili.com/"):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Referer": ref, "Accept-Language": "zh-CN,zh;q=0.9"})
    return op.open(req, timeout=30).read()


get("https://www.bilibili.com/")
nav = json.loads(get("https://api.bilibili.com/x/web-interface/nav"))
img = nav["data"]["wbi_img"]
orig = img["img_url"].rsplit("/", 1)[1].split(".")[0] + img["sub_url"].rsplit("/", 1)[1].split(".")[0]
mixin = reduce(lambda s, i: s + orig[i], TAB, "")[:32]


def signed(params):
    params = dict(params, wts=int(time.time()))
    params = {k: "".join(c for c in str(v) if c not in "!'()*") for k, v in sorted(params.items())}
    q = urllib.parse.urlencode(params)
    return q + "&w_rid=" + hashlib.md5((q + mixin).encode()).hexdigest()


import os
STYPE = os.environ.get("BILI_STYPE", "video")
for kw in sys.argv[1:]:
    for page in (1, 2):
        url = "https://api.bilibili.com/x/web-interface/wbi/search/type?" + signed(
            {"search_type": STYPE, "keyword": kw, "page": page})
        d = json.loads(get(url, "https://search.bilibili.com/all?keyword=" + urllib.parse.quote(kw)))
        if d.get("code") != 0:
            print("==", kw, "code", d.get("code"), d.get("message"))
            break
        res = (d.get("data") or {}).get("result") or []
        print("== %s (page %d, %d results of %s)" % (kw, page, len(res), (d.get("data") or {}).get("numResults")))
        for r in res:
            t = re.sub("<[^>]+>", "", r.get("title", ""))
            if STYPE == "article":
                print("   %s | %s | view %s | mid %s | https://www.bilibili.com/read/cv%s | imgs %s" % (time.strftime("%Y-%m-%d", time.localtime(r.get("pub_time", 0))),
                      t[:70], r.get("view"), r.get("mid"), r.get("id"), (r.get("image_urls") or [])[:3]))
            else:
                print("   %s | %s | play %s | %s | %s" % (time.strftime("%Y-%m-%d", time.localtime(r.get("pubdate", 0))),
                      t[:70], r.get("play"), r.get("author"), r.get("arcurl")))
        time.sleep(2)
