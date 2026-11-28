import sys, os
import addon_utils
addon_utils.enable('mmd_tools', default_set=True)
from mmd_tools.core import pmx
m = pmx.load(sys.argv[sys.argv.index('--') + 1])
for mat in m.materials:
    if mat.sphere_texture is not None and mat.sphere_texture >= 0:
        t = m.textures[mat.sphere_texture].path
        print('SPHERE %-18s mode %d  %s exists %s  spec %s shin %.0f' % (mat.name, mat.sphere_texture_mode, os.path.basename(t), os.path.isfile(t), tuple(round(c, 2) for c in mat.specular), mat.shininess))
