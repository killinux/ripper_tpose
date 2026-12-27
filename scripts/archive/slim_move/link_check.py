# -*- coding: utf-8 -*-
"""Gallery / tutorial pages: which links into E:\\game_export stop working after the move (target not kept on D:).

python link_check.py [--after] [--show N] [page.html ...]

Default pages: scripts/*/html/*.html and html/*.html of the repo.  A link "survives" when its target is in the keep
plan (so it exists as D:\\game_export\\<same path>, reachable through the E:\\game_export junction).
--after: test real existence on disk instead of the plan (use once the junction is in place).
"""
import collections
import glob
import os
import re
import sys
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import classify  # noqa: E402
import migrate  # noqa: E402

REPO = r'E:\code\othercode\ripper_tpose'
RX_URL = re.compile(r'file:///([A-Za-z]:/[^"\'<>\s)]+)', re.I)
RX_PATH = re.compile(r'(?<![/\w])([A-Za-z]:(?:\\\\|\\|/)game_export(?:\\\\|\\|/)[^"\'<>|?*\r\n]+?)(?=["\'<>|?*\r\n]|&quot;|$)', re.I)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    args = sys.argv[1:]
    after = '--after' in args
    show = 0
    if '--show' in args:
        i = args.index('--show')
        show = int(args[i + 1])
        del args[i:i + 2]
    args = [a for a in args if not a.startswith('--')]
    pages = args or sorted(glob.glob(os.path.join(REPO, 'scripts', '*', 'html', '*.html')) +
                           glob.glob(os.path.join(REPO, 'html', '*.html')))
    plan = migrate.build_plan(None)
    cat_of = {'\\'.join(p[0]).lower(): (p[5], p[6]) for p in plan}
    dirs_keep = set()
    dirs_all = set()
    for p in plan:
        parts = [x.lower() for x in p[0]]
        for i in range(1, len(parts)):
            d = '\\'.join(parts[:i])
            dirs_all.add(d)
            if p[6] == 'keep':
                dirs_keep.add(d)
    total = collections.Counter()
    for page in pages:
        try:
            text = open(page, encoding='utf-8', errors='replace').read()
        except OSError:
            continue
        targets = set()
        for m in RX_URL.finditer(text):
            targets.add(urllib.parse.unquote(m.group(1)).replace('/', '\\'))
        for m in RX_PATH.finditer(text):
            targets.add(m.group(1).replace('\\\\', '\\').replace('/', '\\'))
        res = collections.Counter()
        dead = collections.defaultdict(list)
        for t in targets:
            tl = t.lower().rstrip('\\')
            if not tl.startswith('e:\\game_export'):
                continue
            rel = tl[len('e:\\game_export'):].lstrip('\\')
            if after:
                ok = os.path.exists('\\\\?\\' + t)
                res['ok' if ok else 'dead'] += 1
                if not ok:
                    dead['dead'].append(t)
                continue
            if not rel or rel in dirs_keep:
                res['ok'] += 1
            elif rel in cat_of:
                cat, act = cat_of[rel]
                if act == 'keep':
                    res['ok'] += 1
                else:
                    res[cat] += 1
                    dead[cat].append(t)
            elif rel in dirs_all:
                # a directory that only holds dropped files
                cat = next((c for r, (c, a2) in cat_of.items() if r.startswith(rel + '\\')), '?')
                res[cat] += 1
                dead[cat].append(t)
            else:
                res['already-dead'] += 1
                dead['already-dead'].append(t)
        if not res:
            continue
        total.update(res)
        bad = {k: v for k, v in res.items() if k != 'ok'}
        print('%-62s 链接 %5d  清理后仍有效 %5d  失效: %s' % (os.path.relpath(page, REPO)[:62], sum(res.values()), res['ok'],
                                                    ', '.join('%s %d' % kv for kv in sorted(bad.items())) or '无'))
        for k, lst in dead.items():
            for t in lst[:show]:
                print('      [%s] %s' % (k, t))
    print('\n合计: %s' % dict(total))


if __name__ == '__main__':
    main()
