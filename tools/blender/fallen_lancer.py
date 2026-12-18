# Fallen Lancer: model, rig, painted texture, animations, glTF export, preview renders.
# Made with Blender 5 as a Python module (pip install bpy): python fallen_lancer.py all  writes out/fallen_lancer.glb.
# render_strips.py renders the walk, attack and die frames used as the viewer's fallback picture.
# Run: /home/claude/bl/bin/python lancer.py [stage]   stage = model | bake | anim | all
# Conventions: Blender Z up, the unit faces -Y (glTF +Z). The unit's right side is -X.
# Every bone points along +Y with roll 0, so pose rotations are in armature axes.
import bpy, bmesh, math, sys, os, random
from mathutils import Vector, Matrix, Euler

OUT = '/home/claude/blend/out'
os.makedirs(OUT, exist_ok=True)
STAGE = sys.argv[-1] if len(sys.argv) > 1 else 'all'
random.seed(7)

bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene

def hexc(h, a=1.0):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (a,)

# ---------- paint materials (used only for the bake) ----------
# kind: metal, gold, cloth (team), leather, feather, glow, wood
PAINT = {
    'steel':   ('#4a4e66', 'metal'),
    'steelD':  ('#30324a', 'metal'),
    'gold':    ('#d8a243', 'gold'),
    'team':    ('#e9e5df', 'cloth'),
    'teamD':   ('#c9c3bb', 'cloth'),
    'leather': ('#5d3f2d', 'leather'),
    'feather': ('#2b2633', 'feather'),
    'glow':    ('#ffe6a8', 'glow'),
    'wood':    ('#4a3426', 'wood'),
    'blade':   ('#aeb6c4', 'metal'),
}
MATS = {}

def paint_mat(name):
    if name in MATS: return MATS[name]
    hexv, kind = PAINT[name]
    m = bpy.data.materials.new('P_' + name)
    m['kind'] = kind; m['base'] = hexv
    MATS[name] = m
    return m

# ---------- geometry helpers ----------
PARTS = []

def finish(o, mat, bone, bevel=0.0, seg=2, smooth=True, sub=0):
    if bevel > 0:
        b = o.modifiers.new('bv', 'BEVEL'); b.width = bevel; b.segments = seg; b.limit_method = 'ANGLE'; b.angle_limit = math.radians(40)
    if sub:
        s = o.modifiers.new('sub', 'SUBSURF'); s.levels = sub; s.render_levels = sub
    bpy.context.view_layer.objects.active = o
    for md in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=md.name)
    o.data.materials.append(paint_mat(mat))
    vg = o.vertex_groups.new(name=bone); vg.add(list(range(len(o.data.vertices))), 1.0, 'REPLACE')
    if smooth:
        for p in o.data.polygons: p.use_smooth = True
    PARTS.append(o)
    return o

def place(o, loc, rot=(0, 0, 0), scale=(1, 1, 1)):
    o.location = loc; o.rotation_euler = Euler(rot, 'XYZ'); o.scale = scale
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return o

def box(mat, bone, size, loc, rot=(0, 0, 0), bevel=0.03, seg=2, taper=None, smooth=True):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.active_object
    if taper:  # scale the top face (x, y)
        bm = bmesh.new(); bm.from_mesh(o.data)
        for v in bm.verts:
            if v.co.z > 0: v.co.x *= taper[0]; v.co.y *= taper[1]
        bm.to_mesh(o.data); bm.free()
    place(o, loc, rot, size)
    return finish(o, mat, bone, bevel, seg, smooth)

def cyl(mat, bone, r1, r2, depth, loc, rot=(0, 0, 0), n=10, bevel=0.0, smooth=True):
    bpy.ops.mesh.primitive_cone_add(vertices=n, radius1=r1, radius2=r2, depth=depth)
    o = bpy.context.active_object
    place(o, loc, rot)
    return finish(o, mat, bone, bevel, 1, smooth)

def ball(mat, bone, r, loc, scale=(1, 1, 1), rot=(0, 0, 0), seg=12, rings=8):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=r)
    o = bpy.context.active_object
    place(o, loc, rot, scale)
    return finish(o, mat, bone)

def torus(mat, bone, R, r, loc, rot=(0, 0, 0), arc=1.0, seg=24, rseg=6):
    bm = bmesh.new()
    rings = []
    n = max(4, int(seg * arc))
    for i in range(n + 1):
        a = 2 * math.pi * arc * i / n
        ring = []
        for j in range(rseg):
            b = 2 * math.pi * j / rseg
            x = (R + r * math.cos(b)) * math.cos(a); y = (R + r * math.cos(b)) * math.sin(a); z = r * math.sin(b)
            ring.append(bm.verts.new((x, y, z)))
        rings.append(ring)
    for i in range(n):
        for j in range(rseg):
            bm.faces.new((rings[i][j], rings[i][(j + 1) % rseg], rings[i + 1][(j + 1) % rseg], rings[i + 1][j]))
    if arc < 1:
        bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
    me = bpy.data.meshes.new('tor'); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('tor', me); scn.collection.objects.link(o)
    place(o, loc, rot)
    return finish(o, mat, bone)

def mesh_from(verts, faces, mat, bone, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), bevel=0.0, smooth=True, solid=0.0, sub=0):
    me = bpy.data.meshes.new('m'); me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new('m', me); scn.collection.objects.link(o)
    if solid:
        s = o.modifiers.new('so', 'SOLIDIFY'); s.thickness = solid; s.offset = 0
        bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='so')
    place(o, loc, rot, scale)
    return finish(o, mat, bone, bevel, 1, smooth, sub)

