# Cards: a part cut straight out of a reference picture.
# The picture's mask gives the outline (its signed distance is the field that a triangulated rectangle is cut by, with
# the refinement of v3/skinshell so points and notches stay crisp), the picture itself is the texture, and the card
# gets a rounded thickness (thin at the outline, full after `bevel` cm) on both faces plus a rim.
# A card is built in its own frame - a = picture right, b = picture up, c = towards the viewer of the picture, in cm -
# and then placed on the model with place() / place2().
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "v3"))
import geo  # noqa: E402
import skinshell as S  # noqa: E402
from geo import Part, unit  # noqa: E402

import img as IM  # noqa: E402


class Flat:
    """a triangulated rectangle in the plane c = 0, standing in for a skin so skinshell.Work can refine it"""

    def __init__(self, a0, b0, a1, b1, h):
        nx = max(int(np.ceil((a1 - a0) / h)), 1)
        ny = max(int(np.ceil((b1 - b0) / h)), 1)
        xs, ys = np.linspace(a0, a1, nx + 1), np.linspace(b0, b1, ny + 1)
        gx, gy = np.meshgrid(xs, ys)
        self.P = np.stack([gx.ravel(), gy.ravel(), np.zeros(gx.size)], 1)
        self.N = np.tile(np.array([0.0, 0.0, 1.0]), (len(self.P), 1))
        idx = np.arange(gx.size).reshape(ny + 1, nx + 1)
        q00, q10, q11, q01 = idx[:-1, :-1].ravel(), idx[:-1, 1:].ravel(), idx[1:, 1:].ravel(), idx[1:, :-1].ravel()
        self.F = np.concatenate([np.stack([q00, q10, q11], 1), np.stack([q00, q11, q01], 1)])     # cross = +c
        self.W = [[(0, 1.0)]] * len(self.P)


