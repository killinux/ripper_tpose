"""初代 (first-generation poster, 2016) torso on the v13 kit.

What the 初代 poster / the 2016 skin card / the 三代 poster (same chest pieces, before the sheer cloth hid them)
show: no top at all - bare shoulders, upper chest, cleavage and back; dark cups that grip only the OUTER half of
each breast like claws (the nipple covered, the middle open from the collar down to the stomach) with purple claw
bands over them whose tips reach toward the cleavage; black under-bust plates only under the cups; a thin black
band round the back.  Kept from v13: the ringed collar, the yoke, the collar wings, the amber brooch and the neck
crystals.

Breast sphere (torso.breast_surface): centre (0.95, -1.02, 16.30), theta 0 = front, + toward her outer side,
- toward the cleavage.  The base body's nipple sits up and out from the breast's most forward point: at
(1.16, -1.70, 16.46) = breast theta +17, phi +13 (measured: probe_nipple, marker render), areola radius ~0.17.
Torso cylinder: theta 0 = front, 90 = her left.
"""
import math

from mathutils import Vector

import armor as A
import shapes as G
import torso as T

BREAST_C = Vector((0.95, -1.02, 16.30))
NIPPLE = Vector((1.16, -1.70, 16.46))      # left side; the cup is laid over it as a smooth cap
DEG = 0.0128                               # breast-sphere degrees -> model units (r ~0.73), so every cut is in units

# claw bands: (start theta, phi) on the outer side -> (end theta, phi) at a tip of the cup's inner edge
CLAWS = [
    ((26, 62), (-4, 42)), ((56, 52), (-10, 26)), ((82, 32), (-13, 10)), ((94, 8), (-13, -8)), ((88, -20), (-9, -26)),
]


def b_angles(p):
    """Breast-sphere angles of a point folded onto her left side."""
    v = Vector((abs(p.x), p.y, p.z)) - BREAST_C
    d = v.normalized()
    return math.degrees(math.atan2(d.x, -d.y)), math.degrees(math.asin(max(-1.0, min(1.0, d.z)))), v.length


def t_theta(p):
    """Torso-cylinder theta folded onto her left side (0 front .. 180 back)."""
    return math.degrees(math.atan2(abs(p.x), -(p.y - 0.2)))


def inner_edge(phi):
    """Theta of the cup's inner edge: past the nipple toward the cleavage, with a claw tip at each claw's end."""
    th = G.interp([(-70, 8), (-50, 2), (-30, -2), (-10, -4), (10, -4), (30, 0), (48, 8), (62, 16)], phi)
    for (_s, (te, pe)) in CLAWS:
        k = max(0.0, 1.0 - abs(phi - pe) / 7.0)
        th = min(th, G.lerp(th, te + 3.0, k ** 1.3))
    return th


def top_edge(theta):
    """Phi of the cup's upper edge by breast theta (the inner corner low, the outer side up toward the armpit)."""
    return G.interp([(-30, 40), (-10, 46), (10, 53), (40, 57), (70, 55), (100, 48), (130, 42)], theta)


def side_top(theta_t):
    """Highest z of the cup round the side of the ribcage: below the armpit, falls to the back band's top edge."""
    return G.interp([(0, 17.6), (66, 17.6), (84, 16.95), (100, 16.62), (118, 16.24), (180, 16.24)], theta_t)


def cap_over(m, centre, r_in=0.17, r_out=0.32):
    """Lay the cup over the nipple as a smooth spherical cap (both sides, x folded): a sphere is fitted to the cup
    in the ring r_in..r_out round the nipple and the vertices inside move onto it, blending out toward r_out.
    Works on positions only - the base mesh's nipple is its own UV island, so neighbour smoothing can't reach it."""
    import numpy as np
    pts, idx = [], []
    for i, p in enumerate(m.v):
        d = (Vector((abs(p.x), p.y, p.z)) - centre).length
        if d < r_out:
            idx.append((i, d))
        if r_in < d < r_out:
            pts.append((abs(p.x), p.y, p.z))
    if len(pts) < 10:
        return m
    q = np.array(pts)
    a = np.c_[2 * q, np.ones(len(q))]
    sol = np.linalg.lstsq(a, (q ** 2).sum(1), rcond=None)[0]
    c = Vector(sol[:3])
    r = math.sqrt(sol[3] + c.length_squared)
    for i, d in idx:
        p = m.v[i]
        s_ = 1.0 if p.x >= 0 else -1.0
        f = Vector((abs(p.x), p.y, p.z))
        target = c + (f - c).normalized() * r
        k = G.smooth((r_out - d) / (r_out - r_in))
        g = f.lerp(target, k)
        m.v[i] = Vector((g.x * s_, g.y, g.z))
    return m


