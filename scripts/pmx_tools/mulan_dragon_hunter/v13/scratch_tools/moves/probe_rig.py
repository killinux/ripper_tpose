import sys
import bpy
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
import addon_utils
addon_utils.enable('mmd_tools', default_set=True)
path = sys.argv[sys.argv.index('--') + 1]
bpy.ops.mmd_tools.import_model(filepath=path, scale=1.0, types={'MESH', 'ARMATURE', 'MORPHS', 'DISPLAY'}, clean_model=False,
                               remove_doubles=False, log_level='ERROR')
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
print('ARM', arm.name, 'matrix identity', arm.matrix_world == arm.matrix_world.Identity(4))
want = ['センター', 'グルーブ', '腰', '上半身', '上半身1', '上半身2', '上半身3', '首', '首1', '頭', '下半身', '肩.R', '肩C.R', '腕.R', '腕捩.R',
        'ひじ.R', '手捩.R', '手首.R', '人指１.R', '中指１.R', '小指１.R', '親指１.R', '人指２.R', '足ＩＫ.R', '足ＩＫ.L', 'ひざ.R', '足.R', '大剑']
B = arm.data.bones
for n in want:
    if n not in B:
        print('MISSING', n); continue
    b = B[n]
    m = b.matrix_local
    x, y, z = m.col[0].xyz, m.col[1].xyz, m.col[2].xyz
    print('%-6s head %s tail %s | X %s Y %s Z %s | parent %s' % (n, tuple(round(c, 2) for c in b.head_local), tuple(round(c, 2) for c in b.tail_local),
          tuple(round(c, 2) for c in x), tuple(round(c, 2) for c in y), tuple(round(c, 2) for c in z), b.parent.name if b.parent else '-'))
pb = arm.pose.bones
for n in ('ひざ.R', 'ひざ.L', '足首.R'):
    print('CONSTRAINTS', n, [(c.type, getattr(c, 'subtarget', '')) for c in pb[n].constraints])
print('rot modes', pb['腕.R'].rotation_mode, pb['センター'].rotation_mode)
print('finger names', [b.name for b in B if '.R' in b.name and any(k in b.name for k in ('指',))][:20])
