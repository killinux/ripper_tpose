"""Apply text replacements to a file: python -I patch.py <file> <patch.json>

patch.json = [[old, new], ...]; every old string must occur exactly once (else the script stops, nothing written).
"""
import json
import sys

path, pj = sys.argv[1], sys.argv[2]
t = open(path, encoding='utf-8').read()
pairs = json.load(open(pj, encoding='utf-8'))
for i, (old, new) in enumerate(pairs):
    n = t.count(old)
    if n != 1:
        print('PATCH %d: found %d times: %r' % (i, n, old[:80]))
        sys.exit(1)
    t = t.replace(old, new)
open(path, 'w', encoding='utf-8').write(t)
print('patched', path, len(pairs), 'replacements')
