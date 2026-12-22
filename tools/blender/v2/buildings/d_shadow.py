# Runecaster's Vault (Dwarves, Shadow spawner, Bronze, .# / .# / ##): a hooked rune vault. A strongroom of black-capped stone
# with a tall rune obelisk stands at the back; from it a barrel-vaulted gallery runs to the front, a great glowing rune on
# every bay of its roof, and ends in the round bronze vault door. There it hooks to the left into a low side vault and a domed
# rune shrine, where the Runecaster's own stones float round a dark orb. A leaning runestone and the rune staff stand in front.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R
from shape import Shape, rings_out
from bd_parts import PAINT as BP, prism_x, prism_y, rock, rivets, banner
from be_parts import crescent

ID = 'd_shadow'
T = Shape(ID)
PAINT = dict(BP)
PAINT.update({'obsid': ('#2c2836', 'stone'), 'violet': ('#4a3a66', 'fabric'), 'slate': ('#3f3a55', 'stone')})
MX, MR, MZ = 0.5, 0.35, 0.4            # the gallery: middle line x, roof radius, spring height
FY = -1.31                             # the door's face
SY, SR, SZ = -0.9, 0.27, 0.32          # the side vault: middle line y, roof radius, spring height
DX, DY = -0.45, -0.88                  # the shrine
BY = 0.98                              # the strongroom
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)),
         'flag_R': ('body', (MX, 0.52, 1.1)), 'flag_L': ('body', (-0.02, SY - 0.33, 0.44)),
         'marks': ('body', (MX, 0, 0.7)),     # the runes and the staff: their own bone, so the light copy keeps them
         'runes': ('body', (DX, DY, 0.98))}

# made-up runes, strokes in a -1..1 box
GLYPHS = [[(-0.5, -1, -0.5, 1), (-0.5, 1, 0.5, 0.35), (-0.5, 0.2, 0.5, -0.45)],
          [(0, -1, 0, 0), (0, 0, 0.55, 0.5), (0.55, 0.5, 0, 1), (0, 1, -0.55, 0.5), (-0.55, 0.5, 0, 0)],
          [(-0.55, -1, -0.55, 1), (0.55, -1, 0.55, 1), (-0.55, 0.45, 0.55, -0.45)],
          [(-0.5, -0.9, 0.5, -0.9), (-0.5, 0.9, 0.5, 0.9), (-0.5, -0.9, 0.5, 0.9), (-0.5, 0.9, 0.5, -0.9)],
          [(-0.4, -1, -0.4, 1), (-0.4, 0.65, 0.5, 0), (0.5, 0, -0.4, -0.65)]]

def glyph(u, k, loc, s, w=0.03, wall=False, bone='marks', thick=0.03):
    """A glowing rune, s half its height: flat on a roof (its top to the back), or upright on a wall facing -Y."""
    x, y, z = loc
    for a, b, c, d in GLYPHS[k % len(GLYPHS)]:
        a, b, c, d = a * s, b * s, c * s, d * s; L = math.hypot(c - a, d - b) + w * 0.6; ang = math.atan2(d - b, c - a); mx, my = (a + c) / 2, (b + d) / 2
        if wall: u.box('glow', bone, (L, thick, w), (x + mx, y, z + my), rot=(0, -ang, 0), bevel=0, seg=1)
        else: u.box('glow', bone, (L, w, thick), (x + mx, y + my, z), rot=(0, 0, ang), bevel=0, seg=1)

def vault(r, z, c, n=10, drop=0.06):
    return [(c - r, z - drop)] + [(c - r * math.cos(math.pi * i / n), z + r * math.sin(math.pi * i / n)) for i in range(n + 1)] + [(c + r, z - drop)]

def plaque(u, k, x, y, z, s=0.115):
    u.box('stoneL', 'body', (s * 2.1, s * 2.5, 0.07), (x, y, z), bevel=0.018, seg=1)
    glyph(u, k, (x, y, z + 0.035), s * 0.82, w=0.036)

