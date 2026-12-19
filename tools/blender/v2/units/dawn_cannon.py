# Dawn Cannon (Warband): a heavy dwarven field gun worked by two stout dwarves in horned helms and bronze pauldrons: a
# gunner with a smoking linstock at the breech (+X) and a loader with a rammer at the front right. A fat brass barrel
# with pale bands, glowing rune channels along the chase, a glowing sun on its back and a sunburst muzzle, rides
# between iron-strapped oak cheeks armoured with riveted bronze sun plates, on a dark oak frame with a spiked bronze
# ram at the front and four big iron-shod wheels with spiked hubs. A rune keg and a rack of glowing dawn shells ride on
# the frame; team drapes hang from the cheeks and a big two-part team banner flies from a pole with a sun finial.
# Attack: the gunner touches off the charge; the shot leaves the muzzle (bone `flash`) on frame 9 with a heavy recoil.
# Ability (Breach shot): the barrel dips, the loader runs round to the muzzle and rams a glowing shell home, the barrel
# rises, the gunner fires, and the whole gun leaps back on its wheels in a huge recoil (frame 20).
# Crew bones keep the g_ and l_ prefixes so lod.py keeps them.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge, fcurves_of
from mathutils import Vector
import bmesh
from races import crew_bones, build_crew, crew_walk, crew_idle, crew_fall, crew_stagger

V = Vector
PAINT = {
    'wood':   ('#6a4428', 'wood'),
    'woodD':  ('#46301e', 'wood'),
    'woodL':  ('#8a5e36', 'wood'),
    'gold':   ('#d8a040', 'gold'),
    'bronze': ('#a8682f', 'gold'),
    'pale':   ('#e6d08a', 'metal'),   # the Light element's pale gold (hubs, bands)
    'iron':   ('#4a4e56', 'metal'),
    'ironD':  ('#2f3138', 'metal'),
    'ink':    ('#1c1620', 'fabric'),
    'shot':   ('#3a3c46', 'metal'),
    'team':   ('#e9e5df', 'cloth'),
    'teamD':  ('#c9c3bb', 'cloth'),
    'elem':   ('#f2e3a0', 'fabric'),
    'rope':   ('#b89a62', 'fabric'),
    'glow':   ('#fff0c4', 'glow'),
    'skin':   ('#d69a72', 'skin'),
    'beard':  ('#b8551f', 'fur'),
    'beardD': ('#8a3c16', 'fur'),
    'steel':  ('#737b8a', 'metal'),
    'steelD': ('#474d5a', 'metal'),
    'leather':('#6a4430', 'leather'),
    'leatherD':('#45291c', 'leather'),
    'horn':   ('#e2d4b4', 'bone'),
    'beard2': ('#d8a64a', 'fur'),      # the gunner's straw-gold beard
    'beard2D':('#a07428', 'fur'),
}

WR, WX, WY, WZ = 0.52, 0.88, 0.76, 0.52           # wheel radius, wheel x, axle y, axle height
TILT = 0.3                                         # the barrel's rest elevation
PIV = V((0, 0.06, 1.46))                           # trunnions
AX = V((0, -math.cos(TILT), math.sin(TILT)))       # along the barrel toward the muzzle
UP = V((0, math.sin(TILT), math.cos(TILT)))        # the barrel's top
MUZ = PIV + AX * 1.72
POLE = V((0.64, -1.0, 0.78))
DIP = 0.5                                          # how far the barrel dips to be loaded

BONES = {
    'root':     (None,     (0, 0, 0)),
    'body':     ('root',   (0, 0, WZ)),
    'wheel_FR': ('root',   (-WX, -WY, WZ)),
    'wheel_FL': ('root',   (WX, -WY, WZ)),
    'wheel_BR': ('root',   (-WX, WY, WZ)),
    'wheel_BL': ('root',   (WX, WY, WZ)),
    'barrel':   ('body',   tuple(PIV)),
    'flash':    ('barrel', tuple(MUZ)),
    'keg':      ('body',   (0, 1.04, 0.8)),
    'pole':     ('body',   tuple(POLE)),
    'banner':   ('pole',   (POLE.x, POLE.y, 3.05)),
    'banner2':  ('banner', (POLE.x, POLE.y + 0.45, 2.55)),
    'drape_R':  ('body',   (-0.6, 0.2, 1.34)),
    'drape_L':  ('body',   (0.6, 0.2, 1.34)),
}
# the crew: a gunner at the left of the breech (+X), a loader with a rammer at the front right
GUNNER, LOADER = V((1.24, 0.3, 0)), V((-1.15, -1.45, 0))
BONES.update(crew_bones('g_', 'dwarf', GUNNER))
BONES.update(crew_bones('l_', 'dwarf', LOADER))
_LH = V(BONES['l_hand_R'][1]) + V((0, -0.02, -0.07))
SHELL = _LH + V((0, -0.86, 0.23))
BONES['l_shell'] = ('l_hand_R', tuple(SHELL))


