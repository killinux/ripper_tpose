"""Does the ponytail's physics hold?  Import the PMX with physics, build the rig, shake the model for 120 frames.

blender -b --python physics_test.py -- <model.pmx> <out_dir>

The centre bone swings left / right and the head nods; prints where the tip of the last ponytail bone is every
10 frames (rest position first) and renders three frames.  A sound chain stays near the rest shape and swings a
little; a broken one flies off or folds into the head.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
from mathutils import Quaternion, Vector  # noqa: E402

import scene as S  # noqa: E402

argv = sys.argv[sys.argv.index('--') + 1:]
path, out = os.path.abspath(argv[0]), os.path.abspath(argv[1])
os.makedirs(out, exist_ok=True)
S.reset_scene()
bpy.ops.mmd_tools.import_model(filepath=path, scale=1.0, types={'MESH', 'ARMATURE', 'PHYSICS', 'MORPHS', 'DISPLAY'},
                               clean_model=False, remove_doubles=False, log_level='ERROR')
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
root = arm.parent
sc = bpy.context.scene
sc.frame_start, sc.frame_end = 1, 120


def tip():
    pb = arm.pose.bones['ポニテ4']
    return arm.matrix_world @ pb.tail


rest = tip().copy()
print('REST tip (%.2f %.2f %.2f)' % tuple(rest))
centre = arm.pose.bones['センター']
head = arm.pose.bones['頭']
head.rotation_mode = 'QUATERNION'
for f in range(1, 121, 5):
    t = (f - 1) / 30.0
    centre.location = centre.bone.matrix_local.to_3x3().inverted() @ Vector((1.6 * math.sin(t * 2.2) * min(1.0, t), 0, 0))
    centre.keyframe_insert('location', frame=f)
    ax = head.bone.matrix_local.to_3x3().inverted() @ Vector((1, 0, 0))
    head.rotation_quaternion = Quaternion(ax.normalized(), math.radians(18) * math.sin(t * 3.0) * min(1.0, t))
    head.keyframe_insert('rotation_quaternion', frame=f)
for o in bpy.data.objects:
    o.select_set(False)
root.select_set(True)
bpy.context.view_layer.objects.active = root
bpy.ops.mmd_tools.build_rig()
rbw = sc.rigidbody_world
rbw.point_cache.frame_start, rbw.point_cache.frame_end = 1, 120
rbw.substeps_per_frame = 6
rbw.solver_iterations = 20
S.setup_render(res=(800, 1000), ambient=0.5)
S.add_lights(energy=0.8)
worst = 0.0
for f in range(1, 121):
    sc.frame_set(f)
    p = tip()
    hd = arm.matrix_world @ arm.pose.bones['頭'].head
    d = (p - hd).length
    worst = max(worst, abs(d - (rest - (arm.matrix_world @ arm.pose.bones['頭'].bone.head_local)).length))
    if f % 10 == 0 or f == 1:
        print('frame %3d tip (%.2f %.2f %.2f)  distance to head joint %.2f' % (f, p.x, p.y, p.z, d))
    if f in (40, 80, 120):
        S.shot(os.path.join(out, 'phys_%03d.png' % f), (0, 0.6, 19.5), azim=115, elev=5, dist=50, ortho=13.0)
print('WORST change of the tip-to-head distance %.2f' % worst)
print('PHYSICS TEST DONE')
