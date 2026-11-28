"""Print what the base PMX holds after an mmd_tools import: objects, materials, bounds, bones.

blender -b --python probe_base.py -- <model.pmx> [scale]
"""
import sys

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
path = argv[0]
scale = float(argv[1]) if len(argv) > 1 else 1.0

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.preferences.addon_enable(module='mmd_tools')
bpy.ops.mmd_tools.import_model(filepath=path, scale=scale, types={'MESH', 'ARMATURE', 'MORPHS'},
                               clean_model=False, remove_doubles=False, log_level='ERROR')
for ob in bpy.data.objects:
    if ob.type == 'MESH':
        me = ob.data
        co = [ob.matrix_world @ v.co for v in me.vertices]
        lo = Vector((min(c.x for c in co), min(c.y for c in co), min(c.z for c in co)))
        hi = Vector((max(c.x for c in co), max(c.y for c in co), max(c.z for c in co)))
        print('MESH %-40s verts %6d faces %6d  lo (%.2f %.2f %.2f) hi (%.2f %.2f %.2f) shapekeys %d' % (
            ob.name, len(me.vertices), len(me.polygons), lo.x, lo.y, lo.z, hi.x, hi.y, hi.z,
            len(me.shape_keys.key_blocks) if me.shape_keys else 0))
        for i, m in enumerate(me.materials):
            n = sum(1 for p in me.polygons if p.material_index == i)
            tex = ''
            if m and m.node_tree:
                for nd in m.node_tree.nodes:
                    if nd.type == 'TEX_IMAGE' and nd.image:
                        tex += ' ' + bpy.path.basename(nd.image.filepath)
            print('    mat %2d %-44s faces %6d%s' % (i, m.name if m else None, n, tex))
    elif ob.type == 'ARMATURE':
        print('ARMATURE', ob.name, 'bones', len(ob.data.bones))
        for b in ob.data.bones:
            h = ob.matrix_world @ b.head_local
            t = ob.matrix_world @ b.tail_local
            print('    bone %-28s parent %-22s head (%.2f %.2f %.2f) tail (%.2f %.2f %.2f) deform %s' % (
                b.name, b.parent.name if b.parent else None, h.x, h.y, h.z, t.x, t.y, t.z, b.use_deform))
    else:
        print(ob.type, ob.name)
