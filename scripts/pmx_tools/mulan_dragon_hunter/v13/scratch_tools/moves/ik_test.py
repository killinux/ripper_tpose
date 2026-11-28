import math
import sys
import bpy
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
import addon_utils
addon_utils.enable('mmd_tools', default_set=True)
bpy.ops.mmd_tools.import_model(filepath=sys.argv[sys.argv.index('--') + 1], scale=1.0, types={'ARMATURE'},
                               clean_model=False, remove_doubles=False, log_level='ERROR')
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
pb = arm.pose.bones
tgt = bpy.data.objects.new('t', None); bpy.context.scene.collection.objects.link(tgt)
pole = bpy.data.objects.new('p', None); bpy.context.scene.collection.objects.link(pole)
tgt.location = (-2.5, -0.13, 13.24)
pole.location = (-4.2, 2.47, 15.1)

def run(label, lock_tw=False, use_pole=False, chain=3, iters=500):
    for p in pb:
        for c in list(p.constraints):
            if c.name.startswith('TEST'):
                p.constraints.remove(c)
    pb['腕捩.R'].lock_ik_x = pb['腕捩.R'].lock_ik_y = pb['腕捩.R'].lock_ik_z = lock_tw
    c = pb['ひじ.R'].constraints.new('IK'); c.name = 'TEST_IK'
    c.target = tgt; c.chain_count = chain; c.use_tail = True; c.iterations = iters
    if use_pole:
        c.pole_target = pole; c.pole_angle = math.radians(-90)
    bpy.context.view_layer.update()
    bpy.context.scene.frame_set(0)
    w = arm.matrix_world @ pb['手首.R'].head
    print('IKTEST %-34s miss %.3f  elbow angle %.1f' % (label, (w - tgt.location).length,
          math.degrees(pb['ひじ.R'].matrix.to_3x3().col[1].angle(pb['腕.R'].matrix.to_3x3().col[1]))))

run('plain chain 3')
run('lock 腕捩')
run('lock 腕捩 + pole', lock_tw=True, use_pole=True)
run('pole only', use_pole=True)
run('chain 2', chain=2)
print('solver', arm.pose.ik_solver)

from mathutils import Quaternion
def run2(label, side, bend_axis, bend_deg, pole_deg):
    for p in pb:
        for c in list(p.constraints):
            if c.name.startswith('TEST'):
                p.constraints.remove(c)
    el = pb['ひじ' + side]
    el.rotation_mode = 'QUATERNION'
    el.rotation_quaternion = Quaternion(bend_axis, math.radians(bend_deg))
    pb['腕捩' + side].lock_ik_x = pb['腕捩' + side].lock_ik_y = pb['腕捩' + side].lock_ik_z = True
    c = el.constraints.new('IK'); c.name = 'TEST_IK'
    c.target = tgt; c.chain_count = 3; c.use_tail = True
    c.pole_target = pole; c.pole_angle = math.radians(pole_deg)
    bpy.context.view_layer.update()
    bpy.context.scene.frame_set(0)
    w = arm.matrix_world @ pb['手首' + side].head
    e = arm.matrix_world @ el.head
    print('IK2 %-4s axis %-12s bend %4d pole %4d  miss %.3f  elbow->pole %.2f  elbow (%.2f %.2f %.2f)' % (
        side, bend_axis, bend_deg, pole_deg, (w - tgt.location).length, (e - pole.location).length, e.x, e.y, e.z))

for side, t, p in (('.R', (-2.5, -0.13, 13.24), (-4.2, 2.47, 15.1)), ('.L', (2.5, -0.13, 13.24), (4.2, 2.47, 15.1))):
    tgt.location = t
    pole.location = p
    for axis in ((1, 0, 0), (0, 0, 1)):
        for bend in (15, -15):
            for pa in (-90, 0, 90, 180):
                run2('', side, axis, bend, pa)
