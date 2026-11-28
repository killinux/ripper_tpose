"""List 星之破晓 (game 'wedo') official news / videos whose title matches keywords.

usage: python -I poxiao_news.py <out.json> <keyword> [keyword...]
API (from poxiao.qq.com/web20240426/js/news.js): app.ingame.qq.com/gingame/content/content_list_by_channel
  game=wedo, ingame_channel_id = 6231 latest / 6179 news / 6248 notice / 6265 activity / 6858 video / 6214 banner
"""
import json
import re
import sys
import time
import urllib.parse
import urllib.request

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
out, keys = sys.argv[1], sys.argv[2:]
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36'


def get(chan, start, num=20):
    q = urllib.parse.urlencode({'game': 'wedo', 'order': 1, 'start': start, 'num': num, 'ingame_channel_id': chan, 'callback': 'cb'})
    req = urllib.request.Request('https://app.ingame.qq.com/gingame/content/content_list_by_channel?' + q,
                                 headers={'User-Agent': UA, 'Referer': 'https://poxiao.qq.com/web20240426/news.html'})
    with urllib.request.urlopen(req, timeout=30) as r:
        t = r.read().decode('utf-8', 'replace')
    m = re.search(r'^\s*\w+\((.*)\)\s*;?\s*$', t, flags=re.S)
    return json.loads(m.group(1) if m else t)


hits = []
for chan in (6231, 6179, 6858, 6248, 6265):
    start = 0
    total = None
    while True:
        try:
            d = get(chan, start)
        except Exception as e:  # noqa: BLE001
            print('chan', chan, 'start', start, 'ERROR', e)
            break
        data = d.get('data') or {}
        items = data.get('list') or data.get('content_list') or data.get('items') or []
        if total is None:
            total = data.get('total') or data.get('total_num')
            print('chan', chan, 'total', total, 'keys', list(data.keys())[:8])
        if not items:
            break
        for it in items:
            info = it.get('content_info') or {}
            title = info.get('sTitle') or it.get('title') or ''
            if any(k in title for k in keys):
                rec = {'chan': chan, 'id': it.get('content_id'), 'title': title, 'time': info.get('sCreated') or info.get('dtCreateTime'),
                       'covers': [c.get('url') for c in (info.get('sCoverList') or [])], 'vid': info.get('sVID') or info.get('sVid')}
                hits.append(rec)
                print(json.dumps(rec, ensure_ascii=False))
        start += len(items)
        if total and start >= int(total):
            break
        time.sleep(0.15)
json.dump(hits, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(hits), 'hits')
