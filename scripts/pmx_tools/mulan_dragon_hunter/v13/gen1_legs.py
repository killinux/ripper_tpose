"""初代 (first-generation poster, 2016) hips and legs on the v13 kit.

The 初代 poster shows the belly bare far below the navel and a tiny dark bottom: a small front patch whose thin
straps run steeply up over the hip bones (high-cut), the hip armour sitting beside them; the 2016 lobby model's
back view shows a bare lower back and a thong.  The legs are dark from the thighs down (lobby models), so: dark
thigh-high stockings starting a hand's width below the crotch, with the v13 bronze thigh plates, knee crystals,
greaves and boots over them.  Upper thighs and hips bare.

Torso cylinder: theta 0 = front, 90 = her left, 180 = back.  Thigh cylinder (axis down): theta -90 = outer side.
"""
import math

import numpy as np
from mathutils import Vector

import armor as A
import legs as L
import shapes as G

PATCH_TOP = 12.24        # front patch: top edge (the navel is at z 13.96, the crotch at 11.62)
THONG_TOP = 13.02        # back: where the thong meets the waist string
STRAP_HW = 0.085         # half width of the strings


def folded(p):
    return Vector((abs(p.x), p.y, p.z))


def strap_curve(body, torso):
    """Centre line of the left string on the skin: patch corner -> up over the hip bone -> round the back."""
    pts = [(17, PATCH_TOP - 0.02), (28, 12.48), (40, 12.80), (54, 13.06), (68, 13.22), (84, 13.27), (104, 13.22),
           (130, 13.12), (156, 13.05), (180, THONG_TOP)]
    ctl = [torso.point(th, z, 0.0) for th, z in pts]
    return [body.nearest(c)[0] for c in G.curve(ctl, 160)]


def f_strip(p, front_w, back_w):
    """Middle strip (front patch, crotch, thong): <= 0 inside."""
    x, y, z = abs(p.x), p.y, p.z
    floor = 11.50 - z                       # below this only the inner thighs are that close to the middle
    if y < -0.25:
        return max(x - front_w(z), z - PATCH_TOP, floor)
    if y > 0.35:
        return max(x - back_w(z), z - THONG_TOP, floor)
    return max(x - 0.17, z - 11.95, floor)


def front_width(z):
    return G.interp([(11.55, 0.17), (11.80, 0.19), (12.00, 0.29), (PATCH_TOP, 0.42)], z)


def back_width(z):
    return G.interp([(11.60, 0.17), (11.80, 0.15), (12.05, 0.07), (12.40, 0.06), (12.72, 0.10), (THONG_TOP, 0.30)], z)


def bikini(body, torso):
    curve = np.array([tuple(c) for c in strap_curve(body, torso)], dtype=np.float64)

    def f_strap(p):
        q = np.array(tuple(folded(p)))
        return float(np.sqrt(((curve - q) ** 2).sum(1)).min()) - STRAP_HW

    def f(p):
        return min(f_strip(p, front_width, back_width), f_strap(p))

    def keep(co, w, i):
        if not (11.2 < co.z < 13.6 and abs(co.x) < 2.2):
            return False
        return not any(k in L.INSIDE for k in w)

    return A.skin_shell(body, keep, 0.024, cuts=[f])


def stocking_top(theta):
    """z of the stocking's top edge by thigh theta (-90 outer side .. +90 inner): higher at the outside."""
    return 10.36 - 0.20 * math.sin(math.radians(theta))


def stockings(body, thigh):
    def keep(co, w, i):
        if co.z > 10.9 or co.z < 1.3 or abs(co.x) < 0.1:
            return False
        return not any(k in L.INSIDE for k in w)

    def f_top(p):
        th, _h, _r = thigh.coords(folded(p))
        return p.z - stocking_top(th)

    return A.skin_shell(body, keep, 0.022, cuts=[f_top, lambda p: 1.5 - p.z])


def stocking_band(thigh):
    """Purple band over the stocking's top edge."""
    hip_z = thigh.o.z

    def lo(th):
        return hip_z - stocking_top(th) - 0.05

    def hi(th):
        return hip_z - stocking_top(th) + 0.13

    return A.wrap(thigh, -180, 180, lo, hi, off=0.035, thick=0.045, cols=72, rows=4, bevel=3.0, closed=True)


def build(body, torso):
    thigh, shin = L.frames(body)
    bk = A.Part('v13_leg_bikini', 'leather', 60).add(bikini(body, torso), ('given', None))
    st = A.Part('v13_leg_stockings', 'leather', 60).add(stockings(body, thigh), ('given', None))
    band = A.Part('v13_leg_band', 'purple', 40).add_lr(stocking_band(thigh), ('skin', None))
    br = A.Part('v13_leg_bronze', 'bronze', 38)
    br.add_lr(L.thigh_plates(thigh), ('skin', None))
    kb, kc = L.knee(thigh, shin, body)
    kpt = body.bone('ひざ.L') + Vector((0, -0.4, 0.15))
    br.add_lr(kb, ('point', kpt))
    br.add_lr(L.greave(shin), ('skin', None))
    upper, cap = L.boot(body)
    br.add(upper, ('given', None))
    br.add_lr(cap, ('bone', '足先EX.L'))
    cr = A.Part('v13_leg_crystal', 'crystal', 5)
    cr.add_lr(kc, ('point', kpt))
    return [bk, st, band, br, cr]
