"""Re-open check: blender -b <file.blend> --python check_blend.py -- <out.png>
Lists objects per collection, images (packed or not, missing files) and renders the saved camera view."""
import os
import sys

import bpy

out = sys.argv[sys.argv.index('--') + 1]
for c in bpy.data.collections:
    print('COLLECTION', c.name, [o.name for o in c.objects][:12])
bad = 0
for im in bpy.data.images:
    if im.source != 'FILE':
        continue
    packed = im.packed_file is not None
    exists = os.path.exists(bpy.path.abspath(im.filepath))
    if not packed and not exists:
        bad += 1
    print('IMAGE %-46s packed %s file-exists %s size %s' % (im.name, packed, exists, tuple(im.size)))
print('MISSING IMAGES', bad)
sc = bpy.context.scene
print('camera', sc.camera.name if sc.camera else None, 'engine', sc.render.engine)
sc.render.filepath = os.path.abspath(out)
sc.render.resolution_x, sc.render.resolution_y = 880, 1120
bpy.ops.render.render(write_still=True)
print('RENDERED', out)
