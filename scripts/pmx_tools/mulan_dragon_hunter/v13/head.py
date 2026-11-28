"""v13 head: hair (cap, hanging bob, ponytail), helmet (visor, crest, blades), ponytail cuff.

Numbers are read off the official design sheet (head front + side view, 4x upscale: ~50 px per model unit in the
front view, ~53 in the side view, anchored at the eyes / nose tip / chin of the base head) and checked against the
DAMTOYS statue photos.  Coordinates: model units (8 cm), Z up, face toward -Y, her left = +X.

How the head is put together (design side view):
- half-up hair: above a part line the hair is combed to the ponytail (cap strips); below it hangs as a bob
  (a lock in front of each ear down to the jaw, a curtain round the back to the neck);
- the visor is a dark mask along the brows (V beak between them), with a guard beside each eye and wings that
  sweep back past the head; it hides the part line;
- per side one big amber blade: its dark front bar starts at the beak, the amber spreads from the forehead to the
  temple and rises to a tip far above and behind the head; a short pale blade sits on its outer face;
- a crown of dark plates (cuff) on the back of the head, the ponytail comes out of it.
"""
import math
import random

from mathutils import Matrix, Vector

import helmet
import shapes as G
from surf import Spherical

C = Vector((0.0, -0.05, 20.15))                      # head centre used for the spherical surface
ROOT = Vector((0.0, 0.86, 21.50))                    # foot of the ponytail / centre of the cuff
AXIS = Vector((0.0, 0.42, 0.91)).normalized()        # the ponytail leaves the head along this (25 deg back)


def ear_hit(loc, idx=None):
    return abs(loc.x) > 0.875 and 19.2 < loc.z < 20.6


def head_surface(bvh):
    return Spherical(bvh, C, invalid=ear_hit)


def place(mesh, origin, tip_dir, out_dir):
    """Put a shapes.leaf-style part (root at 0, tip along -Z, face toward -Y) at origin, pointing along tip_dir."""
    z = -Vector(tip_dir).normalized()
    y = -Vector(out_dir)
    y = (y - z * y.dot(z)).normalized()
    x = y.cross(z).normalized()
    m = Matrix((x, y, z)).transposed().to_4x4()
    m.translation = Vector(origin)
    return mesh.transformed(m)


def both(mesh):
    """Left part + its mirror."""
    return G.merge([mesh, mesh.mirrored_x()])


# ====================================================================== hair
# elevation (deg, seen from C) of the line where the combed-back hair starts, by |theta|:
# under the visor in front, under its wings at the sides, a horizontal part round the back
PART = [(0, 16), (45, 17), (65, 18), (78, 20), (100, 24), (130, 33), (180, 37)]


def part_phi(theta):
    return G.interp(PART, abs(theta), True)


def cap_offset(sph, d):
    """How far the combed hair stands off the scalp in direction d: tight at the part, a mound at the ponytail."""
    root_dir = (ROOT - C).normalized()
    th_r, ph_r, dist_r = sph.angles(ROOT)
    off_end = dist_r - sph.r(th_r, ph_r) - 0.02
    ang = math.degrees(d.angle(root_dir))
    k = G.clamp(1.0 - ang / 112.0)
    return 0.04 + off_end * G.smooth(k) ** 1.35


def hair_shell(sph):
    """Thin closed cap right under the strips so nothing dark shows between them."""
    def pt(u, v):
        th = -180.0 + 360.0 * u
        p0 = part_phi(th)
        ph = G.lerp(p0 - 4.0, 89.0, v ** 1.6)
        d = sph.direction(th, ph)
        tuck = G.smooth((ph - (p0 - 4.0)) / 5.0)           # the rim rolls in to the scalp: a clean edge over the bob
        return C + d * (sph.r(th, ph) + (cap_offset(sph, d) - 0.012) * tuck)

    return G.grid(pt, 144, 40, uv_fn=lambda u, v: (0.25 + 0.5 * ((u * 36) % 1.0), 0.15 + 0.5 * v))


