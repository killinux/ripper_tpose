import sys
import addon_utils
addon_utils.enable('mmd_tools', default_set=True)
from mmd_tools.core import pmx
ms = [pmx.load(p) for p in sys.argv[sys.argv.index('--') + 1:]]
a, b = ms
print('COUNTS', [(len(m.vertices), len(m.faces), len(m.materials), len(m.bones), len(m.morphs)) for m in ms])
print('MATERIAL ORDER SAME', [x.name for x in a.materials] == [x.name for x in b.materials])
diff = [(x.name, x.sphere_texture_mode, y.sphere_texture_mode, tuple(x.specular), tuple(y.specular), x.shininess, y.shininess)
        for x, y in zip(a.materials, b.materials)
        if x.sphere_texture_mode != y.sphere_texture_mode or tuple(round(c, 4) for c in x.specular) != tuple(round(c, 4) for c in y.specular) or abs(x.shininess - y.shininess) > 1e-4]
print('MATERIAL PARAM DIFFS', diff)
print('VERTEX POS SAME', all((p.co == q.co) for p, q in zip(a.vertices[::997], b.vertices[::997])))
