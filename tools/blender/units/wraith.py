# Wraith: a hooded, legless ghost of the undead in a long dark purple robe that ends in trailing tatters. Its face is
# a black void with two glowing eyes; a team cloth collar, a team tabard down the front, team tatters in the hem, and
# wide ragged team sleeves that hang from its arms like wings. Bony claws reach from the sleeves, broken manacles and
# chains on the wrists. It drifts, rakes with both claws, and dies by fading: it shrinks and rises until it is gone.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from mathutils import Vector

PAINT = {
    'ghost':  ('#463d62', 'fabric'),
    'ghostD': ('#2b2541', 'fabric'),
    'void':   ('#0e0b16', 'fabric'),
    'team':   ('#e9e5df', 'cloth'),
    'teamD':  ('#c9c3bb', 'cloth'),
    'claw':   ('#cfd3dc', 'bone'),
    'iron':   ('#5f6370', 'metal'),
    'eye':    ('#f1ecff', 'glow'),
    'glow':   ('#e6dcff', 'glow'),
}

BZ = 1.95
BONES = {
    'root':   (None,     (0, 0, 0)),
    'body':   ('root',   (0, 0.0, BZ)),
    'head':   ('body',   (0, 0.0, BZ + 0.3)),
    'skirt':  ('body',   (0, 0.04, BZ - 0.18)),
    'rag_F':  ('skirt',  (0, -0.15, BZ - 1.29)),
    'rag_R':  ('skirt',  (-0.53, 0.35, BZ - 1.13)),
    'rag_L':  ('skirt',  (0.53, 0.35, BZ - 1.13)),
    'rag_B':  ('skirt',  (0, 0.85, BZ - 0.96)),
    'wing_R': ('body',   (-0.3, 0.0, BZ + 0.14)),
    'wtip_R': ('wing_R', (-0.74, 0.02, BZ + 0.1)),
    'hand_R': ('wtip_R', (-1.1, -0.02, BZ + 0.04)),
    'wing_L': ('body',   (0.3, 0.0, BZ + 0.14)),
    'wtip_L': ('wing_L', (0.74, 0.02, BZ + 0.1)),
    'hand_L': ('wtip_L', (1.1, -0.02, BZ + 0.04)),
}

def fan(u, mat, bone, c, pts, facing, solid=0.025):
    """A cloth panel: a fan of triangles from c through the points, normals turned toward `facing`."""
    verts = [tuple(c)] + [tuple(p) for p in pts]
    faces = []
    for i in range(len(pts) - 1):
        a, b = Vector(pts[i]) - Vector(c), Vector(pts[i + 1]) - Vector(c)
        faces.append([0, i + 1, i + 2] if a.cross(b).dot(Vector(facing)) > 0 else [0, i + 2, i + 1])
    return u.poly(mat, bone, verts, faces, solid=solid, smooth=True)

