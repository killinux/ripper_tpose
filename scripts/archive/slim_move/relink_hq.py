# -*- coding: utf-8 -*-
"""Gallery pages: links to a plain version that was not kept -> the HQ-material version of the same look.

python relink_hq.py [--apply] [page.html ...]       (default pages: scripts/*/html/*.html, html/*.html of the repo)

  Stellar Blade   .../blend/<look>/<X>.blend           ->  .../blend/<look>/<X>_HQ.blend
  VindictusNA     .../<fmt>/<look>/<look>[_view].ext   ->  .../<fmt>/<look>_HD/<look>_HD[_view].ext
                  .../pmx/<look>/preview*.png          ->  .../pmx/<look>_HD/preview*.png   (moved there)
                  .../<fmt>/<look>  (the folder)        ->  .../<fmt>/<look>_HD

Only links whose new target is in the keep plan are rewritten; URL links stay URL-encoded, backslash paths stay
backslash paths.  Line endings are kept.  rewrite(text, tables) is the edit itself (also used to build a commit
from HEAD's text of a page another window has uncommitted changes in).
"""
import collections
import glob
import os
import re
import sys
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import migrate  # noqa: E402

REPO = r'E:\code\othercode\ripper_tpose'
RX_URL = re.compile(r'file:///([A-Za-z]:/[^"\'<>\s)]+)', re.I)
RX_PATH = re.compile(r'(?<![/\w])([A-Za-z]:(?:\\\\|\\|/)game_export(?:\\\\|\\|/)[^"\'<>|?*\r\n]+?)(?=["\'<>|?*\r\n]|&quot;|$)', re.I)
PREFIX = 'e:\\game_export\\'


def build():
    plan = migrate.build_plan(None)
    keep = {}
    plain = set()
    keep_dirs = {}
    plain_dirs = set()
    for rel, s, m, nl, ino, cat, act in plan:
        relp = '\\'.join(rel)
        dst = migrate.REMAP.get(relp, relp)
        if act == 'keep':
            keep[dst.lower()] = dst
            parts = dst.split('\\')
            for i in range(1, len(parts)):
                keep_dirs['\\'.join(parts[:i]).lower()] = '\\'.join(parts[:i])
            if dst != relp:
                plain.add(relp.lower())
        elif cat == 'S-plain':
            plain.add(relp.lower())
            for i in range(4, len(rel)):
                plain_dirs.add('\\'.join(rel[:i]).lower())
    return keep, keep_dirs, plain, plain_dirs - set(keep_dirs)


def new_target(rel, keep, keep_dirs, plain, plain_dirs):
    """rel (lower-case, under game_export) of a plain file / folder -> kept counterpart (real case) or None"""
    parts = rel.split('\\')
    if rel in plain:
        cands = []
        if rel.endswith('.blend'):
            cands.append(rel[:-6] + '_hq.blend')
        if len(parts) >= 5:
            look = parts[3]
            name = parts[4]
            if name.startswith(look):
                cands.append('\\'.join(parts[:3] + [look + '_hd', look + '_hd' + name[len(look):]] + parts[5:]))
            cands.append('\\'.join(parts[:3] + [look + '_hd'] + parts[4:]))
        for c in cands:
            if c in keep:
                return keep[c]
    if rel in plain_dirs and len(parts) == 4:
        c = '\\'.join(parts[:3] + [parts[3] + '_hd'])
        if c in keep_dirs:
            return keep_dirs[c]
    return None


def rewrite(text, tables):
    """-> (new text, Counter(url=..., path=...))"""
    count = collections.Counter()

    def sub_url(m):
        dec = urllib.parse.unquote(m.group(1)).replace('/', '\\')
        low = dec.lower()
        if not low.startswith(PREFIX):
            return m.group(0)
        new = new_target(low[len(PREFIX):].rstrip('\\'), *tables)
        if not new:
            return m.group(0)
        count['url'] += 1
        return 'file:///' + urllib.parse.quote((dec[:len(PREFIX)] + new).replace('\\', '/'), safe="/:()!*'~,;=+&$@")

    def sub_path(m):
        g = m.group(1)
        double = '\\\\' in g
        fwd = '/' in g and '\\' not in g
        norm = g.replace('\\\\', '\\').replace('/', '\\')
        low = norm.lower()
        if not low.startswith(PREFIX):
            return g
        new = new_target(low[len(PREFIX):].rstrip('\\'), *tables)
        if not new:
            return g
        count['path'] += 1
        out = norm[:len(PREFIX)] + new
        if double:
            out = out.replace('\\', '\\\\')
        elif fwd:
            out = out.replace('\\', '/')
        return out

    new_text = RX_URL.sub(sub_url, text)
    new_text = RX_PATH.sub(sub_path, new_text)
    return new_text, count


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    args = sys.argv[1:]
    apply = '--apply' in args
    pages = [a for a in args if not a.startswith('--')] or sorted(
        glob.glob(os.path.join(REPO, 'scripts', '*', 'html', '*.html')) + glob.glob(os.path.join(REPO, 'html', '*.html')))
    tables = build()
    for page in pages:
        with open(page, 'rb') as f:
            raw = f.read()
        text = raw.decode('utf-8')
        new_text, count = rewrite(text, tables)
        if new_text != text:
            print('%-60s 改 %d 处 URL、%d 处路径' % (os.path.relpath(page, REPO)[:60], count['url'], count['path']))
            if apply:
                with open(page, 'wb') as f:
                    f.write(new_text.encode('utf-8'))
    if not apply:
        print('（预览。加 --apply 才写回页面）')


if __name__ == '__main__':
    main()
