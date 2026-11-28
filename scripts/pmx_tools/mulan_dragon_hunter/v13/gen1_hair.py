"""初代 (v14) hair, more natural (user 11-28: "头发再自然一点").

What read as unnatural in the v13 hair: few, wide locks of the same thickness (a clay sculpt), the locks in front of
the ears as two flat plates, the ponytail as a bundle of thick tubes, every tip alike, nothing loose.  Here, on the
same head surface / part line / ponytail spine (so the hair shell, the knot and the ponytail rig stay as they are):
  - crown: 96 thinner combed locks (v13: 58) in three uneven layers, each with a slight sideways wobble;
  - in front of each ear: five thin locks of different lengths fanning between v13's two, the tips curling in by
    different amounts, plus two loose strands;
  - back curtain: 14 + 12 narrower locks (v13: 8 + 7) of uneven length;
  - ponytail: 26 + 16 thinner locks (v13: 15 + 10) with more spread in length and twist, tips spreading apart,
    and 14 fine wisps on its surface.
The strand texture / highlight live in mats.tex_hair (HAIR_DETAIL) and the material (anisotropic highlight,
MMD band sphere).
"""
import math
import random

from mathutils import Vector

import head as H
import shapes as G


def cap_strips(sph, seed=7, n=96):
    rnd = random.Random(seed)
    root_dir = (H.ROOT - H.C).normalized()
    line = []
    for i in range(721):
        th = -180.0 + 0.5 * i
        line.append((th, sph.point(th, H.part_phi(th))))
    acc = [0.0]
    for (_, a), (_, b) in zip(line, line[1:]):
        acc.append(acc[-1] + (b - a).length)
    out = []
    for k in range(n):
        s = acc[-1] * (k + 0.5) / n
        j = min(range(len(acc)), key=lambda q: abs(acc[q] - s))
        th = line[j][0] + rnd.uniform(-1.0, 1.0)
        d0 = sph.direction(th, H.part_phi(th) + 1.5)
        layer = (k % 3) * 0.016 + rnd.uniform(0.0, 0.014)
        side_axis = d0.cross(root_dir)
        side_axis = side_axis.normalized() if side_axis.length > 1e-4 else Vector((0, 0, 0))
        amp, ph = rnd.uniform(0.01, 0.035), rnd.uniform(0, 2 * math.pi)
        pts = []
        steps = 12
        for q in range(steps + 1):
            t = q / steps
            d = d0.slerp(root_dir, t)
            d = (d + side_axis * (amp * math.sin(math.pi * t) * math.sin(ph + 3.0 * t))).normalized()
            tq, pq, _ = sph.angles(H.C + d)
            pts.append(H.C + d * (sph.r(tq, pq) + H.cap_offset(sph, d) + layer * min(1.0, t * 5) * (1 - t)))
        width = 0.34 * rnd.uniform(0.80, 1.25)
        thick = 0.050 * rnd.uniform(0.8, 1.2)
        path = G.curve(pts, 30)
        radial = [(p - H.C).normalized() for p in path]

        def fr(i, T, radial=radial):
            return radial[i].cross(T)

        def w(t):
            if t < 0.22:
                return 0.04 + 0.96 * G.smooth(t / 0.22)
            if t < 0.9:
                return max(1.0 - 0.5 * (t - 0.22) / 0.68, 0.5)
            return max(0.5 * (1.0 - (t - 0.9) / 0.1), 0.04)

        def sec(t, width=width, thick=thick):
            k2 = w(t)
            grow = G.smooth(min(1.0, t * 4.5))
            return G.lens(8, width * k2, 0.004 + thick * grow * (0.4 + 0.6 * k2), 0.004 + 0.016 * grow, power=0.8)

        out.append(G.sweep(path, sec, cap_start=True, tip=True, frame_fn=fr))
    return G.merge(out)


FRONT_A = [(0.84, -0.30, 20.50), (1.00, -0.36, 19.95), (1.04, -0.40, 19.35), (0.92, -0.44, 18.80), (0.60, -0.42, 18.40)]
FRONT_B = [(0.84, -0.44, 20.46), (0.95, -0.54, 19.95), (0.96, -0.60, 19.45), (0.86, -0.66, 19.02), (0.70, -0.70, 18.74)]


def front_locks(seed=21):
    """Five thin locks fanning between v13's two in front of the (left) ear, plus two loose strands."""
    rnd = random.Random(seed)
    out = []
    for i, s in enumerate((0.0, 0.25, 0.5, 0.75, 1.0)):
        pts = [Vector(a).lerp(Vector(b), s) for a, b in zip(FRONT_A, FRONT_B)]
        stretch = rnd.uniform(-0.16, 0.12)                                  # uneven length
        pts[-1] = pts[-1] + (pts[-1] - pts[-2]).normalized() * stretch
        for q in (1, 2, 3):
            pts[q] = pts[q] + Vector((rnd.uniform(-0.03, 0.03), rnd.uniform(-0.03, 0.03), 0.0))
        pts[-1] = pts[-1] + Vector((-rnd.uniform(0.0, 0.08), 0.0, 0.0))     # curl in toward the chin, by different amounts
        up = Vector((1, -1, 0)).lerp(Vector((1, -1.6, 0)), s)
        out.append(G.strand(pts, width=G.lerp(0.24, 0.17, s) * rnd.uniform(0.85, 1.15), thick=G.lerp(0.12, 0.09, s),
                            up=tuple(up), root=0.55, belly=0.3, tip_pow=rnd.uniform(0.8, 1.2)))
    for pts in ([(0.80, -0.36, 20.42), (1.02, -0.40, 19.90), (1.10, -0.44, 19.30), (1.06, -0.48, 18.95)],
                [(0.86, -0.48, 20.40), (0.98, -0.58, 19.80), (0.90, -0.62, 19.20), (0.74, -0.58, 18.92)]):
        out.append(G.strand(pts, width=0.07, thick=0.035, up=(1, -1, 0), root=0.5, belly=0.25))
    return G.merge(out)


