# 花木兰·水晶猎龙者 仿制 v12: every armour part takes its OUTLINE and its TEXTURE from the MS移植 #44 preview pictures
# (v11 had the right list of parts but shapes of my own; the user: "并不还原，我说了，重新做").
# Base = Inase a08 nude + Eve's ponytail (build\b3_cut.pmx, as for v11).
#   python build_v12.py <base.pmx> <out.pmx> --ref <dir with ms44_N_crop.png> --ref-hi <dir with the upscaled ms44_N.png>
#                       [--stages crown,...] [--skip ...] [--debug <dir>] [--sword back|hand|none]
# Picture coordinates everywhere below are CROP pixels of the named preview (U = ms44_1 upper body, F2 = ms44_2 front,
# F = ms44_3 front full body, B = ms44_4 back).
import argparse
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "v3"))
import geo  # noqa: E402
import textures as TX  # noqa: E402
from geo import L, Part  # noqa: E402

import card as C  # noqa: E402
import img as IM  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
ap = argparse.ArgumentParser()
ap.add_argument("src")
ap.add_argument("out")
ap.add_argument("--ref", required=True)
ap.add_argument("--ref-hi", required=True)
ap.add_argument("--stages", default="all")
ap.add_argument("--skip", default="")
ap.add_argument("--debug", default="")
ap.add_argument("--sword", default="back", choices=["back", "hand", "none"], help="where the greatsword is carried")
args = ap.parse_args()
STAGES = None if args.stages == "all" else set(args.stages.split(","))
SKIP = set(x for x in args.skip.split(",") if x)


def on(stage):
    ok = (STAGES is None or stage in STAGES) and stage not in SKIP
    if ok:
        print(stage, flush=True)
    return ok


M = L.load(os.path.abspath(args.src))
FLIP = geo.winding_flip(M)
OUT_DIR = os.path.dirname(os.path.abspath(args.out))
TEX_DIR = os.path.join(OUT_DIR, "textures")
os.makedirs(TEX_DIR, exist_ok=True)
if args.debug:
    os.makedirs(args.debug, exist_ok=True)
NAMES = [b.name for b in M.bones]


def _mat_vertex_ids(name):
    s, n = L.mat_faces(M)[L.mat_index(M, name)]
    return sorted({v for f in M.faces[s:s + n] for v in f})


def slim_hair(cap="eve_MI_EVE_HR_01_TypeA", scalp="pc_a_nk_face", keep=0.35, y0=157.0, y1=161.0):
    """press the hair cap towards the scalp above the ears (it keeps `keep` of its distance to the nearest scalp
    point): the game's helmet sits on a head with the hair combed flat, Eve's cap stands 2 - 4.5 cm off"""
    ids = np.array(_mat_vertex_ids(cap))
    P = np.array([M.vertices[v].co for v in ids], float) * geo.CM
    Q = np.array([M.vertices[v].co for v in _mat_vertex_ids(scalp)], float) * geo.CM
    Q = Q[Q[:, 1] > 150.0]
    sel = np.nonzero(P[:, 1] > y0)[0]
    moved = 0.0
    for k0 in range(0, len(sel), 800):
        idx = sel[k0:k0 + 800]
        d = np.linalg.norm(P[idx][:, None, :] - Q[None, :, :], axis=2)
        near = Q[d.argmin(1)]
        w = np.clip((P[idx][:, 1] - y0) / (y1 - y0), 0, 1)
        w = w * w * (3 - 2 * w)
        new = near + (P[idx] - near) * (1 - w * (1 - keep))[:, None]
        moved = max(moved, float(np.linalg.norm(new - P[idx], axis=1).max()))
        for i, q in zip(idx, new):
            M.vertices[ids[i]].co = [float(x) for x in q / geo.CM]
    print("  hair cap pressed to the scalp: %d vertices, up to %.1f cm" % (len(sel), moved))
    # no fringe: the game's helmet leaves the forehead bare down to its V-shaped edge - lift what hangs below it
    n_up = 0
    for v in ids:
        x, y, z = (float(c) * geo.CM for c in M.vertices[v].co)
        if z < -5.0 and abs(x) < 7.6:
            edge = HELM_Y0 + 0.5 + 0.8 * min(abs(x), 5.5)
            if y < edge:
                M.vertices[v].co = [x / geo.CM, edge / geo.CM, z / geo.CM]
                n_up += 1
    print("  fringe lifted to the helmet's edge: %d vertices" % n_up)


def move_ponytail(delta_cm, material="eve_MI_Hair_New_Ponytail_4"):
    """shift the whole ponytail - its vertices, bones, rigid bodies and joints - as one piece"""
    d = np.asarray(delta_cm, float) / geo.CM
    bones = {i for i, n in enumerate(NAMES) if n.startswith("Ab-TL-HairB") or n.startswith("Ab_SHair_") or n == "HairTail_Root"}
    for i in bones:
        M.bones[i].location = [float(x) for x in np.asarray(M.bones[i].location, float) + d]
    rig = {i for i, r in enumerate(M.rigids) if r.bone in bones}
    for i in rig:
        M.rigids[i].location = [float(x) for x in np.asarray(M.rigids[i].location, float) + d]
    nj = 0
    for j in M.joints:
        if j.src_rigid in rig or j.dest_rigid in rig:
            j.location = [float(x) for x in np.asarray(j.location, float) + d]
            nj += 1
    ids = _mat_vertex_ids(material)
    for v in ids:
        M.vertices[v].co = [float(x) for x in np.asarray(M.vertices[v].co, float) + d]
    print("  ponytail moved by %s cm: %d vertices, %d bones, %d rigid bodies, %d joints" % (list(delta_cm), len(ids), len(bones), len(rig), nj))


# PMX rigid body / joint rotation (rx, ry, rz) <-> rotation matrix acting on MMD coordinates.  It is mmd_tools' own
# reading: a Blender Euler 'YXZ' with (X, Y, Z) = (-rx, -rz, -ry), the y and z axes swapped (checked against
# mathutils: 1e-7).
_SWAP = np.array([[1.0, 0, 0], [0, 0, 1], [0, 1, 0]])


def _rot(axis, a):
    c, s = math.cos(a), math.sin(a)
    return {"x": np.array([[1, 0, 0], [0, c, -s], [0, s, c]]), "y": np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]),
            "z": np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])}[axis]


def pmx_rot_to_mat(r):
    return _SWAP @ (_rot("z", -r[1]) @ _rot("x", -r[0]) @ _rot("y", -r[2])) @ _SWAP


def mat_to_pmx_rot(m):
    mb = _SWAP @ np.asarray(m, float) @ _SWAP
    ex = math.asin(max(-1.0, min(1.0, float(mb[2, 1]))))
    if abs(math.cos(ex)) > 1e-6:
        ey, ez = math.atan2(-mb[2, 0], mb[2, 2]), math.atan2(-mb[0, 1], mb[1, 1])
    else:
        ey, ez = math.atan2(mb[0, 2], mb[0, 0]), 0.0
    return [-ex, -ez, -ey]


def arc_ponytail(phi_deg=65.0, falloff=(1.0, 0.75, 0.35), material="eve_MI_Hair_New_Ponytail_4"):
    """Re-pose the ponytail so it leaves its base UPWARDS and then falls back: the first bones of each chain are
    pitched up (phi x falloff, about the lateral axis), the rest keeps its direction.  The pose is baked: vertices by
    their weights, bone positions, rigid bodies and joints (position AND rotation) by their bone's transform, so
    the physics starts from the new shape."""
    def pitch(a):                                             # turns +z (back) towards +y (up)
        c, s = math.cos(a), math.sin(a)
        return np.array([[1.0, 0, 0], [0, c, s], [0, -s, c]])

    chains = [[NAMES.index(n) for n in ("Ab-TL-HairB%02d" % k for k in range(1, 12)) if n in NAMES],
              [NAMES.index(n) for n in ("Ab_SHair_%02d" % k for k in range(1, 12)) if n in NAMES]]
    T = {}                                                    # bone -> (R, old head, new head), cm
    for chain in chains:
        heads = [np.asarray(M.bones[b].location, float) * geo.CM for b in chain]
        new, Rs = [heads[0].copy()], []
        for k, b in enumerate(chain):
            Rs.append(pitch(math.radians(phi_deg) * (falloff[k] if k < len(falloff) else 0.0)))
            if k > 0:
                new.append(new[k - 1] + Rs[k - 1] @ (heads[k] - heads[k - 1]))
            T[b] = (Rs[k], heads[k], new[k])
    if "HairTail_Root" in NAMES and chains[0]:
        T[NAMES.index("HairTail_Root")] = T[chains[0][0]]     # turns with the first bone, about that bone's head

    def tf(b, q):
        R, h, n = T[b]
        return R @ (np.asarray(q, float) - h) + n

    ids = _mat_vertex_ids(material)
    for v in ids:
        vx = M.vertices[v]
        q, nrm = np.asarray(vx.co, float) * geo.CM, np.asarray(vx.normal, float)
        q2, n2 = np.zeros(3), np.zeros(3)
        for b, w in L.oc.weights_of(L.pmx, vx):
            if b in T:
                q2 += w * tf(b, q)
                n2 += w * (T[b][0] @ nrm)
            else:
                q2 += w * q
                n2 += w * nrm
        ln = float(np.linalg.norm(n2))
        vx.co = [float(x) for x in q2 / geo.CM]
        vx.normal = [float(x) for x in (n2 / ln if ln > 1e-9 else nrm)]
    for b, (R, h, n) in T.items():
        bn = M.bones[b]
        loc = np.asarray(bn.location, float) * geo.CM
        bn.location = [float(x) for x in tf(b, loc) / geo.CM]
        if isinstance(bn.displayConnection, (list, tuple)):
            bn.displayConnection = [float(x) for x in R @ np.asarray(bn.displayConnection, float)]
        if bn.axis is not None:
            bn.axis = [float(x) for x in R @ np.asarray(bn.axis, float)]
        if bn.localCoordinate is not None:
            bn.localCoordinate.x_axis = [float(x) for x in R @ np.asarray(bn.localCoordinate.x_axis, float)]
            bn.localCoordinate.z_axis = [float(x) for x in R @ np.asarray(bn.localCoordinate.z_axis, float)]
    n_r = n_j = 0
    for r in M.rigids:
        if r.bone in T:
            r.location = [float(x) for x in tf(r.bone, np.asarray(r.location, float) * geo.CM) / geo.CM]
            r.rotation = mat_to_pmx_rot(T[r.bone][0] @ pmx_rot_to_mat(r.rotation))
            n_r += 1
    for j in M.joints:
        bones = [M.rigids[k].bone for k in (j.dest_rigid, j.src_rigid) if k is not None and 0 <= k < len(M.rigids)]
        b = next((x for x in bones if x in T), None)          # the joint goes with its child body
        if b is not None:
            j.location = [float(x) for x in tf(b, np.asarray(j.location, float) * geo.CM) / geo.CM]
            j.rotation = mat_to_pmx_rot(T[b][0] @ pmx_rot_to_mat(j.rotation))
            n_j += 1
    top = max(float(T[b][2][1]) for b in T)
    print("  ponytail re-posed (%.0f deg up at the base): %d vertices, %d bones, %d rigid bodies, %d joints; its arc tops at y %.1f"
          % (phi_deg, len(ids), len(T), n_r, n_j, top))


