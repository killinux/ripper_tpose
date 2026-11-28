"""Check an exported PMX from the outside: parse it, re-import it into an empty Blender, render rest + a pose.

blender -b --python verify_pmx.py -- <model.pmx> <out_dir>

Prints: counts, the material order (alpha materials must be last), bones whose parent comes after them (MMD
evaluates bones in file order), morph / rigid body / joint counts, missing textures.  Renders rest_front / rest_back
/ rest_q and pose_q / pose_back (arms lowered and bent, head and chest turned, left leg lifted through its IK bone)
with the model's own MMD materials - what MMD will roughly show.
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
from mmd_tools.core import pmx  # noqa: E402

m = pmx.load(path)
print('PMX name %r  vertices %d  faces %d  materials %d  bones %d  morphs %d  rigids %d  joints %d  frames %d' % (
    m.name, len(m.vertices), len(m.faces), len(m.materials), len(m.bones), len(m.morphs), len(m.rigids), len(m.joints),
    len(m.display)))
base = os.path.dirname(path)
missing = [t.path for t in m.textures if not os.path.exists(os.path.join(base, t.path))]
print('TEXTURES %d  missing %d %s' % (len(m.textures), len(missing), missing[:5]))
for i, mat in enumerate(m.materials):
    tex = m.textures[mat.texture].path if 0 <= mat.texture < len(m.textures) else '-'
    print('MAT %2d %-26s faces %6d alpha %.2f double %s edge %s tex %s' % (i, mat.name, mat.vertex_count // 3, mat.diffuse[3],
                                                                            mat.is_double_sided, mat.enabled_toon_edge, tex))
bad = [(i, b.name) for i, b in enumerate(m.bones) if b.parent is not None and b.parent >= i]
print('BONES with parent after child: %d %s' % (len(bad), bad[:8]))
names = [b.name for b in m.bones]
print('DUPLICATE bone names:', len(names) - len(set(names)))
kinds = {}
for mo in m.morphs:
    kinds[type(mo).__name__] = kinds.get(type(mo).__name__, 0) + 1
print('MORPHS', kinds, [mo.name for mo in m.morphs if 'Material' in type(mo).__name__])
print('TAIL bones', [(i, b.name, m.bones[b.parent].name) for i, b in enumerate(m.bones) if 'ポニテ' in b.name])
print('TAIL rigids', [(r.name, r.mode, r.bone) for r in m.rigids if 'ポニテ' in r.name])
ws = {}
for v in m.vertices:
    ws[type(v.weight.weights).__name__ if hasattr(v.weight, 'weights') else str(v.weight.type)] = 1
big = max(abs(c) for v in m.vertices for c in v.co)
print('max |coordinate| %.2f' % big)

bpy.ops.mmd_tools.import_model(filepath=path, scale=1.0, types={'MESH', 'ARMATURE', 'MORPHS', 'DISPLAY'}, clean_model=False,
                               remove_doubles=False, log_level='ERROR')
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
S.setup_render(res=(1000, 1300), ambient=0.5)
S.add_lights(energy=0.8)
c = (0, 0.3, 12.3)
for name, az in (('front', 0), ('q', 35), ('back', 180)):
    S.shot(os.path.join(out, 'rest_%s.png' % name), c, azim=az, elev=0, dist=60, ortho=26.0)


def turn(bone, axis, deg):
    pb = arm.pose.bones.get(bone)
    if pb is None:
        print('no bone', bone)
        return
    local = pb.bone.matrix_local.to_3x3().inverted() @ Vector(axis)
    pb.rotation_mode = 'QUATERNION'
    pb.rotation_quaternion = Quaternion(local.normalized(), math.radians(deg)) @ pb.rotation_quaternion


turn('腕.L', (0, 1, 0), 34)
turn('腕.R', (0, 1, 0), -34)
turn('ひじ.L', (0, 0, 1), 55)
turn('ひじ.R', (0, 0, 1), -55)
turn('頭', (0, 0, 1), 28)
turn('上半身2', (0, 0, 1), -14)
turn('上半身', (1, 0, 0), 8)
ik = arm.pose.bones.get('足ＩＫ.L')
if ik is not None:
    ik.location = ik.bone.matrix_local.to_3x3().inverted() @ Vector((0.4, -3.0, 2.6))
bpy.context.view_layer.update()
for name, az in (('q', 35), ('back', 180), ('side', 90)):
    S.shot(os.path.join(out, 'pose_%s.png' % name), c, azim=az, elev=0, dist=60, ortho=26.0)
print('VERIFY DONE')