def feather(bone, length, width, root, dirv, mat='feather', notch=False):
    # a long feather blade along local +X, width along local Z, then turned so it points along dirv
    # with its flat face toward +Y (the back of the unit)
    pts = [(0.18, 0.5), (0.55, 0.62), (0.85, 0.42)]
    top = [(0, 0)] + pts + [(1.0, 0.0)]
    bot = [(x, -y * 0.5) for x, y in reversed(pts)]
    if notch: bot[1] = (bot[1][0], -0.02)
    loc = []
    for x, z in top + bot:
        loc.append(Vector((length * x, 0.03 * math.sin(x * math.pi) * length, width * z)))
    X = dirv.normalized()
    Y = Vector((0, 1, 0)); Y = (Y - X * X.dot(Y)).normalized()
    Z = X.cross(Y)
    M = Matrix((X, Y, Z)).transposed()
    verts = [tuple(Vector(root) + M @ p) for p in loc]
    return mesh_from(verts, [list(range(len(verts)))], mat, bone, solid=0.014, smooth=False)

# ---------- skeleton ----------
# name: (parent, head)
BONES = {
    'root':    (None,      (0, 0, 0)),
    'hips':    ('root',    (0, 0, 0.94)),
    'spine':   ('hips',    (0, 0, 1.06)),
    'chest':   ('spine',   (0, 0, 1.28)),
    'head':    ('chest',   (0, 0, 1.56)),
    'halo':    ('head',    (0, 0.12, 2.02)),
    'arm_R':   ('chest',   (-0.4, 0, 1.46)),
    'fore_R':  ('arm_R',   (-0.44, 0, 1.15)),
    'hand_R':  ('fore_R',  (-0.45, -0.04, 0.88)),
    'lance':   ('hand_R',  (-0.45, -0.04, 0.88)),
    'arm_L':   ('chest',   (0.4, 0, 1.46)),
    'fore_L':  ('arm_L',   (0.44, 0, 1.15)),
    'hand_L':  ('fore_L',  (0.45, -0.04, 0.88)),
    'shield':  ('fore_L',  (0.55, -0.02, 1.0)),
    'thigh_R': ('hips',    (-0.15, 0, 0.9)),
    'shin_R':  ('thigh_R', (-0.16, 0, 0.5)),
    'foot_R':  ('shin_R',  (-0.16, 0.02, 0.12)),
    'thigh_L': ('hips',    (0.15, 0, 0.9)),
    'shin_L':  ('thigh_L', (0.16, 0, 0.5)),
    'foot_L':  ('shin_L',  (0.16, 0.02, 0.12)),
    'wing_R':  ('chest',   (-0.12, 0.2, 1.4)),
    'wtip_R':  ('wing_R',  (-0.62, 0.42, 1.78)),
    'wing_L':  ('chest',   (0.12, 0.2, 1.4)),
    'wtip_L':  ('wing_L',  (0.62, 0.42, 1.78)),
    'pennon':  ('lance',   (-0.45, -0.04, 2.55)),
}
H = {k: Vector(v[1]) for k, v in BONES.items()}

# ---------- the model ----------
def side(sx, name): return name + ('_L' if sx > 0 else '_R')

