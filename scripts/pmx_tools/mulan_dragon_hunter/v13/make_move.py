"""Author a move of the official 水晶猎龙者 for the 初代 (v14) model: Blender action -> MMD VMD + preview video.

blender -b --python make_move.py -- <model.pmx> <out dir> [--move bloom] [--render] [--res 1280x720] [--name 绽放刀锋]

How a move is made (so the sword path - the thing that reads - is drawn directly):
  - an empty "sword" carries the greatsword's world transform (grip centre + blade / face directions) key by key;
    before the grab it rides on the back (上半身2), the bone 大剣 copies it;
  - the hands hold the grip: IK on ひじ (chain ひじ, 腕捩 locked, 腕) to a point on the grip, the hand turned by
    Copy Rotation so the grip lies across the palm (index -> pinky toward the pommel); fingers curl into a fist;
  - the body is keyed directly: センター (crouch / weight shift), 上半身 / 上半身2 / 下半身 (twist, bend), 首 / 頭,
    the feet through 足ＩＫ;
  - the constrained bones are baked to keys (visual), then mmd_tools writes the VMD (bone names = the PMX's).
Coordinates: Blender world = model space (the armature is identity), model faces -Y, her left = +X, Z up.
"""
import argparse
import math
import os
import subprocess
import sys

import bpy
from mathutils import Matrix, Quaternion, Vector

FPS = 30
PALM = 0.42           # wrist joint -> middle of the palm (手首 bone is ~0.93 long, wrist to the finger roots)


# ----------------------------------------------------------------------------- scene
def parse():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument('pmx')
    ap.add_argument('out')
    ap.add_argument('--move', default='bloom')
    ap.add_argument('--name', default='')
    ap.add_argument('--render', action='store_true')
    ap.add_argument('--res', default='1280x720')
    ap.add_argument('--still', default='', help='render only these frames (comma list) to check poses')
    ap.add_argument('--close', action='store_true', help='stills from a close camera on the hands / grip')
    ap.add_argument('--pack', action='store_true', help='pack the textures into the saved .blend')
    return ap.parse_args(argv)