def ring(u, mat, bone, c, r_in, r_out, width, n=16, bevel=0.0):
    """A flat ring around the X axis (a felloe or a tyre), centred at c."""
    c = V(c); verts, faces = [], []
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
    c = V(u.H[bone]); W = 0.2
    ring(u, 'woodD', bone, c, WR - 0.14, WR - 0.04, W, n=14)
    ring(u, 'iron', bone, c, WR - 0.05, WR, W + 0.014, n=16)
    for i in range(4):
        u.box('wood', bone, (0.08, 0.085, 2 * (WR - 0.08)), c, rot=(i * math.pi / 4 + 0.2, 0, 0), bevel=0.015)
    u.lathe('pale', bone, [(0.0, -0.14), (0.11, -0.14), (0.15, -0.08), (0.15, 0.08), (0.11, 0.14), (0.0, 0.14)], c, rot=(0, math.pi / 2, 0), n=10)
    u.cyl('bronze', bone, 0.085, 0.06, 0.1, c + V((sx * 0.17, 0, 0)), rot=(0, math.pi / 2, 0), n=8)
    u.spike('gold', bone, c + V((sx * 0.21, 0, 0)), c + V((sx * 0.36, 0, 0)), 0.05, n=6)                 # hub spike
    for i in range(8):
        a = 2 * math.pi * (i + 0.5) / 8
        p = c + V((sx * (W / 2 + 0.004), (WR - 0.02) * math.cos(a), (WR - 0.02) * math.sin(a)))
        u.cyl('ironD', bone, 0.025, 0.02, 0.02, p, rot=(0, math.pi / 2, 0), n=5)


def onbarrel(t, ang, r):
    """A point on the barrel's skin: t along the axis from the trunnions, ang around it from the top (+ to the left)."""
    return PIV + AX * t + (UP * math.cos(ang) + V((1, 0, 0)) * math.sin(ang)) * r


def crew_pad(u, p, sx, sd):
    """A small bronze dwarf pauldron with a trim and a team flap on a crew member's upper arm."""
    a = V(u.H[p + 'arm' + sd])
    u.ball('bronze', p + 'arm' + sd, 0.17, a + V((0.03 * sx, 0, 0.05)), scale=(1.15, 1.1, 0.75), seg=8, rings=4)
    u.torus('gold', p + 'arm' + sd, 0.165, 0.02, a + V((0.03 * sx, 0, 0.02)), seg=10, rseg=3)
    u.plate('team', p + 'arm' + sd, [(-0.09, 0.0), (0.09, 0.0), (0.08, -0.14), (0.0, -0.19), (-0.08, -0.14)], a + V((0.17 * sx, 0, -0.03)),
            rot=(0, 0, math.pi / 2 * sx), thick=0.02)


