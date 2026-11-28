import sys
import bpy
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
sc = bpy.context.scene
pb = arm.pose.bones
def find(nj):
    return next(p for p in pb if p.mmd_bone.name_j == nj)
sw, hr, hl = find('大剣'), find('右手首'), find('左手首')
def seg_dist(p, a, b):
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared))
    return (p - (a + ab * t)).length
act = arm.animation_data.action
print('ACTION', act.name, 'range', tuple(act.frame_range))
for f in [int(v) for v in sys.argv[sys.argv.index('--') + 1].split(',')]:
    sc.frame_set(f)
    mw = arm.matrix_world
    h, t = mw @ sw.head, mw @ sw.tail
    bl = (t - h).normalized()
    g0, g1 = h - bl * 1.65, h + bl * 1.65
    print('FRAME %3d sword (%.2f %.2f %.2f) | R wrist %.2f palm %.2f | L wrist %.2f palm %.2f' % (
        f, h.x, h.y, h.z, seg_dist(mw @ hr.head, g0, g1), seg_dist(mw @ (hr.head.lerp(hr.tail, 0.5)), g0, g1),
        seg_dist(mw @ hl.head, g0, g1), seg_dist(mw @ (hl.head.lerp(hl.tail, 0.5)), g0, g1)))
