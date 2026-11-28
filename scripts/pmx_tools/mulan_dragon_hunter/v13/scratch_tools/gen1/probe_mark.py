import os, sys
sys.path.insert(0, r'E:\code\othercode\ripper_tpose\scripts\pmx_tools\mulan_dragon_hunter\v13')
import bpy
from mathutils import Vector
import scene as S
out = sys.argv[sys.argv.index('--') + 1]
S.reset_scene()
root, arm, body = S.load_base()
S.strip_materials(body)
S.principled_base(body)
for o in bpy.data.objects:
    if o.type == 'MESH' and o is not body:
        o.hide_render = True
for x, z, col in ((1.16, 16.48, (1, 0, 0, 1)), (-1.16, 16.48, (1, 0, 0, 1)), (0.88, 16.20, (0, 0.3, 1, 1)), (-0.88, 16.20, (0, 0.3, 1, 1))):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.025, location=(x, -1.80 if abs(x) < 1 else -1.74, z))
    s = bpy.context.object
    m = bpy.data.materials.new('mk'); m.diffuse_color = col
    m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = col
    m.node_tree.nodes['Principled BSDF'].inputs['Emission'].default_value = col
    s.data.materials.append(m)
S.setup_render(res=(1000, 800))
S.add_lights()
S.shot(os.path.join(out, 'mark_front.png'), (0, -1.0, 16.3), azim=0, elev=0, dist=12, lens=100, res=(1000, 800))
S.shot(os.path.join(out, 'mark_side.png'), (0.9, -1.0, 16.3), azim=60, elev=0, dist=12, lens=100, res=(1000, 800))
