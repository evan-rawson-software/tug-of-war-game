# Walls and roofs that run along a path, for buildings that bend with their shape (L, U, H, a cross, a ring): one wall or one
# gabled roof follows a line of (x, y) points with clean mitred corners. Also xf(), which turns or moves everything built since a mark.
import math, random
import bmesh
from mathutils import Vector, Matrix


def fix(o):
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data); bm.free(); o.data.update()
    return o


def off(path, d, closed=False):
    """The path moved d to its left (d < 0: to its right), corners mitred."""
    n = len(path); out = []
    for i, (x, y) in enumerate(path):
        dirs = []
        if closed or i > 0: a = path[i - 1]; dirs.append((x - a[0], y - a[1]))
        if closed or i < n - 1: b = path[(i + 1) % n]; dirs.append((b[0] - x, b[1] - y))
        nn = [(-dy / math.hypot(dx, dy), dx / math.hypot(dx, dy)) for dx, dy in dirs]
        mx, my = sum(q[0] for q in nn), sum(q[1] for q in nn); L = math.hypot(mx, my) or 1; mx, my = mx / L, my / L
        k = 1 / max(0.35, mx * nn[0][0] + my * nn[0][1])
        out.append((x + mx * d * k, y + my * d * k))
    return out


def sweep(u, mat, bone, path, sec, closed=False, bevel=0.0, smooth=False):
    """Sweep a closed section of (offset to the left, z) points along the path."""
    m = len(sec); rings = [off(path, d, closed) for d, _ in sec]; n = len(path)
    vs = [(rings[j][i][0], rings[j][i][1], sec[j][1]) for i in range(n) for j in range(m)]
    fs = [[i * m + j, i * m + (j + 1) % m, ((i + 1) % n) * m + (j + 1) % m, ((i + 1) % n) * m + j] for i in range(n if closed else n - 1) for j in range(m)]
    if not closed: fs += [list(range(m)), list(range((n - 1) * m, n * m))]
    return fix(u.poly(mat, bone, vs, fs, bevel=bevel, smooth=smooth))


def wall(u, mat, bone, path, half, z0, z1, closed=False, batter=0.0, bevel=0.0):
    """A straight wall block half wide each side of the path; batter: how much wider its foot is."""
    return sweep(u, mat, bone, path, [(-half - batter, z0), (half + batter, z0), (half, z1), (-half, z1)], closed, bevel)


def roof(u, bone, path, half, z, rise, over=0.07, t=0.045, courses=3, tile=0.3, mats=('slate', 'slateD'), closed=False, sides=(-1, 1), lift=0.0, seed=3, curve=0.0, ends=0.05):
    """A slated gable roof along the path: eaves at height z, half + over from the ridge line, each course laid as separate slabs
    that overlap the one below. curve > 0 makes the slope sag like a bell. ends: how far it runs past an open path's ends."""
    rnd = random.Random(seed); path = [tuple(p) for p in path]; n = len(path)
    if not closed and ends:
        for a, b in ((0, 1), (n - 1, n - 2)):
            dx, dy = path[a][0] - path[b][0], path[a][1] - path[b][1]; L = math.hypot(dx, dy)
            path[a] = (path[a][0] + dx / L * ends, path[a][1] + dy / L * ends)
    full = half + over; drop = rise * full / half
    def prof(f):   # f 0 the ridge .. 1 the eave -> (offset, z)
        return f * full, z + rise - drop * f - curve * math.sin(math.pi * f) * rise
    data = {m: ([], []) for m in mats}
    for sg in sides:
        for c in range(courses):
            f0, f1 = c / courses, min(1.0, (c + 1) / courses + 0.03)
            (d0, za), (d1, zb) = prof(f0), prof(f1)
            up = 0.012 * (c % 2) + lift
            R0, R1 = off(path, sg * d0, closed), off(path, sg * d1, closed)
            for i in range(n if closed else n - 1):
                j = (i + 1) % n
                L = math.hypot(R1[j][0] - R1[i][0], R1[j][1] - R1[i][1]); k = max(1, round(L / tile))
                cuts = [0.0] + [(q + (0.5 if c % 2 else 0) * (0.6 if k > 1 else 0)) / k for q in range(1, k)] + [1.0]
                for q in range(k):
                    a, b = cuts[q], cuts[q + 1]; vs, fs = data[mats[0] if (q + c) % 3 else mats[1]]
                    P = lambda A, s: (A[i][0] + (A[j][0] - A[i][0]) * s, A[i][1] + (A[j][1] - A[i][1]) * s)
                    jz = rnd.uniform(0, 0.014); o = len(vs)
                    top = [(*P(R0, a), za + up + t + jz), (*P(R0, b), za + up + t + jz), (*P(R1, b), zb + up + t + jz), (*P(R1, a), zb + up + t + jz)]
                    vs += top + [(x, y, zz - t - jz) for x, y, zz in top]
                    q4 = [[o, o + 1, o + 2, o + 3]] + [[o + e, o + 4 + e, o + 4 + (e + 1) % 4, o + (e + 1) % 4] for e in (1, 2, 3)]
                    if c == courses - 1: q4.append([o + 7, o + 6, o + 5, o + 4])      # only the eave slab's underside is ever seen
                    mid = sum((Vector(v) for v in vs[o:]), Vector()) / 8
                    for f in q4:       # no hidden faces, so the light copy keeps its triangles for what shows
                        p0, p1, p2 = (Vector(vs[f[w]]) for w in (0, 1, 2)); nrm = (p1 - p0).cross(p2 - p0)
                        fs.append(f if nrm.dot(sum((Vector(vs[w]) for w in f), Vector()) / 4 - mid) > 0 else f[::-1])
    return [_loose(u, m, bone, *data[m]) for m in mats if data[m][0]]