def build():
    # legs: cuisses, knee cops, greaves, sabatons; a dark leather layer under the plates
    for sx in (-1, 1):
        th, sh, ft = side(sx, 'thigh'), side(sx, 'shin'), side(sx, 'foot')
        x = 0.16 * sx
        cyl('leather', th, 0.105, 0.09, 0.42, (x, 0, 0.71))
        box('steel', th, (0.23, 0.25, 0.4), (x, -0.01, 0.7), taper=(0.85, 0.85), bevel=0.05)
        box('gold', th, (0.235, 0.255, 0.04), (x, -0.01, 0.885), bevel=0.012)
        ball('steelD', sh, 0.12, (x, -0.04, 0.52), scale=(1, 0.95, 0.95))
        box('steel', sh, (0.2, 0.22, 0.32), (x, -0.01, 0.31), taper=(1.15, 1.1), bevel=0.05)
        box('gold', sh, (0.04, 0.03, 0.3), (x, -0.125, 0.31), bevel=0.01)
        cyl('steelD', sh, 0.07, 0.07, 0.04, (x, -0.1, 0.48), rot=(math.pi / 2, 0, 0), n=8)  # knee spike base
        cyl('steel', sh, 0.05, 0.0, 0.12, (x, -0.16, 0.48), rot=(math.pi / 2, 0, 0), n=6, smooth=False)
        box('steelD', ft, (0.2, 0.36, 0.12), (x, -0.08, 0.07), taper=(0.9, 0.85), bevel=0.04)
        box('steel', ft, (0.17, 0.16, 0.08), (x, -0.25, 0.06), rot=(0.25, 0, 0), bevel=0.03)
    # hips: faulds, a team cloth tabard front and back, belt with gold buckle
    box('steelD', 'hips', (0.5, 0.34, 0.2), (0, 0, 0.98), bevel=0.06)
    box('leather', 'hips', (0.54, 0.37, 0.07), (0, 0, 1.06), bevel=0.02)
    box('gold', 'hips', (0.13, 0.05, 0.1), (0, -0.19, 1.06), bevel=0.02)
    for sx in (-1, 1):
        box('steel', 'hips', (0.2, 0.3, 0.2), (0.22 * sx, -0.01, 0.94), rot=(0, -0.25 * sx, 0), bevel=0.05)  # tassets
    # tabard panels, cut into a tattered hem
    tab = [(-0.15, 0, 0.02), (0.15, 0, 0.02), (0.13, -0.01, -0.36), (0.07, -0.02, -0.3), (0.02, -0.02, -0.42), (-0.05, -0.02, -0.33), (-0.13, -0.01, -0.4)]
    mesh_from(tab, [list(range(len(tab)))[::-1]], 'team', 'hips', (0, -0.2, 1.0), solid=0.025, bevel=0.006)
    mesh_from(tab, [list(range(len(tab)))], 'teamD', 'hips', (0, 0.19, 1.0), solid=0.025, bevel=0.006)
    # torso: a breastplate over a team surcoat, gold trim, a glowing heart gem
    box('team', 'spine', (0.5, 0.34, 0.3), (0, 0, 1.18), taper=(1.15, 1.05), bevel=0.08)
    box('steel', 'chest', (0.6, 0.4, 0.36), (0, -0.01, 1.38), taper=(1.12, 1.0), bevel=0.1, seg=3)
    box('steelD', 'chest', (0.48, 0.42, 0.12), (0, 0.0, 1.21), taper=(1.2, 1.0), bevel=0.04)
    box('gold', 'chest', (0.05, 0.05, 0.3), (0, -0.215, 1.38), bevel=0.015)
    box('gold', 'chest', (0.68, 0.43, 0.04), (0, -0.01, 1.55), bevel=0.015)
    ball('glow', 'chest', 0.05, (0, -0.23, 1.42), scale=(1, 0.6, 1.2), seg=8, rings=6)
    box('steelD', 'chest', (0.26, 0.2, 0.1), (0, 0.0, 1.58), bevel=0.04)  # gorget
    # back plate for the wings to sit on
    box('steelD', 'chest', (0.42, 0.1, 0.3), (0, 0.2, 1.4), bevel=0.04)
    # head: a great helm with a cross visor that glows, a crest of dark feathers
    box('steel', 'head', (0.3, 0.3, 0.24), (0, -0.01, 1.71), taper=(1.0, 1.0), bevel=0.06, seg=3)
    ball('steel', 'head', 0.165, (0, 0.0, 1.81), scale=(0.95, 1.0, 0.95), seg=14, rings=9)
    box('steelD', 'head', (0.34, 0.06, 0.06), (0, -0.16, 1.82), rot=(0.25, 0, 0), bevel=0.02)  # brow
    for sx in (-1, 1): box('steelD', 'head', (0.06, 0.24, 0.2), (0.15 * sx, 0.0, 1.7), rot=(0, 0, 0.12 * sx), bevel=0.02)  # cheek flares
    box('steelD', 'head', (0.32, 0.34, 0.06), (0, -0.01, 1.62), bevel=0.02)
    box('glow', 'head', (0.2, 0.03, 0.035), (0, -0.17, 1.76), bevel=0.01)
    box('glow', 'head', (0.035, 0.03, 0.12), (0, -0.17, 1.71), bevel=0.01)
    box('gold', 'head', (0.04, 0.3, 0.05), (0, -0.0, 1.965), bevel=0.015)
    for i, sx in enumerate((0, -1, 1)):
        feather('head', 0.36 - abs(sx) * 0.07, 0.06, Vector((0.03 * sx, 0.0, 1.93)), Vector((0.25 * sx, 0.8, 0.55)))
    # broken halo above and behind the head
    torus('glow', 'halo', 0.2, 0.022, H['halo'], rot=(math.pi / 2 - 0.4, 0.25, 0.9), arc=0.78, seg=28, rseg=6)
    ball('glow', 'halo', 0.03, H['halo'] + Vector((0.14, 0.06, 0.14)), seg=6, rings=4)  # a falling shard
    # arms: huge pauldrons, rerebrace, couter, vambrace, gauntlet
    for sx in (-1, 1):
        ar, fo, ha = side(sx, 'arm'), side(sx, 'fore'), side(sx, 'hand')
        sh = H[ar]
        ball('steel', ar, 0.19, sh + Vector((0.04 * sx, 0, 0.05)), scale=(1.15, 1.1, 0.9), seg=14, rings=9)
        ball('gold', ar, 0.2, sh + Vector((0.05 * sx, 0, 0.0)), scale=(1.12, 1.08, 0.25), seg=14, rings=5)
        ball('steelD', ar, 0.17, sh + Vector((0.07 * sx, 0, -0.06)), scale=(1.1, 1.05, 0.6), seg=12, rings=7)
        cyl('steel', ar, 0.04, 0.0, 0.18, sh + Vector((0.06 * sx, 0.02, 0.22)), rot=(0, -0.35 * sx, 0), n=6, smooth=False)  # spike
        cyl('steel', ar, 0.03, 0.0, 0.13, sh + Vector((0.16 * sx, 0.02, 0.15)), rot=(0, -0.9 * sx, 0), n=6, smooth=False)
        cyl('leather', ar, 0.085, 0.08, 0.3, (sh.x + 0.02 * sx, 0, 1.3))
        ball('steelD', fo, 0.09, H[fo], scale=(1, 1.05, 0.9), seg=10, rings=7)
        cyl('steel', fo, 0.085, 0.105, 0.24, (H[fo].x, -0.01, 1.0), n=12, bevel=0.01)
        cyl('gold', fo, 0.11, 0.11, 0.035, (H[fo].x, -0.01, 0.9), n=12)
        hw = H[ha]
        box('steelD', ha, (0.15, 0.16, 0.15), hw + Vector((0, 0, -0.06)), bevel=0.05)
        box('steel', ha, (0.16, 0.12, 0.06), hw + Vector((0, -0.04, -0.01)), bevel=0.02)  # cuff
    # lance: a long shaft, a gold vamplate, a long leaf head, a team pennon
    L = H['lance']
    cyl('wood', 'lance', 0.032, 0.032, 2.3, L + Vector((0, 0, 0.45)), n=8)
    cyl('steelD', 'lance', 0.045, 0.045, 0.07, L + Vector((0, 0, -0.62)), n=8)
    cyl('leather', 'lance', 0.038, 0.038, 0.32, L + Vector((0, 0, 0.0)), n=8)
    cyl('gold', 'lance', 0.035, 0.13, 0.24, L + Vector((0, 0, 0.3)), n=12, smooth=True)  # vamplate cone
    cyl('steelD', 'lance', 0.05, 0.05, 0.05, L + Vector((0, 0, 1.55)), n=8)
    blade = [(0, 0, 0), (0.07, 0, 0.12), (0.055, 0, 0.42), (0, 0, 0.62), (-0.055, 0, 0.42), (-0.07, 0, 0.12)]
    mesh_from(blade, [list(range(6))], 'blade', 'lance', L + Vector((0, 0, 1.57)), solid=0.03, smooth=False)
    pen = [(0, 0, 0), (0.42, 0, -0.02), (0.3, 0, -0.08), (0.44, 0, -0.16), (0, 0, -0.2)]
    mesh_from(pen, [list(range(5))], 'team', 'pennon', H['pennon'] + Vector((0.0, 0, 0.02)), rot=(0, 0, 0.6), solid=0.015)
    # kite shield on the left forearm: a dark face, a gold rim, a team field, a fallen star
    S0 = H['shield']
    kite = [(0, 0.36), (0.22, 0.28), (0.25, 0.08), (0.14, -0.26), (0, -0.48), (-0.14, -0.26), (-0.25, 0.08), (-0.22, 0.28)]
    shp = lambda pts, sc: [(x * sc, 0, z * sc) for x, z in pts]
    mesh_from(shp(kite, 1.0), [list(range(8))], 'gold', 'shield', S0 + Vector((0.04, 0, 0)), rot=(0, 0, math.pi / 2), solid=0.05, bevel=0.012, smooth=False)
    mesh_from(shp(kite, 0.86), [list(range(8))[::-1]], 'steelD', 'shield', S0 + Vector((0.075, 0, -0.01)), rot=(0, 0, math.pi / 2), solid=0.03, bevel=0.01, smooth=False)
    mesh_from(shp(kite, 0.55), [list(range(8))[::-1]], 'team', 'shield', S0 + Vector((0.095, 0, 0.0)), rot=(0, 0, math.pi / 2), solid=0.02, bevel=0.006, smooth=False)
    star = []
    for i in range(8):
        a = math.pi / 2 + i * math.pi / 4; r = 0.09 if i % 2 == 0 else 0.035
        star.append((r * math.cos(a), 0, r * math.sin(a) - 0.04))
    mesh_from(star, [list(range(8))[::-1]], 'glow', 'shield', S0 + Vector((0.11, 0, 0.0)), rot=(0, 0, math.pi / 2), solid=0.012, smooth=False)
    # wings: a bone arm, then rows of black feathers fanned along it, some torn
    for sx in (-1, 1):
        wb, wt = side(sx, 'wing'), side(sx, 'wtip')
        r0, r1 = H[wb], H[wt]
        d = (r1 - r0)
        arm = r0 + d * 0.5
        cyl('steelD', wb, 0.05, 0.035, d.length, arm, rot=d.to_track_quat('Z', 'Y').to_euler(), n=7)
        tipd = Vector((0.55 * sx, 0.22, 0.12))
        cyl('steelD', wt, 0.035, 0.012, tipd.length, r1 + tipd * 0.5, rot=tipd.to_track_quat('Z', 'Y').to_euler(), n=6)
        # primaries fan from the tip arm, secondaries hang from the inner arm, two rows of coverts over the arm
        for i in range(9):
            t = i / 8
            p = r1 + tipd * (1 - t * 0.95) + Vector((0, 0.01 * i, 0))
            ang = -0.25 - 1.0 * t
            feather(wt, 0.86 - 0.3 * t, 0.15, p, Vector((math.cos(ang) * sx, 0.1, math.sin(ang))), notch=(i % 3 == 1))
        for i in range(8):
            t = i / 7
            p = r0 + d * (0.25 + 0.75 * t) + Vector((0, 0.03, 0))
            feather(wb, 0.5 + 0.3 * t, 0.14, p, Vector((0.25 * sx * (0.2 + t), 0.16, -1.0)), notch=(i % 3 == 0))
        for row, (ln, off) in enumerate(((0.34, 0.05), (0.2, 0.07))):
            for i in range(7):
                t = i / 6
                p = r0 + d * (0.1 + 0.9 * t) + Vector((0, off, 0.03))
                if row == 0 and i > 4: p = r1 + tipd * (0.2 * (i - 4)) + Vector((0, off, 0.02))
                feather(wb if t < 0.9 or row else wt, ln, 0.11, p, Vector((0.4 * sx, 0.2, -0.9)))

