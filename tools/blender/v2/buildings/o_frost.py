# Frostfang Kennels (Orcs, Frost, spawner of Frost Wolves; Bronze, ..# / ###): a row of three hide-roofed dens under snow and
# crossed tusks, each bigger than the last, wolves looking out of their bone-arched mouths, and behind the biggest an ice
# crag where the great frost wolf stands and howls. A war banner between the dens, gnawed bones and a chain stake in front.
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R
from shape import Shape, rings_out
from mathutils import Vector
import bo_parts as bp
import run_parts as rp

ID = 'o_frost'
T = Shape(ID)
WL, TURN, WS = (0.99, 0.44, 0.59), -0.8, 1.13      # the great wolf: where it stands, which way it looks, its size
YF, YB = -0.62, -0.07                                # the dens' front and back
DENS = ((-0.95, 0.9, 0.62), (0.0, 0.96, 0.72), (0.95, 0.9, 0.84))   # middle x, width, height
EXTRA = {'wfur': ('#d3deea', 'fur'), 'wfurD': ('#8ea4bb', 'fur'), 'snow': ('#eef3f6', 'leather'), 'rime': ('#97a3ab', 'stone'), 'iceB': ('#8fb9d6', 'stone')}

def wp(x, y, z):
    c, s = math.cos(TURN), math.sin(TURN)
    return (WL[0] + (x * c - y * s) * WS, WL[1] + (x * s + y * c) * WS, WL[2] + z * WS)

BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)), 'pole': ('body', (-0.48, -0.12, 0)), 'flag': ('body', (-0.48, -0.1, 1.16)),
         'wolf': ('body', WL), 'whead': ('wolf', wp(0, -0.24, 0.62)), 'pup': ('body', (0.0, -0.66, 0.14)), 'pup2': ('body', (0.95, -0.6, 0.15))}

def head(u, bone, x, y, z, s, up=0.0, jaw=0.0):
    """A wolf's head looking along -Y, its nose lifted by `up` radians, its jaw open by `jaw`."""
    m = rp.mark(u)
    u.ball('wfur', bone, 0.1, (0, 0, 0), scale=(1.0, 1.05, 0.92), seg=9, rings=6)
    u.limb('wfur', bone, (0, -0.06, -0.005), (0, -0.22, -0.02), 0.06, 0.036, n=7)
    k = rp.mark(u); u.limb('wfurD', bone, (0, -0.05, -0.05), (0, -0.19, -0.055), 0.042, 0.02, n=6); rp.xf(u, k, tilt=(jaw, 0), about=(0, -0.04, -0.04))
    u.ball('black', bone, 0.026, (0, -0.225, -0.008), seg=5, rings=3)
    for sx in (-1, 1):
        u.spike('wfurD', bone, (sx * 0.055, 0.02, 0.06), (sx * 0.085, 0.035, 0.2), 0.042, 4)
        u.ball('glow', bone, 0.023, (sx * 0.05, -0.085, 0.03), seg=5, rings=3)
        u.spike('wfur', bone, (sx * 0.07, 0.0, -0.03), (sx * 0.15, 0.07, -0.08), 0.05, 5)
        u.spike('bone', bone, (sx * 0.022, -0.19, -0.03), (sx * 0.022, -0.195, -0.075), 0.01, 4)
    rp.xf(u, m, loc=(x, y, z), scale=s, tilt=(-up, 0))

