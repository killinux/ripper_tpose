import sys
import addon_utils
addon_utils.enable('mmd_tools', default_set=True)
from mmd_tools.core import pmx
m = pmx.load(sys.argv[sys.argv.index('--') + 1])
names = [b.name for b in m.bones]
i = names.index('大剑')
b = m.bones[i]
print('BONE 大剑 idx', i, 'parent', names[b.parent], 'pos', tuple(round(c, 2) for c in b.location), 'movable', b.isMovable, 'rotatable', b.isRotatable, 'visible', b.visible, 'controllable', b.isControllable)
n = 0
for v in m.vertices:
    w = v.weight
    if i in (w.bones if hasattr(w, 'bones') else []):
        n += 1
print('vertices weighted to it', n)
print('frames', [(f.name, len(f.data)) for f in m.display])