def cap_strips(sph, seed=3):
    """Locks combed from the part line to the ponytail: they overlap like tiles and leave shallow grooves."""
    rnd = random.Random(seed)
    root_dir = (ROOT - C).normalized()
    line = []
    for i in range(721):
        th = -180.0 + 0.5 * i
        line.append((th, sph.point(th, part_phi(th))))
    acc = [0.0]
    for (_, a), (_, b) in zip(line, line[1:]):
        acc.append(acc[-1] + (b - a).length)
    n = 58
    out = []
    for k in range(n):
        s = acc[-1] * (k + 0.5) / n
        j = min(range(len(acc)), key=lambda q: abs(acc[q] - s))
        th = line[j][0] + rnd.uniform(-1.2, 1.2)
        d0 = sph.direction(th, part_phi(th) + 1.5)
        layer = (k % 2) * 0.022 + rnd.uniform(0.0, 0.012)
        pts = []
        steps = 10
        for q in range(steps + 1):
            t = q / steps
            d = d0.slerp(root_dir, t)
            tq, pq, _ = sph.angles(C + d)
            pts.append(C + d * (sph.r(tq, pq) + cap_offset(sph, d) + layer * min(1.0, t * 5) * (1 - t)))
        width = 0.50 * rnd.uniform(0.92, 1.12)
        path = G.curve(pts, 28)
        radial = [(p - C).normalized() for p in path]

        def fr(i, T, radial=radial):
            return radial[i].cross(T)

        def w(t):
            # pointed start (a strand coming out of the smooth rim), wide over the head, into the knot at the end
            if t < 0.22:
                return 0.04 + 0.96 * G.smooth(t / 0.22)
            if t < 0.9:
                return max(1.0 - 0.5 * (t - 0.22) / 0.68, 0.5)
            return max(0.5 * (1.0 - (t - 0.9) / 0.1), 0.04)

        def sec(t, width=width):
            k2 = w(t)
            grow = G.smooth(min(1.0, t * 4.5))               # starts flat on the shell: no teeth along the rim
            return G.lens(8, width * k2, 0.004 + 0.060 * grow * (0.4 + 0.6 * k2), 0.004 + 0.016 * grow, power=0.8)

        out.append(G.sweep(path, sec, cap_start=True, tip=True, frame_fn=fr))
    return G.merge(out)


def knot():
    """Smooth mound of gathered hair at the foot of the ponytail: covers where the combed locks run out."""
    f = Vector((0, -1, 0))
    f = (f - AXIS * f.dot(AXIS)).normalized()
    s = AXIS.cross(f).normalized()
    m = G.Mesh()
    rows, cols = 8, 24
    idx = []
    for i in range(rows + 1):
        a = math.pi * 0.5 * i / rows                       # 0 = rim, 90 deg = top
        ring = []
        for k in range(cols + 1):
            b = 2 * math.pi * k / cols
            e = f * math.cos(b) + s * math.sin(b)
            p = ROOT + AXIS * (-0.16 + 0.42 * math.sin(a)) + e * (0.50 * math.cos(a) + 0.02)
            ring.append(m.vert(p, (0.3 + 0.4 * ((k / cols * 6) % 1.0), 0.3 + 0.4 * i / rows)))
        idx.append(ring)
    for i in range(rows):
        for k in range(cols):
            m.face(idx[i][k], idx[i][k + 1], idx[i + 1][k + 1], idx[i + 1][k])
    return m