def great_wolf(u):
    m = rp.mark(u); b = 'wolf'       # its own bone, so the light copy keeps it
    # body from the haunches to the raised chest and neck
    bp.sweep(u, 'wfur', b, [(0, 0.33, 0.38), (0, 0.25, 0.42), (0, 0.08, 0.41), (0, -0.1, 0.45), (0, -0.2, 0.55), (0, -0.25, 0.68)], [0.05, 0.125, 0.115, 0.16, 0.135, 0.085], n=8)
    for sx in (-1, 1):
        u.ball('wfur', b, 1.0, (sx * 0.085, 0.24, 0.35), scale=(0.075, 0.11, 0.14), rot=(0.2, 0, 0), seg=8, rings=6)
        bp.sweep(u, 'wfurD', b, [(sx * 0.1, 0.2, 0.28), (sx * 0.105, 0.28, 0.15), (sx * 0.105, 0.24, 0.03)], [0.055, 0.038, 0.036], n=6)
        bp.sweep(u, 'wfurD', b, [(sx * 0.1, -0.12, 0.4), (sx * 0.1, -0.15, 0.2), (sx * 0.1, -0.17, 0.03)], [0.065, 0.045, 0.036], n=6)
        for y in (0.21, -0.2): u.ball('wfur', b, 1.0, (sx * 0.105, y, 0.028), scale=(0.05, 0.07, 0.032), seg=6, rings=3)
    # shaggy ruff and back, team collar, ice bristles, brush tail
    tuf = []
    for i in range(9):
        a = i / 9 * 2 * math.pi; r = 0.12
        tuf.append(((math.cos(a) * r, -0.23 + math.sin(a) * r * 0.5, 0.6 - math.sin(a) * 0.05), (math.cos(a) * 0.55, math.sin(a) * 0.45 + 0.15, -1), (math.cos(a), math.sin(a) - 0.2, 0.4), 0.2, 0.13))
    for t in tuf: rp.blades(u, 'wfurD' if t[0][1] > -0.2 else 'wfur', b, [t])
    k = rp.mark(u); u.torus('team', b, 0.115, 0.038, (0, 0, 0), seg=9, rseg=4); u.plate('team', b, [(-0.09, 0), (0.09, 0), (0, -0.2)], (0, -0.13, -0.0), rot=(0.25, 0, 0), thick=0.03); rp.xf(u, k, loc=(0, -0.235, 0.61), tilt=(-0.35, 0))
    for i in range(5):
        y = -0.12 + i * 0.095; z = (0.6, 0.55, 0.52, 0.53, 0.52)[i]
        for sx in (-1, 1): u.spike('ice', b, (sx * 0.035, y, z - 0.03), (sx * 0.075, y + 0.1, z + 0.12), 0.034, 5)
    bp.sweep(u, 'wfur', b, [(0, 0.32, 0.4), (0, 0.43, 0.42), (0, 0.52, 0.34), (0, 0.58, 0.2)], [0.04, 0.075, 0.07, 0.0], n=7)
    head(u, 'whead', 0, -0.29, 0.76, 1.12, up=0.95, jaw=0.35)
    rp.xf(u, m, turn=TURN, loc=WL, scale=WS)

def stone(u, x, y, z, r, h, a, mat='rockD', top=0.82, tilt=(0, 0)):
    u.cyl(mat, 'body', r, r * top, h, (x, y, z + h / 2), rot=(tilt[0], tilt[1], a), n=7, bevel=0.025)

def crystal(u, x, y, z, dx, dy, h, r, m='ice'):
    p = Vector((x, y, z)); d = Vector((dx, dy, h)); q = p + d * 0.68
    u.limb(m, 'body', tuple(p), tuple(q), r * 0.85, r, n=5, smooth=False); u.spike(m, 'body', tuple(q), tuple(p + d), r, 5)

def crag(u):
    stone(u, 1.0, 0.44, 0.0, 0.47, 0.3, 0.2, 'rockD', 0.9)
    stone(u, 1.04, 0.46, 0.26, 0.4, 0.3, 0.8, 'rock', 0.88)
    stone(u, 0.72, 0.36, 0.2, 0.17, 0.2, 0.3, 'rock', 0.8)
    u.ball('snow', 'body', 1.0, (1.04, 0.48, 0.55), scale=(0.35, 0.33, 0.055), seg=10, rings=5)
    u.ball('snow', 'body', 1.0, (0.72, 0.36, 0.4), scale=(0.15, 0.15, 0.045), seg=8, rings=4)
    for x, y, dx, dy, h, r, m in ((0.66, 0.7, -0.06, 0.04, 0.72, 0.085, 'ice'), (0.78, 0.82, 0.0, 0.03, 0.5, 0.07, 'glow'), (0.62, 0.55, -0.05, 0.0, 0.42, 0.06, 'iceB'), (1.36, 0.66, 0.04, 0.0, 0.6, 0.075, 'ice'),
                                  (1.38, 0.5, 0.02, -0.02, 0.4, 0.06, 'glow'), (1.2, 0.86, 0.02, 0.0, 0.4, 0.065, 'iceB'), (0.62, 0.2, -0.04, -0.02, 0.3, 0.055, 'glow')): crystal(u, x, y, 0.0, dx, dy, h, r, m)
    bp.icicles(u, (0.68, 0.8, 0.5), (1.3, 0.84, 0.5), 5, 0.18, seed=8)

