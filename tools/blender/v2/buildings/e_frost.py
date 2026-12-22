# Frostwing Aerie (Elves, Frost, spawns Frostwings: elf riders on great frost hawks), on the stair #../##./.##: the aerie is a
# bird with beating wings. Two long roost halls sweep away from the corner, one to the back and one to the right, their
# leaf roofs laid in overlapping feathers that taper to an upturned tip; where they meet, a living-wood spire bound in silver
# grows out of a round lodge and carries a giant nest hung with icicles, and on it a great white-and-blue frost hawk spreads
# its wings over the stair. A saddle rack with a team blanket, team banners, frost crystals and dropped feathers.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R
from shape import Shape
from be_parts import PAINT, strip, crescent, lancet_pts, lancet_plate, lancet_frame, leaf_dome, vine, roots, leaf_cluster, banner
from run_parts import fix, mark, xf, pane, blades

ID = 'e_frost'
T = Shape(ID)
PAINT = dict(PAINT)
PAINT['roofM'] = ('#3a7f7c', 'feather')
ZN, S = 1.08, 1.5                    # the nest's height, the hawk's size
A45 = -math.pi / 4                   # the hawk looks to the front left, its wings lie along the stair
HL = 1.6                             # a hall's length
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)),
         'head': ('body', (0, 0, ZN + 0.42)), 'wingL': ('body', (0.08, -0.08, ZN + 0.32)), 'wingR': ('body', (-0.08, 0.08, ZN + 0.32)),
         'banA': ('body', (-1.0, -0.36, 0.66)), 'banB': ('body', (0.98, -1.24, 0.58))}


def crystal(u, base, h, r, lean=(0, 0)):
    """An ice shard with a glowing core."""
    x, y, z = base; mid = (x + lean[0] * 0.6, y + lean[1] * 0.6, z + h * 0.6)
    u.limb('ice', 'body', base, mid, r, r * 0.8, n=5, smooth=False)
    u.spike('ice', 'body', mid, (x + lean[0], y + lean[1], z + h), r * 0.8, n=5)
    u.limb('glow', 'body', (x, y - r * 0.55, z), (mid[0], mid[1] - r * 0.5, mid[2]), r * 0.5, r * 0.35, n=4, smooth=False)


def feather_shell(u, mat, y0, y1, w0, w1, z0, z1, r0, r1, st=4, thick=0.035):
    """One great feather of a hall's roof: a pointed-arch shell from y0 to y1 that flares and lifts toward its far end."""
    vs, fs = [], []
    for j in range(st):
        s = j / (st - 1); w = w0 + (w1 - w0) * s + 0.03 * s * s; r = r0 + (r1 - r0) * s; z = z0 + (z1 - z0) * s + 0.035 * s ** 3
        y = y0 + (y1 - y0) * s
        sec = [(-0.5 * w - 0.045, 0.03)] + [(x * w, zz / 0.5 * r) for x, zz in lancet_pts(1.0, 0.5, 0, 4)] + [(0.5 * w + 0.045, 0.03)]
        m = len(sec)
        for x, zz in sec: vs.append((x, y + (0.1 * s * (zz / r) if r else 0), z + zz))   # the middle runs on: a pointed end
    for j in range(st - 1):
        for i in range(m - 1): a = j * m + i; fs.append((a, a + 1, a + m + 1, a + m))
    return fix(u.poly(mat, 'body', vs, fs, solid=thick))


