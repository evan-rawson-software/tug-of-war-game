# The great tower (Warband): each side's fortress keep on the lane. Not tied to a faction. One file for each of its seven
# looks, tower_0.glb (as it starts) to tower_6.glb (every upgrade), and in each the keep at its six states of repair:
# meshes d0 (whole), d1 to d4 (life down to 80, 60, 40 and 20%) and d5 (fallen). godot/battle/battle_tower.gd picks them.
#
#   python tower.py 0 1 2 3 4 5 6      builds those levels: about 4 minutes each (BL_THREADS caps the cores)
#   python tower.py --quick 3          only a flat-coloured picture of level 3's six states (BLEND_WORK/tower_3/quick.png), 20 seconds
#
# What grows (Evan, 2026-12-22: "I want the tower to look better as it's upgraded"):
#   0 a rough watchtower, a plain wooden door, a cloth roof on posts    1 dressed stone, a gatehouse, buttresses, a full roof
#   2 taller, four bartizans on the corners, a lantern and a spire      3 four round towers up the corners
#   4 a second storey with its own battlement                          5 gold caps and flags
#   6 white stone, flying arches and a crown of gold spires
# What breaks (Evan, 2026-12-22: "I want the tower to look more visible damaged at 20% breakpoints in its health"):
#   d1 cracks, lost merlons, holes in the roof, a crooked corner cone   d2 the corners broken off, the parapet and the wall breached
#   d3 the spire leaning, the gate smashed, more of the wall gone       d4 the roof burnt to its rafters, the walls torn open
#   d5 a stump in a heap of its own stone
# The lane's camera looks at the back right corner of your tower and the front left of the enemy's, so every big break is
# made on both (A1, A2). 1 m here is 0.8 in the game; front -Y; the foot stays 2.3 m in radius at every level.
import os, sys, math, random, json, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector, Matrix, Euler, noise
from mathutils.bvhtree import BVHTree
import kit
from kit import Unit, hexc
from bh_parts import HUMAN_PAINT, banner, door

PI = math.pi
A1, A2 = PI / 4, PI / 4 - PI
GAP = 30.0              # how far apart the six states stand while they are painted
TEX = int(os.environ.get('TOWER_TEX', '2048'))      # 512 for a quick rough one
# the wall's top at each level, and where the crystal floats
WALL = [3.7, 4.4, 5.1, 5.3, 5.5, 5.7, 5.9]
GEM = [7.3, 8.15, 9.75, 10.0, 10.75, 11.1, 11.9]
STONE = [('#a5967b', '#8a7b63', '#64594a'), ('#b2a58d', '#94876f', '#6a604f'), ('#bdb3a0', '#9c917e', '#6f6657'),
         ('#c1b8a7', '#a09684', '#736a5c'), ('#c8c0b1', '#a89f8f', '#787064'), ('#d0c9bc', '#b1a898', '#7d766b'), ('#ded9d0', '#c2bbae', '#8b857b')]
SOOT = [0.0, 0.05, 0.14, 0.26, 0.42, 0.45]


def at(a, r, z): return Vector((math.sin(a) * r, -math.cos(a) * r, z))
def around(n, a0=0.0): return [a0 + 2 * PI * i / n for i in range(n)]
def off(a, b): return abs((a - b + PI) % (2 * PI) - PI)
def near(a, w): return min(off(a, A1), off(a, A2)) < w
def mix(a, b, k):
    A, B = [int(a[i:i + 2], 16) for i in (1, 3, 5)], [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return '#%02x%02x%02x' % tuple(round(x + (y - x) * k) for x, y in zip(A, B))


class Keep(Unit):
    """A Unit whose parts are kept by state; paints get sootier the more it is hurt."""
    def __init__(self, lv):
        super().__init__('tower_%d' % lv, {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0))}, tex=TEX)
        self.lv, self.d = lv, 0
        P = dict(HUMAN_PAINT)
        s = STONE[lv]
        P.update({'stone': (s[0], 'stone'), 'stoneB': (s[1], 'stone'), 'stoneD': (s[2], 'stone'), 'moss': ('#56733a', 'fur'),
                  'broken': ('#8d8170', 'stone'), 'hollow': ('#2b2226', 'fabric'), 'crack': ('#1c1618', 'fabric'), 'char': ('#2f2724', 'wood'),
                  'trim': (('#4a4e5a', 'metal'), ('#a8743c', 'gold'))[lv] if lv < 2 else ('#d8a243', 'gold'), 'lit': ('#ffe6a8', 'glow'), 'coal': ('#ff7a2a', 'fabric')})
        self.base = P
        self.PAINT = {}
        for k, (h, kind) in P.items():
            for d in range(6):
                q = 0 if kind == 'glow' or k in ('hollow', 'crack', 'char', 'coal') else SOOT[d] * (0.75 if kind == 'cloth' else 1.0)
                self.PAINT['%s@%d' % (k, d)] = (mix(h, '#3a2c26', q), kind)
        self.sets = {}

    def mat(self, name): return super().mat(name if '@' in name else '%s@%d' % (name, self.d))

    def _finish(self, o, mat, bone, *a, **k):
        o = super()._finish(o, mat, 'body', *a, **k)
        o['tag'] = self.tag
        return o


    def _bake(self, o):
        # as kit.py's, with fewer samples: the paint's own occlusion nodes already take 16 each, and six keeps share the sheet
        img = bpy.data.images.new(self.slug + '_paint', self.tex, self.tex, alpha=False)
        self._bake_mats(img, 0.0, WALL[self.lv] + 3.5)
        self.scn.render.engine = 'CYCLES'; self.scn.cycles.device = 'CPU'; self.scn.cycles.samples = 6
        kit._threads(self.scn)
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.object.bake(type='EMIT', margin=4, use_clear=True)
        img.filepath_raw = os.path.join(self.work, self.slug + '_paint.png'); img.file_format = 'PNG'; img.save()
        return img


# ---------- the whole keep ----------
def roof(u, prof, tag, n=18, base=0.0, c=(0, 0)):
    u.tag = tag
    u.lathe('team', '', [(r, z + base) for r, z in prof], (c[0], c[1], 0), n=n)


