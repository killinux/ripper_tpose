"""v13 armour kit: the body as data (skin weights, surfaces), parts made of pieces with their own binding,
wrapped plates / leaves / crystals placed on body surfaces, skin shells (tight garments copied from the skin).

Binding of a piece:
  ('bone', name)   every vertex follows one bone
  ('point', p)     every vertex gets the skin weights found at p -> the piece moves rigidly with that spot of skin
                   (the base body deforms through ROE twist bones, so "the thigh bone" is not one bone)
  ('skin', None)   every vertex takes the weights of the skin under it -> deforms like the skin (sleeves, garments)
  ('given', None)  the Mesh carries per-vertex weights itself (skin shells)
"""
import math

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

import shapes as G
from surf import Cylinder

SKIP_GROUPS = ('mmd_edge_scale', 'mmd_vertex_order')


class Body:
    def __init__(self, arm, ob):
        self.arm, self.ob = arm, ob
        me = ob.data
        mw = ob.matrix_world
        self.co = [mw @ v.co for v in me.vertices]
        n3 = mw.to_3x3()
        self.no = [(n3 @ v.normal).normalized() for v in me.vertices]
        self.polys = [tuple(p.vertices) for p in me.polygons]
        self.poly_mat = [p.material_index for p in me.polygons]
        self.mat_names = [m.name if m else '' for m in me.materials]
        self.bvh = BVHTree.FromPolygons(self.co, self.polys, epsilon=0.0)
        names = {g.index: g.name for g in ob.vertex_groups}
        self.w = []
        for v in me.vertices:
            d = {}
            for g in v.groups:
                nm = names[g.group]
                if nm not in SKIP_GROUPS and g.weight > 1e-4:
                    d[nm] = g.weight
            self.w.append(d)
        self.covered = set()          # skin vertices lying well inside a tight garment (see skin_shell / strip_covered)
        self.face_bone = []
        for p in self.polys:
            acc = {}
            for i in p:
                for k, v in self.w[i].items():
                    acc[k] = acc.get(k, 0.0) + v
            self.face_bone.append(max(acc, key=acc.get) if acc else '')

    def bone(self, name, tail=False):
        b = self.arm.data.bones[name]
        return self.arm.matrix_world @ (b.tail_local if tail else b.head_local)

    def weights_at(self, p, top=4):
        loc, _n, idx, _d = self.bvh.find_nearest(Vector(p))
        if idx is None:
            return {}
        vs = self.polys[idx]
        # inverse-distance blend of the face's corners (the faces are small)
        acc = {}
        tot = 0.0
        for i in vs:
            k = 1.0 / max((self.co[i] - loc).length, 1e-4)
            tot += k
            for b, w in self.w[i].items():
                acc[b] = acc.get(b, 0.0) + w * k
        items = sorted(acc.items(), key=lambda kv: -kv[1])[:top]
        s = sum(w for _, w in items) or 1.0
        del tot
        return {b: w / s for b, w in items}

    def nearest(self, p):
        loc, n, _i, _d = self.bvh.find_nearest(Vector(p))
        return loc, n

    def cylinder(self, origin, axis, front, h0, h1, far=3.0, keep=None, **kw):
        """Cylinder surface; keep(bone name, loc) -> False rejects a hit (filled from its neighbours)."""
        inv = None
        if keep is not None:
            fb = self.face_bone
            inv = lambda loc, idx: not keep(fb[idx], loc)       # noqa: E731
        return Cylinder(self.bvh, origin, axis, front, h0, h1, far=far, invalid=inv, **kw)


# ------------------------------------------------------------------ parts
class Part:
    def __init__(self, name, material, angle=35):
        self.name, self.material, self.angle = name, material, angle
        self.pieces = []           # (Mesh, bind)

    def add(self, mesh, bind):
        if mesh is not None and mesh.v:
            self.pieces.append((mesh, bind))
        return self

    def add_lr(self, mesh, bind):
        """The piece and its mirror image (binding mirrored too)."""
        self.add(mesh, bind)
        self.add(mesh.mirrored_x(), mirror_bind(bind))
        return self

    def count(self):
        return sum(len(m.v) for m, _ in self.pieces), sum(len(m.f) for m, _ in self.pieces)


def mirror_name(n):
    for a, b in (('.L', '.R'), ('_L', '_R'), ('L ', 'R ')):
        if n.endswith(a):
            return n[:-len(a)] + b
        if n.endswith(b):
            return n[:-len(b)] + a
        if a == 'L ' and n.startswith(a):
            return b + n[len(a):]
        if a == 'L ' and n.startswith(b):
            return a + n[len(b):]
    return n


