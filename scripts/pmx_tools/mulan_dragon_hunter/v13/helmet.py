"""v13 helmet after the DAMTOYS statue (head close-up from her left, profile from her right, bust from the front):

- one bold dark-crimson mask: V beak between the brows, an arch over each eye, a fang down in front of each ear to
  the cheekbone, the ends sweep back to a point above / behind the ear;
- a pointed crest plate on its centre with an amber diamond;
- per side a slender amber crystal blade standing behind the mask at the temple (leans ~10 deg out, ~20 deg back,
  tip ~4.4 units above the eye line), dark crimson at its lower front, and a shorter pale-amber blade behind it
  pointing out and back.

The official design sheet draws the blades far larger (sails from the forehead centre); the statue is the look the
user asked for, so its proportions win here.
"""
import math

from mathutils import Vector

import shapes as G

LOW = [(0, 20.10), (6, 20.22), (20, 20.36), (38, 20.36), (49, 20.26), (54, 20.00), (59.5, 19.56), (65, 19.98),
       (71, 20.26), (82, 20.44), (96, 20.60), (110, 20.80), (124, 21.08)]
HIGH = [(0, 20.80), (10, 20.74), (17, 20.78), (22, 21.02), (27, 20.80), (45, 20.86), (68, 20.95), (90, 21.00),
        (108, 21.06), (124, 21.10)]
TH_MAX = 124.0


def mask(sph):
    """The crimson mask as one wrapped plate (dense columns: the fang and the crest points are narrow)."""
    def edge(u):
        th = (u * 2 - 1) * TH_MAX
        a = abs(th)
        return th, a, G.interp(LOW, a), G.interp(HIGH, a)

    def flare(a, v):
        wing = 0.34 * G.smooth((a - 80.0) / 44.0) ** 1.4          # the tips stand off the head
        fang = 0.07 * math.exp(-((a - 59.5) / 5.0) ** 2) * (1 - v) ** 2
        keel = 0.05 * math.exp(-(a / 8.0) ** 2)
        return 0.17 + wing + fang + keel

    def outer(u, v):
        th, a, lo, hi = edge(u)
        bev = min(1.0, min(v, 1 - v) * 4.5, min(u, 1 - u) * 30.0)
        return sph.point_z(th, G.lerp(lo, hi, v), flare(a, v) + 0.11 * bev ** 0.5)

    def inner(u, v):
        th, a, lo, hi = edge(u)
        return sph.point_z(th, G.lerp(lo, hi, v), flare(a, v) - 0.06)

    return G.shell(outer, inner, 220, 10, uv_fn=lambda u, v: (v, 0.35 + 0.3 * u))


def crest_plate(sph, place):
    base = sph.point_z(0, 20.56, 0.17)
    tip = sph.point_z(0, 21.46, 0.22)
    plate = G.leaf((tip - base).length, 0.54, thick=0.07, ridge=0.05, cup=0.05, nu=8, nv=12,
                   profile=[(0.0, 0.85), (0.3, 1.0), (0.65, 0.6), (1.0, 0.0)])
    return place(plate, base, tip - base, Vector((0, -1, 0.3)))


def crest_crystal(sph):
    """Amber diamond on the crest plate (design front view: z 20.33 .. 21.21, half width 0.18)."""
    low = sph.point_z(0, 20.38, 0.27)
    high = sph.point_z(0, 21.20, 0.31)
    mid = low.lerp(high, 0.42)
    out_dir = Vector((0, -1, 0.25)).normalized()
    side = Vector((1, 0, 0))
    m = G.Mesh()
    ring = [mid + side * 0.20, mid + out_dir * 0.16, mid - side * 0.20, mid - out_dir * 0.06]
    a = m.vert(low, (0.5, 0.0))
    b = m.vert(high, (0.5, 1.0))
    idx = [m.vert(p, (k / 4, 0.42)) for k, p in enumerate(ring)]
    for k in range(4):
        i0, i1 = idx[k], idx[(k + 1) % 4]
        m.face(a, i0, i1)
        m.face(b, i1, i0)
    return m


def crystal_blade(lead, trail, thick, n=36, ridge=0.42, push=None):
    """A crystal shard between two edges: diamond section, thickest low down, a second facet line near the tip."""
    lead = G.curve(lead, n)
    trail = G.curve(trail, n)
    return G.blade(lead, trail, thick=thick, ridge_pos=ridge, nu=8, push=push,
                   thick_fn=lambda t: thick * (1.0 - 0.80 * t ** 1.3) + 0.012)


def main_blades(sph):
    tip = Vector((1.56, 0.86, 24.45))
    lead = [(0.76, -0.64, 20.50), (0.84, -0.60, 21.00), (0.93, -0.53, 21.65), (1.10, -0.24, 22.70), (1.34, 0.30, 23.70), tip]
    trail = [(0.96, -0.06, 20.52), (1.03, -0.02, 21.00), (1.11, 0.03, 21.65), (1.25, 0.18, 22.60), (1.43, 0.54, 23.62), tip]
    m = crystal_blade(lead, trail, 0.20, push=lambda p: sph.push_out(p, 0.10))
    return G.merge([m, m.mirrored_x()])


def pale_blades(sph):
    """Shorter pale blade behind the main one, pointing out and back (design: tip x 1.72, y 0.72, z 22.4 .. 22.7)."""
    tip = Vector((1.66, 0.84, 22.50))
    lead = [(0.98, -0.02, 20.80), (1.10, 0.08, 21.30), (1.30, 0.32, 21.90), tip]
    trail = [(0.96, 0.30, 20.64), (1.10, 0.40, 21.10), (1.32, 0.60, 21.70), tip]
    m = crystal_blade(lead, trail, 0.13, n=18, ridge=0.5, push=lambda p: sph.push_out(p, 0.10))
    return G.merge([m, m.mirrored_x()])
