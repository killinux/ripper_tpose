"""v13 scene helpers: load the base body (mmd_tools import), strip what is not body, body BVH,
mesh objects from python data, renders.  Units = MMD units (1 unit = 8 cm), Blender Z up, the model faces -Y,
her LEFT is +X.
"""
import math
import os

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

BASE_PMX = r'E:\game_export\RiseOfEros\Inase\pmx\pc_a08_hd_nude\pc_a08_hd_nude_bustB.pmx'
TOON_DIR = r'E:\tools\MikuMikuDanceE_v932x64\Data'
REMOVE_MATERIALS = ('pc_a_nk_hair', 'wp_a08_l', 'wp_a08_r', 'pc_a08_hd_body2')
CM = 0.125          # one centimetre in model units


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import addon_utils
    addon_utils.enable('mmd_tools', default_set=True)
    prefs = bpy.context.preferences.addons['mmd_tools'].preferences
    prefs.shared_toon_folder = TOON_DIR
    bpy.context.preferences.filepaths.save_version = 0


def load_base(path=BASE_PMX, physics=False):
    """Import the base PMX; returns (root, armature, body_mesh)."""
    types = {'MESH', 'ARMATURE', 'MORPHS', 'DISPLAY'}
    if physics:
        types.add('PHYSICS')
    bpy.ops.mmd_tools.import_model(filepath=path, scale=1.0, types=types, clean_model=False,
                                   remove_doubles=False, log_level='ERROR')
    arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    body = next(o for o in bpy.data.objects if o.type == 'MESH' and o.parent == arm)
    root = arm.parent
    return root, arm, body


def strip_materials(body, names=REMOVE_MATERIALS):
    """Delete the faces of the given materials (hair, weapons ...) and their slots."""
    me = body.data
    idx = {i for i, m in enumerate(me.materials) if m and m.name in names}
    bm = bmesh.new()
    bm.from_mesh(me)
    faces = [f for f in bm.faces if f.material_index in idx]
    bmesh.ops.delete(bm, geom=faces, context='FACES')
    loose = [v for v in bm.verts if not v.link_faces]
    bmesh.ops.delete(bm, geom=loose, context='VERTS')
    bm.to_mesh(me)
    bm.free()
    # drop the emptied slots (highest index first)
    bpy.context.view_layer.objects.active = body
    for i in sorted(idx, reverse=True):
        body.active_material_index = i
        bpy.ops.object.material_slot_remove()
    return len(faces)


def principled_base(body, skin=('pc_a01_nk_body', 'pc_a_nk_face')):
    """Give the base materials a Principled surface (the mmd shader renders the skin wet under plain lamps).

    The mmd_base_tex node and the mmd_material properties stay, so the PMX export is unchanged.
    """
    for mat in body.data.materials:
        if mat is None or not mat.use_nodes:
            continue
        nt = mat.node_tree
        tex = nt.nodes.get('mmd_base_tex')
        if tex is None or tex.image is None:
            continue
        out = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL' and n.is_active_output), None)
        if out is None:
            continue
        bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
        bsdf.name = 'v13_principled'
        bsdf.location = (out.location.x - 300, out.location.y - 400)
        is_skin = mat.name in skin
        bsdf.inputs['Roughness'].default_value = 0.48 if is_skin else 0.35
        bsdf.inputs['Specular'].default_value = 0.32 if is_skin else 0.5
        nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
        if not is_skin:
            nt.links.new(tex.outputs['Alpha'], bsdf.inputs['Alpha'])
            mat.blend_method = 'HASHED' if mat.name in ('lash', 'brow') else mat.blend_method
        import mats
        mats.keep_principled(mat, bsdf)


def body_bvh(body, materials=None):
    """BVH of the body's rest shape (world space); optionally only the faces of some materials."""
    me = body.data
    mw = body.matrix_world
    verts = [mw @ v.co for v in me.vertices]
    keep = None
    if materials:
        keep = {i for i, m in enumerate(me.materials) if m and m.name in materials}
    polys = [tuple(p.vertices) for p in me.polygons if keep is None or p.material_index in keep]
    return BVHTree.FromPolygons(verts, polys, epsilon=0.0)


def ray(bvh, origin, direction, dist=100.0):
    """First hit of a ray -> (location, normal) or (None, None)."""
    loc, nor, _i, _d = bvh.ray_cast(Vector(origin), Vector(direction).normalized(), dist)
    return loc, nor


def radial_hit(bvh, centre, direction, far=6.0):
    """Outermost surface point seen from OUTSIDE looking at an axis point: cast from far away back to the centre."""
    d = Vector(direction).normalized()
    o = Vector(centre) + d * far
    loc, nor, _i, _d = bvh.ray_cast(o, -d, far)
    return loc, nor