def build(u):
    lv, H = u.lv, WALL[u.lv]
    rnd = random.Random(40 + lv)
    rad = lambda z: 1.66 - (z - 1.25) / (H - 1.25) * 0.2
    B = ''
    # --- plinth and footing ---
    u.tag = 'foot'
    u.lathe('stoneD', B, [(2.3, 0.0), (2.3, 0.2), (2.16, 0.22), (2.16, 0.4), (0.0, 0.4)], (0, 0, 0), n=18)
    u.lathe('stoneB', B, [(2.02, 0.38), (1.95, 0.7), (1.78, 1.05), (1.66, 1.3), (0.0, 1.3)], (0, 0, 0), n=18)
    # --- the wall ---
    u.tag = 'wall'
    u.lathe('stone', B, [(1.66, 1.25), (rad(H * 0.45), H * 0.45), (rad(H * 0.75), H * 0.75), (1.46, H), (0.0, H)], (0, 0, 0), n=18)
    if lv: u.cyl('trim', B, 1.70, 1.70, 0.1, (0, 0, 1.33), n=18)
    if lv: u.cyl('stoneB', B, rad(H * 0.62) + 0.05, rad(H * 0.62) + 0.05, 0.14, (0, 0, H * 0.62), n=18)
    if lv >= 5: u.cyl('gold', B, rad(H * 0.62) + 0.08, rad(H * 0.62) + 0.08, 0.05, (0, 0, H * 0.62), n=18)
    u.tag = 'bit'
    if lv < 3:       # rough stones standing proud of the wall, fewer as it is dressed
        for i in range((16, 9, 5)[lv]):
            a, z = rnd.uniform(-PI, PI), rnd.uniform(1.6, H - 0.5)
            if off(a, 0) < 0.5 and z < 3.2: continue
            u.box('stoneB' if i % 2 else 'stone', B, (0.42 + rnd.random() * 0.2, 0.16, 0.24), at(a, rad(z), z), rot=(0, 0, a), bevel=0.04, seg=1)
    else:            # pilaster stones up the wall between the corner towers
        for a in (-PI / 2, PI / 2, PI):
            for k in range(4): u.box('stoneB', B, (0.5 if k % 2 else 0.36, 0.14, 0.3), at(a + 0.42, rad(1.7 + k * 0.62), 1.7 + k * 0.62), rot=(0, 0, a + 0.42), bevel=0.03, seg=1)
    # --- lit slits ---
    for (a, z, h) in ((1.45, H - 1.35, 0.7), (-1.45, H - 1.35, 0.7), (2.0, 2.35, 0.55), (-2.0, 2.35, 0.55), (PI, H - 1.5, 0.7)) + (((0.36, H - 0.75, 0.5), (-0.36, H - 0.75, 0.5)) if lv > 1 else ()):
        u.tag = 'bit'; u.box('stoneD', B, (0.38, 0.2, h + 0.24), at(a, rad(z), z), rot=(0, 0, a), bevel=0.04, seg=1)
        u.tag = 'slit'; u.box('glow', B, (0.14, 0.08, h), at(a, rad(z) + 0.08, z), rot=(0, 0, a), bevel=0)
    # --- the gate ---
    if lv == 0:
        fy = -1.78
        u.tag = 'gate'
        u.box('stoneB', B, (1.35, 0.5, 2.1), (0, -1.6, 1.4), bevel=0.08, seg=1)
        door(u, B, 0, fy - 0.08, 0.4, 0.85, 1.4, wood='wood')
        u.box('stoneD', B, (1.2, 0.34, 0.16), (0, fy - 0.25, 0.32), bevel=0.04, seg=1)
        T = [(sx * 0.72, -2.1, 2.2) for sx in (1, -1)]
    else:
        gy = -1.62; fy = gy - 0.55; top = 3.05
        u.tag = 'gate'
        u.box('stone', B, (1.8, 1.1, 2.6), (0, gy, 1.7), bevel=0.06, seg=1)
        u.box('stoneB', B, (2.0, 1.25, 0.22), (0, gy, top), bevel=0.04, seg=1)
        for x in (-0.84, -0.42, 0.0, 0.42, 0.84): u.box('stone', B, (0.26, 0.3, 0.34), (x, gy - 0.48, 3.33), bevel=0.04, seg=1)
        for x in (-0.84, 0.84): u.box('stone', B, (0.3, 0.26, 0.34), (x, gy + 0.05, 3.33), bevel=0.04, seg=1)
        door(u, B, 0, fy, 0.4, 0.95, 1.55, wood='woodD')
        u.torus('stoneB', B, 0.6, 0.11, (0, fy - 0.03, 1.475), rot=(PI / 2, 0, 0), arc=0.5, seg=12, rseg=5)
        u.tag = 'bars'
        for k in range(6): u.box('iron', B, (0.05, 0.04, 1.2), (-0.36 + k * 0.144, fy - 0.07, 1.0), bevel=0)
        for z in (0.65, 1.0, 1.35): u.box('iron', B, (0.85, 0.04, 0.05), (0, fy - 0.08, z), bevel=0)
        u.tag = 'gate'
        u.box('trim', B, (0.3, 0.12, 0.36), (0, fy - 0.06, 2.12), taper=(1.3, 1.0), bevel=0.04, seg=1)
        if lv > 1: u.tag = 'slit'; u.ball('glow', B, 0.1, (0, fy - 0.13, 2.14), scale=(1, 0.6, 1.2), seg=8, rings=5)
        u.tag = 'gate'
        u.box('stoneD', B, (1.4, 0.36, 0.16), (0, fy - 0.2, 0.32), bevel=0.04, seg=1)
        if lv >= 4:
            for sx in (-1, 1): u.box('gold', B, (0.1, 0.06, 2.2), (sx * 0.62, fy - 0.02, 1.6), bevel=0.02, seg=1)
        T = [(sx * 0.82, -2.42, 2.42) for sx in (1, -1)]
    u.tag = 'torch'
    for p in T:
        s = 1 if p[0] > 0 else -1
        u.limb('iron', B, (s * 0.7, p[1] + 0.3, p[2] - 0.42), (p[0], p[1] + 0.05, p[2] - 0.32), 0.035, n=5)
        u.limb('wood', B, (p[0], p[1] + 0.02, p[2] - 0.5), (p[0], p[1], p[2] - 0.05), 0.05, 0.065, n=6)
        u.cyl('iron', B, 0.1, 0.085, 0.16, (p[0], p[1], p[2] - 0.08), n=6)
    u.torches = T
    # --- buttresses, then whole corner towers ---
    if lv in (1, 2):
        for a in (0.85, -0.85, 2.4, -2.4):
            u.tag = 'butt'
            u.box('stoneB', B, (0.6, 0.95, H - 1.5), at(a, 1.72, 0.4 + (H - 1.5) / 2), rot=(0, 0, a), taper=(0.75, 0.4), bevel=0.06, seg=1)
            u.box('stone', B, (0.52, 0.5, 0.26), at(a, 1.78, H - 1.05), rot=(0.55, 0, a), bevel=0.04, seg=1)
            u.box('stoneD', B, (0.72, 1.1, 0.34), at(a, 1.75, 0.55), rot=(0, 0, a), bevel=0.05, seg=1)
            if lv == 2: u.box('gold', B, (0.62, 0.08, 0.08), at(a, 2.06, 1.9), rot=(0, 0, a), bevel=0.02, seg=1)
    # --- corbels, the flared parapet and its merlons ---
    u.tag = 'bit'
    for a in around(16, 0.2): u.box('stoneD', B, (0.26, 0.34, 0.42), at(a, 1.5, H - 0.15), rot=(0, 0, a), taper=(1.0, 1.4), bevel=0.04, seg=1)
    u.tag = 'wall'
    u.lathe('stone', B, [(1.4, H - 0.05), (1.86, H + 0.25), (1.9, H + 0.75), (0.0, H + 0.75)], (0, 0, 0), n=18)
    if lv: u.cyl('trim', B, 1.93, 1.93, 0.08 if lv < 5 else 0.14, (0, 0, H + 0.3), n=18)
    for i, a in enumerate(around(12, 0.13)):
        u.tag = 'merlon'
        u.box('stone', B, (0.5, 0.32, 0.5), at(a, 1.74, H + 0.98), rot=(0, 0, a), bevel=0.05, seg=1)
        if lv >= 6: u.box('gold', B, (0.54, 0.36, 0.08), at(a, 1.74, H + 1.24), rot=(0, 0, a), bevel=0.02, seg=1)
    # --- the corners ---
    for i, a in enumerate((A1, -A1, A2, -A2)):
        if lv < 2: break
        c = at(a, 1.86, 0); t = 'corner%d' % i
        z0 = H + 0.1; hh = 0.85; r = 0.37
        u.tag = t
        if lv >= 3:
            r = 0.52; up = (0.0, 0.1, 0.35, 0.75)[lv - 3]; H0, H = H, H + up      # they rise with the level
            u.cyl('stoneD', B, 0.62, 0.56, 0.5, (c[0], c[1], 0.62), n=12)
            u.cyl('stone', B, 0.54, r, H + 0.35, (c[0], c[1], 0.5 + (H + 0.35) / 2), n=12)
            for z in (H * 0.36, H * 0.7): u.cyl('trim' if lv >= 5 else 'stoneB', B, 0.57, 0.57, 0.1, (c[0], c[1], z), n=12)
            u.cyl('stoneB', B, r, r + 0.14, 0.2, (c[0], c[1], H + 0.9), n=12)
            if lv >= 5: u.cyl('gold', B, r + 0.17, r + 0.17, 0.08, (c[0], c[1], H + 1.02), n=12)
            u.cyl('stone', B, r + 0.14, r + 0.14, 0.32, (c[0], c[1], H + 1.15), n=12)
            u.tag = 'tmerlon'
            for b in around(6, a): u.box('stone', B, (0.22, 0.16, 0.24), (c[0] + math.sin(b) * 0.58, c[1] - math.cos(b) * 0.58, H + 1.42), rot=(0, 0, b), bevel=0.03, seg=1)
            u.tag = 'slit'; u.box('glow', B, (0.12, 0.08, 0.46), at(a, 1.86 + 0.5, H * 0.53), rot=(0, 0, a), bevel=0)
            if lv >= 6:      # a long banner down each corner
                u.tag = 'banner'; q = at(a, 1.86 + r + 0.06, 0); banner(u, B, q[0], q[1], H + 0.55, 0.5, 2.6, rot=(0, 0, a), tail='swallow')
            u.tag = t
            top = H + 1.3; R = 0.62; ch = (1.35, 1.45, 1.6, 1.9)[lv - 3]; H = H0
        else:
            u.cyl('stoneD', B, 0.06, r - 0.03, 0.5, (c[0], c[1], z0 + 0.3), n=10)
            u.cyl('stone', B, r, r, hh, (c[0], c[1], z0 + 0.55 + hh / 2), n=10)
            u.cyl('stoneB', B, r + 0.04, r + 0.04, 0.08, (c[0], c[1], z0 + 0.55 + hh), n=10)
            u.tag = 'slit'; u.box('glow', B, (0.1, 0.08, 0.28), at(a, 1.86 + 0.34, z0 + 0.95), rot=(0, 0, a), bevel=0)
            top = z0 + 0.55 + hh; R = 0.5; ch = 1.0
        t = 'cone%d' % i
        roof(u, [(R, 0.0), (R * 0.66, ch * 0.32), (R * 0.70, ch * 0.33), (0.07, ch), (0.0, ch + 0.02)], t, 10, top, c)
        u.spike('trim', B, (c[0], c[1], top + ch - 0.05), (c[0], c[1], top + ch + 0.32), 0.05, n=5)
        if lv >= 5:       # the top half in gold leaf, a ring at the eaves
            u.cyl('gold', B, R * 0.63, 0.06, ch * 0.56, (c[0], c[1], top + ch * 0.76), n=10)
            u.cyl('gold', B, R + 0.03, R + 0.03, 0.07, (c[0], c[1], top + 0.04), n=10)
            zf = top + ch + 0.3      # a flag flying from it
            u.limb('gold', B, (c[0], c[1], zf - 0.1), (c[0], c[1], zf + 0.75), 0.03, n=5)
            u.plate('team', B, [(0, 0.72), (0.85, 0.55), (0.62, 0.42), (0.85, 0.27), (0, 0.2)], (c[0], c[1], zf), rot=(0, 0, 0.5), thick=0.03)
    # --- the banners: at the front, and from level 2 at the back too ---
    if lv:
        for i, a in enumerate((0.72, -0.72) if lv < 3 else (0.36, -0.36)):
            u.tag = 'banner'; z = (H - 0.35) if lv < 3 else H - 0.1
            p = at(a, rad(z) + 0.1, z); banner(u, B, p[0], p[1], z, 0.72 if lv < 3 else 0.5, 1.6 if lv < 3 else 1.3, rot=(0, 0, a), tail='swallow')
        if lv >= 2:
            for a in (PI - 0.35, PI + 0.35, PI / 2, -PI / 2) if lv >= 4 else (PI - 0.35, PI + 0.35):
                u.tag = 'banner'; z = H - 0.3; p = at(a, rad(z) + 0.1, z)
                banner(u, B, p[0], p[1], z, 0.56, 1.7 if lv < 4 else 2.2, rot=(0, 0, a), tail='swallow')
    # --- the roof ---
    P = H + 0.75      # the parapet's floor
    if lv == 0:
        u.tag = 'post'
        for a in around(4, PI / 4): u.limb('wood', B, at(a, 1.05, P), at(a, 0.95, P + 1.0), 0.07, n=6)
        roof(u, [(1.5, P + 0.9), (0.95, P + 1.35), (0.12, P + 2.15), (0.0, P + 2.17)], 'roof', 8)
        u.tag = 'spire'; zc = P + 2.1; g = 'iron'
    elif lv == 1:
        roof(u, [(1.72, P + 0.05), (1.4, P + 0.4), (1.44, P + 0.42), (0.75, P + 1.45), (0.78, P + 1.47), (0.16, P + 2.55), (0.0, P + 2.57)], 'roof', 16)
        u.tag = 'roof'; u.cyl('trim', B, 1.46, 1.46, 0.06, (0, 0, P + 0.42), n=16)
        u.tag = 'spire'; zc = P + 2.5; g = 'trim'
    else:
        roof(u, [(1.82, P + 0.1), (1.55, P + 0.4), (1.58, P + 0.42), (1.22, P + 0.77), (1.0, P + 0.85), (0.0, P + 0.85)], 'roof')
        u.tag = 'roof'; u.cyl('gold', B, 1.6, 1.6, 0.06 if lv < 5 else 0.12, (0, 0, P + 0.42), n=18)
        hh = 0.9 if lv < 4 else 1.35; dr = 1.0 if lv < 4 else 1.1; z1 = P + 0.8
        u.tag = 'drum'
        u.cyl('stone', B, dr, dr - 0.06, hh, (0, 0, z1 + hh / 2), n=16)
        for a in around(6, 0.0):
            u.tag = 'bit'; u.box('stoneD', B, (0.28, 0.1, hh * 0.62), at(a, dr - 0.05, z1 + hh * 0.52), rot=(0, 0, a), bevel=0.02, seg=1)
            u.tag = 'slit'; u.box('glow', B, (0.15, 0.08, hh * 0.45), at(a, dr - 0.02, z1 + hh * 0.52), rot=(0, 0, a), bevel=0)
        z2 = z1 + hh; Rr = 1.36
        if lv >= 4:   # the second storey's battlement
            u.tag = 'drum'
            u.cyl('stoneB', B, dr - 0.06, dr + 0.2, 0.22, (0, 0, z2 - 0.05), n=16); u.cyl('stone', B, dr + 0.2, dr + 0.2, 0.2, (0, 0, z2 + 0.15), n=16)
            u.cyl('gold', B, dr + 0.23, dr + 0.23, 0.07, (0, 0, z2 + 0.08), n=16)
            for a in around(10, 0.3): u.tag = 'merlon2'; u.box('stone', B, (0.32, 0.2, 0.32), at(a, dr + 0.1, z2 + 0.38), rot=(0, 0, a), bevel=0.03, seg=1)
            z2 += 0.2; Rr = 1.05
        else:
            u.tag = 'spire'; u.cyl('gold', B, 1.04, 1.04, 0.08, (0, 0, z2), n=16)
        top = GEM[lv] - 0.65 - z2
        k = top / 1.65
        q = [(Rr, 0), (Rr * 0.77, 0.3 * k), (Rr * 0.79, 0.32 * k), (Rr * 0.48, 0.9 * k), (Rr * 0.5, 0.92 * k), (0.2, 1.6 * k), (0.0, 1.65 * k)]
        roof(u, q, 'spire', 16, z2)
        for a in around(8, PI / 8): u.limb('gold', B, at(a, Rr * 0.96, z2 + 0.05), at(a, 0.18, z2 + 1.6 * k), 0.035 if lv < 5 else 0.05, n=4)
        if lv >= 5: u.cyl('gold', B, Rr * 0.55, 0.23, 0.62 * k, (0, 0, z2 + 1.32 * k), n=16); u.cyl('gold', B, Rr + 0.03, Rr + 0.03, 0.08, (0, 0, z2 + 0.03), n=16)
        zc = z2 + top; g = 'gold'
        if lv >= 6:   # flying arches from the corner towers, and a crown of gold blades round the drum
            for i, a in enumerate((A1, -A1, A2, -A2)):
                u.tag = 'fly%d' % i
                pts = [at(a, 1.75, H + 1.75), at(a, 1.62, H + 2.35), at(a, 1.35, H + 2.75), at(a, 1.05, H + 2.95)]
                for p, q2 in zip(pts, pts[1:]): u.limb('stone', B, p, q2, 0.12, n=6)
            for a in around(8, 0.0):
                u.tag = 'merlon2'; u.spike('gold', B, at(a, dr + 0.16, z2 + 0.0), at(a, dr + 0.42, z2 + 1.15), 0.1, n=4)
            for a in around(12, 0.26):
                u.tag = 'slit'; u.box('glow', B, (0.3, 0.05, 0.1), at(a, 1.92, H + 0.55), rot=(0, 0, a), bevel=0)
    # --- the crown and the empty cradle ---
    u.tag = 'spire'
    s = (0.75, 0.9, 1.0, 1.1, 1.2, 1.3, 1.5)[lv]; zg = GEM[lv]
    u.cyl(g, B, 0.2 * s, 0.16 * s, 0.2, (0, 0, zc + 0.05), n=8)
    for a in around(4, PI / 4):
        u.limb(g, B, at(a, 0.1, zc + 0.1), at(a, 0.42 * s, zg - 0.05), 0.045 * s, n=5)
        u.spike(g, B, at(a, 0.42 * s, zg - 0.05), at(a, 0.5 * s, zg + 0.35 * s), 0.05 * s, n=5)
    u.torus(g, B, 0.42 * s, 0.04 * s, (0, 0, zg - 0.05), seg=12, rseg=4)
    # --- moss on the footing while it is rough, and supplies at the back ---
    u.tag = 'foot'
    for a in (0.3, 1.2, 2.6, -1.9, -2.9)[:max(0, 5 - lv)]: u.ball('moss', B, 0.3, at(a, 1.92, 0.75), scale=(1.4, 1.2, 0.45), seg=7, rings=4)
    if lv < 3:
        for (x, y, q, rz) in ((-1.5, 1.4, 0.4, 0.3), (1.6, 1.3, 0.38, 0.1)): u.box('wood', B, (q, q, q), (x, y, 0.4 + q / 2), rot=(0, 0, rz), bevel=0.03, seg=1)


