"""v13 torso after the statue (front: bust photos; back: full back + upper back close-up) and the design sheet:

front: black ringed collar, amber brooch on black collar wings, grey top over upper chest / shoulders with a keyhole
over the cleavage, purple claw bands gripping each breast over a dark base, black under-bust plate with thorns
pointing down, bare midriff;
back: grey upper back, amber crackle plate in a black frame between the shoulder blades (W-shaped lower edge),
thin black straps, black band with thorns at bra height, bare lower back.

Torso cylinder: axis +Z through (0, 0.2), theta 0 = front, 90 = her left, 180 = back, h = z.
"""
import math

from mathutils import Vector

import armor as A
import shapes as G
from surf import Spherical


def torso_theta(p):
    return math.degrees(math.atan2(p.x, -(p.y - 0.2)))


# ------------------------------------------------------------------ garments copied from the skin
KEYHOLE = (16.96, 0.40, 0.20)            # centre z, half height, half width of the opening over the cleavage


def keyhole(p):
    if p.y > -0.4:
        return -1.0
    cz, hz, hx = KEYHOLE
    return 1.0 - (abs(p.x) / hx + abs(p.z - cz) / hz)        # a diamond: > 0 inside


def sheer_top(body):
    sh = body.bone('腕.L')
    ax = (body.bone('ひじ.L') - sh).normalized()
    cut_l = sh + ax * 0.34

    def keep(co, w, i):
        return 15.5 < co.z < 18.5 and abs(co.x) < 2.6

    def armhole(p):                                          # across the upper arm, a little below the shoulder
        a = Vector((ax.x if p.x > 0 else -ax.x, ax.y, ax.z))
        c = Vector((cut_l.x if p.x > 0 else -cut_l.x, cut_l.y, cut_l.z))
        return (p - c).dot(a)

    return A.skin_shell(body, keep, 0.018, cuts=[armhole, lambda p: 15.74 - p.z, lambda p: p.z - 18.27, keyhole])


def bra_base(body):
    def keep(co, w, i):
        return 15.5 < co.z < 17.3 and abs(co.x) < 2.0 and co.y < -0.4

    cuts = [lambda p: 15.74 - p.z, lambda p: p.z - 17.04, lambda p: 0.09 - abs(p.x), lambda p: abs(p.x) - 1.84, lambda p: p.y + 0.66]
    return A.skin_shell(body, keep, 0.034, cuts=cuts)


def keyhole_trim(torso):
    """Thin dark rim round the keyhole."""
    cz, hz, hx = KEYHOLE
    pts = []
    for k in range(25):
        a = 2 * math.pi * k / 24
        x, z = hx * 1.04 * math.cos(a), cz + hz * 1.04 * math.sin(a)
        # diamond: |x| / hx + |z - cz| / hz = 1
        s = abs(math.cos(a)) + abs(math.sin(a))
        x, z = x / s, cz + (z - cz) / s
        p, _n = torso_point_x(torso, x, z)
        pts.append(p)
    path = G.resample(pts, 49)
    ctr = [Vector((0, 0.2, p.z)) for p in path]
    return G.sweep(path, lambda t: G.lens(6, 0.07, 0.035, 0.01), cap_start=False, tip=False,
                   frame_fn=lambda i, T: (path[i] - ctr[i]).cross(T))


def torso_point_x(torso, x, z, off=0.03):
    """Point on the front of the torso at a given x and z (solves theta)."""
    th = 0.0
    for _ in range(6):
        r = torso.r(th, z) + off
        th = math.degrees(math.asin(max(-1.0, min(1.0, x / r))))
    return torso.point(th, z, off), torso.normal(th, z)


# ------------------------------------------------------------------ breast claws
CLAWS = [  # (start theta, phi) outer / upper  ->  (end theta, phi) toward the cleavage, low
    ((16, 64), (-60, 4)), ((50, 52), (-60, -8)), ((74, 30), (-58, -19)), ((86, 5), (-53, -30)), ((82, -22), (-44, -41)),
]


def breast_surface(body):
    c = Vector((0.95, -1.02, 16.30))
    return Spherical(body.bvh, c, n_theta=120, n_phi=61, phi0=-70.0, phi1=80.0, far=1.5,
                     invalid=lambda loc, idx: loc.x < 0.04 or loc.z > 17.5 or loc.y > -0.25, passes=2)