HELM_Y0 = 160.8                                              # the helmet's visor point: between the eyes
PONY_BASE = None
if "eve_MI_Hair_New_Ponytail_4" in [m.name for m in M.materials] and "hair" not in SKIP:
    print("hair", flush=True)
    slim_hair()
    b01 = np.asarray(M.bones[NAMES.index("Ab-TL-HairB01")].location, float) * geo.CM
    PONY_BASE = np.array([0.0, 175.0, 5.2])                  # top centre, behind the crown of the head
    move_ponytail(PONY_BASE - b01)
    arc_ponytail()
V_ALL = np.array([v.co for v in M.vertices], float) * geo.CM
_REFS = {}


def ref(n):
    """1 = U (upper body), 2 = F2 (front, close), 3 = F (front, full), 4 = B (back)"""
    if n not in _REFS:
        _REFS[n] = IM.Ref(os.path.join(args.ref, "ms44_%d_crop.png" % n), os.path.join(args.ref_hi, "ms44_%d.png" % n))
    return _REFS[n]


def mat_verts(names):
    mf = L.mat_faces(M)
    vs = set()
    for name in names:
        s, n = mf[L.mat_index(M, name)]
        for f in M.faces[s:s + n]:
            vs.update(f)
    return V_ALL[sorted(vs)]


def tex(name, maker, *a, **k):
    path = os.path.join(TEX_DIR, name)
    maker(path, *a, **k)
    return geo.texture(M, path)


def bone(name):
    return geo.bone_pos(M, name)


def commit(part, name, tex_i, sphere=None, double=False, **mat):
    if not len(part):
        print("  (empty part %s)" % name)
        return None
    bad = [i for i, w in enumerate(part.W) if not w]
    if bad:
        raise SystemExit("part %s: %d vertices without weights" % (name, len(bad)))
    mi = part.commit(M, name, tex_i, flip=FLIP, double=double, **mat)
    if sphere is not None:
        M.materials[mi].sphere_texture, M.materials[mi].sphere_texture_mode = sphere, 2      # additive
    print("  + %-18s %6d faces" % (name, len(part)), flush=True)
    return mi


def debug_mask(patch, name):
    if args.debug:
        IM.save_mask_view(os.path.join(args.debug, name + ".png"), patch.rgb, patch.mask)


def clearance(sheet, O, A, B, Cn, verts, back=0.5, pct=99.5):
    """how far (cm, along Cn) the given model vertices stand in front of a placed card's back face, inside its
    outline - move the card that far (plus a gap) and it clears them"""
    d = verts - np.asarray(O, float)
    a, b, c = d @ A, d @ B, d @ Cn
    box = sheet.box_cm(0.0)
    sel = (a > box[0]) & (a < box[2]) & (b > box[1]) & (b < box[3]) & (c > -6.0) & (c < 8.0)
    if not sel.any():
        return 0.0
    inside = sheet.field(a[sel], b[sel]) > 0.3
    if not inside.any():
        return 0.0
    return float(np.percentile(c[sel][inside], pct)) + back


# picture-textured cards carry their own shading and highlights: hardly any specular, no sphere map (an additive
# sphere map lays a grey veil over the blacks)
CARD_MAT = dict(diffuse=(1, 1, 1, 1), specular=(0.06, 0.05, 0.05), shininess=60, ambient=(0.55, 0.55, 0.55), edge=True,
                edge_color=(0.04, 0.01, 0.01, 1.0), edge_size=0.45, toon=0)

# ------------------------------------------------------------------ crown (頭)
# Size, by the game's own proportion (in-game showcase and the design sheet): horn tips about 2.7 brow-to-chin
# lengths above the brows.  Shape of each blade group: cut from U.  How it sits on the head: the official design
# sheet's side view - the band goes round the head to the temple, the three blades leave it there and sweep BACK.
S_CROWN = 0.098
if on("crown"):
    U = ref(1)
    head = geo.bone_index(M, "頭")
    hair = mat_verts(["pc_a_nk_face", "eve_MI_EVE_HR_01_TypeA"])
    atlas = C.Atlas(2048, 2048)
    band = hair[(hair[:, 1] > 162.0) & (hair[:, 1] < 168.0)]
    zc = float((band[:, 2].min() + band[:, 2].max()) / 2)
    EX = float(np.percentile(np.abs(band[:, 0]), 99)) + 0.55          # the head at band height: an ellipse
    EZ = zc - float(np.percentile(band[:, 2], 1)) + 0.55
    print("  head at the band: half width %.1f, half depth %.1f, centre z %.1f" % (EX, EZ, zc))
    tt = np.linspace(0.0, 2.2, 441)
    ss = np.concatenate([[0.0], np.cumsum(np.hypot(np.diff(EX * np.sin(tt)), np.diff(EZ * np.cos(tt))))])
    T1 = math.radians(38.0)                                           # where the blades leave the head
    S1 = float(np.interp(T1, tt, ss))
    Y0 = HELM_Y0                                                      # the visor point, between the eyes
    TILT = math.radians(20.0)
    PIV = np.array([0.0, 164.5, zc - 3.0])

    def on_head(s, b, c, takeoff=True):
        """a point of the right-hand blade group: s cm along the band from the centre of the forehead, b cm above
        the visor point, c cm outwards.  takeoff: past S1 the surface leaves the head along the tangent (the blades);
        without it the point stays on the head (the band)"""
        sg = 1.0 if s >= 0 else -1.0
        sa = abs(s)
        s_lim = S1 if takeoff else float(ss[-1])
        tq = float(np.interp(min(sa, s_lim), ss, tt))
        px, pz = EX * math.sin(tq), -EZ * math.cos(tq)
        nx, nz = math.sin(tq) / EX, -math.cos(tq) / EZ
        nn = math.hypot(nx, nz)
        nx, nz = nx / nn, nz / nn
        if sa > s_lim:
            tx, tz = EX * math.cos(tq), EZ * math.sin(tq)
            tn = math.hypot(tx, tz)
            px, pz = px + (sa - s_lim) * tx / tn, pz + (sa - s_lim) * tz / tn
        q = np.array([-sg * (px + c * nx), Y0 + b, zc + pz + c * nz])
        y, z = q[1] - PIV[1], q[2] - PIV[2]                           # tip the whole group back
        return np.array([q[0], PIV[1] + y * math.cos(TILT) - z * math.sin(TILT), PIV[2] + z * math.cos(TILT) + y * math.sin(TILT)])

    def wrap(part, fn):
        """bend a card (a, b, c) straight into model space; the map mirrors, so the faces are turned over"""
        part.P = [np.asarray(fn(q), float) for q in part.P]
        part.F = [(i, k, j) for i, j, k in part.F]
        part.smooth_normals()
        return part

    # one side: main horn + barb + black spike + inner prong + the band from the temple to the centre frame, seen
    # nearly flat-on in U (her right side).  The other side is its mirror image.
    p = IM.Patch(U, (480, 50, 710, 515))
    keep = p.poly([(495, 50), (575, 50), (640, 250), (662, 305), (684, 330), (686, 380), (668, 412), (672, 440), (679, 466),
                   (690, 494), (672, 505), (600, 505), (490, 420)])
    p.set_mask(p.foreground() & ~p.light_grey() & keep, seeds=[(592, 200)])
    debug_mask(p, "crown_side")
    sh = C.Sheet(p, (692, 490), S_CROWN)                              # origin = the visor point, on the centre line
    side = C.card(sh, half=0.3, bevel=0.3, edge=0.08, h0=1.0, h_fine=0.36)
    atlas.map_uv(side)
    side_r = wrap(side, lambda q: on_head(-q[0], q[1], q[2]))
    both = Part().add(side_r).add(side_r.mirrored(M))

    # The band continued round the head to the ear, with the long pointed flap in front of the ear.  The port's
    # previews do not show it (front and back views only); its outline is read off the side view of the official
    # design sheet, in head coordinates (s cm along the head from the centre of the forehead, b cm above the visor
    # point), and drawn on a blank canvas in the colours of the crown's own band: dark, a red-brown line inside
    # the edge.
    class Canvas:
        def __init__(self, w, h, rgb):
            self.w, self.h, self.k = w, h, 1.0
            self.hi = np.empty((h, w, 3), np.float32)
            self.hi[:] = np.asarray(rgb, np.float32)

        def hi_box(self, box):
            return tuple(int(round(v)) for v in box)

        def pixels(self, box):
            x0, y0, x1, y1 = self.hi_box(box)
            return self.hi[y0:y1, x0:x1]

    BAND = [(3.2, 3.0), (5.0, 6.0), (8.0, 6.5), (11.5, 7.1), (14.6, 8.6), (14.3, 6.2), (14.1, 3.6), (13.8, 1.3), (11.3, -2.6),
            (11.5, 1.3), (8.5, 1.3), (5.5, 1.4), (3.8, 2.0)]
    PPC, SMAX, BMAX, BMIN = 32, 15.6, 9.6, -3.6
    cw, ch = int(SMAX * PPC), int((BMAX - BMIN) * PPC)
    pbd = IM.Patch(Canvas(cw, ch, (0.085, 0.060, 0.066)), (0, 0, cw, ch))
    pbd.set_mask(pbd.poly([((SMAX - s) * PPC, (BMAX - b) * PPC) for s, b in BAND]), median=0, fill_holes=False)
    dcm = pbd.sdf(K=40) / PPC
    line = np.exp(-((dcm - 0.30) / 0.09) ** 2)[..., None]
    glow = np.clip(1.0 - dcm / 1.6, 0, 1)[..., None] * 0.35
    pbd.rgb = (pbd.rgb * (1 + glow) + (np.array([0.60, 0.22, 0.12], np.float32) - pbd.rgb) * line).astype(np.float32)
    debug_mask(pbd, "crown_band")
    shb = C.Sheet(pbd, (SMAX * PPC, BMAX * PPC), 1.0 / PPC)
    bandc = C.card(shb, half=0.28, bevel=0.3, edge=0.08, h0=1.0, h_fine=0.36)
    atlas.map_uv(bandc)
    band_r = wrap(bandc, lambda q: on_head(-q[0], q[1], q[2] - 0.2, takeoff=False))
    both.add(band_r).add(band_r.mirrored(M))
    # centre frame + gem, from U as well (head turned 20 degrees there: widened by 1 / cos 20), in front of the band
    p2 = IM.Patch(U, (650, 365, 735, 500))
    p2.set_mask(p2.poly([(694, 377), (718, 412), (716, 430), (712, 450), (709, 464), (700, 482), (690, 490), (678, 472),
                         (670, 450), (664, 422), (671, 412)]), median=0, fill_holes=False)
    debug_mask(p2, "crown_frame")
    sh2 = C.Sheet(p2, (690, 490), S_CROWN, stretch_a=1.064)
    frame = C.card(sh2, half=0.32, bevel=0.3, edge=0.08, h0=1.0, h_fine=0.36, dome=0.3, dome_len=1.2, zone_h=0.5)
    atlas.map_uv(frame)
    A2, B2, C2 = C.frame_facing((1, 0, 0), (0, 0, -1), lean=TILT * 180 / math.pi)
    O2 = on_head(0.0, 0.0, 0.85)
    both.add(C.place(frame, O2, A2, B2, C2))
    both.set_weight(geo.W1(head))
    used = atlas.save(os.path.join(TEX_DIR, "v12_crown.png"))
    T_CROWN = geo.texture(M, os.path.join(TEX_DIR, "v12_crown.png"))
    print("  crown atlas: %d of %d rows used" % (used, atlas.height))
    commit(both, "v12_crown", T_CROWN, **CARD_MAT)
    lo, hi = both.bbox()
    print("  crown bbox cm:", np.round(lo, 1), np.round(hi, 1))


