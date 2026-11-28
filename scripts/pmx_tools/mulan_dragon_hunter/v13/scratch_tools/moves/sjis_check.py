import sys
import addon_utils
addon_utils.enable('mmd_tools', default_set=True)
from mmd_tools.core import pmx
m = pmx.load(sys.argv[sys.argv.index('--') + 1])
bad, long_ = [], []
for kind, items in (('bone', m.bones), ('morph', m.morphs)):
    for it in items:
        try:
            raw = it.name.encode('shift_jis')
        except UnicodeEncodeError:
            bad.append((kind, it.name))
            continue
        if len(raw) > 15:
            long_.append((kind, it.name, len(raw)))
print('SJIS bones', len(m.bones), 'morphs', len(m.morphs))
print('SJIS NOT ENCODABLE', bad)
print('SJIS LONGER THAN 15 BYTES (VMD cuts them)', long_[:30], len(long_))