def claws(sph):
    out = []
    for k, ((t0, p0), (t1, p1)) in enumerate(CLAWS):
        d0, d1 = sph.direction(t0, p0), sph.direction(t1, p1)
        pts = []
        for q in range(13):
            t = q / 12
            d = d0.slerp(d1, t)
            th, ph, _ = sph.angles(sph.c + d)
            pts.append(sph.c + d * (sph.r(th, ph) + 0.055))
        path = G.curve(pts, 30)
        radial = [(p - sph.c).normalized() for p in path]

        def w(t):
            if t < 0.12:
                return 0.55 + 0.45 * G.smooth(t / 0.12)
            return max(1.0 - ((t - 0.12) / 0.88) ** 1.7, 0.03)

        def sec(t):
            kk = w(t)
            return G.lens(8, 0.30 * kk, 0.075 * (0.4 + 0.6 * kk), 0.02, power=0.9)

        out.append(G.sweep(path, sec, cap_start=True, tip=True, frame_fn=lambda i, T, radial=radial: radial[i].cross(T)))
    return G.merge(out)


# ------------------------------------------------------------------ plates on the torso surface
def underbust(torso):
    low = [(6, 15.74), (14, 15.52), (22, 15.18), (30, 15.52), (40, 15.64), (52, 15.00), (64, 15.48), (76, 15.60),
           (88, 15.20), (100, 15.62), (118, 15.96)]
    high = [(6, 16.02), (60, 16.00), (90, 16.12), (118, 16.26)]
    return A.wrap(torso, 6, 118, low, high, off=0.035, thick=0.065, cols=112, rows=6, bevel=3.0)


def clasp(torso):
    p0 = torso.point(0, 16.02, 0.05)
    p1 = torso.point(0, 15.42, 0.06)
    leaf = G.leaf((p1 - p0).length, 0.34, thick=0.05, ridge=0.05, nu=6, nv=8, profile=[(0, 0.5), (0.35, 1.0), (1.0, 0.0)])
    return A.place(leaf, p0, p1 - p0, torso.normal(0, 15.7))


def back_band(torso):
    low = lambda th: G.interp([(0, 15.60), (15, 15.74), (30, 15.92), (40, 15.76), (62, 15.96)], abs(th - 180.0))   # noqa: E731
    return A.wrap(torso, 118, 242, low, 16.24, off=0.035, thick=0.06, cols=100, rows=5, bevel=3.0)


def back_plate(torso):
    """-> (iron frame mesh, amber mesh): shield between the shoulder blades, W-shaped lower edge."""
    def high(th):
        a = abs(th - 180.0)
        return 17.78 - 0.42 * max(0.0, (a - 21.0) / 19.0)

    def low(th):
        return G.interp([(0, 16.54), (17, 16.28), (30, 16.62), (40, 16.96)], abs(th - 180.0))

    amber = A.wrap(torso, 180 - 37, 180 + 37, lambda th: low(th) + 0.10, lambda th: high(th) - 0.09, off=0.09, thick=0.09,
                   cols=64, rows=10, bevel=3.0, uv_scale=(1.0, 1.0))
    amber.map_uv(lambda u, v: ((v - 0.3) / 0.4 * 0.5 + 0.25, u))            # keep the crackle away from the texture's frame
    frame = A.wrap(torso, 180 - 42, 180 + 42, low, high, off=0.04, thick=0.08, cols=64, rows=10, bevel=5.0)
    return frame, amber


def strap(torso, pts, width=0.11, thick=0.03, off=0.035):
    """Thin strap lying on the torso through (theta, z) control points."""
    path = G.curve([torso.point(th, z, off) for th, z in pts], 24)
    ctr = [Vector((0, 0.2, p.z)) for p in path]
    return G.sweep(path, lambda t: G.lens(6, width, thick, 0.01, power=1.0), cap_start=True, tip=False,
                   frame_fn=lambda i, T: (path[i] - ctr[i]).cross(T))


def straps(torso):
    out = []
    for s in (1, -1):
        out.append(strap(torso, [(180 + s * 30, 17.62), (180 + s * 44, 17.95), (180 + s * 60, 18.16)]))
        out.append(strap(torso, [(180 + s * 22, 16.46), (180 + s * 27, 16.30), (180 + s * 30, 16.16)]))
    return G.merge(out)


# ------------------------------------------------------------------ neck
def neck_surface(body):
    a, b = body.bone('首'), body.bone('頭')
    return body.cylinder(a, b - a, (0, -1, 0), -0.2, (b - a).length + 0.1, far=1.3, n_h=28, n_theta=96,
                         keep=lambda bone, loc: abs(loc.x) < 0.95)


