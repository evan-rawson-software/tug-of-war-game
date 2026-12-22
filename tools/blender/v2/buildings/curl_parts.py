# Halls that follow a curve, for buildings that are a curl of flame, a crescent moon or a bow: walls and an elven leaf roof run
# along a smooth line, and their width, eave height and rise change along it. s runs 0..1 along the line; a profile is a list of
# (s, value) points, eased between. Used by e_fire, e_storm and e_shadow.
import math
from mathutils import Vector
from be_parts import lancet_pts
from run_parts import fix, blades


def ease(tab, s):
    if not isinstance(tab, (list, tuple)): return tab
    if s <= tab[0][0]: return tab[0][1]
    for (a, va), (b, vb) in zip(tab, tab[1:]):
        if s <= b: t = (s - a) / (b - a); t = t * t * (3 - 2 * t); return va + (vb - va) * t
    return tab[-1][1]


class Line:
    """A smooth line through the given (x, y) points: at(s) -> (point, unit tangent, unit normal to the left)."""
    def __init__(self, ctrl):
        c = [Vector(p) for p in ctrl]; c = [2 * c[0] - c[1]] + c + [2 * c[-1] - c[-2]]; self.p = []
        for i in range(1, len(c) - 2):
            for k in range(16):
                t = k / 16
                self.p.append(0.5 * (2 * c[i] + (c[i + 1] - c[i - 1]) * t + (2 * c[i - 1] - 5 * c[i] + 4 * c[i + 1] - c[i + 2]) * t * t + (3 * c[i] - c[i - 1] - 3 * c[i + 1] + c[i + 2]) * t ** 3))
        self.p.append(c[-2]); self.d = [0.0]
        for a, b in zip(self.p, self.p[1:]): self.d.append(self.d[-1] + (b - a).length)
        self.L = self.d[-1]

    def pt(self, s):
        w = s * self.L
        if s <= 0: return self.p[0] + (self.p[1] - self.p[0]).normalized() * w
        if s >= 1: return self.p[-1] + (self.p[-1] - self.p[-2]).normalized() * (w - self.L)
        for i in range(len(self.d) - 1):
            if w <= self.d[i + 1]: return self.p[i].lerp(self.p[i + 1], (w - self.d[i]) / (self.d[i + 1] - self.d[i] or 1))
        return self.p[-1]

    def at(self, s):
        t = (self.pt(s + 0.02) - self.pt(s - 0.02)).normalized()
        return self.pt(s), t, Vector((-t.y, t.x))

    def side(self, s, d, z=0.0):
        p, _, n = self.at(s); q = p + n * d; return (q.x, q.y, z)

    def facing(self, s, side):
        """The turn (about Z, from -Y) of the wall on the left (side 1) or right (-1)."""
        n = self.at(s)[2] * side; return math.atan2(n.y, n.x) + math.pi / 2


def curl_wall(u, mat, bone, line, hw, z0, z1, extra=0.0, n=14, s0=0.0, s1=1.0):
    """A wall block along the line, hw (a profile) half wide each side, from z0 to z1 (a profile)."""
    vs, fs = [], []
    for i in range(n):
        s = s0 + (s1 - s0) * i / (n - 1); h = ease(hw, s) + extra; t = ease(z1, s)
        vs += [line.side(s, -h, z0), line.side(s, h, z0), line.side(s, h, t), line.side(s, -h, t)]
    for i in range(n - 1): fs += [[4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j] for j in range(4)]
    return fix(u.poly(mat, bone, vs, fs + [[0, 1, 2, 3], [4 * n - 4, 4 * n - 3, 4 * n - 2, 4 * n - 1]]))


