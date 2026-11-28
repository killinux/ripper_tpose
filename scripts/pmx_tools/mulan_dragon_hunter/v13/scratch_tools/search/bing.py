"""Bing web search from the command line (titles + URLs + snippets).

usage: python -I bing.py <out_dir> <query> [query...]
Uses the environment's HTTPS proxy (urllib picks it up).  Saves the raw HTML per query.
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
    return html.unescape(re.sub(r'<[^>]+>', '', s)).strip()


for qi, q in enumerate(sys.argv[2:]):
    url = 'https://www.bing.com/search?' + urllib.parse.urlencode({'q': q, 'setlang': 'zh-Hans', 'cc': 'CN', 'count': '30'})
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept-Language': 'zh-CN,zh;q=0.9'})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            t = r.read().decode('utf-8', 'replace')
    except Exception as e:  # noqa: BLE001
        print('##', q, 'ERROR', e)
        continue
    open(os.path.join(out_dir, 'bing_%02d.html' % qi), 'w', encoding='utf-8').write(t)
    print('##', q)
    for m in re.finditer(r'<li class="b_algo"(.*?)</li>', t, flags=re.S):
        blk = m.group(1)
        a = re.search(r'<h2[^>]*>\s*<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', blk, flags=re.S)
        if not a:
            continue
        href = html.unescape(a.group(1))
        # Bing wraps results in /ck/a?...&u=a1<base64url>; decode when present
        mu = re.search(r'[?&]u=a1([^&]+)', href)
        if mu:
            import base64
            s = mu.group(1)
            try:
                href = base64.urlsafe_b64decode(s + '=' * (-len(s) % 4)).decode('utf-8', 'replace')
            except Exception:  # noqa: BLE001
                pass
        snip = re.search(r'<p[^>]*>(.*?)</p>', blk, flags=re.S)
        print(' -', clean(a.group(2))[:90])
        print('   ', href)
        if snip:
            print('   ', clean(snip.group(1))[:160])
    time.sleep(1.0)
