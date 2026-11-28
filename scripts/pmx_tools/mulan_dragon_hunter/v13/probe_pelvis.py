"""Measure the base body round the pelvis and the chest for the 初代 (gen1) garments: the navel, the hip bones,
the groin creases, the buttock crease, thigh / breast slices.

blender -b --python probe_pelvis.py -- <out.txt>
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402,F401
from mathutils import Vector  # noqa: E402

import scene as S  # noqa: E402

out = sys.argv[sys.argv.index('--') + 1]
S.reset_scene()
root, arm, body = S.load_base()
S.strip_materials(body)
bvh = S.body_bvh(body)
L = []


def hit(o, d, far=8.0):
    p, n, i, _ = bvh.ray_cast(Vector(o), Vector(d).normalized(), far)
    return p


L.append('FRONT PROFILE x=0 (z, y) and x=0.5 / 0.9:')
for k in range(0, 46):
    z = 11.0 + k * 0.08
    a = hit((0, -4, z), (0, 1, 0))
    b = hit((0.5, -4, z), (0, 1, 0))
    c = hit((0.9, -4, z), (0, 1, 0))
    s = hit((3, 0.0, z), (-1, 0, 0))
    bk = hit((0, 4, z), (0, -1, 0))
    L.append('  z %.2f  y0 %s  y.5 %s  y.9 %s  side x %s  back y %s' % (
        z, '%.3f' % a.y if a else '-', '%.3f' % b.y if b else '-', '%.3f' % c.y if c else '-',
        '%.3f' % s.x if s else '-', '%.3f' % bk.y if bk else '-'))

L.append('TORSO RING (axis 0,0.2): theta -> r at z')
for z in (11.8, 12.2, 12.6, 13.0, 13.4, 13.8):
    row = []
    for th in range(0, 181, 15):
        t = math.radians(th)
        d = Vector((math.sin(t), -math.cos(t), 0))
        o = Vector((0, 0.2, z)) + d * 3.0
        p = hit(o, -d, 3.0)
        row.append('%d:%s' % (th, '%.2f' % ((p - Vector((0, 0.2, z))).length) if p else '-'))
    L.append('  z %.1f  %s' % (z, ' '.join(row)))

L.append('THIGH RING (axis = hip joint -> knee), r by theta at h along the bone:')
hip, knee = S.bone_head(arm, '足.L'), S.bone_head(arm, 'ひざ.L')
ax = (knee - hip).normalized()
fr = Vector((0, -1, 0))
fr = (fr - ax * fr.dot(ax)).normalized()
side = ax.cross(fr)
for h in (0.6, 1.0, 1.4, 1.8, 2.2, 2.6, 3.0, 4.0):
    c = hip + ax * h
    row = []
    for th in range(-180, 180, 30):
        t = math.radians(th)
        d = fr * math.cos(t) - side * math.sin(t)
        p = hit(c + d * 2.5, -d, 2.5)
        row.append('%d:%s' % (th, '%.2f' % (p - c).length if p else '-'))
    L.append('  h %.1f (z %.2f)  %s' % (h, c.z, ' '.join(row)))
L.append('thigh axis %s side %s' % (tuple(round(v, 3) for v in ax), tuple(round(v, 3) for v in side)))

L.append('CROTCH / BUTTOCK CREASE on x=0 from below:')
for y in (-0.6, -0.4, -0.2, 0.0, 0.2, 0.4, 0.6, 0.8, 1.0):
    p = hit((0, y, 9.0), (0, 0, 1), 5)
    L.append('  y %.1f  lowest skin z %s' % (y, '%.3f' % p.z if p else '-'))
L.append('BUTTOCK FOLD (back, x=0.6) z -> y:')
for k in range(0, 20):
    z = 10.6 + k * 0.12
    p = hit((0.6, 4, z), (0, -1, 0))
    L.append('  z %.2f  y %s' % (z, '%.3f' % p.y if p else '-'))

L.append('BREAST (L) front y over a grid x 0.1..1.9, z 15.2..17.4:')
for k in range(0, 12):
    z = 17.4 - k * 0.2
    row = []
    for i in range(0, 10):
        x = 0.1 + i * 0.2
        p = hit((x, -4, z), (0, 1, 0))
        row.append('%.2f' % p.y if p else '  -  ')
    L.append('  z %.1f  %s' % (z, ' '.join(row)))
open(out, 'w', encoding='utf-8').write('\n'.join(L))
print('WROTE', out)