def curl_roof(u, mats, bone, line, hw, ze, rise, n=8, over=0.07, thick=0.035, st=4, lap=0.045, tips=None, tiplen=0.2, flare=1.05, s0=0.0, s1=1.0, eave=None, qs=(0.24, 0.72), tipw=None):
    """A leaf roof along the line in n overlapping leaves, the first lying over the next. tips: the colours of the pointed leaves
    at each leaf's far edge; eave: the colours of the ones that stick out along the eaves."""
    sec0 = lancet_pts(1.0, 0.5, 0, 4); sg = 1 if s1 > s0 else -1   # s1 < s0: laid the other way
    for k in reversed(range(n)):
        a, b = s0 + (s1 - s0) * k / n, s0 + (s1 - s0) * (k + 1) / n + (lap * sg if k < n - 1 else 0); vs, fs = [], []; up = 0.04 * (n - k) / n
        for j in range(st):
            f = j / (st - 1); s = a + (b - a) * f; w = 2 * ease(hw, s) * (0.97 + (flare - 0.97) * f); r = ease(rise, s); z = ease(ze, s) + up + 0.025 * f ** 3
            sec = [(-0.5 * w - over, 0.02)] + [(x * w, zz / 0.5 * r) for x, zz in sec0] + [(0.5 * w + over, 0.02)]; m = len(sec)
            for x, zz in sec: vs.append(line.side(s + sg * 0.05 / line.L * f * (zz / r if r else 0), -x, z + zz))
        for j in range(st - 1):
            for i in range(m - 1): q = j * m + i; fs.append((q, q + 1, q + m + 1, q + m))
        fix(u.poly(mats[k % len(mats)], bone, vs, fs, solid=thick))
        p, t, nl = line.at(b); t = t * sg; w = ease(hw, b) * flare; r = ease(rise, b); z = ease(ze, b) + up + 0.025
        if tips:
            row = []
            for sx in (-1, 1):
                for q in qs:
                    an = math.radians(60 * q); zz = math.sin(an) / 0.866 * r; x = sx * (math.cos(an) - 0.5) * 2 * w
                    nv = nl * (sx * math.cos(an) * r / 0.866); up3 = Vector((nv.x, nv.y, math.sin(an) * 2 * w)).normalized()
                    c = p + nl * x - t * 0.07 + Vector((up3.x, up3.y)) * 0.035
                    row.append(((c.x, c.y, z + zz + up3.z * 0.035), (t.x, t.y, -0.05), tuple(up3), tiplen * (1.2 if k < n - 1 else 0.9), tipw * (0.45 + 0.55 * min(1, w / 0.25)) if tipw else min(0.2, w * 0.75)))
            blades(u, tips[k % len(tips)], bone, row)
        if eave:
            row = []
            for sx in (-1, 1):
                c = p + nl * sx * (w - 0.02) - t * 0.12; d = nl * sx * 0.6 + t
                row.append(((c.x, c.y, z + 0.03), (d.x, d.y, -0.12), (0, 0, 1), tiplen * 1.3, tiplen * 0.55))
            blades(u, eave[k % len(eave)], bone, row)


def curl_rail(u, mat, bone, line, z, r, n=14, side=None, s0=0.0, s1=1.0, sides=6):
    """A tapering round beam along the line at height z(s), radius r(s); side: a profile of how far left of the line."""
    vs, fs = [], []
    for i in range(n):
        s = s0 + (s1 - s0) * i / (n - 1); p, t, nl = line.at(s); rr = max(0.006, ease(r, s)); d = ease(side, s) if side else 0.0; zz = ease(z, s)
        for k in range(sides):
            a = 2 * math.pi * k / sides; c = p + nl * (d + rr * math.cos(a)); vs.append((c.x, c.y, zz + rr * math.sin(a)))
    for i in range(n - 1): fs += [[i * sides + j, i * sides + (j + 1) % sides, (i + 1) * sides + (j + 1) % sides, (i + 1) * sides + j] for j in range(sides)]
    return fix(u.poly(mat, bone, vs, fs + [list(range(sides)), list(range((n - 1) * sides, n * sides))], smooth=True))
