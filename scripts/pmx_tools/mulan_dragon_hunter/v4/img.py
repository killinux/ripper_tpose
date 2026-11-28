# Picture tools for building parts straight from reference screenshots (numpy + Pillow only):
# a Ref = one screenshot (its crop defines the coordinates, an upscaled copy gives the pixels), a smooth backdrop model,
# masks from colour + hand polygons, an exact windowed distance transform (the signed distance of a mask is the field
# a card is cut from), colour bleeding past the mask's edge, bilinear sampling.
import numpy as np
from PIL import Image, ImageDraw, ImageFilter


def rgb_to_hsv(rgb):
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    mx, mn = rgb.max(-1), rgb.min(-1)
    d = mx - mn
    h = np.zeros_like(mx)
    m = d > 1e-6
    rm = m & (mx == r)
    gm = m & (mx == g) & ~rm
    bm = m & ~rm & ~gm
    h[rm] = ((g - b)[rm] / d[rm]) % 6
    h[gm] = (b - r)[gm] / d[gm] + 2
    h[bm] = (r - g)[bm] / d[bm] + 4
    s = np.where(mx > 1e-6, d / np.maximum(mx, 1e-6), 0)
    return h * 60.0, s, mx


class Ref:
    """One reference screenshot.  Every coordinate handed in or out is in CROP pixels (x right, y down); the pixels
    come from the upscaled copy of the same crop (k times larger)."""

    def __init__(self, crop_path, hi_path=None):
        self.w, self.h = Image.open(crop_path).size
        self.hi = np.asarray(Image.open(hi_path or crop_path).convert("RGB"), np.float32) / 255
        self.k = self.hi.shape[1] / self.w
        self._coef = None

    # ---- backdrop: a cubic polynomial fitted to the pixels that look like the studio backdrop
    def _terms(self, xn, yn, order=3):
        return np.stack([xn ** i * yn ** j for i in range(order + 1) for j in range(order + 1 - i)], -1)

    def _fit(self):
        step = 8
        sub = self.hi[::step, ::step]
        hh, ww, _ = sub.shape
        ys, xs = np.mgrid[0:hh, 0:ww]
        A = self._terms(xs.ravel() / ww - 0.5, ys.ravel() / hh - 0.5)
        samp = sub.reshape(-1, 3)
        _h, s, v = rgb_to_hsv(samp)
        keep = (s < 0.18) & (v < 0.5)
        coef = None
        for _ in range(4):
            coef, *_r = np.linalg.lstsq(A[keep], samp[keep], rcond=None)
            res = np.abs(A @ coef - samp).max(1)
            keep = (res < 0.035) & (s < 0.2)
        self._coef = coef

    def backdrop(self, box):
        """the backdrop model inside box (crop px), at the upscaled resolution"""
        if self._coef is None:
            self._fit()
        x0, y0, x1, y1 = self.hi_box(box)
        ys, xs = np.mgrid[y0:y1, x0:x1]
        H, W, _ = self.hi.shape
        return (self._terms(xs / W - 0.5, ys / H - 0.5) @ self._coef).astype(np.float32)

    def hi_box(self, box):
        x0, y0, x1, y1 = box
        k = self.k
        return int(round(x0 * k)), int(round(y0 * k)), int(round(x1 * k)), int(round(y1 * k))

    def pixels(self, box):
        x0, y0, x1, y1 = self.hi_box(box)
        return self.hi[y0:y1, x0:x1]