def build(u):
    H = u.H
    V = Vector
    B = H['body']
    # ---- robe: a flared bell that trails back as it floats, dark inside
    Sk = H['skirt']
    prof = [(0.22, 0.0), (0.3, -0.18), (0.36, -0.45), (0.44, -0.75), (0.54, -0.98), (0.58, -1.04), (0.5, -1.02), (0.3, -0.92), (0.0, -0.85)]
    u.lathe('ghost', 'skirt', prof, Sk, rot=(0.32, 0, 0), n=16)
    # team tabard down the front with a ragged hem, and a dark cord belt
    tab = [(-0.17, 0.0), (0.17, 0.0), (0.2, -0.62), (0.13, -0.76), (0.06, -0.66), (0.0, -0.84), (-0.07, -0.68), (-0.14, -0.78), (-0.2, -0.62)]
    u.plate('team', 'skirt', tab, Sk + V((0, -0.26, -0.05)), rot=(0.05, 0, 0), thick=0.03)
    u.plate('teamD', 'skirt', [(x * 0.55, z * 0.9) for x, z in tab], Sk + V((0, -0.285, -0.06)), rot=(0.05, 0, 0), thick=0.02)
    u.torus('ghostD', 'skirt', 0.3, 0.035, Sk + V((0, 0.0, -0.12)), rot=(0.25, 0, 0), seg=18, rseg=5)
    # tatters around the hem: long torn strips, every other one team cloth
    from mathutils import Matrix
    tilt = Matrix.Rotation(0.32, 3, 'X')
    rag = [(-0.11, 0.06), (0.11, 0.06), (0.08, -0.18), (0.02, -0.46), (-0.02, -0.3), (-0.06, -0.38), (-0.09, -0.16)]
    for i in range(10):
        a = 0.75 + (2 * math.pi - 1.5) * i / 9  # round the sides and back; the front is the tabard's
        p = Sk + tilt @ V((0.55 * math.sin(a), -0.55 * math.cos(a), -1.0))
        bone = 'rag_B' if math.cos(a) < -0.75 else 'rag_R' if math.sin(a) < 0 else 'rag_L'
        if math.cos(a) > 0.6: bone = 'rag_F'
        sc = 0.9 + 0.35 * ((i * 7) % 3) / 2
        u.plate('team' if i % 2 else 'ghostD', bone, [(px * 1.1, pz * sc) for px, pz in (rag if i % 3 else [(-x, z) for x, z in rag])], p, rot=(-0.3, 0.15 * math.sin(i * 2.3), a), thick=0.02)
    # ---- chest, shoulders and a ragged mantle
    u.ball('ghost', 'body', 0.3, B + V((0, 0.02, -0.02)), scale=(1.25, 0.9, 0.95), seg=14, rings=9)
    for sx in (-1, 1):
        u.ball('ghost', 'body', 0.16, B + V((0.26 * sx, 0.0, 0.12)), scale=(1.1, 1.0, 0.9), seg=10, rings=7)
    u.lathe('ghostD', 'body', [(0.16, 0.22), (0.3, 0.14), (0.42, 0.0), (0.47, -0.12), (0.4, -0.1)], B + V((0, 0.03, 0.06)), n=14)
    for i in range(8):
        a = i / 8 * 2 * math.pi + 0.2
        p = B + V((0.44 * math.sin(a), 0.03 - 0.44 * math.cos(a) * 0.95, -0.06))
        u.spike('ghostD', 'body', p + V((0, 0, 0.04)), p + V((0.06 * math.sin(a), -0.06 * math.cos(a), -0.2)), 0.07, n=4)
    # team collar
    u.torus('team', 'body', 0.2, 0.05, B + V((0, 0.0, 0.22)), rot=(0.15, 0, 0), seg=18, rseg=6)
    # ---- hood: a deep cowl with a pointed tip trailing back, a void for a face and two burning eyes
    Hd = H['head']
    u.ball('ghost', 'head', 0.3, Hd + V((0, 0.12, 0.16)), scale=(0.95, 1.08, 1.12), seg=16, rings=10)
    u.ball('ghost', 'head', 0.2, Hd + V((0, 0.2, 0.3)), scale=(0.9, 1.1, 1.0), seg=10, rings=7)
    u.limb('ghost', 'head', Hd + V((0, 0.26, 0.34)), Hd + V((0, 0.48, 0.24)), 0.17, 0.1, n=9)  # the cowl flops back
    u.limb('ghost', 'head', Hd + V((0, 0.48, 0.24)), Hd + V((0, 0.56, -0.02)), 0.1, 0.02, n=8)
    u.ball('void', 'head', 0.22, Hd + V((0, -0.1, 0.13)), scale=(0.92, 0.6, 1.12), seg=12, rings=8)
    u.torus('ghostD', 'head', 0.21, 0.05, Hd + V((0, -0.21, 0.13)), rot=(math.pi / 2 - 0.25, 0, 0), seg=18, rseg=6)
    u.ball('ghostD', 'head', 0.07, Hd + V((0, -0.22, 0.34)), scale=(1.8, 0.6, 0.5), seg=8, rings=5)  # brow fold
    for sx in (-1, 1):
        u.ball('eye', 'head', 0.06, Hd + V((0.082 * sx, -0.225, 0.13)), scale=(1.4, 0.45, 0.34), rot=(0, 0.5 * sx, -0.3 * sx), seg=8, rings=5)
    u.ball('glow', 'head', 0.03, Hd + V((0, -0.24, -0.04)), scale=(1.6, 0.4, 0.35), seg=6, rings=4)  # a faint shriek
    # ---- arms: sleeves that widen toward the hands, wide ragged team sleeve cloth hanging from them like wings
    for sx in (-1, 1):
        wb, wt, hd = ('wing_R', 'wtip_R', 'hand_R') if sx < 0 else ('wing_L', 'wtip_L', 'hand_L')
        r0, r1, r2 = H[wb], H[wt], H[hd]
        X = lambda x, y, z: V((x * sx, y, z))
        u.limb('ghost', wb, r0, r1, 0.11, 0.13, n=9)
        u.ball('ghost', wt, 0.12, r1, seg=8, rings=6)
        u.limb('ghost', wt, r1, r2 + X(-0.04, 0, 0), 0.12, 0.17, n=10)
        u.torus('ghostD', wt, 0.165, 0.03, r2 + X(-0.04, 0, 0), rot=(0, math.pi / 2, 0), seg=14, rseg=5)
        # hanging sleeve cloth, built swung out by OUT so it falls straight down while the arms hang at rest
        OUT = 0.32
        def hang(x, back, down, z0=r0.z):
            down *= 1.25; back *= 1.2
            return V((x * sx + sx * down * math.sin(OUT), back, z0 - down * math.cos(OUT)))
        up = [hang(0.18, -0.06, -0.06), hang(0.76, -0.04, -0.02), hang(0.78, 0.26, 0.5), hang(0.66, 0.2, 0.36), hang(0.56, 0.28, 0.62),
              hang(0.44, 0.22, 0.44), hang(0.32, 0.28, 0.56), hang(0.2, 0.18, 0.3)]
        fan(u, 'team', wb, hang(0.45, 0.06, 0.12), up + [up[0]], (0, -1, 0))
        lo = [hang(0.66, -0.05, 0.0), hang(1.06, -0.06, 0.08), hang(1.12, 0.16, 0.6), hang(1.0, 0.22, 0.44), hang(0.92, 0.3, 0.8),
              hang(0.82, 0.24, 0.54), hang(0.72, 0.3, 0.68), hang(0.66, 0.18, 0.3)]
        fan(u, 'team', wt, hang(0.88, 0.06, 0.16), lo + [lo[0]], (0, -1, 0))
        lin = [hang(0.3, 0.08, 0.05), hang(1.0, 0.08, 0.1), hang(0.98, 0.34, 0.92), hang(0.84, 0.3, 0.64), hang(0.7, 0.38, 0.98), hang(0.58, 0.3, 0.62), hang(0.42, 0.34, 0.8), hang(0.3, 0.22, 0.42)]
        fan(u, 'ghostD', wt, hang(0.66, 0.16, 0.22), lin + [lin[0]], (0, -1, 0))
        # a broken manacle and a dangling chain
        u.torus('iron', wt, 0.12, 0.028, r1.lerp(r2, 0.55), rot=(0, math.pi / 2, 0), seg=12, rseg=4)
        for k in range(3):
            p = r1.lerp(r2, 0.55) + X(0.02 * k, 0.02, -0.14 - 0.075 * k)
            u.torus('iron', wt, 0.035, 0.012, p, rot=(0, math.pi / 2 * (k % 2), 0), seg=8, rseg=4)
        # a bony claw: long fingers and a thumb, reaching forward and down
        u.ball('claw', hd, 0.07, r2 + X(0.04, -0.02, -0.02), scale=(1.1, 1.0, 0.7), seg=8, rings=6)
        for k, (dy, dz) in enumerate(((-0.14, -0.05), (-0.11, -0.12), (-0.06, -0.17), (0.0, -0.18))):
            a = r2 + X(0.07, -0.04 + dy * 0.25, -0.03)
            m = a + X(0.1, dy, dz)
            u.limb('claw', hd, a, m, 0.022, 0.018, n=5)
            u.spike('claw', hd, m, m + X(0.02, dy * 0.6 - 0.02, dz * 0.7 - 0.04), 0.018, n=4)
        u.spike('claw', hd, r2 + X(0.02, -0.06, 0.0), r2 + X(0.06, -0.18, 0.06), 0.02, n=4)