def import_model(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import addon_utils
    addon_utils.enable('mmd_tools', default_set=True)
    # MMD's shared toons (toon01..10.bmp): without them every material turns magenta
    bpy.context.preferences.addons['mmd_tools'].preferences.shared_toon_folder = r'E:\tools\MikuMikuDanceE_v932x64\Data'
    bpy.ops.mmd_tools.import_model(filepath=path, scale=1.0, types={'MESH', 'ARMATURE', 'PHYSICS', 'MORPHS', 'DISPLAY'},
                                   clean_model=False, remove_doubles=False, log_level='ERROR')
    root = next(o for o in bpy.data.objects if o.mmd_type == 'ROOT')
    arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    return root, arm


def empty(name, size=0.4):
    ob = bpy.data.objects.new(name, None)
    ob.empty_display_size = size
    ob.empty_display_type = 'ARROWS'
    bpy.context.scene.collection.objects.link(ob)
    ob.rotation_mode = 'QUATERNION'
    return ob


def rest(arm, name):
    return arm.data.bones[name].matrix_local.copy()


def world_rot_to_local(arm, name, q_world):
    """A rotation given in world axes -> the bone's local rotation (exact for a bone whose parents are at rest)."""
    r = rest(arm, name).to_quaternion()
    return r.inverted() @ q_world @ r


def qz(deg):
    return Quaternion((0, 0, 1), math.radians(deg))


def qx(deg):
    return Quaternion((1, 0, 0), math.radians(deg))


def qy(deg):
    return Quaternion((0, 1, 0), math.radians(deg))


# ----------------------------------------------------------------------------- keys
_LAST_Q = {}


def continuous(key, q):
    """Keep consecutive quaternion keys on the same hemisphere (else the curve swings the long way round)."""
    prev = _LAST_Q.get(key)
    if prev is not None and prev.dot(q) < 0:
        q = -q
    _LAST_Q[key] = q.copy()
    return q


def fix_quaternion_curves(action):
    """After baking: flip any quaternion key that lies on the other hemisphere from the key before it."""
    groups = {}
    for fc in action.fcurves:
        if fc.data_path.endswith('rotation_quaternion'):
            groups.setdefault(fc.data_path, {})[fc.array_index] = fc
    n = 0
    for path, fcs in groups.items():
        if len(fcs) != 4:
            continue
        kps = [fcs[i].keyframe_points for i in range(4)]
        count = min(len(k) for k in kps)
        prev = None
        for j in range(count):
            q = Vector([kps[i][j].co[1] for i in range(4)])
            if prev is not None and prev.dot(q) < 0:
                for i in range(4):
                    kps[i][j].co[1] = -kps[i][j].co[1]
                    kps[i][j].handle_left[1] = -kps[i][j].handle_left[1]
                    kps[i][j].handle_right[1] = -kps[i][j].handle_right[1]
                q = -q
                n += 1
            prev = q
        for i in range(4):
            fcs[i].update()
    print('quaternion keys flipped for continuity:', n, flush=True)


class Keys:
    def __init__(self, arm):
        self.arm = arm
        self.pb = arm.pose.bones

    def rot(self, name, frame, q_world):
        pb = self.pb[name]
        pb.rotation_mode = 'QUATERNION'
        pb.rotation_quaternion = continuous((name, 'rot'), world_rot_to_local(self.arm, name, q_world))
        pb.keyframe_insert('rotation_quaternion', frame=frame, group=name)

    def loc(self, name, frame, offset_world):
        pb = self.pb[name]
        r = rest(self.arm, name).to_3x3()
        pb.location = r.transposed() @ Vector(offset_world)
        pb.keyframe_insert('location', frame=frame, group=name)

    def local_rot(self, name, frame, q_local):
        pb = self.pb[name]
        pb.rotation_mode = 'QUATERNION'
        pb.rotation_quaternion = q_local
        pb.keyframe_insert('rotation_quaternion', frame=frame, group=name)


def key_empty(ob, frame, matrix):
    loc, rot, _ = matrix.decompose()
    ob.location = loc
    ob.rotation_quaternion = continuous((ob.name, 'rot'), rot)
    ob.keyframe_insert('location', frame=frame)
    ob.keyframe_insert('rotation_quaternion', frame=frame)


def sword_matrix(grip, blade, face):
    """World matrix of the 大剣 bone: Y = blade direction (toward the tip), Z = the flat face, head = grip centre."""
    y = Vector(blade).normalized()
    z = Vector(face)
    z = (z - y * z.dot(y)).normalized()
    x = y.cross(z).normalized()
    m = Matrix((x, y, z)).transposed().to_4x4()
    m.translation = Vector(grip)
    return m


def hand_rotation(arm, hand, wrist_to_fingers, index_to_pinky):
    """World rotation of a 手首 bone so its fingers point along wrist_to_fingers and index -> pinky along index_to_pinky."""
    side = '.R' if hand.endswith('.R') else '.L'
    r = rest(arm, hand).to_3x3()
    b = arm.data.bones
    s_world = (b['小指１' + side].head_local - b['人指１' + side].head_local).normalized()
    y_l = Vector((0, 1, 0))
    s_l = r.transposed() @ s_world
    s_l = (s_l - y_l * s_l.dot(y_l)).normalized()
    m_local = Matrix((y_l, s_l, y_l.cross(s_l))).transposed()
    yt = Vector(wrist_to_fingers).normalized()
    st = Vector(index_to_pinky)
    st = (st - yt * st.dot(yt)).normalized()
    m_target = Matrix((yt, st, yt.cross(st))).transposed()
    return (m_target @ m_local.transposed()).to_quaternion()


def fist(keys, side, frame, amount):
    """Curl the fingers of one hand (amount 0 open .. 1 fist): every joint turns its Y toward the palm."""
    arm = keys.arm
    hand = arm.data.bones['手首' + side]
    palm = hand.matrix_local.to_3x3() @ Vector((0, 0, 1))          # the hand's local Z ...
    sign = 1.0 if palm.z < 0 else -1.0                              # ... is the palm side if it points down at rest
    for finger, angles in (('人指', (72, 85, 60)), ('中指', (75, 88, 62)), ('薬指', (78, 88, 62)), ('小指', (80, 85, 60))):
        for j, a in zip((1, 2, 3), angles):
            keys.local_rot(finger + '１２３'[j - 1] + side, frame, Quaternion((1, 0, 0), sign * math.radians(a * amount)))
    keys.local_rot('親指１' + side, frame, Quaternion((1, 0, 0), sign * math.radians(25 * amount)))
    keys.local_rot('親指２' + side, frame, Quaternion((1, 0, 0), sign * math.radians(40 * amount)))


# ----------------------------------------------------------------------------- rig for authoring
def setup_arm_ik(arm, side, target, pole, pole_angle=0.0):
    """IK on ひじ (chain ひじ, 腕捩 locked, 腕) to the hand target, the elbow toward the pole.

    The a08 rest pose has the upper arm and the forearm exactly in line: with a pole target Blender's IK then finds no
    bending plane and leaves the arm straight (it only aims it - the hands missed the grip by up to 4 units = 30 cm).
    A 15 deg pre-bend of ひじ about its local Z (the IK starts from the FK pose) fixes it; with that bend, pole angle 0
    puts the elbow toward the pole on both sides (measured: ik_test in the move notes)."""
    pb = arm.pose.bones
    for tw in ('腕捩' + side,):
        pb[tw].lock_ik_x = pb[tw].lock_ik_y = pb[tw].lock_ik_z = True
    el = pb['ひじ' + side]
    el.rotation_mode = 'QUATERNION'
    el.rotation_quaternion = Quaternion((0, 0, 1), math.radians(15))
    c = pb['ひじ' + side].constraints.new('IK')
    c.target = target
    c.pole_target = pole
    c.pole_angle = math.radians(pole_angle)
    c.chain_count = 3
    c.use_tail = True
    return c


def hand_follow(arm, side, target):
    c = arm.pose.bones['手首' + side].constraints.new('COPY_ROTATION')
    c.target = target
    c.target_space = 'WORLD'
    c.owner_space = 'WORLD'
    return c


def bake(arm, names, f0, f1):
    bpy.context.view_layer.objects.active = arm
    for ob in bpy.context.view_layer.objects:
        ob.select_set(ob == arm)
    bpy.ops.object.mode_set(mode='POSE')
    for b in arm.data.bones:
        b.select = b.name in names
    bpy.ops.nla.bake(frame_start=f0, frame_end=f1, only_selected=True, visual_keying=True, clear_constraints=True,
                     use_current_action=True, bake_types={'POSE'})
    bpy.ops.object.mode_set(mode='OBJECT')


# ----------------------------------------------------------------------------- the move: 绽放刀锋 (draw + sweep)
def move_bloom(arm, keys):
    """大招·绽放刀锋 after the official 3D showcase: from the light-sword stance she reaches over the right shoulder,
    draws the greatsword from the back, winds up to the right and sweeps it round in front of her to the left in one
    big horizontal slash (the crystal burst), then settles into the heavy-sword guard.  -> (last frame, grab frames)."""
    b = arm.data.bones
    sh_r = b['腕.R'].head_local
    sh_l = b['腕.L'].head_local

    # ---- body (world-axis rotations; + about Z = turn to her left, + about X = bend forward)
    body = [  # frame, centre offset, upper twist, upper bend, upper side, lower twist, head twist
        (0, (0, 0, -0.15), 0, 4, 0, 0, 0),
        (8, (-0.20, 0.05, -0.45), -18, 0, -6, -8, 10),
        (14, (-0.30, 0.15, -0.60), -32, -8, -10, -14, 18),
        (20, (-0.30, 0.10, -0.25), -38, -10, -6, -18, 24),       # rises as the sword comes out
        (24, (-0.40, 0.20, -0.70), -48, -2, -4, -22, 30),
        (28, (-0.60, 0.30, -1.30), -58, 10, -6, -26, 36),        # wind-up, low
        (33, (-0.10, -0.20, -1.70), -14, 20, 2, -6, 12),
        (36, (0.40, -0.50, -1.85), 28, 22, 8, 12, -10),
        (40, (0.85, -0.55, -1.80), 62, 18, 10, 28, -30),
        (46, (0.95, -0.45, -1.60), 72, 12, 8, 32, -34),
        (56, (0.45, -0.20, -1.10), 26, 8, 2, 14, -12),
        (68, (0.25, -0.05, -0.95), 16, 6, 0, 8, -6),
        (84, (0.25, -0.05, -0.95), 16, 6, 0, 8, -6),
    ]
    for f, c, tw, bend, sideb, low, head in body:
        keys.loc('センター', f, c)
        q_up = qz(tw * 0.55) @ qx(bend * 0.6) @ qy(sideb * 0.6)
        keys.rot('上半身', f, q_up)
        keys.rot('上半身2', f, qz(tw * 0.45) @ qx(bend * 0.4) @ qy(sideb * 0.4))
        keys.rot('下半身', f, qz(low))
        keys.rot('頭', f, qz(head))

    # ---- feet: offsets of 足ＩＫ from rest (world); left foot steps forward-left into the sweep, right foot back
    feet = [
        (0, (0.15, 0, 0), (-0.15, 0, 0)),
        (20, (0.15, 0.3, 0), (-0.2, 0, 0)),
        (26, (0.3, 0.1, 0.55), (-0.3, 0.2, 0)),       # left foot lifts ...
        (31, (1.5, -1.8, 0), (-0.6, 1.0, 0)),         # ... and plants far forward-left, the right slides back: a lunge
        (46, (1.5, -1.8, 0), (-0.6, 1.0, 0)),
        (60, (1.0, -1.2, 0), (-0.6, 1.0, 0)),
        (84, (1.0, -1.2, 0), (-0.6, 1.0, 0)),
    ]
    for f, l, r in feet:
        keys.loc('足ＩＫ.L', f, l)
        keys.loc('足ＩＫ.R', f, r)

    # ---- the sword: grip centre, blade direction, face direction per key (after the grab; before it rides the back)
    def az(deg, down=-0.12):
        a = math.radians(deg)
        return Vector((math.cos(a), math.sin(a), down)).normalized()

    sword = [  # frame, grip centre, blade dir, face dir
        (20, (-2.45, 0.55, 23.10), (0.25, 0.55, -0.80), (0.2, 0.9, 0.4)),
        (24, (-2.20, -0.50, 21.70), (0.20, 0.97, -0.10), (0.0, 0.1, 1.0)),
        (28, (-3.10, 0.35, 17.75), az(100, 0.05), (0, 0, 1)),     # wind-up at shoulder height: the left arm crosses the chest, not the face
        (31, (-3.05, -0.10, 17.30), az(150), (0, 0, 1)),
        (33, (-2.70, -1.70, 16.60), az(205), (0, 0, 1)),
        (35, (-0.60, -3.00, 16.20), az(258), (0, 0, 1)),
        (37, (1.70, -2.40, 16.30), az(312), (0, 0, 1)),
        (40, (2.90, -0.40, 16.60), az(368), (0, 0, 1)),
        (46, (2.80, 0.60, 16.90), az(392, -0.05), (0, 0, 1)),
        (56, (0.60, -2.20, 15.20), (0.55, -0.70, -0.45), (0.3, 0.3, 1.0)),
        (68, (-0.40, -2.10, 14.00), (0.40, -0.70, -0.60), (0.3, 0.3, 1.0)),
        (84, (-0.40, -2.10, 14.00), (0.40, -0.70, -0.60), (0.3, 0.3, 1.0)),
    ]
    grab_r, grab_l = 14, 26
    hands = {  # frame -> (right hand target, left hand target) when not on the sword
        'R': [(0, sh_r + Vector((-0.8, -0.6, -4.4))), (8, sh_r + Vector((-0.9, -0.2, 1.2)))],
        'L': [(0, sh_l + Vector((0.8, -0.6, -4.4))), (14, sh_l + Vector((1.2, -0.9, -3.6))), (22, sh_l + Vector((0.4, -1.8, -1.6)))],
    }
    return 84, grab_r, grab_l, sword, hands


MOVES = {'bloom': ('绽放刀锋', move_bloom)}


# ----------------------------------------------------------------------------- driver
def author(arm, move):
    keys = Keys(arm)
    scn = bpy.context.scene
    scn.render.fps = FPS
    last, grab_r, grab_l, sword_keys, free_hands = move(arm, keys)
    scn.frame_start, scn.frame_end = 0, last
    b = arm.data.bones

    # the sword on the back (before the grab) follows 上半身2: evaluate the keyed torso frame by frame
    sw = empty('sword', 1.0)
    rest_w = arm.matrix_world @ b['大剣'].matrix_local
    up2 = b['上半身2'].matrix_local
    offset = up2.inverted() @ rest_w
    for f in range(0, grab_r + 1):
        scn.frame_set(f)
        m = arm.matrix_world @ arm.pose.bones['上半身2'].matrix @ offset
        key_empty(sw, f, m)
    for f, grip, blade, face in sword_keys:
        key_empty(sw, f, sword_matrix(grip, blade, face))
    c = arm.pose.bones['大剣'].constraints.new('COPY_TRANSFORMS')
    c.target = sw
    c.target_space = c.owner_space = 'WORLD'

    # hand targets + poles, rotation targets
    tgt = {s: empty('hand' + s, 0.3) for s in ('R', 'L')}
    pole = {s: empty('pole' + s, 0.3) for s in ('R', 'L')}
    for s, side in (('R', '.R'), ('L', '.L')):
        setup_arm_ik(arm, side, tgt[s], pole[s])
        hand_follow(arm, side, tgt[s])

    def grip_point(f, s):
        scn.frame_set(f)
        m = sw.matrix_world
        blade = m.to_3x3() @ Vector((0, 1, 0))
        g = m.translation
        return (g + blade * 1.0) if s == 'R' else (g - blade * 0.9), blade

    def shoulder(s):
        return b['腕.R' if s == 'R' else '腕.L'].head_local

    for s in ('R', 'L'):
        side = '.' + s
        sgn = -1.0 if s == 'R' else 1.0
        grab = grab_r if s == 'R' else grab_l
        frames = sorted(set([f for f, _ in free_hands[s] if f < grab] + list(range(grab, last + 1, 2)) + [last]))
        free = dict(free_hands[s])
        for f in frames:
            if f < grab:
                p = free[f]
                rot = hand_rotation(arm, '手首' + side, (p - shoulder(s)).normalized() + Vector((0, 0, -0.3)),
                                    Vector((0, 1, 0)))
                pol = shoulder(s) + Vector((sgn * 2.5, 2.0, -2.5))
            else:
                g, blade = grip_point(f, s)
                to = g - shoulder(s)
                fwd = (to - blade * to.dot(blade))
                fwd = fwd.normalized() if fwd.length > 1e-3 else Vector((0, -1, 0))
                rot = hand_rotation(arm, '手首' + side, fwd, -blade)
                p = g - fwd * PALM                      # the IK goal is the wrist: put the PALM on the grip, not the wrist
                pol = shoulder(s) + Vector((sgn * 3.0, 0.5, -1.5)) if g.z < 19 else shoulder(s) + Vector((sgn * 2.5, -1.5, 2.0))
            tgt[s].location = p
            tgt[s].rotation_quaternion = continuous(('hand' + s, 'rot'), rot)
            tgt[s].keyframe_insert('location', frame=f)
            tgt[s].keyframe_insert('rotation_quaternion', frame=f)
            pole[s].location = pol
            pole[s].keyframe_insert('location', frame=f)
        fist(keys, side, 0, 0.15)
        fist(keys, side, grab - 3, 0.25)
        fist(keys, side, grab, 1.0)
        fist(keys, side, last, 1.0)

    if os.environ.get('MOVE_DEBUG_IK'):
        for f in range(0, last + 1, 4):
            scn.frame_set(f)
            for s in ('R', 'L'):
                w = arm.matrix_world @ arm.pose.bones['手首.' + s].head
                print('IKDBG f %3d %s target (%.2f %.2f %.2f) wrist (%.2f %.2f %.2f) miss %.2f' % (
                    f, s, *tgt[s].matrix_world.translation, *w, (w - tgt[s].matrix_world.translation).length), flush=True)
    bake(arm, ['腕.R', '腕捩.R', 'ひじ.R', '手首.R', '腕.L', '腕捩.L', 'ひじ.L', '手首.L', '大剣'], 0, last)
    fix_quaternion_curves(arm.animation_data.action)
    for ob in (sw, *tgt.values(), *pole.values()):
        bpy.data.objects.remove(ob)
    return last


def export_vmd(root, path):
    bpy.context.view_layer.objects.active = root
    for ob in bpy.context.view_layer.objects:
        ob.select_set(ob == root)
    bpy.ops.mmd_tools.export_vmd(filepath=path, scale=1.0, use_pose_mode=False, use_frame_range=False)
    print('VMD', path, os.path.getsize(path), flush=True)


def setup_view(res, last):
    scn = bpy.context.scene
    scn.render.engine = 'BLENDER_EEVEE'
    w, h = (int(v) for v in res.split('x'))
    scn.render.resolution_x, scn.render.resolution_y = w, h
    scn.render.film_transparent = False
    scn.eevee.use_soft_shadows = True
    world = bpy.data.worlds.new('w')
    world.color = (0.05, 0.05, 0.06)
    scn.world = world
    world.use_nodes = True
    world.node_tree.nodes['Background'].inputs[0].default_value = (0.06, 0.06, 0.07, 1)
    world.node_tree.nodes['Background'].inputs[1].default_value = 1.0
    for name, rot, energy in (('key', (50, 0, -35), 3.2), ('fill', (60, 0, 140), 1.3), ('rim', (20, 0, 190), 2.0)):
        ld = bpy.data.lights.new(name, 'SUN')
        ld.energy = energy
        lo = bpy.data.objects.new(name, ld)
        lo.rotation_euler = [math.radians(a) for a in rot]
        scn.collection.objects.link(lo)
    bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, 0))
    floor = bpy.context.object
    fm = bpy.data.materials.new('floor')
    fm.use_nodes = True
    fm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.07, 0.07, 0.08, 1)
    fm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.8
    floor.data.materials.append(fm)
    cam_d = bpy.data.cameras.new('cam')
    cam_d.lens = 40
    cam = bpy.data.objects.new('cam', cam_d)
    scn.collection.objects.link(cam)
    target = Vector((0.0, -1.0, 13.5))
    a, e = math.radians(-28), math.radians(6)
    cam.location = target + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * 46
    cam.rotation_euler = (target - cam.location).to_track_quat('-Z', 'Y').to_euler()
    scn.camera = cam
    scn.frame_start, scn.frame_end = 0, last


