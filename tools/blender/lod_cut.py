# Cuts a unit's mesh down for its light copy without losing its thin parts (used by lod.py and v2/lod.py).
# A unit is some hundreds of separate pieces, and the models are saved with a corner's vertices split along every hard edge
# and texture seam. Cut like that, each flat side of a shaft or a string is a loose strip, and the first to collapse: until
# 2026-12-23 the Paladin's hammer had no handle in battle and the bows no strings. So import the model with its seams welded
# (merge_vertices=True), and call cut(): it cuts the mesh, compares every piece with the full one, and gives the pieces that
# came out shrunken their own, larger share, or keeps them whole, until all are sound or the budget's allowance is used up.
import bpy, math
import numpy as np
from mathutils.kdtree import KDTree

ALLOW = 1.3        # how far past the budget the kept pieces may take the whole
FLOOR = 0.7        # the least of the budget that the rest gets
LONG = 0.2         # metres: shorter pieces (rivets, teeth) are not checked
HELD_LONG = 0.09   # but what a hand holds is, down to this: a rammer's head, a sword's guard
HELD = ('weapon', 'cleaver', 'sword', 'lance', 'hammer', 'axe', 'pike', 'staff', 'club', 'blade', 'spear', 'dagger', 'bow', 'str', 'arrow', 'gun', 'censer', 'shield', 'hand', 'g_hand', 'l_hand', 'w_hand', 'p_hand')
COVER, AREA = 0.7, 0.5     # a sound piece still covers this much of the full one's surface (within NEAR), and has this much of its area
NEAR = 0.03


def tris_of(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


def pieces(me):
    """The piece each vertex belongs to: joined by faces, with vertices at the same place counted as one."""
    co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co)
    _, at = np.unique(np.round(co.reshape(-1, 3), 4), axis=0, return_inverse=True); at = at.reshape(-1)
    up = list(range(int(at.max()) + 1))
    def root(i):
        while up[i] != i: up[i] = up[up[i]]; i = up[i]
        return i
    for p in me.polygons:
        a = root(at[p.vertices[0]])
        for i in p.vertices[1:]: up[root(at[i])] = a
    return np.array([root(i) for i in at])


def _tris(me):
    me.calc_loop_triangles()
    ix = np.empty(len(me.loop_triangles) * 3, dtype=np.int64); me.loop_triangles.foreach_get('vertices', ix)
    co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co)
    ix = ix.reshape(-1, 3)
    return co.reshape(-1, 3)[ix], ix[:, 0]


def _area(T):
    return np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) / 2


def _sample(T, per_m2, rng):
    a = _area(T); i = np.repeat(np.arange(len(T)), np.maximum(1, np.ceil(a * per_m2)).astype(int))
    u = rng.random((len(i), 2)); f = u.sum(1) > 1; u[f] = 1 - u[f]; t = T[i]
    return t[:, 0] + u[:, :1] * (t[:, 1] - t[:, 0]) + u[:, 1:] * (t[:, 2] - t[:, 0]), i


def _bones(o, first):
    """The bone each triangle moves with (every part follows one bone)."""
    vg = np.array([max(v.groups, key=lambda g: g.weight).group if v.groups else -1 for v in o.data.vertices])
    return vg[first]


def _tree(P):
    t = KDTree(len(P))
    for i, p in enumerate(P): t.insert(p, i)
    t.balance(); return t


class Full:
    """The full mesh, sampled once, to check the cut ones against."""
    def __init__(self, o, least=LONG):
        rng = np.random.default_rng(1)
        self.of_vert = pieces(o.data)
        T, first = _tris(o.data); self.pc = self.of_vert[first]; bone = _bones(o, first)
        self.P, i = _sample(T, 900, rng); self.own = self.pc[i]; self.bone = bone[i]
        a = _area(T); self.area = {}; self.long = {}; self.least = {}
        held = {g.index for g in o.vertex_groups if g.name.startswith(HELD)}
        for p in np.unique(self.pc):
            m = self.pc == p; self.area[p] = a[m].sum(); q = T[m].reshape(-1, 3); q = q - q.mean(0)
            self.long[p] = np.ptp(q @ np.linalg.svd(q, full_matrices=False)[2][0])
            self.least[p] = HELD_LONG if bone[m][0] in held else least
        self.trees = {b: (_tree(self.P[self.bone == b]), self.own[self.bone == b]) for b in np.unique(self.bone)}

    def shrunken(self, o):
        """The pieces the cut mesh o no longer shows properly."""
        rng = np.random.default_rng(2)
        T, first = _tris(o.data); bone = _bones(o, first)
        near = _tree(_sample(T, 3000, rng)[0])
        ok = np.array([near.find(p)[2] <= NEAR for p in self.P])
        P, i = _sample(T, 900, rng); w = (_area(T) / np.bincount(i, minlength=len(T)))[i]; got = {}
        for p, b, k in zip(P, bone[i], w):
            if b in self.trees:
                t, own = self.trees[b]; q = own[t.find(p)[1]]; got[q] = got.get(q, 0) + k
        return {p for p in self.area if self.long[p] >= self.least[p] and (ok[self.own == p].mean() < COVER or got.get(p, 0) < AREA * self.area[p])}


