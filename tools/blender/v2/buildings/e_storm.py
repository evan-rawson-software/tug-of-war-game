# Stormbow Lodge (Elves, Storm, spawns Stormbow archers), on the shape .#../####: an arrow on a bow. The long front hall is the
# bow, seen from above: two leaf-roofed limbs that curve away from the grip and thin out to upturned tips of gold, a glowing
# string from tip to tip in front of them. Across its grip lies the arrow: a taller cross hall whose front gable is the nock,
# with the door, and whose far end runs out on the back tile into a round watch tower of living wood, where a giant recurve
# bow stands with a storm arrow aimed at the sky, lightning round its head. Quivers and a straw target by the wall.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R
from shape import Shape
from be_parts import PAINT as BASE, strip, crescent, lancet_plate, lancet_frame, leaf_dome, banner
from run_parts import mark, xf, pane, fix, blades
from curl_parts import Line, ease, curl_wall, curl_roof, curl_rail

ID = 'e_storm'
T = Shape(ID)
PAINT = dict(BASE); PAINT.update({'roofM': ('#3a7f7c', 'feather'), 'roofL': ('#55a09a', 'feather')})
AX = -0.5                                # the arrow's line
LINE = Line([(-1.88, -0.66), (-1.5, -0.48), (-1.0, -0.36), (AX, -0.32), (0.3, -0.37), (1.15, -0.49), (1.88, -0.66)])
SM = 0.37                                # where the arrow crosses (s along the bow)
HWP = [(0, 0.07), (0.2, 0.22), (SM, 0.27), (0.75, 0.23), (1, 0.07)]
ZE = [(0, 0.46), (0.14, 0.38), (SM, 0.4), (0.86, 0.38), (1, 0.46)]
RS = [(0, 0.12), (0.2, 0.28), (SM, 0.34), (0.75, 0.29), (1, 0.12)]
NAVE = Line([(AX, -0.86), (AX, -0.2), (AX, 0.62)])
TWY, TWR = 0.46, 0.34                    # the watch tower
BZ = 1.3                                 # the great bow
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)),
         'banL': ('body', (AX - 0.41, -0.88, 0.45)), 'banR': ('body', (AX + 0.4, -0.92, 0.45)), 'penL': ('body', (-1.86, -0.71, 0.9)), 'penR': ('body', (1.86, -0.71, 0.9)), 
         'bow': ('body', (AX, TWY, BZ)), 'gear': ('body', (1.2, -0.8, 0.2)),
         'string': ('body', (AX, -0.95, 0.47)), 'aim': ('body', (1.12, -0.8, 0.25))}    # bow, string, aim: lod.py keeps them


def quiver(u, x, y, z, lean=0.0, s=1.0):
    m = mark(u)
    u.cyl('leather', 'gear', 0.05, 0.065, 0.24, (0, 0, 0.12), n=7)
    u.cyl('gold', 'gear', 0.072, 0.072, 0.03, (0, 0, 0.22), n=7)
    for j, (dx, dy) in enumerate(((0.0, -0.03), (0.034, 0.016), (-0.034, 0.016))):
        u.limb('woodL', 'gear', (dx, dy, 0.2), (dx * 1.5, dy * 1.5, 0.36), 0.013, n=4)
        u.plate('team' if j == 0 else 'feath', 'gear', [(-0.032, 0), (0.032, 0), (0.032, 0.09), (0, 0.06), (-0.032, 0.09)], (dx * 1.5, dy * 1.5, 0.3), thick=0.016, bevel=0)
    xf(u, m, 0, (x, y, z), scale=s, tilt=(0, lean))