def den(u, i, cx, w, h):
    """An A-frame den, its ridge running front to back."""
    rnd = random.Random(i + 4); hw = w / 2; z0 = 0.05; yb = YB if i < 2 else 0.12
    slope = Vector((hw, 0, h - z0)).normalized()
    # log gables, front and back
    for y in (YF + 0.07, yb - 0.05): u.plate('wood', 'body', [(-hw + 0.03, 0.03), (hw - 0.03, 0.03), (0.02, h - 0.02), (-0.02, h - 0.02)], (cx, y, 0), thick=0.07, bevel=0)
    for k in range(3):
        z = 0.09 + k * 0.17; q = hw * (1 - z / h) - 0.02
        u.limb('bark', 'body', (cx - q, YF + 0.03, z), (cx + q, YF + 0.03, z), 0.05, n=5)
        if k == 0: u.limb('bark', 'body', (cx - q, yb, 0.2), (cx + q, yb, 0.2), 0.05, n=5)
    # hide slopes with ragged hems, snow lying on them
    for sx in (-1, 1):
        n = 6; hem = [(cx + sx * hw * (1 - (0.0 if j % 2 else 0.1)), YF + (yb - YF) * j / n, z0 + (h - z0) * (0.0 if j % 2 else 0.1)) for j in range(n + 1)]
        u.poly(('hide', 'hideD', 'hide')[i], 'body', [(cx, YF, h), (cx, yb, h)] + list(reversed(hem)), solid=0.045)
        lift = Vector((sx * (h - z0), 0, hw)).normalized() * 0.035
        f = [0.62, 0.4, 0.68, 0.45, 0.74, 0.5] if sx < 0 else [0.45, 0.72, 0.42, 0.6, 0.36, 0.66]
        low = [(cx + sx * hw * f[j], YF + 0.05 + (yb - YF - 0.1) * j / 5, h - (h - z0) * f[j]) for j in range(6)]
        pts = [(cx, YF + 0.04, h), (cx, yb - 0.04, h)] + list(reversed(low))
        u.poly('snow', 'body', [tuple(Vector(p) + lift) for p in pts], solid=0.05)
    u.limb('woodD', 'body', (cx, YF - 0.06, h + 0.035), (cx, yb + 0.05, h + 0.035), 0.045, n=5)
    # crossed tusks over the front, plain poles at the back
    for sx in (-1, 1):
        b = (cx + sx * (hw - 0.03), YF - 0.02, 0.05); t = (cx - sx * 0.17, YF - 0.03, h + 0.24)
        bp.sweep(u, 'bone', 'body', bp.arc_pts(b, t, (sx * 0.05, 0, 0.04), 5), [0.05, 0.052, 0.048, 0.042, 0.03, 0.0], n=6)
        u.limb('woodD', 'body', (cx + sx * (hw - 0.05), yb + 0.0, 0.06), (cx - sx * 0.12, yb + 0.0, h + 0.15), 0.044, n=4)
        a = Vector((cx + sx * (hw - 0.09), YF - 0.0, 0.16)); e = Vector((cx + sx * 0.05, YF - 0.0, h - 0.05))
        for f, l in ((0.3, 0.13), (0.62, 0.17)): p = a.lerp(e, f); u.spike('ice', 'body', tuple(p + Vector((0, -0.02, 0.02))), tuple(p - Vector((0, 0.02, l))), 0.034, 4)
    # the mouth: a bone arch round the dark
    mw, mh = (0.17, 0.36) if i == 0 else (0.2, 0.42); y = YF - 0.03
    arc = [(cx - mw, 0.03)] + [(cx - mw * math.cos(math.pi * j / 7), mh - mw + mw * math.sin(math.pi * j / 7)) for j in range(8)] + [(cx + mw, 0.03)]
    u.poly('black', 'body', [(x, y, z) for x, z in arc], solid=0.03)
    bp.sweep(u, 'bone', 'body', [(x, y - 0.015, z) for x, z in arc], [0.042] * len(arc), n=4)
    for j in (2, 4, 6): x, z = arc[j + (0 if j < 5 else 0)]; u.spike('bone', 'body', (x, y - 0.02, z), (cx + (x - cx) * 0.75, y - 0.03, z - 0.09), 0.024, 4)