def mirror_bind(bind):
    kind, val = bind
    if kind == 'bone':
        return ('bone', mirror_name(val))
    if kind == 'point':
        v = Vector(val)
        return ('point', Vector((-v.x, v.y, v.z)))
    return bind


def make_object(part, body, material):
    """Blender object for a Part: merged mesh, vertex groups from the pieces' bindings, armature modifier."""
    mesh = G.Mesh()
    weights = []
    for m, (kind, val) in part.pieces:
        if kind == 'bone':
            w = [{val: 1.0}] * len(m.v)
        elif kind == 'point':
            d = body.weights_at(val)
            w = [d] * len(m.v)
        elif kind == 'skin':
            w = [body.weights_at(p) for p in m.v]
        elif kind == 'given':
            w = list(m.w)
        else:
            raise ValueError(kind)
        mesh.extend(m)
        weights += w
    ob = mesh.to_object(part.name, smooth=True, auto_angle=part.angle)
    ob.data.materials.append(material)
    groups = {}
    for i, d in enumerate(weights):
        for b, w in d.items():
            groups.setdefault(b, []).append((i, w))
    for b, pairs in groups.items():
        if b not in body.arm.data.bones:
            print('WARN no bone', b, 'for', part.name)
            continue
        vg = ob.vertex_groups.new(name=b)
        for i, w in pairs:
            vg.add([i], w, 'REPLACE')
    ob.parent = body.arm
    ob.matrix_parent_inverse = body.arm.matrix_world.inverted()
    mod = ob.modifiers.new('Armature', 'ARMATURE')     # NOT the mmd override name: see finish.py
    mod.object = body.arm
    return ob


# ------------------------------------------------------------------ placing
def place(mesh, origin, tip_dir, out_dir):
    """leaf-style part (root at 0, tip along -Z, face toward -Y) -> at origin, pointing along tip_dir."""
    z = -Vector(tip_dir).normalized()
    y = -Vector(out_dir)
    y = (y - z * y.dot(z))
    if y.length < 1e-6:
        y = Vector((0, 1, 0)) - z * z.y
    y.normalize()
    x = y.cross(z).normalized()
    m = Matrix((x, y, z)).transposed().to_4x4()
    m.translation = Vector(origin)
    return mesh.transformed(m)


def place_up(mesh, origin, up_dir, side=(1, 0, 0)):
    """crystal-style part (grows along +Z) -> at origin, growing along up_dir."""
    z = Vector(up_dir).normalized()
    x = Vector(side)
    x = (x - z * x.dot(z))
    if x.length < 1e-6:
        x = Vector((0, 1, 0)) - z * z.y
    x.normalize()
    y = z.cross(x).normalized()
    m = Matrix((x, y, z)).transposed().to_4x4()
    m.translation = Vector(origin)
    return mesh.transformed(m)


def fn(points_or_fn):
    """Edge description -> callable(theta): a number, a callable, or [(theta, h), ...] control points."""
    if callable(points_or_fn):
        return points_or_fn
    if isinstance(points_or_fn, (int, float)):
        return lambda th, v=float(points_or_fn): v
    pts = list(points_or_fn)
    return lambda th: G.interp(pts, th)


def wrap(cyl, th0, th1, low, high, off=0.04, thick=0.06, cols=48, rows=6, bevel=4.0, off_fn=None, inner_off=None,
         closed=False, uv_scale=(1.0, 1.0)):
    """A plate lying on a Cylinder surface between theta th0..th1 and the edge curves low / high (h by theta).

    Thick in the middle, thin at its rim (bevel = how fast it thickens from the edges, in plate widths)."""
    lo, hi = fn(low), fn(high)

    def base(th, v):
        return off + (off_fn(th, v) if off_fn else 0.0)

    def outer(u, v):
        th = G.lerp(th0, th1, u)
        b = min(1.0, min(v, 1 - v) * bevel)
        if not closed:
            b = min(b, min(u, 1 - u) * bevel * max(1.0, abs(th1 - th0) / 40.0))
        return cyl.point(th, G.lerp(lo(th), hi(th), v), base(th, v) + thick * b ** 0.5)

    def inner(u, v):
        th = G.lerp(th0, th1, u)
        return cyl.point(th, G.lerp(lo(th), hi(th), v), (inner_off if inner_off is not None else base(th, v) - 0.03))

    return G.shell(outer, inner, cols, rows, uv_fn=lambda u, v: (v * uv_scale[0], 0.3 + 0.4 * ((u * uv_scale[1]) % 1.0)))


