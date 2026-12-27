# -*- coding: utf-8 -*-
"""Move the finished models of E:\\game_export to D:\\game_export (copy + verify; nothing is deleted here).

python migrate.py options --keep CODE,.. --drop CODE,..   remember the choice for the "ask" categories
python migrate.py plan   [--only GAME ..]                  what would be copied / left behind, per game
python migrate.py copy   [--only GAME ..] [--workers 6] [--dedupe]
python migrate.py verify [--only GAME ..] [--rehash]      every planned file is on D: (size, md5)
python migrate.py selfcheck [--only GAME ..] [--lanes 4]   open the D: .blend files in Blender, check PMX textures

Categories: classify.py.  The plan is built from index.sqlite (walk_index.py), so refresh that first.
The manifest (what was copied, md5) lives in D:\\game_export\\_meta\\migrate_20261227\\manifest.sqlite.
"""
import argparse
import collections
import concurrent.futures as cf
import hashlib
import json
import os
import sqlite3
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import classify  # noqa: E402

SRC = 'E:\\game_export'
DEST = 'D:\\game_export'
META = os.path.join(DEST, '_meta', 'migrate_20261227')
CHUNK = 8 << 20
TEX_EXT = {'.png', '.tga', '.dds', '.jpg', '.jpeg', '.bmp', '.hdr', '.exr', '.spa', '.sph', '.tif', '.tiff'}
DEDUPE_MIN = 64 * 1024
ARCHIVE_SCRIPTS = r'E:\code\othercode\ripper_tpose\scripts\archive'


def lp(p):
    p = os.path.abspath(p)
    if p.startswith('\\\\?\\'):
        return p
    return '\\\\?\\' + p


def gb(b):
    return b / 2 ** 30


# ------------------------------------------------------------------------------------------ options / plan

def options_path():
    return os.path.join(HERE, 'migrate_options.json')


def load_options():
    try:
        with open(options_path(), encoding='utf-8') as f:
            return json.load(f)
    except OSError:
        return {'keep': [], 'drop': []}


def action_of(cat, opts):
    if cat in opts['keep']:
        return 'keep'
    if cat in opts['drop']:
        return 'drop'
    return classify.CATS[cat][1]


REMAP = {}     # source rel -> different rel on D: (check pictures of a dropped plain look go to its _HD twin)


def dst_of(relp):
    return os.path.join(DEST, REMAP.get(relp, relp))


def build_plan(only=None):
    """[(rel parts, size, mtime, nlink, ino, cat, action)] for every file under SRC (index.sqlite)."""
    opts = load_options()
    rows, has_hq = classify.load()
    plan = []
    for rel, s, m, nl, ino in rows:
        cat = classify.classify(rel, has_hq)
        act = action_of(cat, opts)
        if act == 'keep' and len(rel) == 5 and rel[2] == 'pmx' and rel[-1].lower().startswith('preview') and \
                not rel[0].startswith('_'):
            g = tuple(x.lower() for x in rel[:4])
            twin = (g[0], g[1], g[2], g[3] + '_hd')
            if twin in has_hq['dirs'] and g not in has_hq['mat_dirs']:
                REMAP['\\'.join(rel)] = '\\'.join(rel[:3] + [rel[3] + '_HD', rel[4]])
        plan.append((rel, s, m, nl, ino, cat, act))
    # collections mirror the archive: a hard link follows its archive original, a file of its own is kept
    ino_act = {}
    for rel, s, m, nl, ino, cat, act in plan:
        if cat != 'C-collect' and nl > 1 and ino:
            if act == 'keep':
                ino_act[ino] = 'keep'
            else:
                ino_act.setdefault(ino, 'drop')
    for i, (rel, s, m, nl, ino, cat, act) in enumerate(plan):
        if cat != 'C-collect':
            continue
        low = '\\'.join(rel).lower()
        if nl > 1 and ino in ino_act:
            act = ino_act[ino]
        elif '\\xps\\' in low or low.endswith('_converted.blend') or \
                (low.endswith('.blend') and ('\\_check\\' in low or '\\_scenes\\' in low)):
            act = 'drop'             # the user's choice for these kinds, also for the collection's own old copies
        else:
            act = 'keep'
        plan[i] = (rel, s, m, nl, ino, cat, act)
    if only:
        plan = [p for p in plan if p[0][0] in only]
    return plan


