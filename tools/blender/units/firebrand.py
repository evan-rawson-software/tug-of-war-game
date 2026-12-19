# Firebrand: a stout dwarf flame-gunner. A broad ruddy face under a horned iron helm with brass goggles pushed up on
# the brow, a great soot-black beard with gold-ringed braids, heavy iron plate over a team surcoat and a sooty leather
# apron, and on his back a riveted copper fuel tank with a pressure gauge and a smoking chimney. He carries the
# flame gun in both fists: a leather bellows at the stock, a brass barrel banded in iron and a dragon-mouth nozzle with
# a pilot flame. Attack: he braces, levels the gun and pumps out a roaring jet of fire. The jet leaves from the
# nozzle's 'flash' bone.
import os, sys, math
import bpy
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from mathutils import Vector
from races import dwarf_head, curve, bez

V = Vector
PAINT = {
    'steel':    ('#8d96a3', 'metal'),
    'steelD':   ('#565e6b', 'metal'),
    'iron':     ('#5f636c', 'metal'),
    'ironD':    ('#3d4048', 'metal'),
    'gold':     ('#d8a243', 'gold'),
    'copper':   ('#c06a38', 'gold'),     # the fuel tank and gun barrel
    'copperD':  ('#8a4626', 'gold'),
    'fire':     ('#e8763a', 'metal'),    # the element trim (Fire)
    'fireC':    ('#e07a3c', 'fabric'),
    'team':     ('#e9e5df', 'cloth'),
    'teamD':    ('#c9c3bb', 'cloth'),
    'leather':  ('#7a5034', 'leather'),
    'leatherD': ('#4a3021', 'leather'),
    'apron':    ('#3e2c22', 'leather'),
    'dark':     ('#332d36', 'leather'),
    'skin':     ('#e6a682', 'skin'),
    'beard':    ('#4a3c37', 'fur'),       # a great soot-black beard, singed
    'beardD':   ('#30282a', 'fur'),
    'horn':     ('#e6dac0', 'bone'),
    'black':    ('#1f1b24', 'fabric'),
    'glass':    ('#ffd890', 'glow'),
    'glow':     ('#fff0c8', 'glow'),
}

BONES = {
    'root':    (None,      (0, 0, 0)),
    'hips':    ('root',    (0, 0, 0.62)),
    'spine':   ('hips',    (0, 0, 0.72)),
    'chest':   ('spine',   (0, 0, 0.88)),
    'head':    ('chest',   (0, -0.05, 1.17)),
    'beard':   ('head',    (0, -0.22, 1.13)),
    'arm_R':   ('chest',   (-0.37, 0, 1.03)),
    'fore_R':  ('arm_R',   (-0.41, 0, 0.78)),
    'hand_R':  ('fore_R',  (-0.42, -0.03, 0.53)),
    'gun':     ('hand_R',  (-0.42, -0.05, 0.46)),
    'flash':   ('gun',     (-0.42, -0.05, 1.3)),
    'fire':    ('flash',   (-0.42, -0.05, 1.3)),
    'arm_L':   ('chest',   (0.37, 0, 1.03)),
    'fore_L':  ('arm_L',   (0.41, 0, 0.78)),
    'hand_L':  ('fore_L',  (0.42, -0.03, 0.53)),
    'thigh_R': ('hips',    (-0.16, 0, 0.58)),
    'shin_R':  ('thigh_R', (-0.17, 0, 0.32)),
    'foot_R':  ('shin_R',  (-0.17, 0.02, 0.1)),
    'thigh_L': ('hips',    (0.16, 0, 0.58)),
    'shin_L':  ('thigh_L', (0.17, 0, 0.32)),
    'foot_L':  ('shin_L',  (0.17, 0.02, 0.1)),
    'smoke':   ('chest',   (0.12, 0.42, 1.32)),
}
GRIP = Vector((0, -0.02, -0.07))