def build(u):
    T.floor(u, 'stoneD')
    # --- the bow: the long front hall ---
    curl_wall(u, 'stoneD', 'body', LINE, HWP, 0.0, 0.12, extra=0.035, n=16)
    curl_wall(u, 'wood', 'body', LINE, HWP, 0.1, [(s, z + 0.05) for s, z in ZE], n=18)
    ss = [0.05, 0.13, 0.21, 0.29, 0.45, 0.545, 0.64, 0.735, 0.83, 0.92]
    for s in ss:
        w = ease(HWP, s)
        for sd in (-1, 1): u.limb('bark', 'body', LINE.side(s, sd * (w + 0.03), 0.0), LINE.side(s, sd * (w + 0.055), ease(ZE, s) + 0.05), 0.036, 0.025, n=5)
    for s in (0.17, 0.25, 0.5, 0.595, 0.69, 0.78):          # storm-lit windows both sides
        for sd in (-1, 1):
            x, y, _ = LINE.side(s, sd * (ease(HWP, s) + 0.012)); f = LINE.facing(s, sd)
            pane(u, 'body', x, y, 0.26, w=0.1, h=0.2, facing=f, sill=None)
    kw = dict(over=0.07, tips=('roofM', 'roof', 'roofD'), eave=('roofL', 'roofM'), tiplen=0.18, qs=(0.2, 0.62), tipw=0.19)
    curl_roof(u, ('roof', 'roofM'), 'body', LINE, HWP, ZE, RS, n=5, s0=SM, s1=0.0, **kw)
    curl_roof(u, ('roof', 'roofM'), 'body', LINE, HWP, ZE, RS, n=7, s0=SM, s1=1.0, **kw)
    top = [(s, ease(ZE, s) + ease(RS, s) + 0.05) for s in (0, 0.1, 0.2, 0.3, SM, 0.5, 0.65, 0.8, 0.9, 1)]
    curl_rail(u, 'gold', 'body', LINE, top, [(0, 0.026), (SM, 0.05), (1, 0.026)], n=20, sides=5)
    # the bow's tips: gold horns that curl up and back, the glowing string between them, low in front of the hall
    ends = []
    for s, d in ((0.0, -1), (1.0, 1)):
        a = LINE.side(s, 0, ease(top, s)); b = (a[0] + d * 0.06, a[1] - 0.02, a[2] + 0.14); c = (a[0] - d * 0.02, a[1] - 0.05, a[2] + 0.28)
        u.limb('gold', 'body', a, b, 0.045, 0.035, n=6); u.limb('gold', 'body', b, c, 0.035, 0.012, n=6)
        ends.append((a[0], a[1] - 0.06, 0.5))
        u.plate('team', 'penL' if d < 0 else 'penR', [(0, 0), (-d * 0.4, -0.05), (-d * 0.3, -0.11), (-d * 0.4, -0.19), (0, -0.22)], (c[0], c[1] - 0.01, c[2] - 0.01), thick=0.024, bevel=0)
    nock = (AX, -0.95, 0.47)
    for e in ends:
        u.limb('glowW', 'string', e, nock, 0.019, n=4)
        u.ball('gold', 'string', 0.045, e, seg=5, rings=4)
    # --- the arrow: the cross hall, its gable to the front ---
    nw, nz, nr = [(0, 0.25), (1, 0.25)], [(0, 0.5), (1, 0.5)], [(0, 0.38), (1, 0.38)]
    curl_wall(u, 'stoneD', 'body', NAVE, nw, 0.0, 0.12, extra=0.035, n=2, s0=0.03, s1=0.9)
    curl_wall(u, 'wood', 'body', NAVE, nw, 0.1, 0.54, n=2, s0=0.04, s1=0.9)
    curl_roof(u, ('roofM', 'roof'), 'body', NAVE, nw, nz, nr, n=3, s0=0.62, s1=0.03, over=0.08, tips=('roofD', 'roofM', 'roofL'), eave=('roofL', 'roofM'), tiplen=0.17, qs=(0.16, 0.45, 0.76), tipw=0.15)
    curl_rail(u, 'gold', 'body', NAVE, [(0, 0.96), (0.2, 0.93), (1, 0.93)], 0.04, n=5, sides=5, s0=0.0, s1=0.8)
    fy = -0.81
    lancet_plate(u, 'woodL', 'body', 0.5, 0.36, 0.0, (AX, fy, 0.52), thick=0.05)
    lancet_frame(u, 'bark', 'body', 0.52, 0.37, 0.0, (AX, fy - 0.03, 0.52), width=0.05, thick=0.04)
    for sx in (-1, 1): u.limb('bark', 'body', (AX + sx * 0.26, fy - 0.01, 0.0), (AX + sx * 0.29, fy - 0.02, 0.56), 0.05, 0.036, n=6)
    lancet_plate(u, 'dark', 'body', 0.24, 0.13, 0.28, (AX, fy - 0.02, 0.07), thick=0.03)
    lancet_frame(u, 'silver', 'body', 0.28, 0.15, 0.28, (AX, fy - 0.035, 0.07), width=0.045, thick=0.035)
    for sx in (-1, 1): lancet_plate(u, 'wood', 'body', 0.1, 0.05, 0.24, (AX + sx * 0.055, fy - 0.035, 0.07), thick=0.02)
    # an arrowhead of silver and storm on the gable, team fletching flying from the nave's far eaves
    u.plate('silver', 'body', [(0, 0.2), (0.11, -0.02), (0.035, 0.02), (0, -0.05), (-0.035, 0.02), (-0.11, -0.02)], (AX, fy - 0.06, 0.62), thick=0.035, bevel=0)
    u.plate('glow', 'body', [(0, 0.13), (0.045, 0.03), (0, 0.0), (-0.045, 0.03)], (AX, fy - 0.075, 0.625), thick=0.03, bevel=0)
    for sx, b in ((-1, 'banL'), (1, 'banR')):
        e = ends[0 if sx < 0 else 1]; k = 0.3 if sx < 0 else 0.17          # hung from the string
        banner(u, b, tuple(nock[i] + (e[i] - nock[i]) * k - (0.0, 0.012, 0.02)[i] for i in range(3)), 0.2, 0.3, pole=False)
    # --- the watch tower on the back tile ---
    u.cyl('stoneD', 'body', 0.4, 0.38, 0.12, (AX, TWY, 0.06), n=14)
    u.lathe('woodL', 'body', [(TWR, 0.1), (0.31, 0.16), (0.285, 0.7), (0.33, 0.86), (0.36, 0.92)], (AX, TWY, 0.0), n=14)
    for i in range(8):
        a = 2 * math.pi * (i + 0.5) / 8
        u.limb('bark', 'body', (AX + math.cos(a) * 0.37, TWY + math.sin(a) * 0.37, 0.03), (AX + math.cos(a) * 0.3, TWY + math.sin(a) * 0.3, 0.6), 0.045, 0.032, n=5)
        u.limb('bark', 'body', (AX + math.cos(a) * 0.3, TWY + math.sin(a) * 0.3, 0.6), (AX + math.cos(a) * 0.38, TWY + math.sin(a) * 0.38, 0.98), 0.032, 0.022, n=5)
    for adeg in (0, 90, 180, 45, 135):
        a = math.radians(adeg); pane(u, 'body', AX + math.cos(a) * 0.305, TWY + math.sin(a) * 0.305, 0.48, w=0.12, h=0.28, facing=a + math.pi / 2, sill=None, thick=0.05)
    leaf_dome(u, 'roof', 'body', 0.37, 0.3, (AX, TWY, 0.93), n=14)
    for ring, (rr, z, ln, col, cnt, dz) in enumerate(((0.36, 0.98, 0.2, 'roofL', 12, -0.3), (0.26, 1.08, 0.22, 'roofM', 9, -0.5))):
        blades(u, col, 'body', [((AX + math.cos(a) * rr, TWY + math.sin(a) * rr, z + 0.02), (math.cos(a), math.sin(a), dz), (0, 0, 1), ln, 0.16) for a in (2 * math.pi * (k + 0.5 * ring) / cnt for k in range(cnt))])
    # --- the great bow standing on it: belly to the sky, the storm arrow nocked ---
    by = TWY - 0.05
    u.lathe('silver', 'bow', [(0.1, 0.0), (0.06, 0.05), (0.05, 0.12), (0.08, 0.16), (0.0, 0.17)], (AX, by, 1.18), n=8)
    pts = [(-0.62, 0.17), (-0.6, 0.07)] + [(0.55 * t, 0.32 * (1 - t * t) + 0.02) for t in (i / 7 - 1 for i in range(1, 14))] + [(0.6, 0.07), (0.62, 0.17)]
    ws = [0.04, 0.055] + [0.06 + 0.04 * (1 - abs(i / 7 - 1)) for i in range(1, 14)] + [0.055, 0.04]
    strip(u, 'barkD', 'bow', pts, ws, (AX, by, BZ), thick=0.075)
    for sx in (-1, 1):
        u.ball('gold', 'bow', 0.045, (AX + sx * 0.62, by, BZ + 0.18), seg=6, rings=4)
        u.feather('gold', 'bow', 0.2, 0.09, (AX + sx * 0.3, by - 0.045, BZ + 0.25), (sx * 0.9, 0, -0.35), up=(0, -1, 0))
        u.limb('glowW', 'bow', (AX + sx * 0.6, by, BZ + 0.1), (AX, by, BZ - 0.06), 0.014, n=4)
        u.plate('team', 'bow', [(0, 0), (sx * 0.1, -0.04), (sx * 0.1, 0.12), (0, 0.16)], (AX, by - 0.02, BZ - 0.08), thick=0.024, bevel=0)
    u.box('leather', 'bow', (0.13, 0.1, 0.12), (AX, by, BZ + 0.34), bevel=0.015, seg=1)
    u.limb('woodL', 'bow', (AX, by - 0.02, BZ - 0.1), (AX, by - 0.02, BZ + 0.58), 0.026, n=6)
    u.plate('silver', 'bow', [(0, 0.24), (0.085, 0.0), (0.025, 0.035), (0, 0.0), (-0.025, 0.035), (-0.085, 0.0)], (AX, by - 0.02, BZ + 0.54), thick=0.045, bevel=0)
    for sx in (-1, 1):
        z = [(0, 0), (sx * 0.09, 0.07), (sx * 0.03, 0.11), (sx * 0.13, 0.2), (sx * 0.07, 0.23), (sx * 0.17, 0.34)]
        strip(u, 'glow', 'bow', z, 0.036, (AX + sx * 0.07, by - 0.04, BZ + 0.42), thick=0.03)
    # --- quivers against the wall, the straw target at the right ---
    for x, lean in ((0.12, 0.08), (0.36, -0.06)): quiver(u, x, -0.76, 0.03, lean)
    tx, ty, tz = 1.12, -0.8, 0.25
    m = mark(u)
    for sx in (-1, 1): u.limb('bark', 'body', (sx * 0.14, 0.02, -tz + 0.03), (sx * 0.05, 0.05, 0.16), 0.024, n=5)
    u.cyl('straw', 'aim', 0.18, 0.18, 0.08, (0, 0, 0), rot=(math.pi / 2, 0, 0), n=11)
    u.cyl('team', 'aim', 0.14, 0.14, 0.09, (0, -0.002, 0), rot=(math.pi / 2, 0, 0), n=11)
    u.cyl('straw', 'aim', 0.095, 0.095, 0.1, (0, -0.004, 0), rot=(math.pi / 2, 0, 0), n=9)
    u.cyl('glow', 'aim', 0.05, 0.05, 0.11, (0, -0.006, 0), rot=(math.pi / 2, 0, 0), n=8)
    xf(u, m, 0.1, (tx, ty, tz), tilt=(-0.35, 0))
    for (dx, dz) in ((0.02, 0.02), (-0.09, -0.04)):
        a, b = (tx + dx, ty - 0.04, tz + dz), (tx + dx * 1.6 - 0.04, ty - 0.06, tz + dz + 0.24)
        u.limb('woodL', 'gear', a, b, 0.013, n=4); u.feather('feath', 'gear', 0.09, 0.06, (b[0], b[1], b[2] - 0.07), (0, 0, 1), up=(0, -1, 0))


def act_idle(u):
    for f, a in ((0, 0.0), (12, 1.0), (24, 0.0), (36, -1.0), (48, 0.0)):
        u.key(f, {'banL': R(0.1 * a, 0, 0.05 * a), 'banR': R(-0.08 * a, 0, -0.06 * a), 'penL': R(0, 0, 0.15 * a), 'penR': R(0, 0, -0.12 * a)})


if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    u.shape = T
    build(u)
    u.finish([('idle', act_idle, True)], ortho=5.6)
