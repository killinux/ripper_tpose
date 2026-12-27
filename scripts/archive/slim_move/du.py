# -*- coding: utf-8 -*-
"""Size tree from index.sqlite.

python du.py <root path> [--depth 1] [--min-gb 0.05] [--ext] [--fmt]

logical = sum of sizes; unique = hard links counted once (files >= 1 MB carry a file id);
"links out" = bytes whose other links are OUTSIDE the listed directory.
"""
import argparse
import collections
import os
import sqlite3
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))


def load(con, prefix):
    q = "SELECT path, size, mtime, nlink, ino FROM files WHERE path LIKE ? ESCAPE '|'"
    like = prefix.replace('|', '||').replace('%', '|%').replace('_', '|_') + '\\%'
    return con.execute(q, (like,)).fetchall()


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser()
    ap.add_argument('root')
    ap.add_argument('--db', default=os.path.join(HERE, 'index.sqlite'))
    ap.add_argument('--depth', type=int, default=1)
    ap.add_argument('--min-gb', type=float, default=0.0)
    ap.add_argument('--ext', action='store_true', help='also break down by extension')
    ap.add_argument('--top', type=int, default=0, help='only the N biggest rows per level')
    a = ap.parse_args()
    root = a.root.rstrip('\\')
    con = sqlite3.connect(a.db)
    rows = load(con, root)
    n0 = len(root) + 1
    # where does every multi-link file id live (inside this root)?
    ino_paths = collections.defaultdict(list)
    for p, s, m, nl, ino in rows:
        if nl > 1 and ino:
            ino_paths[ino].append(p)
    agg = {}

    def node(key):
        d = agg.get(key)
        if d is None:
            d = agg[key] = dict(files=0, logical=0, inos=set(), unique=0, newest=0.0, shared_out=0)
        return d

    for p, s, m, nl, ino in rows:
        rel = p[n0:].split('\\')
        for depth in range(0, min(a.depth, len(rel) - 1) + 1):
            key = tuple(rel[:depth])
            d = node(key)
            d['files'] += 1
            d['logical'] += s
            if m > d['newest']:
                d['newest'] = m
            if nl > 1 and ino:
                if ino not in d['inos']:
                    d['inos'].add(ino)
                    d['unique'] += s
                    # links that live outside this node (other dirs of the index or beyond)
                    inside = sum(1 for q in ino_paths[ino] if tuple(q[n0:].split('\\')[:depth]) == key)
                    if inside < nl:
                        d['shared_out'] += s
            else:
                d['unique'] += s
    keys = sorted(agg, key=lambda k: (k[:-1], -agg[k]['logical']))
    by_parent = collections.defaultdict(list)
    for k in keys:
        if k:
            by_parent[k[:-1]].append(k)

    def emit(k, indent):
        d = agg[k]
        name = '\\'.join(k[-1:]) if k else root
        print('%s%-*s %8.2f GB  uniq %8.2f  shared-out %7.2f  %7d files  %s' % (
            '  ' * indent, max(1, 46 - 2 * indent), name[:46 - 2 * indent], d['logical'] / 2 ** 30,
            d['unique'] / 2 ** 30, d['shared_out'] / 2 ** 30, d['files'],
            time.strftime('%m-%d %H:%M', time.localtime(d['newest'])) if d['newest'] else '-'))
        kids = by_parent.get(k, [])
        kids = sorted(kids, key=lambda c: -agg[c]['logical'])
        shown = 0
        rest_n = rest_b = 0
        for c in kids:
            if agg[c]['logical'] / 2 ** 30 < a.min_gb or (a.top and shown >= a.top):
                rest_n += 1
                rest_b += agg[c]['logical']
                continue
            shown += 1
            emit(c, indent + 1)
        if rest_n:
            print('%s(+ %d smaller: %.2f GB)' % ('  ' * (indent + 1), rest_n, rest_b / 2 ** 30))

    emit((), 0)
    if a.ext:
        ext = collections.Counter()
        cnt = collections.Counter()
        for p, s, m, nl, ino in rows:
            e = os.path.splitext(p)[1].lower() or '(none)'
            ext[e] += s
            cnt[e] += 1
        print('\nby extension:')
        for e, b in ext.most_common(25):
            print('  %-10s %8.2f GB %7d' % (e, b / 2 ** 30, cnt[e]))


if __name__ == '__main__':
    main()
