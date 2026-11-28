import os, sys
sys.path.insert(0, r'E:\code\othercode\ripper_tpose\scripts\pmx_tools\mulan_dragon_hunter\v13')
import bpy
import scene as S
out = sys.argv[sys.argv.index('--') + 1]
S.setup_render(res=(900, 700))
S.add_lights()
parts = [o for o in bpy.data.objects if o.type == 'MESH' and (o.name.startswith('v14_') or 'nude' in o.name)]
orig = {o.name: o.hide_render for o in parts}
print('rendered meshes:', [o.name for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render][:80])
def show(names_hidden, tag):
    for o in parts:
        o.hide_render = orig[o.name] or any(o.name.startswith(n) for n in names_hidden)
    S.shot(os.path.join(out, 'hide_%s.png' % tag), (0, -1.0, 16.3), azim=-10, elev=5, dist=12, lens=100, res=(900, 700))
show([], 'all')
show(['v14_torso_cups'], 'nocups')
show(['v14_torso_claws'], 'noclaws')
show(['v14_torso_cups', 'v14_torso_claws'], 'nocupsclaws')