# ---------- animation ----------
def sleeves(dr, tip=0.0, fwd=0.0, tfwd=0.0):
    """dr > 0 lets the arms hang down; fwd > 0 swings them forward."""
    return {'wing_R': R(0, -dr, fwd), 'wing_L': R(0, dr, -fwd), 'wtip_R': R(0, -tip, tfwd), 'wtip_L': R(0, tip, -tfwd),
            'hand_R': R(0.3), 'hand_L': R(0.3)}

def drift(t, lean=0.08, speed=0.0):
    """A floating pose at phase t (radians): a slow bob, sleeves and tatters rippling with a lag."""
    bob = math.sin(t) * 0.1
    rip = math.sin(2 * t - 1)
    dr = 0.3 + 0.1 * math.sin(t + 0.6) + 0.12 * speed
    rag = lambda ph, amp: R(0.08 * math.sin(2 * t - ph) + 0.35 * speed + 0.06 * speed * math.sin(4 * t - ph), 0, amp * math.sin(t - ph))
    return merge(sleeves(dr, 0.25 + 0.15 * rip, -0.25 * speed, -0.2 * speed), {
        'body': {'l': (0, 0, bob), 'r': (lean + 0.05 * math.sin(t - 0.8), 0, 0.1 * math.sin(t + 0.3) * (1 - speed))},
        'head': R(-lean * 0.5 + 0.06 * math.sin(t - 1.4), 0, 0.12 * math.sin(t + 0.4)),
        'skirt': R(0.06 * math.sin(t - 1.2) + 0.25 * speed, 0, 0.05 * math.sin(t - 0.9)),
        'rag_F': rag(1.6, 0.1), 'rag_R': rag(2.2, 0.15), 'rag_L': rag(2.6, 0.15), 'rag_B': rag(3.0, 0.2),
        'wtip_R': R(0.1 * rip, 0, 0), 'wtip_L': R(0.1 * rip, 0, 0),
    })

