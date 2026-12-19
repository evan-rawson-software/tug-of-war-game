# Dawn Cannon: a dwarven field gun, worked by two stout bearded dwarves in horned helms: a gunner with a smoking
# linstock at the breech and a loader who shoves the trail. A fat golden barrel with pale bands and a glowing sun on its back rides between
# two iron-strapped cheeks on a dark oak frame with four iron-shod wheels. A powder keg and a stack of shot sit on
# the frame, team drapes hang from the cheeks and a team banner flies from a pole with a sun finial.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge, fcurves_of
from mathutils import Vector
import bmesh
from races import crew_bones, build_crew, crew_walk, crew_idle, crew_fall, crew_stagger

PAINT = {
    'wood':   ('#7a5234', 'wood'),
    'woodD':  ('#553722', 'wood'),
    'woodL':  ('#9a6a3e', 'wood'),
    'gold':   ('#e8b24a', 'gold'),
    'pale':   ('#efdc9c', 'metal'),   # the Light element's pale gold (hubs, bands)
    'iron':   ('#4c5056', 'metal'),
    'ironD':  ('#34363e', 'metal'),
    'ink':    ('#1c1620', 'fabric'),
    'shot':   ('#3a3c46', 'metal'),
    'team':   ('#e9e5df', 'cloth'),
    'teamD':  ('#c9c3bb', 'cloth'),
    'elem':   ('#f2e3a0', 'fabric'),
    'rope':   ('#c4a46a', 'fabric'),
    'glow':   ('#fff0c4', 'glow'),
    'skin':   ('#e0a882', 'skin'),
    'beard':  ('#d0682a', 'fur'),      # bright copper dwarf beards
    'beardD': ('#9a4620', 'fur'),
    'steel':  ('#8e97a6', 'metal'),
    'steelD': ('#525a68', 'metal'),
    'leather':('#6e4a32', 'leather'),
    'leatherD':('#4a3021', 'leather'),
    'horn':   ('#efe4cc', 'bone'),
    'beard2': ('#e0b04a', 'fur'),      # the gunner's straw-gold beard
    'beard2D':('#a87a2c', 'fur'),
}

WR, WX, WY, WZ = 0.48, 0.86, 0.74, 0.48          # wheel radius, wheel x, axle y, axle height
TILT = 0.3                                         # the barrel's rest elevation
PIV = Vector((0, 0.06, 1.44))                      # trunnions
AX = Vector((0, -math.cos(TILT), math.sin(TILT)))  # along the barrel toward the muzzle
UP = Vector((0, math.sin(TILT), math.cos(TILT)))   # the barrel's top
MUZ = PIV + AX * 1.66
POLE = Vector((0.62, -0.98, 0.75))

BONES = {
    'root':     (None,     (0, 0, 0)),
    'body':     ('root',   (0, 0, WZ)),
    'wheel_FR': ('root',   (-WX, -WY, WZ)),
    'wheel_FL': ('root',   (WX, -WY, WZ)),
    'wheel_BR': ('root',   (-WX, WY, WZ)),
    'wheel_BL': ('root',   (WX, WY, WZ)),
    'barrel':   ('body',   tuple(PIV)),
    'flash':    ('barrel', tuple(MUZ)),
    'keg':      ('body',   (0, 1.02, 0.76)),
    'pole':     ('body',   tuple(POLE)),
    'banner':   ('pole',   (POLE.x, POLE.y, 2.95)),
    'drape_R':  ('body',   (-0.58, 0.2, 1.3)),
    'drape_L':  ('body',   (0.58, 0.2, 1.3)),
}
# the crew: a gunner on the left of the breech (+X) and a loader behind the trail, both on the ground
GUNNER, LOADER = Vector((1.22, 0.3, 0)), Vector((-0.28, 1.68, 0))
BONES.update(crew_bones('g_', 'dwarf', GUNNER))
BONES.update(crew_bones('l_', 'dwarf', LOADER))


def ring(u, mat, bone, c, r_in, r_out, width, n=16, bevel=0.0):
    """A flat ring around the X axis (a felloe or a tyre), centred at c."""
    c = Vector(c); verts, faces = [], []
    sec = [(r_in, -width / 2), (r_out, -width / 2), (r_out, width / 2), (r_in, width / 2)]
    for i in range(n):
        a = 2 * math.pi * i / n
        for r, w in sec: verts.append((c.x + w, c.y + r * math.cos(a), c.z + r * math.sin(a)))
    for i in range(n):
        for j in range(4):
            i2 = (i + 1) % n
            faces.append([i * 4 + j, i * 4 + (j + 1) % 4, i2 * 4 + (j + 1) % 4, i2 * 4 + j])
    return u.poly(mat, bone, verts, faces, bevel=bevel, smooth=True)