def hall(u, side_door):
    """A roost hall along local +Y from its root (y = 0) to its tip (y = HL); local +X is the side with the windows."""
    W0, W1, H = 0.27, 0.2, 0.42
    def hw(y): return W0 + (W1 - W0) * y / HL
    # stone foot, walls of living wood, posts that lean out
    for m, a, z0, z1 in (('stoneD', 0.03, 0.0, 0.09), ('woodL', 0.0, 0.08, H + 0.02)):
        fix(u.poly(m, 'body', [(sx * (hw(y) + a), y, z) for z in (z0, z1) for sx, y in ((-1, 0), (1, 0), (1, HL - 0.08), (-1, HL - 0.08))],
                   [[0, 1, 2, 3], [4, 5, 6, 7]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)]))
    for k in range(4):
        y = 0.02 + k * (HL - 0.12) / 3
        for sx in (-1, 1): u.limb('bark', 'body', (sx * (hw(y) + 0.03), y, 0.0), (sx * (hw(y) + 0.06), y, H + 0.02), 0.036, 0.026, n=5)
    # the roof: overlapping feathers from the tip back to the root, each lying over the next
    n = 5
    for k in reversed(range(n)):
        y0, y1 = k * HL / n - (0.05 if k == 0 else 0.0), (k + 1) * HL / n + 0.09
        zt = H + 0.045 * (n - k) / n; f = 1 - 0.32 * k / n
        feather_shell(u, ('roof', 'roofM')[k % 2], y0, y1, 2 * hw(y0) * 0.98, 2 * hw(min(HL, y1)) * 1.06, zt, zt - 0.012, 0.36 * f, 0.36 * f - 0.03)
        # its far edge breaks into pointed feathers that lie over the next, frosted ones along the eaves
        w, r = 2 * hw(min(HL, y1)) * 1.06, 0.36 * f - 0.03; row, eave = [], []
        for sx in (-1, 1):
            for q in (0.2, 0.52, 0.84):
                a = math.radians(60 * q); z = math.sin(a) / 0.866 * r
                x = sx * (math.cos(a) - 0.5) * w; nx, nz = sx * math.cos(a) * r / 0.866, math.sin(a) * w
                L = math.hypot(nx, nz); row.append(((x + nx / L * 0.035, y1 + 0.1 * z / r - 0.1, zt + 0.03 + z + nz / L * 0.035), (0, 1, -0.06), (nx, 0, nz), 0.27 if k < n - 1 else 0.19, 0.19 * (1 - 0.25 * k / n)))
            eave.append(((sx * (hw(y1) - 0.02), y1 - 0.2, zt + 0.045), (sx * 0.5, 1, -0.1), (0, 0, 1), 0.31 if k < n - 1 else 0.24, 0.18))
        blades(u, ('roofM', 'feathB', 'roofM', 'feathB', 'feath')[k], 'body', row); blades(u, 'feath' if k % 2 else 'feathB', 'body', eave)
    u.feather('feath', 'body', 0.3, 0.17, (0, HL - 0.12, H + 0.22), (0, 1, 0.35), up=(0, 0, 1))      # the upturned tip
    # a silver spine with ice standing on it
    pts = [(0, -0.07, H + 0.47), (0, 0.4, H + 0.44), (0, 0.95, H + 0.37), (0, HL - 0.05, H + 0.31)]
    for a, b in zip(pts, pts[1:]): u.limb('feath', 'body', a, b, 0.036, 0.032, n=5)
    for y, h in ((0.24, 0.17), (0.72, 0.14), (1.2, 0.11)): u.spike('ice', 'body', (0, y, H + 0.42 - y * 0.08), (0, y + 0.07, H + 0.42 - y * 0.08 + h), 0.036, n=5)
    # icicles along the eaves
    for sx in (-1, 1):
        for k in range(6):
            y = 0.1 + k * 0.25; x = sx * (hw(y) + 0.07)
            u.spike('ice', 'body', (x, y, H + 0.06), (x, y, H - 0.05 - 0.06 * ((k * 5) % 3) / 2), 0.024, n=4)
    # windows and the root gable
    for y in ((0.5, 0.98, 1.3) if not side_door else (0.3, 1.02, 1.34)): pane(u, 'body', hw(y), y, 0.27, w=0.1, h=0.2, facing=math.pi / 2, sill='silver')
    for y in (0.75,): pane(u, 'body', -hw(y), y, 0.27, w=0.1, h=0.2, facing=-math.pi / 2, sill='silver')
    u.plate('woodL', 'body', [(-W0, 0)] + [(x * 2 * W0, z / 0.5 * 0.34) for x, z in lancet_pts(1.0, 0.5, 0, 5)][1:-1] + [(W0, 0)], (0, 0.02, H), thick=0.04, bevel=0)
    crescent(u, 'silver', 'body', 0.08, (0, -0.02, H + 0.14), open_ang=math.pi / 2, thick=0.03, n=9)