def build(u):
    H = u.H
    _box = u.box
    u.box = lambda *a, seg=1, **k: _box(*a, seg=1, **k)
    # ---- frame: two long rails, cross beams, axle trees with iron straps, a spiked bronze ram at the front ----
    for sx in (-1, 1):
        u.box('woodD', 'body', (0.26, 2.6, 0.28), (0.62 * sx, 0, 0.66), bevel=0.04)
        for y in (-1.25, 1.25):
            u.box('iron', 'body', (0.29, 0.1, 0.31), (0.62 * sx, y, 0.66), bevel=0.02)
        for y in (-WY, WY):
            u.box('iron', 'body', (0.29, 0.08, 0.32), (0.62 * sx, y, 0.64), bevel=0.015)
            u.box('ironD', 'body', (0.13, 0.26, 0.26), (0.79 * sx, y, WZ), bevel=0.03)
    for y in (-1.12, 1.1):
        u.box('wood', 'body', (1.04, 0.22, 0.22), (0, y, 0.66), bevel=0.03)
    for y in (-WY, WY):
        u.box('wood', 'body', (1.44, 0.26, 0.2), (0, y, WZ + 0.02), bevel=0.04)
        u.limb('iron', 'body', (-WX - 0.1, y, WZ), (WX + 0.1, y, WZ), 0.065, n=8)
    u.box('bronze', 'body', (1.2, 0.12, 0.34), (0, -1.36, 0.66), rot=(-0.15, 0, 0), bevel=0.04)          # the ram plate
    for x in (-0.4, 0.0, 0.4):
        u.spike('gold', 'body', (x, -1.42, 0.66), (x, -1.68, 0.6), 0.07, n=5)
    # ---- the carriage: stepped cheeks with iron straps, bronze sun plates, gold caps, a bed and the wedge ----
    cheek = [(-0.64, 0.78), (0.97, 0.78), (0.97, 1.01), (0.72, 1.01), (0.64, 1.14), (0.44, 1.14), (0.36, 1.3), (0.24, 1.38),
             (0.2, 1.54), (-0.06, 1.54), (-0.2, 1.46), (-0.44, 1.24), (-0.64, 1.02)]
    for sx in (-1, 1):
        u.poly('woodD', 'body', [(0, y, z) for y, z in cheek], loc=(0.52 * sx, 0, 0), solid=0.15, bevel=0.025)
        for y, h in ((-0.44, 0.54), (0.52, 0.4)):
            u.box('iron', 'body', (0.18, 0.07, h), (0.52 * sx, y, 0.78 + h / 2), bevel=0.012)
        # a riveted bronze plate with a sun boss over the cheek
        u.box('bronze', 'body', (0.05, 0.62, 0.3), (0.61 * sx, 0.04, 1.0), bevel=0.02)
        for y in (-0.24, 0.32):
            for z in (0.89, 1.11): u.ball('pale', 'body', 0.025, (0.64 * sx, y, z), seg=5, rings=3)
        u.cyl('gold', 'body', 0.1, 0.08, 0.05, (0.64 * sx, 0.04, 1.0), rot=(0, math.pi / 2, 0), n=10)
        u.cyl('glow', 'body', 0.055, 0.055, 0.03, (0.67 * sx, 0.04, 1.0), rot=(0, math.pi / 2, 0), n=8)
        u.box('gold', 'body', (0.19, 0.32, 0.07), (0.52 * sx, PIV.y, 1.57), bevel=0.02)
        u.box('gold', 'body', (0.18, 0.07, 0.32), (0.52 * sx, PIV.y - 0.14, 1.41), bevel=0.015)
        u.box('gold', 'body', (0.18, 0.07, 0.32), (0.52 * sx, PIV.y + 0.14, 1.41), bevel=0.015)
        u.box('gold', 'body', (0.17, 0.17, 0.13), (0.52 * sx, -0.58, 0.84), bevel=0.02)
        u.box('gold', 'body', (0.17, 0.17, 0.13), (0.52 * sx, 0.91, 0.84), bevel=0.02)
    u.box('wood', 'body', (0.92, 1.56, 0.08), (0, 0.15, 0.82), bevel=0.02)
    u.box('woodD', 'body', (0.92, 0.17, 0.38), (0, -0.5, 0.99), bevel=0.03)
    u.box('woodL', 'body', (0.36, 0.48, 0.13), (0, 0.6, 0.92), rot=(0.1, 0, 0), taper=(1, 0.7), bevel=0.02)
    u.cyl('iron', 'body', 0.03, 0.03, 0.16, (0, 0.88, 0.94), rot=(math.pi / 2, 0, 0), n=6)
    u.ball('gold', 'body', 0.045, (0, 0.97, 0.94), seg=8, rings=5)
    # ---- the barrel ----
    k_ = 1.1
    prof = [(0.0, -0.62), (0.27 * k_, -0.62), (0.37 * k_, -0.59), (0.41 * k_, -0.52), (0.41 * k_, -0.32), (0.38 * k_, -0.28),
            (0.38 * k_, 0.3), (0.35 * k_, 0.36), (0.32 * k_, 0.44), (0.3 * k_, 1.2), (0.32 * k_, 1.36), (0.38 * k_, 1.52),
            (0.38 * k_, 1.64), (0.34 * k_, 1.7), (0.24 * k_, 1.7), (0.22 * k_, 1.56), (0.0, 1.56)]
    rot = (math.pi / 2 - TILT, 0, 0)
    u.lathe('gold', 'barrel', prof, PIV, rot=rot, n=14)
    u.ball('gold', 'barrel', 0.17, PIV + AX * -0.75, seg=10, rings=6)
    u.cyl('gold', 'barrel', 0.11, 0.13, 0.14, PIV + AX * -0.65, rot=rot, n=10)
    u.cyl('ink', 'barrel', 0.24, 0.24, 0.02, PIV + AX * 1.57, rot=rot, n=12)
    for t, r, h in ((-0.44, 0.47, 0.08), (0.33, 0.445, 0.07), (1.14, 0.365, 0.06), (1.5, 0.43, 0.06)):
        u.cyl('pale', 'barrel', r, r, h, PIV + AX * t, rot=rot, n=14)
    # the sunburst mouth: gold rays round the muzzle, flaring out and forward
    for kk in range(12):
        g = 2 * math.pi * kk / 12
        side = UP * math.cos(g) + V((1, 0, 0)) * math.sin(g)
        L = 0.2 if kk % 2 == 0 else 0.13
        u.spike('gold', 'barrel', PIV + AX * 1.62 + side * 0.4, PIV + AX * (1.72 + 0.05) + side * (0.42 + L), 0.045, n=4)
    u.cyl('iron', 'barrel', 0.1, 0.1, 1.2, PIV, rot=(0, math.pi / 2, 0), n=8)
    for sx in (-1, 1):
        u.cyl('gold', 'barrel', 0.12, 0.12, 0.05, PIV + V((0.62 * sx, 0, 0)), rot=(0, math.pi / 2, 0), n=10)
        a = onbarrel(-0.05, 0.55 * sx, 0.41); b = onbarrel(0.2, 0.55 * sx, 0.41)
        mid = (a + b) / 2 + UP * 0.11 + V((0.05 * sx, 0, 0))
        u.limb('gold', 'barrel', a, mid, 0.038, 0.032, n=6); u.limb('gold', 'barrel', mid, b, 0.032, 0.038, n=6)
    # the sun on the barrel's back: a gold boss, a glowing face, rays that follow the curve
    st = 0.62
    u.cyl('gold', 'barrel', 0.14, 0.12, 0.06, onbarrel(st, 0, 0.35), rot=(-TILT, 0, 0), n=14)
    u.cyl('glow', 'barrel', 0.095, 0.08, 0.04, onbarrel(st, 0, 0.39), rot=(-TILT, 0, 0), n=12)
    for kk in range(10):
        f = 2 * math.pi * kk / 10; L = 0.3 if kk % 2 == 0 else 0.21
        a0, l0 = math.cos(f) * 0.11, math.sin(f) * 0.11
        a1, l1 = math.cos(f) * L, math.sin(f) * L
        u.spike('glow', 'barrel', onbarrel(st + a0, l0 / 0.35, 0.355), onbarrel(st + a1, l1 / 0.35, 0.335), 0.038, n=4)
    # glowing rune channels running down both flanks of the chase
    for sx in (-1, 1):
        a = 0.95 * sx
        n_ = UP * math.cos(a) + V((1, 0, 0)) * math.sin(a)
        e = n_.to_track_quat('Z', 'Y').to_euler()
        for t in (0.82, 1.0):
            u.ball('glow', 'barrel', 0.055, onbarrel(t, a, 0.335), scale=(0.7, 1.3, 0.3), rot=e, seg=4, rings=3, smooth=False)
    u.cyl('glow', 'barrel', 0.06, 0.06, 0.02, PIV + AX * -0.9, rot=rot, n=8)
    # ---- the muzzle flash: a blossom of flame along the bore, hidden until it fires ----
    fa = math.pi / 2 - TILT
    u.ball('glow', 'flash', 0.3, MUZ + AX * 0.22, scale=(1, 1.3, 1), rot=(-TILT, 0, 0), seg=10, rings=6)
    u.cyl('glow', 'flash', 0.27, 0.0, 1.0, MUZ + AX * 0.7, rot=(fa, 0, 0), n=8, smooth=False)
    for kk in range(7):
        g = 2 * math.pi * kk / 7 + 0.3
        side = UP * math.cos(g) + V((1, 0, 0)) * math.sin(g)
        u.spike('glow', 'flash', MUZ + AX * 0.12, MUZ + AX * 0.45 + side * 0.55, 0.1, n=4)
    # ---- the rune keg on the back, a rack of shot and glowing dawn shells at the front ----
    K = V(H['keg'])
    u.lathe('wood', 'keg', [(0.0, 0.0), (0.23, 0.0), (0.28, 0.15), (0.29, 0.28), (0.28, 0.41), (0.23, 0.56), (0.0, 0.56)], K + V((0, 0, 0.02)), n=12)
    for z, r in ((0.1, 0.265), (0.47, 0.265), (0.28, 0.3)):
        u.cyl('iron', 'keg', r, r, 0.04, K + V((0, 0, z + 0.02)), n=12)
    u.box('glow', 'keg', (0.03, 0.02, 0.14), K + V((0, -0.29, 0.3)), bevel=0)
    u.box('glow', 'keg', (0.1, 0.02, 0.03), K + V((0, -0.29, 0.34)), rot=(0, 0.5, 0), bevel=0)
    u.cyl('ink', 'keg', 0.04, 0.04, 0.04, K + V((0, 0, 0.59)), n=6)
    u.box('woodD', 'body', (0.74, 0.52, 0.05), (0, 1.04, 0.8), bevel=0.015)
    for (x, y, z) in ((-0.14, -0.95, 0.92), (0.14, -0.95, 0.92), (0, -0.72, 0.92)):
        u.ball('shot', 'body', 0.14, (x, y, z), seg=8, rings=5)
    for x in (-0.3, 0.3):   # two dawn shells standing in the rack
        u.cyl('pale', 'body', 0.075, 0.075, 0.2, (x, -0.8, 0.96), n=8)
        u.spike('glow', 'body', (x, -0.8, 1.06), (x, -0.8, 1.2), 0.075, n=8)
    # ---- a spare rammer slung on the right cheek ----
    u.limb('woodL', 'body', (-0.64, -0.75, 1.06), (-0.64, 0.85, 1.06), 0.028, n=6)
    u.cyl('rope', 'body', 0.075, 0.075, 0.18, (-0.64, -0.83, 1.06), rot=(math.pi / 2, 0, 0), n=8)
    # ---- team drapes on the cheeks ----
    for sx, b in ((-1, 'drape_R'), (1, 'drape_L')):
        D = V(H[b]); x = D.x + 0.05 * sx
        hem = [(-0.4, 0.0), (0.34, 0.0), (0.34, -0.44), (0.18, -0.58), (-0.0, -0.46), (-0.18, -0.6), (-0.4, -0.46)]
        u.poly('team', b, [(x + 0.005 * sx, D.y + y, D.z + z) for y, z in hem], solid=0.028, bevel=0.006)
        u.box('elem', b, (0.035, 0.76, 0.07), (x + 0.014 * sx, D.y - 0.03, D.z - 0.08), bevel=0.008)
        u.limb('iron', b, (x, D.y - 0.44, D.z + 0.01), (x, D.y + 0.38, D.z + 0.01), 0.02, n=5)
    # ---- the banner pole: a crossbar, a big two-part team banner, a sun finial ----
    P0 = V(H['pole'])
    u.limb('wood', 'pole', P0, P0 + V((0, 0, 2.55)), 0.04, 0.034, n=6)
    u.box('iron', 'pole', (0.11, 0.13, 0.15), P0 + V((0, 0, 0.1)), bevel=0.01)
    u.ball('gold', 'pole', 0.08, P0 + V((0, 0, 2.6)), seg=8, rings=6)
    for kk in range(8):
        f = 2 * math.pi * kk / 8
        u.spike('gold', 'pole', P0 + V((0, 0, 2.6)), P0 + V((0, 0.17 * math.cos(f), 2.6 + 0.17 * math.sin(f))), 0.032, n=4)
    B = V(H['banner']); B2 = V(H['banner2'])
    u.limb('wood', 'banner', B + V((0, -0.04, 0)), B + V((0, 0.95, 0)), 0.025, n=5)
    u.poly('team', 'banner', [(B.x, B.y + y, B.z + z) for y, z in [(0.0, 0.02), (0.92, 0.02), (0.92, -0.52), (0.0, -0.52)]], solid=0.024, bevel=0.005)
    u.box('elem', 'banner', (0.035, 0.92, 0.08), (B.x, B.y + 0.46, B.z - 0.07), bevel=0.008)
    for sx in (-1, 1):
        u.cyl('gold', 'banner', 0.14, 0.14, 0.02, (B.x + sx * 0.016, B.y + 0.46, B.z - 0.33), rot=(0, math.pi / 2, 0), n=12)
        u.cyl('glow', 'banner', 0.08, 0.08, 0.02, (B.x + sx * 0.024, B.y + 0.46, B.z - 0.33), rot=(0, math.pi / 2, 0), n=8)
    u.poly('team', 'banner2', [(B.x, B.y + y, B2.z + 0.05 + z) for y, z in [(0.0, 0.0), (0.92, 0.0), (0.92, -0.5), (0.46, -0.34), (0.0, -0.5)]], solid=0.024, bevel=0.005)
    u.box('elem', 'banner2', (0.035, 0.9, 0.05), (B.x, B.y + 0.46, B2.z - 0.02), bevel=0.006)
    # ---- the wheels ----
    for b, sx in (('wheel_FR', -1), ('wheel_FL', 1), ('wheel_BR', -1), ('wheel_BL', 1)):
        wheel(u, b, sx)
    # ---- dwarven runes cut into the cheeks' iron straps ----
    for sx in (-1, 1):
        for y in (-0.44, 0.52):
            x = 0.61 * sx
            u.box('glow', 'body', (0.02, 0.018, 0.17), (x, y, 1.12), bevel=0)
            u.box('glow', 'body', (0.02, 0.018, 0.085), (x, y + 0.025 * sx, 1.18), rot=(0.8 * sx, 0, 0), bevel=0)
    # ---- the crew, with small bronze pauldrons and team flaps ----
    build_crew(u, 'g_', 'dwarf', GUNNER, tool='linstock', look={'beard': 'beard2', 'beardD': 'beard2D'})
    build_crew(u, 'l_', 'dwarf', LOADER, tool='rammer')
    u.box = _box
    for p in ('g_', 'l_'):
        for sx, sd in ((-1, '_R'), (1, '_L')): crew_pad(u, p, sx, sd)
    # a heavier rammer pole over the crew's thin one, a bronze ram head, and the glowing dawn shell on it (hidden
    # until the ability)
    u.limb('woodL', 'l_hand_R', _LH + V((0, 0.5, -0.13)), _LH + V((0, -0.7, 0.2)), 0.042, n=6)
    u.cyl('bronze', 'l_hand_R', 0.1, 0.1, 0.16, _LH + V((0, -0.76, 0.215)), rot=(math.pi / 2 - 0.27, 0, 0), n=8)
    u.ball('pale', 'l_shell', 0.13, SHELL + V((0, 0.0, 0)), scale=(1, 1.3, 1), seg=8, rings=5)
    u.spike('glow', 'l_shell', SHELL + V((0, -0.1, 0)), SHELL + V((0, -0.4, 0)), 0.13, n=8)
    u.torus('gold', 'l_shell', 0.13, 0.025, SHELL, rot=(math.pi / 2, 0, 0), seg=10, rseg=3)


