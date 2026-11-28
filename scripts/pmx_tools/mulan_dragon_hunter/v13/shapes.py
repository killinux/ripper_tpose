"""v13 geometry kit: curves, sweeps, plates, crystals, wrapped ribbons.  Pure python + mathutils.

Everything returns a Mesh (verts / faces / per-vertex UVs).  UV convention for all parts:
u = across (0..1), v = along the part from its root (0) to its tip (1) - the textures are gradients / streaks in that
frame, so one small texture serves every part of a material.
"""
import math
import random

from mathutils import Matrix, Vector


# ------------------------------------------------------------------ small maths
def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def lerp(a, b, t):
    return a + (b - a) * t


def smooth(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


def interp(points, x, smooth_steps=False):
    """Piecewise interpolation through [(x0, y0), (x1, y1), ...] (x ascending); clamps outside."""
    if x <= points[0][0]:
        return points[0][1]
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        if x <= x1:
            t = (x - x0) / (x1 - x0) if x1 > x0 else 0.0
            if smooth_steps:
                t = smooth(t)
            return y0 + (y1 - y0) * t
    return points[-1][1]


# ------------------------------------------------------------------ mesh container
class Mesh:
    def __init__(self):
        self.v = []      # Vector
        self.f = []      # tuples of indices
        self.uv = []     # (u, v) per vertex

    def vert(self, co, uv=(0.0, 0.0)):
        self.v.append(Vector(co))
        self.uv.append((float(uv[0]), float(uv[1])))
        return len(self.v) - 1

    def face(self, *idx):
        idx = tuple(idx)
        if len(set(idx)) >= 3:
            self.f.append(idx)

    def extend(self, other):
        n = len(self.v)
        self.v += [Vector(p) for p in other.v]
        self.uv += list(other.uv)
        self.f += [tuple(i + n for i in f) for f in other.f]
        return self

    def transformed(self, m):
        out = Mesh()
        out.v = [m @ p for p in self.v]
        out.uv = list(self.uv)
        flip = m.to_3x3().determinant() < 0
        out.f = [tuple(reversed(f)) if flip else f for f in self.f]
        return out

    def mirrored_x(self):
        return self.transformed(Matrix.Scale(-1, 4, Vector((1, 0, 0))))

    def flipped(self):
        out = Mesh()
        out.v = [Vector(p) for p in self.v]
        out.uv = list(self.uv)
        out.f = [tuple(reversed(f)) for f in self.f]
        return out

    def map_uv(self, fn):
        self.uv = [fn(u, v) for u, v in self.uv]
        return self

    def to_object(self, name, smooth=True, auto_angle=None):
        import scene
        ob = scene.new_object(name, self.v, self.f, uvs=self.uv, smooth=smooth)
        if auto_angle is not None:
            scene.shade(ob, True, auto_angle)
        return ob


def merge(meshes):
    out = Mesh()
    for m in meshes:
        out.extend(m)
    return out


# ------------------------------------------------------------------ curves
def catmull(points, per_seg=8):
    """Centripetal Catmull-Rom through the points -> dense polyline (ends included)."""
    pts = [Vector(p) for p in points]
    if len(pts) < 3:
        out = []
        for i in range(per_seg + 1):
            out.append(pts[0].lerp(pts[-1], i / per_seg))
        return out
    ext = [pts[0] * 2 - pts[1]] + pts + [pts[-1] * 2 - pts[-2]]
    out = []
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        t0 = 0.0
        t1 = t0 + max((p1 - p0).length, 1e-6) ** 0.5
        t2 = t1 + max((p2 - p1).length, 1e-6) ** 0.5
        t3 = t2 + max((p3 - p2).length, 1e-6) ** 0.5
        for k in range(per_seg):
            t = t1 + (t2 - t1) * k / per_seg
            a1 = p0 * ((t1 - t) / (t1 - t0)) + p1 * ((t - t0) / (t1 - t0))
            a2 = p1 * ((t2 - t) / (t2 - t1)) + p2 * ((t - t1) / (t2 - t1))
            a3 = p2 * ((t3 - t) / (t3 - t2)) + p3 * ((t - t2) / (t3 - t2))
            b1 = a1 * ((t2 - t) / (t2 - t0)) + a2 * ((t - t0) / (t2 - t0))
            b2 = a2 * ((t3 - t) / (t3 - t1)) + a3 * ((t - t1) / (t3 - t1))
            out.append(b1 * ((t2 - t) / (t2 - t1)) + b2 * ((t - t1) / (t2 - t1)))
    out.append(pts[-1].copy())
    return out


def resample(path, n):
    """n points evenly spaced by arc length along a polyline."""
    path = [Vector(p) for p in path]
    d = [0.0]
    for a, b in zip(path, path[1:]):
        d.append(d[-1] + (b - a).length)
    total = d[-1]
    out = []
    j = 0
    for i in range(n):
        s = total * i / (n - 1)
        while j < len(d) - 2 and d[j + 1] < s:
            j += 1
        seg = d[j + 1] - d[j]
        t = (s - d[j]) / seg if seg > 1e-9 else 0.0
        out.append(path[j].lerp(path[j + 1], clamp(t)))
    return out


def curve(points, n, per_seg=10):
    return resample(catmull(points, per_seg), n)


def frames(path, up=(0, 0, 1)):
    """Rotation-minimising frames along a polyline -> [(T, N, B)], N starts as close to `up` as possible."""
    path = [Vector(p) for p in path]
    n = len(path)
    tans = []
    for i in range(n):
        a = path[max(i - 1, 0)]
        b = path[min(i + 1, n - 1)]
        t = (b - a)
        tans.append(t.normalized() if t.length > 1e-9 else Vector((0, 0, 1)))
    up = Vector(up).normalized()
    nrm = up - tans[0] * up.dot(tans[0])
    if nrm.length < 1e-4:
        nrm = Vector((1, 0, 0)) - tans[0] * tans[0].x
    nrm.normalize()
    out = []
    for i in range(n):
        t = tans[i]
        if i:
            # double reflection is overkill here: project the previous normal
            nrm = nrm - t * nrm.dot(t)
            if nrm.length < 1e-6:
                nrm = out[-1][1]
            nrm.normalize()
        out.append((t, nrm.copy(), t.cross(nrm).normalized()))
    return out


# ------------------------------------------------------------------ sections
def lens(n, width, top, bottom=None, power=1.0):
    """Closed 2D lens section: (a, b) points, a across (width), b up (top bulge) / down (bottom bulge)."""
    bottom = top if bottom is None else bottom
    out = []
    for k in range(n):
        ang = 2 * math.pi * k / n
        c, s = math.cos(ang), math.sin(ang)
        a = 0.5 * width * c
        b = (top if s >= 0 else bottom) * math.copysign(abs(s) ** power, s)
        out.append((a, b))
    return out


def diamond(width, top, bottom=None, ridge=0.5):
    """4-point section with a crisp ridge: left edge, top ridge, right edge, bottom ridge."""
    bottom = top if bottom is None else bottom
    x = (ridge - 0.5) * width
    return [(0.5 * width, 0.0), (x, top), (-0.5 * width, 0.0), (x, -bottom)]


# ------------------------------------------------------------------ sweeps
def sweep(path, section_fn, up=(0, 0, 1), cap_start=True, tip=True, twist_fn=None, v0=0.0, v1=1.0, frame_fn=None):
    """Sweep a closed section along a path.

    section_fn(t) -> [(a, b), ...] (same count for every t); a goes along the frame normal N, b along the binormal B.
    tip=True: the last ring collapses into one apex vertex.  frame_fn(i, T) -> N overrides the transported normal
    (e.g. the surface normal of what the strand lies on).
    """
    path = [Vector(p) for p in path]
    fr = frames(path, up)
    n = len(path)
    m = Mesh()
    rings = []
    count = None
    for i, p in enumerate(path):
        t = i / (n - 1)
        if tip and i == n - 1:
            rings.append([m.vert(p, (0.5, lerp(v0, v1, t)))])
            break
        sec = section_fn(t)
        count = len(sec)
        T, N, B = fr[i]
        if frame_fn is not None:
            N = Vector(frame_fn(i, T))
            N = (N - T * N.dot(T)).normalized()
            B = T.cross(N).normalized()
        if twist_fn is not None:
            ang = twist_fn(t)
            c, s = math.cos(ang), math.sin(ang)
            N, B = N * c + B * s, B * c - N * s
        ring = []
        for k in range(count + 1):          # seam vertex repeated for the UVs
            a, b = sec[k % count]
            ring.append(m.vert(p + N * a + B * b, (k / count, lerp(v0, v1, t))))
        rings.append(ring)
    for r0, r1 in zip(rings, rings[1:]):
        if len(r1) == 1:
            for k in range(count):
                m.face(r0[k], r0[k + 1], r1[0])
        else:
            for k in range(count):
                m.face(r0[k], r0[k + 1], r1[k + 1], r1[k])
    if cap_start:
        c = m.vert(path[0], (0.5, v0))
        r = rings[0]
        for k in range(count):
            m.face(r[k + 1], r[k], c)
    if not tip:
        c = m.vert(path[-1], (0.5, v1))
        r = rings[-1]
        for k in range(count):
            m.face(r[k], r[k + 1], c)
    return m


def strand(points, width, thick, n=28, ring=8, up=(0, 0, 1), root=0.35, belly=0.35, tip_pow=1.0, flat=0.35,
           frame_fn=None, twist=0.0, v0=0.0, v1=1.0):
    """A hair lock: lens section, narrow at the root, widest at `belly`, pointed tip."""
    path = curve(points, n)

    def w(t):
        if t < belly:
            return lerp(root, 1.0, smooth(t / belly))
        return max(1.0 - ((t - belly) / (1.0 - belly)) ** (1.6 * tip_pow), 0.02)

    def sec(t):
        k = w(t)
        return lens(ring, width * k, thick * (0.45 + 0.55 * k), thick * flat * (0.45 + 0.55 * k), power=0.8)

    tw = (lambda t: twist * t) if twist else None
    return sweep(path, sec, up=up, cap_start=True, tip=True, twist_fn=tw, frame_fn=frame_fn, v0=v0, v1=v1)


# ------------------------------------------------------------------ grids / plates
def grid(point_fn, nu, nv, uv_fn=None):
    """Single-sided grid surface: point_fn(u, v) with u, v in [0, 1]."""
    m = Mesh()
    idx = [[0] * (nv + 1) for _ in range(nu + 1)]
    for i in range(nu + 1):
        for j in range(nv + 1):
            u, v = i / nu, j / nv
            idx[i][j] = m.vert(point_fn(u, v), uv_fn(u, v) if uv_fn else (u, v))
    for i in range(nu):
        for j in range(nv):
            m.face(idx[i][j], idx[i + 1][j], idx[i + 1][j + 1], idx[i][j + 1])
    return m


def shell(outer_fn, inner_fn, nu, nv, uv_fn=None):
    """Closed plate between two surfaces that share (or nearly share) their border: outer_fn / inner_fn (u, v)."""
    a = grid(outer_fn, nu, nv, uv_fn)
    b = grid(inner_fn, nu, nv, uv_fn).flipped()
    m = Mesh()
    m.extend(a)
    off = len(a.v)
    m.extend(b)

    def ia(i, j):
        return i * (nv + 1) + j

    # stitch the border
    border = [(i, 0) for i in range(nu)] + [(nu, j) for j in range(nv)] + [(i, nv) for i in range(nu, 0, -1)] + \
             [(0, j) for j in range(nv, 0, -1)]
    for (i0, j0), (i1, j1) in zip(border, border[1:] + border[:1]):
        m.face(ia(i1, j1), ia(i0, j0), off + ia(i0, j0), off + ia(i1, j1))
    return m


def leaf(length, width, thick=0.05, ridge=0.08, cup=0.0, bend=0.0, profile=None, nu=8, nv=16, ridge_pos=0.5,
         notch=0.0, tip_curl=0.0):
    """A pointed armour scale lying in the local XZ plane: root at the origin, tip at -Z * length, face toward -Y.

    width profile along the length (0 root .. 1 tip) defaults to a shield: full by 25 %, tapering to a point.
    ridge = height of the central ridge, cup = the edges curl toward +Y (wraps what is underneath),
    bend = the whole plate bows outward (-Y) in the middle of its length, tip_curl = the tip flicks outward.
    """
    prof = profile or [(0.0, 0.62), (0.22, 1.0), (0.55, 0.86), (0.82, 0.48), (1.0, 0.0)]

    def half(v):
        w = 0.5 * width * interp(prof, v, smooth_steps=False)
        if notch:
            w *= 1.0 - notch * max(0.0, math.sin(v * math.pi * 3.0)) * (1.0 - v)
        return w

    def base(u, v):
        x = (u * 2 - 1) * half(v)
        y = cup * (u * 2 - 1) ** 2 * interp(prof, v) - bend * math.sin(v * math.pi) - tip_curl * v ** 3
        return x, y, -length * v

    def outer(u, v):
        x, y, z = base(u, v)
        d = abs(u - ridge_pos) / max(ridge_pos, 1 - ridge_pos)
        edge = min(1.0, min(v, 1 - v) * 6.0)           # the ridge fades into root and tip
        h = thick * (1 - d) ** 0.6 + ridge * (1 - d) ** 1.5 * (0.35 + 0.65 * edge)
        return Vector((x, y - h * (0.25 + 0.75 * min(1.0, (1 - v) * 4)), z))

    def inner(u, v):
        x, y, z = base(u, v)
        return Vector((x, y, z))

    return shell(outer, inner, nu, nv)


def crystal(length, radius, sides=6, tip=0.38, foot=0.12, seed=0, jitter=0.12, lean=(0.0, 0.0), squash=1.0,
            waist=0.86):
    """A faceted crystal growing along +Z from the origin: foot ring, shoulder ring, upper ring, off-centre apex."""
    rnd = random.Random(seed)
    m = Mesh()
    levels = [(0.0, 0.62), (foot, 1.0), (1.0 - tip, waist)]
    rings = []
    rot0 = rnd.uniform(0, math.pi)
    for li, (z, r) in enumerate(levels):
        ring = []
        for k in range(sides + 1):
            kk = k % sides
            rr = random.Random(seed * 131 + li * 17 + kk)
            ang = rot0 + 2 * math.pi * kk / sides + rr.uniform(-jitter, jitter)
            rad = radius * r * (1 + rr.uniform(-jitter, jitter))
            zz = length * z + (rr.uniform(-jitter, jitter) * length * 0.12 if li else 0.0)
            x = math.cos(ang) * rad + lean[0] * length * z ** 1.5
            y = math.sin(ang) * rad * squash + lean[1] * length * z ** 1.5
            ring.append(m.vert((x, y, zz), (k / sides, zz / length)))
        rings.append(ring)
    apex = m.vert((lean[0] * length + rnd.uniform(-0.25, 0.25) * radius, lean[1] * length + rnd.uniform(-0.25, 0.25) * radius * squash, length),
                  (0.5, 1.0))
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(sides):
            m.face(r0[k], r0[k + 1], r1[k + 1], r1[k])
    for k in range(sides):
        m.face(rings[-1][k], rings[-1][k + 1], apex)
    c = m.vert((0, 0, 0), (0.5, 0.0))
    for k in range(sides):
        m.face(rings[0][k + 1], rings[0][k], c)
    return m


def shard(length, radius, sides=5, seed=0, jitter=0.15, squash=0.7, tip=0.34, lean=(0.0, 0.0), strips=6, **_ignored):
    """A crystal shard growing along +Z from the origin (初代 / v14; the official art's crystals): an irregular,
    flattened prism whose top is cut by planes into a chisel point (the apex pulled toward one corner, the corners
    next to it raised), every facet with its OWN vertices and its own UV strip - facet k uses strip k of `strips`
    across u, v = height (0 foot .. 1 apex) - so a strip texture shades the facets differently (mats.tex_crystal)."""
    rnd = random.Random(seed)
    rot0 = rnd.uniform(0, 2 * math.pi)
    angs = sorted(rot0 + 2 * math.pi * k / sides + rnd.uniform(-0.35, 0.35) * math.pi / sides for k in range(sides))
    rads = [radius * (1 + rnd.uniform(-jitter, jitter)) for _ in range(sides)]

    def ring(z, scale):
        f = (z / length) ** 1.5
        return [Vector((math.cos(a) * r * scale + lean[0] * length * f,
                        math.sin(a) * r * scale * squash + lean[1] * length * f, z)) for a, r in zip(angs, rads)]

    foot = ring(0.0, 0.70)
    shoulder = ring(length * 0.14, 1.0)
    upper = ring(length * (1 - tip) + rnd.uniform(-0.04, 0.04) * length, 0.90)
    kmax = rnd.randrange(sides)
    for k in range(sides):                     # the corners next to the apex rise: long steep facets on that side
        d = min((k - kmax) % sides, (kmax - k) % sides)
        upper[k].z += length * tip * (0.40 if d == 0 else 0.18 if d == 1 else 0.0)
    axis_top = Vector((lean[0] * length, lean[1] * length, length))
    apex = upper[kmax].lerp(axis_top, 0.55)
    apex.z = length
    m = Mesh()

    def su(k, s):
        return ((k % strips) + 0.04 + 0.92 * s) / strips

    for k in range(sides):
        k2 = (k + 1) % sides
        vs = []
        for rg in (foot, shoulder, upper):
            for s, kk in ((0.0, k), (1.0, k2)):
                vs.append(m.vert(rg[kk], (su(k, s), 0.86 * rg[kk].z / length)))
        m.face(vs[0], vs[1], vs[3], vs[2])
        m.face(vs[2], vs[3], vs[5], vs[4])
        a = m.vert(upper[k], (su(k, 0.0), 0.86 * upper[k].z / length))
        b = m.vert(upper[k2], (su(k, 1.0), 0.86 * upper[k2].z / length))
        c = m.vert(apex, (su(k, 0.5), 1.0))
        m.face(a, b, c)
    cb = m.vert((0, 0, 0), (su(sides, 0.5), 0.0))
    ring0 = [m.vert(p, (su(sides, 0.5), 0.0)) for p in foot]
    for k in range(sides):
        m.face(ring0[(k + 1) % sides], ring0[k], cb)
    return m


def blade(lead, trail, thick=0.08, ridge_pos=0.4, nu=6, push=None, thick_fn=None):
    """A blade between two edge polylines (same length, both ending at the tip): diamond section with a ridge.

    lead / trail: lists of points from the base (index 0) to the tip.  push(p) -> p lets the caller keep the surface
    outside a body.  UV: u 0 = leading edge .. 1 = trailing edge, v along.
    """
    n = len(lead)
    lead = [Vector(p) for p in lead]
    trail = [Vector(p) for p in trail]

    def mid(u, j):
        p = lead[j].lerp(trail[j], u)
        return push(p) if push else p

    def nrm(u, j):
        j0, j1 = max(j - 1, 0), min(j + 1, n - 1)
        along = mid(u, j1) - mid(u, j0)
        across = mid(min(u + 0.05, 1), j) - mid(max(u - 0.05, 0), j)
        v = across.cross(along)
        return v.normalized() if v.length > 1e-9 else Vector((1, 0, 0))

    def prof(u):
        return (u / ridge_pos) if u < ridge_pos else ((1 - u) / (1 - ridge_pos))

    def th(j):
        t = j / (n - 1)
        return (thick_fn(t) if thick_fn else thick * (1 - 0.8 * t))

    def outer(u, v):
        j = int(round(v * (n - 1)))
        return mid(u, j) + nrm(u, j) * (0.5 * th(j) * prof(u))

    def inner(u, v):
        j = int(round(v * (n - 1)))
        return mid(u, j) - nrm(u, j) * (0.5 * th(j) * prof(u))

    return shell(outer, inner, nu, n - 1)
