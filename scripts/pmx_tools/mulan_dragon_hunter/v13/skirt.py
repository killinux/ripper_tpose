"""v13 hips after the statue (back / side / leg close-up photos) and the design sheet's "龙羽翼" skirt:

black iron belt round the sides and back with thorns, a black guard on each front hip, two tiers of pointed purple
scales over the hips, and long panels hanging from them at the sides and back (the front and the middle of the
back stay open): purple plates with a ridge and veins, amber crackle membranes under / between them that reach
lower.

Torso cylinder: axis +Z, theta 0 = front, 90 = her left, 180 = back, h = z.  The panels follow the thigh bone
more and more toward their tips (no physics yet).
"""
import math

from mathutils import Vector

import armor as A
import shapes as G
from legs import waist_top


def radial(th):
    t = math.radians(th)
    return Vector((math.sin(t), -math.cos(t), 0.0))


def belt(torso):
    def low(th):
        return waist_top(th if th <= 180 else th - 360) - 0.10

    def high(th):
        a = th if th <= 180 else 360 - th
        return low(th) + 0.10 + 0.36 * G.smooth((a - 40.0) / 24.0)

    rib = lambda th, v: 0.02 * abs(math.sin(math.radians(th) * 9.0))            # noqa: E731
    return A.wrap(torso, 40, 320, low, high, off=0.05, thick=0.07, cols=150, rows=5, bevel=3.0, off_fn=rib, uv_scale=(1.0, 8.0))


def thorns(torso):
    """Small iron thorns under the belt, a pointed guard on each front hip."""
    out = []
    for th in (64, 88, 112, 136, 160):
        z = waist_top(th) - 0.05
        m, p = A.leaf_on(torso, th, z, 0.55, 0.34, tilt=28, off=0.09, up=True, thick=0.05, ridge=0.07)
        out.append((m, p))
    z = waist_top(46) + 0.12
    m, p = A.leaf_on(torso, 46, z, 1.15, 0.50, tilt=6, off=0.07, up=True, yaw=-24, thick=0.06, ridge=0.08, cup=0.06,
                     profile=[(0, 0.6), (0.25, 1.0), (0.6, 0.7), (1.0, 0.0)])
    out.append((m, p))
    return out


def hip_scales(torso):
    """Two tiers of purple scales over the hip, sides and back."""
    out = []
    for z, thetas, ln, wd, tilt, off in ((13.22, (58, 80, 102, 124, 146), 1.35, 0.95, 26, 0.12),
                                         (12.72, (68, 91, 113, 136, 158), 1.65, 1.00, 20, 0.10)):
        for th in thetas:
            m, p = A.leaf_on(torso, th, z, ln, wd, tilt=tilt, off=off, up=True, thick=0.07, ridge=0.11, cup=0.16, nu=8, nv=12,
                             profile=[(0.0, 0.72), (0.25, 1.0), (0.6, 0.8), (1.0, 0.0)])
            out.append((m, p))
    return out


PURPLE = [  # theta, root z, length, width, splay deg
    (54, 13.10, 5.7, 1.40, 9), (93, 13.20, 8.3, 1.80, 14), (136, 13.15, 7.5, 1.75, 12),
]
AMBER = [
    (73, 12.95, 8.7, 1.30, 12), (115, 12.95, 9.1, 1.36, 14), (153, 12.85, 7.6, 1.18, 9),
]


def panel(torso, th, z, length, width, splay, off, amber):
    e = radial(th)
    s = math.radians(splay)
    tip_dir = e * math.sin(s) - Vector((0, 0, 1)) * math.cos(s)
    out_dir = e * math.cos(s) + Vector((0, 0, 1)) * math.sin(s)
    root = torso.point(th, z, off)
    if amber:
        leaf = G.leaf(length, width, thick=0.04, ridge=0.03, cup=0.10, bend=0.12, nu=8, nv=26,
                      profile=[(0.0, 0.5), (0.14, 0.95), (0.6, 0.80), (0.85, 0.45), (1.0, 0.0)])
    else:
        leaf = G.leaf(length, width, thick=0.08, ridge=0.13, cup=0.26, bend=0.24, nu=10, nv=26, tip_curl=0.15,
                      profile=[(0.0, 0.55), (0.12, 1.0), (0.5, 0.86), (0.8, 0.5), (1.0, 0.0)])
    m = A.place(leaf, root, tip_dir, out_dir)
    # weights: the hips at the root, the thigh bone toward the tip
    bone = '足D.L'
    m.w = []
    for p in m.v:
        t = G.clamp((root - p).dot(-tip_dir) / length)
        k = 0.86 * G.smooth(t / 0.7)
        m.w.append({'下半身': 1.0 - k, bone: k} if k > 0.001 else {'下半身': 1.0})
    return m


def mirror_given(m):
    r = m.mirrored_x()
    r.w = [{A.mirror_name(b): w for b, w in d.items()} for d in m.w]
    return r


def build(body, torso):
    iron = A.Part('v13_hip_iron', 'iron', 38)
    iron.add(belt(torso), ('skin', None))
    for m, p in thorns(torso):
        iron.add_lr(m, ('point', p))
    purple = A.Part('v13_hip_scales', 'purple', 38)
    for m, p in hip_scales(torso):
        purple.add_lr(m, ('point', p))
    plates = A.Part('v13_skirt_purple', 'purple_panel', 38)
    for th, z, ln, wd, sp in PURPLE:
        m = panel(torso, th, z, ln, wd, sp, 0.16, False)
        plates.add(m, ('given', None)).add(mirror_given(m), ('given', None))
    amber = A.Part('v13_skirt_amber', 'amber_panel', 30)
    for th, z, ln, wd, sp in AMBER:
        m = panel(torso, th, z, ln, wd, sp, 0.07, True)
        amber.add(m, ('given', None)).add(mirror_given(m), ('given', None))
    return [iron, purple, plates, amber]