def fix_normals(u):
    for o in u.parts:
        bm = bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(o.data); bm.free()


def linear_wheels(u):
    for fc in fcurves_of(u.ao.animation_data.action):
        if 'wheel_' in fc.data_path and 'rotation' in fc.data_path:
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'


HIDE = {'flash': Sc(0.01), 'l_shell': Sc(0.01)}
WHEELS = ('wheel_FR', 'wheel_FL', 'wheel_BR', 'wheel_BL')
def spin(a): return {w: R(a) for w in WHEELS}

# the gunner holds the linstock upright before him; the loader holds the rammer slanted up before him
GUN_HOLD = {'g_arm_R': R(-0.45, 0.1, 0), 'g_fore_R': R(-1.1), 'g_arm_L': R(-0.1, -0.1, 0), 'g_fore_L': R(-0.4)}
RAM_HOLD = {'l_arm_R': R(-0.35, 0.1, 0), 'l_fore_R': R(-0.55), 'l_hand_R': R(0.5), 'l_arm_L': R(-0.5, -0.25, 0), 'l_fore_L': R(-0.7)}
def crew_rest(t):
    return merge(crew_idle('g_', t), GUN_HOLD, crew_idle('l_', t, 1.7), RAM_HOLD)


def act_idle(u):
    n = 48
    for f in range(0, n + 1, 4):
        t = 2 * math.pi * f / n; s = math.sin(t)
        u.key(f, merge(HIDE, {'body': {'l': (0, 0, 0.006 * s), 'r': (0.004 * math.sin(t + 0.8), 0, 0)},
            'barrel': R(-0.012 * math.sin(t + 1.2)), 'keg': R(0, 0.01 * math.sin(t * 2), 0),
            'pole': R(0, 0.02 * math.sin(t + 0.5), 0), 'banner': R(0, 0, 0.16 * math.sin(t) + 0.06 * math.sin(3 * t)),
            'banner2': R(0.06 * math.sin(t - 1.0), 0, 0.1 * math.sin(t - 1.2)),
            'drape_R': R(0, 0.04 * math.sin(t + 0.3), 0), 'drape_L': R(0, -0.04 * math.sin(t + 0.9), 0)}, crew_rest(t)))