# ------------------------------------------------------------------ the skin, limb frames, shared textures
import skinshell as S  # noqa: E402
import parts as PT  # noqa: E402
import tex12 as T12  # noqa: E402

skin = S.Skin(M, "pc_a01_nk_body")
SIDES = (("L", "左", 1), ("R", "右", -1))
UARM = {s: S.Limb(bone(n + "腕"), bone(n + "ひじ"), sg) for s, n, sg in SIDES}
FARM = {s: S.Limb(bone(n + "ひじ"), bone(n + "手首"), sg) for s, n, sg in SIDES}
THIGH = {s: S.Limb(bone(n + "足"), bone(n + "ひざ"), sg) for s, n, sg in SIDES}
SHIN = {s: S.Limb(bone(n + "ひざ"), bone(n + "足首"), sg) for s, n, sg in SIDES}
CH = {"hand" + s: skin.weight_sum(skin.bone_set([n + "手首"])) for s, n, sg in SIDES}
TORSO = np.abs(skin.P[:, 0]) < 22
RNG = np.random.default_rng(44)


def probe_z(x, y, side, rad=1.3):
    """z of the body surface at (x, y): the front-most (side='front') or back-most skin point within rad cm"""
    d = np.hypot(skin.P[:, 0] - x, skin.P[:, 1] - y)
    sel = (d < rad) & TORSO
    if not sel.any():
        sel = d < rad * 2.5
    z = skin.P[sel][:, 2]
    return float(z.min() if side == "front" else z.max())


def uv_edge(scale=4.0):
    def fn(P, f, C_):
        return np.stack([np.clip(f / scale, 0.004, 0.985), P[:, 1] * 0.013], 1)
    return fn


T_PLATE = tex("v12_armor_plate.png", T12.plate)
T_SPH_GLOSS = tex("v12_sph_gloss.png", TX.sphere_gloss)
T_SUIT = tex("v12_suit.png", TX.suit)
T_SPH_SUIT = tex("v12_sph_suit.png", TX.sphere_gloss, strength=0.6)
T_SPH_CRYSTAL = tex("v12_sph_crystal.png", TX.sphere_crystal)
T_CRYSTAL = tex("v12_crystal.png", TX.crystal)
T_KNEE = tex("v12_gold.png", TX.knee)
T_DARK_BLADE = tex("v12_dark_blade.png", TX.dark_blade)
T_BOOT = tex("v12_boot.png", T12.boot)
T_FLAME = tex("v12_flame.png", TX.flame_atlas)
T_LOCK = tex("v12_hair_lock.png", TX.hair_lock)
ARMOR_MAT = dict(diffuse=(1, 1, 1, 1), specular=(0.34, 0.30, 0.30), shininess=95, ambient=(0.5, 0.47, 0.47), edge=True,
                 edge_color=(0.03, 0.01, 0.015, 1.0), edge_size=0.5, toon=0)
SUIT_MAT = dict(diffuse=(1, 1, 1, 1), specular=(0.30, 0.27, 0.28), shininess=75, ambient=(0.5, 0.5, 0.5), edge=False, toon=0)
CRYSTAL_MAT = dict(diffuse=(1, 1, 1, 1), specular=(1.0, 0.95, 0.8), shininess=60, ambient=(0.62, 0.5, 0.4), edge=True,
                   edge_color=(0.30, 0.06, 0.0, 1.0), edge_size=0.5, toon=0)
FLAT_MAT = dict(ARMOR_MAT, specular=(0.20, 0.18, 0.17))
BLADE_MAT = dict(CRYSTAL_MAT, specular=(0.22, 0.18, 0.10))
GOLD_MAT = dict(diffuse=(1, 1, 1, 1), specular=(0.9, 0.7, 0.4), shininess=45, ambient=(0.7, 0.6, 0.5), edge=True,
                edge_color=(0.12, 0.03, 0.01, 1.0), edge_size=0.5, toon=0)


# ------------------------------------------------------------------ torso: vest, V band, suit (grown from the skin)
def split_part(part, pred):
    """two parts: the faces whose centroid passes pred(c) and the rest (vertices are copied as needed)"""
    out = (Part(), Part())
    maps = ({}, {})
    for a, b, c in part.F:
        k = 0 if pred((part.P[a] + part.P[b] + part.P[c]) / 3.0) else 1
        tri = []
        for v in (a, b, c):
            if v not in maps[k]:
                maps[k][v] = out[k].vert(part.P[v], part.N[v], part.UV[v], part.W[v])
            tri.append(maps[k][v])
        out[k].F.append(tuple(tri))
    return out[0], out[1], maps


class FrontMap:
    """body (x, y) cm -> crop px of a frontal picture of the torso.  Heights go through landmark pairs (the
    reference's waist is longer than a08's), widths through a px-per-cm table; HER RIGHT half of the picture (image
    left of the centre line cx) serves both sides of the body."""

    def __init__(self, cx, ys, pys, kxs):
        self.cx, self.ys, self.pys, self.kxs = cx, np.array(ys, float), np.array(pys, float), np.array(kxs, float)

    def to_px(self, x, y):
        y = np.asarray(y, float)
        py = np.interp(y, self.ys, self.pys)
        kx = np.interp(y, self.ys, self.kxs)
        return self.cx - np.abs(np.asarray(x, float)) * kx, py, kx


