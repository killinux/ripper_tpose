"""v13 weapons after the design sheet's weapon drawings and the statue:

- two short swords behind the waist: dark hilts crossing over the small of the back, amber blades pointing
  down and out (statue back view);
- the "龙角大剑": amber greatsword whose guard is a dark dragon head with two long horns curving up beside the
  grip, dark scales running down the upper blade, an amber crystal in a dark claw as the pommel.  Carried on the
  back (hilt over the right shoulder); the materials are separate so MMD can hide it.

Swords are built along local Z: the tip at -Z, the flat faces toward +-Y, then placed with a matrix.
"""
import math

from mathutils import Matrix, Vector

import armor as A
import shapes as G


def frame(origin, tip_dir, face_dir):
    z = -Vector(tip_dir).normalized()
    y = Vector(face_dir)
    y = (y - z * y.dot(z)).normalized()
    x = y.cross(z).normalized()
    m = Matrix((x, y, z)).transposed().to_4x4()
    m.translation = Vector(origin)
    return m


def tube(points, radius_fn, sides=10, tip=False):
    path = G.curve(points, max(8, len(points) * 6))
    return G.sweep(path, lambda t: [(radius_fn(t) * math.cos(a), radius_fn(t) * math.sin(a))
                                    for a in [2 * math.pi * k / sides for k in range(sides)]], up=(0, 1, 0), tip=tip)


def local_leaf(origin, tip_dir, out_dir, length, width, **kw):
    return A.place(G.leaf(length, width, **kw), origin, tip_dir, out_dir)


# ------------------------------------------------------------------ short sword
def short_sword():
    """-> {material: Mesh} in local space; the guard sits at z 0."""
    edge = [(0.46, 0, -0.15), (0.50, 0, -1.6), (0.40, 0, -3.6), (0.18, 0, -5.2), (-0.06, 0, -5.95)]
    spine = [(-0.26, 0, -0.15), (-0.27, 0, -1.6), (-0.25, 0, -3.6), (-0.18, 0, -5.2), (-0.06, 0, -5.95)]
    blade = G.blade(G.curve(edge, 26), G.curve(spine, 26), thick=0.11, ridge_pos=0.62, nu=6,
                    thick_fn=lambda t: 0.12 * (1 - 0.7 * t) + 0.012)
    iron = []
    for s in (1, -1):                         # guard plates on both faces
        iron.append(local_leaf((0.10, 0.05 * s, 0.34), (0.05, 0, -1), (0, s, 0), 1.30, 0.95, thick=0.06, ridge=0.07,
                               profile=[(0, 0.6), (0.3, 1.0), (0.7, 0.6), (1.0, 0.0)], nu=6, nv=10))
    iron.append(tube([(-0.22, 0, 0.10), (-0.62, 0, 0.30), (-0.86, 0, 0.72), (-0.80, 0, 1.18)], lambda t: 0.13 * (1 - t) + 0.015, tip=True))
    iron.append(tube([(0.36, 0, 0.05), (0.66, 0, -0.10), (0.84, 0, -0.50)], lambda t: 0.10 * (1 - t) + 0.012, tip=True))
    iron.append(tube([(0.02, 0, 0.20), (0.02, 0, 0.75), (0.0, 0, 1.36)], lambda t: 0.085 + 0.02 * math.sin(t * math.pi * 5) ** 2))
    pommel = A.crystal_at((0.0, 0, 1.34), (0, 0, 1), 0.52, 0.13, seed=41, sides=5)
    return {'sword': blade, 'iron': G.merge(iron), 'crystal': pommel}


def short_swords(torso):
    """Two placed swords -> {material: [Mesh, ...]}; hilts cross over the small of the back."""
    out = {'sword': [], 'iron': [], 'crystal': []}
    local = short_sword()
    back = torso.point(180, 13.62, 0.0)
    for s, depth in ((1, 0.34), (-1, 0.50)):
        guard = Vector((0.30 * s, back.y + depth, 13.62))
        tip_dir = Vector((-0.70 * s, 0.10, -0.70))
        m = frame(guard, tip_dir, (0, 1, 0))
        if s < 0:
            m = m @ Matrix.Scale(-1, 4, Vector((1, 0, 0)))          # mirror so both edges face down
        for k, mesh in local.items():
            out[k].append(mesh.transformed(m))
    return out