def act_walk(u):
    n = 24
    for f in range(0, n + 1, 2):
        t = 2 * math.pi * f / n; s2 = math.sin(2 * t); c = math.cos(t)
        u.key(f, merge(HIDE, spin(2 * math.pi * f / n), {
            'body': {'l': (0, 0, 0.012 * abs(math.sin(2 * t))), 'r': (0.018 * s2, 0.02 * math.sin(t), 0)},
            'barrel': R(0.03 * math.sin(2 * t - 0.8)), 'keg': R(0.03 * math.sin(2 * t - 1.2), 0.02 * c, 0),
            'pole': R(0.04 * math.sin(2 * t - 0.6), -0.03 * math.sin(t), 0), 'banner': R(0, 0, -0.35 + 0.15 * math.sin(2 * t - 1.5)),
            'banner2': R(0.1 * math.sin(2 * t - 2.2), 0, -0.2 + 0.15 * math.sin(2 * t - 2.4)),
            'drape_R': R(-0.12 + 0.06 * math.sin(2 * t - 1), 0.03, 0), 'drape_L': R(-0.12 + 0.06 * math.sin(2 * t - 1), -0.03, 0)},
            crew_walk('g_', 2 * t, 0.4), GUN_HOLD, crew_walk('l_', 2 * t + math.pi, 0.4), RAM_HOLD))
    linear_wheels(u)