def main():
    args = parse()
    out = os.path.abspath(args.out)
    os.makedirs(out, exist_ok=True)
    title, move = MOVES[args.move]
    name = args.name or title
    root, arm = import_model(os.path.abspath(args.pmx))
    last = author(arm, move)
    export_vmd(root, os.path.join(out, name + '.vmd'))
    setup_view(args.res, last)
    if args.pack:
        bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, name + '.blend'))
    if args.close:
        cam = bpy.context.scene.camera
        target = Vector((0.4, -1.6, 16.2))
        a, e = math.radians(-20), math.radians(12)
        cam.location = target + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * 22
        cam.rotation_euler = (target - cam.location).to_track_quat('-Z', 'Y').to_euler()
    if args.still:
        bpy.context.view_layer.objects.active = root
        for f in [int(v) for v in args.still.split(',')]:
            bpy.context.scene.frame_set(f)
            bpy.context.scene.render.filepath = os.path.join(out, 'still_%03d.png' % f)
            bpy.ops.render.render(write_still=True)
    if args.render:
        bpy.context.view_layer.objects.active = root
        try:
            bpy.ops.mmd_tools.build_rig()
        except Exception as e:                    # physics is a nicety for the preview
            print('build_rig failed:', e)
        frames = os.path.join(out, 'frames')
        os.makedirs(frames, exist_ok=True)
        bpy.context.scene.render.filepath = os.path.join(frames, 'f_')
        bpy.context.scene.render.image_settings.file_format = 'PNG'
        bpy.ops.render.render(animation=True)
    print('MOVE DONE', name, last, flush=True)


main()