def cmd_plan(a):
    plan = build_plan(a.only)
    by = collections.defaultdict(lambda: collections.Counter())
    n = collections.defaultdict(lambda: collections.Counter())
    for rel, s, m, nl, ino, cat, act in plan:
        g = rel[0] if len(rel) > 1 else '(根目录文件)'
        by[g][act] += s
        n[g][act] += 1
        by['合计'][act] += s
        n['合计'][act] += 1
    print('%-24s %10s %8s   %10s %8s   %10s %8s' % ('游戏', '搬到D GB', '文件', '不搬 GB', '文件', '待定 GB', '文件'))
    for g in sorted(by, key=lambda k: (k == '合计', -sum(by[k].values()))):
        c, k = by[g], n[g]
        print('%-24s %10.2f %8d   %10.2f %8d   %10.2f %8d' % (
            g[:24], gb(c['keep']), k['keep'], gb(c['drop']), k['drop'], gb(c['ask']), k['ask']))
    print('（不搬 / 待定 里的硬链接按逻辑大小算，会比实际占用大）')


# ------------------------------------------------------------------------------------------------ manifest

def manifest():
    os.makedirs(lp(META), exist_ok=True)
    con = sqlite3.connect(os.path.join(META, 'manifest.sqlite'))
    con.execute('''CREATE TABLE IF NOT EXISTS done(rel TEXT PRIMARY KEY, size INTEGER, mtime_ns INTEGER, md5 TEXT,
                   how TEXT, ino INTEGER, at REAL)''')
    return con


# ---------------------------------------------------------------------------------------------------- copy

class Changed(Exception):
    pass


def md5_of(path):
    h = hashlib.md5()
    with open(lp(path), 'rb') as f:
        while True:
            b = f.read(CHUNK)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


class Copier:
    def __init__(self, dedupe):
        self.dedupe = dedupe
        self.lock = threading.Lock()
        self.by_ino = {}      # E: file id -> rel already on D: (existing hard links stay hard links)
        self.by_md5 = {}      # (size, md5) -> rel already on D: (only with --dedupe, textures)
        self.dirs = set()

    def mkdir(self, d):
        if d not in self.dirs:
            os.makedirs(lp(d), exist_ok=True)
            self.dirs.add(d)

    def link(self, canon_rel, dst):
        try:
            if os.path.lexists(lp(dst)):
                os.remove(lp(dst))
            os.link(lp(dst_of(canon_rel)), lp(dst))
            return True
        except OSError:
            return False

    def one(self, item):
        rel, size, mtime, nlink, ino = item
        relp = '\\'.join(rel)
        src = os.path.join(SRC, relp)
        dst = dst_of(relp)
        try:
            st0 = os.stat(lp(src))
            self.mkdir(os.path.dirname(dst))
            if nlink > 1 and ino:
                with self.lock:
                    canon = self.by_ino.get(ino)
                if canon and canon != relp and self.link(canon, dst):
                    return (relp, st0.st_size, st0.st_mtime_ns, None, 'hardlink:' + canon, ino, None)
            ext = os.path.splitext(relp)[1].lower()
            dedupe = self.dedupe and ext in TEX_EXT and st0.st_size >= DEDUPE_MIN
            part = dst + '.part~'
            h = hashlib.md5()
            if dedupe:
                with open(lp(src), 'rb') as f:
                    data = f.read()
                h.update(data)
                key = (len(data), h.hexdigest())
                with self.lock:
                    canon = self.by_md5.get(key)
                if canon and canon != relp and self.link(canon, dst):
                    return (relp, st0.st_size, st0.st_mtime_ns, key[1], 'dedupe:' + canon, ino, None)
                with open(lp(part), 'wb') as f:
                    f.write(data)
                del data
            else:
                with open(lp(src), 'rb') as fi, open(lp(part), 'wb') as fo:
                    while True:
                        b = fi.read(CHUNK)
                        if not b:
                            break
                        h.update(b)
                        fo.write(b)
            st1 = os.stat(lp(src))
            if (st1.st_size, st1.st_mtime_ns) != (st0.st_size, st0.st_mtime_ns):
                os.remove(lp(part))
                raise Changed('源文件在拷贝过程中被改了')
            digest = h.hexdigest()
            if md5_of(part) != digest:
                os.remove(lp(part))
                raise IOError('回读 md5 对不上')
            os.utime(lp(part), ns=(st0.st_atime_ns, st0.st_mtime_ns))
            how = 'copy'
            if dedupe:
                with self.lock:
                    canon = self.by_md5.get((st0.st_size, digest))
                    if canon is None:
                        self.by_md5[(st0.st_size, digest)] = relp
                if canon and canon != relp and self.link(canon, dst):
                    os.remove(lp(part))
                    return (relp, st0.st_size, st0.st_mtime_ns, digest, 'dedupe:' + canon, ino, None)
                if canon and canon != relp:      # link limit reached: this copy becomes the new original
                    with self.lock:
                        self.by_md5[(st0.st_size, digest)] = relp
            os.replace(lp(part), lp(dst))
            if nlink > 1 and ino:
                with self.lock:
                    self.by_ino.setdefault(ino, relp)
            return (relp, st0.st_size, st0.st_mtime_ns, digest, how, ino, None)
        except Exception as exc:  # noqa: BLE001
            return (relp, size, 0, None, 'error', ino, '%s: %s' % (type(exc).__name__, exc))