if on("torso"):
    # the breastplate must not show the nipples: relax the skin there (a copy), lift the plate over the real tip
    NIP = []
    for sx in (1, -1):
        d = np.hypot(skin.P[:, 0] - sx * 9.2, skin.P[:, 1] - 131.5)
        box = (d < 0.9) & (skin.P[:, 2] < -9)
        NIP.append(skin.P[np.nonzero(box)[0][skin.P[box][:, 2].argmin()]])
    skin_cup = skin.relaxed(NIP, 2.6, iters=1500)
    NIP_H = float(np.max(np.einsum("ij,ij->i", skin.P - skin_cup.P, skin_cup.N)))

    U = ref(1)
    pb = IM.Patch(U, (430, 590, 850, 1160))
    hh, ss, vv = pb.hsv()
    rows = (np.arange(pb.shape[0]) + pb.y0) / pb.k
    thr = np.interp(rows, [990, 1110], [0.52, 0.38])[:, None]          # the lower belly lies in shadow
    region = pb.poly([(640, 648), (600, 668), (560, 700), (505, 790), (480, 880), (480, 1010), (560, 1075), (640, 1140),
                      (722, 1075), (815, 1010), (815, 880), (760, 790), (718, 700), (680, 668)])
    pb.set_mask((vv > thr) & (ss < 0.30) & region, median=7, seeds=[(640, 900), (640, 690)], fill_holes=True)
    # the hip skin that the fin hides in the picture: between the vest's edge and the V band
    pb.mask |= pb.poly([(505, 900), (537, 900), (562, 924), (562, 1012), (540, 979), (520, 947), (505, 923)])
    debug_mask(pb, "torso_bare")
    bare = pb.mask.copy()
    sd_bare = pb.sdf(K=110)                                   # crop px, positive inside the bare skin
    fmap = FrontMap(637.0, [89.0, 95.0, 109.5, 125.5, 131.5, 143.5, 149.0], [1160, 1107, 965, 792, 745, 650, 607],
                    [9.5, 9.5, 9.5, 8.5, 8.0, 7.6, 7.3])

    def bare_cm(P):
        """signed distance (cm, positive inside) of body points to the outline of the bare skin, seen from the front"""
        px, py, kx = fmap.to_px(P[:, 0], P[:, 1])
        lx, ly = pb.to_local(px, py)
        hgt, wid = sd_bare.shape
        d = IM.bilinear(sd_bare, lx, ly)
        return np.where((lx < 1) | (ly < 1) | (lx > wid - 1) | (ly > hgt - 1), -40.0, d) / kx, px, py, kx

    def vest_low(px):
        """the picture row of the vest's lower edge: level at the flank, down to the fang beside the navel"""
        return np.interp(px, [300.0, 537.0, 602.0, 660.0], [897.0, 897.0, 958.0, 965.0])

    E_BACK = [(0.0, 104.8), (1.8, 106.5), (2.6, 112.5), (5.0, 114.0), (8.0, 116.0), (10.5, 118.2), (16.0, 117.0)]
    right = list(E_BACK) + [(30.0, 117.0), (30.0, 175.0)]
    POLY_BACK = right + [(-x, y) for x, y in reversed(right)][:-1]

    def f_armhole(P, t_cut=1.5, r_arm=6.5):
        f = np.full(len(P), 50.0)
        for s in ("L", "R"):
            tt, _phi, r = UARM[s].coords(P)
            f = np.minimum(f, np.maximum(t_cut - tt, r - r_arm))
        return f

    def f_vest(P, C_):
        front = P[:, 2] < 0
        b, px, py, kx = bare_cm(P)
        ff = np.minimum(-b, (vest_low(px) - py) / kx)
        fb = S.sdf_polygon(P[:, :2], POLY_BACK)
        f = np.where(front, ff, fb)
        f = np.minimum(f, 146.6 - P[:, 1])                    # the body mesh ends in the neck
        f = np.minimum(f, 21.0 - np.abs(P[:, 0]))
        return np.minimum(f, f_armhole(P))

    def cup_offset(P, C_):
        off = np.full(len(P), 0.6)
        for c in NIP:
            r = np.linalg.norm(P - c, axis=1)
            k = np.clip(1 - r / 4.0, 0, 1)
            off = np.maximum(off, 0.6 + max(NIP_H + 0.3 - 0.6, 0.0) * k * k * (3 - 2 * k))
        return off

    atlas_t = C.Atlas(2048, 2048)

    class _Sheet:                                              # the torso patch as an atlas item
        rect = None
    ts = _Sheet()
    valid = ~bare
    for _ in range(4):
        valid = IM.erode1(valid)
    valid &= ~pb.poly([(566, 590), (622, 590), (620, 642), (584, 642)])          # a lock of hair
    valid &= ~pb.hue(38, 68, s_min=0.5, v_min=0.45)                              # the hip fins
    # the shoulder crystals and the red of the pauldron (the brooch stays)
    valid &= ~(pb.hue(345, 50, s_min=0.42, v_min=0.3) & ~pb.poly([(585, 608), (752, 608), (752, 668), (585, 668)]))
    ts.tex = IM.pushpull(pb.rgb, valid)
    atlas_t.add(ts)
    tx, ty, tw, th_ = ts.rect

    def uv_picture(P):
        px, py, _k = fmap.to_px(P[:, 0], P[:, 1])
        lx, ly = pb.to_local(px, py)
        return np.stack([(tx + np.clip(lx, 2, tw - 2)) / atlas_t.width, (ty + np.clip(ly, 2, th_ - 2)) / atlas_t.height], 1)

    edge_uv = {}

    def uv_vest(P, f, C_):
        edge_uv["uv"] = np.stack([np.clip(f / 4.0, 0.004, 0.985), P[:, 1] * 0.013], 1)
        return uv_picture(P)

    part = S.shell(skin_cup, f_vest, cup_offset, uv=uv_vest, h_coarse=1.0, h_fine=0.3, rim_to=0.05)
    n_shell = len(edge_uv["uv"])
    vf, vb, maps = split_part(part, lambda c: c[2] < 0.5)
    for v_old, v_new in maps[1].items():                      # the back half: plate texture by the distance to the edge
        vb.UV[v_new] = tuple(edge_uv["uv"][v_old]) if v_old < n_shell else (0.02, 0.5)
    used_rows = atlas_t.save(os.path.join(TEX_DIR, "v12_torso.png"))
    T_TORSO = geo.texture(M, os.path.join(TEX_DIR, "v12_torso.png"))
    VEST_MAT = dict(CARD_MAT, specular=(0.12, 0.11, 0.11), shininess=80)
    commit(vf, "v12_vest", T_TORSO, **VEST_MAT)
    commit(vb, "v12_vest_back", T_PLATE, sphere=T_SPH_GLOSS, **ARMOR_MAT)

    # V band: 2.6 cm of the suit along the lower edge of the bare skin, thicker, with the picture's own gloss
    def f_band(P, C_):
        b, px, py, kx = bare_cm(P)
        d = -b
        f = np.minimum(d, 2.6 - d)
        f = np.minimum(f, (py - vest_low(px) - 10.0) / kx)
        f = np.minimum(f, -P[:, 2] - 1.0)                     # front only
        return np.minimum(f, 21.0 - np.abs(P[:, 0]))

    band = S.shell(skin, f_band, 0.45, uv=lambda P, f, C_: uv_picture(P), h_coarse=1.0, h_fine=0.35, rim_to=0.05, sdf=False)
    commit(band, "v12_vband", T_TORSO, **VEST_MAT)

    # suit: glossy black from the V band down, the whole back from the waist down, the legs
    def f_suit(P, C_):
        front = P[:, 2] < 0
        b, px, py, kx = bare_cm(P)
        ff = np.minimum(-b, (py - vest_low(px) - 10.0) / kx)
        f = np.where(front, ff, 116.5 - P[:, 1])
        return np.minimum(f, 23.0 - np.abs(P[:, 0]))

    suit = S.shell(skin, f_suit, 0.15, uv=lambda P, f, C_: np.stack([P[:, 0] * 0.02, P[:, 1] * 0.02], 1), h_coarse=1.5,
                   h_fine=0.5, rim_to=0.0)
    commit(suit, "v12_suit", T_SUIT, sphere=T_SPH_SUIT, **SUIT_MAT)
    print("  torso atlas rows %d; nipples stand %.2f cm" % (used_rows, NIP_H))