def _only(o):
    bpy.context.view_layer.objects.active = o
    for ob in bpy.data.objects: ob.select_set(ob == o)


def _decimate(o, tris):
    r = tris / max(1, tris_of(o))
    if r >= 1: return
    _only(o)
    m = o.modifiers.new('lod', 'DECIMATE'); m.decimate_type = 'COLLAPSE'; m.ratio = r; m.use_collapse_triangulate = True
    while o.modifiers[0] != m: bpy.ops.object.modifier_move_up(modifier=m.name)
    bpy.ops.object.modifier_apply(modifier=m.name)


def _split(o, mask):
    """Splits the vertices in mask off into an object of their own (None if there are none)."""
    if not mask.any() or mask.all(): return None
    _only(o)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='VERT'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.mode_set(mode='OBJECT')
    o.data.vertices.foreach_set('select', mask)
    before = set(bpy.data.objects)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.separate(type='SELECTED'); bpy.ops.object.mode_set(mode='OBJECT')
    return (set(bpy.data.objects) - before).pop()


def _normals(o):
    """The full model's normals don't fit the cut mesh (a wing's two sides now share their corners): makes new ones, sharp at 40 degrees."""
    _only(o)
    if o.data.has_custom_normals: bpy.ops.mesh.customdata_custom_splitnormals_clear()
    o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=math.radians(40)); o.data.update()


def cut(o, want, keep=(), share=0.3, least=LONG):
    """Cuts o to about `want` triangles. keep: bone name prefixes whose parts get `share` of the budget to themselves. least: the
    shortest piece checked, in metres."""
    full = Full(o, least); whole_mesh = o.data.copy()
    group = {vg.index for vg in o.vertex_groups if keep and vg.name.startswith(tuple(keep))}
    crew = np.array([any(g.group in group and g.weight > 0.5 for g in v.groups) for v in o.data.vertices])
    more, whole = set(), set()       # pieces with a larger share; pieces kept as they are
    left = set()
    for go in range(7):
        o.data = whole_mesh.copy()
        o.data.attributes.new('lod_piece', 'INT', 'POINT').data.foreach_set('value', full.of_vert.astype(np.int32))
        kind = np.where(np.isin(full.of_vert, list(whole)), 3, np.where(np.isin(full.of_vert, list(more)), 2, np.where(crew, 1, 0)))
        parts = {}
        for k in (3, 2, 1):
            kinds = np.empty(len(o.data.vertices), dtype=np.int32); o.data.attributes['lod_piece'].data.foreach_get('value', kinds)
            # crew parts are told by their group, kept pieces by their piece
            if k == 1: mask = np.array([any(g.group in group and g.weight > 0.5 for g in v.groups) for v in o.data.vertices])
            else: mask = np.isin(kinds, list(whole if k == 3 else more))
            p = _split(o, mask)
            if p: parts[k] = p
        if 2 in parts: _decimate(parts[2], tris_of(parts[2]) * 0.55)
        kept = sum(tris_of(p) for p in parts.values() if p is not parts.get(1))
        budget = max(want * FLOOR, want - kept)
        if 1 in parts: _decimate(parts[1], budget * share); budget -= tris_of(parts[1])
        _decimate(o, budget)
        _only(o)
        for p in parts.values(): p.select_set(True)
        if parts: bpy.ops.object.join()
        o.data.attributes.remove(o.data.attributes['lod_piece'])
        left = full.shrunken(o)
        if not left or tris_of(o) >= want * ALLOW or left <= whole: break
        # the longest first: a shaft or a string shows most
        for p in sorted(left - whole, key=lambda p: -full.long[p])[:40]: (whole if p in more else more).add(p)
    _normals(o)
    return {'left': len(left), 'more': len(more), 'whole': len(whole)}