def gallery(u):
    y0, y1 = FY + 0.06, 0.72; L = y1 - y0; m = (y0 + y1) / 2
    u.box('stoneD', 'body', (0.78, L, 0.12), (MX, m, 0.06), bevel=0.02, seg=1)
    u.box('stone', 'body', (0.66, L, MZ - 0.06), (MX, m, 0.08 + (MZ - 0.06) / 2), bevel=0.0, seg=1)
    prism_y(u, 'slate', 'body', vault(MR, MZ, MX), y0, y1)
    for sx in (-1, 1): u.box('stoneL', 'body', (0.09, L, 0.07), (MX + sx * 0.335, m, MZ - 0.03), bevel=0.012, seg=1)
    ribs = (0.56, 0.12, -0.32, -0.62)
    for y in ribs:
        prism_y(u, 'bronze', 'body', vault(MR + 0.035, MZ, MX), y - 0.035, y + 0.035)
        for sx in (-1, 1): u.box('stoneD', 'body', (0.09, 0.12, MZ - 0.02), (MX + sx * 0.345, y, (MZ - 0.02) / 2), taper=(0.7, 0.8), bevel=0.012, seg=1)
    # the team's drape over the middle bay, runes on the roof, lit slots in the walls
    prism_y(u, 'team', 'body', vault(MR + 0.018, MZ, MX, drop=0.12), -0.24, 0.04)
    for k, y in enumerate((0.34, -0.1, -0.47)): plaque(u, k, MX, y, MZ + MR + 0.015, 0.115 if k < 2 else 0.09)
    for sx in (-1, 1):
        for y in (0.34, -0.1): u.box('glow', 'body', (0.03, 0.09, 0.15), (MX + sx * 0.335, y, 0.22), bevel=0, seg=1)

def strongroom(u):
    x, y = MX, BY
    u.box('stoneD', 'body', (0.8, 0.8, 0.14), (x, y, 0.07), bevel=0.02, seg=1)
    u.box('stone', 'body', (0.74, 0.72, 0.86), (x, y, 0.53), taper=(0.86, 0.86), bevel=0.03, seg=1)
    u.box('bronze', 'body', (0.73, 0.71, 0.05), (x, y, 0.58), bevel=0.01, seg=1)
    u.box('stoneL', 'body', (0.74, 0.72, 0.1), (x, y, 1.0), bevel=0.025, seg=1)
    u.box('obsid', 'body', (0.62, 0.6, 0.12), (x, y, 1.1), taper=(0.62, 0.62), bevel=0.015, seg=1)
    for sx in (-1, 1):
        for sy in (-1, 1): u.box('stoneL', 'body', (0.17, 0.17, 0.17), (x + sx * 0.29, y + sy * 0.28, 1.09), taper=(0.7, 0.7), bevel=0.018, seg=1)
        u.box('stoneL', 'body', (0.05, 0.3, 0.34), (x + sx * 0.355, y, 0.36), bevel=0.012, seg=1)      # a lit rune on each side
        u.box('glow', 'body', (0.06, 0.05, 0.24), (x + sx * 0.36, y, 0.36), bevel=0, seg=1)
        u.box('glow', 'body', (0.06, 0.17, 0.045), (x + sx * 0.36, y, 0.4), rot=(0.6, 0, 0), bevel=0, seg=1)
    u.box('stoneL', 'body', (0.34, 0.05, 0.42), (x, y + 0.35, 0.38), bevel=0.012, seg=1)
    glyph(u, 4, (x, y + 0.375, 0.38), 0.15, w=0.04, wall=True)
    # the obelisk
    u.box('obsid', 'body', (0.2, 0.2, 0.42), (x, y, 1.35), taper=(0.62, 0.62), bevel=0.014, seg=1)
    u.spike('obsid', 'body', (x, y, 1.55), (x, y, 1.72), 0.092, n=4)
    u.box('bronze', 'body', (0.225, 0.225, 0.045), (x, y, 1.19), bevel=0.008, seg=1)
    glyph(u, 1, (x, y - 0.09, 1.37), 0.11, w=0.03, wall=True); glyph(u, 1, (x, y + 0.09, 1.37), 0.11, w=0.03, wall=True)
    banner(u, 'flag_R', x, y - 0.33, 0.97, w=0.3, h=0.3)

