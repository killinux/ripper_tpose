# -*- coding: utf-8 -*-
"""Ad-hoc queries on index.sqlite.

python q.py ls <dir> [--depth N]        direct listing of one directory (dirs with sizes, files)
python q.py find <regex> [--root R] [--dirs] [--limit N]   paths matching (case-insensitive)
python q.py recent <hours> [--root R]   files written in the last N hours, grouped by 4-level dir
"""
import collections
import os
import re
import sqlite3
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))


def like(prefix):
    return prefix.replace('|', '||').replace('%', '|%').replace('_', '|_') + '\\%'


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    con = sqlite3.connect(os.path.join(HERE, 'index.sqlite'))
    cmd = sys.argv[1]
    args = sys.argv[2:]

    def opt(name, default=None):
        if name in args:
            i = args.index(name)
            v = args[i + 1]
            del args[i:i + 2]
            return v
        return default

    def flag(name):
        if name in args:
            args.remove(name)
            return True
        return False

    if cmd == 'ls':
        depth = int(opt('--depth', 1))
        d = args[0].rstrip('\\')
        rows = con.execute("SELECT path, size, mtime, nlink FROM files WHERE path LIKE ? ESCAPE '|'", (like(d),)).fetchall()
        n0 = len(d) + 1
        dirs = collections.Counter()
        dn = collections.Counter()
        files = []
        for p, s, m, nl in rows:
            rel = p[n0:].split('\\')
            if len(rel) <= depth:
                files.append(('\\'.join(rel), s, m, nl))
            else:
                k = '\\'.join(rel[:depth])
                dirs[k] += s
                dn[k] += 1
        print('%s   %.2f GB  %d files' % (d, sum(r[1] for r in rows) / 2 ** 30, len(rows)))
        for k, b in sorted(dirs.items()):
            print('  [D] %-70s %9.1f MB %6d files' % (k, b / 2 ** 20, dn[k]))
        for name, s, m, nl in sorted(files):
            print('      %-70s %9.1f MB  %s%s' % (name, s / 2 ** 20, time.strftime('%Y-%m-%d %H:%M', time.localtime(m)),
                                                  '  links=%d' % nl if nl > 1 else ''))
    elif cmd == 'find':
        root = opt('--root')
        limit = int(opt('--limit', 60))
        want_dirs = flag('--dirs')
        rx = re.compile(args[0], re.I)
        q = "SELECT path, size, mtime FROM files"
        par = ()
        if root:
            q += " WHERE path LIKE ? ESCAPE '|'"
            par = (like(root.rstrip('\\')),)
        hit = collections.Counter()
        hn = collections.Counter()
        for p, s, m in con.execute(q, par):
            if want_dirs:
                d = os.path.dirname(p)
                parts = d.split('\\')
                # the shallowest directory whose own name matches
                for i in range(1, len(parts)):
                    if rx.search(parts[i]):
                        k = '\\'.join(parts[:i + 1])
                        hit[k] += s
                        hn[k] += 1
                        break
            elif rx.search(p):
                hit[p] += s
                hn[p] += 1
        print('%d matches, %.2f GB' % (len(hit), sum(hit.values()) / 2 ** 30))
        for k, b in hit.most_common(limit):
            print('  %9.1f MB %6d  %s' % (b / 2 ** 20, hn[k], k))
    elif cmd == 'recent':
        root = opt('--root')
        lvl = int(opt('--level', 4))
        hours = float(args[0])
        t = time.time() - hours * 3600
        q = "SELECT path, size, mtime FROM files WHERE mtime > ?"
        par = [t]
        if root:
            q += " AND path LIKE ? ESCAPE '|'"
            par.append(like(root.rstrip('\\')))
        g = collections.defaultdict(lambda: [0, 0, 0.0])
        for p, s, m in con.execute(q, par):
            k = '\\'.join(p.split('\\')[:lvl])
            g[k][0] += 1
            g[k][1] += s
            g[k][2] = max(g[k][2], m)
        for k, (n, b, m) in sorted(g.items(), key=lambda kv: -kv[1][2]):
            print('  %s  %5d files %9.1f MB  %s' % (time.strftime('%m-%d %H:%M', time.localtime(m)), n, b / 2 ** 20, k))


if __name__ == '__main__':
    main()