class Sheet:
    """A Patch laid on a card plane.  origin_px (crop px) is the card's (0, 0); cm_per_px its scale; `up` = the
    picture direction (x right, y down) that becomes the card's +b (default: straight up; give e.g. knee -> hip to
    stand a tilted leg upright); stretch_a widens the card's a axis (for a part seen at an angle);
    valid = the pixels of the mask that really show the part (the rest of the mask is filled in)."""

    def __init__(self, patch, origin_px, cm_per_px, stretch_a=1.0, K=64, tex_scale=1.0, up=(0.0, -1.0), valid=None):
        self.patch, self.o, self.s, self.sa = patch, (float(origin_px[0]), float(origin_px[1])), float(cm_per_px), float(stretch_a)
        u = np.asarray(up, float)
        self.u = u / np.linalg.norm(u)
        self.r = np.array([-self.u[1], self.u[0]])  # picture-right for an upright picture
        self.sd = patch.sdf(K)                      # crop px, positive inside
        ys, xs = np.nonzero(patch.mask)
        if not len(xs):
            raise ValueError("empty mask")
        k = patch.k
        self.px_pts = np.stack([(xs + 0.5 + patch.x0) / k, (ys + 0.5 + patch.y0) / k], 1)[::max(len(xs) // 20000, 1)]
        self.tex = patch.texture(valid=valid)
        if tex_scale != 1.0:
            h, w = self.tex.shape[:2]
            im = Image.fromarray((np.clip(self.tex, 0, 1) * 255 + 0.5).astype(np.uint8))
            im = im.resize((max(int(w * tex_scale), 2), max(int(h * tex_scale), 2)), Image.LANCZOS)
            self.tex = np.asarray(im, np.float32) / 255
        self.rect = None                            # (x, y, w, h) in an atlas, set by Atlas.add

    def px(self, a, b):
        ra, rb = np.asarray(a, float) / (self.s * self.sa), np.asarray(b, float) / self.s
        return self.o[0] + self.r[0] * ra + self.u[0] * rb, self.o[1] + self.r[1] * ra + self.u[1] * rb

    def cm(self, x, y):
        dx, dy = np.asarray(x, float) - self.o[0], np.asarray(y, float) - self.o[1]
        return (dx * self.r[0] + dy * self.r[1]) * self.s * self.sa, (dx * self.u[0] + dy * self.u[1]) * self.s

    def field(self, a, b):
        """signed distance to the outline in cm (positive inside)"""
        x, y = self.px(a, b)
        lx, ly = self.patch.to_local(x, y)
        h, w = self.sd.shape
        f = IM.bilinear(self.sd, lx, ly) * self.s
        return np.where((lx < 1) | (ly < 1) | (lx > w - 1) | (ly > h - 1), -1.0, f)

    def box_cm(self, margin=0.5):
        a, b = self.cm(self.px_pts[:, 0], self.px_pts[:, 1])
        return float(a.min()) - margin, float(b.min()) - margin, float(a.max()) + margin, float(b.max()) + margin

    def uv01(self, a, b):
        """position inside the patch's texture, 0..1"""
        x, y = self.px(a, b)
        lx, ly = self.patch.to_local(x, y)
        h, w = self.patch.shape
        return np.stack([lx / w, ly / h], -1)


def round_profile(d, half, bevel):
    """half thickness at distance d (cm) inside the outline: a quarter circle over `bevel` cm, then flat; odd in d"""
    s = np.clip(np.abs(d) / max(bevel, 1e-6), 0, 1)
    return np.sign(d) * half * np.sqrt(np.clip(1 - (1 - s) ** 2, 0, 1))


def card(sheet, half=0.3, bevel=0.3, edge=0.06, h0=1.2, h_fine=0.3, back=1.0, profile=None, dome=0.0, dome_len=2.5,
         zone_h=None):
    """Part in the card frame (cm).  half = half thickness in the flat middle; bevel = width of the rounded border;
    edge = half thickness left at the outline; back = thickness of the back face relative to the front (0 = a flat
    back); dome = extra cm of bulge towards the viewer (0 at the outline, growing with the distance from it over about
    dome_len cm) - give zone_h then, the triangle size inside the bulging zone.
    h0 = triangle size of the flat middle, h_fine = of the triangles the outline runs through (the grid halves:
    h0, h0/2, h0/4 ... - the largest size whose diagonal is under h_fine is taken)."""
    box = sheet.box_cm(margin=h0 * 0.25)
    wk = S.Work(Flat(*box, h0))

    def f_of(P):
        return sheet.field(P[:, 0], P[:, 1])

    def tri_size(P, T):
        return np.stack([np.linalg.norm(P[T[:, 0]] - P[T[:, 1]], axis=1), np.linalg.norm(P[T[:, 1]] - P[T[:, 2]], axis=1),
                         np.linalg.norm(P[T[:, 2]] - P[T[:, 0]], axis=1)], 1).max(1)

    reach = max(bevel, 2.0 * dome_len if dome > 0 else 0.0)

    def zone(P, C, T):
        ft = f_of(P)[T]
        size = tri_size(P, T)
        return (ft.max(1) > -size) & (ft.min(1) < reach)

    def straddle(P, C, T):
        ft = f_of(P)[T]
        return (ft.max(1) > 0) & (ft.min(1) < 0)

    if zone_h:
        wk.refine(zone, zone_h, levels=6)
    wk.refine(straddle, h_fine, levels=7)
    P0 = np.array(wk.P)
    f0 = f_of(P0)
    prof = profile or round_profile
    t0 = prof(f0, half, bevel)
    if dome > 0:
        t0 = t0 + np.sign(f0) * dome * (1 - np.exp(-np.abs(f0) / dome_len))
    # hanging points (a refined triangle next to a coarse one) must lie ON the coarse edge, or the surface cracks
    edges = set()
    for a, b, c in wk.T:
        for u, v in ((a, b), (b, c), (c, a)):
            edges.add((u, v) if u < v else (v, u))
    stack = [e for e in edges if e in wk.mid]
    while stack:
        u, v = stack.pop()
        m = wk.mid.get((u, v) if u < v else (v, u))
        if m is None:
            continue
        t0[m] = (t0[u] + t0[v]) / 2
        stack += [(u, m), (m, v)]
    wk.C["t"] = [float(x) for x in t0]                 # carried linearly to the cut points
    P = np.array(wk.P)
    fl = list(f_of(P))
    cut_cache = {}

    def cut(a, b):
        key = (a, b) if a < b else (b, a)
        if key in cut_cache:
            return cut_cache[key]
        fa, fb = fl[a], fl[b]
        t = float(np.clip(fa / (fa - fb), 1e-4, 1 - 1e-4))
        if abs(t - 0.5) < 1e-7:
            t = 0.5 + 1e-6
        v = wk.edge_point(a, b, t)
        fl.append(0.0)
        cut_cache[key] = v
        return v

    tris, iso = [], []
    for a, b, c in wk.T:
        ins = [fl[a] > 0, fl[b] > 0, fl[c] > 0]
        k = sum(ins)
        if k == 3:
            tris.append((a, b, c))
        elif k == 0:
            continue
        else:
            vs = [a, b, c]
            while not (ins[0] and not ins[2]) and not (k == 1 and ins[0] and not ins[1] and not ins[2]):
                vs = vs[1:] + vs[:1]
                ins = ins[1:] + ins[:1]
            if k == 1:
                p, q, r = vs
                pq, pr = cut(p, q), cut(p, r)
                tris.append((p, pq, pr))
                iso.append((pq, pr, p))
            else:
                p, q, r = vs
                qr, pr = cut(q, r), cut(p, r)
                tris.append((p, q, qr))
                tris.append((p, qr, pr))
                iso.append((qr, pr, p))
    part = Part()
    if not tris:
        return part
    P = np.array(wk.P)
    T = np.array(wk.C["t"])
    used = sorted({v for t in tris for v in t})
    loc = {v: i for i, v in enumerate(used)}
    Pu = P[used]
    tu = np.maximum(T[used], edge)
    uv = sheet.uv01(Pu[:, 0], Pu[:, 1])
    w = [(0, 1.0)]
    front = Part()
    for i in range(len(used)):
        front.vert((Pu[i, 0], Pu[i, 1], tu[i]), (0, 0, 1), uv[i], w)
    for a, b, c in tris:
        front.tri(loc[a], loc[b], loc[c])
    front.smooth_normals()
    part.add(front)
    n_front = len(front.P)
    for i in range(len(used)):                       # back face: mirrored through the card plane
        n = front.N[i]
        part.vert((Pu[i, 0], Pu[i, 1], -tu[i] * back if back > 0 else -edge), (n[0], n[1], -n[2]) if back > 0 else (0, 0, -1),
                  uv[i], w)
    for a, b, c in tris:
        part.tri(n_front + loc[a], n_front + loc[c], n_front + loc[b])
    for a, b, p in iso:                              # rim between the two faces along the outline
        e = P[b] - P[a]
        o = (P[a] + P[b]) / 2 - P[p]
        o = o - e * (float(o @ e) / max(float(e @ e), 1e-12))
        o[2] = 0.0
        o = unit(o)
        ia, ib = loc[a], loc[b]
        fa, fb = part.P[ia], part.P[ib]
        ba, bb = part.P[n_front + ia], part.P[n_front + ib]
        if np.linalg.norm(fa - ba) < 1e-5 and np.linalg.norm(fb - bb) < 1e-5:
            continue
        part.flat_quad(fa, fb, bb, ba, uv[ia], uv[ib], uv[ib], uv[ia], w, out_hint=o)
    part.sheet = sheet
    return part


def place(part, O, A, B, C):
    """card frame -> model: p = O + A a + B b + C c (A, B, C orthonormal, any handedness)"""
    R = np.stack([unit(A), unit(B), unit(C)], 1)
    out = Part().add(part, R, np.asarray(O, float))
    out.sheet = getattr(part, "sheet", None)
    return out


def frame_facing(A, facing, lean=0.0):
    """(A, B, C) for a card whose picture-right runs along A (3D) and which faces `facing` (the viewer's side),
    in MMD's left-handed axes: B = A x C.  lean (degrees) tips the top of the card away from the viewer."""
    A = unit(A)
    C = np.asarray(facing, float)
    C = unit(C - A * float(C @ A))
    B = np.cross(A, C)
    if lean:
        R = geo.rot_axis(A, lean)
        B2, C2 = R @ B, R @ C
        if float(B2 @ C) > 0:                        # the top must tip AWAY from the viewer
            R = geo.rot_axis(A, -lean)
            B2, C2 = R @ B, R @ C
        B, C = B2, C2
    return A, B, C


def bend(part, fn):
    """move every vertex of a card (still in its own frame) through fn(p) -> p'; smooth normals are rebuilt"""
    sheet = getattr(part, "sheet", None)
    geo.warp(part, fn, facet=False)
    part.sheet = sheet
    return part


def roll(radius, axis="b", centre=0.0):
    """bend function: wrap the card round a cylinder of the given radius whose axis runs along b (or a), touching the
    card at a = centre (or b = centre), bulging TOWARDS the viewer (the edges fall back)"""
    def fn(p):
        a, b, c = p
        if axis == "b":
            ang = (a - centre) / radius
            r = radius + c
            return np.array([centre + r * np.sin(ang), b, r * np.cos(ang) - radius])
        ang = (b - centre) / radius
        r = radius + c
        return np.array([a, centre + r * np.sin(ang), r * np.cos(ang) - radius])
    return fn


class Atlas:
    """Shelf packing of the cards' textures into one image of a fixed size (so a card's uv is final the moment its
    sheet is added): uv of a card = its 0..1 patch uv squeezed into its rectangle."""

    def __init__(self, width=2048, height=2048, gap=8):
        self.width, self.height, self.gap = width, height, gap
        self.items = []
        self.x = self.y = self.row_h = 0

    def add(self, sheet):
        h, w = sheet.tex.shape[:2]
        if w > self.width:
            raise ValueError("texture %d px wider than the atlas" % w)
        if self.x + w > self.width:
            self.x, self.y, self.row_h = 0, self.y + self.row_h + self.gap, 0
        if self.y + h > self.height:
            raise ValueError("atlas %dx%d is full" % (self.width, self.height))
        sheet.rect = (self.x, self.y, w, h)
        self.items.append(sheet)
        self.x += w + self.gap
        self.row_h = max(self.row_h, h)
        return sheet

    def map_uv(self, part, sheet=None):
        """patch uv (0..1) -> atlas uv (adds the sheet to the atlas if it is not in yet)"""
        sheet = sheet or part.sheet
        if sheet.rect is None:
            self.add(sheet)
        x, y, w, h = sheet.rect
        part.UV = [((x + u * w) / self.width, (y + v * h) / self.height) for u, v in part.UV]
        return part

    def save(self, path, fill=(0.2, 0.1, 0.08)):
        out = np.empty((self.height, self.width, 3), np.float32)
        out[:] = np.array(fill, np.float32)
        for s in self.items:
            x, y, w, h = s.rect
            out[y:y + h, x:x + w] = s.tex
        IM.save_rgb(path, out)
        return self.y + self.row_h