def act_idle(u):
    n = 48
    for f in range(0, n + 1, 2):
        u.key(f, drift(2 * math.pi * f / n))

def act_walk(u):
    n = 24
    for f in range(0, n + 1, 2):
        u.key(f, drift(2 * math.pi * f / n, lean=0.3, speed=1.0))

def act_attack(u):
    base = drift(0)
    # rise and spread the arms wide, head thrown back in a shriek
    rear = merge(sleeves(-0.35, -0.3, -0.5, -0.4), {'body': {'l': (0, 0.12, 0.28), 'r': (-0.3, 0, 0)}, 'head': R(-0.45), 'skirt': R(-0.2),
        'rag_F': R(-0.2), 'rag_B': R(-0.1), 'rag_R': R(0, 0, 0.2), 'rag_L': R(0, 0, -0.2), 'hand_R': R(-0.4), 'hand_L': R(-0.4)})
    # lunge: both claws rake down and across in front of it
    rake = merge(sleeves(0.3, 0.25, 1.1, 0.5), {'body': {'l': (0, -0.35, -0.15), 'r': (0.4, 0, 0)}, 'head': R(0.25), 'skirt': R(0.35),
        'rag_F': R(0.4), 'rag_B': R(0.5), 'rag_R': R(0.4, 0, -0.2), 'rag_L': R(0.4, 0, 0.2), 'hand_R': R(0.9), 'hand_L': R(0.9)})
    follow = merge(sleeves(0.75, 0.5, 1.3, 0.8), {'body': {'l': (0, -0.3, -0.18), 'r': (0.45, 0, 0)}, 'head': R(0.3), 'skirt': R(0.45),
        'rag_F': R(0.5), 'rag_B': R(0.7), 'rag_R': R(0.5), 'rag_L': R(0.5), 'hand_R': R(1.1), 'hand_L': R(1.1)})
    settle = drift(1.0)
    for f, p in ((0, base), (7, rear), (10, rake), (14, follow), (20, settle), (24, base)): u.key(f, p)
    u.linear_at(7)

def act_die(u):
    # it shrieks upward with its sleeves flailing, then dwindles and drifts up until it is gone
    def pose(f):
        D = f / 24.0  # seconds
        rise = 1 - (1 - min(1, D / 0.4)) ** 2
        k = max(0.0, min(1.0, (D - 0.3) / 1.0)); fade = k * k * (3 - 2 * k)
        flail = math.sin(D * 14) * (1 - min(1, D / 1.1))
        s = 1 - 0.99 * fade
        p = merge(sleeves(0.55 - 0.9 * rise + 0.4 * flail, 0.25 - 0.4 * rise + 0.3 * flail, 0.2 * flail), {
            'body': {'l': (0, 0.05 * fade, 0.45 * rise + 0.6 * fade), 'r': (-0.4 * rise + 0.2 * fade, 0, 3.0 * fade), 's': (s, s, s)},
            'head': R(-0.5 * rise), 'skirt': R(-0.2 * rise + 0.2 * flail, 0, 0.3 * fade),
            'rag_F': R(-0.3 * rise + 0.3 * flail), 'rag_B': R(0.4 * flail), 'rag_R': R(0, 0, 0.4 * flail), 'rag_L': R(0, 0, -0.4 * flail)})
        return p
    for f in list(range(0, 36, 2)) + [36, 42, 48]:
        u.key(f, pose(f))


if __name__ == '__main__':
    u = Unit('wraith', BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('die', act_die, False)],
             frames={'walk': [0, 4, 8, 12, 16, 20], 'attack': [0, 5, 7, 10, 14, 20], 'die': [2, 8, 14, 20, 26, 34]},
             preview_target=(0, 0, 1.4))