def hawk(u):
    x, y, z = 0, 0, ZN
    def P(dx, dy, dz): return (x + dx * S, y + dy * S, z + dz * S)
    u.ball('feath', 'body', 0.105 * S, P(0, 0.02, 0.16), scale=(0.9, 1.0, 1.35), rot=(0.55, 0, 0), seg=10, rings=7)
    u.ball('feathB', 'body', 0.07 * S, P(0, -0.045, 0.13), scale=(0.95, 0.8, 1.2), rot=(0.4, 0, 0), seg=8, rings=6)
    u.ball('feath', 'head', 0.072 * S, P(0, -0.07, 0.3), scale=(0.9, 1.1, 0.95), seg=10, rings=7)
    u.spike('gold', 'head', P(0, -0.12, 0.31), P(0, -0.19, 0.27), 0.034 * S * 0.8, n=6)
    u.spike('gold', 'head', P(0, -0.18, 0.28), P(0, -0.17, 0.225), 0.016 * S, n=5)
    for sx in (-1, 1):
        u.ball('glow', 'head', 0.016 * S, P(sx * 0.047, -0.115, 0.32), seg=6, rings=4)
        u.feather('feathB', 'head', 0.16 * S, 0.05 * S, P(sx * 0.02, -0.03, 0.34), (sx * 0.3, 1, 0.25), up=(0, 0, 1))
    # wings spread wide, their tips fingered, tilted so the camera sees their backs
    for sx, b in ((1, 'wingL'), (-1, 'wingR')):
        out = [(0, 0.02), (0.1, 0.13), (0.26, 0.22), (0.44, 0.25), (0.62, 0.2), (0.55, 0.14), (0.58, 0.09), (0.47, 0.09), (0.48, 0.03), (0.38, 0.03),
               (0.37, -0.03), (0.28, -0.01), (0.25, -0.07), (0.17, -0.05), (0.13, -0.1), (0.04, -0.09)]
        turn = (1.12, sx * -0.24, sx * 0.05)
        u.plate('feath', b, [(sx * a * S, c * S) for a, c in out], P(sx * 0.06, 0.02, 0.2), rot=turn, thick=0.04, bevel=0)
        cov = [(0, 0.03), (0.1, 0.12), (0.26, 0.205), (0.42, 0.235), (0.4, 0.16), (0.31, 0.14), (0.26, 0.06), (0.16, 0.05), (0.05, -0.02)]
        for dy in (0.026,): u.plate('feathB', b, [(sx * a * S, c * S) for a, c in cov], P(sx * 0.06, 0.02 + dy * 0.4, 0.2 + dy * 0.9), rot=turn, thick=0.04, bevel=0)
        for k in range(3): u.spike('gold', 'body', P(sx * 0.05 + k * 0.014 * sx, -0.06, 0.04), P(sx * 0.055 + k * 0.024 * sx, -0.12, 0.0), 0.016, n=4)
    for a in (-0.35, 0, 0.35): u.feather('feath' if a else 'feathB', 'body', 0.26 * S, 0.1 * S, P(0, 0.09, 0.09), (math.sin(a), 1, -0.3), up=(0, 0, 1))