def cmd_copy(a):
    plan = [p for p in build_plan(a.only) if p[6] == 'keep']
    con = manifest()
    done = {r[0]: r for r in con.execute('SELECT rel, size, mtime_ns, md5, how, ino FROM done')}
    cp = Copier(a.dedupe)
    todo = []
    skipped = 0
    for rel, s, m, nl, ino, cat, act in plan:
        relp = '\\'.join(rel)
        d = done.get(relp)
        if d and d[1] == s and os.path.isfile(lp(dst_of(relp))):
            try:
                if os.stat(lp(os.path.join(SRC, relp))).st_mtime_ns == d[2]:
                    skipped += 1
                    if nl > 1 and ino:
                        cp.by_ino.setdefault(ino, relp)
                    if a.dedupe and d[3] and os.path.splitext(relp)[1].lower() in TEX_EXT and s >= DEDUPE_MIN:
                        cp.by_md5.setdefault((s, d[3]), relp)
                    continue
            except OSError:
                pass
        todo.append((rel, s, m, nl, ino))
    total = sum(t[1] for t in todo)
    print('要拷 %d 个文件 %.2f GB（已在 D 盘、跳过 %d 个）-> %s' % (len(todo), gb(total), skipped, DEST), flush=True)
    free = __import__('shutil').disk_usage('D:\\').free
    if total > free - (20 << 30):
        print('!! D 盘只剩 %.1f GB，放不下（要留 20 GB 余量），不拷' % gb(free))
        return 2
    # big files first keeps the workers evenly loaded; originals before their links
    todo.sort(key=lambda t: -t[1])
    t0 = time.time()
    nb = nf = 0
    stats = collections.Counter()
    saved = 0
    errors = []
    last = t0
    first, later, seen_ino = [], [], set(cp.by_ino)
    for t in todo:
        if t[3] > 1 and t[4]:
            if t[4] in seen_ino:
                later.append(t)
                continue
            seen_ino.add(t[4])
        first.append(t)

    def results():
        with cf.ThreadPoolExecutor(a.workers) as ex:
            for r in ex.map(cp.one, first):
                yield r
        for t in later:              # the originals are on D: now: these become hard links to them
            yield cp.one(t)

    if True:
        for res in results():
            relp, size, mt, digest, how, ino, err = res
            if err:
                errors.append((relp, err))
                continue
            kind = how.split(':')[0]
            stats[kind] += 1
            if kind != 'copy':
                saved += size
            con.execute('INSERT OR REPLACE INTO done VALUES(?,?,?,?,?,?,?)', (relp, size, mt, digest, how, ino, time.time()))
            nb += size
            nf += 1
            now = time.time()
            if now - last > 20:
                con.commit()
                last = now
                print('  %6d / %d 个  %7.2f / %.2f GB  %.0f MB/s' % (nf, len(todo), gb(nb), gb(total),
                                                                   nb / 2 ** 20 / max(1e-6, now - t0)), flush=True)
    con.commit()
    dt = time.time() - t0
    print('完成：%d 个文件 %.2f GB，用时 %.0f 秒（%s）；硬链接省下 %.2f GB；失败 %d 个' % (
        nf, gb(nb), dt, ', '.join('%s %d' % kv for kv in stats.items()), gb(saved), len(errors)), flush=True)
    for relp, err in errors[:30]:
        print('  !! %s  %s' % (relp, err))
    with open(os.path.join(META, 'copy_errors.json'), 'w', encoding='utf-8') as f:
        json.dump(errors, f, ensure_ascii=False, indent=1)
    return 1 if errors else 0


