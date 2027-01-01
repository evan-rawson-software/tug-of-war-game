"""ink.py: the Ink Legend art set (assets/ink). What every unit and building script uses. Read INK.md first.

  from ink import *
  U = InkUnit('winterguard_knight', bones={...})     # the old Warband script's skeleton and clips, on new proportions
  U.use('base', 'chest'); T(loft([...]), 'plate', 1.1) ...
  U.kit(crest=..., shoulders=..., weapon=..., back=..., feet=..., sign=...)       # the seven element kits
  U.finish()

One material for everything. What a vertex is made of sits in the UV: u = palette slot (PAL), v = ink line weight. COLOR_0: r ao, g edge,
b part random, a = slot-specific (cloth: 0 top .. 1 hem; element shapes: 1 on the spine .. 0 on the edge, cut into hard colour bands).
Groups: base; R_0 R_1 R_2 (only that rarity); W_0 W_1 W_2 (only that finish: worn, good, flawless); blade_good, blade_worn;
E_<Element>_0 / _1 / _2 (from level 1, 4 and 9 up); E_<Element>_blade (level 9 up, in place of blade_*)."""
import sys, os, ast, json, struct, random, hashlib
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path[:0] = [HERE, os.path.join(REPO, 'tools', 'blender', 'v2')]
import bpy, bmesh, math
import numpy as np
import forge
from forge import *
import kit as K
LIGHT = bool(os.environ.get('INK_LIGHT'))     # only cuts the light copy anew (after a change to lighter.py, detail(), keep() or finish(light=)): the full model's file stays
QUICK = bool(os.environ.get('INK_QUICK'))     # a fast look: the unit's own element only, no shading baked, no light copy
OUT = os.environ.get('INK_OUT') or os.path.join(REPO, 'assets', 'ink')
DATA = json.load(open(os.path.join(REPO, 'godot', 'data', 'game_data.json')))
def heroes(d):
    """The hero buildings: the game's own, and those of heroes.json that it doesn't have yet (a model may be there before its hero is)."""
    h = d.get('HERO_BUILDINGS', []); return h + [q for q in json.load(open(os.path.join(HERE, 'heroes.json'))) if q['id'] not in {b['id'] for b in h}]
HEROES = heroes(DATA)
def drafts(d):
    """factions.json: the buildings of factions whose rules are still being made, so that their models can be built before the game has them. What the game's data has by the same unit or id counts instead."""
    al = [b for v in d.values() if isinstance(v, list) for b in v if isinstance(b, dict)]; ids = {b.get('id') for b in al}; un = {(b.get('unit') or {}).get('name') for b in al}
    return [q for q in json.load(open(os.path.join(HERE, 'factions.json'))) if q['id'] not in ids and (q.get('unit') or {'name': 0})['name'] not in un - {None}]
DRAFTS = drafts(DATA)
LEADERS = {(q.get('unit') or {}).get('name', '').lower().replace(' ', '_') for q in DATA['COMMANDER_BUILDINGS'] + HEROES + [q for q in DRAFTS if q['id'][:2] in ('c_', 'q_')]} - {''}
ELEMENTS = ['Fire', 'Frost', 'Storm', 'Earth', 'Shadow', 'Light', 'Aether']
from strokes import *
from kits import *
import lighter

# ------------------------------------------------------------------ units
def old_script(slug, patch):
    """The unit's Warband script (tools/blender/v2/units) as a module, its BONES changed by patch(BONES) before anything is built from them."""
    path = os.path.join(REPO, 'tools', 'blender', 'v2', 'units', slug + '.py'); src = open(path).read(); tree = ast.parse(src); last = None
    for i, n in enumerate(tree.body):
        s = ast.get_source_segment(src, n) or ''
        if s.startswith('BONES'): last = i
    tree.body[last + 1:last + 1] = ast.parse('BONES = __patch__(BONES)').body; ast.fix_missing_locations(tree)
    g = {'__name__': 'old_' + slug, '__file__': path, '__patch__': patch}; exec(compile(tree, path, 'exec'), g); return g