build()
print('parts', len(PARTS), 'tris', sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in PARTS))

# ---------- preview rig ----------
def rig_scene(res=420, samples=12):
    scn.render.engine = 'CYCLES'; scn.cycles.device = 'CPU'; scn.cycles.samples = samples
    scn.render.resolution_x = res; scn.render.resolution_y = int(res * 1.15); scn.render.film_transparent = True
    scn.view_settings.view_transform = 'Standard'
    w = bpy.data.worlds.new('w'); scn.world = w
    w.node_tree.nodes['Background'].inputs[0].default_value = (0.35, 0.37, 0.42, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.9
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); scn.collection.objects.link(sun)
    sun.data.energy = 3.2; sun.rotation_euler = Euler((0.75, 0.15, -0.6), 'XYZ')
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); scn.collection.objects.link(cam); scn.camera = cam
    cam.data.type = 'ORTHO'; cam.data.ortho_scale = 3.3
    return cam

def aim(cam, yaw_deg, pitch_deg=12, target=(0, 0, 1.15), dist=8):
    y, p = math.radians(yaw_deg), math.radians(pitch_deg)
    # yaw 0: looking at the unit's front (camera on -Y)
    pos = Vector(target) + Vector((math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p))) * dist
    cam.location = pos
    cam.rotation_euler = (Vector(target) - pos).to_track_quat('-Z', 'Y').to_euler()

def flat_preview_mats():
    for name, m in MATS.items():
        hexv, kind = PAINT[name]
        nt = m.node_tree; bs = nt.nodes['Principled BSDF']
        bs.inputs['Base Color'].default_value = hexc(hexv)
        bs.inputs['Roughness'].default_value = 0.45 if kind in ('metal', 'gold') else 0.85
        bs.inputs['Metallic'].default_value = 0.0
        if kind == 'glow':
            bs.inputs['Emission Color'].default_value = hexc('#ffd27a'); bs.inputs['Emission Strength'].default_value = 3

