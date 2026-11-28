"""v13 legs after the statue: glossy leather pants, bronze plates on the outer / front thigh, a yellow crystal on the
knee between bronze petals with a horn at its outer side, bronze greaves and boots.

Leg cylinders (left leg, axis pointing DOWN): theta 0 = front, -90 = outer side (+X), +90 = inner side, 180 = back.
"""
import math

from mathutils import Vector

import armor as A
import shapes as G

INSIDE = ('Vagina_inside', 'Anus_inside')


def waist_top(theta):
    """Height of the pants' top edge round the hips (theta: 0 front .. 180 back): a low V in front."""
    return G.interp([(0, 12.62), (35, 13.02), (70, 13.38), (110, 13.45), (150, 13.36), (180, 13.30)], abs(theta), True)


def torso_theta(p):
    return math.degrees(math.atan2(p.x, -(p.y - 0.2)))


def frames(body):
    hip, knee, ankle = body.bone('足.L'), body.bone('ひざ.L'), body.bone('足首.L')
    left = lambda bone, loc: loc.x > 0.03                      # noqa: E731
    thigh = body.cylinder(hip, knee - hip, (0, -1, 0), -0.4, (knee - hip).length + 0.5, far=2.2, keep=left, n_h=48)
    shin = body.cylinder(knee, ankle - knee, (0, -1, 0), -0.6, (ankle - knee).length + 0.3, far=1.7, keep=left, n_h=48)
    return thigh, shin


def pants(body):
    def keep(co, w, i):
        if abs(co.x) > 2.4 or co.z < 1.3 or co.z > 13.8:
            return False
        return not any(k in INSIDE for k in w)

    return A.skin_shell(body, keep, 0.022, cuts=[lambda p: p.z - waist_top(torso_theta(p)), lambda p: 1.5 - p.z])


def pants_hem(torso):
    """Thin dark hem along the pants' top edge in front (hides the stair-stepped edge of the skin copy)."""
    return A.wrap(torso, -78, 78, lambda th: waist_top(th) - 0.07, lambda th: waist_top(th) + 0.06, off=0.03, thick=0.035,
                  cols=60, rows=3, bevel=3.0)


def thigh_plates(thigh):
    """Three overlapping bronze plates on the outer / front thigh, mid-thigh to the knee (statue, side view)."""
    out = []
    c = -52.0                                                   # centre of the plates: outer-front
    for k, (h0, h1, off, half) in enumerate(((2.15, 3.30, 0.115, 104), (3.05, 4.15, 0.09, 100), (3.90, 4.95, 0.065, 94))):
        def low(th, h1=h1, half=half):
            return h1 + 0.28 * max(0.0, 1.0 - abs(th - c) / (half * 0.55)) ** 1.5     # pointed lower edge

        def high(th, h0=h0, half=half):
            return h0 + 0.10 * (abs(th - c) / half) ** 2

        ridge = lambda th, v: 0.03 * math.exp(-((th - c) / 16.0) ** 2)                 # noqa: E731
        out.append(A.wrap(thigh, c - half, c + half, high, low, off=off, thick=0.07, cols=56, rows=6, bevel=3.5, off_fn=ridge,
                          uv_scale=(1.0, 3.0)))
    return G.merge(out)


def knee(thigh, shin, body):
    """-> (bronze mesh, crystal mesh): kneecap crystal between petals, a horn at the outer side."""
    kn = body.bone('ひざ.L')
    front = shin.point(0, 0.0, 0.0)
    n = (front - kn)
    n.z = 0
    n.normalize()
    cz = front + n * 0.16
    crystal = G.Mesh()
    top, bot = cz + Vector((0, 0, 0.52)), cz + Vector((0, 0, -0.40))
    side = Vector((n.y, -n.x, 0))
    ring = [cz + side * 0.27, cz + n * 0.20, cz - side * 0.27, cz - n * 0.10]
    a = crystal.vert(bot, (0.5, 0.0))
    b = crystal.vert(top, (0.5, 1.0))
    idx = [crystal.vert(p, (k / 4, 0.45)) for k, p in enumerate(ring)]
    for k in range(4):
        i0, i1 = idx[k], idx[(k + 1) % 4]
        crystal.face(a, i1, i0)
        crystal.face(b, i0, i1)
    bronze = []
    # petals flanking the crystal, pointing up and out; one below pointing down over the greave
    for th, yaw in ((-38, -22), (38, 22)):
        m, _ = A.leaf_on(thigh, th, thigh.h1 - 0.42, 1.05, 0.62, tilt=20, off=0.10, up=True, yaw=yaw, thick=0.07, ridge=0.09, cup=0.10)
        bronze.append(m)
    m, _ = A.leaf_on(shin, 0, 0.25, 0.95, 0.66, tilt=12, off=0.12, thick=0.07, ridge=0.09, cup=0.12)
    bronze.append(m)
    # ring of upward petals round the back and sides above the knee (design back view: big V scales)
    for th in (-150, -95, 95, 150):
        m, _ = A.leaf_on(thigh, th, thigh.h1 - 0.50, 0.95, 0.80, tilt=16, off=0.07, up=True, thick=0.06, ridge=0.08, cup=0.16)
        bronze.append(m)
    # horn at the outer side, curving up
    base = shin.point(-92, -0.05, 0.10)
    o = (base - kn)
    o.z = 0
    o.normalize()
    pts = [base, base + o * 0.42 + Vector((0, 0, 0.10)), base + o * 0.66 + Vector((0, 0, 0.50)), base + o * 0.62 + Vector((0, 0, 0.98))]
    path = G.curve(pts, 14)
    bronze.append(G.sweep(path, lambda t: G.lens(8, 0.30 * (1 - t) + 0.03, 0.13 * (1 - t) + 0.015, power=1.0), up=o, tip=True))
    return G.merge(bronze), crystal