def bob(sph, seed=11):
    """The hair below the part: a lock in front of each ear to the jaw (tip curls in), a curtain round the back."""
    left = []
    # in front of the ear (design front view: outer edge x 1.15, tip at the neck x 0.55 z 18.4)
    left.append(G.strand([(0.84, -0.30, 20.50), (1.00, -0.36, 19.95), (1.04, -0.40, 19.35), (0.92, -0.44, 18.80),
                          (0.60, -0.42, 18.40)], width=0.52, thick=0.17, up=(1, -1, 0), root=0.6, belly=0.3))
    left.append(G.strand([(0.84, -0.44, 20.46), (0.95, -0.54, 19.95), (0.96, -0.60, 19.45), (0.86, -0.66, 19.02),
                          (0.70, -0.70, 18.74)], width=0.30, thick=0.12, up=(1, -1.6, 0), root=0.6, belly=0.3))
    m = both(G.merge(left))
    # the curtain: wide thin locks hanging from under the cap's rim to the neck, two staggered layers
    rnd = random.Random(seed)
    back = []
    for row, (count, off, wd, hem) in enumerate(((8, 0.13, 0.86, 18.70), (7, 0.08, 0.80, 18.98))):
        for k in range(count):
            th = 108.0 + 144.0 * (k + 0.5 * row) / (count - 1 + row)
            d_top = sph.direction(th, part_phi(th) + 3.0)
            top = C + d_top * (sph.r(th, part_phi(th) + 3.0) + 0.012)
            lo = hem + rnd.uniform(-0.22, 0.22) + 0.30 * abs(math.cos(math.radians(th))) ** 2   # shorter by the ears
            pts = [top]
            for q in range(1, 8):
                tt = q / 7
                z = G.lerp(top.z, lo, tt)
                zz = max(z, 19.25)
                p = sph.point_z(th, zz, 0.012 + off * G.smooth(min(1.0, tt * 2.5)) + 0.05 * math.sin(tt * math.pi))
                if z < 19.25:
                    k2 = 19.25 - z
                    p = Vector((p.x * (1 - 0.32 * k2), p.y * (1 - 0.20 * k2) + 0.03, z))
                pts.append(p)
            path = G.curve(pts, 26)
            d = sph.direction(th, 0)
            side = Vector((-d.y, d.x, 0.0))

            def w(t):
                if t < 0.12:
                    return G.lerp(0.6, 1.0, G.smooth(t / 0.12))
                return max(1.0 - ((t - 0.12) / 0.88) ** 3.0, 0.03)

            width = wd * rnd.uniform(0.92, 1.1)

            def sec(t, width=width):
                k2 = w(t)
                return G.lens(8, width * k2, 0.085 * (0.4 + 0.6 * k2), 0.03, power=0.8)

            back.append(G.sweep(path, sec, cap_start=True, tip=True, frame_fn=lambda i, T, side=side: side))
    m.extend(G.merge(back))
    return m


def ponytail_spine(n=60):
    """Centre line of the ponytail, evenly sampled (also used to rig it)."""
    a1 = ROOT + AXIS * 0.62
    a2 = ROOT + AXIS * 1.28
    pts = [(ROOT.y, ROOT.z), (a1.y, a1.z), (a2.y, a2.z), (1.70, 22.84), (2.06, 22.46), (2.26, 21.70),
           (2.30, 20.80), (2.30, 19.80), (2.34, 18.90), (2.50, 18.25), (2.68, 17.90)]
    return G.curve([(0.0, y, z) for y, z in pts], n)


