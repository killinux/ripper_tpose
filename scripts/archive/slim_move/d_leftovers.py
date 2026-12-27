# -*- coding: utf-8 -*-
"""Before a D: work dir is deleted: keep its logs / manifests (and, for roe_exports, the products the archive
never got) under <archive>\\<Game>\\_meta\\<name>_leftovers_20261227\\ with the same sub-paths.  Copies only.

python d_leftovers.py [--apply]
"""
import hashlib
import os
import shutil
import sys

sys.path.insert(0, r'E:\code\othercode\ripper_tpose\scripts\archive')
import archive_exports as ax  # noqa: E402
import games  # noqa: E402

ARCHIVE = r'D:\game_export'
STAMP = '20261227'
TEXT = {'.log', '.json', '.txt', '.md', '.csv', '.html', '.ps1', '.py', '.cmd', '.yaml', '.ini'}
JOBS = [
    # (work dir, game key in games.py or None, archive folder, also keep unarchived products?)
    (r'D:\roe_exports', 'roe', 'RiseOfEros', True),
    (r'D:\stellarblade_exports', 'stellarblade', 'StellarBlade', False),
    (r'D:\hs2_exports', 'hs2', 'HoneySelect2', False),
    (r'D:\venom_mods', None, 'MarvelRivals', False),
]


def lp(p):
    return '\\\\?\\' + os.path.abspath(p)


def md5(path):
    h = hashlib.md5()
    with open(lp(path), 'rb') as f:
        for b in iter(lambda: f.read(8 << 20), b''):
            h.update(b)
    return h.hexdigest()


def in_ledger(ledger, path):
    """archived once with this size + time (the archive copy may have been dropped since, e.g. xps)"""
    hit = ledger.files.get(ax.norm(path))
    if not hit:
        return False
    e = hit[1]
    st = os.stat(path)
    return e['size'] == st.st_size and abs(e['mtime'] - st.st_mtime) < 1e-3


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    apply = '--apply' in sys.argv
    ledger = ax.AllLedgers(ARCHIVE)
    for root, key, folder, products in JOBS:
        if not os.path.isdir(root):
            print('%s 不存在' % root)
            continue
        regen = ax.Regen(games.GAMES[key].regen()) if key and key in games.GAMES else None
        keep = []
        for path in ax.walk_files(root):
            rel = os.path.relpath(path, root)
            parts = rel.split(os.sep)
            ext = os.path.splitext(path)[1].lower()
            size = os.path.getsize(lp(path))
            small_text = ext in TEXT and size <= (2 << 20) and len(parts) <= 3
            unarchived = products and not in_ledger(ledger, path) and not (regen and regen.reason(path))
            if small_text or unarchived:
                keep.append((rel, size, 'log' if small_text else 'product'))
        name = os.path.basename(root) + '_leftovers_' + STAMP
        dest = os.path.join(ARCHIVE, folder, '_meta', name)
        nb = sum(s for _, s, _ in keep)
        npd = [k for k in keep if k[2] == 'product']
        print('%s -> %s\n    留 %d 个文件 %.1f MB（其中没归档过的成品 / 数据 %d 个 %.1f MB）' % (
            root, dest, len(keep), nb / 2 ** 20, len(npd), sum(s for _, s, _ in npd) / 2 ** 20))
        for rel, s, kind in sorted(npd, key=lambda k: -k[1])[:8]:
            print('       %7.1f MB  %s' % (s / 2 ** 20, rel))
        if not apply:
            continue
        bad = 0
        for rel, s, kind in keep:
            src, dst = os.path.join(root, rel), os.path.join(dest, rel)
            os.makedirs(lp(os.path.dirname(dst)), exist_ok=True)
            shutil.copy2(lp(src), lp(dst))
            if md5(src) != md5(dst):
                bad += 1
                print('   !! 校验不一致: %s' % rel)
        print('    已复制，校验不一致 %d 个' % bad)
    if not apply:
        print('（预览，加 --apply 才复制）')


if __name__ == '__main__':
    main()
