"""A .blend of a move for looking at it in Blender: the delivered model .blend with the VMD applied.

blender -b <model.blend> --python move_blend.py -- <move.vmd> <dst.blend> [--frames 0,20,40,72]

The model .blend (view_blend.py: separate parts, packed textures, lamps + camera) is ~60 MB; a fresh mmd_tools import
of the PMX joins everything into one mesh whose 59 shape keys span all 247k vertices (~250 MB), so the motion goes
onto the model file instead.  Importing the VMD through mmd_tools is also the check that every keyed bone name
matches the model (VMD names are Shift-JIS): the sword bone must move and the hands must stay on its grip.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
vmd, dst = os.path.abspath(argv[0]), os.path.abspath(argv[1])
frames = [0, 20, 40, 72]
if '--frames' in argv:
    frames = [int(v) for v in argv[argv.index('--frames') + 1].split(',')]

root = next(o for o in bpy.data.objects if o.mmd_type == 'ROOT')
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
for ob in bpy.context.view_layer.objects:
    ob.select_set(False)
root.hide_set(False)
root.select_set(True)
bpy.context.view_layer.objects.active = root
bpy.ops.mmd_tools.import_vmd(filepath=vmd, scale=1.0, margin=0, bone_mapper='PMX', update_scene_settings=True)
act = arm.animation_data.action if arm.animation_data else None
print('ACTION', act.name if act else None, 'fcurves', len(act.fcurves) if act else 0, 'range', tuple(act.frame_range) if act else None)
sc = bpy.context.scene
sc.frame_start = 0
sc.frame_end = int(act.frame_range[1]) if act else 84

# check: the sword moves, the hands hold its grip
sword = next((b for b in arm.data.bones if b.name in ('大剣',) or b.get('name_j') == '大剣'), None)
pb = arm.pose.bones
sword_pb = pb.get('大剣') or next(p for p in pb if p.mmd_bone.name_j == '大剣')
hand_r = next(p for p in pb if p.mmd_bone.name_j == '右手首')
hand_l = next(p for p in pb if p.mmd_bone.name_j == '左手首')


def seg_dist(p, a, b):
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared))
    return (p - (a + ab * t)).length


for f in frames:
    sc.frame_set(f)
    mw = arm.matrix_world
    head = mw @ sword_pb.head
    tail = mw @ sword_pb.tail
    blade = (tail - head).normalized()
    g0, g1 = head - blade * 1.65, head + blade * 1.65          # the grip runs ~1.65 either side of the bone head
    hr = mw @ hand_r.head.lerp(hand_r.tail, 0.45)      # middle of the palm
    hl = mw @ hand_l.head.lerp(hand_l.tail, 0.45)
    print('FRAME %3d sword head (%.2f %.2f %.2f)  right palm to grip %.2f  left palm to grip %.2f' % (
        f, head.x, head.y, head.z, seg_dist(hr, g0, g1), seg_dist(hl, g0, g1)))

cam = sc.camera
if cam is not None:
    target = Vector((0.0, -1.0, 13.5))
    a, e = math.radians(-28), math.radians(6)
    cam.location = target + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * 46
    cam.rotation_euler = (target - cam.location).to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = 40
sc.frame_set(0)
os.makedirs(os.path.dirname(dst), exist_ok=True)
bpy.context.preferences.filepaths.save_version = 0     # no .blend1 backup next to the delivered file
bpy.ops.wm.save_as_mainfile(filepath=dst, compress=False)
print('SAVED', dst, os.path.getsize(dst))