class Patch:
    """A box of a Ref at the upscaled resolution with a mask; positions are still given in crop px."""

    def __init__(self, ref, box):
        self.ref, self.box = ref, tuple(box)
        self.k = ref.k
        self.x0, self.y0 = ref.hi_box(box)[:2]
        self.rgb = ref.pixels(box).copy()
        self.shape = self.rgb.shape[:2]
        self.mask = np.ones(self.shape, bool)

    # ---- coordinates
    def to_local(self, x, y):
        """crop px -> index space of the patch arrays (pixel centres at +0.5)"""
        return np.asarray(x, float) * self.k - self.x0, np.asarray(y, float) * self.k - self.y0

    def poly(self, pts):
        """bool image: inside the polygon (crop px)"""
        im = Image.new("L", (self.shape[1], self.shape[0]), 0)
        xs, ys = self.to_local([p[0] for p in pts], [p[1] for p in pts])
        ImageDraw.Draw(im).polygon(list(zip(xs.tolist(), ys.tolist())), fill=255)
        return np.asarray(im) > 127

    # ---- colour tests
    def foreground(self, thr=0.045, sat=0.30):
        bg = self.ref.backdrop(self.box)
        _h, s, _v = rgb_to_hsv(self.rgb)
        return (np.abs(self.rgb - bg).max(-1) > thr) | (s > sat)

    def hsv(self):
        return rgb_to_hsv(self.rgb)

    def light_grey(self, v_min=0.45, s_max=0.25):
        """hair / skin / highlights: bright and hardly coloured"""
        _h, s, v = rgb_to_hsv(self.rgb)
        return (v > v_min) & (s < s_max)

    def hue(self, h0, h1, s_min=0.4, v_min=0.25, v_max=1.01):
        """pixels whose hue lies in h0..h1 degrees (h0 > h1 wraps through 0, e.g. 345..45 = red to orange)"""
        h, s, v = rgb_to_hsv(self.rgb)
        inside = (h >= h0) & (h <= h1) if h0 <= h1 else (h >= h0) | (h <= h1)
        return inside & (s >= s_min) & (v >= v_min) & (v < v_max)

    # ---- mask clean-up
    def set_mask(self, mask, median=5, seeds=None, fill_holes=True, erode=0):
        m = Image.fromarray((mask * 255).astype(np.uint8))
        if median:
            m = m.filter(ImageFilter.MedianFilter(median))
        if seeds:                                   # keep the components holding the seed points (crop px)
            keep = np.zeros(self.shape, bool)
            for sx, sy in seeds:
                lx, ly = self.to_local(sx, sy)
                lx, ly = int(lx), int(ly)
                if not np.asarray(m)[ly, lx]:
                    raise ValueError("seed (%s, %s) is not inside the mask" % (sx, sy))
                t = m.copy()
                ImageDraw.floodfill(t, (lx, ly), 128)
                keep |= np.asarray(t) == 128
            m = Image.fromarray((keep * 255).astype(np.uint8))
        a = np.asarray(m) > 127
        if fill_holes:                              # whatever the backdrop cannot reach from the border is inside
            pad = np.zeros((a.shape[0] + 2, a.shape[1] + 2), np.uint8)
            pad[1:-1, 1:-1] = a * 255
            t = Image.fromarray(pad).copy()         # fromarray shares the (read-only) buffer: floodfill would do nothing
            ImageDraw.floodfill(t, (0, 0), 128)
            a = np.asarray(t)[1:-1, 1:-1] != 128
        for _ in range(erode):
            a = erode1(a)
        self.mask = a
        return self

    def sdf(self, K=64):
        """signed distance to the mask's outline in CROP px (positive inside), exact within K upscaled px"""
        return signed_distance(self.mask, K) / self.k

    def texture(self, shrink=2, valid=None):
        """the patch's colours, with everything outside the mask filled in from the mask's own colours (so that
        sampling at the outline never picks up backdrop grey).  valid = the pixels of the mask that show the part
        itself; the rest of the mask (hidden behind something else in the picture) is filled in too.
        shrink = pixels of the mixed border thrown away first."""
        m = self.mask if valid is None else (self.mask & valid)
        for _ in range(shrink):
            m = erode1(m)
        return pushpull(self.rgb, m)


def erode1(a):
    out = a.copy()
    out[1:] &= a[:-1]
    out[:-1] &= a[1:]
    out[:, 1:] &= a[:, :-1]
    out[:, :-1] &= a[:, 1:]
    return out


def edt(mask, K, border=True):
    """distance (px) from every True pixel to the nearest False pixel, exact up to K and clipped just above it; 0 on
    False pixels.  border: the image border counts as False (False for the distance OUTSIDE a mask - there the
    border is not an outline)"""
    h, w = mask.shape
    big = np.float32(K + 1)
    start = np.float32(0 if border else K + 1)
    g = np.zeros((h, w), np.float32)
    run = np.full(w, start, np.float32)
    for y in range(h):
        run = np.where(mask[y], np.minimum(run + 1, big), 0).astype(np.float32)
        g[y] = run
    run = np.full(w, start, np.float32)
    for y in range(h - 1, -1, -1):
        run = np.where(mask[y], np.minimum(run + 1, big), 0).astype(np.float32)
        g[y] = np.minimum(g[y], run)
    gg = g * g
    d2 = np.full((h, w), big * big, np.float32)
    for dx in range(-K, K + 1):
        sh = np.full((h, w), np.float32(0 if border else big * big), np.float32)
        if dx >= 0:
            sh[:, :w - dx] = gg[:, dx:]
        else:
            sh[:, -dx:] = gg[:, :w + dx]
        np.minimum(d2, sh + np.float32(dx * dx), out=d2)
    return np.sqrt(d2)