SHOT = 9
def recoil(k, rx, spin_, flash, body_y=0.1, body_r=-0.07, extra=None):
    return merge(spin(spin_), {'barrel': {'r': (rx, 0, 0), 'l': (0, k * math.cos(TILT), -k * math.sin(TILT))},
        'body': {'l': (0, body_y, 0.02), 'r': (body_r, 0, 0)}, 'flash': Sc(*flash) if isinstance(flash, tuple) else Sc(flash)}, extra or {})


GREACH = {'g_chest': R(0.25, -0.35, 0), 'g_hips': R(0.05, -0.1, 0), 'g_arm_R': R(-1.3, 0.7, 0), 'g_fore_R': R(-0.5), 'g_head': R(0, 0, 0.3)}
DUCK_G = {'g_chest': R(0.3, 0.2, 0), 'g_hips': {'r': (0.1, 0.15, 0), 'l': (0, 0.05, -0.08)}, 'g_head': R(0.4), 'g_arm_R': R(-0.4, 0.4, 0),
          'g_arm_L': R(-2.2, -0.5, 0), 'g_fore_L': R(-1.5), 'g_thigh_R': R(-0.5), 'g_shin_R': R(0.9), 'g_thigh_L': R(-0.3), 'g_shin_L': R(0.7)}
DUCK_L = {'l_chest': R(0.35), 'l_head': R(0.5), 'l_hips': {'l': (-0.05, 0.05, -0.06), 'r': (0, 0, -0.4)}, 'l_arm_R': R(-1.2, 0.5, 0), 'l_fore_R': R(-1.2),
          'l_arm_L': R(-2.4, -0.5, 0), 'l_fore_L': R(-1.6), 'l_thigh_R': R(-0.5), 'l_shin_R': R(0.9), 'l_thigh_L': R(-0.5), 'l_shin_L': R(0.9)}
CHEER = {'g_chest': R(-0.15), 'g_head': R(-0.2), 'g_arm_R': R(-0.6, 0.1, 0), 'g_fore_R': R(-1.0), 'g_arm_L': R(-2.8, -0.3, 0), 'g_fore_L': R(-0.3),
         'l_chest': R(-0.1), 'l_arm_L': R(-2.7, -0.3, 0), 'l_fore_L': R(-0.4)}