# ---------- breaking it ----------
def centre(o):
    b = [Vector(c) for c in o.bound_box]
    return sum(b, Vector()) / 8, (b[6] - b[0]).length


def drop(u, o):
    u.parts.remove(o); bpy.data.objects.remove(o, do_unlink=True)


def rock(r, seed, sub=2, rough=0.35):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    for v in bm.verts:
        n = noise.noise(v.co * 1.7 + Vector((seed * 7.3, seed * 3.1, seed)))
        v.co *= 1.0 + rough * n * 1.6
        v.co = Vector((v.co.x * r[0], v.co.y * r[1], v.co.z * r[2]))
    return bm


def volume(me):
    bm = bmesh.new(); bm.from_mesh(me); v = abs(bm.calc_volume(signed=True)); bm.free(); return v


def open_edges(me):
    n = {}
    for q in me.polygons:
        for e in q.edge_keys: n[e] = n.get(e, 0) + 1
    return sum(1 for v in n.values() if v == 1)


def bite(u, c, r, seed, tags, cut='broken'):
    """Takes a ragged bite of radius r (a number or x, y, z) out of the parts whose tag starts with one of tags: big parts
    are cut, showing `cut` inside, and small ones whose middle is in it are gone."""
    if not isinstance(r, tuple): r = (r, r, r)
    c = Vector(c)
    bm = rock(r, seed); me = bpy.data.meshes.new('bite'); bm.to_mesh(me); bm.free()
    co = bpy.data.objects.new('bite', me); u.scn.collection.objects.link(co); co.location = c
    me.materials.append(u.mat(cut)); hole = volume(me)
    bpy.context.view_layer.update()
    for o in [p for p in u.parts if p['tag'].startswith(tags)]:
        m, size = centre(o)
        q = m - c; inside = (q.x / r[0]) ** 2 + (q.y / r[1]) ** 2 + (q.z / r[2]) ** 2
        lo, hi = Vector(o.bound_box[0]), Vector(o.bound_box[6])
        if any(lo[i] > c[i] + r[i] * 1.3 or hi[i] < c[i] - r[i] * 1.3 for i in range(3)): continue
        if size < 1.05 or not o['tag'].startswith(('wall', 'roof', 'spire', 'corner', 'cone', 'drum', 'gate', 'butt', 'foot', 'banner')):
            if inside < 1.0: drop(u, o)
            continue
        was = o.data.copy(); full = volume(was)
        for k, solver in enumerate(('EXACT', 'MANIFOLD', 'EXACT', 'MANIFOLD', 'EXACT', 'FLOAT')):   # now and then a solver keeps the wrong side: then try again
            if k: o.data = was.copy(); co.rotation_euler.z = 0.4 * k; bpy.context.view_layer.update()
            md = o.modifiers.new('cut', 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.object = co; md.solver = solver
            if solver != 'FLOAT': md.material_mode = 'TRANSFER'
            bpy.context.view_layer.objects.active = o
            bpy.ops.object.modifier_apply(modifier='cut')
            left = volume(o.data)
            if full - hole - 0.02 < left < full + 0.02 and open_edges(o.data) == 0: break
        else: print('  a bad cut:', o['tag'], [round(x, 2) for x in c], round(full, 2), round(hole, 2), round(left, 2), flush=True)
        o['cut'] = 1; co.rotation_euler.z = 0
        if len(o.data.polygons) < 4: drop(u, o)
    bpy.data.objects.remove(co, do_unlink=True)


def islands(o):
    """The loose pieces of a mesh: [set of vertex indices]."""
    up = list(range(len(o.data.vertices)))
    def root(i):
        while up[i] != i: up[i] = up[up[i]]; i = up[i]
        return i
    for e in o.data.edges: up[root(e.vertices[0])] = root(e.vertices[1])
    out = {}
    for i in up: out.setdefault(root(i), set()).add(i)
    return list(out.values())


BIG = ('wall', 'corner', 'drum', 'gate', 'butt', 'foot')
def tidy(u):
    """Nothing hangs in the air: the shards a bite cut loose go, and so does every small part whose wall is gone."""
    for o in list(u.parts):
        if not o.get('cut') or o['tag'] == 'rubble': continue
        L = islands(o)
        if len(L) < 2: continue
        zs = [v.co.z for v in o.data.vertices]; lo = min(zs)
        best = max(L, key=len); gone = set()
        for q in L:
            c = [o.data.vertices[i].co for i in q]
            size = (Vector(max(v[k] for v in c) for k in range(3)) - Vector(min(v[k] for v in c) for k in range(3))).length
            ok = min(v.z for v in c) < lo + 0.3 and size > 0.6 if o['tag'].startswith(BIG) else q is best or size > 0.9
            if not ok: gone |= q
        if gone:
            bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
            bmesh.ops.delete(bm, geom=[bm.verts[i] for i in gone], context='VERTS'); bm.to_mesh(o.data); bm.free()
            if not len(o.data.polygons): drop(u, o)
    for i in range(4):       # rings and caps left over a corner that has lost its top
        C = [o for o in u.parts if o['tag'] == 'corner%d' % i]
        if not C: continue
        span = {o.name: [min(v.co.z for v in o.data.vertices), max(v.co.z for v in o.data.vertices)] for o in C}
        C.sort(key=lambda o: span[o.name][0]); top = span[C[0].name][1]
        for o in C[1:]:
            if span[o.name][0] > top + 0.05: drop(u, o)
            else: top = max(top, span[o.name][1])
    vs, fs = [], []
    for o in u.parts:
        if o['tag'].startswith(BIG + (('roof', 'spire') if u.d < 4 else ())):
            n = len(vs); vs += [v.co.copy() for v in o.data.vertices]; fs += [[n + i for i in q.vertices] for q in o.data.polygons]
    tree = BVHTree.FromPolygons(vs, fs)
    for o in list(u.parts):
        if o['tag'] in ('merlon', 'merlon2', 'tmerlon', 'bit', 'slit', 'crack', 'banner'):
            far = min((tree.find_nearest(v.co)[3] for v in list(o.data.vertices)[::2]), default=9)
            m = tree.find_nearest(centre(o)[0])[3]
            if far > 0.06 or (m > 0.3 and o['tag'] in ('merlon', 'merlon2', 'tmerlon', 'bit', 'slit')): drop(u, o)


def remove(u, *tags):
    for o in [p for p in u.parts if p['tag'].startswith(tags)]: drop(u, o)


def tilt(u, tags, pivot, rot, move=(0, 0, 0), above=None):
    M = Matrix.Translation(Vector(pivot) + Vector(move)) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Translation(-Vector(pivot))
    for o in u.parts:
        if o['tag'].startswith(tags) and (above is None or centre(o)[0].z > above): o.data.transform(M)


def crack(u, a, z0, z1, rad, rnd, w=0.1):
    """A dark forked crack down the wall at angle a, from z0 down to z1."""
    u.tag = 'crack'; n = max(3, int((z0 - z1) / 0.34)); p = at(a, rad(z0) + 0.02, z0); b = a
    for i in range(n):
        z = z0 + (z1 - z0) * (i + 1) / n; b += rnd.uniform(-0.13, 0.13) + (0.05 if i % 2 else -0.05)
        q = at(b, rad(z) + 0.02, z); k = w * (1.15 - i / n)
        u.limb('crack', '', p, q, k * 0.6, k * 0.5, n=4, smooth=False)
        if i % 2 == 1:
            s = rnd.choice((-1, 1)); f = at(b + s * 0.26, rad(z - 0.24) + 0.015, z - 0.24)
            u.limb('crack', '', q, f, k * 0.42, 0.01, n=4, smooth=False)
        p = q


def rubble(u, n, rnd, r0=2.0, r1=2.75, big=0.5, spread=0.75, gold=0):
    u.tag = 'rubble'
    for i in range(n):
        a = (A1 if i % 2 else A2) + rnd.gauss(0, spread) if i % 5 else rnd.uniform(-PI, PI)
        if off(a, 0) < 0.35: a += 0.7
        s = rnd.uniform(0.22, big) * (1.0 if i % 3 else 1.25); r = rnd.uniform(r0, r1)
        u.box(rnd.choice(('stone', 'stoneB', 'broken', 'stone')), '', (s * 1.3, s, s * 0.8), at(a, r, s * 0.28 + (0.32 if r < 2.25 else 0)), rot=(rnd.uniform(-0.6, 0.6), rnd.uniform(-0.6, 0.6), rnd.uniform(0, PI)), bevel=0.04, seg=1)


def hurt(u, d):
    lv, H = u.lv, WALL[u.lv]
    P = H + 0.75
    rnd = random.Random(7 + lv)
    rad = lambda z: 1.66 - (z - 1.25) / (H - 1.25) * 0.2
    fires, smokes = [], []
    gem = [0, 0, GEM[lv]]
    if d == 0: return fires, smokes, gem
    turrets = lv >= 3; rise = (0.0, 0.1, 0.35, 0.75)[lv - 3] if turrets else 0.0
    # merlons knocked off
    for o in [p for p in u.parts if p['tag'] == 'merlon']:
        c = centre(o)[0]
        if near(math.atan2(c.x, -c.y), (0, 0.62, 0.85, 1.1, 1.35)[d]): drop(u, o)
    for i, o in enumerate([p for p in u.parts if p['tag'] == 'merlon2']):
        if (i * 7) % 10 < d * 2.5: drop(u, o)
    # the roof: holes at its edge that show the dark inside and its rafters, then wider
    if d < 4:
        for s, a in ((1, A1), (2, A2)):
            r = (0, 0.8, 1.0, 1.25)[d]
            z = P + (1.15 if lv == 0 else 0.55)
            q = at(a, 1.45 if lv else 1.05, z + 0.1)
            bite(u, q, (r, r, r * 0.9), lv * 10 + s, ('roof',), 'hollow')
            if turrets and d == 1:      # and beside the corner tower, which hides that one from the camera
                for b in (a - 0.62, a + 0.62): bite(u, at(b, 1.4, z + 0.15), 0.72, lv * 10 + s + 5, ('roof',), 'hollow')
            u.tag = 'rafter'
            for k in (-0.28, 0.0, 0.28) if d > 1 else (0.0,):
                u.limb('char', '', at(a + k, 1.66, P + 0.1), at(a + k * 0.5, 0.8, z + 0.5), 0.06, n=5)
        if lv >= 2: bite(u, at(A1 - 0.4, 0.85, GEM[lv] - 1.85), (0, 0.45 if lv < 4 else 0.6, 0.65, 0.75)[d], lv + 3, ('spire',), 'hollow')
        if lv >= 2: bite(u, at(A2 + 0.4, 1.0, GEM[lv] - 2.0), (0, 0.5 if lv < 4 else 0.62, 0.68, 0.8)[d], lv + 5, ('spire',), 'hollow')
    # cracks
    for a, z0, z1 in [(A1 - 0.5, H - 0.1, 2.0), (A2 + 0.5, H - 0.1, 2.0), (A1 + 0.55, H - 0.4, 2.4), (A2 - 0.55, H - 0.4, 2.4), (-A1, H - 0.2, 1.8), (-A2, H - 0.2, 1.8)][:2 + 2 * min(d, 2)]:
        crack(u, a, z0, z1, rad, rnd, 0.1 + 0.02 * d)
    # the corners facing the camera
    if lv >= 2:
        for i, a in ((0, A1), (2, A2)):
            c = at(a, 1.86, H + rise + (1.3 if turrets else 1.5))
            if d == 1:
                k = 0.3 if lv < 4 else 0.5
                tilt(u, ('cone%d' % i,), c, (k, -k, 0), (0, 0, -0.06 if lv < 4 else -0.16))
                bite(u, c + at(a, 0.45, 0.75), 0.4 if lv < 4 else 0.55, lv + i + 20, ('cone%d' % i,), 'hollow')
            else:
                remove(u, 'cone%d' % i, 'fly%d' % i)
                zc = H + rise + (1.3 if turrets else 1.35) - (0, 0, 0.0, 1.5, 2.5)[d] * (1 if turrets else 0.5)
                bite(u, at(a + 0.12, 2.05, zc + 0.5), (0.95, 0.95, 0.9), lv + i, ('corner%d' % i,))
                if d >= 3: bite(u, at(a, 1.9, zc + 1.5), (1.1, 1.1, 1.3 + rise), lv + i + 9, ('corner%d' % i,))
        for i, a in ((1, -A1), (3, -A2)):
            c = at(a, 1.86, H + rise + (1.3 if turrets else 1.5))
            if d == 2: tilt(u, ('cone%d' % i,), c, (-0.2, 0.22, 0), (0, 0, -0.06))
            elif d >= 3:
                remove(u, 'cone%d' % i, 'fly%d' % i)
                bite(u, at(a, 2.0, H + rise + 1.5), (0.8, 0.8, 0.6 if d == 3 else 1.3), lv + i, ('corner%d' % i,))
    # the parapet and the wall breached
    if d >= 2:
        for s, a in ((1, A1), (2, A2)):
            r = (0, 0, 0.7, 1.15, 1.25)[d]
            b = a + (0.5 if turrets else 0.12)
            bite(u, at(b, 1.95, H + (0.5 if d == 2 else 0.2)), (r, r, r * (1.05 if d == 2 else 1.3)), lv * 3 + s, ('wall', 'bit', 'slit', 'merlon', 'banner', 'crack', 'butt'))
        bite(u, at(A1 - 0.62, 1.75, 2.35), 0.48 if d == 2 else 0.72, 31 + lv, ('wall', 'bit', 'slit', 'banner', 'crack'), 'hollow')
        bite(u, at(A2 - 0.62, 1.75, 2.35), 0.48 if d == 2 else 0.72, 33 + lv, ('wall', 'bit', 'slit', 'banner', 'crack'), 'hollow')
        smokes.append([*at(A1, 1.2, P + 0.6)]); smokes.append([*at(A2, 1.2, P + 0.6)])
    if d >= 3:
        # the gate smashed in
        remove(u, 'bars')
        bite(u, (0.15, -2.2 if lv else -1.95, 1.2), (0.55, 0.5, 0.85), 50 + lv, ('gate',), 'hollow')
        u.tag = 'rubble'
        for x, y, rz in ((-0.5, -2.75, 0.4), (0.45, -2.85, -0.7)): u.box('woodD', '', (0.4, 0.95, 0.07), (x, y, 0.12), rot=(0.1, 0.12, rz), bevel=0)
    if d == 3:
        # the spire leans, its crown with it
        zt = P + (0.9 if lv < 2 else 0.8)
        ax = (0.225, -0.225, 0)      # sideways, as the camera sees it
        tilt(u, ('spire', 'drum', 'merlon2') + (('roof', 'post') if lv < 2 else ()), (0, 0, zt), ax, (0, 0, -0.12))
        tilt(u, ('bit', 'slit'), (0, 0, zt), ax, (0, 0, -0.12), above=zt)
        g = Euler(ax).to_matrix() @ Vector((0, 0, GEM[lv] - zt)); gem = [g.x, g.y, zt + g.z - 0.12]
        fires.append([*at(A1, 1.15, P + 0.3), 0.8]); fires.append([*at(A2, 1.15, P + 0.3), 0.8])
    if d == 4:
        # the roof burnt away: rafters round a broken post, a rag of cloth
        for o in [p for p in u.parts if centre(p)[0].z > P + 0.05 and not p['tag'].startswith(('corner', 'cone', 'merlon'))]: drop(u, o)
        remove(u, 'roof', 'spire', 'drum', 'post', 'fly', 'merlon2')
        u.tag = 'rafter'
        zt = P + (1.5 if lv < 2 else 2.0 + 0.12 * lv)
        u.limb('char', '', (0, 0, P - 0.4), (0.12, 0.1, zt + 0.25), 0.13, 0.08, n=6)
        for i, a in enumerate(around(9, 0.1)):
            k = (1.0, 0.55, 0.8, 0.45, 1.0, 0.62, 0.9, 0.5, 0.75)[i]
            u.limb('char', '', at(a, 1.6, P + 0.02), at(a, 1.6 * (1 - k) + 0.05, P + 0.02 + (zt - P) * k), 0.075, 0.05, n=5)
        u.torus('char', '', 0.95, 0.05, (0, 0, P + (zt - P) * 0.42), arc=0.62, seg=12, rseg=4)
        for a, w in ((0.35, 0.9), (-2.0, 0.8), (2.9, 0.7)):
            p0, p1, p2 = at(a - 0.3, 1.52, P + 0.12), at(a + 0.3, 1.52, P + 0.12), at(a + 0.1, 0.75, P + (zt - P) * 0.5)
            u.poly('team', '', [p0, p1, p2, at(a - 0.18, 0.95, P + (zt - P) * 0.36)], solid=0.04)
        # the walls torn down either side
        for s, a in ((1, A1), (2, A2)):
            bite(u, at(a + (0.35 if turrets else 0.0), 1.85, H - 0.7), (1.05, 1.05, 1.5), 70 + lv + s, ('wall', 'bit', 'slit', 'merlon', 'banner', 'crack', 'butt', 'rafter'))
            fires.append([*at(a + 0.2, 1.05, H - 0.7), 1.35]); fires.append([*at(a - 0.75, 1.35, P + 0.1), 0.9])
        for i, a in enumerate((-A1, -A2)):      # and the parapet broken all round
            bite(u, at(a + 0.6, 1.95, H + 0.55), (0.75, 0.75, 0.95), 90 + lv + i, ('wall', 'bit', 'slit', 'merlon', 'banner', 'crack'))
        for o in [p for p in u.parts if p['tag'].startswith('corner') and turrets and min(v.co.z for v in p.data.vertices) > H + rise + 0.7]: drop(u, o)
        fires.append([0.1, 0.1, P + 0.2, 1.5])
        remove(u, 'slit', 'torch')
        u.torches = []
        gem = [0, 0, zt + 0.85]
        smokes.append([0, 0, zt])
        # all of it leaning
        for o in u.parts:
            for v in o.data.vertices:
                if v.co.z > 1.0: v.co.x += (v.co.z - 1.0) * -0.06; v.co.y += (v.co.z - 1.0) * -0.06
        for f in fires + smokes + [gem]: f[0] += (f[2] - 1.0) * -0.06; f[1] += (f[2] - 1.0) * -0.06
    tidy(u)
    rubble(u, (0, 12, 20, 30, 42)[d], rnd, big=(0, 0.42, 0.48, 0.55, 0.62)[d], r1=(0, 2.6, 2.75, 2.9, 3.0)[d])
    if d >= 2 and lv >= 2:      # the fallen corner cones lie at the foot
        for i, a in ((0, A1), (1, A2)):
            q = at(a - 0.35, 2.55, 0.35); s0 = len(u.parts)
            roof(u, [(0.5, 0), (0.34, 0.33), (0.35, 0.34), (0.05, 0.95), (0.0, 0.97)], 'rubble', 9)
            u.parts[s0].data.transform(Matrix.Translation(q) @ Euler((1.75, 0.2, a + 0.6 + i)).to_matrix().to_4x4())
    return fires, smokes, gem


def ruin(u):
    """d5: what is left once the tower has fallen."""
    lv, H = u.lv, WALL[u.lv]
    rnd = random.Random(90 + lv)
    keep = ('foot', 'wall', 'corner', 'butt', 'gate')
    for o in [p for p in u.parts if not p['tag'].startswith(keep)]: drop(u, o)
    cut = 1.95 + 0.07 * lv
    for o in [p for p in u.parts if centre(p)[0].z > cut + 0.9 and not p['tag'].startswith(('wall', 'corner', 'butt'))]: drop(u, o)
    # a wide ragged cut a little over the footing, higher at the back and by the gate
    for i, a in enumerate(around(7, 0.35)):
        bite(u, at(a, 1.35, cut + 2.75 + 0.55 * math.sin(i * 2.4)), (1.5, 1.5, 2.6), 100 + i + lv, keep)
    bite(u, (0, 0, cut + 3.0), (1.7, 1.7, 3.1), 120 + lv, keep)
    bm_cut = [p for p in u.parts if centre(p)[0].z > cut + 1.3]
    for o in bm_cut: drop(u, o)
    for o in list(u.parts):      # whatever still stands above the bites
        hi = max((v.co.z for v in o.data.vertices), default=0)
        if hi > cut + 1.7:
            bm = bmesh.new(); bm.from_mesh(o.data)
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, cut + 1.1), plane_no=(0.15, 0.1, 1), clear_outer=True)
            bm.to_mesh(o.data); bm.free()
            if not len(o.data.polygons): drop(u, o)
    tidy(u)
    u.tag = 'rubble'
    for i in range(46 + 4 * lv):   # the heap
        a = rnd.uniform(-PI, PI); r = 2.9 * math.sqrt(rnd.random()); s = rnd.uniform(0.3, 0.72)
        z = max(0.12, (cut - 0.3) * (1 - r / 2.7)) + rnd.uniform(-0.1, 0.2)
        u.box(rnd.choice(('stone', 'stoneB', 'broken', 'stoneD')), '', (s * 1.35, s, s * 0.8), at(a, r, z), rot=(rnd.uniform(-0.8, 0.8), rnd.uniform(-0.8, 0.8), rnd.uniform(0, PI)), bevel=0.05, seg=1)
    for i in range(9):
        a = rnd.uniform(-PI, PI); p = at(a, rnd.uniform(0.4, 1.6), 1.2); q = p + Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(0.5, 1.5)))
        u.limb('char', '', p, q, 0.08, 0.05, n=5)
    # its roof on the heap, broken
    for i, (a, r, z, s) in enumerate(((A1, 1.75, 0.75, 1.0), (A2, 1.7, 0.75, 1.0), (A1 + 1.6, 2.1, 0.4, 0.6), (A2 + 1.5, 2.1, 0.4, 0.6))):
        s0 = len(u.parts); s *= 0.85 + 0.05 * lv
        roof(u, [(1.05 * s, 0), (0.7 * s, 0.42 * s), (0.73 * s, 0.44 * s), (0.12 * s, 1.75 * s), (0.0, 1.78 * s)], 'roof', 10)
        if lv >= 2: u.spike('gold', '', (0, 0, 1.7 * s), (0, 0, 2.2 * s), 0.06, n=5)
        M = Matrix.Translation(at(a, r, z)) @ Euler((1.25 + 0.2 * i, 0.25, a + 0.5 + i * 0.8)).to_matrix().to_4x4()
        for o in u.parts[s0:]: o.data.transform(M)
    bite(u, at(A1, 2.3, 1.2), 0.5, 140, ('roof',), 'hollow'); bite(u, at(A2, 2.3, 1.2), 0.5, 141, ('roof',), 'hollow')
    u.torches = []
    return [[*at(A1 - 0.6, 1.2, cut * 0.75), 1.1], [*at(A2 - 0.6, 1.2, cut * 0.75), 1.1], [0, 0, cut * 0.9, 1.3]], [[0, 0, cut], [*at(A1, 1.4, 1.0)], [*at(A2, 1.4, 1.0)]], [0, 0, 1.0]