# ------------------------------------------------------------------ helpers for cards cut from a full-body picture
def unit2(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def view_axes(psi_deg):
    """card axes for a card facing yaw psi (0 = front, 90 = her left, 180 = back): picture-right, up, towards viewer"""
    q = math.radians(psi_deg)
    return np.array([math.cos(q), 0.0, math.sin(q)]), np.array([0.0, 1.0, 0.0]), np.array([math.sin(q), 0.0, -math.cos(q)])


def orange(p, v_min=0.3, s_min=0.35):
    return p.hue(345, 52, s_min=s_min, v_min=v_min)


def hang_weights(part, top_y, length, leg_bone, hip_bone, leg_max):
    """weights of a plate hanging from the belt: the hip bone at the top, blending to the thigh further down"""
    out = []
    for q in part.P:
        k = min(max((top_y - q[1]) / length, 0.0), 1.0)
        k = k * k * (3 - 2 * k) * leg_max
        out.append([(hip_bone, 1.0 - k), (leg_bone, k)] if k > 1e-4 else [(hip_bone, 1.0)])
    part.W = out
    return part


# ------------------------------------------------------------------ skirt (her LEFT side is the master: image right
# in F, image left in B; the other side is the mirror image)
# F: the picture is stood upright on her left thigh (hip joint -> knee) and scaled to a08's thigh, B the same
HIP_F, KNEE_F = np.array([966.0, 654.0]), np.array([1010.0, 905.0])
HIP_B, KNEE_B = np.array([363.0, 748.0]), np.array([318.0, 985.0])
if on("skirt"):
    hipj = bone("左足")
    thigh = float(np.linalg.norm(hipj - bone("左ひざ")))
    S_F = thigh / float(np.linalg.norm(HIP_F - KNEE_F))
    S_B = 0.92 * thigh / float(np.linalg.norm(HIP_B - KNEE_B))      # the wing flares towards the back camera: 8% off
    UP_F, UP_B = unit2(HIP_F - KNEE_F), unit2(HIP_B - KNEE_B)
    b_hip = geo.bone_index(M, "下半身")
    b_leg = geo.bone_index(M, "左足D" if "左足D" in NAMES else "左足")
    atlas_f, atlas_b = C.Atlas(4096, 2048), C.Atlas(4096, 2048)
    F, Bk = ref(3), ref(4)
    print("  scale: F %.4f cm/px, B %.4f cm/px" % (S_F, S_B))

    def card_of(rf, box, mask, name, psi, s, up, origin, atlas, valid=None, **kw):
        pt = IM.Patch(rf, box)
        mask(pt)
        debug_mask(pt, "skirt_" + name)
        st = 1.0 / abs(math.cos(math.radians(psi)))
        sh_ = C.Sheet(pt, origin, s, stretch_a=st, up=up, valid=valid(pt) if valid else None)
        part = C.card(sh_, **kw)
        atlas.map_uv(part)
        return part, sh_

    def put(part, sh_, psi, z, dx=0.0, roll=None):
        """place a card in the frame of the picture's view: the hip-joint pixel lands on the hip joint's (x, y), the
        card stands at depth z facing yaw psi; roll = (radius, centre a) wraps it round the leg axis first"""
        if roll:
            C.bend(part, C.roll(roll[0], "b", roll[1]))
        A_, B_, C_ = view_axes(psi)
        O_ = np.array([hipj[0] + dx, hipj[1], z])
        return C.place(part, O_, A_, B_, C_)

    T_POLY = [(978, 615), (992, 627), (1010, 640), (1018, 652), (1017, 664), (1024, 674), (1030, 690), (1047, 705), (1046, 735),
              (1041, 772), (1036, 773), (1022, 762), (1000, 747), (980, 732), (970, 722), (964, 704), (957, 690), (950, 668),
              (949, 652), (953, 640), (965, 628)]
    P_REGION = [(960, 680), (1040, 680), (1048, 690), (1055, 702), (1066, 728), (1074, 755), (1080, 785), (1085, 815),
                (1087, 845), (1085, 870), (1060, 875), (1030, 860), (985, 810), (962, 760)]
    P_HIDDEN = [(972, 726), (1041, 772), (1047, 705), (1040, 672), (1012, 656), (985, 662), (968, 692)]
    W3_POLY = [(1050, 690), (1075, 695), (1100, 738), (1126, 790), (1150, 828), (1172, 862), (1176, 930), (1172, 994),
               (1154, 950), (1134, 905), (1110, 852), (1086, 802), (1080, 785), (1074, 755), (1066, 728), (1055, 702)]
    W1_REGION = [(1040, 668), (1075, 698), (1100, 738), (1126, 790), (1150, 828), (1172, 862), (1200, 902), (1228, 932),
                 (1245, 935), (1245, 880), (1215, 790), (1150, 740), (1080, 660), (1040, 655)]
    W2_POLY = [(1028, 625), (1040, 612), (1082, 617), (1095, 618), (1120, 640), (1140, 668), (1160, 705), (1180, 740),
               (1200, 775), (1220, 805), (1240, 840), (1258, 875), (1274, 912), (1266, 912), (1252, 888), (1262, 940),
               (1261, 975), (1245, 945), (1225, 905), (1215, 870), (1195, 820), (1160, 772), (1100, 722), (1045, 670),
               (1030, 650)]
    BS_POLY = [(300, 692), (322, 700), (340, 738), (322, 770), (300, 800), (268, 832), (235, 880), (215, 905), (190, 905),
               (160, 915), (100, 1000), (70, 1070), (85, 1010), (45, 1030), (75, 975), (110, 920), (140, 860), (160, 805),
               (195, 742), (243, 712), (270, 700)]
    BO_REGION = [(296, 660), (350, 660), (366, 700), (366, 740), (352, 775), (335, 812), (305, 852), (292, 875), (275, 905),
                 (255, 950), (236, 1000), (214, 1042), (190, 1082), (172, 1105), (155, 1105), (160, 1085), (168, 1040),
                 (178, 1000), (190, 960), (205, 920), (228, 880), (262, 832), (296, 800), (318, 770), (336, 738), (318, 700),
                 (298, 695)]
    BR_REGION = [(232, 878), (205, 920), (190, 960), (178, 1000), (168, 1040), (160, 1085), (150, 1108), (140, 1108),
                 (60, 1075), (80, 1000), (130, 930), (175, 895), (200, 890)]
    pieces = []            # (part, top y, length the weights blend over, share of the thigh at the bottom)

    # front tasset: three dark plates over the front of the thigh; and the bright petal under it
    tas, sh_t = card_of(F, (935, 600, 1062, 790), lambda q: q.set_mask(q.poly(T_POLY) & ~orange(q), median=5,
                        seeds=[(1000, 700)]), "T", 12, S_F, UP_F, HIP_F, atlas_f, half=0.45, bevel=0.4, edge=0.1, h0=1.2,
                        h_fine=0.45, dome=0.7, dome_len=2.0)
    pet, sh_p = card_of(F, (950, 640, 1100, 885), lambda q: q.set_mask(
                        ((orange(q) | q.light_grey(0.6, 0.36)) & q.poly(P_REGION) & ~q.poly(T_POLY))
                        | (q.poly(P_HIDDEN) & q.poly(T_POLY)), median=5, seeds=[(1030, 800)]), "P", 12, S_F, UP_F, HIP_F,
                        atlas_f, valid=lambda q: ~q.poly(T_POLY), half=0.22, bevel=0.25, edge=0.06, h0=2.0, h_fine=0.75)
    # both tassets sit 14 cm either side of the pelvis in F whatever the legs do (her right leg is straight, her left
    # one out and turned): they hang from the belt over the outer front of the thighs
    pet = put(pet, sh_p, 12, -13.6, roll=(15.0, 5.5))
    tas = put(tas, sh_t, 12, -14.8, roll=(14.0, 5.5))
    for part_ in (pet, tas):
        pieces.append((part_, 106.0, 22.0, 0.92))

    # side wing seen from the front: dark red inner petal, long orange petal, hip plates + dark feathers over them
    # top view: the front leaf (W) starts beside the tasset, the back leaf (B) on the side of the buttock; both
    # run outwards at 10-16 degrees to the frontal plane and meet at the feather tips, 43 cm out from the hip joint
    w3, sh3 = card_of(F, (1035, 675, 1190, 1005), lambda q: q.set_mask(q.poly(W3_POLY) & q.hue(335, 45, s_min=0.3, v_min=0.1,
                      v_max=0.66), median=5, seeds=[(1140, 900)]), "W3", 10, S_F, UP_F, HIP_F, atlas_f, half=0.2, bevel=0.25,
                      edge=0.06, h0=2.0, h_fine=0.75)
    w1, sh1 = card_of(F, (1025, 640, 1255, 945), lambda q: q.set_mask(orange(q) & q.poly(W1_REGION), median=5,
                      seeds=[(1150, 800)]), "W1", 12, S_F, UP_F, HIP_F, atlas_f, half=0.25, bevel=0.3, edge=0.06, h0=2.0,
                      h_fine=0.75)
    w2, sh2 = card_of(F, (1015, 600, 1285, 985), lambda q: q.set_mask(q.poly(W2_POLY), median=0, fill_holes=False), "W2",
                      13.5, S_F, UP_F, HIP_F, atlas_f, valid=lambda q: ~orange(q), half=0.4, bevel=0.4, edge=0.1, h0=1.2,
                      h_fine=0.45, dome=0.4, dome_len=2.0)
    for part_, sh_, psi, z in ((w3, sh3, 10, -7.0), (w1, sh1, 12, -8.0), (w2, sh2, 13.5, -9.2)):
        pieces.append((put(part_, sh_, psi, z), 104.0, 30.0, 0.6))

    # the same wing seen from the back: dark red petals, the orange band that runs into a long petal, the dark shell
    br, shr = card_of(Bk, (50, 870, 245, 1115), lambda q: q.set_mask(q.hue(345, 30, s_min=0.4, v_min=0.16) & q.poly(BR_REGION),
                      median=7, fill_holes=True), "BR", 168, S_B, UP_B, HIP_B, atlas_b, half=0.2, bevel=0.25, edge=0.06,
                      h0=2.0, h_fine=0.75)
    bo, sho = card_of(Bk, (140, 650, 380, 1115), lambda q: q.set_mask(
                      (q.hue(345, 45, s_min=0.35, v_min=0.28) | q.light_grey(0.6, 0.36)) & q.poly(BO_REGION), median=5,
                      seeds=[(340, 700)]), "BO", 166, S_B, UP_B, HIP_B, atlas_b, half=0.25, bevel=0.3, edge=0.06, h0=2.0,
                      h_fine=0.75)
    bs, shs = card_of(Bk, (30, 680, 355, 1085), lambda q: q.set_mask(q.poly(BS_POLY), median=0, fill_holes=False), "BS", 164,
                      S_B, UP_B, HIP_B, atlas_b, valid=lambda q: ~orange(q, v_min=0.2), half=0.45, bevel=0.4, edge=0.1,
                      h0=1.2, h_fine=0.45, dome=0.6, dome_len=2.5)
    for part_, sh_, psi, z in ((br, shr, 168, 10.8), (bo, sho, 166, 11.6), (bs, shs, 164, 12.6)):
        pieces.append((put(part_, sh_, psi, z), 104.0, 30.0, 0.6))

    for atlas, name in ((atlas_f, "v12_skirt_front.png"), (atlas_b, "v12_skirt_back.png")):
        used = atlas.save(os.path.join(TEX_DIR, name))
        print("  %s: %d of %d rows used" % (name, used, atlas.height))
    # two atlases -> two materials
    front_part, back_part = Part(), Part()
    for part_, top, length, leg_max in pieces:
        hang_weights(part_, top, length, b_leg, b_hip, leg_max)
        tgt = back_part if part_.sheet in atlas_b.items else front_part
        tgt.add(part_)
        tgt.add(part_.mirrored(M))
    commit(front_part, "v12_skirt_front", geo.texture(M, os.path.join(TEX_DIR, "v12_skirt_front.png")), **CARD_MAT)
    commit(back_part, "v12_skirt_back", geo.texture(M, os.path.join(TEX_DIR, "v12_skirt_back.png")), **CARD_MAT)
    for nm, pt in (("front", front_part), ("back", back_part)):
        lo, hi = pt.bbox()
        print("  skirt %s bbox cm:" % nm, np.round(lo, 1), np.round(hi, 1))


# ------------------------------------------------------------------ legs: thigh lames, greaves, knee bands, boots
def lames(limbs, spans, phi_range, r_max, teeth, amp, off0, off1, rim_to=0.12, h_fine=0.9, full=False):
    """overlapping plates round a limb: each span (t0, t1) is one lame whose far edge stands off0 -> off1 cm from the
    skin (so it overlaps the next one) and is cut into `teeth` points"""
    part = Part()
    p0, p1 = phi_range
    for s in ("L", "R"):
        limb = limbs[s]
        for t0, t1 in spans:
            def field(P, C_, limb=limb, t0=t0, t1=t1):
                tt, phi, r = limb.coords(P)
                ph = (phi - p0) % 360.0 + p0
                frac = (ph - p0) / (p1 - p0)
                saw = np.abs((frac * teeth) % 1.0 - 0.5) * 2
                f = np.minimum(tt - t0, (t1 + amp * (1 - saw)) - tt)
                if not full:
                    f = np.minimum(f, np.minimum(ph - p0, p1 - ph) * np.pi / 180 * np.maximum(r, 1.0))
                return np.minimum(f, r_max - r)

            def offset(P, C_, limb=limb, t0=t0, t1=t1):
                tt, _phi, _r = limb.coords(P)
                return off0 + (off1 - off0) * np.clip((tt - t0) / (t1 - t0), 0, 1.25)

            part.add(S.shell(skin, field, offset, uv=uv_edge(2.5), h_coarse=1.2, h_fine=h_fine, rim_to=rim_to,
                             rim_uv=(0.02, 0.5), sdf=False, channels=CH))
    return part


def hull2d(pts):
    pts = sorted(set(map(tuple, np.round(pts, 4))))
    if len(pts) < 3:
        return np.array(pts)

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lower, upper = [], []
    for q in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], q) <= 0:
            lower.pop()
        lower.append(q)
    for q in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], q) <= 0:
            upper.pop()
        upper.append(q)
    return np.array(lower[:-1] + upper[:-1])