def build(u):
    H = u.H
    side = lambda sx, name: name + ('_L' if sx > 0 else '_R')
    # legs: short and thick; leather breeches, iron knee cops, iron-shod boots with ember-trimmed cuffs
    for sx in (-1, 1):
        th, sh, ft = side(sx, 'thigh'), side(sx, 'shin'), side(sx, 'foot')
        x = 0.17 * sx
        u.cyl('leather', th, 0.13, 0.115, 0.3, (x, 0, 0.46), n=10)
        u.ball('steel', sh, 0.11, (x, -0.06, 0.33), scale=(1.0, 0.85, 0.9), seg=9, rings=6)
        u.cyl('fire', sh, 0.045, 0.045, 0.03, (x, -0.155, 0.33), rot=(math.pi / 2, 0, 0), n=8)
        u.cyl('leather', sh, 0.11, 0.11, 0.2, (x, 0, 0.21), n=10)
        u.box('steel', sh, (0.19, 0.1, 0.2), (x, -0.08, 0.21), bevel=0.03, seg=1)   # greave
        u.cyl('leatherD', sh, 0.145, 0.14, 0.08, (x, 0, 0.15), n=10)
        u.box('dark', ft, (0.24, 0.38, 0.15), (x, -0.07, 0.075), taper=(0.92, 0.85), bevel=0.05)
        u.box('steelD', ft, (0.2, 0.15, 0.1), (x, -0.22, 0.07), rot=(0.25, 0, 0), bevel=0.03, seg=1)
        u.box('ironD', ft, (0.25, 0.39, 0.03), (x, -0.07, 0.012), bevel=0.01, seg=1)
    # hips: a mail skirt, a broad belt with a gold buckle, iron tassets, a heavy sooty leather apron over a team tabard
    u.box('steelD', 'hips', (0.58, 0.42, 0.22), (0, 0, 0.6), taper=(0.95, 0.95), bevel=0.06, seg=1)
    u.box('leather', 'hips', (0.66, 0.5, 0.1), (0, 0, 0.71), bevel=0.025)
    u.box('gold', 'hips', (0.2, 0.06, 0.15), (0, -0.25, 0.71), bevel=0.025, seg=1)
    u.box('fire', 'hips', (0.08, 0.04, 0.06), (0, -0.28, 0.71), bevel=0.015, seg=1)
    for sx in (-1, 1):
        u.box('iron', 'hips', (0.2, 0.34, 0.17), (0.27 * sx, -0.01, 0.6), rot=(0, -0.3 * sx, 0), bevel=0.045)
        u.box('fire', 'hips', (0.205, 0.345, 0.03), (0.295 * sx, -0.01, 0.53), rot=(0, -0.3 * sx, 0), bevel=0.01, seg=1)
        for k in range(2): u.ball('gold', 'hips', 0.018, (0.29 * sx, -0.11 + 0.2 * k, 0.64), seg=5, rings=3)
    tab = [(-0.15, 0, 0.02), (0.15, 0, 0.02), (0.14, -0.01, -0.32), (0.0, -0.02, -0.38), (-0.14, -0.01, -0.32)]
    u.poly('team', 'hips', tab, [list(range(len(tab)))[::-1]], loc=(0, -0.235, 0.66), solid=0.025, bevel=0.006)
    u.poly('teamD', 'hips', tab, [list(range(len(tab)))], loc=(0, 0.225, 0.66), solid=0.025, bevel=0.006)
    apr = [(-0.1, 0, 0.0), (0.1, 0, 0.0), (0.12, 0, -0.26), (-0.12, 0, -0.26)]
    u.poly('apron', 'hips', [(x * 1.0, y, z) for x, y, z in apr], [[3, 2, 1, 0]], loc=(0, -0.255, 0.66), solid=0.02, bevel=0.005)
    # torso: a barrel chest in a team surcoat with iron plate, an ember stripe, a gold gorget rim
    u.box('team', 'spine', (0.6, 0.44, 0.24), (0, 0, 0.8), taper=(1.1, 1.05), bevel=0.09)
    u.box('steel', 'chest', (0.7, 0.5, 0.36), (0, -0.01, 0.98), taper=(1.08, 1.0), bevel=0.11, seg=2)
    u.box('steelD', 'chest', (0.6, 0.52, 0.1), (0, 0.0, 0.83), taper=(1.15, 1.0), bevel=0.04, seg=1)
    u.box('fire', 'chest', (0.07, 0.05, 0.3), (0, -0.265, 0.97), bevel=0.015, seg=1)
    u.box('gold', 'chest', (0.76, 0.53, 0.04), (0, -0.01, 1.15), bevel=0.015, seg=1)
    u.box('steelD', 'chest', (0.3, 0.26, 0.09), (0, 0.0, 1.17), bevel=0.035, seg=1)
    for sx in (-1, 1):  # tank straps over the shoulders
        u.box('leatherD', 'chest', (0.08, 0.56, 0.06), (0.18 * sx, -0.0, 1.16), bevel=0.015, seg=1)
        u.box('leatherD', 'chest', (0.08, 0.04, 0.3), (0.18 * sx, -0.27, 1.02), bevel=0.012, seg=1)
        u.box('gold', 'chest', (0.06, 0.03, 0.05), (0.18 * sx, -0.29, 0.92), bevel=0.01, seg=1)
    # the fuel tank on his back: a riveted copper drum with iron hoops, a domed cap, a pressure gauge, a chimney
    T = V((0, 0.42, 0.98))
    u.cyl('copper', 'chest', 0.2, 0.2, 0.5, T, n=12, bevel=0.015)
    u.lathe('copper', 'chest', [(0.2, 0.0), (0.17, 0.06), (0.1, 0.1), (0.0, 0.11)], T + V((0, 0, 0.25)), n=12)
    u.lathe('copperD', 'chest', [(0.0, -0.08), (0.1, -0.07), (0.18, -0.03), (0.2, 0.0)], T + V((0, 0, -0.25)), n=12)
    for z in (-0.16, 0.0, 0.16): u.cyl('ironD', 'chest', 0.212, 0.212, 0.04, T + V((0, 0, z)), n=12)
    u.cyl('ironD', 'chest', 0.05, 0.05, 0.06, T + V((-0.08, 0.0, 0.32)), n=8)   # filler cap
    u.cyl('gold', 'chest', 0.065, 0.065, 0.03, T + V((-0.19, 0.06, 0.08)), rot=(0, math.pi / 2 - 0.3, 0.4), n=10)  # gauge
    u.cyl('glass', 'chest', 0.05, 0.05, 0.02, T + V((-0.205, 0.065, 0.08)), rot=(0, math.pi / 2 - 0.3, 0.4), n=10)
    u.cyl('iron', 'smoke', 0.04, 0.05, 0.22, H['smoke'] + V((0, 0, 0.0)), n=8)                       # chimney
    u.cyl('ironD', 'smoke', 0.07, 0.05, 0.06, H['smoke'] + V((0, 0, 0.12)), n=8)
    u.ball('glow', 'smoke', 0.045, H['smoke'] + V((0, 0, 0.15)), scale=(1, 1, 0.5), seg=8, rings=4)
    u.ball('fireC', 'chest', 0.06, T + V((0, 0.2, 0.0)), scale=(1, 0.4, 1), seg=8, rings=5)            # a fire mark on the drum
    # the hose: from the bottom of the tank round the right hip
    curve(u, 'leatherD', 'hips', bez(V((-0.1, 0.42, 0.74)), V((-0.42, 0.35, 0.6)), V((-0.42, -0.02, 0.62)), 3), 0.04, 0.035, n=6)
    # head: a dwarf's broad face under a horned iron helm, a great soot-black beard; brass goggles on the brow
    hc = V((0, -0.1, 1.31))
    dwarf_head(u, 'head', hc, 0.15, skin='skin', beard='beard', beardD='beardD', helm='iron', helmD='ironD', trim='gold',
               eye='black', horns='horn', ring='gold', braids=2, beard_bone='beard', beard_fwd=0.12)
    for sx in (-1, 1):
        g = hc + V((0.062 * sx, -0.11, 0.225))
        u.cyl('copper', 'head', 0.036, 0.04, 0.045, g, rot=(math.pi / 2 - 0.8, 0, 0), n=10)
        u.cyl('glass', 'head', 0.028, 0.028, 0.02, g + V((0, -0.018, 0.016)), rot=(math.pi / 2 - 0.8, 0, 0), n=10)
    u.box('leatherD', 'head', (0.2, 0.03, 0.03), hc + V((0, -0.115, 0.215)), rot=(0.8, 0, 0), bevel=0.008, seg=1)  # goggle bridge
    # arms: big iron spaulders over team pads with ember rims, leather sleeves, iron vambraces, heavy gauntlets
    for sx in (-1, 1):
        ar, fo, ha = side(sx, 'arm'), side(sx, 'fore'), side(sx, 'hand')
        sh = H[ar]
        u.ball('team', ar, 0.17, sh + V((0.03 * sx, 0, 0.0)), scale=(1.12, 1.1, 0.95), seg=9, rings=6)
        u.ball('steel', ar, 0.185, sh + V((0.05 * sx, 0, 0.06)), scale=(1.12, 1.12, 0.7), seg=10, rings=6)
        u.ball('fire', ar, 0.195, sh + V((0.06 * sx, 0, 0.02)), scale=(1.1, 1.1, 0.22), seg=12, rings=4)
        for k in range(3): u.ball('gold', ar, 0.02, sh + V((0.1 * sx, -0.1 + 0.1 * k, 0.16)), seg=5, rings=3)
        u.cyl('leather', ar, 0.09, 0.085, 0.26, (sh.x + 0.02 * sx, 0, 0.89), n=10)
        u.ball('steel', fo, 0.09, H[fo], scale=(1, 1.05, 0.9), seg=8, rings=6)
        u.cyl('iron', fo, 0.09, 0.115, 0.22, (H[fo].x, -0.01, 0.64), n=10, bevel=0.01)
        u.cyl('fire', fo, 0.12, 0.12, 0.03, (H[fo].x, -0.01, 0.55), n=10)
        hw = H[ha]
        u.box('leatherD', ha, (0.16, 0.17, 0.16), hw + V((0, -0.01, -0.07)), bevel=0.05)
        u.box('steel', ha, (0.17, 0.14, 0.06), hw + V((0, -0.04, -0.01)), bevel=0.02, seg=1)
        u.box('steel', ha, (0.17, 0.06, 0.1), hw + V((0, -0.09, -0.07)), bevel=0.02, seg=1)
    # the flame gun, built pointing up from the right fist: a leather bellows at the stock, a brass-and-copper barrel
    # with iron bands and a fore grip, and a flared dragon-mouth nozzle with a pilot flame
    G = H['gun']
    u.box('leather', 'gun', (0.14, 0.16, 0.2), G + V((0, 0.02, -0.16)), taper=(0.7, 0.7), bevel=0.04, seg=1)  # bellows
    for z in (-0.22, -0.16, -0.1): u.box('leatherD', 'gun', (0.16, 0.17, 0.02), G + V((0, 0.02, z)), bevel=0.008, seg=1)
    u.box('woodD' if 'woodD' in u.PAINT else 'leatherD', 'gun', (0.13, 0.14, 0.04), G + V((0, 0.02, -0.28)), bevel=0.015, seg=1)
    u.cyl('leatherD', 'gun', 0.04, 0.04, 0.16, G + V((0, 0, 0.0)), n=8)                                  # grip
    u.cyl('copper', 'gun', 0.09, 0.085, 0.6, G + V((0, -0.02, 0.4)), n=12, bevel=0.01)                  # barrel
    u.cyl('copperD', 'gun', 0.07, 0.07, 0.36, G + V((0, 0.12, 0.36)), n=10)                               # fuel canister
    u.lathe('copperD', 'gun', [(0.0, -0.06), (0.06, -0.04), (0.07, 0.0)], G + V((0, 0.12, 0.18)), n=10)
    u.lathe('copperD', 'gun', [(0.07, 0.0), (0.06, 0.04), (0.0, 0.06)], G + V((0, 0.12, 0.54)), n=10)
    for z in (0.14, 0.36, 0.6): u.cyl('ironD', 'gun', 0.1, 0.1, 0.045, G + V((0, -0.02, z)), n=12)
    for z in (0.28, 0.44): u.cyl('ironD', 'gun', 0.08, 0.08, 0.03, G + V((0, 0.12, z)), n=10)
    u.cyl('fire', 'gun', 0.093, 0.093, 0.06, G + V((0, -0.02, 0.5)), n=12)
    u.limb('leatherD', 'gun', G + V((0, -0.02, 0.3)), G + V((0, -0.16, 0.3)), 0.032, n=6)               # fore grip stub
    u.ball('gold', 'gun', 0.06, G + V((0, -0.02, 0.1)), seg=8, rings=5)
    # the nozzle: a flared iron dragon's head, jaws open forward, with gold horns and glowing eyes
    N = H['flash']
    u.lathe('iron', 'gun', [(0.08, -0.16), (0.1, -0.12), (0.12, -0.06), (0.17, 0.0), (0.16, 0.025), (0.12, 0.02)], N + V((0, -0.02, 0.0)), n=12)
    u.spike('ironD', 'gun', N + V((0, -0.13, -0.12)), N + V((0, -0.21, 0.05)), 0.04, n=5)                  # fang crest
    for sx in (-1, 1):
        u.spike('gold', 'gun', N + V((0.1 * sx, 0.02, -0.08)), N + V((0.17 * sx, 0.12, -0.26)), 0.035, n=5)  # swept horns
        u.ball('glass', 'gun', 0.025, N + V((0.1 * sx, -0.08, -0.07)), seg=6, rings=4)
    u.cyl('glow', 'gun', 0.06, 0.09, 0.06, N + V((0, -0.02, 0.0)), n=10)                                  # pilot flame
    u.spike('glow', 'gun', N + V((0, -0.02, 0.02)), N + V((0, -0.03, 0.2)), 0.07, n=6)
    # the jet of fire (hidden until the attack): a roaring cone of flame that swells into billows, with licking
    # tongues round it
    J0 = N + V((0, -0.02, 0.03))
    u.limb('glow', 'fire', J0, J0 + V((0, 0, 0.7)), 0.09, 0.3, n=10)
    u.limb('glow', 'fire', J0 + V((0, 0, 0.7)), J0 + V((0, 0, 1.55)), 0.3, 0.12, n=10)
    for k, (dz, r, ox, oy) in enumerate(((0.55, 0.24, 0.06, 0.0), (0.95, 0.32, -0.08, 0.05), (1.3, 0.26, 0.07, -0.06), (1.6, 0.18, -0.04, 0.02))):
        u.ball('glow', 'fire', r, J0 + V((ox, oy, dz)), scale=(1.0, 1.0, 1.25), seg=8, rings=5)
    for k in range(5):
        a = k * 2 * math.pi / 5
        b0 = J0 + V((0.16 * math.cos(a), 0.16 * math.sin(a), 0.5))
        u.spike('glow', 'fire', b0, b0 + V((0.3 * math.cos(a + 0.4), 0.3 * math.sin(a + 0.4), 0.8 + 0.12 * (k % 2))), 0.09, n=5)


