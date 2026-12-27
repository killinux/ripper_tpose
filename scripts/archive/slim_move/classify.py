# -*- coding: utf-8 -*-
"""Classify every file of E:\\game_export into keep / drop categories and total them (hard links counted once).

python classify.py [--by-game] [--list CODE] [--json out.json]
"""
import collections
import json
import os
import re
import sqlite3
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = 'E:\\game_export'

# category code -> (title, default action)
CATS = collections.OrderedDict([
    ('K-blend', ('blend 成品目录 <游戏>\\<角色>\\blend\\<造型>', 'keep')),
    ('K-pmx', ('pmx 成品目录 <游戏>\\<角色>\\pmx\\<造型>', 'keep')),
    ('K-hq', ('高清材质缓存 / ray-mmd 材质包', 'keep')),
    ('K-deliver', ('特殊目录里的成品（混搭、18 系列修正、表情移植、抽奖模型……）', 'keep')),
    ('K-other', ('其它小格式（vmd 动作、vam、duf、g1a、2D 图……）', 'keep')),
    ('K-meta', ('清单 / 账本 / 画廊缩略图 / README', 'keep')),
    ('K-inuse', ('别的窗口 / 脚本还在读的场景、背景、清单', 'keep')),
    ('S-converted', ('pmx 目录里的 *_converted.blend（PMX 的 Blender 工程）', 'ask')),
    ('S-scenes', ('pmx 目录里 _scenes / _check 的测试场景 .blend', 'ask')),
    ('S-plain', ('已有高清材质版（_HQ.blend / _HD 目录）的造型的普通版', 'ask')),
    ('X-xps', ('xps 目录', 'drop')),
    ('X-fbx', ('fbx 目录（ThroneOfDesire 等）', 'drop')),
    ('M-mods', ('mod 原始下载包 _meta\\mod_sources', 'ask')),
    ('W-work', ('导出缓存 _work', 'drop')),
    ('B-backup', ('修复前备份 backup_*', 'drop')),
    ('T-trial', ('试验 / 对比 / 演示（最后列表确认）', 'ask')),
    ('C-collect', ('合集（硬链接跟随归档原件，独立文件保留）', 'drop')),
    ('C-own', ('合集自己的文件（画廊页、缩略图、说明）', 'drop')),
    ('Z-unknown', ('没归类', 'ask')),
])

TRIAL_DIRS = {'_hq_trial', '_mc2_replica', '_face_trial', '_爆衣插件', '_胸部六种对比', '_碰撞修复',
              '_游戏材质插件'}
INUSE_DIRS = {'_disperse', '_stages', '_backgrounds'}
SMALL_META_DIRS = {'_overview', '_firstlook', '_角色一览', '_check', '_common', '_衣服画廊', '_下载目录', '_mod画廊'}
DELIVER_DIRS = {'_混搭', '_抽奖模型', '_videos'}     # _videos: dance videos the galleries link to
TOP_DELIVER = {'_18系列_ウィンク修正', '_表情移植', '_pmx体检', '_downloaded'}
TOP_TRIAL = {'_misc'}
TOP_INUSE = {'_mmd_physics'}
TOP_COLLECT = {'_GANTZ合集', '_毒液合集'}