if STAGE == 'model':
    flat_preview_mats()
    cam = rig_scene()
    for yaw in (30, 160):
        aim(cam, yaw); scn.render.filepath = f'{OUT}/model_{yaw}.png'; bpy.ops.render.render(write_still=True)

# ---------- join, unwrap, bake the painted texture ----------
TEX = 1024

def join_all():
    bpy.ops.object.select_all(action='DESELECT')
    for o in PARTS: o.select_set(True)
    bpy.context.view_layer.objects.active = PARTS[0]
    bpy.ops.object.join()
    o = bpy.context.active_object; o.name = 'FallenLancer'; o.data.name = 'FallenLancer'
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.remove_doubles(threshold=0.0005)
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.004, area_weight=0.0, scale_to_bounds=False)
    bpy.ops.uv.pack_islands(margin=0.004)
    bpy.ops.object.mode_set(mode='OBJECT')
    return o

def N(nt, kind, **kw):
    n = nt.nodes.new(kind)
    for k, v in kw.items():
        if k == 'op': n.operation = v
        else: setattr(n, k, v)
    return n

def L(nt, a, b): nt.links.new(a, b)

def vmath(nt, op, a, b=None, scale=None):
    n = N(nt, 'ShaderNodeVectorMath', op=op)
    for i, x in enumerate((a, b)):
        if x is None: continue
        if isinstance(x, (tuple, list)): n.inputs[i].default_value = x[:3]
        else: L(nt, x, n.inputs[i])
    if scale is not None: n.inputs['Scale'].default_value = scale
    return n.outputs[0]

def smath(nt, op, a, b=None, clamp=False):
    n = N(nt, 'ShaderNodeMath', op=op); n.use_clamp = clamp
    for i, x in enumerate((a, b)):
        if x is None: continue
        if isinstance(x, (int, float)): n.inputs[i].default_value = x
        else: L(nt, x, n.inputs[i])
    return n.outputs[0]

def lerp_col(nt, f, a, b):  # a + (b - a) * f, f scalar socket or float
    d = vmath(nt, 'SUBTRACT', b, a)
    if isinstance(f, (int, float)): sc = vmath(nt, 'SCALE', d, scale=f)
    else:
        n = N(nt, 'ShaderNodeVectorMath', op='SCALE'); L(nt, d, n.inputs[0]); L(nt, f, n.inputs['Scale']); sc = n.outputs[0]
    return vmath(nt, 'ADD', a, sc)