class InkUnit(K.Unit):
    """slug; bones: {name: new head (x, y, z)} or a function (BONES) -> BONES, to give the figure its Ink Legend proportions; every bone not
    named moves with its parent. old: the Warband script whose clips it plays (default: the same slug). U.H[bone] = where a bone's head is."""
    def __init__(self, slug, bones=None, old=None, tier=None, seed=11):
        def patch(B):
            if callable(bones): return bones(dict(B))
            out = {}; move = {}
            for k, (p, h) in B.items():
                d = move.get(p, V((0, 0, 0))) if p else V((0, 0, 0)); n = V(bones[k]) if bones and k in bones else V(h) + d
                move[k] = n - V(h); out[k] = (p, tuple(n))
            return out
        self.old = old_script(old or slug, patch)
        super().__init__(slug, self.old['BONES'])
        self.F = Forge(seed, reset=False); self.kits = {}; self.pal = {}
        self.actions = None; b = [q for q in DATA['BUILDINGS'] + DATA['COMMANDER_BUILDINGS'] + DATA.get('UNIQUE_BUILDINGS', []) + HEROES + DRAFTS if (q.get('unit') or {}).get('name', '').lower().replace(' ', '_') == slug]
        self.tier = tier if tier is not None else ({'Bronze': 0, 'Silver': 1}.get(b[0]['rarity'], 2) if b else 0); self.element = b[0]['element'] if b else 'Shadow'
    def use(self, group=None, bone=None):
        """What follows goes in this group and follows this bone."""
        if group: F.g = group
        if bone:
            if bone not in self.BONES: raise KeyError(f'no bone {bone}: ' + ' '.join(self.BONES))
            F.bone = bone
        return self
    def chain(self, o, *bones, axis=None):
        """Soft weights for cloth, tails, necks and backs: each vertex is shared by the two bones of the chain it lies between (by height, or along `axis`)."""
        pts = [self.H[b] for b in bones]; ax = V(axis).normalized() if axis else None
        def w(co):
            if ax: k = [p.dot(ax) for p in pts]; x = co.dot(ax)
            else:   # the place along the line through the bones' heads
                best = (1e9, 0, 0.)
                for i in range(len(pts) - 1):
                    d = pts[i + 1] - pts[i]; t = clamp((co - pts[i]).dot(d) / max(d.length_squared, 1e-9)); q = (pts[i] + d * t - co).length
                    if q < best[0] - 1e-6: best = (q, i, t)
                _, i, t = best; t = sm(0, 1, t); return {bones[i]: 1 - t, bones[i + 1]: t}
            if x <= min(k[0], k[-1]) or x >= max(k[0], k[-1]): return {bones[0 if abs(x - k[0]) < abs(x - k[-1]) else -1]: 1.}
            for i in range(len(k) - 1):
                if min(k[i], k[i + 1]) <= x <= max(k[i], k[i + 1]): t = sm(0, 1, (x - k[i]) / (k[i + 1] - k[i])); return {bones[i]: 1 - t, bones[i + 1]: t}
        for q in (o if isinstance(o, (list, tuple)) else [o]): F.wts[q.name] = w
        return o
    def soft(self, o, fn):
        """fn(co) -> {bone: weight}: any other blend (a belly between chest and hips)."""
        F.wts[o.name] = fn; return o
    def palette(self, **slots):
        """This model's own colours for slots 16 to 31: palette(own=('#light', '#middle', '#dark'), skin=...). own and ownD are free for anything."""
        for k, c in slots.items(): assert PAL[k] > 15 and len(c) == 3, k; self.pal[k] = list(c)
    def kit(self, **anchors):
        """The seven element kits on this body (kits.py): see INK.md for the anchors."""
        if QUICK and 'only' not in anchors: anchors['only'] = [self.element]
        # an emblem on swaying cloth: it bends with the cloth's bones, and lies as far in front of it as the cloth swings there (ink_head.gdshaderinc: 22 mm at the hem), or it would sink in
        import kits; plain, todo = kits.sign, []; signs = kits.aslist(anchors.get('sign'))
        def sign(e, on):
            q = signs[len(todo) % len(signs)]; todo.append(e); cl = [o for o in q.get('on') or [] if o.get('freev') and int(o.data.uv_layers['UV'].data[0].uv[0] * NPAL) in (3, 4, 23, 24)]
            if not cl: plain(e, on); return
            from mathutils.kdtree import KDTree
            M = q['M'] if 'M' in q else kits.place(q['at'], q.get('k', 1.), q.get('rot', (0, 0, 0))); I = M.inverted(); k = (M.to_3x3() @ V((0, 1, 0))).length; o = cl[0]; t = KDTree(len(o.data.vertices)); [t.insert(I @ v.co, v.index) for v in o.data.vertices]; t.balance(); n = len(F.new)
            def f(x, z):
                y = on(x, z); w = [(o['freev'][i], 1 / (d + 1e-4)) for _, i, d in t.find_n(V((x, y, z)), 4)]; a = sum(p * r for p, r in w) / sum(r for _, r in w); return y - min(.026 * a * a, .02) / k
            plain(e, f)
            if o.name in F.wts:
                for p in F.new[n:]: F.wts[p.name] = F.wts[o.name]
        kits.sign = sign
        try: build_kits(self, **anchors)
        finally: kits.sign = plain

    # ---------------------------------------------------------------- out
    def finish(self, actions=None, hit=None, ability_hit=None, light=None, occluders=None, stretch=1.0, rays=24):
        """actions: [(name, fn(unit), loop)] (default: the old script's act_idle, act_walk, act_attack, act_ability, act_die); hit frames default to the old meta's.
        light: the light copy's triangles at level 1 with its own element (default: as many as its shape needs, 3,500 to 4,500, a big one or a commander's up to 5,500)."""
        g = self.old; om = json.load(open(os.path.join(REPO, 'assets', 'units', 'v2', 'meta', self.slug + '.json'))) if os.path.exists(os.path.join(REPO, 'assets', 'units', 'v2', 'meta', self.slug + '.json')) else {}
        if actions is None: actions = [(n, g['act_' + n], n in ('idle', 'walk')) for n in ('idle', 'walk', 'attack', 'ability', 'die') if 'act_' + n in g]
        import moves; actions, say = moves.own(self, actions, hit if hit is not None else om.get('hit'), ability_hit if ability_hit is not None else om.get('abilityHit'))      # its own Ink Legend moves (moves/<slug>.py)
        hit, ability_hit = say['hit'], say['abilityHit']
        for os_ in F.groups.values():
            for o in os_:
                assert o.data.uv_layers.get('UV'), 'a part without T(...)'
                if o['bone'] not in self.BONES: raise KeyError(f"part in no bone: {o['bone']!r}")
        self.used = {o['bone'] for os_ in F.groups.values() for o in os_} | {b for os_ in F.groups.values() for o in os_ if o.name in F.wts for v in o.data.vertices for b in F.wts[o.name](v.co)}
        occ = {q: ['base'] for q in F.groups if q[0] in 'EW'}; occ.update(occluders or {})
        F.noao = {q for q in F.groups if q[0] == 'E' and not q.startswith('E_Earth')}
        F.bake(1 if QUICK else rays, .001 if QUICK else .35, occ)
        full, lite = write_groups(self, light or self._light); lite = [] if QUICK else lite
        ao = None
        for o in full + lite:
            if ao is None: ao = self._rig(o)
            else:
                o.parent = ao; md = o.modifiers.new('Armature', 'ARMATURE'); md.object = ao
        self.scn.render.fps = K.FPS; ao.animation_data_create(); made = []
        for name, fn, loop in actions:
            act = bpy.data.actions.new(name); act.use_fake_user = True; ao.animation_data.action = act; fn(self); made.append(act)
        for act in made: tr = ao.animation_data.nla_tracks.new(); tr.name = act.name; tr.strips.new(act.name, int(act.frame_range[0]), act)
        ao.animation_data.action = None
        os.makedirs(os.path.join(OUT, 'units', 'lod'), exist_ok=True); os.makedirs(os.path.join(OUT, 'units', 'meta'), exist_ok=True)
        for objs, path in ((full, os.path.join(OUT, 'units', self.slug + '.glb')), (lite, os.path.join(OUT, 'units', 'lod', self.slug + '.glb'))):
            if not objs or LIGHT and objs is full: continue
            export(objs + [ao], path, True); pack(path, objs is lite); import_file(path)
        fr = {a.name: int(a.frame_range[1]) for a in made}; el = self.element
        top = max(v.co.z for o in full if o.name == 'base' for v in o.data.vertices)
        t = tri_table(full); tl = tri_table(lite or full); mp = os.path.join(OUT, 'units', 'meta', self.slug + '.json')
        if LIGHT: meta = json.load(open(mp)); meta['light'] = looks(tl, el, self.tier); json.dump(meta, open(mp, 'w'), indent=1); print('INK LIGHT', self.slug, meta['light']); return
        meta = {'slug': self.slug, 'hit': hit if hit is not None else om.get('hit'), 'abilityHit': ability_hit if ability_hit is not None else om.get('abilityHit'), 'actions': fr, 'tier': self.tier, 'element': el, 'groups': t,
                'top': round(top, 3), 'mounts': self.kits.get('mounts', {}), 'tris': looks(t, el, self.tier), 'light': looks(tl, el, self.tier)}
        if self.pal: meta['palette'] = self.pal
        meta.update({k: v for k, v in say.items() if v is not None and k not in ('hit', 'abilityHit') and v != {}}); meta['stride'] = moves.stride(os.path.join(OUT, 'units', self.slug + '.glb'), say.get('stride'))
        meta = {k: v for k, v in meta.items() if v is not None or k in ('hit', 'abilityHit')}
        json.dump(meta, open(os.path.join(OUT, 'units', 'meta', self.slug + '.json'), 'w'), indent=1)
        print('INK UNIT', self.slug, 'full', meta['tris'], 'light', meta['light'], 'bytes', [os.path.getsize(q) for q in (os.path.join(OUT, 'units', p, self.slug + '.glb') for p in ('', 'lod')) if os.path.exists(q)], fr)
        self._warn(meta)

    def _light(self, count):
        """How many triangles the light copy gets: what a drawing true to a hundred and fiftieth of its height takes, within the budget."""
        top = max(v.co.z for o in F.groups['base'] for v in o.data.vertices); return max(3500, min(5500 if top > 2.8 or self.slug in LEADERS else 4500, count(top / 150)))
    def _warn(self, meta):
        """What the game would trip over."""
        p = os.path.join(REPO, 'assets', 'units', 'v2', 'lod', self.slug + '.glb')
        if not os.path.exists(p): return
        d = open(p, 'rb').read(); j = json.loads(d[20:20 + struct.unpack('<I', d[12:16])[0]]); b = d[28 + struct.unpack('<I', d[12:16])[0]:]
        m = j['meshes'][0]['primitives']; h = max(j['accessors'][q['attributes']['POSITION']]['max'][1] for q in m); had = set()
        sk = j['skins'][0]['joints']
        for q in m:
            a = j['accessors'][q['attributes']['JOINTS_0']]; v = j['bufferViews'][a['bufferView']]; n = {5121: np.uint8, 5123: np.uint16}[a['componentType']]
            x = np.frombuffer(b, n, a['count'] * 4, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, 4) if v.get('byteStride') in (None, 4 * n().itemsize) else np.zeros((0, 4), int)
            had |= {j['nodes'][sk[i]]['name'] for i in set(x[:, 0].tolist())}
        need = {'head', 'rhead', 'chest', 'rchest', 'torso', 'body', 'arm_L', 'arm_R', 'rarm_L', 'rarm_R', 'hand_L', 'hand_R', 'jaw', 'foot_L', 'foot_R', 'weapon', 'weapon_L', 'weapon_R', 'sword', 'axe', 'hammer', 'staff', 'spear', 'pike', 'lance', 'gun', 'rifle',
                'bow', 'cleaver', 'dagger', 'scythe', 'barrel', 'arrow', 'load', 'flash', 'tip', 'wheel_FL', 'wheel_FR', 'wheel_BL', 'wheel_BR', 'blade_L', 'blade_R', 'sword_L', 'sword_R', 'horns', 'beak', 'tail', 'nozzle', 'orb', 'l_shell'}
        miss = sorted((had & need) - self.used); w = []
        if miss: w.append('NO PARTS ON BONES (the old model has some there, the game reads them): ' + ' '.join(miss))
        if not .88 < meta['top'] / h < 1.14: w.append('base stands %.2f high, the old model %.2f: keep within about 10%%' % (meta['top'], h))
        t = meta['tris']; big = 15000 if h < 2.8 else 20000
        if t[0] < 7000: w.append('only %d triangles at level 1: the sample has 9,400' % t[0])
        if t[2] > big: w.append('%d triangles at the top: %d is the most' % (t[2], big))
        if not QUICK and meta['light'][0] > 5600: w.append('the light copy has %d triangles: 5,500 is the most' % meta['light'][0])
        for e in ELEMENTS:
            if not QUICK and not meta['groups'].get('E_%s_0' % e): w.append('no level 1 growths for ' + e)
        for q in w: print('WARN', self.slug, q)