def ray_hull(c, d, hull):
    best = 0.0
    n = len(hull)
    for i in range(n):
        a, b = hull[i], hull[(i + 1) % n]
        e = b - a
        den = d[0] * e[1] - d[1] * e[0]
        if abs(den) < 1e-12:
            continue
        tt = ((a[0] - c[0]) * e[1] - (a[1] - c[1]) * e[0]) / den
        u = ((a[0] - c[0]) * d[1] - (a[1] - c[1]) * d[0]) / den
        if tt > 0 and -1e-9 <= u <= 1 + 1e-9:
            best = max(best, tt)
    return best


def sabaton(sg, top=11.5, n_ring=16, margin=0.9):
    """a boot lofted over the foot: convex slices along its length, three toe claws and a heel spur"""
    foot = (skin.P[:, 1] < top) & (skin.P[:, 0] * sg > 0)
    idx = np.nonzero(foot)[0]
    Pf = skin.P[idx]
    z0, z1 = Pf[:, 2].min(), Pf[:, 2].max()
    part = Part()
    rings = []
    for zc in np.arange(z0 + 0.5, z1 - 0.2, 1.0):
        sl = Pf[np.abs(Pf[:, 2] - zc) < 1.0]
        if len(sl) < 6:
            continue
        hull = hull2d(sl[:, :2])
        if len(hull) < 3:
            continue
        c = hull.mean(0)
        ring = []
        for k in range(n_ring):
            a = 2 * np.pi * k / n_ring
            d = np.array([np.cos(a), np.sin(a)])
            q = c + d * (ray_hull(c, d, hull) + margin)
            pos = np.array([q[0], max(q[1], -0.05), zc])
            near = idx[int(np.linalg.norm(Pf - pos, axis=1).argmin())]
            ring.append(part.vert(pos, (d[0], d[1], 0), (0.5, 0.5), list(skin.W[near])))
        rings.append(ring)
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(n_ring):
            k2 = (k + 1) % n_ring
            part.quad(r0[k], r0[k2], r1[k2], r1[k])
    part.smooth_normals()
    cen = np.mean(part.P, 0)
    if np.mean([float((part.P[v] - cen) @ part.N[v]) for v in range(len(part.P))]) < 0:
        part.F = [(a, c2, b) for a, b, c2 in part.F]
        part.N = [-q for q in part.N]
    for ring, sgn_z in ((rings[0], -1.0), (rings[-1], 1.0)):
        pts = [part.P[v] for v in ring]
        c = np.mean(pts, 0)
        wv = part.W[ring[0]]
        for k in range(n_ring):
            part.flat_tri(c, pts[k], pts[(k + 1) % n_ring], w=wv, out_hint=np.array([0, 0, sgn_z]))
    toe = np.mean([part.P[v] for v in rings[0]], 0)
    w_toe = part.W[rings[0][0]]
    for dx in (-2.6, 0.0, 2.6):
        b0 = toe + np.array([dx, -0.4, 0.6])
        part.add(PT.leaf_blade([b0, b0 + np.array([dx * 0.25, 0.5, -2.8]), b0 + np.array([dx * 0.4, -1.0, -6.0])], 2.4, 1.6,
                               geo.unit((1, 0, 0)), w_toe, uv_rect=(0.4, 0.4, 0.6, 0.6),
                               knots=[(0, 0.9), (0.3, 1.0), (1.0, 0.0)]))
    heel = np.mean([part.P[v] for v in rings[-1]], 0)
    w_heel = part.W[rings[-1][0]]
    h0 = heel + np.array([0, 1.5, -0.6])
    part.add(PT.leaf_blade([h0, h0 + np.array([0, 1.4, 2.4]), h0 + np.array([0, 3.8, 5.0])], 2.2, 1.3, geo.unit((1, 0, 0)),
                           w_heel, uv_rect=(0.4, 0.4, 0.6, 0.6), knots=[(0, 0.9), (0.3, 1.0), (1.0, 0.0)]))
    return part


if on("legs"):
    part = lames(THIGH, [(9.0, 17.5), (16.5, 25.0), (24.0, 32.0), (31.0, 38.0)], (-55, 235), 12.5, 3, 2.2, 0.5, 1.5)
    commit(part, "v12_thigh", T_PLATE, sphere=T_SPH_GLOSS, **ARMOR_MAT)
    part = Part()
    for s in ("L", "R"):
        limb = SHIN[s]

        def field(P, C_, limb=limb):
            tt, phi, r = limb.coords(P)
            t_top = 4.5 - 3.4 * np.clip(1 - np.abs(phi) / 55.0, 0, 1)
            return np.minimum.reduce([tt - t_top, 37.5 - tt, 9.5 - r])

        def offset(P, C_, limb=limb):
            tt, _phi, _r = limb.coords(P)
            return 0.8 + 0.7 * np.clip((8.0 - tt) / 6.0, 0, 1)

        part.add(S.shell(skin, field, offset, uv=uv_edge(3.0), h_coarse=0.9, h_fine=0.35, rim_to=0.1, rim_uv=(0.02, 0.5),
                         sdf=False, channels=CH))
    part.add(sabaton(1))
    part.add(sabaton(-1))
    commit(part, "v12_boots", T_BOOT, sphere=T_SPH_SUIT, **dict(ARMOR_MAT, specular=(0.22, 0.22, 0.26)))
    part = Part()
    for s, n, sg in SIDES:
        kpos = bone(n + "ひざ")

        def field(P, C_, kpos=kpos):
            r = np.hypot(P[:, 0] - kpos[0], P[:, 2] - kpos[2])
            return np.minimum(1.9 - np.abs(P[:, 1] - (kpos[1] + 0.6)), 9.5 - r)

        part.add(S.shell(skin, field, 1.0, uv=lambda P, f, C_: np.stack([np.full(len(P), 0.5), np.full(len(P), 0.9)], 1),
                         h_coarse=0.9, h_fine=0.35, rim_to=0.1, sdf=False, channels=CH))
    commit(part, "v12_knee_bands", T_KNEE, sphere=T_SPH_GLOSS, **GOLD_MAT)