# -------------------------------------------------------------------------------------------------- verify

def cmd_verify(a):
    plan = [p for p in build_plan(a.only) if p[6] == 'keep']
    con = manifest()
    done = {r[0]: r for r in con.execute('SELECT rel, size, mtime_ns, md5, how FROM done')}
    missing, wrong_size, no_manifest, bad_md5 = [], [], [], []
    ok = okb = 0
    jobs = []
    for rel, s, m, nl, ino, cat, act in plan:
        relp = '\\'.join(rel)
        dst = dst_of(relp)
        try:
            st = os.stat(lp(dst))
        except OSError:
            missing.append(relp)
            continue
        if st.st_size != s:
            wrong_size.append(relp)
            continue
        d = done.get(relp)
        if not d:
            no_manifest.append(relp)
            continue
        ok += 1
        okb += s
        if a.rehash and d[3]:
            jobs.append((dst, d[3], relp))
    print('计划 %d 个文件；D 盘上大小一致 %d 个 %.2f GB；缺 %d；大小不对 %d；没有校验记录 %d' % (
        len(plan), ok, gb(okb), len(missing), len(wrong_size), len(no_manifest)))
    for lst, title in ((missing, '缺'), (wrong_size, '大小不对'), (no_manifest, '没有校验记录')):
        for r in lst[:10]:
            print('  %s: %s' % (title, r))
    if a.rehash:
        t0 = time.time()
        nb = 0

        def chk(j):
            return j, md5_of(j[0]) == j[1]

        with cf.ThreadPoolExecutor(a.workers) as ex:
            for j, good in ex.map(chk, jobs):
                nb += os.path.getsize(lp(j[0]))
                if not good:
                    bad_md5.append(j[2])
        print('重新读 D 盘算 md5：%d 个文件 %.2f GB，%.0f 秒，对不上 %d 个' % (len(jobs), gb(nb), time.time() - t0, len(bad_md5)))
        for r in bad_md5[:20]:
            print('  md5 对不上: %s' % r)
    return 1 if (missing or wrong_size or no_manifest or bad_md5) else 0


# ----------------------------------------------------------------------------------------------- selfcheck