def tucked(fn, bone):
    """A clip in which this bone's parts shrink to nothing: they do it where they belong (in the cup, the hand), not beside it, where the pen line would leave a speck."""
    def run(u):
        fn(u); cs = [c for c in K.fcurves_of(u.ao.animation_data.action) if '"%s"' % bone in c.data_path]; sc = [c for c in cs if c.data_path.endswith('scale')]
        for c in cs:
            if c.data_path.endswith('location'):
                for k in c.keyframe_points:
                    if sc and sc[0].evaluate(k.co.x) < .05: k.co.y = k.handle_left.y = k.handle_right.y = 0.
                c.update()
    return run

def tri_table(objs): return {o.name.replace('__L', ''): sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs}
def shown(n, el, tier, lev, roll, names):
    s = n.split('_'); own = lev > 1 and f'E_{el}_blade' in names
    if s[0] == 'R': return int(s[1]) == tier
    if s[0] == 'W': return int(s[1][0]) == roll
    if s[0] == 'blade': return not own and (s[1] == 'worn') == (roll == 0)
    if s[0] == 'E': return s[1] == el and (lev > 1 if s[2] == 'blade' else int(s[2]) <= lev)
    return True
def looks(t, el, tier): return [sum(k for n, k in t.items() if shown(n, el, tier, lev, roll, t)) for lev, roll in ((0, 1), (1, 1), (2, 2))]

