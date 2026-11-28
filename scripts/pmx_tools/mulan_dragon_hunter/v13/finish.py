"""v13 finishing: physics of the removed hair out, the new ponytail rigged (4 dynamic bones hanging from the head),
a material morph that hides the greatsword, display frames, model name, PMX export through mmd_tools.

mmd_tools facts this relies on (1.0.2, Blender 3.6):
- the exporter sorts mesh OBJECTS by name and writes their materials in that order -> the base body is renamed
  'zz_...' so its alpha materials (lashes, brows, eye overlay) are written last;
- the bone order is taken from the first mesh that has a modifier named 'mmd_bone_order_override' -> only the
  base mesh may carry that name (new parts use 'Armature');
- a rigid body's capsule runs along its local Z; rigid / joint objects use YXZ eulers.
"""
import math
import os

import bpy
from mathutils import Vector

import head as H

OLD_HAIR = ('Braid00', 'Braid01', 'Braid02', 'Braid03', 'hair_FL_01', 'hair_FL_02', 'hair_FR1_01', 'hair_FR1_02',
            'hair_FR2_01', 'hair_FR2_02', 'hair_BC', 'hair_BL', 'hair_BR', 'chain01', 'chain02', 'chain03', 'chain04',
            'Point007_L', 'Point007_R')
TAIL_T = (0.36, 0.52, 0.68, 0.84, 1.0)            # the four dynamic bones along the spine (fractions of its length)
TAIL_NAMES = ('ポニテ1', 'ポニテ2', 'ポニテ3', 'ポニテ4')


def model(root):
    from mmd_tools.core.model import Model
    return Model(root)


def drop_old_hair_physics(root):
    """Remove the rigid bodies / joints of the base model's own hair; returns (a hair body as template data, a joint's)."""
    rig = model(root)
    gone, tmpl_rb, tmpl_j = set(), None, None
    for ob in list(rig.rigidBodies()):
        if ob.mmd_rigid.bone in OLD_HAIR:
            if tmpl_rb is None:
                rb = ob.rigid_body
                tmpl_rb = dict(group=ob.mmd_rigid.collision_group_number, mask=list(ob.mmd_rigid.collision_group_mask),
                               friction=rb.friction, lin=rb.linear_damping, ang=rb.angular_damping, bounce=rb.restitution)
            gone.add(ob)
    for ob in list(rig.joints()):
        c = ob.rigid_body_constraint
        if c and (c.object1 in gone or c.object2 in gone):
            if tmpl_j is None:
                tmpl_j = dict(spring_ang=(ob.mmd_joint.spring_angular[:]), spring_lin=(ob.mmd_joint.spring_linear[:]),
                              amin=(c.limit_ang_x_lower, c.limit_ang_y_lower, c.limit_ang_z_lower),
                              amax=(c.limit_ang_x_upper, c.limit_ang_y_upper, c.limit_ang_z_upper))
            bpy.data.objects.remove(ob, do_unlink=True)
    for ob in gone:
        bpy.data.objects.remove(ob, do_unlink=True)
    print('old hair physics removed: %d bodies; template %s | %s' % (len(gone), tmpl_rb, tmpl_j), flush=True)
    return tmpl_rb, tmpl_j


