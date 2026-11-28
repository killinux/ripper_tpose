"""初代 (first-generation poster, 2016) arms on the v13 kit.

Shoulders: PLATE ARMOUR.  The user on the samples (11-28): "肩上的钻石再改下，应该有盔甲覆盖到肩上的感觉", then
"肩膀改成铠甲，不用和图一样" - so not the poster's look any more: a pauldron of plates.
  - a big curved shoulder plate over the shoulder ball and the top of the shoulder, a crest line down its middle,
    a flange standing up along its upper edge (neck guard);
  - three lames below it down the upper arm, each tucked under the one above;
  - a bronze band along the lower edge of every plate (bronze like the leg armour), bronze rivets at the ends;
  - the big amber crystal set on the shoulder plate in a bronze ring, a small one in front.
Sleeve, elbow, bracer, spikes, glove and claws as v13 (the upper row of small sleeve scales would poke through
the lowest lame and is left out).

Arm cylinder (left arm, axis shoulder joint -> elbow, h along it): theta 0 = upper / outer side, +90 = front,
-90 = back, 180 = armpit side; negative h = above the joint, over the top of the shoulder.
"""
import math

from mathutils import Vector

import armor as A
import arms as R
import shapes as G

PLATE_SPAN = 124.0               # theta half width of the shoulder plate
CRYSTAL = (2.0, -0.02)           # theta, h of the big crystal's foot (outer top of the shoulder plate)
LAMES = (  # top h, bottom h (outside), theta half width, offset
    (0.42, 0.88, 116.0, 0.100),
    (0.74, 1.18, 108.0, 0.088),
    (1.04, 1.48, 100.0, 0.076),
)


def cap_frame(body):
    """The arm cylinder again, coarser and smoothed harder: plates must not copy the skin's small dents over the
    top of the shoulder (the rays there land on trapezius / acromion / arm in turn)."""
    sh, el = body.bone('腕.L'), body.bone('ひじ.L')
    keep = lambda bone, loc: loc.x > 0.9 and any(k in bone for k in R.ARM)          # noqa: E731
    return body.cylinder(sh, el - sh, Vector((0.6, 0.0, 0.8)), -0.8, 1.8, far=1.6, keep=keep, n_h=28, n_theta=60, passes=4)


def plate_top(th):
    return -0.52 + 0.46 * (abs(th) / PLATE_SPAN) ** 1.6


def plate_bottom(th):
    return 0.50 + 0.10 * math.cos(math.radians(th) * 90.0 / PLATE_SPAN)


def lame_bottom(bottom, span):
    return lambda th: bottom - 0.08 * (1.0 - math.cos(math.radians(th) * 90.0 / span))


def shoulder_plate(cap):
    def relief(th, v):
        crest = 0.05 * math.exp(-(th / 6.0) ** 2)                   # crest line down the middle
        dome = 0.025 * math.sin(math.pi * v)
        return crest + dome

    return A.wrap(cap, -PLATE_SPAN, PLATE_SPAN, plate_top, plate_bottom, off=0.12, thick=0.06, cols=90, rows=16,
                  bevel=9.0, off_fn=relief)


def lames(cap):
    out = []
    for top, bottom, span, off in LAMES:
        out.append(A.wrap(cap, -span, span, top, lame_bottom(bottom, span), off=off, thick=0.05, cols=72, rows=8,
                          bevel=9.0))
    return out


GUARD_SPAN = 64.0                # theta half width of the neck guard


def guard_mid(cap, u, v):
    """Mid-surface of the neck guard: rises from the shoulder plate's upper edge, tallest in the middle."""
    th = G.lerp(-GUARD_SPAN, GUARD_SPAN, u)
    h = plate_top(th) + 0.06
    height = 0.40 * max(0.0, math.cos(math.radians(th) * 90.0 / GUARD_SPAN)) ** 0.6
    return cap.point(th, h, 0.15) + cap.normal(th, h) * (height * v)


def neck_guard(cap):
    """Flange standing up along the shoulder plate's upper edge (a haute-piece)."""
    axis = cap.a

    def thick(u, v):
        return 0.035 * min(1.0, min(u, 1 - u) * 8.0, min(v, 1 - v) * 6.0 + 0.4)

    outer = lambda u, v: guard_mid(cap, u, v) - axis * thick(u, v)      # noqa: E731  (this order winds the faces outward)
    inner = lambda u, v: guard_mid(cap, u, v) + axis * thick(u, v)      # noqa: E731
    return G.shell(outer, inner, 48, 6)


