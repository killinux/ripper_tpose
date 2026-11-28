"""Sogou web search from the command line: title | real URL (data-url) | snippet.

usage: python -I sogou.py <out_dir> <query> [query...]
"""
import html
import os
import re
import sys
import time
import urllib.parse
import urllib.request

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
out_dir = sys.argv[1]
os.makedirs(out_dir, exist_ok=True)
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36'


def clean(s):
    s = re.sub(r'<script.*?</script>', '', s, flags=re.S)
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', s))).strip()


for qi, q in enumerate(sys.argv[2:]):
    url = 'https://www.sogou.com/web?' + urllib.parse.urlencode({'query': q})
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept-Language': 'zh-CN,zh;q=0.9'})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            t = r.read().decode('utf-8', 'replace')
    except Exception as e:  # noqa: BLE001
        print('##', q, 'ERROR', e)
        continue
    fn = os.path.join(out_dir, 'sogou_%s.html' % re.sub(r'[^\w]+', '_', q)[:40])
    open(fn, 'w', encoding='utf-8').write(t)
    print('##', q)
    if 'antispider' in t or '验证码' in t[:5000]:
        print('   (captcha page)')
    # each result block: <div class="vrwrap" ...> or <div class="rb" ...>; take h3 title + nearest data-url + text
    blocks = re.split(r'<div class="(?:vrwrap|rb)"', t)[1:]
    seen = set()
    for blk in blocks:
        h3 = re.search(r'<h3[^>]*>(.*?)</h3>', blk, flags=re.S)
        if not h3:
            continue
        title = clean(h3.group(1))
        du = re.search(r'data-url="([^"]+)"', blk)
        href = du.group(1) if du else (re.search(r'href="([^"]+)"', h3.group(1)) or [None, ''])[1]
        if (title, href) in seen:
            continue
        seen.add((title, href))
        body = clean(blk[h3.end():])[:170]
        print(' -', title[:90])
        print('   ', html.unescape(href))
        print('   ', body)
    time.sleep(1.5)