def bake_mats(img):
    # The texture carries all the lighting, the way hand-painted game art does: a painted key light from above and
    # the unit's front right, cool purple shadows, warm lights, dark crevices, bright worn edges, brushy value noise,
    # and scratches on the metal.
    LIGHT = Vector((-0.45, -0.6, 0.75)).normalized()
    for name, m in MATS.items():
        hexv, kind = PAINT[name]
        nt = m.node_tree; nt.nodes.clear()
        out = N(nt, 'ShaderNodeOutputMaterial'); em = N(nt, 'ShaderNodeEmission')
        L(nt, em.outputs[0], out.inputs['Surface'])
        base = hexc(hexv)[:3]
        tex = N(nt, 'ShaderNodeTexImage'); tex.image = img
        if kind == 'glow':
            em.inputs['Color'].default_value = base + (1,); nt.nodes.active = tex; continue
        geo = N(nt, 'ShaderNodeNewGeometry')
        bev = N(nt, 'ShaderNodeBevel'); bev.samples = 8; bev.inputs['Radius'].default_value = 0.022
        ao = N(nt, 'ShaderNodeAmbientOcclusion'); ao.samples = 16; ao.inputs['Distance'].default_value = 0.3
        nl = N(nt, 'ShaderNodeVectorMath', op='DOT_PRODUCT'); L(nt, bev.outputs['Normal'], nl.inputs[0]); nl.inputs[1].default_value = tuple(LIGHT)
        sep = N(nt, 'ShaderNodeSeparateXYZ'); L(nt, bev.outputs['Normal'], sep.inputs[0])
        # light amount 0..1: wrapped key light plus a little sky from above
        lam = smath(nt, 'ADD', smath(nt, 'MULTIPLY', smath(nt, 'ADD', nl.outputs['Value'], 0.6), 0.55), smath(nt, 'MULTIPLY', sep.outputs['Z'], 0.15))
        aoc = smath(nt, 'POWER', ao.outputs['AO'], 1.4)
        lam = smath(nt, 'MULTIPLY', lam, smath(nt, 'ADD', smath(nt, 'MULTIPLY', aoc, 0.75), 0.25), clamp=True)
        # brush strokes: noise stretched along the height, so the wobble reads as vertical strokes
        mp = N(nt, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = (9, 9, 2.5); L(nt, geo.outputs['Position'], mp.inputs['Vector'])
        nz = N(nt, 'ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.2; nz.inputs['Detail'].default_value = 4.0; nz.inputs['Distortion'].default_value = 1.2
        L(nt, mp.outputs[0], nz.inputs['Vector'])
        lam = smath(nt, 'ADD', lam, smath(nt, 'MULTIPLY', smath(nt, 'SUBTRACT', nz.outputs['Fac'], 0.5), 0.28), clamp=True)
        shadow = tuple(c * k for c, k in zip(base, (0.38, 0.34, 0.55)))
        mid = base
        lit = tuple(min(1, c * k + 0.02) for c, k in zip(base, (1.45, 1.35, 1.15)))
        lo = smath(nt, 'MULTIPLY', lam, 2.0, clamp=True)
        hi_f = smath(nt, 'MULTIPLY', smath(nt, 'SUBTRACT', lam, 0.5), 2.0, clamp=True)
        col = lerp_col(nt, lo, shadow, mid)
        col = lerp_col(nt, hi_f, col, lit)
        # worn edges: where the bevelled normal turns away from the true normal
        ed = N(nt, 'ShaderNodeVectorMath', op='DOT_PRODUCT'); L(nt, bev.outputs['Normal'], ed.inputs[0]); L(nt, geo.outputs['Normal'], ed.inputs[1])
        edge = smath(nt, 'MULTIPLY', smath(nt, 'SUBTRACT', 0.995, ed.outputs['Value']), 40.0, clamp=True)
        if kind in ('metal', 'gold'):
            hi = (1.0, 0.9, 0.62) if kind == 'gold' else tuple(min(1, c * 3.2 + 0.18) for c in base)
            # chipped edges are brighter where the light reaches
            col = lerp_col(nt, smath(nt, 'MULTIPLY', edge, smath(nt, 'ADD', smath(nt, 'MULTIPLY', lam, 0.6), 0.3)), col, hi)
            spec = smath(nt, 'POWER', smath(nt, 'MAXIMUM', nl.outputs['Value'], 0.0), 8.0)
            col = lerp_col(nt, smath(nt, 'MULTIPLY', spec, 0.6 if kind == 'gold' else 0.5), col, hi)
            # scratches: thin bright noise streaks
            sc = N(nt, 'ShaderNodeTexNoise'); sc.inputs['Scale'].default_value = 26.0; sc.inputs['Detail'].default_value = 1.0
            mp2 = N(nt, 'ShaderNodeMapping'); mp2.inputs['Scale'].default_value = (1, 1, 6); mp2.inputs['Rotation'].default_value = (0.4, 0.2, 0.7)
            L(nt, geo.outputs['Position'], mp2.inputs['Vector']); L(nt, mp2.outputs[0], sc.inputs['Vector'])
            scr = smath(nt, 'MULTIPLY', smath(nt, 'SUBTRACT', sc.outputs['Fac'], 0.7), 5.0, clamp=True)
            col = lerp_col(nt, smath(nt, 'MULTIPLY', scr, 0.35), col, hi)
        else:
            hi = tuple(min(1, c * 2.0 + 0.06) for c in base)
            col = lerp_col(nt, smath(nt, 'MULTIPLY', edge, 0.45), col, hi)
            if kind == 'feather':  # a cold sheen on the upper faces, like a raven's wing
                col = lerp_col(nt, smath(nt, 'MULTIPLY', smath(nt, 'MAXIMUM', sep.outputs['Z'], 0.0), 0.4), col, (0.2, 0.22, 0.38))
        # dark crevices
        cav = smath(nt, 'MULTIPLY', smath(nt, 'SUBTRACT', 1.0, ao.outputs['AO']), 0.5, clamp=True)
        col = lerp_col(nt, cav, col, tuple(c * 0.2 for c in shadow))
        L(nt, col, em.inputs['Color'])
        nt.nodes.active = tex

def bake(o):
    img = bpy.data.images.new('lancer_paint', TEX, TEX, alpha=False)
    bake_mats(img)
    scn.render.engine = 'CYCLES'; scn.cycles.device = 'CPU'; scn.cycles.samples = 24
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.bake(type='EMIT', margin=6, use_clear=True)
    img.filepath_raw = f'{OUT}/fallen_lancer.png'; img.file_format = 'PNG'; img.save()
    return img

# final game materials: Body (painted), Team (painted, tinted by team colour), Glow (painted, emissive)
def game_mats(o, img):
    def mk(name, emissive=False):
        m = bpy.data.materials.new(name); nt = m.node_tree; bs = nt.nodes['Principled BSDF']
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = img
        nt.links.new(t.outputs['Color'], bs.inputs['Base Color'])
        bs.inputs['Roughness'].default_value = 1.0; bs.inputs['Metallic'].default_value = 0.0
        if emissive:
            nt.links.new(t.outputs['Color'], bs.inputs['Emission Color']); bs.inputs['Emission Strength'].default_value = 1.0
        return m
    body, team, glow = mk('Body'), mk('Team'), mk('Glow', True)
    globals()['GAME_MATS'] = (body, team, glow)
    kinds = [PAINT[m.name[2:]][1] for m in o.data.materials]
    idx = [2 if k == 'glow' else 1 if k == 'cloth' else 0 for k in kinds]
    new = [idx[p.material_index] for p in o.data.polygons]
    o.data.materials.clear()
    for m in (body, team, glow): o.data.materials.append(m)
    for p, i in zip(o.data.polygons, new): p.material_index = i

def unlit_preview(img, team_hex='#3d6fd6'):
    # what the game shows: the painted texture as is, cloth tinted by the team colour
    for m, tint, glow in zip(GAME_MATS, ('#ffffff', team_hex, '#ffffff'), (0, 0, 1)):
        nt = m.node_tree; nt.nodes.clear()
        out = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission'); t = nt.nodes.new('ShaderNodeTexImage'); t.image = img
        mul = nt.nodes.new('ShaderNodeVectorMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = hexc(tint)[:3]
        nt.links.new(t.outputs['Color'], mul.inputs[0]); nt.links.new(mul.outputs[0], em.inputs['Color']); nt.links.new(em.outputs[0], out.inputs['Surface'])
        em.inputs['Strength'].default_value = 1.6 if glow else 1.0

if STAGE == 'bake':
    o = join_all(); img = bake(o); game_mats(o, img)
    bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/lancer_baked.blend')
    unlit_preview(img)
    cam = rig_scene()
    for yaw in (30, 160):
        aim(cam, yaw); scn.render.filepath = f'{OUT}/baked_{yaw}.png'; bpy.ops.render.render(write_still=True)

# ---------- rig ----------
def make_rig(o):
    arm = bpy.data.armatures.new('LancerRig'); ao = bpy.data.objects.new('LancerRig', arm); scn.collection.objects.link(ao)
    bpy.ops.object.select_all(action='DESELECT'); ao.select_set(True); bpy.context.view_layer.objects.active = ao
    bpy.ops.object.mode_set(mode='EDIT')
    eb = {}
    for name, (par, head) in BONES.items():
        b = arm.edit_bones.new(name); b.head = head; b.tail = Vector(head) + Vector((0, 0.08, 0)); b.roll = 0
        if par: b.parent = eb[par]
        b.use_deform = name != 'root'
        eb[name] = b
    bpy.ops.object.mode_set(mode='OBJECT')
    for pb in ao.pose.bones: pb.rotation_mode = 'XYZ'
    o.parent = ao
    md = o.modifiers.new('Armature', 'ARMATURE'); md.object = ao
    return ao

# ---------- animation ----------
FPS = 24
CHAIN_R = ['hips', 'spine', 'chest', 'arm_R', 'fore_R', 'hand_R']

LAST_AIM = {}

def pose_key(ao, frame, P):
    # P: bone -> dict(r=(x,y,z), l=(x,y,z), s=(x,y,z)).
    # 'aim' sets the lance's direction in the unit's own frame, whatever the arm does: a float is the angle from
    # straight up toward the front, a tuple is (that angle, a tilt toward the unit's right, a turn).
    P = dict(P)
    aim = P.pop('aim', None)
    for pb in ao.pose.bones:
        d = P.get(pb.name, {})
        pb.rotation_euler = d.get('r', (0, 0, 0)); pb.location = d.get('l', (0, 0, 0)); pb.scale = d.get('s', (1, 1, 1))
    if aim is not None:
        bpy.context.view_layer.update()
        a = aim if isinstance(aim, tuple) else (aim, 0.0, 0.0)
        pb = ao.pose.bones['lance']
        want = Matrix.Rotation(a[2], 3, 'Z') @ Matrix.Rotation(a[1], 3, 'Y') @ Matrix.Rotation(a[0], 3, 'X')
        head = pb.matrix.to_translation()
        pb.matrix = Matrix.Translation(head) @ want.to_4x4()
        bpy.context.view_layer.update()
        pb.location = (0, 0, 0)
        # keep the Euler angles continuous with the last key so the lance never spins the long way round
        e = pb.rotation_euler.copy(); prev = LAST_AIM.get(id(ao.animation_data.action))
        if prev is not None: e.make_compatible(prev)
        pb.rotation_euler = e; LAST_AIM[id(ao.animation_data.action)] = e.copy()
    for pb in ao.pose.bones:
        for path in ('rotation_euler', 'location', 'scale'): pb.keyframe_insert(path, frame=frame)

def merge(*ps):
    out = {}
    for p in ps:
        for k, v in p.items():
            if k == 'aim': out[k] = v; continue
            cur = out.setdefault(k, {})
            for kk, vv in v.items():
                old = cur.get(kk)
                if old is None or kk == 's': cur[kk] = vv
                else: cur[kk] = tuple(a + b for a, b in zip(old, vv))
    return out

def R(x=0, y=0, z=0): return {'r': (x, y, z)}
def Lo(x=0, y=0, z=0): return {'l': (x, y, z)}

# the stance every action starts from: lance tilted forward, shield up, wings half open
STANCE = {
    'arm_R': R(-0.15, 0.12, 0), 'fore_R': R(-0.55), 'hand_R': R(0.1),
    'arm_L': R(-0.25, -0.15, 0), 'fore_L': R(-1.0, 0, 0.15), 'shield': R(0, 0, -0.1),
    'wing_R': R(0, 0.1, -0.25), 'wing_L': R(0, -0.1, 0.25), 'wtip_R': R(0, 0.2, -0.15), 'wtip_L': R(0, -0.2, 0.15),
    'head': R(0.05), 'aim': 0.35,
}

def wings(open_=0.0, up=0.0, tip=0.0):
    return {'wing_R': R(0, up, -open_), 'wing_L': R(0, -up, open_), 'wtip_R': R(0, tip, 0), 'wtip_L': R(0, -tip, 0)}

def act_idle(ao):
    n = 48
    for f in range(0, n + 1, 6):
        t = 2 * math.pi * f / n; b = math.sin(t)
        pose_key(ao, f, merge(STANCE, {'chest': R(-0.03 * b), 'spine': R(0.01 * b), 'head': R(0.02 * math.sin(t + 0.6)),
            'hips': Lo(0, 0, -0.008 * (1 - math.cos(t))), 'halo': {'l': (0, 0, 0.025 * math.sin(t)), 'r': (0, 0, 0.12 * math.sin(t))},
            'arm_R': R(0.02 * b), 'arm_L': R(0.02 * b), 'pennon': R(0, 0, 0.25 * math.sin(t * 2))},
            wings(0.08 * b, 0.05 * b, 0.06 * math.sin(t - 0.5))))

def act_walk(ao):
    n = 24
    for f in range(0, n + 1, 2):
        t = 2 * math.pi * f / n; s, c = math.sin(t), math.cos(t)
        legR, legL = -0.5 * s, 0.5 * s
        kneeR = max(0, 0.9 * math.sin(t + 1.4)) + 0.08; kneeL = max(0, 0.9 * math.sin(t + 1.4 + math.pi)) + 0.08
        pose_key(ao, f, merge(STANCE, {
            'hips': {'l': (0, 0, -0.035 * abs(c) + 0.01), 'r': (0.05, 0, 0.08 * s)},
            'spine': R(0.04, 0, -0.06 * s), 'chest': R(0.02 * abs(c), 0, -0.05 * s), 'head': R(0, 0, 0.05 * s),
            'thigh_R': R(legR), 'shin_R': R(kneeR), 'foot_R': R(-legR * 0.4 - kneeR * 0.5),
            'thigh_L': R(legL), 'shin_L': R(kneeL), 'foot_L': R(-legL * 0.4 - kneeL * 0.5),
            'arm_L': R(0.12 * s), 'arm_R': R(-0.05 * s), 'aim': 0.6 + 0.04 * s,
            'halo': {'l': (0, 0, 0.02 * abs(s))}, 'pennon': R(0, 0, 0.4 * math.sin(t * 2) - 0.3)},
            wings(0.06 * c - 0.1, 0.04 * s, 0.05 * c)))

def act_attack(ao):
    ready = merge(STANCE, {'aim': 0.6})
    wind = merge(STANCE, {'hips': {'l': (0, 0.06, -0.03), 'r': (0, 0, -0.25)}, 'spine': R(-0.08, 0, -0.15), 'chest': R(-0.05, 0, -0.1),
        'arm_R': R(0.75, 0.25, 0), 'fore_R': R(-1.45), 'hand_R': R(0.0), 'aim': math.pi / 2 - 0.12,
        'thigh_R': R(0.25), 'shin_R': R(0.25), 'thigh_L': R(-0.35), 'shin_L': R(0.3), 'foot_L': R(0.1),
        'arm_L': R(-0.5, -0.2, 0), 'head': R(0.1)}, wings(0.35, 0.3, 0.2))
    thrust = merge(STANCE, {'hips': {'l': (0, -0.2, -0.1), 'r': (0.1, 0, 0.3)}, 'spine': R(0.15, 0, 0.15), 'chest': R(0.15, 0, 0.12),
        'arm_R': R(-1.05, 0.15, 0), 'fore_R': R(-0.25), 'hand_R': R(0.0), 'aim': math.pi / 2 + 0.05,
        'thigh_R': R(0.55), 'shin_R': R(0.2), 'foot_R': R(-0.35), 'thigh_L': R(-0.85), 'shin_L': R(0.85), 'foot_L': R(0.0),
        'arm_L': R(0.35, -0.3, 0), 'head': R(-0.05)}, wings(-0.25, -0.35, -0.3))
    for f, p in ((0, ready), (7, wind), (10, thrust), (14, thrust), (24, ready)): pose_key(ao, f, p)
    # snap: the thrust lands fast and eases out of the hold
    act = ao.animation_data.action
    for fc in fcurves_of(act):
        for kp in fc.keyframe_points:
            if int(kp.co.x) == 7: kp.interpolation = 'LINEAR'

def act_die(ao):
    hit = merge(STANCE, {'hips': {'l': (0, 0.1, 0), 'r': (-0.15, 0, 0)}, 'spine': R(-0.25), 'chest': R(-0.2), 'head': R(-0.35),
        'arm_R': R(0.2, 0.4, 0), 'arm_L': R(0.3, -0.5, 0), 'aim': (-0.1, -0.2, 0)}, wings(0.4, 0.5, 0.3))
    kneel = merge(STANCE, {'hips': {'l': (0, 0.02, -0.4), 'r': (0.1, 0, 0)}, 'thigh_R': R(-1.35), 'shin_R': R(1.55), 'foot_R': R(-0.2),
        'thigh_L': R(-0.4), 'shin_L': R(1.9), 'foot_L': R(-1.3), 'spine': R(0.25), 'chest': R(0.15), 'head': R(0.45),
        'arm_R': R(0.15, 0.5, 0), 'fore_R': R(-0.4), 'arm_L': R(0.1, -0.35, 0), 'fore_L': R(-0.4), 'aim': (0.4, -1.1, 0),
        'halo': {'l': (0, 0, -0.08), 'r': (0.6, 0.4, 0)}}, wings(0.7, -0.35, 0.5))
    # topple backward and land on the spread wings; the halo drops and breaks apart
    fall = merge(STANCE, {'root': {'r': (-1.45, 0, 0.2), 'l': (0, 0.0, 0.3)}, 'hips': R(0.1), 'spine': R(-0.1), 'head': R(-0.2, 0, 0.5),
        'thigh_R': R(-0.25, 0.1, 0), 'shin_R': R(0.35), 'thigh_L': R(-0.5, -0.1, 0), 'shin_L': R(0.8), 'foot_L': R(0.3),
        'arm_R': R(-0.3, 1.25, 0), 'fore_R': R(-0.2), 'arm_L': R(-0.2, -1.2, 0), 'fore_L': R(-0.3), 'aim': (1.55, -1.3, 0),
        'halo': {'l': (0.0, 0.3, -0.5), 's': (0.01, 0.01, 0.01)}}, wings(0.6, 0.6, 0.4))
    for f, p in ((0, STANCE), (5, hit), (16, kneel), (21, kneel), (32, fall), (48, fall)): pose_key(ao, f, p)

def fcurves_of(act):
    try: return list(act.fcurves)
    except AttributeError:
        out = []
        for layer in act.layers:
            for strip in layer.strips:
                for cb in strip.channelbags: out += list(cb.fcurves)
        return out

ACTIONS = [('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('die', act_die, False)]

def animate(ao):
    scn.render.fps = FPS
    ao.animation_data_create()
    made = []
    for name, fn, loop in ACTIONS:
        act = bpy.data.actions.new(name); act.use_fake_user = True
        ao.animation_data.action = act
        fn(ao)
        if loop:
            for fc in fcurves_of(act): fc.modifiers.new('CYCLES')
        made.append(act)
    # push each action to its own NLA track so the exporter writes one clip per action
    for act in made:
        tr = ao.animation_data.nla_tracks.new(); tr.name = act.name
        st = tr.strips.new(act.name, int(act.frame_range[0]), act)
    ao.animation_data.action = None
    return made

def export(path):
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_animations=True,
        export_animation_mode='NLA_TRACKS', export_skins=True, export_def_bones=True, export_image_format='JPEG', export_jpeg_quality=92,
        export_force_sampling=True, export_optimize_animation_size=True, export_apply=False)

if STAGE in ('all', 'anim'):
    o = join_all(); img = bake(o); game_mats(o, img)
    ao = make_rig(o)
    animate(ao)
    export(f'{OUT}/fallen_lancer.glb')
    bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/lancer_full.blend')
    print('EXPORTED', os.path.getsize(f'{OUT}/fallen_lancer.glb'))