def build(u):
    T.floor(u, 'stoneD')
    # --- the two wings of the aerie ---
    m = mark(u); hall(u, False); xf(u, m, 0, (-1.0, -0.28, 0))
    m = mark(u); hall(u, True); xf(u, m, -math.pi / 2, (-0.28, -0.93, 0))
    # --- the round lodge where they meet, and the spire growing out of it ---
    u.cyl('stoneD', 'body', 0.4, 0.38, 0.1, (0, 0, 0.05), n=14)
    u.lathe('woodL', 'body', [(0.36, 0.08), (0.34, 0.14), (0.33, 0.5), (0.36, 0.56)], (0, 0, 0), n=14)
    leaf_dome(u, 'roofD', 'body', 0.4, 0.34, (0, 0, 0.54), n=14)
    blades(u, 'feath', 'body', [((math.cos(a) * 0.37, math.sin(a) * 0.37, 0.61), (math.cos(a), math.sin(a), -0.4), (0, 0, 1), 0.2, 0.14) for a in (k * math.pi / 5 + 0.2 for k in range(10))])
    for a in (0.35, 1.2): pane(u, 'body', math.cos(a) * 0.335, math.sin(a) * 0.335, 0.33, w=0.1, h=0.22, facing=a + math.pi / 2, sill='silver')
    sp = [(0, 0, 0.6), (0.05, 0.0, 0.76), (-0.03, 0.02, 0.92), (0, 0, ZN - 0.02)]
    for a, b, r in zip(sp, sp[1:], (0.17, 0.14, 0.12)): u.limb('bark', 'body', a, b, r, r * 0.86, n=9)
    for i in range(6):           # roots gripping the lodge's roof
        a = i * math.pi / 3 + 0.3
        u.limb('bark', 'body', (math.cos(a) * 0.1, math.sin(a) * 0.1, 0.84), (math.cos(a) * 0.3, math.sin(a) * 0.3, 0.69), 0.06, 0.035, n=5)
        u.limb('bark', 'body', (math.cos(a) * 0.3, math.sin(a) * 0.3, 0.69), (math.cos(a) * 0.4, math.sin(a) * 0.4, 0.52), 0.035, 0.014, n=5)
    for z, rr in ((0.86, 0.13), (0.98, 0.115)): fix(u.torus('silver', 'body', rr, 0.02, (0, 0.01, z), rot=(0.12, 0.1, 0), seg=12, rseg=4))
    # --- the nest, its icicles, the hawk over its eggs ---
    u.lathe('barkD', 'body', [(0.06, -0.14), (0.2, -0.1), (0.31, -0.01), (0.34, 0.05), (0.27, 0.06), (0.0, 0.02)], (0, 0, ZN), n=14)
    fix(u.torus('bark', 'body', 0.29, 0.065, (0, 0, ZN + 0.04), seg=16, rseg=5))
    for i in range(9):
        a = 2 * math.pi * i / 9 + 0.2; c, s = math.cos(a), math.sin(a); k = 0.04 * (1 if i % 2 else -1)
        u.limb('woodL', 'body', (c * 0.29 + s * 0.17, s * 0.29 - c * 0.17, ZN + 0.05 - k), (c * 0.35 - s * 0.17, s * 0.35 + c * 0.17, ZN + 0.05 + k), 0.018, n=4)
    for i in range(9):
        a = 2 * math.pi * i / 9; L = 0.13 + 0.09 * ((i * 5) % 3) / 2; r0 = 0.27 - 0.04 * (i % 2)
        u.spike('ice', 'body', (math.cos(a) * r0, math.sin(a) * r0, ZN - 0.03), (math.cos(a) * r0, math.sin(a) * r0, ZN - 0.05 - L), 0.03, n=5)
    for (dx, dy) in ((-0.19, 0.03), (-0.02, -0.21)): u.ball('ice', 'body', 0.065, (dx, dy, ZN + 0.09), scale=(1, 1, 1.3), seg=8, rings=6)
    m = mark(u); hawk(u); xf(u, m, A45)
    # --- the riders' doors: one in each hall ---
    for (x, y, f) in ((-1.0, -0.28, 0.0), (0.42, -1.175, 0.0)):
        lancet_plate(u, 'dark', 'body', 0.2, 0.1, 0.2, (x, y - 0.012, 0.04), rot=(0, 0, f), thick=0.04)
        lancet_frame(u, 'silver', 'body', 0.23, 0.12, 0.2, (x, y - 0.03, 0.04), rot=(0, 0, f), width=0.04, thick=0.04)
        u.box('stone', 'body', (0.26, 0.08, 0.04), (x, y - 0.07, 0.04), bevel=0.01, seg=1)
    # --- team banners ---
    for s in (-1, 1): banner(u, 'banA', (-1.0 + s * 0.2, -0.345, 0.5), 0.13, 0.32)
    banner(u, 'banB', (0.98, -1.22, 0.52), 0.24, 0.36)
    # --- the saddle rack with the team saddle blanket ---
    rx, ry = 0.72, -1.31
    m = mark(u)
    for sx in (-1, 1):
        for sy in (-1, 1): u.limb('bark', 'body', (sx * 0.13, sy * 0.07, 0.0), (sx * 0.12, 0, 0.26), 0.02, n=5)
    u.limb('wood', 'body', (-0.16, 0, 0.27), (0.16, 0, 0.27), 0.026, n=6)
    u.box('leather', 'body', (0.18, 0.12, 0.06), (0, 0, 0.315), taper=(0.8, 0.8), bevel=0.012, seg=1)
    u.box('leather', 'body', (0.04, 0.12, 0.09), (0.08, 0, 0.355), bevel=0)
    for sy in (-1, 1): u.plate('team', 'body', [(-0.12, 0), (0.12, 0), (0.12, -0.13), (0.0, -0.18), (-0.12, -0.13)], (0, sy * 0.055, 0.31), rot=(sy * 0.12, 0, 0), thick=0.02, bevel=0)
    crescent(u, 'silver', 'body', 0.04, (0, -0.077, 0.23), open_ang=math.pi / 2, thick=0.012, n=8)
    xf(u, m, 0, (rx, ry, 0))
    # --- frost crystals, dropped feathers, drifts ---
    for (x, y, h, r, l) in ((1.3, -1.3, 0.34, 0.055, (0.04, -0.02)), (1.19, -1.33, 0.2, 0.04, (-0.06, -0.02)), (1.34, -1.18, 0.2, 0.04, (0.02, 0.05)),
                            (-1.3, -0.3, 0.26, 0.045, (-0.03, 0.0)), (-0.68, -0.33, 0.18, 0.035, (0.04, -0.02)), (-0.66, 1.3, 0.24, 0.045, (0.02, 0.02)), (0.33, 0.32, 0.26, 0.045, (0.03, 0.03))):
        crystal(u, (x, y, 0.02), h, r, l)
    for (x, y, a) in ((0.16, -1.33, 0.4), (0.0, -1.35, 0.15), (-1.28, 0.3, 1.3)): u.feather('feath', 'body', 0.17, 0.07, (x, y, 0.045), (math.cos(a), math.sin(a), 0.05), up=(0, 0, 1))


def act_idle(u):
    for f, a in ((0, 0.0), (12, 1.0), (24, 0.0), (36, -1.0), (48, 0.0)):
        w = 0.12 * a
        u.key(f, {'head': R(0.05 * a, 0, 0.25 * a), 'wingL': R(w * 0.7, w * 0.7, 0), 'wingR': R(-w * 0.7, -w * 0.7, 0),
                  'banA': R(0.08 * a, 0, 0), 'banB': R(-0.08 * a, 0, 0.03 * a)})


if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    u.shape = T
    build(u)
    print('TRIS', u.tris())
    u.finish([('idle', act_idle, True)], ortho=4.5)