def rig_ponytail(root, arm, tail_ob, tmpl_rb, tmpl_j):
    """Bones + weights + rigid bodies + joints for the hanging part of the ponytail."""
    spine = H.ponytail_spine(120)
    n = len(spine)
    seg = [spine[min(int(round(t * (n - 1))), n - 1)] for t in TAIL_T]
    inv = arm.matrix_world.inverted()
    bpy.context.view_layer.objects.active = arm
    arm.hide_set(False)
    bpy.ops.object.mode_set(mode='EDIT')
    eb = arm.data.edit_bones
    parent = eb['頭']
    for k, name in enumerate(TAIL_NAMES):
        b = eb.new(name)
        b.head = inv @ seg[k]
        b.tail = inv @ seg[k + 1]
        b.parent = parent
        b.use_connect = False
        parent = b
    bpy.ops.object.mode_set(mode='OBJECT')
    for k, name in enumerate(TAIL_NAMES):
        pb = arm.pose.bones[name]
        pb.mmd_bone.name_j = name
        pb.mmd_bone.name_e = 'ponytail%d' % (k + 1)
        pb.lock_location = (True, True, True)
        pb.mmd_bone.is_controllable = True
        pb.mmd_bone.is_visible = True
        if k + 1 < len(TAIL_NAMES):
            pass
    # weights: by the nearest point of the spine; blended across each joint
    for g in list(tail_ob.vertex_groups):
        tail_ob.vertex_groups.remove(g)
    groups = {nm: tail_ob.vertex_groups.new(name=nm) for nm in ('頭',) + TAIL_NAMES}
    bounds = (0.0,) + TAIL_T                           # region k (0 = 頭, 1..4 = tail bones) spans bounds[k]..bounds[k+1]
    blend = 0.035
    mw = tail_ob.matrix_world
    for v in tail_ob.data.vertices:
        p = mw @ v.co
        j = min(range(n), key=lambda q: (spine[q] - p).length_squared)
        t = j / (n - 1)
        k = 0
        while k < len(TAIL_NAMES) and t >= bounds[k + 1]:
            k += 1
        names = ('頭',) + TAIL_NAMES
        w = {names[k]: 1.0}
        if k > 0 and t - bounds[k] < blend:            # just below a joint: share with the bone above
            a = 0.5 + 0.5 * (t - bounds[k]) / blend
            w = {names[k]: a, names[k - 1]: 1 - a}
        elif k < len(TAIL_NAMES) and bounds[k + 1] - t < blend:
            a = 0.5 + 0.5 * (bounds[k + 1] - t) / blend
            w = {names[k]: a, names[k + 1]: 1 - a}
        for nm, val in w.items():
            groups[nm].add([v.index], val, 'REPLACE')
    # physics
    rig = model(root)
    head_rb = next(o for o in rig.rigidBodies() if o.mmd_rigid.bone == '頭')
    t = tmpl_rb or dict(group=9, mask=[False] * 16, friction=0.5, lin=0.6, ang=0.9, bounce=0.0)
    radii = (0.74, 0.70, 0.52, 0.30)
    masses = (1.0, 0.8, 0.6, 0.4)
    prev = head_rb
    for k, name in enumerate(TAIL_NAMES):
        a, b = seg[k], seg[k + 1]
        d = (b - a)
        rot = d.normalized().to_track_quat('Z', 'Y').to_euler('YXZ')
        body = rig.createRigidBody(name=name, name_e='ponytail%d' % (k + 1), shape_type=2, location=(a + b) * 0.5, rotation=rot,
                                   size=Vector((radii[k], max(d.length - radii[k] * 1.2, 0.2), 0.0)), dynamics_type=1,
                                   collision_group_number=t['group'], collision_group_mask=t['mask'], bone=name,
                                   friction=t['friction'], mass=masses[k], angular_damping=max(t['ang'], 0.9),
                                   linear_damping=max(t['lin'], 0.6), bounce=t['bounce'])
        lim = math.radians((14, 20, 26, 30)[k])
        twist = math.radians(8)
        rig.createJoint(name=name, name_e='ponytail%d' % (k + 1), location=a, rotation=rot, rigid_a=prev, rigid_b=body,
                        maximum_location=Vector((0, 0, 0)), minimum_location=Vector((0, 0, 0)),
                        maximum_rotation=Vector((lim, lim, twist)), minimum_rotation=Vector((-lim, -lim, -twist)),
                        spring_angular=Vector(((90, 60, 40, 30)[k],) * 3), spring_linear=Vector((0, 0, 0)))
        prev = body
    print('ponytail rigged: %d bones' % len(TAIL_NAMES), flush=True)


def add_weapon_bone(arm, name, name_e, head, tail, parent):
    """A movable + rotatable bone for a weapon (e.g. the greatsword: rest = on the back, a motion keys it into the hand).
    head / tail in world space.  Call before the parts are bound to it."""
    inv = arm.matrix_world.inverted()
    bpy.context.view_layer.objects.active = arm
    arm.hide_set(False)
    bpy.ops.object.mode_set(mode='EDIT')
    b = arm.data.edit_bones.new(name)
    b.head = inv @ Vector(head)
    b.tail = inv @ Vector(tail)
    b.parent = arm.data.edit_bones[parent]
    b.use_connect = False
    bpy.ops.object.mode_set(mode='OBJECT')
    pb = arm.pose.bones[name]
    pb.mmd_bone.name_j = name
    pb.mmd_bone.name_e = name_e
    pb.lock_location = (False, False, False)          # translatable in MMD
    pb.mmd_bone.is_controllable = True
    pb.mmd_bone.is_visible = True
    print('weapon bone %s under %s' % (name, parent), flush=True)


def weapon_frame(root, names, frame_name='武器', frame_name_e='weapon'):
    mr = root.mmd_root
    frame = next((f for f in mr.display_item_frames if f.name == frame_name), None)   # the base model has one already
    if frame is None:
        frame = mr.display_item_frames.add()
        frame.name = frame_name
        frame.name_e = frame_name_e
    for nm in names:
        item = frame.data.add()
        item.type = 'BONE'
        item.name = nm