def leaf_on(cyl, th, h, length, width, tilt=10.0, off=0.03, up=False, yaw=0.0, **kw):
    """A scale rooted on the surface at (theta, h), pointing along the axis (or against it: up=True),
    lifted `tilt` degrees off the surface, turned `yaw` degrees round the surface normal."""
    p = cyl.point(th, h, off)
    n = cyl.normal(th, h)
    a = -cyl.a if up else cyl.a
    a = (a - n * a.dot(n)).normalized()
    if yaw:
        side = n.cross(a)
        y = math.radians(yaw)
        a = a * math.cos(y) + side * math.sin(y)
    t = math.radians(tilt)
    tip_dir = a * math.cos(t) + n * math.sin(t)
    out_dir = n * math.cos(t) - a * math.sin(t)
    return place(G.leaf(length, width, **kw), p, tip_dir, out_dir), p


CRYSTAL_SHAPE = 'prism'          # 'shard' (初代 / v14): faceted shards with a chisel tip, see shapes.shard


def crystal_at(p, direction, length, radius, seed=0, **kw):
    d = Vector(direction).normalized()
    side = Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))
    if CRYSTAL_SHAPE == 'shard':
        mesh = G.shard(length, radius, seed=seed, **{k: v for k, v in kw.items() if k in ('sides', 'squash', 'lean', 'jitter')})
    else:
        mesh = G.crystal(length, radius, seed=seed, **kw)
    return place_up(mesh, Vector(p) - d * (0.12 * length), d, side)


def clip(m, f):
    """Cut a skin copy along f(p) = 0 and drop the side where f > 0 (new vertices get blended weights / normals)."""
    vals = [f(p) for p in m.v]
    cache = {}

    def cross(i, j):
        key = (i, j) if i < j else (j, i)
        if key in cache:
            return cache[key]
        a, b = vals[i], vals[j]
        t = a / (a - b)
        idx = m.vert(m.v[i].lerp(m.v[j], t), (m.uv[i][0] + (m.uv[j][0] - m.uv[i][0]) * t, m.uv[i][1] + (m.uv[j][1] - m.uv[i][1]) * t))
        d = {}
        for src, k in ((m.w[i], 1 - t), (m.w[j], t)):
            for b_, w_ in src.items():
                d[b_] = d.get(b_, 0.0) + w_ * k
        m.w.append(d)
        nn = m.n[i].lerp(m.n[j], t)
        m.n.append(nn.normalized() if nn.length > 1e-9 else m.n[i])
        vals.append(0.0)
        cache[key] = idx
        return idx

    faces = []
    for face in m.f:
        inside = [vals[i] <= 0 for i in face]
        if all(inside):
            faces.append(face)
            continue
        if not any(inside):
            continue
        poly = []
        n = len(face)
        for k in range(n):
            i, j = face[k], face[(k + 1) % n]
            if vals[i] <= 0:
                poly.append(i)
            if (vals[i] <= 0) != (vals[j] <= 0):
                poly.append(cross(i, j))
        if len(set(poly)) >= 3:
            faces.append(tuple(poly))
    m.f = faces
    return m


def strip_covered(body):
    """Delete the skin faces that lie wholly under tight garments (a skin copy 2 mm above the skin flickers in MMD)."""
    import bmesh
    me = body.ob.data
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    faces = [f for f in bm.faces if all(v.index in body.covered for v in f.verts)]
    bmesh.ops.delete(bm, geom=faces, context='FACES')
    loose = [v for v in bm.verts if not v.link_faces]
    bmesh.ops.delete(bm, geom=loose, context='VERTS')
    bm.to_mesh(me)
    bm.free()
    return len(faces)


def skin_shell(body, keep, offset, uv_fn=None, cuts=(), hide_skin=0.06):
    """Copy the skin faces whose vertices all pass keep(co, weights, index), cut the copy cleanly along each
    cuts[k](p) = 0 (the side with f > 0 goes; evaluated on the skin itself) and lift it by `offset`.

    keep is the coarse choice (take generously), cuts make the visible edges straight / smooth.
    Returns a Mesh with .w (per-vertex weights) for the 'given' binding."""
    ok = [keep(body.co[i], body.w[i], i) for i in range(len(body.co))]
    m = G.Mesh()
    m.w, m.n = [], []
    index = {}
    for fi, vs in enumerate(body.polys):
        if not all(ok[i] for i in vs):
            continue
        ids = []
        for i in vs:
            if i not in index:
                index[i] = m.vert(body.co[i], uv_fn(body.co[i]) if uv_fn else (0.5, 0.5))
                m.w.append(dict(body.w[i]))
                m.n.append(body.no[i])
            ids.append(index[i])
        m.face(*ids)
    if hide_skin:
        for i in index:
            if all(f(body.co[i]) < -hide_skin for f in cuts):
                body.covered.add(i)
    for f in cuts:
        clip(m, f)
    for i, p in enumerate(m.v):
        m.v[i] = p + m.n[i] * (offset(p) if callable(offset) else offset)
    return m