def door(u):
    x = MX
    for sx in (-1, 1):
        u.box('stoneL', 'body', (0.15, 0.2, 0.62), (x + sx * 0.33, FY + 0.05, 0.31), taper=(0.75, 0.75), bevel=0.02, seg=1)
        u.spike('bronze', 'body', (x + sx * 0.335, FY + 0.05, 0.61), (x + sx * 0.345, FY + 0.03, 0.78), 0.05, n=6)
    prism_y(u, 'stoneL', 'body', vault(0.4, 0.44, x, 12, 0.42), FY + 0.0, FY + 0.15, bevel=0.015)
    prism_y(u, 'bronze', 'body', vault(0.42, 0.45, x, 12, 0.0), FY + 0.04, FY + 0.12, bevel=0.0)
    dz = 0.38; rx = (math.pi / 2, 0, 0)
    u.cyl('stoneD', 'body', 0.32, 0.32, 0.06, (x, FY - 0.005, dz), rot=rx, n=16)
    u.cyl('bronze', 'body', 0.27, 0.27, 0.06, (x, FY - 0.035, dz), rot=rx, n=16)
    u.cyl('gunmetal', 'body', 0.13, 0.11, 0.05, (x, FY - 0.08, dz), rot=rx, n=10)
    for i in range(8):
        a = i / 8 * 2 * math.pi + 0.2
        u.box('glow', 'marks', (0.085, 0.03, 0.04), (x + math.cos(a) * 0.2, FY - 0.066, dz + math.sin(a) * 0.2), rot=(0, -a, 0), bevel=0, seg=1)
    for i in range(3): 
        a = i / 3 * math.pi + 0.3
        u.box('brass', 'body', (0.32, 0.03, 0.035), (x, FY - 0.11, dz), rot=(0, -a, 0), bevel=0, seg=1)
    u.ball('glow', 'marks', 0.045, (x, FY - 0.125, dz), seg=8, rings=5)
    # the shadow crescent over the door
    crescent(u, 'obsid', 'body', 0.17, (x, FY + 0.08, 1.0), open_ang=math.pi / 2, thick=0.07, width=0.42)
    crescent(u, 'glow', 'marks', 0.125, (x, FY + 0.05, 0.985), open_ang=math.pi / 2, thick=0.05, width=0.24)
    u.box('stoneL', 'body', (0.42, 0.08, 0.05), (x, FY - 0.0, 0.025), bevel=0.01, seg=1)

def hook(u):
    x0, x1 = DX, 0.24; L = x1 - x0; m = (x0 + x1) / 2
    u.box('stoneD', 'body', (L, 0.66, 0.1), (m, SY, 0.05), bevel=0.0, seg=1)
    u.box('stone', 'body', (L, 0.52, SZ), (m, SY, SZ / 2 + 0.03), bevel=0.0, seg=1)
    prism_x(u, 'slate', 'body', vault(SR, SZ, SY), x0, x1)
    for x in (0.13,): prism_x(u, 'bronze', 'body', vault(SR + 0.032, SZ, SY), x - 0.035, x + 0.035)
    plaque(u, 3, -0.03, SY, SZ + SR + 0.015, 0.09)
    u.box('stoneL', 'body', (0.16, 0.05, 0.2), (-0.03, SY + 0.27, 0.2), bevel=0.0, seg=1); u.box('glow', 'body', (0.08, 0.07, 0.13), (-0.03, SY + 0.27, 0.2), bevel=0, seg=1)
    banner(u, 'flag_L', -0.02, SY - 0.3, 0.42, w=0.22, h=0.3)
    # the shrine: an eight-sided drum, a stepped dome, the altar on it
    o = math.pi / 8; c = (DX, DY, 0)
    u.lathe('stoneD', 'body', [(0.375, 0.0), (0.375, 0.08), (0.34, 0.13)], c, rot=(0, 0, o), n=8, smooth=False)
    u.lathe('stone', 'body', [(0.33, 0.1), (0.31, 0.45)], c, rot=(0, 0, o), n=8, smooth=False)
    u.lathe('bronze', 'body', [(0.32, 0.41), (0.37, 0.46), (0.37, 0.52), (0.3, 0.55)], c, rot=(0, 0, o), n=8, smooth=False)
    u.lathe('slate', 'body', [(0.31, 0.53), (0.27, 0.64), (0.17, 0.72)], c, rot=(0, 0, o), n=8, smooth=False)
    u.lathe('stoneL', 'body', [(0.17, 0.68), (0.12, 0.74), (0.12, 0.78), (0.18, 0.82), (0.18, 0.87), (0.0, 0.87)], c, rot=(0, 0, o), n=8, smooth=False)
    u.torus('glow', 'body', 0.13, 0.018, (DX, DY, 0.875), seg=12, rseg=4)
    for i in range(8):
        a = i * math.pi / 4
        if i in (0,): continue
        u.box('glow', 'body', (0.03, 0.055, 0.17), (DX + math.cos(a) * 0.3, DY + math.sin(a) * 0.3, 0.27), rot=(0, 0, a), bevel=0, seg=1)
        u.box('glow', 'body', (0.03, 0.13, 0.035), (DX + math.cos(a) * 0.3, DY + math.sin(a) * 0.3, 0.34 - 0.13 * (i % 2)), rot=(0.6 * (-1) ** i, 0, a), bevel=0, seg=1)
    # a dark orb and the Runecaster's stones floating round it
    u.ball('obsid', 'runes', 0.1, (DX, DY, 1.02), seg=10, rings=7)
    u.torus('glow', 'runes', 0.105, 0.014, (DX, DY, 1.02), rot=(0.5, 0.3, 0), seg=12, rseg=4)
    for i in range(5):
        a = i / 5 * 2 * math.pi - math.pi / 2; px, py, pz = DX + math.cos(a) * 0.25, DY + math.sin(a) * 0.25, 1.0 + 0.05 * math.sin(a * 2)
        u.box('stoneL', 'runes', (0.12, 0.045, 0.16), (px, py, pz), rot=(0.15, 0, a + math.pi / 2), bevel=0.014, seg=1)
        for zz, w, tl in ((0, 0.03, 0), (0.015, 0.03, 0.6)):
            u.box('glow', 'runes', (0.03 if tl == 0 else 0.085, 0.06, 0.11 if tl == 0 else 0.03), (px, py, pz + zz), rot=(0.15, tl, a + math.pi / 2), bevel=0, seg=1)