def collar(neck):
    top = lambda th: 0.60 + 0.34 * (0.5 - 0.5 * math.cos(math.radians(th)))                 # noqa: E731  (low under the chin)
    rings = lambda th, v: 0.022 * abs(math.sin(v * 3.0 * math.pi)) ** 0.7                     # noqa: E731
    return A.wrap(neck, -180, 180, 0.0, top, off=0.03, thick=0.03, cols=64, rows=18, bevel=8.0, off_fn=rings, closed=True)


def yoke(torso):
    """Black ring where the collar meets the shoulders, pointed down toward the brooch in front."""
    low = lambda th: 17.98 - 0.30 * max(0.0, math.cos(math.radians(th))) ** 6                # noqa: E731
    return A.wrap(torso, -180, 180, low, 18.30, off=0.04, thick=0.055, cols=96, rows=5, bevel=3.0, closed=True)


def leaf_between(surf, a, b, width, off=0.05, **kw):
    """A scale from surface point a = (theta, h) to b, lying on the surface."""
    p0, p1 = surf.point(a[0], a[1], off), surf.point(b[0], b[1], off)
    n = surf.normal((a[0] + b[0]) * 0.5, (a[1] + b[1]) * 0.5)
    return A.place(G.leaf((p1 - p0).length, width, **kw), p0, p1 - p0, n), p0


def collar_wings(torso):
    """Black pointed plates spreading from the brooch along the collarbones (two per side)."""
    out = []
    for a, b, wd in (((8, 17.84), (64, 18.10), 0.40), ((10, 17.66), (50, 17.74), 0.30)):
        m, p0 = leaf_between(torso, a, b, wd, off=0.06, thick=0.05, ridge=0.06, bend=0.05, nu=6, nv=12,
                             profile=[(0, 0.6), (0.3, 1.0), (0.7, 0.6), (1.0, 0.0)])
        out.append((m, p0))
    return out


def brooch(torso):
    low, high = torso.point(0, 17.56, 0.10), torso.point(0, 18.02, 0.09)
    mid = low.lerp(high, 0.5)
    n = torso.normal(0, 17.8)
    side = Vector((1, 0, 0))
    m = G.Mesh()
    ring = [mid + side * 0.21, mid + n * 0.14, mid - side * 0.21, mid - n * 0.04]
    a = m.vert(low, (0.5, 0.0))
    b = m.vert(high, (0.5, 1.0))
    idx = [m.vert(p, (k / 4, 0.5)) for k, p in enumerate(ring)]
    for k in range(4):
        i0, i1 = idx[k], idx[(k + 1) % 4]
        m.face(a, i0, i1)
        m.face(b, i1, i0)
    return m, mid


def neck_crystals(torso):
    """Small crystals on the trapezius beside the neck, front and back (design sheet)."""
    out = []
    for th, z, ln, seed in ((66, 18.20, 0.55, 3), (148, 18.16, 0.50, 5)):
        p = torso.point(th, z, 0.02)
        n = torso.normal(th, z)
        d = (n * 0.55 + Vector((0, 0, 1)) * 0.8).normalized()
        out.append((A.crystal_at(p, d, ln, 0.13, seed=seed, sides=5), p))
    return out


def build(body, torso):
    parts = []
    sheer = A.Part('v13_torso_top', 'sheer', 60).add(sheer_top(body), ('given', None))
    base = A.Part('v13_torso_bra_base', 'leather', 60).add(bra_base(body), ('given', None))
    sph = breast_surface(body)
    purple = A.Part('v13_torso_claws', 'purple', 45).add_lr(claws(sph), ('skin', None))
    iron = A.Part('v13_torso_iron', 'iron', 38)
    iron.add_lr(underbust(torso), ('skin', None))
    iron.add(clasp(torso), ('skin', None))
    iron.add(keyhole_trim(torso), ('skin', None))
    iron.add(back_band(torso), ('skin', None))
    frame, amber = back_plate(torso)
    plate_pt = torso.point(180, 17.0, 0.0)
    iron.add(frame, ('point', plate_pt))
    iron.add(straps(torso), ('skin', None))
    neck = neck_surface(body)
    iron.add(collar(neck), ('skin', None))
    iron.add(yoke(torso), ('skin', None))
    for m, p0 in collar_wings(torso):
        iron.add_lr(m, ('point', p0))
    plate = A.Part('v13_torso_backplate', 'amber_panel', 30).add(amber, ('point', plate_pt))
    cr = A.Part('v13_torso_crystal', 'crystal', 5)
    bm, bp = brooch(torso)
    cr.add(bm, ('point', bp))
    for m, p in neck_crystals(torso):
        cr.add_lr(m, ('point', p))
    parts += [sheer, base, purple, iron, plate, cr]
    return parts