# ------------------------------------------------------------------ arms: pauldron + upper arm + forearm lames, gauntlets
if on("arms"):
    arm_w = {s: skin.weight_sum(skin.bone_set([n + "腕"])) for s, n, sg in SIDES}
    CH.update({"arm" + s: arm_w[s] for s in arm_w})
    part = Part()
    for s in ("L", "R"):                                      # sleeve: no skin between the plates
        part.add(S.shell(skin, lambda P, C_, s=s: (C_["arm" + s] - 0.5) * 6.0, 0.22,
                         uv=lambda P, f, C_: np.stack([P[:, 0] * 0.02, P[:, 1] * 0.02], 1), h_coarse=1.5, h_fine=0.6,
                         rim_to=0.0, sdf=False, channels=CH))
    commit(part, "v12_sleeves", T_SUIT, sphere=T_SPH_SUIT, **SUIT_MAT)
    part = Part()
    part.add(lames(UARM, [(-7.5, 3.0)], (-180, 180), 10.5, 4, 1.2, 1.2, 2.8, full=True))                     # pauldron
    part.add(lames(UARM, [(2.0, 8.0), (7.0, 13.0), (12.0, 18.5)], (-180, 180), 10.0, 4, 1.2, 1.0, 2.4, full=True))
    part.add(lames(FARM, [(0.5, 8.0), (7.0, 13.5), (12.5, 19.0), (18.0, 22.5)], (-180, 180), 8.5, 4, 1.0, 0.9, 2.2,
                   full=True))
    for s in ("L", "R"):
        part.add(S.shell(skin, lambda P, C_, s=s: (C_["hand" + s] - 0.5) * 6.0, 0.3, uv=uv_edge(2.0), h_coarse=0.8,
                         h_fine=0.4, rim_to=0.05, rim_uv=(0.02, 0.5), sdf=False, channels=CH))
    commit(part, "v12_arms", T_PLATE, sphere=T_SPH_GLOSS, **ARMOR_MAT)
    part = PT.claws(M, skin.P, skin.W)
    commit(part, "v12_claws", T_CRYSTAL, sphere=T_SPH_CRYSTAL, **CRYSTAL_MAT)
    commit(PT.elbow_spikes(M), "v12_arm_fins", T_DARK_BLADE, **FLAT_MAT)

    def skin_w(q):
        """the weights of the skin point nearest to q: a rigid piece set on the body moves with what it sits on"""
        return list(skin.W[int(np.linalg.norm(skin.P - np.asarray(q, float), axis=1).argmin())])

    # shoulders as in the game: one big upright shard on the outer shoulder (yellow tip, orange body), a smaller one
    # beside it and a little one behind, the big one held by four dark prongs
    cr, prongs = Part(), Part()
    for s, n, sg in SIDES:
        sh = bone(n + "腕")
        specs = [((sg * 2.6, 4.0, -0.6), (sg * 0.42, 0.90, 0.05), 17.0, 4.5),
                 ((sg * -1.6, 4.8, -3.2), (sg * -0.05, 0.98, -0.20), 9.0, 2.2),
                 ((sg * 5.0, 2.8, 2.0), (sg * 0.60, 0.75, 0.25), 6.5, 1.7)]
        for off, d, length, rad in specs:
            base = sh + np.array(off)
            # a stout bud with a long point (the prism ends at 38% of the length); only the yellow-to-orange part of
            # the colour ramp, as in the game (its shoulder crystals are yellow on top)
            cr.add(geo.crystal(base, d, length, rad, RNG, w=skin_w(base - np.array([0, 2.0, 0])), taper=0.38, sink=0.2,
                               uv_rect=(0.0, 0.0, 1.0, 0.62)))
        base, d = sh + np.array(specs[0][0]), geo.unit(specs[0][1])
        sx, sy, _d = geo.frame(d)
        w_big = skin_w(base - np.array([0, 2.0, 0]))
        for k in range(4):
            ang = math.pi / 4 + k * math.pi / 2
            out = sx * math.cos(ang) + sy * math.sin(ang)
            tang = -sx * math.sin(ang) + sy * math.cos(ang)
            r0, tip = base + out * 4.0 - d * 1.2, base + out * 2.7 + d * 6.5
            prongs.add(PT.leaf_blade([r0, (r0 + tip) / 2 + out * 0.9, tip], 2.8, 1.0, tang, w_big,
                                     knots=[(0, 0.8), (0.35, 1.0), (1.0, 0.0)]))
    # forearms: two orange crystal blades on the outer side, swept back towards the elbow
    for s, n, sg in SIDES:
        limb = FARM[s]
        for tt, length, rad in ((8.0, 12.0, 2.7), (16.0, 10.0, 2.3)):
            on_arm = limb.A + limb.axis * tt + limb.outer * 3.0
            base = limb.A + limb.axis * tt + limb.outer * 4.6 - limb.front * 1.0
            d = geo.unit(-limb.axis * 0.84 + limb.outer * 0.52 - limb.front * 0.15)       # lying back, 32 degrees off the arm
            cr.add(geo.crystal(base, d, length, rad, RNG, w=skin_w(on_arm), squash=0.38, taper=0.45, sink=0.12))
    commit(cr, "v12_crystals", T_CRYSTAL, sphere=T_SPH_CRYSTAL, **dict(CRYSTAL_MAT, ambient=(0.85, 0.74, 0.58)))
    commit(prongs, "v12_crystal_prongs", T_DARK_BLADE, sphere=T_SPH_GLOSS, **FLAT_MAT)

# ------------------------------------------------------------------ extras
if on("extras"):
    c = PT.collar(M, probe_z(0.0, 142.6, "front"))
    commit(c["collar"], "v12_collar", T_DARK_BLADE, sphere=T_SPH_GLOSS, double=True, **FLAT_MAT)
    commit(PT.side_locks(M), "v12_side_locks", T_LOCK, **dict(SUIT_MAT, specular=(0.25, 0.25, 0.25), ambient=(0.6, 0.6, 0.6)))
    # the cuff the ponytail rises through (design sheet: a dark maroon tube standing on the back of the crown of the
    # head, pointed at the top; from the front it shows between the horns with the white hair above it)
    if PONY_BASE is not None:
        w_head = geo.W1(geo.bone_index(M, "頭"))
        scalp = mat_verts(["pc_a_nk_face"])
        near = scalp[(np.abs(scalp[:, 0]) < 2.5) & (np.abs(scalp[:, 2] - (PONY_BASE[2] - 1.5)) < 2.5)]
        foot = np.array([0.0, float(near[:, 1].max()) - 1.2, PONY_BASE[2] - 1.6])
        top = PONY_BASE + np.array([0.0, 1.4, 0.6])
        ax_c = geo.unit(top - foot)
        length = float(np.linalg.norm(top - foot))
        steps = [(0.0, 4.3), (0.34, 4.0), (0.36, 3.5), (0.42, 3.5), (0.44, 3.9), (0.72, 3.6), (0.74, 3.2), (0.80, 3.2),
                 (0.82, 3.5), (1.0, 3.3)]
        cuff = geo.tube([foot + ax_c * (length * a) for a, _r in steps], [r for _a, r in steps], sides=16, w=w_head)
        sx, sy, _d = geo.frame(ax_c)
        for k in range(6):                                    # the pointed top edge
            ang = math.pi / 6 + k * math.pi / 3
            out = sx * math.cos(ang) + sy * math.sin(ang)
            tang = -sx * math.sin(ang) + sy * math.cos(ang)
            r0 = top + out * 3.2 - ax_c * 0.6
            cuff.add(PT.leaf_blade([r0, r0 + ax_c * 1.6 + out * 0.5, r0 + ax_c * 3.4 + out * 0.9], 2.9, 0.8, tang, w_head,
                                   knots=[(0, 1.0), (0.4, 0.8), (1.0, 0.0)]))
        T_MAROON = tex("v12_maroon.png", TX.flat, np.array([0.185, 0.055, 0.075]))
        commit(cuff, "v12_ponytail_cuff", T_MAROON, sphere=T_SPH_GLOSS, **FLAT_MAT)
        # the root of the ponytail swelling out of the cuff (the white dome between the maroon panels in the front view)
        ax_d = geo.unit(ax_c + np.array([0.0, 0.0, 0.45]))
        prof = [(-0.8, 3.0), (0.3, 3.0), (1.4, 2.7), (2.4, 2.1), (3.1, 1.3), (3.5, 0.5), (3.65, 0.05)]
        dome = geo.tube([top + ax_d * a for a, _r in prof], [r for _a, r in prof], sides=16, w=w_head, cap=False)
        commit(dome, "v12_ponytail_root", T_LOCK, **dict(SUIT_MAT, specular=(0.25, 0.25, 0.25), ambient=(0.6, 0.6, 0.6)))
    b = PT.back_details(M, lambda x, y: probe_z(x, y, "back"))
    commit(b["black"], "v12_back", T_DARK_BLADE, **FLAT_MAT)
    commit(b["flame"], "v12_back_flame", T_FLAME, **BLADE_MAT)
    commit(b["gem"], "v12_back_gem", T_CRYSTAL, sphere=T_SPH_CRYSTAL, **CRYSTAL_MAT)

    atlas_x = C.Atlas(2048, 1024)
    # hip fins: the blade seen in F2 (her left), its hidden root drawn on towards the spine
    F2 = ref(2)
    # (B shows each fin starting beyond the spine and crossing the other; from the front only the outer 27 cm show.
    # It leaves the body at the waist - a08's waist is shorter than the reference's, so by the waist, not by cm.)
    pf = IM.Patch(F2, (690, 585, 1075, 880))
    yel = pf.hue(38, 68, s_min=0.5, v_min=0.45)
    pf.set_mask(yel & pf.poly([(840, 690), (1075, 690), (1075, 880), (840, 880)]), median=5, seeds=[(960, 800)])
    vis_fin = pf.mask.copy()
    pf.mask |= pf.poly([(852, 702), (875, 745), (715, 618), (700, 600)])
    debug_mask(pf, "fin")
    S_F2 = 0.108
    shf = C.Sheet(pf, (1060, 863), S_F2, stretch_a=1.0 / math.cos(math.radians(18)), valid=vis_fin)
    fin = C.card(shf, half=0.3, bevel=0.9, edge=0.05, h0=2.0, h_fine=0.75)
    atlas_x.map_uv(fin)
    A_, B_, C_ = view_axes(-18.0)
    fin = C.place(fin, (33.6, 104.0, -3.5), A_, B_, C_)
    fin.set_weight(geo.W1(geo.bone_index(M, "下半身")))
    fins = Part().add(fin).add(fin.mirrored(M))
    # knee guards: her right knee in F is seen square-on; the left one is its mirror image
    Fr = ref(3)
    pk = IM.Patch(Fr, (832, 828, 942, 972))
    pk.set_mask((pk.hue(345, 55, s_min=0.28, v_min=0.22) & pk.poly([(840, 836), (934, 836), (938, 926), (896, 968), (882, 968),
                 (844, 926)])) | pk.poly([(864, 842), (906, 842), (904, 866), (868, 866)]), median=5, seeds=[(888, 905)])
    debug_mask(pk, "knee")
    shk = C.Sheet(pk, (888, 895), 0.168)
    kg = C.card(shk, half=0.5, bevel=0.5, edge=0.12, h0=1.2, h_fine=0.45, dome=0.5, dome_len=2.0)
    atlas_x.map_uv(kg)
    C.bend(kg, C.roll(7.5, "b", 0.0))
    kr = bone("右ひざ")
    kg = C.place(kg, (kr[0], kr[1] - 1.0, probe_z(kr[0], kr[1], "front", 2.0) - 1.9), (1, 0, 0), (0, 1, 0), (0, 0, -1))
    b_thigh = geo.bone_index(M, "右足D" if "右足D" in NAMES else "右足")
    b_knee = geo.bone_index(M, "右ひざD" if "右ひざD" in NAMES else "右ひざ")
    kg.set_weight([(b_thigh, 0.45), (b_knee, 0.55)])
    knees = Part().add(kg).add(kg.mirrored(M))
    used = atlas_x.save(os.path.join(TEX_DIR, "v12_extras.png"))
    T_X = geo.texture(M, os.path.join(TEX_DIR, "v12_extras.png"))
    commit(fins, "v12_fins", T_X, **dict(CARD_MAT, ambient=(0.95, 0.9, 0.75)))
    commit(knees, "v12_knee_guards", T_X, **CARD_MAT)
    print("  extras atlas rows %d" % used)