def wheel(u, bone, sx):
    c = Vector(u.H[bone]); W = 0.17
    ring(u, 'woodD', bone, c, WR - 0.13, WR - 0.035, W, n=14)
    ring(u, 'iron', bone, c, WR - 0.045, WR, W + 0.012, n=16)
    for i in range(4):  # spokes, each one a through-piece so the wheel reads with eight
        u.box('wood', bone, (0.07, 0.075, 2 * (WR - 0.08)), c, rot=(i * math.pi / 4 + 0.2, 0, 0), bevel=0.015, seg=1)
    u.lathe('pale', bone, [(0.0, -0.13), (0.1, -0.13), (0.13, -0.07), (0.13, 0.07), (0.1, 0.13), (0.0, 0.13)], c, rot=(0, math.pi / 2, 0), n=10)
    u.cyl('gold', bone, 0.075, 0.05, 0.1, c + Vector((sx * 0.16, 0, 0)), rot=(0, math.pi / 2, 0), n=8)
    u.cyl('iron', bone, 0.02, 0.02, 0.2, c + Vector((sx * 0.15, 0, 0)), rot=(math.pi / 2, 0, 0), n=5)  # linchpin
    for i in range(8):  # tyre nails on the outer face
        a = 2 * math.pi * (i + 0.5) / 8
        p = c + Vector((sx * (W / 2 + 0.004), (WR - 0.02) * math.cos(a), (WR - 0.02) * math.sin(a)))
        u.cyl('ironD', bone, 0.022, 0.018, 0.02, p, rot=(0, math.pi / 2, 0), n=5)


def onbarrel(t, ang, r):
    """A point on the barrel's skin: t along the axis from the trunnions, ang around it from the top (+ to the left)."""
    return PIV + AX * t + (UP * math.cos(ang) + Vector((1, 0, 0)) * math.sin(ang)) * r