# ---------- posing helpers: a two-handed grip (arm IK) and a weapon aimed through both fists ----------
def apply_pose(u, P):
    for pb in u.ao.pose.bones:
        d = P.get(pb.name, {})
        pb.rotation_euler = d.get('r', (0, 0, 0)); pb.location = d.get('l', (0, 0, 0)); pb.scale = d.get('s', (1, 1, 1))
    bpy.context.view_layer.update()

def grip_at(u, hand):
    return u.ao.pose.bones[hand].matrix @ GRIP

def reach(u, P, sd, target):
    """Turn arm and forearm on side sd ('_R' or '_L') so the fist lands on target (unit frame). Returns the new pose."""
    arm, fore = u.ao.pose.bones['arm' + sd], u.ao.pose.bones['fore' + sd]
    P = merge(P)
    x = list(P.get('arm' + sd, {}).get('r', (0, 0, 0))) + [P.get('fore' + sd, {}).get('r', (0, 0, 0))[0]]
    apply_pose(u, P)
    def err(v):
        arm.rotation_euler = v[0:3]; fore.rotation_euler = (min(0.0, v[3]), 0, 0)
        bpy.context.view_layer.update()
        e = (grip_at(u, 'hand' + sd) - Vector(target)).length
        return e + 0.02 * abs(v[2]) + 0.01 * abs(v[1])
    best = err(x); step = 0.4
    while step > 0.004:
        moved = False
        for i in range(4):
            for dv in (step, -step):
                y = list(x); y[i] += dv
                e = err(y)
                if e < best: best, x, moved = e, y, True
        if not moved: step *= 0.5
    P['arm' + sd] = dict(P.get('arm' + sd, {}), r=tuple(x[0:3]))
    P['fore' + sd] = dict(P.get('fore' + sd, {}), r=(min(0.0, x[3]), 0, 0))
    return P

