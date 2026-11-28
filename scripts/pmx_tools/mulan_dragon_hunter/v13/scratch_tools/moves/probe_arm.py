import sys
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
import addon_utils
addon_utils.enable('mmd_tools', default_set=True)
bpy.ops.mmd_tools.import_model(filepath=sys.argv[sys.argv.index('--') + 1], scale=1.0, types={'MESH', 'ARMATURE', 'PHYSICS', 'MORPHS', 'DISPLAY'},
                               clean_model=False, remove_doubles=False, log_level='ERROR')
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
pb = arm.pose.bones
for n in ('肩P.R', '肩.R', '肩C.R', '腕.R', '腕捩.R', 'ひじ.R', '手捩.R', '手首.R'):
    p = pb[n]
    print('BONE %-6s parent %-6s cons %s lock_ik %s ik_stretch %.2f use_ik_limit %s%s%s lock_rot %s' % (
        n, p.parent.name if p.parent else '-', [(c.name, c.type, getattr(c, 'subtarget', '')) for c in p.constraints],
        (p.lock_ik_x, p.lock_ik_y, p.lock_ik_z), p.ik_stretch, p.use_ik_limit_x, p.use_ik_limit_y, p.use_ik_limit_z, tuple(p.lock_rotation)))
# children of the arm chain that have constraints targeting chain bones
for p in pb:
    for c in p.constraints:
        st = getattr(c, 'subtarget', '')
        if st in ('腕.R', '腕捩.R', 'ひじ.R', '手捩.R', '手首.R'):
            print('REF %-14s %-24s %-18s -> %s' % (p.name, c.name, c.type, st))
# drivers on the armature's pose bones
ad = arm.animation_data
if ad:
    for d in ad.drivers:
        if any(k in d.data_path for k in ('腕', 'ひじ', '手首', '肩')):
            print('DRIVER', d.data_path, d.array_index)
