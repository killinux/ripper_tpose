# -*- coding: utf-8 -*-
"""Read-only file index of some roots into sqlite (path, size, mtime, hard-link count, file id).

python walk_index.py --db index.sqlite [--totals-only ROOT ...] ROOT [ROOT ...]

Reparse points (junctions / symlinks) are recorded and never followed.
"""
import argparse
import os
import sqlite3
import stat
import sys
import time


def lp(p):
    p = os.path.abspath(p)
    if p.startswith('\\\\?\\'):
        return p
    if p.startswith('\\\\'):
        return '\\\\?\\UNC\\' + p[2:]
    return '\\\\?\\' + p


def walk(root, link_min):
    """Yield ('f', path, size, mtime, nlink, ino) / ('d', path, n_entries) / ('r', path, kind) / ('e', path, msg)."""
    stack = [root.rstrip('\\')]
    while stack:
        d = stack.pop()
        try:
            it = os.scandir(lp(d + '\\'))
        except OSError as ex:
            yield ('e', d, str(ex))
            continue
        n = 0
        with it:
            for e in it:
                n += 1
                p = d + '\\' + e.name
                try:
                    st = e.stat(follow_symlinks=False)
                except OSError as ex:
                    yield ('e', p, str(ex))
                    continue
                if st.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                    yield ('r', p, 'dir' if stat.S_ISDIR(st.st_mode) or e.is_dir(follow_symlinks=False) else 'file')
                    continue
                if stat.S_ISDIR(st.st_mode):
                    stack.append(p)
                    continue
                nlink, ino = 1, 0
                if st.st_size >= link_min:
                    try:
                        s2 = os.stat(lp(p))
                        nlink, ino = s2.st_nlink, s2.st_ino
                    except OSError:
                        pass
                yield ('f', p, st.st_size, st.st_mtime, nlink, ino)
        yield ('d', d, n)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--db', required=True)
    ap.add_argument('--totals-only', nargs='*', default=[])
    ap.add_argument('--link-min', type=int, default=1 << 20)
    ap.add_argument('roots', nargs='*')
    a = ap.parse_args()

    con = sqlite3.connect(a.db)
    con.executescript('''
        CREATE TABLE IF NOT EXISTS files(root TEXT, path TEXT, size INTEGER, mtime REAL, nlink INTEGER, ino INTEGER);
        CREATE TABLE IF NOT EXISTS dirs(root TEXT, path TEXT, entries INTEGER);
        CREATE TABLE IF NOT EXISTS reparse(root TEXT, path TEXT, kind TEXT);
        CREATE TABLE IF NOT EXISTS errors(root TEXT, path TEXT, msg TEXT);
        CREATE TABLE IF NOT EXISTS totals(root TEXT, files INTEGER, bytes INTEGER, newest REAL, walked REAL);
    ''')
    for root in a.roots:
        t0 = time.time()
        for tbl in ('files', 'dirs', 'reparse', 'errors', 'totals'):
            con.execute('DELETE FROM %s WHERE root=?' % tbl, (root,))
        nf = nb = 0
        newest = 0.0
        rows = []
        for rec in walk(root, a.link_min):
            k = rec[0]
            if k == 'f':
                rows.append((root,) + rec[1:])
                nf += 1
                nb += rec[2]
                if rec[3] > newest:
                    newest = rec[3]
                if len(rows) >= 50000:
                    con.executemany('INSERT INTO files VALUES(?,?,?,?,?,?)', rows)
                    rows = []
            elif k == 'd':
                con.execute('INSERT INTO dirs VALUES(?,?,?)', (root, rec[1], rec[2]))
            elif k == 'r':
                con.execute('INSERT INTO reparse VALUES(?,?,?)', (root, rec[1], rec[2]))
            else:
                con.execute('INSERT INTO errors VALUES(?,?,?)', (root, rec[1], rec[2]))
        if rows:
            con.executemany('INSERT INTO files VALUES(?,?,?,?,?,?)', rows)
        con.execute('INSERT INTO totals VALUES(?,?,?,?,?)', (root, nf, nb, newest, time.time()))
        con.commit()
        print('%-40s %9d files %9.2f GB  newest %s  (%.0f s)' % (
            root, nf, nb / 2 ** 30, time.strftime('%Y-%m-%d %H:%M', time.localtime(newest)) if newest else '-',
            time.time() - t0), flush=True)
    for root in a.totals_only:
        t0 = time.time()
        con.execute('DELETE FROM totals WHERE root=?', (root,))
        nf = nb = 0
        newest = 0.0
        for rec in walk(root, 1 << 62):
            if rec[0] == 'f':
                nf += 1
                nb += rec[2]
                if rec[3] > newest:
                    newest = rec[3]
        con.execute('INSERT INTO totals VALUES(?,?,?,?,?)', (root, nf, nb, newest, time.time()))
        con.commit()
        print('%-40s %9d files %9.2f GB  newest %s  (%.0f s) [totals only]' % (
            root, nf, nb / 2 ** 30, time.strftime('%Y-%m-%d %H:%M', time.localtime(newest)) if newest else '-',
            time.time() - t0), flush=True)
    con.execute('CREATE INDEX IF NOT EXISTS files_path ON files(path)')
    con.commit()
    con.close()


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