def _loose(u, mat, bone, vs, fs):
    return u.poly(mat, bone, vs, fs)


def rail(u, mat, bone, path, z, r=0.028, n=6, closed=False):
    """A round beam along the path: ridge caps, gold trims, copings."""
    sec = [(r * math.cos(2 * math.pi * k / n), z + r * math.sin(2 * math.pi * k / n)) for k in range(n)]
    return sweep(u, mat, bone, path, sec, closed, smooth=True)


def gable_end(u, mat, bone, x, y, z, half, rise, facing=0.0, thick=0.04):
    """The triangle that closes a roof's end, its face at (x, y), looking along -Y turned by facing."""
    return u.plate(mat, bone, [(-half, 0), (half, 0), (0, rise)], (x, y, z), rot=(0, 0, facing), thick=thick, bevel=0)


def prism(u, mat, bone, outline, z0, z1, bevel=0.0):
    """An upright block over a plan outline of (x, y) points."""
    n = len(outline)
    vs = [(x, y, z0) for x, y in outline] + [(x, y, z1) for x, y in outline]
    fs = [list(range(n)), list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
    return fix(u.poly(mat, bone, vs, fs, bevel=bevel))


def mark(u): return len(u.parts)


def xf(u, since, turn=0.0, loc=(0, 0, 0), about=(0, 0, 0), scale=1.0, tilt=(0, 0)):
    """Turn (radians about Z), scale and move every part built since the mark; tilt: (about X, about Y), done first."""
    M = (Matrix.Translation(Vector(about) + Vector(loc)) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Rotation(tilt[1], 4, 'Y') @ Matrix.Rotation(tilt[0], 4, 'X')
         @ Matrix.Scale(scale, 4) @ Matrix.Translation(-Vector(about)))
    for o in u.parts[since:]: o.data.transform(M); o.data.update()


def pane(u, bone, x, y, z, w=0.08, h=0.16, facing=0.0, mat='glow', sill='stoneD', thick=0.03):
    """A cheap lit window (36 triangles): an arched pane and a sill on a wall face looking along -Y turned by facing."""
    c, s = math.cos(facing), math.sin(facing)
    pts = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2 - w * 0.55), (w * 0.3, h / 2 - w * 0.15), (0, h / 2), (-w * 0.3, h / 2 - w * 0.15), (-w / 2, h / 2 - w * 0.55)]
    u.plate(mat, bone, pts, (x + 0.004 * s, y - 0.004 * c, z), rot=(0, 0, facing), thick=thick, bevel=0)
    if sill: u.box(sill, bone, (w + 0.05, 0.05, 0.025), (x + 0.014 * s, y - 0.014 * c, z - h / 2 - 0.008), rot=(0, 0, facing), bevel=0)


def blades(u, mat, bone, items, back=True):
    """Cheap pointed feathers, leaves or shingles, 6 triangles each (3 with back=False, for ones only ever seen from outside): items = [(root, direction, up, length, width), all with much the same up]."""
    vs, fs = [], []
    for root, d, up, L, w in items:
        X = Vector(d).normalized(); Y = Vector(up); Y = (Y - X * X.dot(Y)).normalized(); Z = X.cross(Y); p = Vector(root)
        for lift, flip in ((0.012, False), (-0.012, True))[:2 if back else 1]:
            o = len(vs)
            vs += [tuple(p + X * (L * x) + Z * (w * z) + Y * lift * (1 - x)) for x, z in ((0, -0.36), (0, 0.36), (0.6, 0.5), (1.0, 0.0), (0.6, -0.5))]
            fs.append([o + i for i in (range(4, -1, -1) if flip else range(5))])
    o = u.poly(mat, bone, vs, fs)
    if o.data.polygons[0].normal.dot(Vector(items[0][2])) < 0: o.data.flip_normals()
    return o