def act_attack(u):
    aim = merge(HIDE, {'barrel': R(-0.06), 'body': {'l': (0, 0, -0.012), 'r': (0.02, 0, 0)}, 'banner': R(0, 0, -0.05)})
    fuse = merge(HIDE, {'barrel': R(-0.065, 0, 0.005), 'body': {'l': (0, 0, -0.014), 'r': (0.022, 0, 0)}})
    fire = recoil(0.38, -0.17, -0.28, 1.0, extra={'keg': R(-0.12), 'pole': R(-0.1, 0, 0), 'banner': R(0, 0, 0.5), 'banner2': R(-0.3),
                                                 'drape_R': R(-0.3), 'drape_L': R(-0.3), 'l_shell': Sc(0.01)})
    bloom = recoil(0.46, -0.1, -0.45, (1.4, 1.4, 1.7), 0.16, -0.03, {'keg': R(0.06), 'pole': R(0.06, 0, 0), 'banner': R(0, 0, 0.3), 'banner2': R(0.3),
                                                                  'drape_R': R(-0.18), 'drape_L': R(-0.18), 'l_shell': Sc(0.01)})
    fade = recoil(0.38, 0.02, -0.47, (0.5, 0.5, 0.8), 0.16, 0.025, {'keg': R(-0.03), 'banner': R(0, 0, -0.2), 'banner2': R(-0.1), 'l_shell': Sc(0.01)})
    out = merge(HIDE, spin(-0.47), {'barrel': {'l': (0, 0.2 * math.cos(TILT), -0.2 * math.sin(TILT))}, 'body': {'l': (0, 0.13, 0), 'r': (-0.008, 0, 0)}})
    home = merge(HIDE, spin(0.0), {})
    C0 = crew_rest(0)
    crew = {0: C0, 5: merge(C0, GREACH), SHOT - 1: merge(C0, GREACH), SHOT: merge(C0, DUCK_G, DUCK_L), SHOT + 2: merge(C0, DUCK_G, DUCK_L),
            SHOT + 4: merge(C0, DUCK_G, DUCK_L), SHOT + 6: merge(C0, CHEER), 24: C0}
    for f, p in ((0, HIDE), (5, aim), (SHOT - 1, fuse), (SHOT, fire), (SHOT + 2, bloom), (SHOT + 4, fade), (SHOT + 6, out), (24, home)):
        u.key(f, merge(p, crew[f]))
    u.linear_at(SHOT - 1, SHOT)


FIRE = 20
def act_ability(u):
    # Breach shot: the barrel dips (frames 0-5) while the loader runs round in front of the muzzle, turns and rams a
    # glowing shell home (two shoves, the shell gone by frame 12); he dives aside, the barrel rises, the gunner leans in
    # with the linstock, and on frame 20 the gun fires with a huge recoil: the carriage leaps back, front wheels lifting
    C0 = crew_rest(0)
    dip = merge(HIDE, {'barrel': R(DIP), 'body': {'l': (0, 0, -0.01), 'r': (0.02, 0, 0)}, 'banner2': R(0.1)})
    # the loader in front of the muzzle, turned to face the gun, the rammer levelled at the bore
    def ram(push, shell=1.0):
        return {'l_hips': {'l': (1.3 - 0.37 * push, -1.5 + 0.93 * push, -0.02), 'r': (0.06 * push, 0, 3.45)}, 'l_chest': R(0.25 + 0.08 * push),
                'l_head': R(-0.2), 'l_arm_R': R(-1.3, 0.05, 0), 'l_fore_R': R(-0.15), 'l_hand_R': R(2.4),
                'l_arm_L': R(-1.15, -0.12, 0), 'l_fore_L': R(-0.4), 'l_thigh_R': R(-0.5), 'l_shin_R': R(0.6), 'l_foot_R': R(-0.1),
                'l_thigh_L': R(0.3), 'l_shin_L': R(0.3), 'l_shell': Sc(shell)}
    run = {'l_hips': {'l': (0.7, -0.9, 0.04), 'r': (0.15, 0, 2.0)}, 'l_chest': R(0.3), 'l_thigh_R': R(-0.8), 'l_shin_R': R(0.9),
           'l_thigh_L': R(0.5), 'l_shin_L': R(0.4), 'l_arm_R': R(-0.6, 0.1, 0), 'l_fore_R': R(-0.6), 'l_hand_R': R(0.8), 'l_shell': Sc(1.0)}
    dive = merge(DUCK_L, {'l_hips': {'l': (0.1, -0.15, -0.08), 'r': (0.2, 0, -0.6)}, 'l_shell': Sc(0.01)})
    rise = merge(HIDE, {'barrel': R(-0.08), 'body': {'l': (0, 0, -0.016), 'r': (0.025, 0, 0)}})
    big = recoil(0.5, -0.3, -0.9, (1.8, 1.8, 2.2), 0.38, -0.2, {'keg': R(-0.3), 'pole': R(-0.22, 0, 0), 'banner': R(0, 0, 0.8), 'banner2': R(-0.5),
        'drape_R': R(-0.5), 'drape_L': R(-0.5), 'wheel_FR': {'l': (0, 0, 0.12)}, 'wheel_FL': {'l': (0, 0, 0.12)}, 'l_shell': Sc(0.01)})
    big['body']['l'] = (0, 0.38, 0.1)
    bloom = recoil(0.56, -0.2, -1.3, (2.1, 2.1, 2.5), 0.55, -0.08, {'keg': R(0.15), 'pole': R(0.12, 0, 0), 'banner': R(0, 0, 0.4), 'banner2': R(0.45),
        'drape_R': R(-0.25), 'drape_L': R(-0.25), 'l_shell': Sc(0.01)})
    settle = recoil(0.3, 0.04, -1.45, (0.4, 0.4, 0.7), 0.6, 0.03, {'keg': R(-0.08), 'banner': R(0, 0, -0.3), 'banner2': R(-0.2), 'l_shell': Sc(0.01)})
    rest = merge(HIDE, spin(-1.45), {'body': {'l': (0, 0.6, 0)}, 'barrel': {'l': (0, 0.06 * math.cos(TILT), -0.06 * math.sin(TILT))}})
    keys = ((0, HIDE, C0), (4, merge(dip, {'l_shell': Sc(1.0)}), merge(C0, run)), (7, dip, merge(C0, ram(0.0))), (9, dip, merge(C0, ram(0.22))),
            (10, dip, merge(C0, ram(0.05))), (12, dip, merge(C0, ram(0.3, 0.01))), (15, rise, merge(C0, GREACH, dive)),
            (FIRE - 1, rise, merge(C0, GREACH, DUCK_L)), (FIRE, big, merge(C0, DUCK_G, DUCK_L)), (FIRE + 3, bloom, merge(C0, DUCK_G, DUCK_L)),
            (FIRE + 7, settle, merge(C0, DUCK_G, DUCK_L)), (FIRE + 12, rest, merge(C0, CHEER)), (40, rest, C0))
    for f, p, c in keys:
        u.key(f, merge(p, c))
    u.linear_at(FIRE - 1, FIRE)


