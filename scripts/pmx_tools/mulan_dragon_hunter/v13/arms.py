"""v13 arms after the statue: tiers of pointed purple scales over the shoulder with a cluster of big amber crystals,
purple sleeve on the upper arm, scales flaring at the elbow, purple bracer with long spikes and an amber fin,
purple glove with a plate on the back of the hand, small crystals on the knuckles and yellow claws.

Arm cylinders (left arm, axis toward the hand): theta 0 = outer / upper side, +90 = front of the body,
-90 = back, 180 = armpit side.
"""
from mathutils import Vector

import armor as A
import shapes as G

ARM = ('腕', 'ひじ', '手', '指', 'Fore', 'ArmTwist', 'elbow', 'Strand022', 'Strand040', 'Strand079', 'Strand080', '肩')
FINGERS = ('親指２.L', '人指３.L', '中指３.L', '薬指３.L', '小指３.L')
KNUCKLES = ('人指１.L', '中指１.L', '薬指１.L', '小指１.L')


def frames(body):
    sh, el, wr = body.bone('腕.L'), body.bone('ひじ.L'), body.bone('手首.L')
    keep = lambda bone, loc: loc.x > 0.9 and any(k in bone for k in ARM)          # noqa: E731
    up = Vector((0.6, 0.0, 0.8))
    upper = body.cylinder(sh, el - sh, up, -0.7, (el - sh).length + 0.3, far=1.6, keep=keep, n_h=40, n_theta=96)
    fore = body.cylinder(el, wr - el, up, -0.3, (wr - el).length + 0.25, far=1.3, keep=keep, n_h=40, n_theta=96)
    return upper, fore


def pauldron(upper):
    """-> [(mesh, root point)]: three tiers of scales pointing down the arm, the upper ones flare more."""
    out = []
    tiers = ((-0.42, (-84, -42, 0, 42, 84), 1.10, 0.80, 30, 0.10),
             (0.22, (-104, -62, -21, 21, 62, 104), 1.10, 0.72, 23, 0.08),
             (0.86, (-84, -42, 0, 42, 84), 1.05, 0.66, 17, 0.06))
    for h, thetas, ln, wd, tilt, off in tiers:
        for th in thetas:
            m, p = A.leaf_on(upper, th, h, ln, wd, tilt=tilt, off=off, thick=0.07, ridge=0.10, cup=0.12, nu=8, nv=12,
                             profile=[(0.0, 0.7), (0.25, 1.0), (0.6, 0.78), (1.0, 0.0)])
            out.append((m, p))
    return out


def shoulder_crystals(upper):
    """-> [(mesh, base point)]: one tall crystal on the outer shoulder, shorter ones round it, one toward the neck."""
    spec = (  # theta, h, direction (world, left side), length, radius, seed
        (0, -0.10, (0.40, 0.0, 0.92), 1.85, 0.36, 11),
        (52, 0.10, (0.36, -0.50, 0.79), 0.92, 0.21, 12),
        (-50, 0.06, (0.44, 0.50, 0.74), 0.84, 0.20, 13),
        (8, -0.80, (0.08, -0.06, 0.99), 0.80, 0.18, 15),
    )
    out = []
    for th, h, d, ln, rad, seed in spec:
        p = upper.point(th, h, 0.06)
        out.append((A.crystal_at(p, d, ln, rad, seed=seed), p))
    return out


def sleeve(upper):
    bands = lambda th, v: 0.028 * max(0.0, 1.0 - abs(v - 0.12) / 0.07) + 0.028 * max(0.0, 1.0 - abs(v - 0.88) / 0.07)   # noqa: E731
    return A.wrap(upper, -180, 180, 0.42, 2.46, off=0.045, thick=0.05, cols=56, rows=16, bevel=6.0, off_fn=bands, closed=True,
                  uv_scale=(1.0, 4.0))


def sleeve_scales(upper, fore):
    """Small overlapping scales on the sleeve and near the wrist: the statue's armour is layered, not smooth."""
    out = []
    for h, phase in ((1.30, 0.0), (1.82, 0.5)):
        for k in range(7):
            th = -150 + 300 * (k + phase) / 7
            m, p = A.leaf_on(upper, th, h, 0.72, 0.52, tilt=11, off=0.07, thick=0.05, ridge=0.07, cup=0.10, nu=6, nv=8)
            out.append((m, p))
    for k in range(6):
        th = -150 + 300 * (k + 0.5) / 6
        m, p = A.leaf_on(fore, th, 1.78, 0.62, 0.46, tilt=10, off=0.08, thick=0.05, ridge=0.07, cup=0.10, nu=6, nv=8)
        out.append((m, p))
    return out


def elbow(upper, fore):
    out = []
    for th, ln in ((-34, 0.80), (0, 0.95), (34, 0.80)):
        m, p = A.leaf_on(upper, th, 2.58, ln, 0.52, tilt=32, off=0.09, up=True, thick=0.06, ridge=0.09, cup=0.10)
        out.append((m, p))
    m, p = A.leaf_on(fore, 0, 0.12, 0.70, 0.60, tilt=14, off=0.10, thick=0.06, ridge=0.08, cup=0.14)
    out.append((m, p))
    return out


