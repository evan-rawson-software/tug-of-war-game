# Headhunter Camp (Orcs, Shadow, spawner of Headhunters; 1x2). A lookout on four tall splayed stilts at the back,
# under a hide tipi roof on crossed bone poles with a glowing shadow crescent and a skull over the front, a ladder up,
# shrunken heads hanging from the deck; in the yard a straw target pinned with arrows and a skull, a rack of bone
# longbows and quivers, a skull totem with feathers and glowing eye sockets, and a smoky shadow-fire.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R, Lo, Sc, merge
import bo_parts as bp
import bmesh
from mathutils import Vector as Vector3

ID = 'o_shadow'
W, D = 0.82, 1.72
TX, TY = 0.02, 0.4             # lookout centre
PZ = 0.78                      # deck height
FX, FY = 0.02, -0.24           # fire
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)), 'flag': ('body', (0.32, 0.07, 1.4)),
         'fire': ('body', (FX, FY, 0.04)), 'feath': ('body', (0.27, -0.2, 0.7))}


def fix(o):
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data); bm.free(); o.data.update()
    return o


def arrow(u, base, d, L=0.2, bone='body'):
    """An arrow stuck in something: shaft from base backwards along d, black fletching at the end."""
    b = Vector3(base); dv = Vector3(d).normalized()
    e = b + dv * L
    u.limb('woodD', bone, tuple(b), tuple(e), 0.009, n=5)
    for a in (0, math.pi / 2):
        side = Vector3((math.cos(a), 0, math.sin(a))) if abs(dv.y) > 0.5 else Vector3((0, math.cos(a), math.sin(a)))
        p0 = e - dv * 0.06
        u.poly('black', bone, [tuple(p0 + side * 0.012), tuple(e + side * 0.03), tuple(e - side * 0.03), tuple(p0 - side * 0.012)], solid=0.01)


def longbow(u, base, top, bulge, bone='body'):
    pts = bp.arc_pts(base, top, bulge, 6)
    bp.sweep(u, 'bone', bone, pts, [0.016, 0.02, 0.022, 0.024, 0.022, 0.02, 0.016], 6)
    u.limb('rope', bone, base, top, 0.006, n=4)
    m = Vector3(pts[3])
    u.limb('hideD', bone, tuple(m + Vector3((0, 0, -0.04))), tuple(m + Vector3((0, 0, 0.04))), 0.028, n=6)
    for p in (base, top):
        u.spike('bone', bone, p, tuple(Vector3(p) + (Vector3(p) - m).normalized() * 0.05), 0.014, 5)


def quiver(u, loc, tilt=0.0, bone='body'):
    x, y, z = loc
    u.limb('hide', bone, (x, y, z), (x + tilt, y, z + 0.2), 0.04, 0.045, n=8)
    u.limb('paint', bone, (x + tilt * 0.3, y, z + 0.055), (x + tilt * 0.37, y, z + 0.075), 0.047, n=8)
    u.ball('fur', bone, 1.0, (x + tilt, y, z + 0.2), scale=(0.05, 0.05, 0.02), seg=8, rings=4)
    for i, (dx, dy) in enumerate(((-0.018, 0.0), (0.016, 0.01), (0.0, -0.02))):
        t = (x + tilt + dx, y + dy, z + 0.2)
        u.limb('woodD', bone, t, (t[0] + tilt * 0.3, t[1], t[2] + 0.07), 0.008, n=4)
        u.cyl('black', bone, 0.018, 0.006, 0.05, (t[0] + tilt * 0.35, t[1], t[2] + 0.09), n=4, smooth=False)


def shrunk(u, loc, bone='body'):
    x, y, z = loc
    u.limb('rope', bone, (x, y, z), (x, y, z - 0.08), 0.006, n=4)
    u.ball('orc', bone, 0.032, (x, y, z - 0.11), scale=(1, 0.9, 1.15), seg=8, rings=5)
    u.ball('black', bone, 1.0, (x, y, z - 0.07), scale=(0.035, 0.03, 0.02), seg=6, rings=3)   # hair knot
    for sx in (-1, 1): u.ball('glow', bone, 0.007, (x + sx * 0.012, y - 0.028, z - 0.105), seg=4, rings=3)