def act_die(u):
    crack = merge(HIDE, {'wheel_FR': {'r': (0.1, 0.1, 0), 'l': (-0.12, 0, -0.04)}, 'body': {'l': (0, 0.05, -0.03), 'r': (0.04, -0.06, 0)},
        'barrel': R(-0.08), 'pole': R(0, -0.08, 0), 'banner': R(0, 0, 0.3)})
    lurch = merge(HIDE, {'wheel_FR': {'r': (0.9, 0.5, 0), 'l': (-0.45, -0.12, -0.15)}, 'wheel_BR': R(0, -0.12, 0),
        'body': {'l': (0, 0.06, -0.2), 'r': (0.18, -0.24, 0.05)}, 'barrel': {'r': (0.35, 0, 0.1), 'l': (0, -0.08, 0)},
        'keg': R(-0.5, 0.2, 0), 'pole': R(0.1, 0.5, 0), 'banner': R(0, 0, 0.5), 'banner2': R(0.3), 'drape_R': R(0, -0.3, 0), 'drape_L': R(0, 0.2, 0)})
    down = merge(HIDE, {'wheel_FR': {'r': (1.3, 1.5, 0), 'l': (-0.8, -0.3, -0.41)}, 'wheel_BR': R(0, -0.18, 0), 'wheel_FL': R(0, 0.05, 0),
        'body': {'l': (0, 0.06, -0.31), 'r': (0.26, -0.3, 0.07)}, 'barrel': {'r': (0.5, 0, 0.16), 'l': (-0.04, -0.12, -0.04)},
        'keg': {'r': (-1.6, 0.3, 0), 'l': (0.12, 0.5, -0.47)}, 'pole': R(0.25, 1.55, 0), 'banner': R(0, 0, 0.1), 'banner2': R(0.2),
        'drape_R': R(0, -0.5, 0), 'drape_L': R(0, 0.4, 0)})
    bounce = merge(down, {'body': {'l': (0, 0, 0.03), 'r': (-0.03, 0.03, 0)}, 'barrel': R(-0.05), 'pole': R(0, -0.15, 0), 'keg': {'r': (0, 0, 0.4), 'l': (0.02, 0.12, 0)},
        'banner2': R(-0.4)})
    C0 = crew_rest(0)
    gfall = merge(crew_fall('g_', 0.6, back=1.0, side=0.3), {'g_arm_R': R(-0.2, 1.2, 0)})
    lfall = merge(crew_fall('l_', 0.6, back=-1.0, side=-0.2), {'l_hand_R': R(0.3)})
    crew = {0: C0, 4: merge(C0, crew_stagger('g_'), crew_stagger('l_')), 12: merge(gfall, crew_stagger('l_')), 19: merge(gfall, lfall),
            24: merge(gfall, lfall), 30: merge(gfall, lfall), 48: merge(gfall, lfall)}
    for f, p in ((0, HIDE), (4, crack), (12, lurch), (19, down), (24, bounce), (30, down), (48, down)):
        u.key(f, merge(p, crew[f]))
    u.linear_at(12)


if __name__ == '__main__':
    u = Unit('dawn_cannon', BONES, PAINT)
    build(u)
    fix_normals(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('ability', act_ability, False),
              ('die', act_die, False)],
             frames={'walk': [0, 2, 4, 6, 8, 10], 'attack': [0, 6, SHOT, SHOT + 2, SHOT + 5, 20], 'ability': [4, 9, 15, FIRE, FIRE + 3, FIRE + 12],
                     'die': [4, 10, 15, 19, 26, 44]},
             hit=SHOT, ability_hit=FIRE)
