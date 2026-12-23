# The tiles a building covers, read from godot/data/game_data.json, for its Blender script. 1 m = 1 tile; the origin is the middle of the box
# around the shape, on the plinth's top; X right, -Y the front. Row 0 of a shape is the back row (+Y).
#   T = Shape('h_storm');  T.at(0, 1) -> (x, y) of the middle of the tile in column 0, row 1
#   T.W, T.D: the box;  T.has(c, r);  T.cells;  T.floor(u, 'earth'): a thin ground slab over every tile
#   T.edge(c, r) -> which sides of a tile are open: a set of 'L' 'R' 'B' (back) 'F' (front)
#   u.shape = T: finish() then runs T.check(u), which prints how much of the model hangs outside its tiles, and fails when it is too much,
#   and the previews show the plinth and a view from straight above
import json, os

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..', 'godot', 'data', 'game_data.json')
INSET = 0.09   # the model stays this far inside the open edges of its tiles (the plinth's rim)


def _all():
    d = json.load(open(DATA, encoding='utf-8')); return d['BUILDINGS'] + d.get('COMMANDER_BUILDINGS', [])


class Shape:
    def __init__(self, bid):
        self.id, self.rows = bid, next(b['shape'] for b in _all() if b['id'] == bid)
        self.w, self.h = len(self.rows[0]), len(self.rows)
        self.W, self.D = float(self.w), float(self.h)
        self.cells = [(c, r) for r, row in enumerate(self.rows) for c, ch in enumerate(row) if ch == '#']

    def has(self, c, r): return (c, r) in self.cells
    def at(self, c, r): return (c - (self.w - 1) / 2, (self.h - 1) / 2 - r)
    def edge(self, c, r):
        return {k for k, (a, b) in {'L': (-1, 0), 'R': (1, 0), 'B': (0, -1), 'F': (0, 1)}.items() if not self.has(c + a, r + b)}

    def rect(self, c, r, inset=INSET):
        """(x0, x1, y0, y1): the usable part of a tile, reaching right up to its neighbours of the same building."""
        x, y = self.at(c, r); e = self.edge(c, r)
        return (x - 0.5 + (inset if 'L' in e else 0), x + 0.5 - (inset if 'R' in e else 0),
                y - 0.5 + (inset if 'F' in e else 0), y + 0.5 - (inset if 'B' in e else 0))

    def floor(self, u, paint, bone='body', z=0.03, inset=INSET, bevel=0.012):
        for c, r in self.cells:
            x0, x1, y0, y1 = self.rect(c, r, inset)
            u.box(paint, bone, (x1 - x0, y1 - y0, z), ((x0 + x1) / 2, (y0 + y1) / 2, z / 2), bevel=bevel, seg=1)

    def plinth(self):
        """The game's stone plinth, for the preview pictures only (made after the export)."""
        import bpy
        m = bpy.data.materials.new('plinth'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
        out = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (0.32, 0.27, 0.2, 1)
        nt.links.new(em.outputs[0], out.inputs['Surface'])
        for c, r in self.cells:
            x0, x1, y0, y1 = self.rect(c, r, 0.05)
            bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, -0.075), scale=(x1 - x0 - 0.015, y1 - y0 - 0.015, 0.14))
            bpy.context.active_object.data.materials.append(m)

    def inside(self, x, y, over=0.0):
        # `over` counts at open edges only: two tiles of the same building meet with no gap
        for c, r in self.cells:
            (cx, cy), e = self.at(c, r), self.edge(c, r)
            o = {k: over if k in e else 0.001 for k in 'LRFB'}
            if -0.5 - o['L'] <= x - cx <= 0.5 + o['R'] and -0.5 - o['F'] <= y - cy <= 0.5 + o['B']: return True
        return False

    def check(self, u, limit=0.02, low=0.45, over_low=-0.02, over_high=0.16):
        """Below `low` metres nothing may leave the tiles (a neighbour's walls stand there); above it roofs, wings and arms may
        hang over by up to over_high. limit: the share of vertices let off. Also says which tiles hold little or nothing."""
        pts = [tuple(v) for ob in _meshes(u) for v in _verts(ob)]
        bad = [p for p in pts if not self.inside(p[0], p[1], over_low if p[2] < low else over_high)]
        tall = {t: 0.0 for t in self.cells}
        for x, y, z in pts:
            for t in self.cells:
                cx, cy = self.at(*t)
                if abs(x - cx) <= 0.42 and abs(y - cy) <= 0.42: tall[t] = max(tall[t], z)
        print('SHAPE', self.id, 'outside %.1f%%' % (100 * len(bad) / max(1, len(pts))), 'tile heights', {k: round(v, 2) for k, v in tall.items()})
        for p in bad[:6]: print('  outside at', tuple(round(q, 2) for q in p))
        assert len(bad) <= limit * len(pts), self.id + ': too much of the model is outside its tiles'
        assert min(tall.values()) > 0.12, self.id + ': a tile is empty'


def _meshes(u):
    import bpy
    return [o for o in bpy.data.objects if o.type == 'MESH']


def _verts(ob):
    return [ob.matrix_world @ v.co for v in ob.data.vertices]


def rings_out(u):
    """kit's torus() winds its faces inward, so rings and bone ribs bake as if lit from inside (dark brown bone). Call this first in build()."""
    torus = u.torus
    def out(*a, **k):
        o = torus(*a, **k); o.data.flip_normals(); return o
    u.torus = out