def cmd_selfcheck(a):
    sys.path.insert(0, ARCHIVE_SCRIPTS)
    import archive_exports as ax
    plan = build_plan(a.only)
    keep = {'\\'.join(p[0]).lower() for p in plan if p[6] == 'keep'}
    all_keep = {'\\'.join(p[0]).lower() for p in build_plan(None) if p[6] == 'keep'}
    blends = [dst_of('\\'.join(p[0])) for p in plan if p[6] == 'keep' and p[0][-1].lower().endswith('.blend')]
    pmxs = [dst_of('\\'.join(p[0])) for p in plan if p[6] == 'keep' and p[0][-1].lower().endswith('.pmx')]
    if a.retry:
        # only the blends the previous run got no result for (a Blender lane died)
        with open(os.path.join(META, a.retry), encoding='utf-8') as f:
            prev = json.load(f)
        blends = sorted({row[0] for row in prev['open_failed']})
        pmxs = []
    print('自检 %d 个 .blend（Blender 3.6 后台打开，%d 路）、%d 个 .pmx' % (len(blends), a.lanes, len(pmxs)), flush=True)
    t0 = time.time()
    res = ax.run_blender_lanes('blend_selfcheck.py', blends, ax.DEFAULT_BLENDER, a.lanes, 'mig')
    out = {'open_failed': [], 'missing': [], 'outside_archive': [], 'to_dropped': [], 'via_e': [], 'other_model': 0,
           'pmx_missing': [], 'pmx_error': []}
    n_ok = 0
    for blend in blends:
        refs = res.get(blend)
        if refs is None:
            out['open_failed'].append([blend, '没有结果'])
            continue
        own = os.path.dirname(blend).lower() + '\\'
        clean = True
        for p, exists, _ in refs:
            if p.startswith('<open failed'):
                out['open_failed'].append([blend, p])
                clean = False
                continue
            pl = p.lower()
            if pl.startswith(own):
                if not exists:
                    out['missing'].append([blend, p])
                    clean = False
                continue
            for root in (DEST.lower() + '\\', SRC.lower() + '\\'):
                if pl.startswith(root):
                    relp = pl[len(root):]
                    if relp in all_keep:
                        if root.startswith('e:'):
                            out['via_e'].append([blend, p])   # fine only while E:\game_export still resolves
                        else:
                            out['other_model'] += 1
                    else:
                        out['to_dropped'].append([blend, p, exists])
                        clean = False
                    break
            else:
                if exists:
                    out['outside_archive'].append([blend, p])
                else:
                    out['missing'].append([blend, p])
                clean = False
        n_ok += clean
    for pmx in pmxs:
        try:
            names = ax.pmx_textures(pmx)
        except Exception as exc:  # noqa: BLE001
            out['pmx_error'].append([pmx, str(exc)])
            continue
        base = os.path.dirname(pmx)
        for nm in names:
            p = os.path.normpath(os.path.join(base, nm.replace('\\', os.sep)))
            if not os.path.isfile(lp(p)):
                out['pmx_missing'].append([pmx, nm, os.path.isfile(lp(p.replace(DEST, SRC, 1)))])
    tag = 'retry' if a.retry else ('_'.join(a.only) if a.only else 'all')
    with open(os.path.join(META, 'selfcheck_%s.json' % tag), 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print('用时 %.0f 秒。.blend：%d 个干净（外部文件都在自己的目录里），打不开 %d，缺文件 %d 处，引用归档外的文件 %d 处，'
          '引用要清掉的目录 %d 处，经 E 盘路径引用别的保留造型 %d 处' % (
              time.time() - t0, n_ok, len(out['open_failed']), len(out['missing']), len(out['outside_archive']),
              len(out['to_dropped']), len(out['via_e'])))
    print('.pmx：缺贴图 %d 处（其中 E 盘上本来就缺 %d 处），解析失败 %d 个' % (
        len(out['pmx_missing']), sum(1 for x in out['pmx_missing'] if not x[2]), len(out['pmx_error'])))
    for k in ('open_failed', 'missing', 'outside_archive', 'to_dropped', 'via_e', 'pmx_missing', 'pmx_error'):
        for row in out[k][:a.show]:
            print('  [%s] %s' % (k, ' | '.join(str(x) for x in row)))
    return 0


# --------------------------------------------------------------------------------------------------- prune

def cmd_prune(a):
    """Files this tool copied to D: earlier that the plan no longer keeps (a rule changed): remove the D: copy."""
    keep = {'\\'.join(p[0]) for p in build_plan(None) if p[6] == 'keep'}
    con = manifest()
    gone = [(r[0], r[1]) for r in con.execute('SELECT rel, size FROM done') if r[0] not in keep]
    if a.only:
        gone = [g for g in gone if g[0].split('\\')[0] in a.only]
    print('D 盘上不再属于保留清单的拷贝：%d 个 %.2f GB' % (len(gone), gb(sum(g[1] for g in gone))))
    tops = collections.Counter('\\'.join(g[0].split('\\')[:4]) for g in gone)
    for k, n in tops.most_common(12):
        print('  %5d  %s' % (n, k))
    if not a.apply:
        print('（只是预览，加 --apply 才删 D 盘上的这些拷贝；E 盘原件不动）')
        return 0
    dirs = set()
    for relp, size in gone:
        dst = dst_of(relp)
        src = os.path.join(SRC, relp)
        if not os.path.isfile(lp(src)):
            print('  !! E 盘原件不在了，D 盘这份不删: %s' % relp)
            continue
        try:
            os.remove(lp(dst))
        except FileNotFoundError:
            pass
        con.execute('DELETE FROM done WHERE rel=?', (relp,))
        dirs.add(os.path.dirname(dst))
    con.commit()
    for d in sorted(dirs, key=len, reverse=True):
        while len(d) > len(DEST):
            try:
                os.rmdir(lp(d))
            except OSError:
                break
            d = os.path.dirname(d)
    print('已删')
    return 0


# --------------------------------------------------------------------------------------- restore hard links

def cmd_relink(a):
    """Files that were ONE file on E: (hard links) but became separate copies on D: -> hard links again."""
    plan = [p for p in build_plan(None) if p[6] == 'keep' and p[3] > 1 and p[4]]
    con = manifest()
    md5 = {r[0]: r[1] for r in con.execute('SELECT rel, md5 FROM done')}
    groups = collections.defaultdict(list)
    for rel, s, m, nl, ino, cat, act in plan:
        groups[ino].append(('\\'.join(rel), s))
    todo = []
    saved = 0
    for ino, members in groups.items():
        members = [(r, s) for r, s in members if os.path.isfile(lp(dst_of(r)))]
        if len(members) < 2:
            continue
        canon = members[0][0]
        cst = os.stat(lp(dst_of(canon)))
        for r, s in members[1:]:
            st = os.stat(lp(dst_of(r)))
            if (st.st_ino, st.st_dev) == (cst.st_ino, cst.st_dev):
                continue                      # already the same file
            if st.st_size != cst.st_size:
                print('  !! 大小不同，不合并: %s' % r)
                continue
            if md5.get(r) and md5.get(canon) and md5[r] != md5[canon]:
                print('  !! md5 不同，不合并: %s' % r)
                continue
            todo.append((canon, r, s))
            saved += s
    print('E 盘上是硬链接、D 盘上成了两份的文件：%d 个，合并后省 %.2f GB' % (len(todo), gb(saved)))
    if not a.apply:
        print('（预览，加 --apply 才合并）')
        return 0
    n = 0
    for canon, r, s in todo:
        dst = dst_of(r)
        tmp = dst + '.link~'
        try:
            os.link(lp(dst_of(canon)), lp(tmp))
            os.replace(lp(tmp), lp(dst))
            con.execute('UPDATE done SET how=? WHERE rel=?', ('hardlink:' + canon, r))
            n += 1
        except OSError as exc:
            print('  !! %s: %s' % (r, exc))
    con.commit()
    print('已合并 %d 个' % n)
    return 0


# ------------------------------------------------------------------------------------------ dedupe textures

def cmd_dedupe(a):
    """Textures with identical content (same size + md5 in the manifest) inside D:\\game_export -> hard links.

    Only picture files of 64 KB and more; never .blend / .pmx.  A file is left alone when it was written after
    it was copied (size or time differs from the manifest).  NTFS allows 1023 links per file: past that the next
    copy stays a real file and becomes the original for the rest.
    """
    plan = [p for p in build_plan(None) if p[6] == 'keep']
    con = manifest()
    info = {r[0]: r for r in con.execute('SELECT rel, size, mtime_ns, md5, how FROM done')}
    groups = collections.defaultdict(list)
    for rel, s, m, nl, ino, cat, act in plan:
        relp = '\\'.join(rel)
        if s < DEDUPE_MIN or os.path.splitext(relp)[1].lower() not in TEX_EXT:
            continue
        low = relp.lower()
        # only model textures: a file in a textures folder.  Never the live HQ caches (tools write there), never
        # a backup (it has to stay independent of the file it backs up), no previews / thumbnails.
        if not any(x in ('textures', 'texture', 'tex') for x in low.split('\\')[:-1]):
            continue
        if '\\_meta\\_hq_materials\\' in low or '\\_meta\\hq_materials\\' in low or 'backup' in low:
            continue
        d = info.get(relp)
        if not d:
            continue
        digest = d[3]
        if not digest and ':' in (d[4] or ''):
            c = info.get(d[4].split(':', 1)[1])
            digest = c[3] if c else None
        if digest:
            groups[(s, digest)].append(relp)
    todo = []          # (canonical rel, [rels to turn into links])
    saved = 0
    skipped = 0
    by_game = collections.Counter()
    for (size, digest), members in groups.items():
        if len(members) < 2:
            continue
        inodes = collections.defaultdict(list)
        for r in members:
            try:
                st = os.stat(lp(dst_of(r)))
            except OSError:
                continue
            if st.st_size != size:
                skipped += 1
                continue
            inodes[st.st_ino].append((r, st.st_mtime_ns))
        if len(inodes) < 2:
            continue
        order = sorted(inodes.items(), key=lambda kv: -len(kv[1]))
        canon = order[0][1][0][0]
        links = []
        for ino, lst in order[1:]:
            # written after the copy? (links made by this tool carry their original's time, which is fine)
            if any(t != info[r][2] and not (info[r][4] or '').startswith(('hardlink:', 'dedupe:')) for r, t in lst):
                skipped += len(lst)
                continue
            links.extend(r for r, t in lst)
            saved += size
            by_game[lst[0][0].split('\\')[0]] += size
        if links:
            todo.append((canon, links, len(order[0][1])))
    print('内容相同的贴图：%d 组，要改成硬链接的文件 %d 个，能省 %.2f GB；复制后被改过、跳过 %d 个' % (
        len(todo), sum(len(t[1]) for t in todo), gb(saved), skipped))
    for g, b in by_game.most_common(10):
        print('   %-22s %7.2f GB' % (g, gb(b)))
    if not a.apply:
        print('（预览，加 --apply 才合并）')
        return 0
    t0 = time.time()
    n = fail = 0
    for canon, links, have in todo:
        count = have
        for r in links:
            dst = dst_of(r)
            tmp = dst + '.link~'
            try:
                if count >= 1000:
                    raise OSError('link limit')
                os.link(lp(dst_of(canon)), lp(tmp))
                os.replace(lp(tmp), lp(dst))
                con.execute('UPDATE done SET how=? WHERE rel=?', ('dedupe:' + canon, r))
                n += 1
                count += 1
            except OSError:
                try:
                    if os.path.lexists(lp(tmp)):
                        os.remove(lp(tmp))
                except OSError:
                    pass
                if count >= 1000:
                    canon, count = r, 1         # this real copy is the original for the rest of the group
                else:
                    fail += 1
        if n % 5000 < len(links):
            con.commit()
    con.commit()
    print('已合并 %d 个，失败 %d 个，用时 %.0f 秒' % (n, fail, time.time() - t0))
    return 0


# ------------------------------------------------------------------------------------- delete E: / junction

def cmd_delete(a):
    """E:\\game_export: delete what is verified on D: plus the categories the user approved (--approve).

    A kept file goes only when the manifest has it, the D: copy has the same size and the E: file was not written
    since it was copied.  Everything else stays and is listed.  Without --apply this only prints the table.
    """
    plan = build_plan(None)
    con = manifest()
    done = {r[0]: r for r in con.execute('SELECT rel, size, mtime_ns FROM done')}
    approve = {c for c in a.approve.split(',') if c}
    root = a.root or SRC
    if os.path.normcase(os.path.realpath(root)).startswith(os.path.normcase(DEST)):
        print('!! %s 现在指向 D 盘的归档本身，不能在这里删' % root)
        return 2
    groups = collections.defaultdict(lambda: [0, 0, []])
    for rel, s, m, nl, ino, cat, act in plan:
        relp = '\\'.join(rel)
        src = os.path.join(root, relp)
        if act == 'keep':
            d = done.get(relp)
            ok = False
            if d and d[1] == s:
                try:
                    ok = os.stat(lp(src)).st_mtime_ns == d[2] and os.stat(lp(dst_of(relp))).st_size == s
                except OSError:
                    ok = False
            key = ('删', '已在 D 盘（校验过）') if ok else ('留', '应保留但 D 盘没有校验过的副本: ' + cat)
        elif cat in approve:
            key = ('删', '不搬: %s %s' % (cat, classify.CATS[cat][0]))
        else:
            key = ('留', '没批准删除: %s %s' % (cat, classify.CATS[cat][0]))
        g = groups[key]
        g[0] += 1
        g[1] += s
        g[2].append(relp)
    for key in sorted(groups):
        n, b, lst = groups[key]
        print('[%s] %-70s %7d 个 %8.2f GB（逻辑大小）' % (key[0], key[1][:70], n, gb(b)))
        if key[0] == '留':
            for r in lst[:8]:
                print('       %s' % r)
    if not a.apply:
        print('（预览。加 --apply 才真的删 E 盘）')
        return 0
    t0 = time.time()
    errs = []
    n = 0
    for key, (cnt, b, lst) in groups.items():
        if key[0] != '删':
            continue
        for relp in lst:
            try:
                os.remove(lp(os.path.join(root, relp)))
                n += 1
            except FileNotFoundError:
                pass
            except OSError as exc:
                errs.append((relp, str(exc)))
    # empty directories, deepest first
    removed = 0
    for d, dirs, files in os.walk(lp(root), topdown=False):
        try:
            os.rmdir(d)
            removed += 1
        except OSError:
            pass
    left = sum(len(f) for _, _, f in os.walk(lp(root))) if os.path.isdir(lp(root)) else 0
    print('删了 %d 个文件、%d 个空目录，用时 %.0f 秒；删不掉 %d 个；%s 里还剩 %d 个文件' % (
        n, removed, time.time() - t0, len(errs), root, left))
    for relp, e in errs[:20]:
        print('  !! %s  %s' % (relp, e))
    with open(os.path.join(META, 'delete_errors.json'), 'w', encoding='utf-8') as f:
        json.dump(errs, f, ensure_ascii=False, indent=1)
    return 1 if errs else 0


def cmd_swap(a):
    """E:\\game_export -> renamed aside (--root), then a junction E:\\game_export -> D:\\game_export takes its place.

    The path E:\\game_export is away for a moment only; the old tree is deleted afterwards with `delete --root`.
    """
    import subprocess
    old = a.root
    if not old or os.path.lexists(old):
        print('要给旧目录一个还不存在的新名字: --root E:\\game_export_old_...')
        return 2
    st = os.lstat(SRC)
    import stat as _stat
    if st.st_file_attributes & _stat.FILE_ATTRIBUTE_REPARSE_POINT:
        print('E:\\game_export 已经是联接了')
        return 0
    try:
        os.rename(SRC, old)
    except OSError as exc:
        print('改名失败（有程序正开着里面的文件或目录？）: %s' % exc)
        return 1
    r = subprocess.run(['cmd', '/c', 'mklink', '/J', SRC, DEST], capture_output=True, text=True)
    print((r.stdout + r.stderr).strip())
    if r.returncode != 0 or not os.path.isdir(os.path.join(SRC, '_meta', 'migrate_20261227')):
        print('!! 联接没建成，把目录名改回去')
        if os.path.lexists(SRC):
            os.rmdir(SRC)
        os.rename(old, SRC)
        return 1
    print('E:\\game_export 现在指向 D:\\game_export；旧目录在 %s' % old)
    return 0


def cmd_junction(a):
    """E:\\game_export (must be empty or absent) -> junction to D:\\game_export."""
    import subprocess
    if os.path.lexists(SRC):
        if os.path.isdir(SRC) and not os.listdir(SRC):
            os.rmdir(SRC)
        else:
            print('E:\\game_export 还不是空的，不建联接')
            return 1
    r = subprocess.run(['cmd', '/c', 'mklink', '/J', SRC, DEST], capture_output=True, text=True)
    print((r.stdout + r.stderr).strip())
    print('联接可用:', os.path.isdir(os.path.join(SRC, '_meta')))
    return r.returncode


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('options')
    p.add_argument('--keep', default='')
    p.add_argument('--drop', default='')
    for name in ('plan', 'copy', 'verify', 'selfcheck', 'prune', 'delete', 'junction', 'relink', 'swap', 'dedupe'):
        p = sub.add_parser(name)
        p.add_argument('--only', nargs='+')
        p.add_argument('--workers', type=int, default=6)
        p.add_argument('--dedupe', action='store_true')
        p.add_argument('--rehash', action='store_true')
        p.add_argument('--lanes', type=int, default=4)
        p.add_argument('--show', type=int, default=8)
        p.add_argument('--apply', action='store_true')
        p.add_argument('--approve', default='')
        p.add_argument('--root', default='')
        p.add_argument('--retry', default='')
    a = ap.parse_args()
    if a.cmd == 'options':
        opts = {'keep': [c for c in a.keep.split(',') if c], 'drop': [c for c in a.drop.split(',') if c]}
        for c in opts['keep'] + opts['drop']:
            if c not in classify.CATS:
                sys.exit('没有这个类别: %s' % c)
        with open(options_path(), 'w', encoding='utf-8') as f:
            json.dump(opts, f)
        print(opts)
        return 0
    return {'plan': cmd_plan, 'copy': cmd_copy, 'verify': cmd_verify, 'selfcheck': cmd_selfcheck, 'prune': cmd_prune,
            'delete': cmd_delete, 'junction': cmd_junction, 'relink': cmd_relink, 'swap': cmd_swap, 'dedupe': cmd_dedupe}[a.cmd](a)


if __name__ == '__main__':
    sys.exit(main())
