"""Save a copy of the work .blend that is pleasant to open by hand.

blender -b <v13_wip.blend> --python view_blend.py -- <dst.blend> [check.png]

What it adds to the build's file: lamps + camera (so Rendered view works), viewports in Material Preview looking
at the head, the base armature / root hidden (Alt+H shows them), the new parts in their own collection, all
textures packed into the file (it can be moved anywhere).
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import scene as S  # noqa: E402

argv = sys.argv[sys.argv.index('--') + 1:]
dst = os.path.abspath(argv[0])
check = os.path.abspath(argv[1]) if len(argv) > 1 else None

sc = bpy.context.scene
S.setup_render(res=(1100, 1400))
S.add_lights()
whole = len(argv) > 2 and argv[2] == 'body'
target = Vector((0.0, 0.3, 12.4)) if whole else Vector((0.0, 0.3, 21.0))
if check:
    S.shot(check, target, azim=32, elev=-4, dist=95 if whole else 30, lens=100)
else:
    cam = S.camera()
    a, e = math.radians(32), math.radians(-4)
    pos = target + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * 30
    cam.location = pos
    cam.rotation_euler = (target - pos).to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = 100


def collection(name):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in sc.collection.children:
        sc.collection.children.link(c)
    return c


def move(ob, coll):
    for c in list(ob.users_collection):
        c.objects.unlink(ob)
    coll.objects.link(ob)


gen1 = any(ob.name.startswith('v14_') for ob in sc.objects)
new_parts = collection('v14 初代 新建模' if gen1 else 'v13 新建模')
base = collection('素体 a08')
rig = collection('灯光和相机')
arm = None
for ob in list(sc.objects):
    if ob.name.startswith(('v13_', 'v14_')):
        move(ob, new_parts)
    elif ob.type in ('LIGHT', 'CAMERA'):
        move(ob, rig)
    else:
        move(ob, base)
        if ob.type == 'ARMATURE':
            arm = ob
for ob in sc.objects:
    if ob.type in ('ARMATURE', 'EMPTY') or ob.mmd_type in ('RIGID_BODY', 'JOINT'):
        ob.hide_set(True)                       # bones, rigid bodies, joints: Alt+H shows them again
    ob.select_set(False)

# viewports: material preview, looking at the head from the front-left
a, e = math.radians(35), math.radians(8)
eye_dir = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
quat = (-eye_dir).to_track_quat('-Z', 'Y')
n = 0
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type != 'VIEW_3D':
            continue
        for space in area.spaces:
            if space.type != 'VIEW_3D':
                continue
            space.shading.type = 'MATERIAL'
            space.clip_end = 2000
            space.overlay.show_relationship_lines = False
            r3d = space.region_3d
            if r3d is not None:
                r3d.view_perspective = 'PERSP'
                r3d.view_location = Vector((0.0, 0.4, 12.4)) if whole else Vector((0.0, 0.4, 20.8))
                r3d.view_distance = 38.0 if whole else 11.0
                r3d.view_rotation = quat
            n += 1
print('viewports set', n)

bpy.ops.file.pack_all()
os.makedirs(os.path.dirname(dst), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=dst, compress=False)
print('SAVED', dst, os.path.getsize(dst))