def yard(u):
    # a leaning runestone before the side vault, the rune staff by the door
    x, y = -0.32, -1.33
    u.box('stoneD', 'body', (0.2, 0.15, 0.06), (x, y, 0.03), bevel=0.012, seg=1)
    u.box('stone', 'body', (0.15, 0.09, 0.32), (x - 0.01, y, 0.2), rot=(0.08, -0.1, 0), taper=(0.75, 0.8), bevel=0.02, seg=1)
    glyph(u, 0, (x - 0.01, y - 0.045, 0.2), 0.085, w=0.026, wall=True)
    sx, sy = 0.03, -1.38
    u.box('stoneD', 'marks', (0.13, 0.12, 0.06), (sx, sy, 0.03), bevel=0.012, seg=1)
    u.limb('woodD', 'marks', (sx, sy, 0.05), (sx, sy, 0.96), 0.03, 0.026, n=6)
    for z in (0.3, 0.62, 0.92): u.cyl('bronze', 'marks', 0.042, 0.042, 0.04, (sx, sy, z), n=7)
    for k in (-1, 1): u.spike('bronze', 'marks', (sx, sy, 0.93), (sx + k * 0.1, sy, 1.14), 0.032, n=5)
    u.box('obsid', 'marks', (0.09, 0.07, 0.13), (sx, sy, 1.05), rot=(0, 0.78, 0), bevel=0.012, seg=1)
    u.box('glow', 'marks', (0.04, 0.085, 0.04), (sx, sy, 1.05), rot=(0, 0.78, 0), bevel=0, seg=1)
    # the dark rock the vault is cut into
    for (rx, ry, s, m) in ((0.16, 0.36, 0.17, 'rockD'), (0.84, 0.32, 0.15, 'rock'), (0.85, -0.12, 0.13, 'rockD'), (0.17, -0.12, 0.12, 'rock'), (-0.12, -0.6, 0.13, 'rockD')):
        rock(u, (rx, ry, 0.05), (s, s * 1.3, s * 1.4), mat=m, seed=int(rx * 50 + ry * 9))
    for (mx, my, mz, r) in ((0.17, 0.36, 0.16, 0.06), (0.84, 0.3, 0.15, 0.05)): u.ball('moss', 'body', 1.0, (mx, my, mz), scale=(r, r * 1.4, r * 0.5), seg=7, rings=4)

def build(u):
    rings_out(u)
    T.floor(u, 'stoneD', z=0.03)
    strongroom(u); gallery(u); door(u); hook(u); yard(u)

def act_idle(u):
    for f in (0, 12, 24, 36, 48):
        ph = f / 48 * 2 * math.pi
        u.key(f, {'flag_R': R(0.06 * math.sin(ph), 0, 0.08 * math.sin(ph)), 'flag_L': R(-0.06 * math.sin(ph + 1), 0, -0.08 * math.sin(ph + 1)),
                  'runes': {'r': (0, 0, ph), 'l': (0, 0, 0.025 * math.sin(ph))}})

if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    u.shape = T
    build(u)
    u.finish([('idle', act_idle, True)], ortho=4.4)
