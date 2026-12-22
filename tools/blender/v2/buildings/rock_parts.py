# Chiselled rock, timber and gold for the gold mine and the build area's border: chunky faceted shapes, bevelled so the
# bake finds an edge to brighten.
import math, random, bmesh, bpy


class Plain:
    """Stands in for shape.Shape in quick.py: a model that isn't made of board tiles."""
    def __init__(self, w, d): self.W, self.D = w, d
    def check(self, u): pass
    def plinth(self): pass


def crag(u, mat, loc, scale, seed, n=18, bone='body', rot=0.0, bevel=0.035, flat=0.0):
    """A faceted boulder: the hull of n points on a squarish ball. flat: how much of its foot is cut off. A small stone takes
    the softer paint of the same colour where the palette has one ('rock' -> 'rock_s'), or its edges would bake white."""
    if max(scale) < 0.24 and mat + '_s' in u.PAINT: mat += '_s'
    r = random.Random(seed)
    bm = bmesh.new()
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n; a = i * 2.39996 + r.uniform(-0.5, 0.5); q = math.sqrt(max(0, 1 - z * z))
        p = [q * math.cos(a), q * math.sin(a), z]
        k = r.uniform(0.86, 1.08) / (sum(abs(c) ** 3.2 for c in p) ** (1 / 3.2))
        bm.verts.new((p[0] * k, p[1] * k, max(-1 + flat, p[2] * k)))
    h = bmesh.ops.convex_hull(bm, input=bm.verts)
    bmesh.ops.delete(bm, geom=list({g for g in h['geom_interior'] + h['geom_unused'] if isinstance(g, bmesh.types.BMVert)}), context='VERTS')
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(14), verts=bm.verts, edges=bm.edges)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new('crag'); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('crag', me); u.scn.collection.objects.link(o)
    u._place(o, loc, (0, 0, rot), scale)
    return u._finish(o, mat, bone, bevel, 1, False)


def pebbles(u, mats, pts, seed, bone='body', size=(0.05, 0.12)):
    r = random.Random(seed)
    for x, y in pts:
        s = r.uniform(*size)
        crag(u, r.choice(mats), (x, y, s * 0.35), (s * r.uniform(1, 1.5), s, s * 0.7), r.random(), 9, bone, r.uniform(0, 3), 0.0)


def tuft(u, x, y, z=0.0, k=1.0, seed=1, bone='body', mats=('grass', 'grassL')):
    """A clump of broad grass blades, each a folded leaf thick enough to read from the play camera."""
    r = random.Random(seed)
    n = r.randint(5, 7)
    for i in range(n):
        a = 2 * math.pi * i / n + r.uniform(-0.4, 0.4); L = k * r.uniform(0.15, 0.26); out = r.uniform(0.35, 0.8)
        c, s = math.cos(a), math.sin(a); w = 0.022 * k * r.uniform(0.9, 1.3)
        b = (x + c * 0.02 * k, y + s * 0.02 * k); m = (x + c * L * out * 0.5, y + s * L * out * 0.5); t = (x + c * L * out, y + s * L * out)
        vs = [(b[0] - s * w, b[1] + c * w, z), (b[0] + s * w, b[1] - c * w, z), (m[0] + s * w * 1.2, m[1] - c * w * 1.2, z + L * 0.62), (m[0] - s * w * 1.2, m[1] + c * w * 1.2, z + L * 0.62), (t[0], t[1], z + L)]
        u.poly(mats[i % len(mats)], bone, vs, [[0, 1, 2, 3], [3, 2, 4], [3, 2, 1, 0], [4, 2, 3]])


def beam(u, mat, a, b, w=0.12, bone='body', bevel=0.02, twist=0.0):
    """A squared timber from a to b."""
    from mathutils import Vector
    a, b = Vector(a), Vector(b); d = b - a
    rot = d.to_track_quat('Z', 'Y').to_euler()
    o = u.box(mat, bone, (w, w, d.length), (0, 0, 0), bevel=bevel, seg=1)
    u._place(o, (a + b) / 2, rot)
    return o


def stake(u, mat, x, y, z0, h, r, bone='body', lean=(0, 0), n=7, tip='woodL'):
    """A sharpened log, its cut point in paler wood."""
    t = 0.24 if h > 0.5 else h * 0.42
    top = (x + lean[0] * h, y + lean[1] * h)
    u.limb(mat, bone, (x, y, z0), (top[0], top[1], z0 + h - t), r * 1.05, r * 0.96, n)
    u.limb(tip, bone, (top[0], top[1], z0 + h - t), (top[0] + lean[0] * t, top[1] + lean[1] * t, z0 + h), r * 0.97, 0.008, n, smooth=False)


def nuggets(u, cx, cy, z, rx, ry, h, n, seed, bone, mat='ore', size=(0.05, 0.10)):
    """A heap of gold: a mound with nuggets piled over it."""
    r = random.Random(seed)
    if h > 0: crag(u, mat, (cx, cy, z + h * 0.32), (rx * 0.95, ry * 0.95, h * 0.62), seed + 0.5, 16, bone, 0.3, 0)
    for i in range(n):
        a = i * 2.4 + r.random(); q = math.sqrt((i + 0.5) / n); s = r.uniform(*size)
        crag(u, mat, (cx + math.cos(a) * rx * q * 0.9, cy + math.sin(a) * ry * q * 0.9, z + h * (1 - q * q * 0.85) + s * 0.1), (s * 1.15, s, s * 0.85), seed * 7 + i, 9, bone, r.uniform(0, 3), 0)