def build(u):
    H = u.H
    _box = u.box
    u.box = lambda *a, seg=1, **k: _box(*a, seg=1, **k)   # one bevel segment keeps the budget with the crew aboard
    # ---- frame: two long rails, cross beams, axle trees with iron straps ----
    for sx in (-1, 1):
        u.box('woodD', 'body', (0.24, 2.5, 0.26), (0.6 * sx, 0, 0.62), bevel=0.04)
        for y in (-1.2, 1.2):
            u.box('iron', 'body', (0.27, 0.1, 0.29), (0.6 * sx, y, 0.62), bevel=0.02, seg=1)
        for y in (-WY, WY):
            u.box('iron', 'body', (0.27, 0.08, 0.3), (0.6 * sx, y, 0.6), bevel=0.015, seg=1)
            u.box('ironD', 'body', (0.12, 0.24, 0.24), (0.76 * sx, y, WZ), bevel=0.03, seg=1)  # axle bearing
    for y in (-1.08, 1.06):
        u.box('wood', 'body', (1.0, 0.2, 0.2), (0, y, 0.62), bevel=0.03)
    for y in (-WY, WY):
        u.box('wood', 'body', (1.38, 0.24, 0.18), (0, y, WZ + 0.02), bevel=0.04)
        u.limb('iron', 'body', (-WX - 0.1, y, WZ), (WX + 0.1, y, WZ), 0.06, n=8)  # the axle; a wheel that breaks slides off it
    # ---- the carriage: stepped cheeks with iron straps and gold caps, a bed and the elevating wedge ----
    cheek = [(-0.62, 0.74), (0.95, 0.74), (0.95, 0.97), (0.7, 0.97), (0.62, 1.1), (0.42, 1.1), (0.34, 1.26), (0.22, 1.34),
             (0.18, 1.5), (-0.06, 1.5), (-0.2, 1.42), (-0.42, 1.2), (-0.62, 0.98)]
    for sx in (-1, 1):
        u.poly('woodD', 'body', [(0, y, z) for y, z in cheek], loc=(0.5 * sx, 0, 0), solid=0.14, bevel=0.025)
        for y, h in ((-0.42, 0.52), (0.5, 0.38)):
            u.box('iron', 'body', (0.17, 0.07, h), (0.5 * sx, y, 0.74 + h / 2), bevel=0.012, seg=1)
            for z in (0.84, 0.74 + h - 0.08):
                u.ball('pale', 'body', 0.025, (0.585 * sx, y, z), seg=6, rings=4)
        # cap-square over the trunnion
        u.box('gold', 'body', (0.18, 0.3, 0.07), (0.5 * sx, PIV.y, 1.53), bevel=0.02, seg=1)
        u.box('gold', 'body', (0.17, 0.07, 0.3), (0.5 * sx, PIV.y - 0.13, 1.38), bevel=0.015, seg=1)
        u.box('gold', 'body', (0.17, 0.07, 0.3), (0.5 * sx, PIV.y + 0.13, 1.38), bevel=0.015, seg=1)
        # gold corner plates at the cheek's foot
        u.box('gold', 'body', (0.16, 0.16, 0.12), (0.5 * sx, -0.56, 0.8), bevel=0.02, seg=1)
        u.box('gold', 'body', (0.16, 0.16, 0.12), (0.5 * sx, 0.89, 0.8), bevel=0.02, seg=1)
    u.box('wood', 'body', (0.88, 1.5, 0.08), (0, 0.15, 0.78), bevel=0.02)  # bed
    u.box('woodD', 'body', (0.88, 0.16, 0.36), (0, -0.48, 0.95), bevel=0.03)  # transom
    u.box('woodL', 'body', (0.34, 0.46, 0.12), (0, 0.58, 0.88), rot=(0.1, 0, 0), taper=(1, 0.7), bevel=0.02)  # quoin
    u.cyl('iron', 'body', 0.03, 0.03, 0.16, (0, 0.86, 0.9), rot=(math.pi / 2, 0, 0), n=6)
    u.ball('gold', 'body', 0.04, (0, 0.95, 0.9), seg=8, rings=5)
    # ---- the barrel ----
    prof = [(0.0, -0.6), (0.27, -0.6), (0.37, -0.57), (0.41, -0.5), (0.41, -0.3), (0.38, -0.26), (0.38, 0.3), (0.35, 0.36),
            (0.32, 0.44), (0.3, 1.18), (0.32, 1.34), (0.37, 1.5), (0.37, 1.6), (0.33, 1.66), (0.23, 1.66), (0.21, 1.52), (0.0, 1.52)]
    rot = (math.pi / 2 - TILT, 0, 0)
    u.lathe('gold', 'barrel', prof, PIV, rot=rot, n=14)
    u.ball('gold', 'barrel', 0.15, PIV + AX * -0.72, seg=10, rings=7)       # cascabel knob
    u.cyl('gold', 'barrel', 0.1, 0.12, 0.14, PIV + AX * -0.63, rot=rot, n=10)
    u.cyl('ink', 'barrel', 0.215, 0.215, 0.02, PIV + AX * 1.53, rot=rot, n=12)  # the bore's dark
    for t, r, h in ((-0.42, 0.43, 0.08), (0.33, 0.405, 0.07), (1.12, 0.33, 0.06), (1.46, 0.385, 0.06)):
        u.cyl('pale', 'barrel', r, r, h, PIV + AX * t, rot=rot, n=14)
    u.cyl('iron', 'barrel', 0.09, 0.09, 1.16, PIV, rot=(0, math.pi / 2, 0), n=8)  # trunnion bar
    for sx in (-1, 1):
        u.cyl('gold', 'barrel', 0.11, 0.11, 0.05, PIV + Vector((0.6 * sx, 0, 0)), rot=(0, math.pi / 2, 0), n=10)
        # lifting dolphins: two gold handles on the barrel's back
        a = onbarrel(-0.05, 0.55 * sx, 0.37); b = onbarrel(0.2, 0.55 * sx, 0.37)
        mid = (a + b) / 2 + UP * 0.1 + Vector((0.05 * sx, 0, 0))
        u.limb('gold', 'barrel', a, mid, 0.035, 0.03, n=6); u.limb('gold', 'barrel', mid, b, 0.03, 0.035, n=6)
    # the sun on the barrel's back: a gold boss, a glowing face, rays that follow the curve
    st = 0.62
    u.cyl('gold', 'barrel', 0.13, 0.11, 0.06, onbarrel(st, 0, 0.32), rot=(-TILT, 0, 0), n=14)
    u.cyl('glow', 'barrel', 0.085, 0.07, 0.04, onbarrel(st, 0, 0.36), rot=(-TILT, 0, 0), n=12)
    for k in range(10):
        f = 2 * math.pi * k / 10; L = 0.28 if k % 2 == 0 else 0.2
        a0, l0 = math.cos(f) * 0.1, math.sin(f) * 0.1
        a1, l1 = math.cos(f) * L, math.sin(f) * L
        base = onbarrel(st + a0, l0 / 0.32, 0.325); tip = onbarrel(st + a1, l1 / 0.32, 0.305)
        u.spike('glow', 'barrel', base, tip, 0.035, n=4)
    # a ring of glowing runes around the chase
    for t, angs in ((0.78, (-1.2, -0.4, 0.4, 1.2)), (0.98, (-0.8, 0.0, 0.8))):
        for a in angs:
            n_ = UP * math.cos(a) + Vector((1, 0, 0)) * math.sin(a)
            u.ball('glow', 'barrel', 0.05, onbarrel(t, a, 0.305), scale=(0.8, 1.2, 0.3), rot=n_.to_track_quat('Z', 'Y').to_euler(), seg=4, rings=3, smooth=False)
    # small gold sun on the breech face too, seen from behind
    u.cyl('glow', 'barrel', 0.05, 0.05, 0.02, PIV + AX * -0.85 + UP * 0.0, rot=rot, n=8)
    # ---- the muzzle flash: a blossom of flame along the bore, hidden until it fires ----
    fa = math.pi / 2 - TILT
    u.ball('glow', 'flash', 0.26, MUZ + AX * 0.2, scale=(1, 1.3, 1), rot=(-TILT, 0, 0), seg=10, rings=6)
    u.cyl('glow', 'flash', 0.24, 0.0, 0.9, MUZ + AX * 0.65, rot=(fa, 0, 0), n=8, smooth=False)
    for k in range(6):
        g = 2 * math.pi * k / 6 + 0.3
        side = UP * math.cos(g) + Vector((1, 0, 0)) * math.sin(g)
        u.spike('glow', 'flash', MUZ + AX * 0.12, MUZ + AX * 0.42 + side * 0.48, 0.09, n=4)
    # ---- the powder keg on the back, and a pyramid of shot at the front ----
    K = Vector(H['keg'])
    u.lathe('wood', 'keg', [(0.0, 0.0), (0.22, 0.0), (0.27, 0.15), (0.28, 0.27), (0.27, 0.39), (0.22, 0.54), (0.0, 0.54)], K + Vector((0, 0, 0.02)), n=12)
    for z, r in ((0.09, 0.255), (0.45, 0.255), (0.27, 0.29)):
        u.cyl('iron', 'keg', r, r, 0.04, K + Vector((0, 0, z + 0.02)), n=12)
    u.cyl('ink', 'keg', 0.04, 0.04, 0.04, K + Vector((0, 0, 0.57)), n=6)
    u.box('woodD', 'body', (0.72, 0.5, 0.05), (0, 1.02, 0.76), bevel=0.015)  # keg shelf
    for (x, y, z) in ((-0.13, -0.92, 0.88), (0.13, -0.92, 0.88), (0, -0.7, 0.88), (0, -0.84, 1.07)):
        u.ball('shot', 'body', 0.13, (x, y, z), seg=8, rings=5)
    # ---- a rammer slung on the right cheek ----
    u.limb('woodL', 'body', (-0.62, -0.75, 1.02), (-0.62, 0.85, 1.02), 0.025, n=6)
    u.cyl('fur' if 'fur' in u.PAINT else 'rope', 'body', 0.07, 0.07, 0.18, (-0.62, -0.83, 1.02), rot=(math.pi / 2, 0, 0), n=8)
    for y in (-0.3, 0.5):
        u.box('iron', 'body', (0.08, 0.05, 0.08), (-0.6, y, 1.0), bevel=0.01, seg=1)
    # ---- team drapes on the cheeks: hung from a rod, a pale element band, a pointed hem ----
    for sx, b in ((-1, 'drape_R'), (1, 'drape_L')):
        D = Vector(H[b]); x = D.x + 0.02 * sx
        hem = [(-0.36, 0.0), (0.3, 0.0), (0.3, -0.36), (0.16, -0.48), (-0.0, -0.38), (-0.16, -0.5), (-0.36, -0.38)]
        u.poly('team', b, [(x + 0.005 * sx, D.y + y, D.z + z) for y, z in hem], solid=0.025, bevel=0.006)
        u.box('elem', b, (0.035, 0.68, 0.06), (x + 0.012 * sx, D.y - 0.03, D.z - 0.07), bevel=0.008, seg=1)
        # a gold sun badge on the drape
        u.cyl('gold', b, 0.07, 0.07, 0.02, (x + 0.02 * sx, D.y - 0.03, D.z - 0.25), rot=(0, math.pi / 2, 0), n=10)
        u.limb('iron', b, (x, D.y - 0.4, D.z + 0.01), (x, D.y + 0.34, D.z + 0.01), 0.018, n=5)
    # ---- the banner pole: on the front left rail, a crossbar, a team banner, a sun finial ----
    P0 = Vector(H['pole'])
    u.limb('wood', 'pole', P0, P0 + Vector((0, 0, 2.45)), 0.035, 0.03, n=6)
    u.box('iron', 'pole', (0.1, 0.12, 0.14), P0 + Vector((0, 0, 0.1)), bevel=0.01, seg=1)
    u.ball('gold', 'pole', 0.07, P0 + Vector((0, 0, 2.5)), seg=8, rings=6)
    for k in range(8):
        f = 2 * math.pi * k / 8
        u.spike('gold', 'pole', P0 + Vector((0, 0, 2.5)), P0 + Vector((0, 0.14 * math.cos(f), 2.5 + 0.14 * math.sin(f))), 0.03, n=4)
    B = Vector(H['banner'])
    u.limb('wood', 'banner', B + Vector((0, -0.04, 0)), B + Vector((0, 0.82, 0)), 0.022, n=5)
    ban = [(0.0, 0.02), (0.78, 0.02), (0.78, -0.8), (0.39, -0.62), (0.0, -0.8)]
    u.poly('team', 'banner', [(B.x, B.y + y, B.z + z) for y, z in ban], solid=0.022, bevel=0.005)
    u.box('elem', 'banner', (0.035, 0.78, 0.08), (B.x, B.y + 0.39, B.z - 0.07), bevel=0.008, seg=1)
    for sx in (-1, 1):
        u.cyl('gold', 'banner', 0.12, 0.12, 0.02, (B.x + sx * 0.016, B.y + 0.39, B.z - 0.36), rot=(0, math.pi / 2, 0), n=12)
        u.cyl('glow', 'banner', 0.07, 0.07, 0.02, (B.x + sx * 0.024, B.y + 0.39, B.z - 0.36), rot=(0, math.pi / 2, 0), n=8)
    # ---- the wheels ----
    for b, sx in (('wheel_FR', -1), ('wheel_FL', 1), ('wheel_BR', -1), ('wheel_BL', 1)):
        wheel(u, b, sx)
    # ---- dwarven runes cut into the cheeks' iron straps ----
    for sx in (-1, 1):
        for y in (-0.42, 0.5):
            x = 0.59 * sx
            u.box('glow', 'body', (0.02, 0.018, 0.16), (x, y, 1.02), bevel=0, seg=1)
            u.box('glow', 'body', (0.02, 0.018, 0.08), (x, y + 0.025 * sx, 1.08), rot=(0.8 * sx, 0, 0), bevel=0, seg=1)
    # ---- the crew ----
    build_crew(u, 'g_', 'dwarf', GUNNER, tool='linstock', look={'beard': 'beard2', 'beardD': 'beard2D'})
    build_crew(u, 'l_', 'dwarf', LOADER)