def blur3(a, n=1):
    for _ in range(n):
        p = np.pad(a, ((1, 1), (1, 1)) + ((0, 0),) * (a.ndim - 2), mode="edge")
        a = (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:] + 4 * p[1:-1, 1:-1]) / 8
    return a


def signed_distance(mask, K=64):
    """px, positive inside; the zero line runs between the pixels (half a pixel from either centre)"""
    d = np.where(mask, edt(mask, K) - 0.5, -(edt(~mask, K, border=False) - 0.5))
    return blur3(d.astype(np.float32), 2)


def bleed(rgb, mask, n=24):
    out = rgb.copy()
    known = mask.copy()
    for _ in range(n):
        acc = np.zeros_like(out)
        cnt = np.zeros(mask.shape, np.float32)
        src = out * known[..., None]
        kf = known.astype(np.float32)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dy == 0 and dx == 0:
                    continue
                ys0, ys1 = max(dy, 0), out.shape[0] + min(dy, 0)
                xs0, xs1 = max(dx, 0), out.shape[1] + min(dx, 0)
                acc[ys0:ys1, xs0:xs1] += src[ys0 - dy:ys1 - dy, xs0 - dx:xs1 - dx]
                cnt[ys0:ys1, xs0:xs1] += kf[ys0 - dy:ys1 - dy, xs0 - dx:xs1 - dx]
        new = (~known) & (cnt > 0)
        if not new.any():
            break
        out[new] = acc[new] / cnt[new][:, None]
        known |= new
    if (~known).any() and known.any():
        out[~known] = out[mask].mean(0) if mask.any() else 0.0
    return out


def pushpull(rgb, known):
    """fill the unknown pixels from the known ones: average down a pyramid (push), copy back up into the holes (pull)"""
    levels = []
    c = (rgb * known[..., None]).astype(np.float32)
    w = known.astype(np.float32)
    while True:
        levels.append((c, w))
        if c.shape[0] == 1 and c.shape[1] == 1:
            break
        hh, ww = (c.shape[0] + 1) // 2, (c.shape[1] + 1) // 2
        cp = np.zeros((hh * 2, ww * 2, 3), np.float32)
        cp[:c.shape[0], :c.shape[1]] = c
        wp = np.zeros((hh * 2, ww * 2), np.float32)
        wp[:c.shape[0], :c.shape[1]] = w
        c = cp.reshape(hh, 2, ww, 2, 3).sum((1, 3))
        w = wp.reshape(hh, 2, ww, 2).sum((1, 3))
    c, w = levels[-1]
    cur = c / np.maximum(w, 1e-6)[..., None]
    for c, w in reversed(levels[:-1]):
        up = np.repeat(np.repeat(cur, 2, 0), 2, 1)[:c.shape[0], :c.shape[1]]
        if min(up.shape[:2]) > 2:
            up = blur3(up, 1)
        cur = np.where((w > 0)[..., None], c / np.maximum(w, 1e-6)[..., None], up)
    return cur


def bilinear(img, x, y):
    """sample a (h, w) or (h, w, c) array at index-space positions (pixel centres at +0.5), clamped at the border"""
    x = np.asarray(x, float) - 0.5
    y = np.asarray(y, float) - 0.5
    h, w = img.shape[:2]
    x = np.clip(x, 0, w - 1.001)
    y = np.clip(y, 0, h - 1.001)
    x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = x - x0, y - y0
    if img.ndim == 3:
        fx, fy = fx[..., None], fy[..., None]
    return (img[y0, x0] * (1 - fx) * (1 - fy) + img[y0, x0 + 1] * fx * (1 - fy) + img[y0 + 1, x0] * (1 - fx) * fy
            + img[y0 + 1, x0 + 1] * fx * fy)


def save_rgb(path, rgb):
    Image.fromarray((np.clip(rgb, 0, 1) * 255 + 0.5).astype(np.uint8), "RGB").save(path)


def save_mask_view(path, rgb, mask):
    """the patch with everything outside the mask tinted green - to check a mask by eye"""
    v = rgb.copy()
    v[~mask] = v[~mask] * 0.35 + np.array([0.0, 0.45, 0.1], np.float32)
    save_rgb(path, v)
