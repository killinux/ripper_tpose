"""Parametric copies of the body's surface, sampled with ray casts: clean, smooth, free of mesh noise.

Spherical(centre): r(theta, phi) - the head.  theta 0 = front (-Y), 90 = her left (+X), 180 = back; phi = elevation.
Cylinder(origin, axis): r(theta, h) - a limb or the trunk around a bone.
Both give point(...) with an offset, so armour and hair are laid out in (angle, height) and land on the body.
"""
import math

from mathutils import Vector


def _bilinear(grid, fi, fj, wrap_i):
    ni, nj = len(grid), len(grid[0])
    i0 = int(math.floor(fi))
    j0 = int(math.floor(fj))
    ti, tj = fi - i0, fj - j0
    if wrap_i:
        i0 %= ni
        i1 = (i0 + 1) % ni
    else:
        i0 = min(max(i0, 0), ni - 1)
        i1 = min(i0 + 1, ni - 1)
    j0 = min(max(j0, 0), nj - 1)
    j1 = min(j0 + 1, nj - 1)
    a = grid[i0][j0] * (1 - tj) + grid[i0][j1] * tj
    b = grid[i1][j0] * (1 - tj) + grid[i1][j1] * tj
    return a * (1 - ti) + b * ti


def _fill_and_smooth(grid, valid, passes, wrap_i=True):
    ni, nj = len(grid), len(grid[0])
    # fill invalid samples from the nearest valid neighbours along i (theta)
    for j in range(nj):
        if not any(valid[i][j] for i in range(ni)):
            continue
        for i in range(ni):
            if valid[i][j]:
                continue
            a = b = None
            for d in range(1, ni):
                ia = (i - d) % ni if wrap_i else i - d
                if a is None and 0 <= ia < ni and valid[ia][j]:
                    a = (d, grid[ia][j])
                ib = (i + d) % ni if wrap_i else i + d
                if b is None and 0 <= ib < ni and valid[ib][j]:
                    b = (d, grid[ib][j])
                if a and b:
                    break
            if a and b:
                grid[i][j] = (a[1] * b[0] + b[1] * a[0]) / (a[0] + b[0])
            elif a or b:
                grid[i][j] = (a or b)[1]
    # rows without any valid sample: copy the nearest row
    for j in range(nj):
        if not any(valid[i][j] for i in range(ni)):
            for d in range(1, nj):
                for jj in (j - d, j + d):
                    if 0 <= jj < nj and any(valid[i][jj] for i in range(ni)):
                        for i in range(ni):
                            grid[i][j] = grid[i][jj]
                        break
                else:
                    continue
                break
    for _ in range(passes):
        new = [row[:] for row in grid]
        for i in range(ni):
            for j in range(nj):
                acc = grid[i][j] * 2
                w = 2
                for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    ii, jj = i + di, j + dj
                    if wrap_i:
                        ii %= ni
                    if 0 <= ii < ni and 0 <= jj < nj:
                        acc += grid[ii][jj]
                        w += 1
                new[i][j] = acc / w
        grid[:] = new