def greave(shin):
    """Bronze shell round the shin: pointed up over the knee in front, a ridge down the front, an ankle cuff."""
    top = lambda th: 0.62 - 0.50 * max(0.0, math.cos(math.radians(th))) ** 3 + 0.25 * max(0.0, -math.cos(math.radians(th)))  # noqa: E731
    ridge = lambda th, v: 0.045 * math.exp(-(th / 13.0) ** 2) + 0.03 * math.exp(-((abs(th) - 180) / 22.0) ** 2)             # noqa: E731
    length = shin.h1 - 0.3
    body = A.wrap(shin, -180, 180, top, length - 0.42, off=0.06, thick=0.06, cols=64, rows=14, bevel=6.0, off_fn=ridge,
                  closed=True, uv_scale=(1.0, 4.0))
    cuff = A.wrap(shin, -180, 180, length - 0.58, length - 0.02, off=0.11, thick=0.07, cols=48, rows=4, bevel=2.5, closed=True,
                  uv_scale=(1.0, 4.0))
    return G.merge([body, cuff])


def boot(body):
    """-> (skin-copy mesh for instep / heel ('given' binding), rigid toe cap mesh)."""
    def keep(co, w, i):
        return abs(co.x) > 0.2 and abs(co.x) < 2.2 and co.z < 1.95 and co.y > -0.42

    upper = A.skin_shell(body, keep, 0.065)           # both feet: the weights come with the skin
    # toe cap: hull of the toes seen from an axis running heel -> toe, closed to a point in front of them
    toe = body.bone('つま先.L')
    axis_o = Vector((toe.x - 0.02, 0.10, 0.30))
    cyl = body.cylinder(axis_o, (0, -1, 0), (0, 0, 1), 0.0, 1.30, far=1.2, keep=lambda b, loc: loc.x > 0.2 and loc.z < 1.2,
                        n_h=24, n_theta=72, passes=2)
    length = 1.66

    def outer(u, v):
        th = -122.0 + 244.0 * u
        h = length * v
        hh = min(h, 1.10)
        r = cyl.r(th, hh) + 0.12
        if h > 1.16:                                     # beyond the toes: taper to the point
            k = (h - 1.16) / (length - 1.16)
            r *= (1 - k) ** 0.7
        d = cyl.direction(th)
        p = cyl.o + cyl.a * h + d * r
        p.z = max(p.z, 0.05)
        return p

    def inner(u, v):
        p = outer(u, v)
        c = cyl.o + cyl.a * (length * v)
        return c + (p - c) * 0.80

    cap = G.shell(outer, inner, 28, 14)
    return upper, cap


def build(body, torso):
    thigh, shin = frames(body)
    p = A.Part('v13_leg_pants', 'leather', 60)
    p.add(pants(body), ('given', None))
    hem = A.Part('v13_leg_hem', 'iron', 40)
    hem.add(pants_hem(torso), ('skin', None))
    br = A.Part('v13_leg_bronze', 'bronze', 38)
    br.add_lr(thigh_plates(thigh), ('skin', None))
    kb, kc = knee(thigh, shin, body)
    kpt = body.bone('ひざ.L') + Vector((0, -0.4, 0.15))
    br.add_lr(kb, ('point', kpt))
    br.add_lr(greave(shin), ('skin', None))
    upper, cap = boot(body)
    br.add(upper, ('given', None))
    br.add_lr(cap, ('bone', '足先EX.L'))
    cr = A.Part('v13_leg_crystal', 'crystal', 5)
    cr.add_lr(kc, ('point', kpt))
    return [p, hem, br, cr]