def fix_normals(u):
    for o in u.parts:
        bm = bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(o.data); bm.free()


def linear_wheels(u):
    for fc in fcurves_of(u.ao.animation_data.action):
        if 'wheel_' in fc.data_path and 'rotation' in fc.data_path:
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'

HIDE = {'flash': Sc(0.01)}
WHEELS = ('wheel_FR', 'wheel_FL', 'wheel_BR', 'wheel_BL')

def spin(a): return {w: R(a) for w in WHEELS}

# the gunner holds the linstock upright before him; the loader stands ready behind the trail
GUN_HOLD = {'g_arm_R': R(-0.45, 0.1, 0), 'g_fore_R': R(-1.1), 'g_arm_L': R(-0.1, -0.1, 0), 'g_fore_L': R(-0.4)}
def crew_rest(t):
    return merge(crew_idle('g_', t), GUN_HOLD, crew_idle('l_', t, 1.7), {'l_arm_R': R(-0.5, 0.1, 0), 'l_fore_R': R(-0.6), 'l_arm_L': R(-0.5, -0.1, 0), 'l_fore_L': R(-0.6)})


def act_idle(u):
    n = 48
    for f in range(0, n + 1, 4):
        t = 2 * math.pi * f / n; s = math.sin(t)
        u.key(f, merge(HIDE, {'body': {'l': (0, 0, 0.006 * s), 'r': (0.004 * math.sin(t + 0.8), 0, 0)},
            'barrel': R(-0.012 * math.sin(t + 1.2)), 'keg': R(0, 0.01 * math.sin(t * 2), 0),
            'pole': R(0, 0.02 * math.sin(t + 0.5), 0), 'banner': R(0, 0, 0.18 * math.sin(t) + 0.08 * math.sin(3 * t)),
            'drape_R': R(0, 0.04 * math.sin(t + 0.3), 0), 'drape_L': R(0, -0.04 * math.sin(t + 0.9), 0)}, crew_rest(t)))