def new_object(name, verts, faces, uvs=None, smooth=True, collection=None):
    """Mesh object from python lists.  uvs = per-vertex (u, v) list or None."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    me.update()
    if uvs is not None:
        layer = me.uv_layers.new(name='UVMap')
        for poly in me.polygons:
            for li in poly.loop_indices:
                layer.data[li].uv = uvs[me.loops[li].vertex_index]
    for p in me.polygons:
        p.use_smooth = smooth
    ob = bpy.data.objects.new(name, me)
    (collection or bpy.context.scene.collection).objects.link(ob)
    return ob


def join(objects, name):
    """Join mesh objects into one (keeps materials / UVs)."""
    objects = [o for o in objects if o is not None]
    bpy.ops.object.select_all(action='DESELECT')
    for o in objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    if len(objects) > 1:
        bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    ob.name = name
    ob.data.name = name
    return ob


def apply_modifiers(ob):
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    for m in list(ob.modifiers):
        bpy.ops.object.modifier_apply(modifier=m.name)


def shade(ob, smooth=True, auto_angle=None):
    for p in ob.data.polygons:
        p.use_smooth = smooth
    if auto_angle is not None:
        ob.data.use_auto_smooth = True
        ob.data.auto_smooth_angle = math.radians(auto_angle)


def bind_rigid(ob, arm, bone):
    """Whole object follows one bone (vertex group weight 1) through an Armature modifier."""
    for g in list(ob.vertex_groups):
        ob.vertex_groups.remove(g)
    vg = ob.vertex_groups.new(name=bone)
    vg.add(range(len(ob.data.vertices)), 1.0, 'REPLACE')
    _armature_mod(ob, arm)


def bind_weights(ob, arm, weights):
    """weights: {bone: [(vertex index, weight), ...]}"""
    for g in list(ob.vertex_groups):
        ob.vertex_groups.remove(g)
    for bone, pairs in weights.items():
        vg = ob.vertex_groups.new(name=bone)
        for i, w in pairs:
            if w > 0:
                vg.add([i], w, 'REPLACE')
    _armature_mod(ob, arm)


def _armature_mod(ob, arm):
    ob.parent = arm
    ob.matrix_parent_inverse = arm.matrix_world.inverted()
    if not any(m.type == 'ARMATURE' for m in ob.modifiers):
        m = ob.modifiers.new('Armature', 'ARMATURE')        # NOT the mmd override name: see finish.py
        m.object = arm


def bone_head(arm, name):
    return arm.matrix_world @ arm.data.bones[name].head_local


def bone_tail(arm, name):
    return arm.matrix_world @ arm.data.bones[name].tail_local


# ---------------------------------------------------------------- renders
def setup_render(res=(1200, 1500), samples=64, bg=(0.05, 0.05, 0.06), engine='BLENDER_EEVEE', ambient=0.32):
    sc = bpy.context.scene
    sc.render.engine = engine
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.render.film_transparent = False
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'
    if engine == 'BLENDER_EEVEE':
        sc.eevee.taa_render_samples = samples
        sc.eevee.use_gtao = True
        sc.eevee.gtao_distance = 1.0
        sc.eevee.use_ssr = True
        sc.eevee.use_ssr_refraction = True
        sc.eevee.use_soft_shadows = True
        sc.eevee.shadow_cube_size = '2048'
        sc.eevee.shadow_cascade_size = '2048'
        sc.eevee.use_bloom = True
        sc.eevee.bloom_intensity = 0.03
        sc.eevee.bloom_threshold = 1.2
    world = sc.world or bpy.data.worlds.new('World')
    sc.world = world
    world.use_nodes = True
    nt = world.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputWorld')
    seen = nt.nodes.new('ShaderNodeBackground')          # what the camera sees
    seen.inputs[0].default_value = (*bg, 1)
    amb = nt.nodes.new('ShaderNodeBackground')           # what lights the model: soft grey from everywhere
    amb.inputs[0].default_value = (ambient, ambient, ambient * 1.04, 1)
    lp = nt.nodes.new('ShaderNodeLightPath')
    mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(lp.outputs['Is Camera Ray'], mix.inputs['Fac'])
    nt.links.new(amb.outputs[0], mix.inputs[1])
    nt.links.new(seen.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs['Surface'])


def add_lights(centre=(0, 0, 14), energy=1.0):
    """Key from the front-left above, fill from the right, rim from behind (sun lamps)."""
    out = []
    for name, rot, e, col in (
            ('key', (math.radians(55), 0, math.radians(-35)), 2.6, (1.0, 0.97, 0.93)),
            ('fill', (math.radians(70), 0, math.radians(60)), 1.0, (0.85, 0.9, 1.0)),
            ('rim', (math.radians(60), 0, math.radians(180)), 2.0, (1.0, 0.9, 0.85)),
            ('low', (math.radians(110), 0, math.radians(10)), 0.4, (1.0, 1.0, 1.0))):
        d = bpy.data.lights.new(name, 'SUN')
        d.energy = e * energy
        d.color = col
        d.angle = math.radians(25)
        o = bpy.data.objects.new(name, d)
        o.rotation_euler = rot
        bpy.context.scene.collection.objects.link(o)
        out.append(o)
    return out


def camera(name='cam'):
    cam = bpy.data.objects.get(name)
    if cam is None:
        cam = bpy.data.objects.new(name, bpy.data.cameras.new(name))
        bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    return cam


def shot(path, target, azim=0.0, elev=0.0, dist=30.0, ortho=None, lens=85.0, res=None):
    """Render looking at `target`.  azim 0 = from the front (-Y), 90 = from her left (+X), 180 = from behind."""
    cam = camera()
    a, e = math.radians(azim), math.radians(elev)
    t = Vector(target)
    pos = t + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * dist
    cam.location = pos
    cam.rotation_euler = (t - pos).to_track_quat('-Z', 'Y').to_euler()
    if ortho:
        cam.data.type = 'ORTHO'
        cam.data.ortho_scale = ortho
    else:
        cam.data.type = 'PERSP'
        cam.data.lens = lens
    cam.data.clip_start = 0.1
    cam.data.clip_end = 500
    sc = bpy.context.scene
    if res:
        sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.filepath = os.path.abspath(path)
    bpy.ops.render.render(write_still=True)
    return path