def aim_euler(d):
    d = Vector(d).normalized()
    return (math.atan2(-d.y, d.z), math.asin(max(-1, min(1, d.x))), 0.0)

def key2(u, f, P, right, dirv, gap=0.3, weapon='gun'):
    """Key a pose with the gun in both fists: the right fist on `right`, the left `gap` further along `dirv`."""
    d = Vector(dirv).normalized()
    P = reach(u, P, '_R', right)
    P = reach(u, P, '_L', Vector(right) + d * gap)
    apply_pose(u, P)
    d2 = grip_at(u, 'hand_L') - grip_at(u, 'hand_R')
    if d2.length < 0.08 or (grip_at(u, 'hand_L') - (Vector(right) + d * gap)).length > 0.08: d2 = d
    u.key(f, merge(P, {'aims': {weapon: aim_euler(d2)}}))


HIDE = {'fire': Sc(0.01)}
BASE = merge({'head': R(0.02)}, HIDE)
# ready: the gun held low at the right hip, the nozzle forward and a little down
READY_R, READY_D = (-0.3, -0.22, 0.62), (0.18, -1.0, 0.1)
STAND = {'thigh_R': R(0.06, 0.06, 0), 'thigh_L': R(-0.08, -0.06, 0), 'shin_R': R(0.08), 'shin_L': R(0.1), 'foot_R': R(-0.12), 'foot_L': R(-0.02)}