def act_walk(u):
    n = 24
    for f in range(0, n + 1, 2):
        t = 2 * math.pi * f / n; s2 = math.sin(2 * t); c = math.cos(t)
        u.key(f, merge(HIDE, spin(2 * math.pi * f / n), {
            'body': {'l': (0, 0, 0.012 * abs(math.sin(2 * t))), 'r': (0.018 * s2, 0.02 * math.sin(t), 0)},
            'barrel': R(0.03 * math.sin(2 * t - 0.8)), 'keg': R(0.03 * math.sin(2 * t - 1.2), 0.02 * c, 0),
            'pole': R(0.04 * math.sin(2 * t - 0.6), -0.03 * math.sin(t), 0), 'banner': R(0, 0, -0.35 + 0.15 * math.sin(2 * t - 1.5)),
            'drape_R': R(-0.12 + 0.06 * math.sin(2 * t - 1), 0.03, 0), 'drape_L': R(-0.12 + 0.06 * math.sin(2 * t - 1), -0.03, 0)},
            crew_walk('g_', 2 * t, 0.4), GUN_HOLD, crew_walk('l_', 2 * t + math.pi, 0.4, push=True)))
    linear_wheels(u)


SHOT = 9
def act_attack(u):
    rest = merge(HIDE, {})
    # the gunner levels it a touch, the whole carriage braces down, then the shot
    aim = merge(HIDE, {'barrel': R(-0.06), 'body': {'l': (0, 0, -0.012), 'r': (0.02, 0, 0)}, 'banner': R(0, 0, -0.05)})
    fuse = merge(HIDE, {'barrel': R(-0.065, 0, 0.005), 'body': {'l': (0, 0, -0.014), 'r': (0.022, 0, 0)}})
    k = 0.34  # recoil along the bore
    fire = merge(spin(-0.25), {'barrel': {'r': (-0.16, 0, 0), 'l': (0, k * math.cos(TILT), -k * math.sin(TILT))},
        'body': {'l': (0, 0.1, 0.02), 'r': (-0.07, 0, 0)}, 'flash': Sc(1.0), 'keg': R(-0.12), 'pole': R(-0.1, 0, 0),
        'banner': R(0, 0, 0.5), 'drape_R': R(-0.3), 'drape_L': R(-0.3)})
    bloom = merge(spin(-0.4), {'barrel': {'r': (-0.1, 0, 0), 'l': (0, 0.42 * math.cos(TILT), -0.42 * math.sin(TILT))},
        'body': {'l': (0, 0.15, 0.0), 'r': (-0.03, 0, 0)}, 'flash': Sc(1.35, 1.35, 1.6), 'keg': R(0.06), 'pole': R(0.06, 0, 0),
        'banner': R(0, 0, 0.3), 'drape_R': R(-0.18), 'drape_L': R(-0.18)})
    fade = merge(spin(-0.42), {'barrel': {'r': (0.02, 0, 0), 'l': (0, 0.36 * math.cos(TILT), -0.36 * math.sin(TILT))},
        'body': {'l': (0, 0.15, -0.01), 'r': (0.025, 0, 0)}, 'flash': Sc(0.5, 0.5, 0.8), 'keg': R(-0.03), 'banner': R(0, 0, -0.2)})
    out = merge(HIDE, spin(-0.42), {'barrel': {'r': (0.0, 0, 0), 'l': (0, 0.2 * math.cos(TILT), -0.2 * math.sin(TILT))},
        'body': {'l': (0, 0.12, 0), 'r': (-0.008, 0, 0)}})
    home = merge(HIDE, spin(0.0), {})
    C0 = crew_rest(0)
    reach = {'g_chest': R(0.25, -0.35, 0), 'g_hips': R(0.05, -0.1, 0), 'g_arm_R': R(-1.3, 0.7, 0), 'g_fore_R': R(-0.5), 'g_head': R(0, 0, 0.3),
             'l_chest': R(0.1), 'l_arm_R': R(-0.4, 0.2, 0), 'l_arm_L': R(-0.4, -0.2, 0)}
    duck = {'g_chest': R(0.3, 0.2, 0), 'g_hips': {'r': (0.1, 0.15, 0), 'l': (0, 0.05, -0.08)}, 'g_head': R(0.4), 'g_arm_R': R(-0.4, 0.4, 0),
            'g_arm_L': R(-2.2, -0.5, 0), 'g_fore_L': R(-1.5), 'g_thigh_R': R(-0.5), 'g_shin_R': R(0.9), 'g_thigh_L': R(-0.3), 'g_shin_L': R(0.7),
            'l_chest': R(0.35), 'l_head': R(0.5), 'l_hips': Lo(0, 0, -0.06), 'l_arm_R': R(-2.4, 0.5, 0), 'l_fore_R': R(-1.6), 'l_arm_L': R(-2.4, -0.5, 0), 'l_fore_L': R(-1.6),
            'l_thigh_R': R(-0.5), 'l_shin_R': R(0.9), 'l_thigh_L': R(-0.5), 'l_shin_L': R(0.9)}
    cheer = {'g_chest': R(-0.15), 'g_head': R(-0.2), 'g_arm_R': R(-0.6, 0.1, 0), 'g_fore_R': R(-1.0), 'g_arm_L': R(-2.8, -0.3, 0), 'g_fore_L': R(-0.3),
             'l_chest': R(-0.1), 'l_arm_R': R(-2.7, 0.3, 0), 'l_fore_R': R(-0.4), 'l_arm_L': R(-0.3, -0.2, 0)}
    crew = {0: C0, 5: merge(C0, reach), SHOT - 1: merge(C0, reach), SHOT: merge(C0, duck), SHOT + 2: merge(C0, duck), SHOT + 4: merge(C0, duck),
            SHOT + 6: merge(C0, cheer), 24: C0}
    for f, p in ((0, rest), (5, aim), (SHOT - 1, fuse), (SHOT, fire), (SHOT + 2, bloom), (SHOT + 4, fade), (SHOT + 6, out), (24, home)):
        u.key(f, merge(p, crew[f]))
    u.linear_at(SHOT - 1, SHOT)