def bracer(fore):
    ridge = lambda th, v: 0.04 * max(0.0, 1.0 - abs(th) / 30.0)          # noqa: E731
    top = lambda th: 0.34 - 0.16 * max(0.0, 1.0 - abs(th) / 60.0)        # noqa: E731
    return A.wrap(fore, -180, 180, top, 2.30, off=0.05, thick=0.06, cols=56, rows=14, bevel=6.0, off_fn=ridge, closed=True,
                  uv_scale=(1.0, 4.0))


def forearm_spikes(fore):
    """Long purple spikes along the outer forearm pointing back toward the elbow (statue)."""
    out = []
    for th, h, ln in ((-28, 1.70, 1.15), (0, 1.95, 1.45), (28, 1.70, 1.15), (0, 1.05, 0.9)):
        m, p = A.leaf_on(fore, th, h, ln, 0.36, tilt=20, off=0.09, up=True, thick=0.05, ridge=0.08,
                         profile=[(0.0, 0.8), (0.2, 1.0), (0.6, 0.6), (1.0, 0.0)])
        out.append((m, p))
    return out


def forearm_crystals(fore):
    """Amber fin on the outer forearm rising toward the elbow (design sheet) + two small ones at the wrist."""
    out = []
    a = fore.a
    n = fore.direction(0)
    p = fore.point(0, 1.25, 0.08)
    out.append((A.crystal_at(p, (-a * 0.78 + n * 0.62), 1.45, 0.21, seed=21, squash=0.55), p))
    for th, seed in ((-24, 22), (24, 23)):
        p = fore.point(th, 2.42, 0.06)
        out.append((A.crystal_at(p, (-a * 0.6 + fore.direction(th) * 0.8), 0.55, 0.11, seed=seed), p))
    return out


def glove(body, fore):
    cut = fore.o + fore.a * 2.18

    def wrist(p):
        a = Vector((fore.a.x if p.x > 0 else -fore.a.x, fore.a.y, fore.a.z))
        c = Vector((cut.x if p.x > 0 else -cut.x, cut.y, cut.z))
        return -(p - c).dot(a)

    return A.skin_shell(body, lambda co, w, i: abs(co.x) > 5.4, 0.022, cuts=[wrist])


def hand(body):
    """-> purple [(mesh, bone)], crystal [(mesh, bone)]: back plate, knuckle crystals, finger claws."""
    wr = body.bone('手首.L')
    mid = body.bone('中指１.L')
    f = (mid - wr).normalized()
    side = (body.bone('小指１.L') - body.bone('人指１.L')).normalized()
    n = f.cross(side).normalized()
    if n.z < 0:
        n = -n
    purple, cry = [], []
    plate = G.leaf(0.95, 0.62, thick=0.05, ridge=0.07, cup=0.10, nu=6, nv=10, profile=[(0, 0.8), (0.3, 1.0), (0.7, 0.7), (1.0, 0.0)])
    purple.append((A.place(plate, wr + n * 0.17 - f * 0.12, f + n * 0.10, n), '手首.L'))
    for k, b in enumerate(KNUCKLES):
        p = body.bone(b) + n * 0.10
        cry.append((A.crystal_at(p, (n * 0.8 + f * 0.6), 0.34, 0.075, seed=30 + k, sides=5), '手首.L'))
    for k, b in enumerate(FINGERS):
        h, t = body.bone(b), body.bone(b, tail=True)
        d = (t - h).normalized()
        base = h.lerp(t, 0.45)
        claw = G.Mesh()
        tip = t + d * 0.30
        e1 = d.cross(Vector((0, 1, 0)))
        if e1.length < 1e-3:
            e1 = d.cross(Vector((1, 0, 0)))
        e1.normalize()
        e2 = d.cross(e1).normalized()
        ring = [base + (e1 * c + e2 * s) * 0.085 for c, s in ((1, 0), (0, 1), (-1, 0), (0, -1))]
        ti = claw.vert(tip, (0.5, 1.0))
        bi = claw.vert(base - d * 0.02, (0.5, 0.0))
        idx = [claw.vert(p, (q / 4, 0.3)) for q, p in enumerate(ring)]
        for q in range(4):
            i0, i1 = idx[q], idx[(q + 1) % 4]
            claw.face(ti, i0, i1)
            claw.face(bi, i1, i0)
        cry.append((claw, b))
    return purple, cry


def build(body, torso):
    upper, fore = frames(body)
    purple = A.Part('v13_arm_purple', 'purple', 38)
    cr = A.Part('v13_arm_crystal', 'crystal', 5)
    for m, p in pauldron(upper):
        purple.add_lr(m, ('point', p))
    for m, p in shoulder_crystals(upper):
        cr.add_lr(m, ('point', p))
    purple.add_lr(sleeve(upper), ('skin', None))
    for m, p in sleeve_scales(upper, fore):
        purple.add_lr(m, ('point', p))
    for m, p in elbow(upper, fore):
        purple.add_lr(m, ('point', p))
    purple.add_lr(bracer(fore), ('skin', None))
    for m, p in forearm_spikes(fore):
        purple.add_lr(m, ('point', p))
    for m, p in forearm_crystals(fore):
        cr.add_lr(m, ('point', p))
    gl = A.Part('v13_arm_glove', 'glove', 60).add(glove(body, fore), ('given', None))
    hp, hc = hand(body)
    for m, b in hp:
        purple.add_lr(m, ('bone', b))
    for m, b in hc:
        cr.add_lr(m, ('bone', b))
    return [gl, purple, cr]
