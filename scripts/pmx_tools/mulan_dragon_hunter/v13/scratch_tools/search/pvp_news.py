"""Search 王者荣耀 official news (pvp.qq.com) by keyword and dump matches.

usage: python -I pvp_news.py <out.json> <keyword> [pages] [list_name]
  list_name: searchNewsKeywordsList (news, default) | searchKeywordsList (videos)
Prints date | title | iNewsId/iDocID | covers.  Detail: public/searchNews.php?p0=18&id=<iNewsId>&source=web_pc
"""
import json
import sys
import time
import urllib.parse
import urllib.request

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
out, kw = sys.argv[1], sys.argv[2]
pages = int(sys.argv[3]) if len(sys.argv) > 3 else 5
lst = sys.argv[4] if len(sys.argv) > 4 else 'searchNewsKeywordsList'
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36'
rows = []
for page in range(1, pages + 1):
    q = urllib.parse.urlencode({'p0': 18, 'p1': lst, 'page': page, 'pagesize': 20, 'order': 'sIdxTime', 'r0': 'cors',
                                'type': 'iTarget', 'source': 'web_pc', 'keyword': kw})
    req = urllib.request.Request('https://apps.game.qq.com/wmp/v3.1/?' + q, headers={'User-Agent': UA, 'Referer': 'https://pvp.qq.com/'})
    with urllib.request.urlopen(req, timeout=30) as r:
        d = json.loads(r.read().decode('utf-8', 'replace'))
    res = (d.get('msg') or {}).get('result') or []
    if not res:
        break
    for it in res:
        row = {'date': it.get('sIdxTime') or it.get('sCreated'), 'title': it.get('sTitle'), 'newsid': it.get('iNewsId'),
               'docid': it.get('iDocID'), 'vid': it.get('iVideoId'), 'covers': [c.get('url') for c in it.get('sCoverList') or [] if c.get('url')]}
        rows.append(row)
        print('%s | %s | news %s | vid %s' % (row['date'], row['title'], row['newsid'], row['vid']))
    time.sleep(0.3)
json.dump(rows, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(rows), 'rows')