def back_curtain(sph, seed=11):
    """Narrow locks hanging from under the cap's rim to the neck, two staggered layers, uneven length."""
    rnd = random.Random(seed)
    back = []
    for row, (count, off, wd, hem) in enumerate(((14, 0.13, 0.52, 18.70), (12, 0.08, 0.48, 18.98))):
        for k in range(count):
            th = 108.0 + 144.0 * (k + 0.5 * row) / (count - 1 + row) + rnd.uniform(-2.0, 2.0)
            d_top = sph.direction(th, H.part_phi(th) + 3.0)
            top = H.C + d_top * (sph.r(th, H.part_phi(th) + 3.0) + 0.012)
            lo = hem + rnd.uniform(-0.32, 0.30) + 0.30 * abs(math.cos(math.radians(th))) ** 2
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
                return max(1.0 - ((t - 0.12) / 0.88) ** 2.6, 0.03)

            width = wd * rnd.uniform(0.8, 1.2)
            thick = 0.075 * rnd.uniform(0.85, 1.15)

            def sec(t, width=width, thick=thick):
                k2 = w(t)
                return G.lens(8, width * k2, thick * (0.4 + 0.6 * k2), 0.03, power=0.8)

            back.append(G.sweep(path, sec, cap_start=True, tip=True, frame_fn=lambda i, T, side=side: side))
    return G.merge(back)


def bob(sph):
    return G.merge([H.both(front_locks()), back_curtain(sph)])


def parts(sph):
    """The three hair objects of head.build, natural version (same names / material / smoothing)."""
    return {
        'v13_hair_cap': (G.merge([H.hair_shell(sph), cap_strips(sph), H.knot()]), 'hair', 50),
        'v13_hair_bob': (bob(sph), 'hair', 50),
        'v13_hair_ponytail': (ponytail(), 'hair', 50),
    }


def ponytail(seed=5):
    """v13's ponytail envelope and spine, filled with more, thinner locks; tips spread; fine wisps on the surface."""
    rnd = random.Random(seed)
    n = 60
    spine = H.ponytail_spine(n)
    fr = G.frames(spine, up=(1, 0, 0))
    env = [(0.0, 0.24, 0.26), (0.08, 0.27, 0.29), (0.17, 0.32, 0.34), (0.27, 0.52, 0.56), (0.39, 0.68, 0.76),
           (0.50, 0.74, 0.84), (0.64, 0.64, 0.74), (0.78, 0.44, 0.52), (0.90, 0.22, 0.26), (1.0, 0.03, 0.03)]

    def radii(t):
        return G.interp([(a, b) for a, b, _ in env], t, True), G.interp([(a, c) for a, _, c in env], t, True)

    def core_sec(t):
        ra, rb = radii(t)
        return [(0.66 * ra * math.cos(a), 0.66 * rb * math.sin(a)) for a in [2 * math.pi * k / 12 for k in range(12)]]

    out = [G.sweep(spine, core_sec, up=(1, 0, 0), cap_start=True, tip=True).map_uv(lambda u, v: (0.3 + 0.4 * ((u * 6) % 1.0), v))]

    def lock(a0, rho, width, thick, t0, t_end, tw, splay):
        pts, rad = [], []
        m = 48
        for q in range(m + 1):
            t = t0 + (t_end - t0) * q / m
            i = min(int(round(t * (n - 1))), n - 1)
            T, N, B = fr[i]
            ra, rb = radii(t)
            ang = a0 + tw * t
            off = N * (math.cos(ang) * ra * rho) + B * (math.sin(ang) * rb * rho)
            e = off.normalized() if off.length > 1e-6 else N
            f = max(0.0, (t - 0.80) / 0.20)                         # the tips spread apart
            pts.append(spine[i] + off + e * (splay * f * f))
            rad.append(e)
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

        def sec(t):
            k2 = w(t)
            return G.lens(8, width * k2, thick * (0.45 + 0.55 * k2), thick * 0.4 * (0.45 + 0.55 * k2), power=0.8)

        return G.sweep(path, sec, cap_start=True, tip=True, frame_fn=frf)

    for count, rho, width, thick, t_lo, t_hi in ((26, 1.0, 0.40, 0.17, 0.72, 1.0), (16, 0.64, 0.38, 0.16, 0.62, 0.95)):
        for k in range(count):
            a0 = 2 * math.pi * (k + (0.5 if rho < 1 else 0.0)) / count + rnd.uniform(-0.10, 0.10)
            out.append(lock(a0, rho * rnd.uniform(0.92, 1.05), width * rnd.uniform(0.85, 1.2), thick * rnd.uniform(0.85, 1.15),
                            0.0, rnd.uniform(t_lo, t_hi), rnd.uniform(-0.9, 0.9), rnd.uniform(0.0, 0.18)))
    for k in range(14):                                            # fine wisps lying on the outside
        out.append(lock(rnd.uniform(0, 2 * math.pi), rnd.uniform(1.03, 1.12), 0.11, 0.05, rnd.uniform(0.05, 0.3),
                        rnd.uniform(0.82, 1.0), rnd.uniform(-0.45, 0.45), rnd.uniform(0.10, 0.28)))   # little twist: no X crossings
    return G.merge(out)