def violet_eyes(body_ob, tex_dir, material='eye_portable'):
    """The statue's eyes are violet, the base model's blue: turn the blue pixels of a COPY of the eye texture."""
    import numpy as np
    mat = next((m for m in body_ob.data.materials if m and m.name == material), None)
    node = mat.node_tree.nodes.get('mmd_base_tex') if mat else None
    if node is None or node.image is None:
        print('violet_eyes: no eye texture', flush=True)
        return
    src = node.image
    w, h = src.size
    px = np.empty(w * h * 4, dtype=np.float32)
    src.pixels.foreach_get(px)
    px = px.reshape(h, w, 4)
    r, g, b = px[..., 0].copy(), px[..., 1].copy(), px[..., 2].copy()
    blue = np.clip((b - np.maximum(r, g)) * 4.0, 0, 1)             # how blue a pixel is (iris), 0 on white / black / skin
    # violet keeps the blue channel, lifts red toward it and lowers green
    px[..., 0] = r + (b * 0.80 - r) * blue
    px[..., 1] = g * (1.0 - 0.45 * blue)
    img = bpy.data.images.new('v13_eye', w, h, alpha=True)
    img.pixels.foreach_set(px.ravel())
    path = os.path.join(tex_dir, 'v13_eye.png')
    img.filepath_raw = path
    img.file_format = 'PNG'
    img.save()
    img.source = 'FILE'
    img.filepath = path
    img.reload()
    node.image = img
    print('violet_eyes: %d blue pixels turned' % int((blue > 0.2).sum()), flush=True)


def display_frames(root):
    mr = root.mmd_root
    frame = mr.display_item_frames.add()
    frame.name = '髪'
    frame.name_e = 'hair'
    for nm in TAIL_NAMES:
        item = frame.data.add()
        item.type = 'BONE'
        item.name = nm


def hide_morph(root, name, materials):
    """Material morph: multiply the listed materials' alpha (and edge alpha) by 0."""
    mr = root.mmd_root
    morph = mr.material_morphs.add()
    morph.name = name
    morph.name_e = 'hide greatsword'
    morph.category = 'OTHER'
    n = 0
    for ob in bpy.data.objects:
        if ob.type != 'MESH':
            continue
        for mat in ob.data.materials:
            if mat and mat.name in materials:
                d = morph.data.add()
                d.related_mesh = ob.data.name
                d.material = mat.name
                d.offset_type = 'MULT'
                d.diffuse_color = (1, 1, 1, 0)
                d.specular_color = (1, 1, 1)
                d.shininess = 1
                d.ambient_color = (1, 1, 1)
                d.edge_color = (1, 1, 1, 0)
                d.edge_weight = 1
                d.texture_factor = (1, 1, 1, 1)
                d.sphere_texture_factor = (1, 1, 1, 1)
                d.toon_texture_factor = (1, 1, 1, 1)
                n += 1
    facial = next((f for f in mr.display_item_frames if f.name == '表情'), None)
    if facial is not None:
        item = facial.data.add()
        item.type = 'MORPH'
        item.morph_type = 'material_morphs'
        item.name = name
    print('morph %s: %d materials' % (name, n), flush=True)


def rename_prefix(old, new):
    """Give the new parts another version prefix: objects, meshes, materials (+ their PMX names) and images, whose
    files are renamed on disk too (the exporter copies them by file name).  -> number of renamed data-blocks."""
    n = 0
    for coll in (bpy.data.objects, bpy.data.meshes, bpy.data.materials):
        for d in list(coll):
            if d.name.startswith(old):
                d.name = new + d.name[len(old):]
                n += 1
    for mat in bpy.data.materials:
        mm = getattr(mat, 'mmd_material', None)
        if mm is None:
            continue
        if mm.name_j.startswith(old):
            mm.name_j = new + mm.name_j[len(old):]
        if mm.name_e.startswith(old):
            mm.name_e = new + mm.name_e[len(old):]
    for img in bpy.data.images:
        if not img.name.startswith(old):
            continue
        img.name = new + img.name[len(old):]
        n += 1
        path = bpy.path.abspath(img.filepath)
        base = os.path.basename(path)
        if base.startswith(old) and os.path.exists(path):
            dst = os.path.join(os.path.dirname(path), new + base[len(old):])
            os.replace(path, dst)
            img.filepath = dst
    return n


def export(root, arm, body_ob, path, name='花木兰_水晶猎龙者_仿制v13', name_e='Hua Mulan - Crystal Dragon Hunter (replica v13)'):
    mr = root.mmd_root
    mr.name = name
    mr.name_e = name_e
    body_ob.name = 'zz_a08_body'                       # written last: its alpha materials must follow everything opaque
    for ob in bpy.data.objects:
        ob.select_set(False)
    root.hide_set(False)
    root.select_set(True)
    bpy.context.view_layer.objects.active = root
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.mmd_tools.export_pmx(filepath=path, scale=1.0, copy_textures=True, sort_materials=False,
                                 disable_specular=False, visible_meshes_only=False, sort_vertices='NONE', log_level='WARNING')
    print('EXPORTED', path, os.path.getsize(path), flush=True)