def guard_edge(cap):
    """Bronze bead along the neck guard's top edge."""
    path = G.resample([guard_mid(cap, 0.03 + 0.94 * k / 47, 0.97) for k in range(48)], 48)
    return G.sweep(path, lambda t: G.lens(8, 0.075, 0.04), cap_start=True, tip=False, frame_fn=lambda i, T: cap.a)


def trim(cap, th0, th1, hfn, width, off, thick=0.05, cols=72):
    """Bronze band lying on a plate along its lower edge h = hfn(theta) (a rolled metal edge)."""
    return A.wrap(cap, th0, th1, lambda th: hfn(th) - width, hfn, off=off, thick=thick, cols=cols, rows=3, bevel=2.5)


def stud(centre, normal, radius=0.06, nu=10, nv=4):
    """Rivet head: a low dome on the plate."""
    n = Vector(normal).normalized()
    side = n.cross(Vector((0, 0, 1)))
    if side.length < 1e-4:
        side = n.cross(Vector((1, 0, 0)))
    side.normalize()
    fwd = n.cross(side).normalized()
    m = G.Mesh()
    top = m.vert(centre + n * radius * 0.6, (0.5, 1.0))
    rings = []
    for j in range(1, nv + 1):
        a = (math.pi / 2) * j / nv
        r, hgt = radius * math.sin(a), radius * 0.6 * math.cos(a)
        rings.append([m.vert(centre + n * hgt + (side * math.cos(2 * math.pi * k / nu) + fwd * math.sin(2 * math.pi * k / nu)) * r,
                             (k / nu, 1 - j / nv)) for k in range(nu)])
    for k in range(nu):
        m.face(top, rings[0][(k + 1) % nu], rings[0][k])
    for j in range(nv - 1):
        for k in range(nu):
            a0, a1 = rings[j][k], rings[j][(k + 1) % nu]
            b0, b1 = rings[j + 1][k], rings[j + 1][(k + 1) % nu]
            m.face(a0, a1, b1, b0)
    return m


def trims(cap):
    out = [trim(cap, -PLATE_SPAN, PLATE_SPAN, plate_bottom, 0.11, 0.16, 0.055, 90),
           A.wrap(cap, -PLATE_SPAN, PLATE_SPAN, plate_top, lambda th: plate_top(th) + 0.10, off=0.15, thick=0.05, cols=90,
                  rows=3, bevel=2.5),                                 # along the upper edge too
           guard_edge(cap)]
    for top, bottom, span, off in LAMES:
        out.append(trim(cap, -span, span, lame_bottom(bottom, span), 0.09, off + 0.035, 0.048))
    return out


def studs(cap):
    out = []
    for th in (-PLATE_SPAN + 14, PLATE_SPAN - 14):
        h = 0.5 * (plate_top(th) + plate_bottom(th))
        out.append(stud(cap.point(th, h, 0.19), cap.normal(th, h), 0.065))
    for top, bottom, span, off in LAMES:
        for th in (-span + 10, span - 10):
            h = 0.5 * (top + lame_bottom(bottom, span)(th)) + 0.04
            out.append(stud(cap.point(th, h, off + 0.06), cap.normal(th, h), 0.05))
    return out


def crystal_dir(cap):
    n = cap.normal(CRYSTAL[0], CRYSTAL[1])
    return (n * 0.60 + Vector((0.0, 0.10, 1.0)).normalized() * 0.80).normalized()


def ring(centre, direction, radius, width=0.09, thick=0.05, n=24):
    d = Vector(direction).normalized()
    side = d.cross(Vector((0, -1, 0)))
    if side.length < 1e-4:
        side = d.cross(Vector((1, 0, 0)))
    side.normalize()
    fwd = d.cross(side).normalized()
    pts = [centre + (side * math.cos(2 * math.pi * k / n) + fwd * math.sin(2 * math.pi * k / n)) * radius for k in range(n + 2)]
    # section width along the crystal's axis (a collar round its foot), bulging outward
    return G.sweep(pts, lambda t: G.lens(8, width, thick), cap_start=False, tip=False, frame_fn=lambda i, T: d)