# ------------------------------------------------------------------ light copies and files
def _slots(o):
    uv = o.data.uv_layers['UV'].data; return [int(uv[p.loop_start].uv[0] * NPAL) for p in o.data.polygons], [uv[p.loop_start].uv[1] for p in o.data.polygons]
def lighten(o, ratio):
    """Collapses a part to about ratio of its triangles; every face keeps one palette slot (from the nearest face it had)."""
    from mathutils.kdtree import KDTree
    n = sum(len(p.vertices) - 2 for p in o.data.polygons)
    if n * ratio < 6 or n < 14 or ratio >= .97: return o
    sl, wt = _slots(o); k = KDTree(len(sl))
    for p in o.data.polygons: k.insert(p.center, p.index)
    k.balance()
    d = o.modifiers.new('d', 'DECIMATE'); d.ratio = ratio; d.use_collapse_triangulate = True
    bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='d'); uv = o.data.uv_layers['UV'].data
    for p in o.data.polygons:
        near = k.find_n(p.center, 3); j = near[0][1]
        for l in p.loop_indices: uv[l].uv = ((sl[j] + .5) / NPAL, wt[j])
    sharpen(o, o.get('ang', 35)); return o
def write_groups(U, light, rig=True):
    """Joins each group into one object, and a lighter copy of it (name + __L): parts marked detail() are left out. Units are cut by lighter.py: one
    limit for all their parts, stricter for element growths, heads and what is marked keep(). Buildings: big round parts are cut most."""
    el, tier = U.element, U.tier; own = [g for g in F.groups if shown(g, el, tier, 0, 1, F.groups)]
    parts = [(g, o) for g in F.groups for o in F.groups[g]]
    def tc(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
    keep = sum(tc(o) for g, o in parts if g in own and not o.get('detail'))
    ratio = min(1., light / max(1, keep)) if not rig else 1.; full, lite, cuts, mine = [], [], [], []; copies = {g: [] for g in F.groups}
    for g, o in parts:
        ws = None
        if rig:
            fn = F.wts.get(o.name)
            if fn is None: vg = o.vertex_groups.new(name=o['bone']); vg.add(list(range(len(o.data.vertices))), 1., 'REPLACE')
            else:
                vgs = {}; ws = []
                for v in o.data.vertices:
                    w = {b: x for b, x in fn(v.co.copy()).items() if x > .004}; t = sum(w.values()); ws.append({b: x / t for b, x in w.items()})
                    for b, x in w.items():
                        if b not in vgs: vgs[b] = o.vertex_groups.new(name=b)
                        vgs[b].add([v.index], x / t, 'REPLACE')
        if o.get('detail') or QUICK: continue
        c = bpy.data.objects.new('L', o.data.copy()); bpy.context.scene.collection.objects.link(c); copies[g].append(c)
        for vg in o.vertex_groups: c.vertex_groups.new(name=vg.name)
        if rig:
            cuts.append(lighter.Part(c, ws, (1.3 if g[0] == 'E' else 1.25 if 'head' in o['bone'] or 'jaw' in o['bone'] else 1.) * min(1.7, o.get('keep', 1.) ** .4))); mine.append(g in own)
        else: n = tc(o); lighten(c, clamp(ratio * (1.25 if n < 60 else 1.) * o.get('keep', 1.), .12, 1.))
    if cuts: print('INK LIGHT', U.slug, 'cut to %.1f mm' % (1000 * lighter.cut_all(cuts, mine, light)))
    for g in list(F.groups):
        for objs, out, nm in ((F.groups[g], full, g), (copies[g], lite, g + '__L')):
            if not objs or LIGHT and out is full and g != 'base': continue
            bpy.ops.object.select_all(action='DESELECT')
            for o in objs: o.select_set(True)
            bpy.context.view_layer.objects.active = objs[0]
            if len(objs) > 1: bpy.ops.object.join()
            j = bpy.context.active_object; j.name = nm; j.data.name = nm; out.append(j)
            for k in list(j.keys()): del j[k]
    F.groups = {}
    return full, lite
def detail(o):
    """Marks a part (or parts) too small to see in a battle: the light copy leaves it out."""
    for q in (o if isinstance(o, (list, tuple)) else [o]): q['detail'] = 1
    return o
def keep(o, k=2.):
    """A part whose shape matters in the light copy: cut k times less than the rest."""
    for q in (o if isinstance(o, (list, tuple)) else [o]): q['keep'] = float(k)
    return o
def export(objs, path, anim):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    kw = dict(export_animations=True, export_animation_mode='NLA_TRACKS', export_skins=True, export_def_bones=False, export_force_sampling=True, export_optimize_animation_size=True) if anim else dict(export_animations=False)
    bpy.ops.export_scene.gltf(filepath=os.path.abspath(path), export_format='GLB', use_selection=True, export_yup=True, export_normals=True, export_texcoords=True, export_vertex_color='ACTIVE',
        export_all_vertex_colors=False, export_materials='NONE', export_extras=False, export_apply=False, **kw)
CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
def pack(path, cut=False, suns=()):
    """suns: pictures that go into the same file as Godot imports it (godot/ink/tools/pack_import.gd); their mark here has it imported again when only they change.
    Writes the smoothed normal of every corner into TANGENT (the pen line grows along it; the skeleton turns it with the body), and packs the file. cut: a light copy; its thin edges need the normals weighed by angle."""
    d = open(path, 'rb').read(); jl = struct.unpack('<I', d[12:16])[0]; j = json.loads(d[20:20 + jl]); b = d[28 + jl:]; out = bytearray(); views = []
    def read(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); n = NC[a['type']]; x = np.frombuffer(b, CT[a['componentType']], a['count'] * n, o).reshape(-1, n)
        return x.astype(np.float32) / {5120: 127, 5121: 255, 5122: 32767, 5123: 65535}[a['componentType']] if a.get('normalized') else x
    def view(y, st=None, target=None):
        while len(out) % 4: out.append(0)
        v = {'buffer': 0, 'byteOffset': len(out), 'byteLength': y.nbytes}
        if st: v['byteStride'] = st
        out.extend(y.tobytes()); views.append(v); return len(views) - 1
    had = set()
    for m in j.get('meshes', []):       # meshes alike share their numbers in the file: each gets its own, or they would be packed twice
        for p in m['primitives']:
            for q, k in [(p['attributes'], k) for k in p['attributes']] + [(p, 'indices')]:
                if q[k] in had: j['accessors'].append(dict(j['accessors'][q[k]])); q[k] = len(j['accessors']) - 1
                had.add(q[k])
    old = list(range(len(j['accessors']))); done = set()
    def put(i, y, ct, norm=False, ty=None, st=None):
        a = j['accessors'][i]; a['bufferView'] = view(y, st); a.pop('byteOffset', None); a['componentType'] = ct; a.pop('normalized', None)
        if norm: a['normalized'] = True
        if ty: a['type'] = ty
        if ct != 5126 or norm: a.pop('min', None); a.pop('max', None)
        done.add(i)
    for m in j.get('meshes', []):
        m['name'] = m.get('name', '').replace('__L', '')
        for p in m['primitives']:
            A = p['attributes']; P, N = read(A['POSITION']), read(A['NORMAL']); key = np.round(P * 2000).astype(np.int64)
            _, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.ravel(); s = np.zeros((inv.max() + 1, 3))
            if cut:
                t3 = read(p['indices']).reshape(-1, 3).astype(int); E = [P[t3[:, (k + 1) % 3]] - P[t3[:, k]] for k in range(3)]; fn = np.cross(E[0], -E[2]); fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12)
                for k in range(3): a_, b_ = E[k], -E[k - 1]; g = np.arccos(np.clip((a_ * b_).sum(1) / np.maximum(np.linalg.norm(a_, axis=1) * np.linalg.norm(b_, axis=1), 1e-12), -1, 1)); np.add.at(s, inv[t3[:, k]], fn * g[:, None])
            else: np.add.at(s, inv, N)
            L = np.linalg.norm(s, axis=1, keepdims=True); s = np.where(L > 1e-6, s / np.maximum(L, 1e-6), [0, 1, 0]); t = np.ones((len(P), 4), np.float32); t[:, :3] = s[inv]
            j['accessors'].append({'count': len(P), 'type': 'VEC4', 'componentType': 5120}); y = np.round(t * 127).astype(np.int8); put(len(j['accessors']) - 1, y, 5120, True, 'VEC4', 4); A['TANGENT'] = len(j['accessors']) - 1
            for k, i in list(A.items()):
                if i in done: continue
                x = read(i)
                if k == 'NORMAL': y = np.zeros((len(x), 4), np.int8); y[:, :3] = np.round(np.clip(x, -1, 1) * 127); put(i, y, 5120, True, 'VEC3', 4)
                elif k == 'COLOR_0':
                    y = np.full((len(x), 4), 255, np.uint8); y[:, :x.shape[1]] = np.round(np.clip(x, 0, 1) * 255); put(i, y, 5121, True, 'VEC4', 4)
                elif k.startswith('TEX'): put(i, np.round(np.clip(x, 0, 1) * 65535).astype(np.uint16), 5123, True, 'VEC2', 4)
                elif k == 'JOINTS_0': put(i, x.astype(np.uint8), 5121, False, 'VEC4', 4)
                elif k == 'WEIGHTS_0': y = np.round(x * 255).astype(np.int32); y[np.arange(len(y)), y.argmax(1)] += 255 - y.sum(1); put(i, y.astype(np.uint8), 5121, True, 'VEC4', 4)
                else: put(i, np.ascontiguousarray(x), 5126, False, None, None)
            x = read(p['indices']); put(p['indices'], x.astype(np.uint16) if x.max() < 65535 else x.astype(np.uint32), 5123 if x.max() < 65535 else 5125)
    for i in old:       # clips and bind poses as they are
        if i not in done and 'bufferView' in j['accessors'][i]:
            a = j['accessors'][i]; x = np.ascontiguousarray(read(i)) if not a.get('normalized') else None
            if x is None: continue
            keepmm = a.get('min'), a.get('max'); put(i, x, a['componentType'])
            if keepmm[0]: a['min'], a['max'] = keepmm
    for n in j.get('nodes', []): n['name'] = n.get('name', '').replace('__L', '')
    while len(out) % 4: out.append(0)
    if suns: j['asset']['extras'] = {'suns': hashlib.md5(b''.join(open(f, 'rb').read() for f in suns)).hexdigest()}
    j['bufferViews'] = views; j['buffers'] = [{'byteLength': len(out)}]; j['extensionsUsed'] = ['KHR_mesh_quantization']       # Godot reads the packed numbers, but refuses a file that says it must know the extension
    s = json.dumps(j, separators=(',', ':')).encode(); s += b' ' * (-len(s) % 4)
    open(path, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(s) + len(out)) + struct.pack('<I4s', len(s), b'JSON') + s + struct.pack('<I4s', len(out), b'BIN\0') + out)
def import_file(path):
    """The import settings Godot must use: no generated detail levels, no compression (it would bend the smoothed normals)."""
    p = path + '.import'
    if os.path.exists(p): return
    open(p, 'w').write('[remap]\n\nimporter="scene"\nimporter_version=1\ntype="PackedScene"\n\n[deps]\n\n[params]\n\nnodes/use_name_suffixes=false\nnodes/use_node_type_suffixes=false\nmeshes/ensure_tangents=false\nmeshes/generate_lods=false\nmeshes/create_shadow_meshes=false\nmeshes/light_baking=0\nmeshes/force_disable_compression=true\nimport_script/path="res://godot/ink/tools/pack_import.gd"\nanimation/import=true\nanimation/fps=24\n')