def ponytail(seed=5):
    """The mass of the design's side view: up out of the cuff, over, and down behind the head to shoulder height.

    Side view contour (y, z): top (1.25, 23.26), back (2.66, 22.1) (3.13, 20.97) (3.31, 20.2) (3.18, 19.46),
    tip (2.66, 17.87); inner edge (1.3, 21.3) (1.25, 20.2) (1.43, 19.28) (1.9, 18.56).
    """
    rnd = random.Random(seed)
    n = 60
    spine = ponytail_spine(n)
    fr = G.frames(spine, up=(1, 0, 0))
    env = [(0.0, 0.24, 0.26), (0.08, 0.27, 0.29), (0.17, 0.32, 0.34), (0.27, 0.52, 0.56), (0.39, 0.68, 0.76),
           (0.50, 0.74, 0.84), (0.64, 0.64, 0.74), (0.78, 0.44, 0.52), (0.90, 0.22, 0.26), (1.0, 0.03, 0.03)]

    def radii(t):
        return G.interp([(a, b) for a, b, _ in env], t, True), G.interp([(a, c) for a, _, c in env], t, True)

    out = []

    def core_sec(t):
        ra, rb = radii(t)
        return [(0.66 * ra * math.cos(a), 0.66 * rb * math.sin(a)) for a in [2 * math.pi * k / 12 for k in range(12)]]

    out.append(G.sweep(spine, core_sec, up=(1, 0, 0), cap_start=True, tip=True).map_uv(lambda u, v: (0.3 + 0.4 * ((u * 6) % 1.0), v)))
    rings = [(15, 1.0, 0.60, 0.23), (10, 0.64, 0.56, 0.22)]
    for count, rho, width, thick in rings:
        for k in range(count):
            a0 = 2 * math.pi * (k + (0.5 if rho < 1 else 0.0)) / count + rnd.uniform(-0.12, 0.12)
            tw = rnd.uniform(-0.5, 0.5)
            t_end = rnd.uniform(0.84, 1.0) if rho == 1.0 else rnd.uniform(0.78, 0.94)
            rr = rho * rnd.uniform(0.92, 1.05)
            rnd_w = rnd.uniform(0.9, 1.15)
            pts, rad = [], []
            m = 48
            for q in range(m + 1):
                t = t_end * q / m
                i = min(int(round(t * (n - 1))), n - 1)
                T, N, B = fr[i]
                ra, rb = radii(t)
                ang = a0 + tw * t
                off = N * (math.cos(ang) * ra * rr) + B * (math.sin(ang) * rb * rr)
                pts.append(spine[i] + off)
                rad.append(off.normalized() if off.length > 1e-6 else N)
            path = G.resample(pts, 52)
            radial = []
            for p in path:
                j = min(range(len(pts)), key=lambda q: (pts[q] - p).length_squared)
                radial.append(rad[j])

            def frf(i, T, radial=radial):
                return radial[i].cross(T)

            def w(t):
                if t < 0.3:
                    return G.lerp(0.36, 1.0, G.smooth(t / 0.3))
                return max(1.0 - ((t - 0.3) / 0.7) ** 2.2, 0.03)

            def sec(t, width=width, thick=thick, rnd_w=rnd_w):
                k2 = w(t)
                return G.lens(8, width * k2 * rnd_w, thick * (0.45 + 0.55 * k2), thick * 0.4 * (0.45 + 0.55 * k2), power=0.8)

            out.append(G.sweep(path, sec, cap_start=True, tip=True, frame_fn=frf))
    return G.merge(out)


# ====================================================================== helmet
BROW_LOW = [(0, 20.12), (6, 20.24), (20, 20.36), (38, 20.36), (52, 20.30), (62, 20.34), (78, 20.50)]
BROW_HIGH = [(0, 20.74), (15, 20.70), (40, 20.74), (62, 20.82), (78, 20.86)]


def brow_mask(sph):
    """Dark mask along the brows from temple to temple: V beak between the brows, an arch over each eye."""
    th_max = 78.0

    def edge(u):
        th = (u * 2 - 1) * th_max
        a = abs(th)
        return th, G.interp(BROW_LOW, a, True), G.interp(BROW_HIGH, a, True)

    def outer(u, v):
        th, lo, hi = edge(u)
        bev = min(1.0, min(v, 1 - v) * 5.0, min(u, 1 - u) * 20.0)
        keel = 0.05 * math.exp(-(th / 8.0) ** 2)
        return sph.point_z(th, G.lerp(lo, hi, v), 0.09 + keel + 0.10 * bev ** 0.55)

    def inner(u, v):
        th, lo, hi = edge(u)
        return sph.point_z(th, G.lerp(lo, hi, v), 0.045)

    return G.shell(outer, inner, 96, 8, uv_fn=lambda u, v: (v, 0.35 + 0.3 * u))