def act_idle(u):
    n = 48
    for f in range(0, n + 1, 6):
        t = 2 * math.pi * f / n; b = math.sin(t)
        P = merge(BASE, STAND, {'chest': R(-0.04 * b), 'spine': R(0.015 * b), 'hips': Lo(0, 0, -0.01 * (1 - math.cos(t))),
            'head': R(0.03 * math.sin(t + 0.6), 0, 0.1 * math.sin(t * 0.5)), 'beard': R(0.03 * math.sin(t - 0.5)),
            'smoke': {'s': (1, 1, 1 + 0.25 * math.sin(2 * t))}})
        key2(u, f, P, Vector(READY_R) + Vector((0, 0, 0.015 * b)), READY_D)


def act_walk(u):
    # a heavy dwarf stomp with the gun carried at the hip, the tank jolting on each step
    n = 24
    for f in range(0, n + 1, 2):
        t = 2 * math.pi * f / n; s, c = math.sin(t), math.cos(t)
        legR, legL = -0.48 * s, 0.48 * s
        kneeR = max(0, 1.1 * math.sin(t + 1.4)) + 0.12; kneeL = max(0, 1.1 * math.sin(t + 1.4 + math.pi)) + 0.12
        land = max(0, -math.cos(2 * t)) ** 4
        P = merge(BASE, {
            'hips': {'l': (0, 0, -0.06 * abs(c) + 0.02 - 0.015 * land), 'r': (0.08, 0, 0.15 * s)},
            'spine': R(0.08, -0.12 * c, -0.1 * s), 'chest': R(0.03 * abs(c) + 0.03 * land, 0.05 * c, -0.06 * s), 'head': R(-0.06 + 0.06 * land, 0.08 * c, 0.08 * s),
            'thigh_R': R(legR, 0.05, 0), 'shin_R': R(kneeR), 'foot_R': R(-legR * 0.4 - kneeR * 0.5),
            'thigh_L': R(legL, -0.05, 0), 'shin_L': R(kneeL), 'foot_L': R(-legL * 0.4 - kneeL * 0.5),
            'beard': R(0.06 * land - 0.03, 0, 0.05 * s), 'smoke': R(-0.1 - 0.1 * land)})
        key2(u, f, P, Vector(READY_R) + Vector((0, 0, 0.02 * land + 0.01 * s)), Vector(READY_D) + Vector((0, 0, 0.06 * s)))


