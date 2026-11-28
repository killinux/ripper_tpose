"""Which bones carry the body's skin, and body slices (torso widths, limb radii) for laying out the armour.

blender -b --python probe_body.py -- <out.txt>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import scene as S  # noqa: E402

out = sys.argv[sys.argv.index('--') + 1]
S.reset_scene()
root, arm, body = S.load_base()
S.strip_materials(body)
me = body.data
names = {g.index: g.name for g in body.vertex_groups}
tot = {}
for v in me.vertices:
    for g in v.groups:
        if g.weight > 0.25:
            t = tot.setdefault(g.group, [0, Vector((0, 0, 0)), 0.0])
            t[0] += 1
            t[1] += v.co
            t[2] += g.weight
lines = []
for gi, (n, c, w) in sorted(tot.items(), key=lambda kv: -kv[1][0]):
    if n < 30:
        continue
    c = c / n
    lines.append('GROUP %-26s verts %6d  centre (%.2f %.2f %.2f)' % (names[gi], n, c.x, c.y, c.z))
bvh = S.body_bvh(body)
lines.append('TORSO SLICES z | half width x | front y | back y   (axis x=0, y=0.2)')
for i in range(0, 34):
    z = 11.6 + i * 0.2
    c = Vector((0, 0.2, z))
    a, _, _, _ = bvh.ray_cast(c + Vector((2.4, 0, 0)), Vector((-1, 0, 0)), 2.4)
    f, _, _, _ = bvh.ray_cast(c + Vector((0, -3.0, 0)), Vector((0, 1, 0)), 3.0)
    b, _, _, _ = bvh.ray_cast(c + Vector((0, 3.0, 0)), Vector((0, -1, 0)), 3.0)
    lines.append('  z %.1f  x %s  front %s  back %s' % (z, '%.2f' % a.x if a else None, '%.2f' % f.y if f else None,
                                                    '%.2f' % b.y if b else None))
for nm in ('上半身', '上半身1', '上半身2', '上半身3', '首', '肩.L', '腕.L', 'ひじ.L', '手首.L', '下半身', '足.L', 'ひざ.L', '足首.L',
           'つま先.L', '胸.L', 'Breast_L02', 'Breast_L03', '中指１.L', '中指３.L', '親指２.L', '人指３.L', '薬指３.L', '小指３.L'):
    if nm in arm.data.bones:
        h, t = S.bone_head(arm, nm), S.bone_tail(arm, nm)
        lines.append('BONE %-12s head (%.2f %.2f %.2f) tail (%.2f %.2f %.2f)' % (nm, h.x, h.y, h.z, t.x, t.y, t.z))
# breast apex, navel-ish, crotch
best = None
for i in range(40):
    for j in range(30):
        p, _, _, _ = bvh.ray_cast(Vector((0.4 + i * 0.04, -4, 15.6 + j * 0.06)), Vector((0, 1, 0)), 6)
        if p and (best is None or p.y < best.y):
            best = p
lines.append('BREAST APEX %s' % (tuple(round(v, 3) for v in best),))
cz = None
for i in range(60):
    z = 12.6 - i * 0.02
    p, _, _, _ = bvh.ray_cast(Vector((0, -3, z)), Vector((0, 1, 0)), 6)
    if p is None:
        cz = z
        break
lines.append('CROTCH z (first miss on x=0 going down) %s' % cz)
lo = min((body.matrix_world @ v.co).z for v in me.vertices)
lines.append('FLOOR z %.3f' % lo)
open(out, 'w', encoding='utf-8').write('\n'.join(lines))
print('WROTE', out)