def crest_plate(sph):
    """Pointed plate standing on the mask's centre, the crest crystal sits on it (design: frame apex z 21.6)."""
    base = sph.point_z(0, 20.52, 0.16)
    tip = sph.point_z(0, 21.52, 0.20)
    plate = G.leaf((tip - base).length, 0.56, thick=0.07, ridge=0.05, cup=0.05, nu=8, nv=12,
                   profile=[(0.0, 0.85), (0.3, 1.0), (0.65, 0.6), (1.0, 0.0)])
    return place(plate, base, tip - base, Vector((0, -1, 0.3)))


def cheek_guards(sph):
    """Pointed guard beside each eye, down to the cheekbone, inside of the hair lock (front view: x 0.76, z 19.75)."""
    top = sph.point_z(56, 20.46, 0.10)
    tip = sph.point_z(48, 19.66, 0.15)
    n = sph.direction(52, 5)
    flap = G.leaf((top - tip).length, 0.36, thick=0.07, ridge=0.07, cup=0.05, nu=6, nv=12,
                  profile=[(0.0, 0.95), (0.25, 1.0), (0.7, 0.5), (1.0, 0.0)])
    return both(place(flap, top, tip - top, n))


def rear_wings(sph):
    """The mask's ends sweep back and out past the head (front view tip x 1.87 z 22.1, side view y 1.1 z 21.6)."""
    tip = Vector((1.74, 1.05, 21.90))
    lead = [sph.point_z(58, 20.84, 0.16), sph.point_z(80, 21.08, 0.20), Vector((1.22, 0.32, 21.50)), tip]
    trail = [sph.point_z(76, 20.44, 0.16), sph.point_z(98, 20.50, 0.19), Vector((1.34, 0.58, 20.96)), tip]
    lead = G.curve(lead, 16)
    trail = G.curve(trail, 16)
    wing = G.blade(lead, trail, thick=0.10, ridge_pos=0.45, nu=6, push=lambda p: sph.push_out(p, 0.15),
                   thick_fn=lambda t: 0.12 * (1 - 0.75 * t) + 0.01)
    return both(wing)


def crest_crystal(sph):
    """Orange diamond on the forehead (front view: z 20.33 .. 21.21, half width 0.18)."""
    low = sph.point_z(0, 20.36, 0.27)
    high = sph.point_z(0, 21.22, 0.30)
    mid = low.lerp(high, 0.42)
    out_dir = Vector((0, -1, 0.25)).normalized()
    side = Vector((1, 0, 0))
    m = G.Mesh()
    ring = [mid + side * 0.21, mid + out_dir * 0.17, mid - side * 0.21, mid - out_dir * 0.06]
    a = m.vert(low, (0.5, 0.0))
    b = m.vert(high, (0.5, 1.0))
    idx = [m.vert(p, (k / 4, 0.42)) for k, p in enumerate(ring)]
    for k in range(4):
        i0, i1 = idx[k], idx[(k + 1) % 4]
        m.face(a, i0, i1)
        m.face(b, i1, i0)
    return m


def main_blades(sph):
    """Amber blade per side with a dark front bar (texture u < 0.38).

    Front view: the dark bar runs from the beak (x 0.06 z 20.3) over (0.72, 21.55) to the tip (1.84, 25.1); the
    amber's outer edge (0.54, 20.59) (1.14, 21.25) (1.38, 21.95) (1.6, 23.0) (1.8, 24.25).
    Side view: the bar rises from the visor's front (y -1.12 z 21.43) to (0.56, 23.92), tip (1.58, 24.65).
    """
    tip = Vector((1.78, 1.50, 24.95))
    lead = G.curve([(0.08, -1.28, 20.50), (0.36, -1.16, 20.95), (0.62, -0.80, 21.60), (0.98, -0.14, 22.66),
                    (1.30, 0.47, 23.60), (1.58, 0.98, 24.35), tip], 40)
    trail = G.curve([(1.00, -0.01, 20.82), (1.14, 0.02, 21.25), (1.34, 0.18, 21.95), (1.48, 0.46, 22.66),
                     (1.62, 0.98, 23.50), (1.76, 1.38, 24.30), tip], 40)
    m = G.blade(lead, trail, thick=0.13, ridge_pos=0.38, nu=10, push=lambda p: sph.push_out(p, 0.22),
                thick_fn=lambda t: 0.14 * (1 - 0.85 * t) + 0.012)
    return both(m)