def arm_distance(p, body_arm=((1.70, 0.47, 17.64), (3.84, 0.38, 16.03))):
    """Distance of a point (x folded) from the left upper-arm bone (shoulder joint -> elbow)."""
    a, b = Vector(body_arm[0]), Vector(body_arm[1])
    f = Vector((abs(p.x), p.y, p.z))
    ab = b - a
    t = max(0.0, min(1.0, (f - a).dot(ab) / ab.length_squared))
    return (f - (a + ab * t)).length


def cups(body):
    def keep(co, w, i):
        if not (15.45 < co.z < 17.5 and abs(co.x) < 2.0 and co.y < 0.75):
            return False
        return sum(v for b, v in w.items() if any(k in b for k in ('腕', 'ArmTwist', 'ひじ'))) < 0.9

    def f_inner(p):
        th, ph, _r = b_angles(p)
        return (inner_edge(ph) - th) * DEG

    def f_top(p):
        th, ph, _r = b_angles(p)
        return max((ph - top_edge(th)) * DEG, p.z - side_top(t_theta(p)))

    cuts = [f_inner, f_top, lambda p: 15.70 - p.z, lambda p: (t_theta(p) - 121.0) * 0.03, lambda p: 0.78 - arm_distance(p)]
    return cap_over(A.skin_shell(body, keep, 0.034, cuts=cuts), NIPPLE + Vector((0, -0.03, 0)), r_in=0.21, r_out=0.36)


def claws(sph):
    """The v13 claw bands, ending at the cup's inner edge (tips just past it) instead of across the cleavage."""
    out = []
    for (t0, p0), (t1, p1) in CLAWS:
        d0, d1 = sph.direction(t0, p0), sph.direction(t1, p1)
        pts = []
        for q in range(13):
            d = d0.slerp(d1, q / 12)
            th, ph, _ = sph.angles(sph.c + d)
            pts.append(sph.c + d * (sph.r(th, ph) + 0.075))
        path = G.curve(pts, 30)
        radial = [(p - sph.c).normalized() for p in path]

        def w(t):
            if t < 0.12:
                return 0.55 + 0.45 * G.smooth(t / 0.12)
            return max(1.0 - ((t - 0.12) / 0.88) ** 1.7, 0.03)

        def sec(t):
            kk = w(t)
            return G.lens(8, 0.27 * kk, 0.075 * (0.4 + 0.6 * kk), 0.02, power=0.9)

        out.append(G.sweep(path, sec, cap_start=True, tip=True, frame_fn=lambda i, T_, radial=radial: radial[i].cross(T_)))
    return G.merge(out)


def underbust(torso):
    """Black plate under the cups only (the middle stays open), thorns pointing down."""
    low = [(27, 15.80), (33, 15.30), (40, 15.66), (52, 15.04), (64, 15.48), (76, 15.60), (88, 15.20),
           (100, 15.62), (118, 15.96)]
    high = [(27, 16.04), (60, 16.04), (90, 16.12), (118, 16.26)]
    return A.wrap(torso, 27, 118, low, high, off=0.05, thick=0.065, cols=92, rows=6, bevel=3.0)


def build(body, torso):
    cup = A.Part('v13_torso_cups', 'cup', 60).add(cups(body), ('given', None))
    sph = T.breast_surface(body)
    purple = A.Part('v13_torso_claws', 'purple', 45).add_lr(claws(sph), ('skin', None))
    iron = A.Part('v13_torso_iron', 'iron', 38)
    iron.add_lr(underbust(torso), ('skin', None))
    iron.add(T.back_band(torso), ('skin', None))
    neck = T.neck_surface(body)
    iron.add(T.collar(neck), ('skin', None))
    iron.add(T.yoke(torso), ('skin', None))
    for m, p0 in T.collar_wings(torso):
        iron.add_lr(m, ('point', p0))
    cr = A.Part('v13_torso_crystal', 'crystal', 5)
    bm, bp = T.brooch(torso)
    cr.add(bm, ('point', bp))
    for m, p in T.neck_crystals(torso):
        cr.add_lr(m, ('point', p))
    return [cup, purple, iron, cr]
