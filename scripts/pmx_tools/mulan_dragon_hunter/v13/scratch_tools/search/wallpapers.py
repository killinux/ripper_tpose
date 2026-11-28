"""Search the official 王者荣耀 wallpaper list (pvp.qq.com/web201605/wallpaper.shtml) by name.

usage: python -I wallpapers.py <out.json> <type_id> <keyword> [keyword...]
  type_id 2 = PC wallpapers (sProdImgNo_1..8 = sizes); others may exist (1 = ?)
Prints every matching item with all image URLs at full size ('/200' thumbnail suffix -> '/0').
"""
import json
import sys
import time
import urllib.parse
import urllib.request

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
out, type_id, keys = sys.argv[1], sys.argv[2], sys.argv[3:]
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36'
BASE = ('https://apps.game.qq.com/cgi-bin/ams/module/ishow/V1.0/query/workList_inc.cgi?activityId=2735&sVerifyCode=ABCD'
        '&sDataType=JSON&iListNum=20&totalpage=0&page={page}&iOrder=0&iSortNumClose=1&iAMSActivityId=51991&_everyRead=true'
        '&iTypeId={tid}&iFlowId=267733&iActId=2735&iModuleId=2735&_={ts}')


def get(page):
    url = BASE.format(page=page, tid=type_id, ts=int(time.time() * 1000))
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Referer': 'https://pvp.qq.com/web201605/wallpaper.shtml'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode('utf-8'))


first = get(0)
pages = int(first.get('iTotalPages', 1))
print('type', type_id, 'total', first.get('iTotalLines'), 'pages', pages)
hits = []
for p in range(pages):
    d = first if p == 0 else get(p)
    for it in d.get('List', []):
        name = urllib.parse.unquote(it.get('sProdName', ''))
        if any(k in name for k in keys):
            imgs = {}
            for k, v in it.items():
                if k.startswith('sProdImgNo_') and v:
                    u = urllib.parse.unquote(v)
                    if u.endswith('/200'):
                        u = u[:-4] + '/0'
                    imgs[k] = u
            item = {'name': name, 'date': urllib.parse.unquote(it.get('dtInputDT', '')), 'id': it.get('iProdId'), 'imgs': imgs}
            hits.append(item)
            print(json.dumps(item, ensure_ascii=False))
    time.sleep(0.2)
json.dump(hits, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(hits), 'hits ->', out)
