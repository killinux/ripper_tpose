# -*- coding: utf-8 -*-
"""Top-level sizes of a drive, hard links counted once (big files only are checked for links).  Read-only."""
import os, sys, collections, stat, time
sys.stdout.reconfigure(encoding='utf-8')
root = sys.argv[1]
depth = int(sys.argv[2]) if len(sys.argv) > 2 else 1
min_gb = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
tot = collections.Counter(); n = collections.Counter(); linked = collections.Counter(); newest = collections.Counter()
seen = set()
stack = [root.rstrip('\\')]
t0 = time.time()
while stack:
    d = stack.pop()
    try:
        it = os.scandir('\\\\?\\' + d + '\\')
    except OSError:
        continue
    with it:
        for e in it:
            try:
                st = e.stat(follow_symlinks=False)
            except OSError:
                continue
            p = d + '\\' + e.name
            if st.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                continue
            if stat.S_ISDIR(st.st_mode):
                stack.append(p)
                continue
            rel = p[len(root.rstrip('\\')) + 1:].split('\\')
            k = '\\'.join(rel[:min(depth, len(rel) - 1)]) or '(根目录文件)'
            size = st.st_size
            if size >= (8 << 20):
                try:
                    s2 = os.stat('\\\\?\\' + p)
                    if s2.st_nlink > 1:
                        if s2.st_ino in seen:
                            linked[k] += size
                            size = 0
                        else:
                            seen.add(s2.st_ino)
                except OSError:
                    pass
            tot[k] += size; n[k] += 1
            if st.st_mtime > newest[k]: newest[k] = st.st_mtime
print('%s  合计 %.1f GB，%d 个文件，%.0f 秒' % (root, sum(tot.values()) / 2**30, sum(n.values()), time.time() - t0))
rest = 0
for k, b in tot.most_common():
    if b / 2**30 >= min_gb:
        print('%9.1f GB %8d 个  最新 %s  %s%s' % (b / 2**30, n[k], time.strftime('%Y-%m-%d', time.localtime(newest[k])), k,
                                              '   (+%.0f GB 是硬链接，不另占空间)' % (linked[k] / 2**30) if linked[k] > 2**30 else ''))
    else:
        rest += b
print('%9.1f GB  其余小目录' % (rest / 2**30))