def act_die(u):
    rest = merge(HIDE, {})
    crack = merge(HIDE, {'wheel_FR': {'r': (0.1, 0.1, 0), 'l': (-0.12, 0, -0.04)}, 'body': {'l': (0, 0.05, -0.03), 'r': (0.04, -0.06, 0)},
        'barrel': R(-0.08), 'pole': R(0, -0.08, 0), 'banner': R(0, 0, 0.3)})
    lurch = merge(HIDE, {'wheel_FR': {'r': (0.9, 0.5, 0), 'l': (-0.45, -0.12, -0.15)}, 'wheel_BR': R(0, -0.12, 0),
        'body': {'l': (0, 0.06, -0.2), 'r': (0.18, -0.24, 0.05)}, 'barrel': {'r': (0.35, 0, 0.1), 'l': (0, -0.08, 0)},
        'keg': R(-0.5, 0.2, 0), 'pole': R(0.1, 0.5, 0), 'banner': R(0, 0, 0.5), 'drape_R': R(0, -0.3, 0), 'drape_L': R(0, 0.2, 0)})
    down = merge(HIDE, {'wheel_FR': {'r': (1.3, 1.5, 0), 'l': (-0.78, -0.3, -0.39)}, 'wheel_BR': R(0, -0.18, 0), 'wheel_FL': R(0, 0.05, 0),
        'body': {'l': (0, 0.06, -0.3), 'r': (0.26, -0.3, 0.07)}, 'barrel': {'r': (0.5, 0, 0.16), 'l': (-0.04, -0.12, -0.04)},
        'keg': {'r': (-1.6, 0.3, 0), 'l': (0.12, 0.5, -0.45)}, 'pole': R(0.25, 1.55, 0), 'banner': R(0, 0, 0.1),
        'drape_R': R(0, -0.5, 0), 'drape_L': R(0, 0.4, 0)})
    bounce = dict(down); bounce.update({'body': {'l': (0, 0.06, -0.27), 'r': (0.23, -0.27, 0.07)}, 'barrel': {'r': (0.45, 0, 0.16), 'l': (-0.04, -0.12, -0.04)},
        'pole': R(0.25, 1.4, 0), 'keg': {'r': (-1.6, 0.3, 0.4), 'l': (0.14, 0.62, -0.45)}})
    C0 = crew_rest(0)
    gfall = merge(crew_fall('g_', 0.6, back=1.0, side=0.3), {'g_arm_R': R(-0.2, 1.2, 0)})
    lfall = crew_fall('l_', 0.6, back=-1.0, side=-0.2)
    crew = {0: C0, 4: merge(C0, crew_stagger('g_'), crew_stagger('l_')), 12: merge(gfall, crew_stagger('l_')), 19: merge(gfall, lfall),
            24: merge(gfall, lfall), 30: merge(gfall, lfall), 48: merge(gfall, lfall)}
    for f, p in ((0, rest), (4, crack), (12, lurch), (19, down), (24, bounce), (30, down), (48, down)):
        u.key(f, merge(p, crew[f]))
    u.linear_at(12)


