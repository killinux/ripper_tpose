import bpy
from mathutils import Vector
dg = bpy.context.evaluated_depsgraph_get()
for target in (Vector((0.88, -1.75, 16.2)), Vector((-0.88, -1.75, 16.2))):
    print('== near', tuple(target))
    for ob in bpy.data.objects:
        if ob.type != 'MESH' or ob.hide_render:
            continue
        ev = ob.evaluated_get(dg)
        me = ev.to_mesh()
        mw = ob.matrix_world
        best = None
        for v in me.vertices:
            d = ((mw @ v.co) - target).length
            if best is None or d < best[0]:
                best = (d, mw @ v.co)
        if best and best[0] < 0.25:
            print('  %-28s nearest %.3f at %s  mats %s' % (ob.name, best[0], tuple(round(c, 3) for c in best[1]), [m.name for m in ob.data.materials][:6]))
        ev.to_mesh_clear()
