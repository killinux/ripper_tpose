# -*- coding: utf-8 -*-
"""Every file of the registered D: export dirs: archived on E: (ledger) / regenerable / NOT archived.  Read-only.

python d_state.py [--depth 2] [--show-unarchived N]
"""
import collections
import os
import sys

sys.path.insert(0, r'E:\code\othercode\ripper_tpose\scripts\archive')
import archive_exports as ax  # noqa: E402
import games  # noqa: E402

DEST = r'E:\game_export'


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    depth = int(sys.argv[sys.argv.index('--depth') + 1]) if '--depth' in sys.argv else 2
    show = int(sys.argv[sys.argv.index('--show-unarchived') + 1]) if '--show-unarchived' in sys.argv else 0
    ledger = ax.AllLedgers(DEST)
    seen_roots = set()
    for game in games.GAMES.values():
        regen = ax.Regen(game.regen())
        for root in game.sources:
            if ax.norm(root) in seen_roots or not os.path.exists(root) or ax.inside(root, DEST):
                continue
            seen_roots.add(ax.norm(root))
            agg = collections.defaultdict(lambda: collections.Counter())
            un = []
            inos = set()
            for path in ax.walk_files(root):
                try:
                    st = os.stat(path)
                except OSError:
                    continue
                rel = os.path.relpath(path, root).split(os.sep)
                key = os.sep.join(rel[:min(depth, len(rel) - 1)]) or '(根目录文件)'
                size = st.st_size
                if st.st_nlink > 1:
                    if st.st_ino in inos:
                        size = 0          # the same data counted once
                    inos.add(st.st_ino)
                if ledger.fresh(path):
                    state = 'archived'
                elif regen.reason(path):
                    state = 'regen'
                else:
                    state = 'unarchived'
                    un.append((path, st.st_size))
                for k in (key, '合计'):
                    agg[k][state] += size
                    agg[k][state + '_n'] += 1
            print('\n=== %s' % root)
            print('  %-58s %9s %9s %9s' % ('子目录', '已归档GB', '可重生成', '未归档GB(个)'))
            for k in sorted(agg, key=lambda k: (k == '合计', -sum(v for kk, v in agg[k].items() if not kk.endswith('_n')))):
                c = agg[k]
                tot = c['archived'] + c['regen'] + c['unarchived']
                if tot < 30 * 2 ** 20 and k != '合计' and len(agg) > 14:
                    continue
                print('  %-58s %9.2f %9.2f %9.2f (%d)' % (k[:58], c['archived'] / 2 ** 30, c['regen'] / 2 ** 30,
                                                           c['unarchived'] / 2 ** 30, c['unarchived_n']))
            if show:
                ext = collections.Counter()
                for p, s in un:
                    ext[os.path.splitext(p)[1].lower()] += s
                print('  未归档按扩展名: ' + ', '.join('%s %.2f GB' % (e, b / 2 ** 30) for e, b in ext.most_common(10)))
                for p, s in sorted(un, key=lambda x: -x[1])[:show]:
                    print('    %8.1f MB  %s' % (s / 2 ** 20, p))


if __name__ == '__main__':
    main()