def crystals(cap):
    """-> [(crystal mesh, bronze ring mesh or None, foot on the skin)]: a cluster in the big collar - a wide main
    crystal and two smaller shards leaning out from its foot (the official art's crystals are chunky and grow in
    clusters) - and a small crystal in front in its own ring."""
    th, h = CRYSTAL
    p = cap.point(th, h, 0.12)
    d = crystal_dir(cap)
    foot = cap.point(th, h, 0.0)
    side = d.cross(Vector((0, -1, 0))).normalized()
    out = [(A.crystal_at(p, d, 1.65, 0.44, seed=11, squash=0.8), ring(p + d * 0.10, d, 0.58, 0.26, 0.10), foot)]
    for sgn, ln, seed in ((1, 0.86, 14), (-1, 0.70, 15)):
        q = p + side * (0.27 * sgn)
        e = (d * math.cos(math.radians(26)) + side * (sgn * math.sin(math.radians(26)))).normalized()
        out.append((A.crystal_at(q, e, ln, 0.20, seed=seed, squash=0.8), None, foot))
    q = cap.point(56, 0.10, 0.14)
    e = (cap.normal(56, 0.10) * 0.65 + Vector((0, -0.1, 1.0)) * 0.65).normalized()
    out.append((A.crystal_at(q, e, 0.70, 0.21, seed=12, squash=0.8), ring(q + e * 0.05, e, 0.25, 0.14, 0.06), cap.point(56, 0.10, 0.0)))
    return out


def forearm_crystals(fore):
    """v13's amber fin on the outer forearm, wider, with a smaller shard beside it; the two wrist crystals a bit bigger."""
    out = []
    a = fore.a
    n = fore.direction(0)
    p = fore.point(0, 1.25, 0.08)
    out.append((A.crystal_at(p, (-a * 0.78 + n * 0.62), 1.45, 0.30, seed=21, squash=0.65), p))
    q = fore.point(-28, 1.45, 0.08)
    out.append((A.crystal_at(q, (-a * 0.70 + fore.direction(-28) * 0.72), 0.80, 0.18, seed=24, squash=0.75), q))
    for th, seed in ((-24, 22), (24, 23)):
        p = fore.point(th, 2.42, 0.06)
        out.append((A.crystal_at(p, (-a * 0.6 + fore.direction(th) * 0.8), 0.60, 0.14, seed=seed), p))
    return out


def sleeve_scales_low(upper, fore):
    """v13's small sleeve scales without the upper row (it would poke through the lowest lame)."""
    out = []
    for k in range(7):
        th = -150 + 300 * (k + 0.5) / 7
        m, p = A.leaf_on(upper, th, 1.86, 0.70, 0.50, tilt=11, off=0.07, thick=0.05, ridge=0.07, cup=0.10, nu=6, nv=8)
        out.append((m, p))
    for k in range(6):
        th = -150 + 300 * (k + 0.5) / 6
        m, p = A.leaf_on(fore, th, 1.78, 0.62, 0.46, tilt=10, off=0.08, thick=0.05, ridge=0.07, cup=0.10, nu=6, nv=8)
        out.append((m, p))
    return out


def build(body, torso):
    upper, fore = R.frames(body)
    cap = cap_frame(body)
    purple = A.Part('v13_arm_purple', 'purple', 38)
    bronze = A.Part('v13_arm_trim', 'trim', 38)
    guard = A.Part('v13_arm_neckguard', 'purple', 38)
    cr = A.Part('v13_arm_crystal', 'crystal', 5)
    purple.add_lr(shoulder_plate(cap), ('skin', None))            # spans shoulder and arm bones: follows the skin
    guard.add_lr(neck_guard(cap), ('skin', None))
    for m in lames(cap):
        purple.add_lr(m, ('skin', None))
    for m in trims(cap):
        bronze.add_lr(m, ('skin', None))
    for m in studs(cap):
        bronze.add_lr(m, ('skin', None))
    for crystal, ring_mesh, foot in crystals(cap):
        cr.add_lr(crystal, ('point', foot))                        # crystal + its ring: rigid at the foot
        if ring_mesh is not None:
            bronze.add_lr(ring_mesh, ('point', foot))
    purple.add_lr(R.sleeve(upper), ('skin', None))
    for m, p in sleeve_scales_low(upper, fore):
        purple.add_lr(m, ('point', p))
    for m, p in R.elbow(upper, fore):
        purple.add_lr(m, ('point', p))
    purple.add_lr(R.bracer(fore), ('skin', None))
    for m, p in R.forearm_spikes(fore):
        purple.add_lr(m, ('point', p))
    for m, p in forearm_crystals(fore):
        cr.add_lr(m, ('point', p))
    gl = A.Part('v13_arm_glove', 'glove', 60).add(R.glove(body, fore), ('given', None))
    hp, hc = R.hand(body)
    for m, b in hp:
        purple.add_lr(m, ('bone', b))
    for m, b in hc:
        cr.add_lr(m, ('bone', b))
    return [gl, purple, guard, bronze, cr]
