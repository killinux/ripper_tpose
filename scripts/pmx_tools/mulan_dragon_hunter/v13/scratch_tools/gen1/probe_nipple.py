import sys
sys.path.insert(0, r'E:\code\othercode\ripper_tpose\scripts\pmx_tools\mulan_dragon_hunter\v13')
import numpy as np
from mathutils import Vector
import scene as S
S.reset_scene()
root, arm, body = S.load_base()
S.strip_materials(body)
bvh = S.body_bvh(body)
xs = np.arange(0.40, 1.70, 0.01)
zs = np.arange(15.55, 16.95, 0.01)
Y = np.full((len(zs), len(xs)), np.nan)
for j, z in enumerate(zs):
    for i, x in enumerate(xs):
        p, n, idx, d = bvh.ray_cast(Vector((x, -4.0, z)), Vector((0, 1, 0)), 6.0)
        if p is not None:
            Y[j, i] = p.y
X, Z = np.meshgrid(xs, zs)
m = ~np.isnan(Y)
def blur(a, w, sigma):
    k = np.arange(-int(3 * sigma), int(3 * sigma) + 1)
    g = np.exp(-0.5 * (k / sigma) ** 2)
    def conv(v):
        out = np.zeros_like(v)
        for kk, gg in zip(k, g):
            out += gg * np.roll(v, kk, axis=1)
        return out
    def conv0(v):
        out = np.zeros_like(v)
        for kk, gg in zip(k, g):
            out += gg * np.roll(v, kk, axis=0)
        return out
    num = conv0(conv(np.where(w, a, 0.0)))
    den = conv0(conv(w.astype(float)))
    return num / np.maximum(den, 1e-9)
sm = blur(Y, m, 9.0)                 # 0.09 units
res = sm - Y                         # > 0: stands out in front of the blurred surface
ok = m & (np.nan_to_num(Y, nan=0.0) < -1.45)
inner = ok.copy()
for d in range(1, 13):               # erode by 0.12: stay away from the region's border
    for ax in (0, 1):
        inner &= np.roll(ok, d, axis=ax) & np.roll(ok, -d, axis=ax)
res[~inner] = -1
order = np.argsort(res.ravel())[::-1]
seen = []
for k in order[:20000]:
    j, i = divmod(k, len(xs))
    if all(abs(xs[i] - a) > 0.10 or abs(zs[j] - b) > 0.10 for a, b, _ in seen):
        seen.append((xs[i], zs[j], res[j, i]))
    if len(seen) >= 6:
        break
for x, z, r in seen:
    j = int(round((z - zs[0]) / 0.01)); i = int(round((x - xs[0]) / 0.01))
    print('BUMP x %.2f z %.2f  stands out %.4f  y %.3f' % (x, z, r, Y[j, i]))
x0, z0, _ = seen[0]
i0 = int(round((x0 - xs[0]) / 0.01)); j0 = int(round((z0 - zs[0]) / 0.01))
print('ROW z %.2f:' % z0, ' '.join('%.2f:%.3f' % (xs[i], res[j0, i]) for i in range(max(0, i0 - 16), min(len(xs), i0 + 17), 2)))
print('COL x %.2f:' % x0, ' '.join('%.2f:%.3f' % (zs[j], res[j, i0]) for j in range(max(0, j0 - 16), min(len(zs), j0 + 17), 2)))