def _exceptions():
    out = set()
    try:
        with open(os.path.join(HERE, 'keep_exceptions.txt'), encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    out.add(line.lower())
    except OSError:
        pass
    return out


EXCEPTIONS = _exceptions()


def classify(rel, has_hq):
    """rel = path parts under ROOT; has_hq = load()'s lookup tables"""
    c = _classify(rel, has_hq)
    if not c.startswith('K-') and '\\'.join(rel).lower() in EXCEPTIONS:
        return 'K-inuse'
    return c


def _classify(rel, has_hq):
    name = rel[-1]
    low = name.lower()
    if len(rel) == 1:
        return 'K-meta'
    top = rel[0]
    if top in TOP_COLLECT:
        return 'C-collect'
    if top == '_raymmd':
        return 'K-hq'
    if top in TOP_DELIVER:
        return 'K-deliver'
    if top in TOP_TRIAL:
        return 'T-trial'
    if top in TOP_INUSE:
        return 'K-inuse'
    if top.startswith('_'):
        return 'Z-unknown'
    if len(rel) == 2:
        return 'K-meta'
    sub = rel[1]
    if sub == '_meta':
        s2 = rel[2]
        if s2 == 'mod_sources':
            return 'M-mods'
        if s2 in ('_hq_materials', 'hq_materials'):
            return 'K-hq'
        if s2.startswith('backup'):
            return 'B-backup'
        if s2.startswith('roe_exports_leftovers'):
            return 'K-inuse'
        if s2 in ('validation', 'D_export', 'hq_check_20261115'):
            return 'T-trial'
        return 'K-meta'
    if sub == '_work':
        # gallery pages show the preview pictures kept here
        return 'K-meta' if rel[2] in ('previews', 'views') else 'W-work'
    if sub == '_合集':
        return 'C-collect'
    if sub in DELIVER_DIRS:
        return 'K-deliver'
    if sub in TRIAL_DIRS:
        return 'T-trial'
    if sub in INUSE_DIRS:
        return 'K-inuse'
    if sub in SMALL_META_DIRS:
        return 'K-meta'
    if sub.startswith('_'):
        return 'Z-unknown'
    # <game>\<char>\...
    if len(rel) == 3:
        return 'K-other'
    fmt = rel[2]
    if fmt in ('xps', 'fbx'):
        g = tuple(x.lower() for x in rel[:4])
        if len(rel) >= 5 and (g[0], g[1], 'blend', g[3]) not in has_hq['dirs'] and \
                (g[0], g[1], 'pmx', g[3]) not in has_hq['dirs']:
            return 'K-other'         # the model exists in no other format (ROE Enemy\en_flesh_horror_001): keep it
        return 'X-xps' if fmt == 'xps' else 'X-fbx'
    if fmt in ('blend', 'pmx') and len(rel) >= 5:
        # the same look also exists as <look>_HD (VindictusNA: upscaled textures) -> the plain folder is the plain version
        g = tuple(x.lower() for x in rel[:4])
        if (g[0], g[1], g[2], g[3] + '_hd') in has_hq['dirs'] or (g[0], g[1], g[2], g[3] + '_hq') in has_hq['dirs']:
            if g in has_hq['mat_dirs']:
                # this plain look carries a <look>_材质.pmx (MMD material version): keep it, but not its Blender project
                return 'S-converted' if low.endswith('_converted.blend') else 'K-pmx'
            if fmt == 'pmx' and len(rel) == 5 and low.startswith('preview') and low.endswith('.png'):
                return 'K-pmx'       # the look's check pictures: kept, filed under the _HD twin (migrate.REMAP)
            return 'S-plain'
    if fmt == 'blend':
        # X.blend next to X_HQ.blend (Stellar Blade) = the plain-material version
        if low.endswith('.blend') and len(rel) == 5 and not low.endswith('_hq.blend') and \
                (tuple(rel[:4]), low[:-6]) in has_hq['stems']:
            return 'S-plain'
        return 'K-blend'
    if fmt == 'pmx':
        if low.endswith('_converted.blend'):
            return 'S-converted'
        if len(rel) >= 6 and rel[4] in ('_scenes', '_check'):
            # test scenes: only the Blender scenes are dropped, the check videos / pictures stay with the PMX
            return 'S-scenes' if low.endswith(('.blend', '.blend1')) else 'K-pmx'
        return 'K-pmx'
    return 'K-other'


def load():
    con = sqlite3.connect(os.path.join(HERE, 'index.sqlite'))
    rows = con.execute("SELECT path, size, mtime, nlink, ino FROM files WHERE root=?", (ROOT,)).fetchall()
    out = []
    has_hq = {'stems': set(), 'dirs': set(), 'mat_dirs': set()}
    for p, s, m, nl, ino in rows:
        rel = p[len(ROOT) + 1:].split('\\')
        if len(rel) == 5 and rel[2] == 'blend' and rel[-1].lower().endswith('_hq.blend'):
            has_hq['stems'].add((tuple(rel[:4]), rel[-1].lower()[:-len('_hq.blend')]))
        if len(rel) >= 5 and rel[2] in ('blend', 'pmx'):
            has_hq['dirs'].add(tuple(x.lower() for x in rel[:4]))
            if len(rel) == 5 and rel[2] == 'pmx' and rel[-1].endswith('_材质.pmx'):
                has_hq['mat_dirs'].add(tuple(x.lower() for x in rel[:4]))
        out.append((rel, s, m, nl, ino))
    return out, has_hq


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    rows, has_hq = load()
    order = list(CATS)
    # hard links: an inode is attributed to the best-ranked category among its links
    best = {}
    recs = []
    for rel, s, m, nl, ino in rows:
        c = classify(rel, has_hq)
        recs.append((rel, s, c, nl, ino))
        if nl > 1 and ino:
            cur = best.get(ino)
            if cur is None or order.index(c) < order.index(cur):
                best[ino] = c
    seen = set()
    tot = collections.Counter()
    cnt = collections.Counter()
    logical = collections.Counter()
    by_game = collections.defaultdict(collections.Counter)
    listing = collections.defaultdict(collections.Counter)
    for rel, s, c, nl, ino in recs:
        logical[c] += s
        cnt[c] += 1
        if nl > 1 and ino:
            if c != best[ino] or ino in seen:
                # a link whose bytes are already counted elsewhere
                if c in ('C-collect',) or ino in seen:
                    continue
            seen.add(ino)
        elif c == 'C-collect':
            c2 = 'C-own'
            tot[c2] += s
            by_game[rel[0]][c2] += s
            listing[c2]['\\'.join(rel[:3])] += s
            continue
        tot[c] += s
        by_game[rel[0]][c] += s
        listing[c]['\\'.join(rel[:3 if not rel[0].startswith('_') else 2])] += s
    if '--list' in sys.argv:
        code = sys.argv[sys.argv.index('--list') + 1]
        for k, b in listing[code].most_common(80):
            print('%9.2f GB  %s' % (b / 2 ** 30, k))
        return
    print('%-12s %9s %9s %8s  %s' % ('code', 'unique GB', 'logical', 'files', 'what'))
    keep = drop = ask = 0
    for c in order:
        if not cnt[c] and not tot[c]:
            continue
        act = CATS[c][1]
        print('%-12s %9.2f %9.2f %8d  [%s] %s' % (c, tot[c] / 2 ** 30, logical[c] / 2 ** 30, cnt[c], act, CATS[c][0]))
        if act == 'keep':
            keep += tot[c]
        elif act == 'drop':
            drop += tot[c]
        else:
            ask += tot[c]
    print('\nkeep %.2f GB   drop %.2f GB   ask %.2f GB   total unique %.2f GB' % (
        keep / 2 ** 30, drop / 2 ** 30, ask / 2 ** 30, sum(tot.values()) / 2 ** 30))
    if '--by-game' in sys.argv:
        print()
        cols = [c for c in order if tot[c]]
        print('%-22s' % 'game' + ''.join('%9s' % c[:9] for c in cols))
        for g in sorted(by_game, key=lambda k: -sum(by_game[k].values())):
            print('%-22s' % g[:22] + ''.join('%9.2f' % (by_game[g][c] / 2 ** 30) if by_game[g][c] else '%9s' % '.' for c in cols))
    if '--json' in sys.argv:
        out = sys.argv[sys.argv.index('--json') + 1]
        json.dump({'tot': tot, 'logical': logical, 'cnt': cnt, 'by_game': by_game}, open(out, 'w', encoding='utf-8'),
                  ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