class Spherical:
    def __init__(self, bvh, centre, n_theta=240, n_phi=101, phi0=-60.0, phi1=90.0, far=2.2, invalid=None, passes=2):
        self.c = Vector(centre)
        self.nt, self.np = n_theta, n_phi
        self.phi0, self.phi1 = phi0, phi1
        self.grid = [[1.0] * n_phi for _ in range(n_theta)]
        valid = [[False] * n_phi for _ in range(n_theta)]
        for i in range(n_theta):
            th = -180.0 + 360.0 * i / n_theta
            for j in range(n_phi):
                ph = phi0 + (phi1 - phi0) * j / (n_phi - 1)
                d = self.direction(th, ph)
                loc, _n, idx, _d = bvh.ray_cast(self.c + d * far, -d, far)
                if loc is not None and not (invalid and invalid(loc, idx)):
                    self.grid[i][j] = (loc - self.c).length
                    valid[i][j] = True
        _fill_and_smooth(self.grid, valid, passes)

    @staticmethod
    def direction(theta, phi):
        t, p = math.radians(theta), math.radians(phi)
        return Vector((math.sin(t) * math.cos(p), -math.cos(t) * math.cos(p), math.sin(p)))

    def r(self, theta, phi):
        fi = ((theta + 180.0) % 360.0) / 360.0 * self.nt
        fj = (phi - self.phi0) / (self.phi1 - self.phi0) * (self.np - 1)
        return _bilinear(self.grid, fi, fj, True)

    def point(self, theta, phi, offset=0.0):
        return self.c + self.direction(theta, phi) * (self.r(theta, phi) + offset)

    def angles(self, p):
        v = Vector(p) - self.c
        d = v.normalized()
        return math.degrees(math.atan2(d.x, -d.y)), math.degrees(math.asin(max(-1.0, min(1.0, d.z)))), v.length

    def point_z(self, theta, z, offset=0.0):
        """Point on the surface (plus offset) at azimuth theta whose height is z."""
        phi = 0.0
        for _ in range(8):
            rr = self.r(theta, phi) + offset
            s = (z - self.c.z) / rr
            phi = math.degrees(math.asin(max(-0.999, min(0.999, s))))
        return self.point(theta, phi, offset)

    def normal(self, theta, phi):
        e = 1.5
        a = self.point(theta + e, phi) - self.point(theta - e, phi)
        b = self.point(theta, min(phi + e, 89.0)) - self.point(theta, phi - e)
        n = a.cross(b)
        d = self.direction(theta, phi)
        if n.length < 1e-9:
            return d
        n.normalize()
        return n if n.dot(d) > 0 else -n

    def push_out(self, p, offset=0.0):
        """Move p outward if it lies closer to the centre than the surface + offset."""
        th, ph, dist = self.angles(p)
        if ph < self.phi0:
            return Vector(p)
        need = self.r(th, ph) + offset
        if dist < need:
            return self.c + self.direction(th, ph) * need
        return Vector(p)


class Cylinder:
    """r(theta, h) around an axis: origin + axis * h, theta measured from `front` toward `side` (front x axis)."""

    def __init__(self, bvh, origin, axis, front, h0, h1, n_h=40, n_theta=120, far=4.0, passes=1, invalid=None):
        self.o = Vector(origin)
        self.a = Vector(axis).normalized()
        f = Vector(front)
        self.f = (f - self.a * f.dot(self.a)).normalized()
        self.s = self.a.cross(self.f).normalized()          # theta = 90 direction
        self.h0, self.h1, self.nh, self.nt = h0, h1, n_h, n_theta
        self.grid = [[0.5] * n_h for _ in range(n_theta)]
        valid = [[False] * n_h for _ in range(n_theta)]
        for i in range(n_theta):
            th = -180.0 + 360.0 * i / n_theta
            d = self.direction(th)
            for j in range(n_h):
                h = h0 + (h1 - h0) * j / (n_h - 1)
                c = self.o + self.a * h
                loc, _n, idx, _d = bvh.ray_cast(c + d * far, -d, far)
                if loc is not None and not (invalid and invalid(loc, idx)):
                    self.grid[i][j] = (loc - c).length
                    valid[i][j] = True
        _fill_and_smooth(self.grid, valid, passes)

    def direction(self, theta):
        t = math.radians(theta)
        return self.f * math.cos(t) + self.s * math.sin(t)

    def r(self, theta, h):
        fi = ((theta + 180.0) % 360.0) / 360.0 * self.nt
        fj = (h - self.h0) / (self.h1 - self.h0) * (self.nh - 1)
        return _bilinear(self.grid, fi, fj, True)

    def point(self, theta, h, offset=0.0):
        return self.o + self.a * h + self.direction(theta) * (self.r(theta, h) + offset)

    def normal(self, theta, h):
        e, eh = 3.0, (self.h1 - self.h0) / self.nh
        a = self.point(theta + e, h) - self.point(theta - e, h)
        b = self.point(theta, h + eh) - self.point(theta, h - eh)
        n = a.cross(b)
        d = self.direction(theta)
        if n.length < 1e-9:
            return d
        n.normalize()
        return n if n.dot(d) > 0 else -n

    def coords(self, p):
        v = Vector(p) - self.o
        h = v.dot(self.a)
        rad = v - self.a * h
        return math.degrees(math.atan2(rad.dot(self.s), rad.dot(self.f))), h, rad.length

    def push_out(self, p, offset=0.0):
        th, h, dist = self.coords(p)
        if h < self.h0 or h > self.h1:
            return Vector(p)
        need = self.r(th, h) + offset
        if dist < need:
            return self.o + self.a * h + self.direction(th) * need
        return Vector(p)