BREACH = 6
def act_ability(u):
    # Breach shot: a double charge. The crew brace before the touch-hole (frames 0 to 5); the gun goes off with far more
    # kick than its normal shot (frame 6): a huge flash, the barrel slams back and its muzzle jumps up, the whole
    # carriage leaps back off its wheels and thumps down; then it rolls home. 17 frames, about 0.7 s.
    rest = merge(HIDE, {})
    aim = merge(HIDE, {'barrel': R(-0.09), 'body': {'l': (0, 0, -0.02), 'r': (0.03, 0, 0)}, 'banner': R(0, 0, -0.1)})
    fuse = merge(HIDE, {'barrel': R(-0.1, 0, 0.005), 'body': {'l': (0, 0, -0.03), 'r': (0.035, 0, 0)}, 'keg': R(0.02)})
    def kick(k, rx, body, flash, sp, **kw):
        return merge(spin(sp), {'barrel': {'r': (rx, 0, 0), 'l': (0, k * math.cos(TILT), -k * math.sin(TILT))}, 'body': body, 'flash': flash}, kw)
    fire = kick(0.5, -0.34, {'l': (0, 0.2, 0.12), 'r': (-0.13, 0, 0)}, Sc(1.4), -0.35,
                keg={'r': (-0.25, 0, 0), 'l': (0, 0, 0.04)}, pole=R(-0.22, 0, 0), banner=R(0, 0, 0.7), drape_R=R(-0.5), drape_L=R(-0.5))
    bloom = kick(0.58, -0.22, {'l': (0, 0.32, 0.1), 'r': (-0.08, 0, 0)}, Sc(1.9, 1.9, 2.3), -0.6,
                 keg={'r': (0.12, 0, 0), 'l': (0, 0, 0.06)}, pole=R(0.12, 0, 0), banner=R(0, 0, 0.45), drape_R=R(-0.35), drape_L=R(-0.35))
    thump = kick(0.5, 0.06, {'l': (0, 0.36, -0.025), 'r': (0.05, 0, 0)}, Sc(0.8, 0.8, 1.1), -0.68,
                 keg=R(-0.08), pole=R(-0.06, 0, 0), banner=R(0, 0, -0.25), drape_R=R(0.1), drape_L=R(0.1))
    settle = kick(0.4, -0.02, {'l': (0, 0.37, 0.0), 'r': (-0.015, 0, 0)}, Sc(0.3, 0.3, 0.5), -0.7, banner=R(0, 0, 0.15))
    out = merge(HIDE, spin(-0.7), {'barrel': {'r': (0.0, 0, 0), 'l': (0, 0.22 * math.cos(TILT), -0.22 * math.sin(TILT))},
        'body': {'l': (0, 0.28, 0), 'r': (-0.005, 0, 0)}})
    home = merge(HIDE, spin(0.0), {})
    C0 = crew_rest(0)
    # braced before the shot: both dwarves crouch and shield their faces, the gunner reaching the linstock out at arm's length
    brace = {'g_chest': R(0.3, 0.25, 0), 'g_hips': {'r': (0.1, 0.15, 0), 'l': (0, 0.05, -0.03)}, 'g_head': R(0.45, 0, -0.3),
             'g_arm_R': R(-1.4, 0.8, 0), 'g_fore_R': R(-0.2), 'g_arm_L': R(-2.2, -0.5, 0), 'g_fore_L': R(-1.6),
             'g_thigh_R': R(-0.6), 'g_shin_R': R(1.0), 'g_thigh_L': R(-0.4), 'g_shin_L': R(0.8), 'g_ft_R': R(-0.5), 'g_ft_L': R(-0.5),
             'l_ft_R': R(-0.4), 'l_ft_L': R(-0.4),
             'l_chest': R(0.4), 'l_head': R(0.55), 'l_hips': Lo(0, 0, -0.07), 'l_arm_R': R(-2.4, 0.5, 0), 'l_fore_R': R(-1.7), 'l_arm_L': R(-2.4, -0.5, 0), 'l_fore_L': R(-1.7),
             'l_thigh_R': R(-0.6), 'l_shin_R': R(1.0), 'l_thigh_L': R(-0.6), 'l_shin_L': R(1.0)}
    # the blast: rocked back on their heels
    rock = merge(brace, {'g_chest': R(-0.25), 'g_head': R(-0.3), 'g_hips': Lo(0, 0.06, 0), 'l_chest': R(-0.3), 'l_head': R(-0.35), 'l_hips': Lo(0, 0.08, 0)})
    cheer = {'g_chest': R(-0.15), 'g_head': R(-0.25), 'g_arm_R': R(-0.6, 0.1, 0), 'g_fore_R': R(-1.0), 'g_arm_L': R(-2.9, -0.3, 0), 'g_fore_L': R(-0.2),
             'l_chest': R(-0.12), 'l_arm_R': R(-2.8, 0.3, 0), 'l_fore_R': R(-0.3), 'l_arm_L': R(-2.8, -0.3, 0), 'l_fore_L': R(-0.3)}
    B = BREACH
    crew = {0: C0, 3: merge(C0, brace), B - 1: merge(C0, brace), B: merge(C0, rock), B + 2: merge(C0, rock), B + 4: merge(C0, brace),
            B + 6: merge(C0, brace), 14: merge(C0, cheer), 17: C0}
    for f, p in ((0, rest), (3, aim), (B - 1, fuse), (B, fire), (B + 2, bloom), (B + 4, thump), (B + 6, settle), (14, out), (17, home)):
        u.key(f, merge(p, crew[f]))
    u.linear_at(B - 1, B)


if __name__ == '__main__':
    u = Unit('dawn_cannon', BONES, PAINT)
    build(u)
    fix_normals(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('die', act_die, False),
              ('ability', act_ability, False)],
             frames={'ability': [0, 3, 6, 8, 10, 13], 'walk': [0, 2, 4, 6, 8, 10], 'attack': [0, 6, SHOT, SHOT + 2, SHOT + 5, 20], 'die': [4, 10, 15, 19, 26, 44]})