# ------------------------------------------------------------------ greatsword
def greatsword():
    """-> {material: Mesh} in local space; the dragon head's eyes sit near z 0, the blade starts at z -0.8."""
    left = [(-0.60, 0, -0.70), (-0.88, 0, -2.3), (-0.80, 0, -6.0), (-0.56, 0, -9.4), (0.0, 0, -11.4)]
    right = [(0.60, 0, -0.70), (0.88, 0, -2.3), (0.80, 0, -6.0), (0.56, 0, -9.4), (0.0, 0, -11.4)]
    blade = G.blade(G.curve(left, 40), G.curve(right, 40), thick=0.26, ridge_pos=0.5, nu=10,
                    thick_fn=lambda t: 0.27 * (1 - 0.75 * t) + 0.015)
    iron = []
    # dragon skull: back of the head toward the grip, snout down the blade
    skull = [(0, 0, 1.25), (0, 0, 0.7), (0, 0, 0.0), (0, 0, -0.75), (0, 0, -1.35)]
    rad = [(0.0, 0.50, 0.34), (0.25, 0.80, 0.50), (0.5, 0.72, 0.48), (0.8, 0.46, 0.36), (1.0, 0.22, 0.20)]
    path = G.curve(skull, 24)

    def sec(t):
        rx = G.interp([(a, b) for a, b, _ in rad], t, True)
        ry = G.interp([(a, c) for a, _, c in rad], t, True)
        return [(ry * math.sin(a), rx * math.cos(a)) for a in [2 * math.pi * k / 14 for k in range(14)]]

    iron.append(G.sweep(path, sec, up=(0, 1, 0), tip=False))
    for s in (1, -1):
        # horns: from the back of the skull out and up along the grip (the sword's namesake)
        iron.append(tube([(0.48 * s, 0, 0.95), (1.05 * s, 0, 1.15), (1.50 * s, 0, 1.75), (1.62 * s, 0, 2.55), (1.38 * s, 0, 3.25)],
                         lambda t: 0.27 * (1 - t) ** 0.8 + 0.02, sides=10, tip=True))
        # cheek spikes and jaw fins
        iron.append(local_leaf((0.62 * s, 0, 0.10), (0.85 * s, 0, -0.55), (0, 1, 0), 1.25, 0.55, thick=0.12, ridge=0.08))
        iron.append(local_leaf((0.50 * s, 0, -0.75), (0.75 * s, 0, -0.65), (0, 1, 0), 0.95, 0.42, thick=0.10, ridge=0.07))
        for f in (1, -1):
            # brow ridges over the eyes, scales running down both faces of the blade
            iron.append(local_leaf((0.20 * s, 0.40 * f, 0.62), (0.55 * s, 0.1 * f, -0.75), (0.3 * s, f, 0.2), 0.85, 0.34,
                                   thick=0.07, ridge=0.08))
    for f in (1, -1):
        for z, ln, wd in ((-1.0, 2.6, 1.30), (-2.3, 2.4, 1.05), (-3.6, 2.2, 0.80)):
            iron.append(local_leaf((0, 0.10 * f, z), (0, 0, -1), (0, f, 0), ln, wd, thick=0.07, ridge=0.10, nu=8, nv=14,
                                   profile=[(0, 0.75), (0.2, 1.0), (0.55, 0.62), (1.0, 0.0)], notch=0.35))
    # grip with rings, pommel claw
    iron.append(tube([(0, 0, 1.15), (0, 0, 2.8), (0, 0, 4.45)], lambda t: 0.13 + 0.035 * math.sin(t * math.pi * 9) ** 2, sides=12))
    for k in range(3):
        a = 2 * math.pi * k / 3
        d = Vector((math.cos(a), math.sin(a), 0))
        iron.append(local_leaf(Vector((0, 0, 4.35)) + d * 0.12, d * 0.35 + Vector((0, 0, 1)), d, 0.80, 0.30, thick=0.05, ridge=0.06))
    crystal = []
    crystal.append(A.crystal_at((0, 0, 4.50), (0, 0, 1), 0.95, 0.22, seed=51))
    for s in (1, -1):
        for f in (1, -1):
            crystal.append(A.crystal_at((0.34 * s, 0.40 * f, 0.30), (0.3 * s, f, -0.2), 0.26, 0.09, seed=60 + s + f, sides=4))
    return {'sword': blade, 'iron': G.merge(iron), 'crystal': G.merge(crystal)}


def greatsword_on_back(torso):
    """-> {material: Mesh}: hilt over the right shoulder, the blade runs down across the back to the left hip."""
    back = torso.point(180, 17.3, 0.0)
    guard = Vector((-1.75, back.y + 0.62, 18.75))
    tip_dir = Vector((0.36, 0.035, -0.93))
    m = frame(guard, tip_dir, (0, 1, 0))
    return {k: mesh.transformed(m) for k, mesh in greatsword().items()}


def build(body, torso):
    parts = []
    ss = short_swords(torso)
    for k, name in (('sword', 'v13_shortsword_blade'), ('iron', 'v13_shortsword_hilt'), ('crystal', 'v13_shortsword_pommel')):
        p = A.Part(name, k, 30 if k != 'crystal' else 5)
        for mesh in ss[k]:
            p.add(mesh, ('bone', '下半身'))
        parts.append(p)
    gs = greatsword_on_back(torso)
    for k, name in (('sword', 'v13_greatsword_blade'), ('iron', 'v13_greatsword_guard'), ('crystal', 'v13_greatsword_crystal')):
        parts.append(A.Part(name, 'gs_' + k, 30 if k != 'crystal' else 5).add(gs[k], ('bone', '上半身2')))
    return parts
