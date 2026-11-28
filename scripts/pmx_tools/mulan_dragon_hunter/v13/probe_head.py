"""Measure the bare head of the base body (no hair): slices + landmarks, and render it from 4 sides.

blender -b --python probe_head.py -- <out_dir>
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import scene as S  # noqa: E402

out = sys.argv[sys.argv.index('--') + 1]
os.makedirs(out, exist_ok=True)
S.reset_scene()
root, arm, body = S.load_base()
n = S.strip_materials(body)
print('removed faces', n, 'left', len(body.data.polygons))
bvh = S.body_bvh(body)

print('HEAD SLICES  z | half width (x) | front y | back y')
for i in range(0, 30):
    z = 18.6 + i * 0.1
    c = Vector((0, 0.1, z))
    lx, _ = S.radial_hit(bvh, c, (1, 0, 0))
    fy, _ = S.radial_hit(bvh, c, (0, -1, 0))
    by, _ = S.radial_hit(bvh, c, (0, 1, 0))
    print('  z %.2f  x %s  front %s  back %s' % (z, '%.3f' % lx.x if lx else None, '%.3f' % fy.y if fy else None,
                                             '%.3f' % by.y if by else None))
top, _ = S.radial_hit(bvh, (0, 0.1, 20.0), (0, 0, 1))
print('skull top', top)
for nm in ('頭', '首', '首1', '目.L', 'Accessories_ear', '上半身3', '肩.L', '腕.L'):
    print('bone', nm, tuple(round(v, 3) for v in S.bone_head(arm, nm)))
# ear: outermost x around z 19.6..20.2 behind the face
best = None
for i in range(0, 14):
    z = 19.4 + i * 0.07
    for j in range(0, 12):
        y = -0.4 + j * 0.1
        p, _ = S.radial_hit(bvh, (0, y, z), (1, 0, 0))
        if p and (best is None or p.x > best.x):
            best = p
print('ear outermost', best)

S.setup_render(res=(900, 900))
S.add_lights()
for name, az, el in (('front', 0, 0), ('side', 90, 0), ('back', 180, 0), ('q', 35, 10), ('top', 0, 80)):
    S.shot(os.path.join(out, 'head_%s.png' % name), (0, 0.1, 20.0), azim=az, elev=el, dist=30, ortho=4.2)
print('DONE')