# ---------- the file ----------
def make(lv, quick=False):
    u = Keep(lv); u.tag = ''
    meta = {'level': lv, 'wall': WALL[lv], 'gem': GEM[lv], 'states': []}
    every = []; t0 = time.time()
    for d in range(6):
        u.d = d; u.parts = []
        build(u)
        T = u.torches
        fires, smokes, gem = ruin(u) if d == 5 else hurt(u, d)
        G = lambda p: [round(p[0], 3), round(p[2], 3), round(-p[1], 3)] + [round(x, 2) for x in p[3:]]   # the game's axes: x, up, toward the front
        n = u.tris()
        meta['states'].append({'torches': [G(p) for p in u.torches], 'fires': [G(p) for p in fires], 'smokes': [G(p) for p in smokes], 'gem': G(gem), 'tris': n})
        # one mesh a state from here on: Blender slows down with every object in the scene
        bpy.ops.object.select_all(action='DESELECT')
        for o in u.parts: o.select_set(True)
        bpy.context.view_layer.objects.active = u.parts[0]
        bpy.ops.object.join()
        o = bpy.context.active_object; o.name = 'state%d' % d; o['tag'] = ''
        if not quick: o.data.transform(Matrix.Translation((d * GAP, 0, 0)))
        every.append(o)
        print('level', lv, 'state', d, 'tris', n, 'parts', len(u.parts), '%.0f s' % (time.time() - t0), flush=True)
    u.parts = every
    if quick: return picture(u)
    o = u._join()
    img = u._bake(o)
    u._game_mats(o, img)
    # split into the six states again, each back at the origin
    out = []
    for d in range(6):
        c = o.copy(); c.data = o.data.copy(); u.scn.collection.objects.link(c); c.name = 'd%d' % d; c.data.name = 'd%d' % d
        c.vertex_groups.clear()
        bm = bmesh.new(); bm.from_mesh(c.data)
        gone = [v for v in bm.verts if round(v.co.x / GAP) != d]
        bmesh.ops.delete(bm, geom=gone, context='VERTS')
        for v in bm.verts: v.co.x -= d * GAP
        bm.to_mesh(c.data); bm.free(); out.append(c)
    bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.object.select_all(action='DESELECT')
    for c in out: c.select_set(True)
    glb = os.path.join(kit.ASSETS, u.slug + '.glb')
    bpy.ops.export_scene.gltf(filepath=glb, export_format='GLB', use_selection=True, export_animations=False, export_skins=False, export_image_format='NONE', export_apply=False)
    # the painting goes beside it, so that Godot can compress it for the graphics card (a 2048 one is 16 MB as it is, 3 MB compressed)
    st = u.scn.render.image_settings; st.file_format = 'JPEG'; st.quality = 90; u.scn.view_settings.view_transform = 'Standard'
    img.save_render(os.path.join(kit.ASSETS, u.slug + '.jpg'), scene=u.scn)
    with open(os.path.join(kit.ASSETS, 'meta', u.slug + '.json'), 'w') as f: json.dump(meta, f)
    print('TOWER', lv, os.path.getsize(glb), 'bytes', flush=True)