def act_attack(u):
    # he plants his feet, pumps the bellows (the gun drawn back), then levels it and lets the fire roar out; the jet
    # bursts out on frame 10 and keeps licking forward to frame 16
    ready = merge(BASE, STAND)
    brace = merge(BASE, {'hips': {'l': (0, 0.05, -0.05), 'r': (0, 0, -0.15)}, 'spine': R(-0.1, 0, -0.1), 'chest': R(-0.06),
        'thigh_R': R(0.3, 0.1, 0), 'shin_R': R(0.35), 'foot_R': R(-0.3), 'thigh_L': R(-0.45, -0.1, 0), 'shin_L': R(0.5), 'foot_L': R(-0.05),
        'head': R(-0.05), 'beard': R(-0.08)})
    fire = merge(brace, {'hips': {'l': (0, -0.04, -0.07), 'r': (0, 0, 0.05)}, 'spine': R(0.12, 0, 0.05), 'chest': R(0.08), 'head': R(0.05),
        'beard': R(0.15), 'fire': Sc(1.0), 'smoke': {'s': (1.2, 1.2, 1.6)}})
    fire2 = merge(fire, {'fire': Sc(1.12, 1.12, 1.12), 'spine': R(0.06, 0, 0.02), 'beard': R(-0.1)})
    fade = merge(fire, {'fire': Sc(0.35)})
    key2(u, 0, ready, READY_R, READY_D)
    key2(u, 6, brace, (-0.28, 0.0, 0.7), (0.1, -1.0, 0.35))               # drawn back, nozzle up
    key2(u, 9, merge(fire, {'fire': Sc(0.4)}), (-0.26, -0.38, 0.66), (0.12, -1.0, -0.1))
    key2(u, 10, fire, (-0.26, -0.42, 0.64), (0.12, -1.0, -0.12))          # the jet roars out
    key2(u, 13, fire2, (-0.24, -0.4, 0.65), (0.05, -1.0, -0.12))
    key2(u, 16, fire, (-0.26, -0.38, 0.65), (0.14, -1.0, -0.1))
    key2(u, 19, fade, (-0.28, -0.3, 0.64), (0.16, -1.0, 0.0))
    key2(u, 20, ready, READY_R, READY_D)
    key2(u, 24, ready, READY_R, READY_D)
    u.linear_at(6, 9)


