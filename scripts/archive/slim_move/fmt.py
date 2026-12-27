# -*- coding: utf-8 -*-
"""Per game: bytes by <format> dir (level 2 under a character), and the game's own _xxx dirs.

python fmt.py [game ...]
"""
import collections
import os
import sqlite3
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = 'E:\\game_export'


def gb(b):
    return '%8.2f' % (b / 2 ** 30)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    only = set(sys.argv[1:])
    con = sqlite3.connect(os.path.join(HERE, 'index.sqlite'))
    rows = con.execute("SELECT path, size, mtime, nlink, ino FROM files WHERE root=?", (ROOT,)).fetchall()
    games = collections.defaultdict(list)
    for p, s, m, nl, ino in rows:
        rel = p[len(ROOT) + 1:].split('\\')
        if len(rel) == 1:
            continue
        games[rel[0]].append((rel[1:], s, m, nl, ino))
    for g in sorted(games, key=lambda k: -sum(x[1] for x in games[k])):
        if only and g not in only:
            continue
        items = games[g]
        tot = sum(x[1] for x in items)
        print('\n=== %s  %s GB  %d files' % (g, gb(tot).strip(), len(items)))
        special = collections.Counter()
        special_n = collections.Counter()
        fmt_b = collections.Counter()
        fmt_models = collections.defaultdict(set)
        fmt_ext = collections.defaultdict(collections.Counter)
        fmt_extn = collections.defaultdict(collections.Counter)
        chars = set()
        loose = 0
        for rel, s, m, nl, ino in items:
            if len(rel) == 1:
                loose += s
                continue
            if rel[0].startswith('_'):
                key = rel[0] if len(rel) == 2 else rel[0] + '\\' + rel[1]
                special[key] += s
                special_n[key] += 1
                continue
            chars.add(rel[0])
            if len(rel) == 2:
                fmt_b['(character root files)'] += s
                continue
            f = rel[1]
            fmt_b[f] += s
            if len(rel) >= 4:
                fmt_models[f].add((rel[0], rel[2]))
            e = os.path.splitext(rel[-1])[1].lower() or '(none)'
            fmt_ext[f][e] += s
            fmt_extn[f][e] += 1
        print('  characters: %d   loose files at game root: %s GB' % (len(chars), gb(loose).strip()))
        for f, b in fmt_b.most_common():
            exts = ', '.join('%s %.1f GB x%d' % (e, eb / 2 ** 30, fmt_extn[f][e]) for e, eb in fmt_ext[f].most_common(5))
            print('  %-28s %s GB  %4d model dirs   %s' % (f[:28], gb(b), len(fmt_models[f]), exts))
        if special:
            print('  -- special dirs:')
            for k, b in special.most_common(40):
                if b < 20 * 2 ** 20 and len(special) > 12:
                    continue
                print('  %-60s %s GB %6d files' % (k[:60], gb(b), special_n[k]))


if __name__ == '__main__':
    main()