def dens(u):
    for i, (cx, w, h) in enumerate(DENS): den(u, i, cx, w, h)
    # snow banked in the valleys between them
    for x, z in ((-0.475, 0.06), (0.475, 0.08)): u.ball('snow', 'body', 1.0, (x, (YF + YB) / 2 - 0.02, z), scale=(0.14, 0.3, 0.12), seg=8, rings=5)
    # who lives there: eyes in the first, a wolf lying in the mouth of the middle one, another peering out of the big one
    for sx in (-1, 1): u.ball('glow', 'body', 0.026, (-0.95 + sx * 0.055, YF - 0.05, 0.17), scale=(1, 0.5, 0.7), seg=6, rings=4)
    u.ball('wfurD', 'body', 1.0, (0, -0.62, 0.12), scale=(0.13, 0.14, 0.1), seg=8, rings=5)
    head(u, 'pup', 0, -0.68, 0.2, 1.0, up=0.05)
    for sx in (-1, 1): u.limb('wfur', 'body', (sx * 0.1, -0.64, 0.06), (sx * 0.1, -0.83, 0.045), 0.045, 0.04, n=6); u.ball('wfurD', 'body', 0.048, (sx * 0.1, -0.84, 0.045), scale=(1, 1.2, 0.8), seg=6, rings=4)
    head(u, 'pup2', 0.95, -0.62, 0.19, 0.95, up=-0.1)
    bp.skull_lite(u, 0.95, YF - 0.07, 0.66, 1.45, eyes='black')

def yard(u):
    T.floor(u, 'rime', z=0.035, bevel=0)
    for (x, y, a, b) in ((-0.5, -0.78, 0.2, 0.1), (0.5, -0.76, 0.22, 0.12), (1.32, -0.76, 0.12, 0.11)): u.ball('snow', 'body', 1.0, (x, y, 0.03), scale=(a, b, 0.05), seg=7, rings=4)
    # gnawed bones, a feeding skull, the chain stake
    for (x, y, a, l) in ((-0.5, -0.8, 0.4, 0.11), (0.42, -0.8, 0.2, 0.11)):
        dx, dy = math.cos(a) * l, math.sin(a) * l; u.limb('bone', 'body', (x - dx, y - dy, 0.09), (x + dx, y + dy, 0.09), 0.03, n=5)
        for s in (-1, 1): u.ball('bone', 'body', 0.05, (x + s * dx, y + s * dy, 0.09), seg=6, rings=3)
    bp.stake(u, 0.62, -0.72, 0.4, 0.045, (0.03, -0.03)); u.torus('iron', 'body', 0.065, 0.024, (0.63, -0.77, 0.2), rot=(1.2, 0, 0.3), seg=8, rseg=4)
    for (x, y, dx, h, r, m) in ((1.36, -0.82, 0.03, 0.34, 0.055, 'glow'), (1.28, -0.86, -0.03, 0.22, 0.045, 'ice'), (-1.38, -0.08 - 0.05, -0.0, 0.3, 0.05, 'glow'), (-1.33, -0.2, 0.0, 0.2, 0.04, 'ice')): crystal(u, x, y, 0.02, dx, 0, h, r, m)
    bp.banner_lite(u, (-0.48, -0.12, 0.0), 1.24, 0.34, 0.5)

def build(u):
    rings_out(u)
    yard(u); dens(u); crag(u); great_wolf(u)

def act_idle(u):
    for f, a, h in ((0, 0.0, 0.0), (24, 0.14, -0.12), (48, 0.0, 0.0)):
        u.key(f, {'flag': R(0, 0, a), 'whead': R(h, 0, 0), 'pup': R(-h * 0.6, 0, h * 1.5), 'pup2': R(0, 0, -h * 1.2)})

if __name__ == '__main__':
    u = Unit(ID, BONES, {**bp.PAINT, **EXTRA})
    u.shape = T
    build(u)
    u.finish([('idle', act_idle, True)], ortho=4.4)