def act_die(u):
    # the tank bursts: he lurches, the gun drops, and he topples over backwards onto it, beard to the sky
    hit = merge(BASE, {'hips': {'l': (0, 0.08, 0), 'r': (-0.12, 0, 0.1)}, 'spine': R(-0.3), 'chest': R(-0.2), 'head': R(-0.35),
        'arm_R': R(0.2, 0.5, 0), 'fore_R': R(-0.4), 'arm_L': R(0.2, -0.6, 0), 'fore_L': R(-0.5), 'aims': {'gun': (-0.6, -0.6, 0)},
        'beard': R(-0.4), 'smoke': {'s': (1.6, 1.6, 2.0)}})
    totter = merge(BASE, {'hips': {'l': (0, 0.12, -0.04), 'r': (-0.2, 0, 0.2)}, 'spine': R(-0.2, 0.1, 0), 'chest': R(-0.15), 'head': R(-0.4, 0, 0.3),
        'thigh_R': R(0.4), 'shin_R': R(0.3), 'thigh_L': R(-0.3), 'shin_L': R(0.5), 'foot_L': R(0.2), 'arm_R': R(-0.6, 0.9, 0), 'fore_R': R(-0.4),
        'arm_L': R(-0.4, -0.9, 0), 'fore_L': R(-0.5), 'aims': {'gun': (1.2, -0.9, 0)}, 'beard': R(-0.3)})
    tip = merge(BASE, {'root': {'r': (-0.8, 0, -0.2), 'l': (0, -0.1, 0.08)}, 'hips': R(0.15), 'spine': R(-0.1), 'head': R(-0.2),
        'thigh_R': R(-0.5), 'shin_R': R(0.4), 'thigh_L': R(-0.2), 'shin_L': R(0.3), 'arm_R': R(-1.2, 1.1, 0), 'fore_R': R(-0.3),
        'arm_L': R(-1.0, -1.1, 0), 'fore_L': R(-0.4), 'aims': {'gun': (1.3, -1.6, 0)}, 'beard': R(-0.5)})
    down = merge(BASE, {'root': {'r': (-1.5, 0, -0.3), 'l': (0, -0.62, 0.5)}, 'hips': R(0.0), 'spine': R(0.05), 'head': R(-0.05, 0, -0.4),
        'thigh_R': R(-0.35, 0.15, 0), 'shin_R': R(0.45), 'foot_R': R(0.3), 'thigh_L': R(-0.55, -0.12, 0), 'shin_L': R(0.8), 'foot_L': R(0.2),
        'arm_R': R(0.1, 1.3, 0), 'fore_R': R(-0.3), 'arm_L': R(-0.5, -1.3, 0), 'fore_L': R(-0.4), 'aims': {'gun': (1.57, -1.3, 0)},
        'beard': R(0.15, 0, 0.2), 'smoke': {'s': (0.01, 0.01, 0.01)}})
    bounce = merge(down, {'root': {'r': (0.12, 0, 0), 'l': (0, 0, 0.04)}, 'beard': R(-0.3), 'head': R(0.2)})
    key2(u, 0, merge(BASE, STAND), READY_R, READY_D)
    for f, p in ((5, hit), (13, totter), (20, tip), (27, down), (31, bounce), (35, down), (48, down)): u.key(f, p)
    u.linear_at(20)


if __name__ == '__main__':
    u = Unit('firebrand', BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('die', act_die, False)],
             frames={'attack': [0, 6, 9, 10, 13, 18], 'die': [5, 13, 20, 25, 31, 44]}, ortho=3.3, preview_target=(0, -0.55, 0.8))
