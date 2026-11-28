"""Put an exported PMX into the delivery folder under its final name, textures in their own folder.

blender -b --python deliver.py -- <staged.pmx> <dst.pmx> <texture folder name>

mmd_tools always copies textures to "<pmx dir>/textures"; the delivery folder already holds v1's "textures" (same
file names for the base body, other pictures), so the PMX is re-saved with its textures in e.g. "textures_v13".
Uses mmd_tools' own PMX reader / writer (texture paths are absolute after load and written relative on save).
"""
import os
import shutil
import sys

import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
import addon_utils  # noqa: E402

addon_utils.enable('mmd_tools', default_set=True)
from mmd_tools.core import pmx  # noqa: E402

argv = sys.argv[sys.argv.index('--') + 1:]
src, dst, folder = os.path.abspath(argv[0]), os.path.abspath(argv[1]), argv[2]
m = pmx.load(src)
tex_dir = os.path.join(os.path.dirname(dst), folder)
os.makedirs(tex_dir, exist_ok=True)
n = 0
for t in m.textures:
    if not os.path.isfile(t.path):
        print('MISSING', t.path)
        continue
    new = os.path.join(tex_dir, os.path.basename(t.path))
    shutil.copy2(t.path, new)
    t.path = new
    n += 1
pmx.save(dst, m)
print('DELIVERED %s (%d bytes), %d textures -> %s' % (dst, os.path.getsize(dst), n, tex_dir))
chk = pmx.load(dst)
print('RELOAD vertices %d faces %d materials %d bones %d morphs %d rigids %d joints %d; textures ok %s' % (
    len(chk.vertices), len(chk.faces), len(chk.materials), len(chk.bones), len(chk.morphs), len(chk.rigids), len(chk.joints),
    all(os.path.isfile(t.path) and os.path.dirname(t.path) == tex_dir for t in chk.textures)))