def picture(u):
    scn = u.scn
    for name, m in u.MATS.items():
        nt = m.node_tree; bs = nt.nodes.get('Principled BSDF'); h = u.PAINT[name][0]
        if u.PAINT[name][1] == 'cloth': h = '#3d6fd6'
        bs.inputs['Base Color'].default_value = hexc(h); bs.inputs['Roughness'].default_value = 1
        if u.PAINT[name][1] == 'glow': bs.inputs['Emission Color'].default_value = hexc(h); bs.inputs['Emission Strength'].default_value = 1
    # each stands turned so its front left corner looks at us, as the enemy's does in the game
    for d, o in enumerate(u.parts): o.data.transform(Matrix.Translation((d * 7.0, 0, 0)) @ Matrix.Rotation(-PI / 4, 4, 'Z'))
    w = bpy.data.worlds.new('w'); scn.world = w; w.node_tree.nodes['Background'].inputs[0].default_value = (0.55, 0.6, 0.7, 1)
    sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sun.data.energy = 3; sun.rotation_euler = (0.7, 0.2, 0.6); scn.collection.objects.link(sun)
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); scn.collection.objects.link(cam); scn.camera = cam
    cam.data.type = 'ORTHO'; cam.data.ortho_scale = 46; cam.data.clip_end = 500
    scn.render.engine = 'CYCLES'; scn.cycles.device = 'CPU'; scn.cycles.samples = 12; scn.view_settings.view_transform = 'Standard'
    kit._threads(scn); scn.render.resolution_x = 2000; scn.render.resolution_y = 570
    e = math.radians(38); tgt = Vector((17.5, 0, 5.0))
    cam.location = tgt + Vector((0, -math.cos(e), math.sin(e))) * 100; cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
    scn.render.filepath = os.path.join(u.work, 'quick.png'); bpy.ops.render.render(write_still=True)
    print('PICTURE', scn.render.filepath)


if __name__ == '__main__':
    q = '--quick' in sys.argv
    for a in sys.argv[1:]:
        if a.isdigit(): make(int(a), q)