def pale_blades(sph):
    """Short pale blade per side on the amber's outer face (front view tip x 1.72 z 22.7; side view y 0.71 z 22.1)."""
    tip = Vector((1.76, 0.76, 22.64))
    lead = G.curve([(1.00, -0.30, 22.12), (1.38, 0.20, 22.42), tip], 12)
    trail = G.curve([(1.10, -0.22, 21.74), (1.46, 0.26, 22.14), tip], 12)
    m = G.blade(lead, trail, thick=0.09, ridge_pos=0.5, nu=4, thick_fn=lambda t: 0.10 * (1 - 0.8 * t) + 0.012)
    return both(m)


def cuff():
    """Dark crown of pointed plates round the foot of the ponytail.

    Design front view: two tall plates left and right of a white streak (z 21.55 .. 23.25); side view: y 0.5 .. 1.28,
    front spike up to z 22.9.  The statue stacks a second, shorter tier under them.
    """
    f = Vector((0, -1, 0))
    f = (f - AXIS * f.dot(AXIS)).normalized()
    s = AXIS.cross(f).normalized()
    out = []
    plates = [  # (angle deg round the axis: 0 front, 90 her left, 180 back; radius, length, width, splay deg, lift, cup)
        (34, 0.44, 1.74, 0.98, 4.0, -0.10, 0.30), (-34, 0.44, 1.74, 0.98, 4.0, -0.10, 0.30),
        (108, 0.44, 1.30, 0.76, 10.0, -0.08, 0.22), (-108, 0.44, 1.30, 0.76, 10.0, -0.08, 0.22),
        (180, 0.44, 1.00, 0.72, 16.0, -0.06, 0.20),
        (78, 0.50, 0.70, 0.62, 30.0, -0.14, 0.14), (-78, 0.50, 0.70, 0.62, 30.0, -0.14, 0.14),
        (144, 0.50, 0.62, 0.58, 36.0, -0.14, 0.14), (-144, 0.50, 0.62, 0.58, 36.0, -0.14, 0.14),
    ]
    for ang, rad, ln, width, splay, lift, cup in plates:
        a = math.radians(ang)
        e = f * math.cos(a) + s * math.sin(a)
        t = math.radians(splay)
        tip_dir = AXIS * math.cos(t) + e * math.sin(t)
        out_dir = e * math.cos(t) - AXIS * math.sin(t)
        plate = G.leaf(ln, width, thick=0.06, ridge=0.10, cup=cup, bend=-0.02, nu=8, nv=14, tip_curl=0.14,
                       profile=[(0.0, 0.80), (0.28, 1.0), (0.62, 0.70), (1.0, 0.0)])
        out.append(place(plate, ROOT + e * rad + AXIS * lift, tip_dir, out_dir))
    return G.merge(out)


def build(sph):
    """-> {object name: (Mesh, material key, auto-smooth angle)}"""
    parts = {
        'v13_hair_cap': (G.merge([hair_shell(sph), cap_strips(sph), knot()]), 'hair', 50),
        'v13_hair_bob': (bob(sph), 'hair', 50),
        'v13_hair_ponytail': (ponytail(), 'hair', 50),
        'v13_helm_mask': (G.merge([helmet.mask(sph), helmet.crest_plate(sph, place)]), 'visor', 35),
        'v13_helm_crest': (helmet.crest_crystal(sph), 'crystal', 5),
        'v13_helm_blades': (helmet.main_blades(sph), 'blade', 30),
        'v13_helm_pale': (helmet.pale_blades(sph), 'pale', 30),
        'v13_helm_cuff': (cuff(), 'cuff', 35),
    }
    return parts