# ------------------------------------------------------------------ two short swords crossed behind the waist
if on("extras"):
    w_up = geo.W1(geo.bone_index(M, "上半身2"))
    zb = probe_z(0.0, 124.0, "back", 3.0)
    rods, gems = Part(), Part()
    for sign in (1, -1):
        pom = np.array([sign * 22.5, 135.0, zb + 3.2 + 0.9 * sign])
        far = np.array([-sign * 20.0, 113.5, zb + 3.2 + 0.9 * sign])
        d = geo.unit(far - pom)
        rods.add(geo.tube([pom, pom + d * 12.0, pom + d * 12.6, pom + d * 14.4, pom + d * 15.0, far],
                          [0.95, 0.95, 2.2, 2.2, 1.4, 1.1], sides=8, w=w_up))
        gems.add(geo.crystal(pom + d * 0.6, -d, 4.6, 1.5, RNG, w=w_up))
    commit(rods, "v12_short_swords", T_DARK_BLADE, sphere=T_SPH_GLOSS, **FLAT_MAT)
    commit(gems, "v12_short_sword_gems", T_CRYSTAL, sphere=T_SPH_CRYSTAL, **CRYSTAL_MAT)

# ------------------------------------------------------------------ greatsword: blade, scales and guard cut from B
if on("sword") and args.sword != "none":
    Bk = ref(4)
    ps = IM.Patch(Bk, (560, 420, 1280, 830))
    keep = ps.poly([(585, 590), (640, 560), (735, 540), (900, 515), (1100, 465), (1255, 440), (1270, 490), (1150, 585),
                    (1000, 662), (905, 708), (860, 738), (795, 748), (772, 785), (705, 792), (660, 790)])
    ps.set_mask(ps.foreground(thr=0.04) & keep, median=5, seeds=[(1000, 560)])
    debug_mask(ps, "sword")
    POM, TIP = np.array([398.0, 825.0]), np.array([1243.0, 478.0])
    S_SW = 160.0 / float(np.linalg.norm(TIP - POM))
    axis_px = unit2(TIP - POM)
    GUARD = POM + axis_px * ((640.0 - POM[0]) / axis_px[0])            # the point of the sword's axis under the guard
    shw = C.Sheet(ps, GUARD, S_SW, up=axis_px, tex_scale=0.9)
    blade = C.card(shw, half=0.9, bevel=2.2, edge=0.06, h0=2.5, h_fine=0.6, zone_h=1.8)
    atlas_s = C.Atlas(2048, 1280)
    atlas_s.map_uv(blade)
    grip_len = float(np.linalg.norm(GUARD - POM)) * S_SW
    grip = geo.tube([(0, 2.0, 0), (0, -grip_len + 8.0, 0)], [1.35, 1.25], sides=10)
    pommel = geo.crystal((0, -grip_len + 9.0, 0), (0, -1, 0), 9.0, 2.1, RNG)
    if args.sword == "hand":
        # in the right hand: at right angles to the forearm, pointing out and up, the flat towards the front (so with
        # the arm lowered it points out to her right like in the previews)
        wrist, elbow = bone("右手首"), bone("右ひじ")
        hand_pt = wrist + geo.unit(wrist - elbow) * 5.5
        Bv = geo.unit(np.array([-0.76, 0.65, -0.12]))
        C0 = np.array([0.0, 0.0, -1.0])
        O_ = hand_pt + Bv * 13.0
        w_sw = geo.W1(geo.bone_index(M, "右手首"))
    else:
        # slung on the back: guard behind the right shoulder, tip down by the left calf
        Bv = geo.unit(np.array([30.0, -118.0, 4.0]))
        C0 = np.array([0.0, 0.0, 1.0])
        O_ = np.array([-13.0, 148.0, probe_z(0.0, 135.0, "back", 3.0) + 6.5])
        w_sw = geo.W1(geo.bone_index(M, "上半身2"))
    Cn = geo.unit(C0 - Bv * float(C0 @ Bv))
    Av = np.cross(Cn, Bv)
    blade = C.place(blade, O_, Av, Bv, Cn)
    grip = C.place(grip, O_, Av, Bv, Cn)
    pommel = C.place(pommel, O_, Av, Bv, Cn)
    for q in (blade, grip, pommel):
        q.set_weight(w_sw)
    used = atlas_s.save(os.path.join(TEX_DIR, "v12_sword.png"))
    commit(blade, "v12_sword_blade", geo.texture(M, os.path.join(TEX_DIR, "v12_sword.png")),
           **dict(CARD_MAT, ambient=(0.8, 0.75, 0.7)))
    commit(grip, "v12_sword_grip", tex("v12_grip.png", TX.grip), sphere=T_SPH_CRYSTAL, **CRYSTAL_MAT)
    commit(pommel, "v12_sword_gem", T_CRYSTAL, sphere=T_SPH_CRYSTAL, **CRYSTAL_MAT)
    lo, hi = blade.bbox()
    print("  sword (%s): atlas rows %d, bbox %s %s" % (args.sword, used, np.round(lo, 1), np.round(hi, 1)))

# ------------------------------------------------------------------ switches (material morphs in the 表情 frame)
def hide_morph(name, name_e, prefixes):
    mats = [i for i, m in enumerate(M.materials) if any(m.name.startswith(p) for p in prefixes)]
    if not mats:
        return
    mo = L.pmx.MaterialMorph(name, name_e, L.pmx.Morph.CATEGORY_OHTER)
    for mi in mats:
        o = L.oc.hide_offset(L.pmx)
        o.index = mi
        mo.offsets.append(o)
    M.morphs.append(mo)
    frame_ = next((d for d in M.display if d.isSpecial and d.name == "表情"), None)
    if frame_ is not None:
        frame_.data.append((1, len(M.morphs) - 1))
    print("  morph %s hides %d materials" % (name, len(mats)))


hide_morph("大剑非表示", "hide greatsword", ["v12_sword_"])
hide_morph("头冠非表示", "hide crown", ["v12_crown"])

L.save(M, os.path.abspath(args.out))
print("wrote", args.out, "| vertices", len(M.vertices), "faces", len(M.faces), "materials", len(M.materials))