def build(u):
    # trampled ground
    u.ball('dirt', 'body', 1.0, (0.0, 0.0, -0.02), scale=(0.4, 0.82, 0.045), seg=14, rings=6)
    u.ball('dirtD', 'body', 1.0, (FX, FY, -0.005), scale=(0.15, 0.13, 0.02), seg=10, rings=4)
    # ---- the lookout: four splayed stilts, braces, a deck
    stilts = [(sx, sy) for sx in (-1, 1) for sy in (-1, 1)]
    hx, hy = 0.24, 0.24
    for sx, sy in stilts:
        b = (TX + sx * (hx + 0.06), TY + sy * (hy + 0.05), 0.0)
        t = (TX + sx * hx, TY + sy * hy, PZ + 0.02)
        u.limb('bark', 'body', b, t, 0.034, 0.028, n=7)
        u.limb('rope', 'body', (t[0], t[1], PZ - 0.1), (t[0], t[1], PZ - 0.04), 0.036, n=7)
        bp.rock(u, (b[0], b[1], 0.02), 0.05, seed=sx * 3 + sy, mat='rockD')
    for sx in (-1, 1):   # X braces on the sides
        x0 = TX + sx * (hx + 0.04)
        u.limb('woodD', 'body', (x0, TY - hy - 0.03, 0.1), (x0, TY + hy + 0.03, PZ - 0.12), 0.018, n=5)
        u.limb('woodD', 'body', (x0, TY + hy + 0.03, 0.1), (x0, TY - hy - 0.03, PZ - 0.12), 0.018, n=5)
    u.limb('woodD', 'body', (TX - hx - 0.04, TY + hy + 0.04, 0.3), (TX + hx + 0.04, TY + hy + 0.04, 0.3), 0.018, n=5)
    for i in range(6):   # deck planks
        y = TY - 0.3 + i * 0.12
        u.box('wood', 'body', (0.66, 0.11, 0.045), (TX, y, PZ), rot=(0, (i % 2 - 0.5) * 0.04, 0), bevel=0.012)
    for sy in (-1, 1):
        u.limb('woodD', 'body', (TX - 0.36, TY + sy * 0.3, PZ - 0.035), (TX + 0.36, TY + sy * 0.3, PZ - 0.035), 0.022, n=6)
    # palisade railing on the sides and back, a gap at the front-left for the ladder
    zd = PZ + 0.02
    bp.palisade(u, (TX - 0.3, TY + 0.31), (TX + 0.3, TY + 0.31), 6, 0.2, r=0.024, seed=2, z=zd)
    for sx in (-1, 1):
        bp.palisade(u, (TX + sx * 0.31, TY - 0.28), (TX + sx * 0.31, TY + 0.24), 5, 0.2, r=0.024, seed=5 + sx, z=zd)
    bp.palisade(u, (TX - 0.02, TY - 0.31), (TX + 0.28, TY - 0.31), 4, 0.17, r=0.024, seed=9, z=zd)
    u.limb('woodD', 'body', (TX - 0.04, TY - 0.32, PZ + 0.13), (TX + 0.32, TY - 0.32, PZ + 0.13), 0.016, n=5)
    # ladder up the front-left
    lx = TX - 0.17
    for sx in (-1, 1):
        u.limb('woodD', 'body', (lx + sx * 0.07, TY - 0.58, 0.0), (lx + sx * 0.07, TY - 0.3, PZ + 0.1), 0.017, n=5)
    for i in range(6):
        f = (i + 0.6) / 6.6
        u.limb('wood', 'body', (lx - 0.075, TY - 0.58 + 0.28 * f, PZ * f + 0.03), (lx + 0.075, TY - 0.58 + 0.28 * f, PZ * f + 0.03), 0.012, n=4)
    # posts and the hide tipi roof
    ez, pk = PZ + 0.26, PZ + 0.68
    for sx, sy in stilts:
        u.limb('bark', 'body', (TX + sx * 0.26, TY + sy * 0.26, PZ), (TX + sx * 0.28, TY + sy * 0.28, ez), 0.022, n=5)
    peak = (TX, TY, pk)
    rx, ry = 0.38, 0.38
    ring = []
    for i in range(12):   # ragged eave with points
        a = math.pi * 2 * i / 12 + math.pi / 4
        rr = 1.0 if i % 3 == 0 else 0.86
        cx, cy = math.cos(a), math.sin(a)
        m = max(abs(cx), abs(cy))
        ring.append((TX + cx / m * rx * rr, TY + cy / m * ry * rr, ez - (0.04 if i % 3 == 0 else 0.0)))
    vs = ring + [peak]
    fs = [(i, (i + 1) % 12, 12) for i in range(12)]
    fix(u.poly('hide', 'body', vs, fs, solid=0.025))
    # stitched dark hide patches
    for a, z in ((0.3, 0.12), (2.0, 0.2), (4.0, 0.1)):
        f = 0.55 - z
        u.ball('hideD', 'body', 1.0, (TX + math.cos(a) * rx * f * 1.2, TY + math.sin(a) * ry * f * 1.2, ez + z + 0.06), scale=(0.07, 0.07, 0.02),
               rot=(math.sin(a) * 0.7, -math.cos(a) * 0.7, 0), seg=6, rings=3)
    # crossed bone poles poking out of the peak
    for sx, sy in stilts:
        b = (TX + sx * 0.4, TY + sy * 0.4, ez - 0.07)
        t = (TX - sx * 0.08, TY - sy * 0.08, pk + 0.16)
        bp.sweep(u, 'bone', 'body', [b, t], [0.022, 0.012], 5)
    u.torus('rope', 'body', 0.045, 0.014, (TX, TY, pk - 0.03), seg=10, rseg=4)
    # front of the roof: a shadow crescent and a big skull
    fy = TY - 0.25
    pts = []
    for j in range(13):
        a = math.pi * 0.15 + math.pi * 1.3 * j / 12
        pts.append((math.cos(a) * 0.1, math.sin(a) * 0.1))
    for j in range(12, -1, -1):
        a = math.pi * 0.15 + math.pi * 1.3 * j / 12
        pts.append((math.cos(a) * 0.07 + 0.03, math.sin(a) * 0.075))
    u.plate('glow', 'body', pts, (TX - 0.01, fy - 0.035, ez + 0.2), rot=(-0.62, 0, -0.4), thick=0.02)
    bp.skull(u, (TX, TY - 0.36, ez + 0.03), 0.9, (0, -1, 0), eyes='glow')
    # shrunken heads hanging from the deck
    for x in (TX + 0.08, TX + 0.2, TX + 0.32):
        shrunk(u, (x, TY - 0.33, PZ - 0.03))
    # war banner from the front-right of the deck
    bp.banner(u, (0.32, 0.07, PZ + 0.02), 0.7, 0.2, 0.28)
    # ---- the yard
    # straw target, front right, an arrow-skull at the bull
    tx, ty, tz = 0.22, -0.6, 0.27
    for sx in (-1, 1):
        u.limb('woodD', 'body', (tx + sx * 0.1, ty + 0.06, 0.0), (tx + sx * 0.03, ty + 0.02, tz + 0.12), 0.016, n=5)
    u.limb('woodD', 'body', (tx, ty + 0.16, 0.0), (tx, ty + 0.03, tz + 0.1), 0.016, n=5)
    u.cyl('rope', 'body', 0.16, 0.16, 0.06, (tx, ty, tz), rot=(math.pi / 2 - 0.15, 0, 0), n=12)
    for r, m, dy in ((0.125, 'paint', 0.035), (0.09, 'rope', 0.04), (0.05, 'paint', 0.045)):
        u.cyl(m, 'body', r, r, 0.01, (tx, ty - dy, tz - 0.005), rot=(math.pi / 2 - 0.15, 0, 0), n=12)
    bp.skull(u, (tx, ty - 0.07, tz + 0.01), 0.55, (0, -1, 0), tusks=False)
    for (dx, dz, ax, az) in ((-0.08, 0.06, -0.2, 0.1), (0.07, -0.07, 0.25, -0.05), (0.03, 0.1, 0.1, 0.25), (-0.1, -0.05, -0.1, -0.2)):
        arrow(u, (tx + dx, ty - 0.03, tz + dz), (ax, -1, az), 0.16)
    # bow rack, left: an A-frame with two bone longbows and quivers
    rx0, ry0 = -0.24, -0.16
    for sy in (-1, 1):
        u.limb('woodD', 'body', (rx0 - 0.12, ry0 + sy * 0.08, 0.0), (rx0 - 0.12, ry0, 0.42), 0.017, n=5)
        u.limb('woodD', 'body', (rx0 + 0.12, ry0 + sy * 0.08, 0.0), (rx0 + 0.12, ry0, 0.42), 0.017, n=5)
    u.limb('wood', 'body', (rx0 - 0.15, ry0, 0.4), (rx0 + 0.15, ry0, 0.4), 0.018, n=5)
    u.limb('wood', 'body', (rx0 - 0.13, ry0 - 0.03, 0.16), (rx0 + 0.13, ry0 - 0.03, 0.16), 0.014, n=5)
    longbow(u, (rx0 - 0.06, ry0 - 0.05, 0.02), (rx0 - 0.1, ry0 - 0.02, 0.58), (-0.0, -0.07, 0))
    longbow(u, (rx0 + 0.06, ry0 - 0.05, 0.02), (rx0 + 0.11, ry0 - 0.02, 0.56), (0.0, -0.07, 0))
    quiver(u, (rx0 - 0.0, ry0 + 0.06, 0.03), -0.03)
    quiver(u, (-0.33, 0.02, 0.0), 0.04)
    # skull totem with feathers, right of the fire
    kx, ky = 0.27, -0.2
    u.limb('bark', 'body', (kx, ky, 0.0), (kx, ky, 0.66), 0.03, 0.024, n=6)
    for i in range(3):
        u.limb('paint', 'body', (kx, ky, 0.18 + i * 0.1), (kx, ky, 0.2 + i * 0.1), 0.034, n=6)
    bp.skull(u, (kx, ky, 0.52), 0.75, (0, -1, 0), eyes='glow')
    bp.skull(u, (kx, ky, 0.7), 0.6, (0, -1, 0), tusks=False, eyes='glow')
    for sx in (-1, 1):
        u.spike('bone', 'body', (kx + sx * 0.03, ky, 0.74), (kx + sx * 0.12, ky + 0.02, 0.86), 0.018, 5)
        u.feather('black', 'feath', 0.18, 0.05, (kx + sx * 0.035, ky + 0.01, 0.66), (sx * 0.4, 0.1, -1), up=(0, 1, 0))
        u.feather('paint', 'feath', 0.13, 0.04, (kx + sx * 0.04, ky + 0.02, 0.62), (sx * 0.7, 0.2, -1), up=(0, 1, 0))
    # smoky shadow-fire in a stone ring
    for i in range(7):
        a = i * 2 * math.pi / 7
        u.ball('rockD', 'body', 1.0, (FX + math.cos(a) * 0.11, FY + math.sin(a) * 0.1, 0.015), scale=(0.04, 0.035, 0.03), rot=(0, 0, a), seg=6, rings=4)
    for a in (0.3, 1.9, 3.5):
        u.limb('woodD', 'body', (FX + math.cos(a) * 0.08, FY + math.sin(a) * 0.08, 0.02), (FX - math.cos(a) * 0.02, FY - math.sin(a) * 0.02, 0.06), 0.016, n=5)
    bp.flame(u, (FX, FY, 0.0), 1.3, 'fire', seed=2)
    u.ball('black', 'fire', 1.0, (FX, FY + 0.01, 0.4), scale=(0.06, 0.05, 0.04), seg=7, rings=4)
    u.ball('black', 'fire', 1.0, (FX + 0.04, FY + 0.04, 0.5), scale=(0.05, 0.04, 0.035), seg=7, rings=4)


def act_idle(u):
    for f, a, s, fe in ((0, 0.0, 1.0, 0.0), (12, 0.08, 1.12, 0.1), (24, 0.15, 0.94, 0.0), (36, 0.07, 1.08, -0.1), (48, 0.0, 1.0, 0.0)):
        u.key(f, {'flag': R(0, 0, a), 'fire': Sc(1.0, 1.0, s), 'feath': R(fe, 0, 0)})


if __name__ == '__main__':
    from mathutils import Vector as Vector3
    globals()['Vector3'] = Vector3
    u = Unit(ID, BONES, dict(bp.PAINT))
    build(u)
    u.finish([('idle', act_idle, True)])
