"""List the base model's rigid bodies / joints and which bones only the removed materials (hair, weapons) used.

blender -b --python probe_physics.py -- <out.txt>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402

import scene as S  # noqa: E402

out = sys.argv[sys.argv.index('--') + 1]
S.reset_scene()
root, arm, body = S.load_base(physics=True)
me = body.data
names = {g.index: g.name for g in body.vertex_groups}
removed = {i for i, m in enumerate(me.materials) if m and m.name in S.REMOVE_MATERIALS}
used_kept, used_removed = set(), set()
vert_removed = [True] * len(me.vertices)
for p in me.polygons:
    if p.material_index not in removed:
        for i in p.vertices:
            vert_removed[i] = False
for v in me.vertices:
    for g in v.groups:
        if g.weight > 0.01:
            (used_removed if vert_removed[v.index] else used_kept).add(names[g.group])
only_removed = sorted(used_removed - used_kept)
lines = ['BONES ONLY USED BY REMOVED MATERIALS (%d): %s' % (len(only_removed), ' '.join(only_removed))]
rb = [o for o in bpy.data.objects if o.mmd_type == 'RIGID_BODY']
jt = [o for o in bpy.data.objects if o.mmd_type == 'JOINT']
lines.append('RIGID BODIES %d  JOINTS %d' % (len(rb), len(jt)))
for o in rb:
    r = o.mmd_rigid
    lines.append('RB %-28s bone %-22s type %s shape %s group %d size (%.2f %.2f %.2f) loc (%.2f %.2f %.2f) mass %.2f' % (
        r.name_j, r.bone, r.type, r.shape, r.collision_group_number, r.size[0], r.size[1], r.size[2],
        o.location.x, o.location.y, o.location.z, o.rigid_body.mass if o.rigid_body else -1))
frames = root.mmd_root.display_item_frames
lines.append('DISPLAY FRAMES: ' + ' | '.join('%s(%d)' % (f.name, len(f.data)) for f in frames))
lines.append('MORPHS vertex %d bone %d material %d group %d uv %d' % (
    len(root.mmd_root.vertex_morphs), len(root.mmd_root.bone_morphs), len(root.mmd_root.material_morphs),
    len(root.mmd_root.group_morphs), len(root.mmd_root.uv_morphs)))
lines.append('ROOT name %r name_e %r' % (root.mmd_root.name, root.mmd_root.name_e))
open(out, 'w', encoding='utf-8').write('\n'.join(lines))
print('WROTE', out)
