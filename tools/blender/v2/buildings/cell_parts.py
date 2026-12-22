# Ground for buildings with real tile shapes (Beastkin and Automata): the shape comes from rows of '#' and '.', back
# row first, 1 m a tile, centred on the shape's bounding box; the front is -Y.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import bpy, bmesh, random
from kit import R, Lo, Sc, merge
from rigkit import *
from rigkit import _mesh
import mathutils


from shape import Shape as _Shape

# the shapes from new-factions/spec.md, used until the rules put them in the game's data
SHAPES = {'b_fire': ['#.', '##'], 'b_earth': ['##', '##'], 'b_shadow': ['##.', '.##'], 'b_storm': ['#..', '###', '#.#'], 'b_frost': ['####', '####'], 'b_light': ['#', '#'],
          'a_frost': ['###', '.#.'], 'a_earth': ['###'], 'a_light': ['#'], 'a_storm': ['.#.', '###', '#.#'], 'a_shadow': ['####', '.##.'], 'a_fire': ['#.#', '###', '###']}


class Shape(_Shape):
    def __init__(self, bid):
        try: super().__init__(bid)
        except AttributeError:
            self.id, self.rows = bid, SHAPES[bid]
            self.w, self.h = len(self.rows[0]), len(self.rows); self.W, self.D = float(self.w), float(self.h)
            self.cells = [(c, r) for r, row in enumerate(self.rows) for c, ch in enumerate(row) if ch == '#']


def cells(rows):
    """[(cx, cy)] of the filled tiles, back row first, left to right."""
    h, w = len(rows), max(len(r) for r in rows)
    return [(x - (w - 1) / 2, (h - 1) / 2 - y) for y, r in enumerate(rows) for x, ch in enumerate(r) if ch == '#']


def pad(u, mat, rows, inset=0.08, z0=0.0, h=0.04, bevel=0.015, bone='body', only=None):
    """A slab that fills the shape, `inset` in from its outer edge (the plinth shows round it)."""
    cs = set((round(x * 2), round(y * 2)) for x, y in (only or cells(rows)))
    bm = bmesh.new(); vm = {}
    def vert(x, y):
        k = (round(x, 4), round(y, 4))
        if k not in vm: vm[k] = bm.verts.new((x, y, z0))
        return vm[k]
    def quad(x0, y0, x1, y1): bm.faces.new((vert(x0, y0), vert(x1, y0), vert(x1, y1), vert(x0, y1)))
    e = 0.5 - inset
    for (a, b) in cs:
        x, y = a / 2, b / 2
        quad(x - e, y - e, x + e, y + e)
        rt, up = (a + 2, b) in cs, (a, b + 2) in cs
        if rt: quad(x + e, y - e, x + 1 - e, y + e)
        if up: quad(x - e, y + e, x + e, y + 1 - e)
        if rt and up and (a + 2, b + 2) in cs: quad(x + e, y + e, x + 1 - e, y + 1 - e)
    r = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces))
    for v in [g for g in r['geom'] if isinstance(g, bmesh.types.BMVert)]: v.co.z += h
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new('pad'); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('pad', me); u.scn.collection.objects.link(o)
    return u._finish(o, mat, bone, bevel=bevel, seg=1, smooth=False)


def nz(x, y, z=0.0, f=1.0): return mathutils.noise.noise(V((x * f, y * f, z * f)))


def dome(u, mat, c, rx, ry, h, lo=0.0, bump=0.06, f=3.0, n=18, k=6, bone='body', sq=2.4, ragged=0.0, seed=0.0, pw=0.8, smooth=True, z_in=0.0):
    """A lumpy mound at c (its base centre), square-ish in plan (sq > 2) so it fills its tile. lo: start this share of the
    way up (turf caps sit on top), with a ragged lower edge."""
    c = V(c); bm = bmesh.new(); rows = []
    for i in range(k):
        row = []
        for j in range(n):
            a = 2 * PI * j / n; ca, sa = math.cos(a), math.sin(a)
            qx = math.copysign(abs(ca) ** (2 / sq), ca); qy = math.copysign(abs(sa) ** (2 / sq), sa)
            l0 = lo + (ragged * (0.5 + 0.5 * math.sin(a * 5 + seed) + 0.8 * nz(ca * 2 + seed, sa * 2)) if i == 0 else 0)
            t = l0 + (1 - lo) * i / k if i else l0
            ph = t * PI / 2; r = math.cos(ph) ** pw; z = math.sin(ph)
            b = 1 + bump * 2 * nz(c.x * 3 + ca * r * 1.3 + seed, c.y * 3 + sa * r * 1.3, z * 1.2, f / 2)
            row.append(bm.verts.new(c + V((rx * qx * r * b, ry * qy * r * b, h * z * (1 + bump * nz(ca, sa, seed, 2)) - (z_in if i == 0 else 0)))))
        rows.append(row)
    top = bm.verts.new(c + V((0, 0, h)))
    for a, b in zip(rows, rows[1:]):
        for j in range(n): bm.faces.new((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]))
    for j in range(n): bm.faces.new((rows[-1][j], rows[-1][(j + 1) % n], top))
    if not lo: bm.faces.new(rows[0][::-1])
    o = _mesh(u, mat, bone, bm, smooth)
    if max(o.data.polygons, key=lambda p: p.center.z).normal.z < 0: o.data.flip_normals()
    return o


def rock(u, mat, c, s, seed=0, bone='body', flatten=0.75, rot=0.0):
    """A chunky boulder of size s (x, y, z radii or one number)."""
    s = V((s, s, s * flatten)) if isinstance(s, (int, float)) else V(s)
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    for v in bm.verts:
        q = v.co.copy(); m = max(abs(q.x), abs(q.y), abs(q.z)); q = q.lerp(q / m, 0.35)
        q *= 1 + 0.28 * mathutils.noise.noise(q * 1.3 + V((seed * 3.1, seed * 1.7, seed)))
        q = V((q.x * s.x, q.y * s.y, q.z * s.z)); q.rotate(Euler((0, 0, rot))); v.co = V(c) + q
    return _mesh(u, mat, bone, bm, False)
