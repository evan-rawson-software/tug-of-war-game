# Fallen Lancer (Warband): a fallen demon knight of Light. Crimson skin split by glowing cracks, a fanged face with
# burning eyes under an open horned helm with huge ram horns, a broken halo floating crooked above it, great black
# feathered wings with ember-lit edges, digitigrade hoofed legs, a barbed tail, blackened infernal plate with hot
# bronze trim and huge layered pauldrons hung with team cloth, a long winged lance with a team pennon and a big kite
# shield. Ability (Lance charge): wings flare wide, the lance swings down level, a driving lunge.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from mathutils import Vector
from races import horn, claws, flat
from race_demons import (demon_face, digi_leg, digi_joints, chain_tail, feather_wing, limb_crack, embers, spine_row,
                         sampler, bake_action, lighten, pauldron)

V = Vector

PAINT = {
    'steel':   ('#3e3844', 'metal'),     # blackened infernal plate
    'steelD':  ('#26212c', 'metal'),
    'gold':    ('#b8622e', 'gold'),      # hot bronze trim
    'skin':    ('#a12b27', 'skin'),      # demon crimson
    'skinD':   ('#661b1d', 'skin'),
    'horn':    ('#dccbb0', 'bone'),
    'hornD':   ('#5a4a44', 'bone'),
    'hoof':    ('#221c24', 'leather'),
    'claw':    ('#1c181e', 'bone'),
    'feather': ('#2a2532', 'feather'),   # black fallen feathers
    'featherD':('#1d1a24', 'feather'),
    'ink':     ('#160f14', 'fabric'),
    'team':    ('#e9e5df', 'cloth'),
    'teamD':   ('#c9c3bb', 'cloth'),
    'leather': ('#4f3426', 'leather'),
    'glow':    ('#ffe6a8', 'glow'),
    'eye':     ('#fff2c0', 'glow'),
    'wood':    ('#3e2b20', 'wood'),
    'blade':   ('#b4bccb', 'metal'),
}

HIP = 0.95
KR, HR, AR = digi_joints((-0.17, 0, HIP))
KL, HL, AL = digi_joints((0.17, 0, HIP))
LANCE = V((-0.54, -0.07, 0.82))

BONES = {
    'root':    (None,      (0, 0, 0)),
    'hips':    ('root',    (0, 0, HIP)),
    'spine':   ('hips',    (0, 0.01, 1.1)),
    'chest':   ('spine',   (0, 0.02, 1.32)),
    'head':    ('chest',   (0, -0.04, 1.63)),
    'jaw':     ('head',    (0, -0.09, 1.73)),
    'halo':    ('head',    (0, 0.16, 2.16)),
    'arm_R':   ('chest',   (-0.45, 0.02, 1.5)),
    'fore_R':  ('arm_R',   (-0.5, 0.02, 1.18)),
    'hand_R':  ('fore_R',  (-0.53, -0.02, 0.92)),
    'lance':   ('hand_R',  tuple(LANCE)),
    'pennon':  ('lance',   tuple(LANCE + V((0, 0, 1.55)))),
    'arm_L':   ('chest',   (0.45, 0.02, 1.5)),
    'fore_L':  ('arm_L',   (0.5, 0.02, 1.18)),
    'hand_L':  ('fore_L',  (0.53, -0.02, 0.92)),
    'shield':  ('fore_L',  (0.66, -0.02, 1.04)),
    'thigh_R': ('hips',    (-0.17, 0, HIP)),
    'shin_R':  ('thigh_R', tuple(KR)),
    'foot_R':  ('shin_R',  tuple(AR)),
    'thigh_L': ('hips',    (0.17, 0, HIP)),
    'shin_L':  ('thigh_L', tuple(KL)),
    'foot_L':  ('shin_L',  tuple(AL)),
    'tab_F':   ('hips',    (0, -0.3, 1.04)),
    'tab_B':   ('hips',    (0, 0.24, 1.04)),
    'wing_R':  ('chest',   (-0.16, 0.26, 1.5)),
    'wmid_R':  ('wing_R',  (-0.52, 0.48, 1.82)),
    'wtip_R':  ('wmid_R',  (-0.95, 0.58, 1.72)),
    'wing_L':  ('chest',   (0.16, 0.26, 1.5)),
    'wmid_L':  ('wing_L',  (0.52, 0.48, 1.82)),
    'wtip_L':  ('wmid_L',  (0.95, 0.58, 1.72)),
    'tail':    ('hips',    (0, 0.18, 0.96)),
    'tail2':   ('tail',    (0, 0.52, 0.68)),
    'tail3':   ('tail2',   (0.05, 0.8, 0.33)),
    'embers':  ('root',    (0, 0, 1.0)),
}


def build(u):
    H = u.H
    side = lambda sx, name: name + ('_L' if sx > 0 else '_R')
    # ---------------- legs: big digitigrade hooves under layered black plate, ember cracks in the crimson thighs
    for sx in (-1, 1):
        digi_leg(u, side(sx, 'thigh'), side(sx, 'shin'), side(sx, 'foot'), (0.17 * sx, 0, HIP), 1.0, 'skin', 'skinD', 'hoof',
                 armour='steel', armourD='steelD', trim='gold', fur='ink', glow='glow')
    # ---------------- hips: belt, layered faulds, team tabards front and back with a gold-edged tattered hem
    u.box('steelD', 'hips', (0.54, 0.38, 0.22), (0, 0, 1.0), taper=(1.1, 1.05), bevel=0.07)
    u.box('leather', 'hips', (0.6, 0.42, 0.08), (0, 0, 1.08), bevel=0.025)
    u.box('gold', 'hips', (0.16, 0.06, 0.13), (0, -0.215, 1.08), bevel=0.025)
    u.ball('glow', 'hips', 0.032, (0, -0.25, 1.08), scale=(1, 0.6, 1.1), seg=6, rings=4)
    for sx in (-1, 1):
        u.box('leather', 'hips', (0.09, 0.11, 0.1), (0.22 * sx, -0.17, 1.03), bevel=0.025)   # pouch
        for i in range(2):   # faulds, overlapping down the hip
            u.box('steel' if i == 0 else 'steelD', 'hips', (0.24, 0.32, 0.17), (0.26 * sx, 0.0, 1.0 - 0.11 * i), rot=(0, -0.32 * sx, 0), taper=(0.9, 0.95), bevel=0.045)
    tabF = [(-0.19, 0.0), (0.19, 0.0), (0.2, -0.36), (0.13, -0.3), (0.08, -0.5), (0.0, -0.4), (-0.07, -0.52), (-0.13, -0.33), (-0.2, -0.4)]
    edge = [(x * 1.12, z * 1.06 + 0.012) for x, z in tabF]
    u.plate('gold', 'tab_F', edge, (0, -0.29, 1.06), rot=(-0.12, 0, 0), thick=0.022)
    u.plate('team', 'tab_F', tabF, (0, -0.305, 1.055), rot=(-0.12, 0, 0), thick=0.024)
    star = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5; r = 0.08 if i % 2 == 0 else 0.032
        star.append((r * math.cos(a), r * math.sin(a) - 0.2))
    u.plate('gold', 'tab_F', star, (0, -0.33, 1.05), rot=(-0.12, 0, 0), thick=0.016, bevel=0.004)   # a fallen (downward) star
    tabB = [(-0.22, 0.0), (0.22, 0.0), (0.25, -0.45), (0.15, -0.38), (0.1, -0.66), (0.0, -0.52), (-0.09, -0.7), (-0.16, -0.42), (-0.24, -0.5)]
    u.plate('gold', 'tab_B', [(x * 1.1, z * 1.04 + 0.012) for x, z in tabB], (0, 0.24, 1.06), rot=(0.18, 0, 0), thick=0.022)
    u.plate('teamD', 'tab_B', tabB, (0, 0.255, 1.055), rot=(0.18, 0, 0), thick=0.024)
    # ---------------- torso: team surcoat, a deep breastplate in layered lames, a cracked glowing sunburst
    u.box('team', 'spine', (0.52, 0.36, 0.3), (0, 0.01, 1.2), taper=(1.15, 1.05), bevel=0.09)
    for i in range(2):
        u.box('steelD' if i else 'steel', 'spine', (0.5 + 0.04 * i, 0.38, 0.1), (0, -0.01, 1.16 + 0.08 * i), taper=(1.08, 1.0), bevel=0.035)
    u.box('steel', 'chest', (0.7, 0.46, 0.4), (0, -0.0, 1.43), taper=(1.15, 1.0), bevel=0.13, seg=2)
    u.box('steelD', 'chest', (0.56, 0.48, 0.1), (0, 0.0, 1.27), taper=(1.18, 1.0), bevel=0.04)
    u.box('gold', 'chest', (0.06, 0.06, 0.34), (0, -0.235, 1.42), bevel=0.018)                      # keel
    u.box('gold', 'chest', (0.78, 0.5, 0.05), (0, 0.0, 1.6), bevel=0.018)                            # collar band
    sun = []
    for i in range(12):
        a = math.pi / 2 + i * math.pi / 6; r = 0.13 if i % 2 == 0 else 0.055
        sun.append((r * math.cos(a), r * math.sin(a)))
    u.plate('gold', 'chest', [(x * 1.15, z * 1.15) for x, z in sun], (0, -0.235, 1.45), thick=0.02, bevel=0.004)
    u.plate('glow', 'chest', sun, (0, -0.25, 1.45), thick=0.018, bevel=0.003)
    u.box('ink', 'chest', (0.025, 0.02, 0.26), (0.0, -0.265, 1.44), rot=(0, 0.45, 0), bevel=0.0)    # the crack across the sun
    u.box('steelD', 'chest', (0.3, 0.24, 0.12), (0, 0.0, 1.64), bevel=0.045)                         # gorget
    for sx in (-1, 1):
        u.spike('steelD', 'chest', (0.12 * sx, -0.08, 1.66), (0.2 * sx, -0.1, 1.8), 0.035, n=5)
    u.box('steelD', 'chest', (0.46, 0.12, 0.34), (0, 0.22, 1.45), bevel=0.05)                        # back plate
    spine_row(u, 'hornD', 'chest', [(0, 0.29, 1.56), (0, 0.3, 1.44), (0, 0.29, 1.32)], 0.18, 0.12, 0.045, 0.035, back=(0, 1, 0.6))
    # ---------------- head: a demon face, an open helm with cheek guards, huge ram horns
    hc = V((0, -0.09, 1.8)); r = 0.15
    u.cyl('skinD', 'head', 0.085, 0.1, 0.22, hc + V((0, 0.06, -0.19)), n=8)
    demon_face(u, 'head', hc, r, 'skin', 'skinD', 'eye', 'ink', 'horn', jaw='jaw')
    u.lathe('steel', 'head', [(0.0, 0.2), (0.11, 0.185), (0.17, 0.11), (0.185, 0.04), (0.18, 0.0)], hc + V((0, 0.04, 0.05)), n=14)
    u.cyl('gold', 'head', 0.188, 0.188, 0.04, hc + V((0, 0.04, 0.07)), n=14)
    u.box('steelD', 'head', (0.26, 0.12, 0.26), hc + V((0, 0.16, -0.06)), rot=(-0.2, 0, 0), bevel=0.04)   # nape guard
    for sx in (-1, 1):
        u.box('steelD', 'head', (0.05, 0.17, 0.2), hc + V((0.165 * sx, -0.02, -0.06)), rot=(0, 0, 0.18 * sx), bevel=0.02)   # cheek guards
        horn(u, 'horn', 'head', hc + V((0.15 * sx, 0.04, 0.1)), (0.3 * sx, 0.14, 0.02), (0.12 * sx, -0.24, 0.28), 0.078, n=7, k=4)
    for i in range(3):
        u.spike('steelD', 'head', hc + V((0, 0.0 + 0.07 * i, 0.2 - 0.02 * i)), hc + V((0, 0.08 + 0.1 * i, 0.33 - 0.06 * i)), 0.04, n=5)
    # the broken halo: a crooked ring of light with a gap and two floating shards
    hl = H['halo']
    u.torus('glow', 'halo', 0.22, 0.032, hl, rot=(0.3, 0.25, 0.9), arc=0.78, seg=18, rseg=4)
    for k, (dx, dz) in enumerate(((-0.17, 0.08), (-0.06, 0.13))):
        u.spike('glow', 'halo', hl + V((dx, -0.15 + 0.05 * k, dz)), hl + V((dx - 0.06, -0.19 + 0.05 * k, dz + 0.04)), 0.03, n=4)
    # ---------------- arms: huge three-layer pauldrons hung with team cloth, crimson arms, clawed gauntlets
    for sx in (-1, 1):
        ar, fo, ha = side(sx, 'arm'), side(sx, 'fore'), side(sx, 'hand')
        sh = H[ar]
        pauldron(u, 'steel', 'steelD', 'gold', ar, sh, sx, s=1.0, rivet='gold', spikes='hornD')
        # team cloth hanging under the pauldron, tattered
        pc = [(-0.14, 0.0), (0.14, 0.0), (0.15, -0.26), (0.07, -0.2), (0.02, -0.33), (-0.05, -0.22), (-0.14, -0.3)]
        u.plate('team', ar, pc, sh + V((0.33 * sx, 0.0, -0.2)), rot=(0, 0.12 * sx, math.pi / 2), thick=0.024)
        u.limb('skin', ar, sh + V((0.02 * sx, 0, -0.05)), H[fo], 0.105, 0.095, n=9)
        u.ball('skin', ar, 0.1, sh.lerp(H[fo], 0.5) + V((0, 0.02, 0)), scale=(1.0, 1.0, 1.4), seg=8, rings=6)   # bicep
        u.ball('steelD', fo, 0.105, H[fo], scale=(1, 1.05, 0.95), seg=10, rings=7)                               # couter
        u.spike('steelD', fo, H[fo] + V((0, 0.08, 0)), H[fo] + V((0.02 * sx, 0.24, -0.04)), 0.045, n=5)
        u.cyl('steel', fo, 0.1, 0.125, 0.25, H[fo].lerp(H[ha], 0.55) + V((0, 0, 0.02)), n=12, bevel=0.012)     # vambrace
        u.cyl('gold', fo, 0.13, 0.13, 0.04, H[fo].lerp(H[ha], 0.9), n=12)
        limb_crack(u, fo, H[fo] + V((0, 0, -0.05)), H[fo].lerp(H[ha], 0.35), 0.09, 0.1, (0, -1, 0), k=2)
        hw = H[ha]
        u.box('skin', ha, (0.17, 0.18, 0.17), hw + V((0, -0.03, -0.09)), bevel=0.06)
        u.box('steel', ha, (0.19, 0.15, 0.07), hw + V((0, -0.06, -0.02)), bevel=0.025)       # gauntlet cuff
        claws(u, 'claw', ha, hw + V((0, -0.04, -0.11)), n=4, s=1.55, L=0.1)
    # ---------------- lance: a thick shaft, wrapped grip, a big bronze vamplate, a winged head with a glowing edge
    L = H['lance']
    u.cyl('wood', 'lance', 0.045, 0.045, 2.6, L + V((0, 0, 0.45)), n=8)
    u.spike('steelD', 'lance', L + V((0, 0, -0.84)), L + V((0, 0, -1.04)), 0.055, n=6)
    u.cyl('leather', 'lance', 0.052, 0.052, 0.34, L, n=8)
    u.cyl('gold', 'lance', 0.05, 0.18, 0.28, L + V((0, 0, 0.32)), n=12)
    u.cyl('steelD', 'lance', 0.185, 0.185, 0.035, L + V((0, 0, 0.47)), n=12)
    for z in (0.9, 1.4): u.cyl('gold', 'lance', 0.055, 0.055, 0.045, L + V((0, 0, z)), n=8)
    top = L + V((0, 0, 1.75))
    u.cyl('steelD', 'lance', 0.06, 0.05, 0.12, top, n=8)
    for sx in (-1, 1):   # winged guard: two swept barbs
        u.spike('gold', 'lance', top + V((0, 0, 0.04)), top + V((0.2 * sx, 0, 0.16)), 0.035, n=5)
        u.spike('gold', 'lance', top + V((0.1 * sx, 0, 0.08)), top + V((0.17 * sx, 0, -0.05)), 0.025, n=4)
    blade = [(0, 0), (0.1, 0.14), (0.08, 0.5), (0.0, 0.85), (-0.08, 0.5), (-0.1, 0.14)]
    u.plate('blade', 'lance', blade, top + V((0, 0.02, 0.05)), thick=0.04, bevel=0.01)
    u.plate('glow', 'lance', [(0, 0.1), (0.022, 0.3), (0.0, 0.7), (-0.022, 0.3)], top + V((0, -0.002, 0.05)), thick=0.05, bevel=0.0)
    pen = [(0, 0), (0.68, -0.04), (0.5, -0.14), (0.66, -0.3), (0, -0.32)]
    u.plate('team', 'pennon', pen, H['pennon'] + V((0, 0.03, 0.0)), rot=(0, 0, math.pi / 2), thick=0.022)
    u.plate('gold', 'pennon', [(0, 0.015), (0.06, 0.015), (0.06, -0.335), (0, -0.335)], H['pennon'] + V((0, 0.02, 0.0)), rot=(0, 0, math.pi / 2), thick=0.03)
    # ---------------- kite shield: a bronze rim, a black face, a big team field, a fallen star burning on it
    S0 = H['shield']
    kite = [(0, 0.36), (0.22, 0.28), (0.25, 0.08), (0.14, -0.26), (0, -0.48), (-0.14, -0.26), (-0.25, 0.08), (-0.22, 0.28)]
    sc = lambda k: [(x * 1.32 * k, z * 1.32 * k) for x, z in kite]
    rz = (0, 0, math.pi / 2)
    u.plate('gold', 'shield', sc(1.0), S0 + V((0.04, 0, 0)), rot=rz, thick=0.06, bevel=0.015)
    u.plate('steelD', 'shield', sc(0.9), S0 + V((0.075, 0, -0.01)), rot=rz, thick=0.03, bevel=0.01)
    u.plate('team', 'shield', sc(0.66), S0 + V((0.095, 0, 0.0)), rot=rz, thick=0.022, bevel=0.006)
    st = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5; rr = 0.12 if i % 2 == 0 else 0.048
        st.append((rr * math.cos(a), rr * math.sin(a)))
    u.plate('glow', 'shield', st, S0 + V((0.115, 0, 0.02)), rot=rz, thick=0.014)
    for x, z in ((0.0, 0.38), (0.27, 0.12), (-0.27, 0.12), (0.0, -0.5)):
        u.ball('gold', 'shield', 0.03, S0 + V((0.085, -x, z)), seg=6, rings=4)
    for k in (-1, 0, 1):
        u.spike('steelD', 'shield', S0 + V((0.06, 0.12 * k, 0.43 - 0.04 * abs(k))), S0 + V((0.06, 0.16 * k, 0.6 - 0.07 * abs(k))), 0.035, n=5)
    # ---------------- wings: great black feathered wings, ember-lit along the wrist
    for sx in (-1, 1):
        wb, wm, wt = side(sx, 'wing'), side(sx, 'wmid'), side(sx, 'wtip')
        feather_wing(u, sx, wb, wm, wt, H[wb], H[wm], H[wt], 1.0, 'feather', 'featherD', 'steelD')
        u.box('steelD', wb, (0.12, 0.12, 0.14), H[wb] + V((0.02 * sx, 0.0, 0.0)), bevel=0.03)    # wing socket
    # ---------------- tail: spined, barbed
    tp = [V((0, 0.17, 0.97)), V((0, 0.36, 0.84)), V((0, 0.52, 0.68)), V((0.03, 0.66, 0.5)), V((0.08, 0.8, 0.33)), V((0.15, 0.95, 0.2)), V((0.25, 1.07, 0.13))]
    chain_tail(u, ['tail', 'tail', 'tail2', 'tail2', 'tail3', 'tail3'], tp, 0.07, 'skin', tipmat='steelD', spines='hornD')
    # ---------------- embers for the burn-out (hidden until the die)
    embers(u, 'embers', (0, 0, 1.0), n=10, spread=0.45, size=0.055)


# ====================================================================== animation
HIDE = {'embers': Sc(0.01)}
STANCE = merge(HIDE, {
    'hips': {'r': (0.1, 0, 0), 'l': (0, 0.02, -0.04)}, 'spine': R(0.05), 'chest': R(0.04), 'head': R(-0.16),
    'thigh_R': R(-0.32, 0.04, 0), 'shin_R': R(0.42), 'foot_R': R(-0.2), 'thigh_L': R(-0.2, -0.04, 0), 'shin_L': R(0.32), 'foot_L': R(-0.22),
    'arm_R': R(-0.12, 0.12, 0), 'fore_R': R(-0.6), 'hand_R': R(0.05),
    'arm_L': R(-0.25, -0.16, 0), 'fore_L': R(-1.05, 0, 0.15), 'shield': R(0, 0, -0.1),
    'wing_R': R(0, 0.08, -0.55), 'wing_L': R(0, -0.08, 0.55), 'wmid_R': R(0, -0.1, -0.5), 'wmid_L': R(0, 0.1, 0.5),
    'wtip_R': R(0, -0.15, -0.35), 'wtip_L': R(0, 0.15, 0.35),
    'tab_F': R(0.05), 'tab_B': R(0.08), 'tail': R(0.1), 'tail2': R(0.05), 'tail3': R(-0.1),
    'aims': {'lance': (0.5, 0, 0)},
})


def wings(open_=0.0, up=0.0, mid=0.0, tip=0.0, midup=0.0):
    """open_ > 0 swings the wings out of their folded rest (spread), up > 0 raises them, mid/tip unfold the outer parts."""
    return {'wing_R': R(0, up, open_), 'wing_L': R(0, -up, -open_), 'wmid_R': R(0, midup, mid), 'wmid_L': R(0, -midup, -mid),
            'wtip_R': R(0, 0, tip), 'wtip_L': R(0, 0, -tip)}


SPRINGS = {
    'tab_F': dict(w=0.5, z=0.35, kv=(6, 0, 0)), 'tab_B': dict(w=0.45, z=0.35, kv=(5, 0, 0)),
    'tail': dict(w=0.5, z=0.4, g=0.8, kv=(3, 0, 0)), 'tail2': dict(w=0.45, z=0.35, kv=(2, 0, 0)), 'tail3': dict(w=0.4, z=0.3),
    'wmid_R': dict(w=0.7, z=0.5, g=0.6), 'wmid_L': dict(w=0.7, z=0.5, g=0.6),
    'wtip_R': dict(w=0.6, z=0.4, g=0.8), 'wtip_L': dict(w=0.6, z=0.4, g=0.8),
    'halo': dict(w=0.35, z=0.3, g=0.7), 'pennon': dict(w=0.5, z=0.3, g=0.5),
}


def act_idle(u):
    n = 60
    def pf(f):
        t = 2 * math.pi * f / n; b = math.sin(t); b2 = math.sin(2 * t)
        look = math.sin(t - 0.8) ** 3
        return merge(STANCE, {
            'chest': R(-0.04 * b, 0, 0.03 * look), 'spine': R(0.015 * b), 'head': R(0.03 * math.sin(t + 0.6), 0, 0.18 * look),
            'hips': {'l': (0.012 * b, 0, -0.012 * (1 - math.cos(t))), 'r': (0, 0, 0.02 * b)},
            'arm_R': R(0.03 * b, 0.02 * b, 0), 'arm_L': R(0.03 * b, -0.02 * b, 0), 'hand_R': R(0.04 * b2),
            'halo': {'l': (0, 0, 0.035 * math.sin(t)), 'r': (0.08 * math.sin(t), 0, 0.15 * math.sin(t))},
            'pennon': R(0, 0, 0.3 * math.sin(t * 2)),
            'tail': R(0.06 * b, 0, 0.25 * math.sin(t)), 'tail2': R(0, 0, 0.3 * math.sin(t - 0.8)), 'tail3': R(0, 0, 0.3 * math.sin(t - 1.6)),
            'aims': {'lance': (0.5 + 0.04 * b2, 0.03 * look, 0)},
        }, wings(0.1 * max(0, b) ** 2, 0.06 * b, 0.12 * max(0, math.sin(t - 0.3)) ** 2, 0.1 * max(0, math.sin(t - 0.5))))
    bake_action(u, pf, n, SPRINGS, loop=True)


def act_walk(u):
    n = 24
    def pf(f):
        t = 2 * math.pi * f / n; s, c = math.sin(t), math.cos(t)
        legR, legL = -0.5 * s, 0.5 * s
        kR = max(0, math.sin(t + 1.3)) ** 1.5 * 0.95; kL = max(0, math.sin(t + 1.3 + math.pi)) ** 1.5 * 0.95
        return merge(STANCE, {
            'hips': {'l': (0.03 * s, 0, -0.045 * abs(c) + 0.015), 'r': (0.04, 0, 0.12 * s)},
            'spine': R(0.03, 0, -0.07 * s), 'chest': R(0.03 * abs(c), 0, -0.08 * s), 'head': R(-0.03 * abs(c), 0, 0.08 * s),
            'thigh_R': R(legR), 'shin_R': R(kR), 'foot_R': R(-legR * 0.5 - kR * 0.45),
            'thigh_L': R(legL), 'shin_L': R(kL), 'foot_L': R(-legL * 0.5 - kL * 0.45),
            'arm_L': R(0.1 * s), 'arm_R': R(-0.12 * s, 0, 0), 'fore_R': R(0.05 * c),
            'aims': {'lance': (0.62 + 0.05 * math.sin(2 * t), 0, 0)},
            'pennon': R(0, 0, 0.35 * math.sin(t * 2) - 0.25),
            'tail': R(-0.05, 0, 0.22 * s), 'tail2': R(0, 0, 0.25 * math.sin(t - 0.9)), 'tail3': R(0, 0, 0.3 * math.sin(t - 1.8)),
            'tab_F': R(-0.25 * max(0, -legR) - 0.25 * max(0, -legL)),
            'halo': {'l': (0, 0, 0.02 * abs(s))},
        }, wings(0.04 * c, 0.05 * math.sin(2 * t), 0.0, 0.0))
    bake_action(u, pf, n, SPRINGS, loop=True)


def act_attack(u):
    ready = merge(STANCE, {'aims': {'lance': (1.25, 0, 0)}, 'arm_R': R(-0.25, 0.12, 0), 'fore_R': R(-0.9)})
    wind = merge(STANCE, {'root': Lo(0, 0.08, 0), 'hips': {'l': (0, 0.0, -0.08), 'r': (-0.06, 0, -0.35)}, 'spine': R(-0.08, 0, -0.18), 'chest': R(-0.06, 0, -0.15),
        'arm_R': R(0.8, 0.3, 0.1), 'fore_R': R(-1.5), 'hand_R': R(0.1), 'aims': {'lance': (math.pi / 2 - 0.1, 0, 0.08)},
        'thigh_R': R(-0.05), 'shin_R': R(0.6), 'thigh_L': R(-0.55), 'shin_L': R(0.55), 'foot_L': R(0.05),
        'arm_L': R(-0.55, -0.25, 0), 'head': R(-0.02, 0, 0.12)}, wings(0.45, 0.35, 0.3, 0.2))
    thrust = merge(STANCE, {'root': Lo(0, -0.22, 0), 'hips': {'l': (0, -0.05, -0.12), 'r': (0.18, 0, 0.35)}, 'spine': R(0.15, 0, 0.18), 'chest': R(0.15, 0, 0.15),
        'arm_R': R(-1.25, 0.12, 0), 'fore_R': R(-0.12), 'hand_R': R(0.0), 'aims': {'lance': (math.pi / 2 + 0.06, 0, -0.04)},
        'thigh_R': R(0.25), 'shin_R': R(0.35), 'foot_R': R(-0.35), 'thigh_L': R(-1.0), 'shin_L': R(0.95), 'foot_L': R(-0.1),
        'arm_L': R(0.35, -0.35, 0), 'head': R(-0.3)}, wings(0.1, -0.35, 0.0, -0.15))
    over = merge(thrust, {'root': Lo(0, -0.27, 0), 'spine': R(0.05), 'arm_R': R(-0.08), 'aims': {'lance': (math.pi / 2 + 0.12, 0, -0.06)}})
    keys = [(0, ready), (8, wind, 'in'), (11, thrust, 'out'), (14, over), (17, thrust), (27, ready)]
    bake_action(u, sampler(keys), 27, SPRINGS)


def act_ability(u):
    # Lance charge: the wings flare wide, the lance rises and swings down level, then a driving lunge
    ready = merge(STANCE, {'aims': {'lance': (1.25, 0, 0)}, 'arm_R': R(-0.25, 0.12, 0), 'fore_R': R(-0.9)})
    flare = merge(STANCE, {'root': Lo(0, 0.1, 0.04), 'hips': {'l': (0, 0, 0.04), 'r': (-0.12, 0, 0)}, 'spine': R(-0.15), 'chest': R(-0.18), 'head': R(-0.3),
        'arm_R': R(-1.9, 0.35, 0), 'fore_R': R(-0.35), 'aims': {'lance': (0.12, 0, -0.1)},
        'arm_L': R(-0.5, -0.4, 0), 'thigh_R': R(-0.1), 'shin_R': R(0.2), 'thigh_L': R(-0.45), 'shin_L': R(0.35)},
        wings(0.6, 0.3, 0.55, 0.4, 0.15))
    level = merge(STANCE, {'root': Lo(0, 0.12, 0), 'hips': {'l': (0, 0.02, -0.14), 'r': (0.05, 0, -0.2)}, 'spine': R(0.12, 0, -0.1), 'chest': R(0.1, 0, -0.1), 'head': R(-0.25),
        'arm_R': R(0.3, 0.25, 0), 'fore_R': R(-1.4), 'aims': {'lance': (math.pi / 2, 0, 0.0)},
        'thigh_R': R(-0.1), 'shin_R': R(0.95), 'foot_R': R(-0.4), 'thigh_L': R(-0.9), 'shin_L': R(1.0), 'foot_L': R(-0.05),
        'arm_L': R(-0.6, -0.3, 0)}, wings(0.62, 0.42, 0.6, 0.45, 0.2))
    lunge = merge(STANCE, {'root': Lo(0, -0.75, -0.02), 'hips': {'l': (0, -0.05, -0.16), 'r': (0.3, 0, 0.3)}, 'spine': R(0.18, 0, 0.12), 'chest': R(0.15, 0, 0.1), 'head': R(-0.4),
        'arm_R': R(-1.2, 0.15, 0), 'fore_R': R(-0.15), 'aims': {'lance': (math.pi / 2 + 0.05, 0, -0.03)},
        'thigh_R': R(0.5), 'shin_R': R(0.3), 'foot_R': R(-0.4), 'thigh_L': R(-1.25), 'shin_L': R(0.95), 'foot_L': R(0.0),
        'arm_L': R(0.3, -0.35, 0)}, wings(0.4, -0.55, 0.1, -0.2))
    over = merge(lunge, {'root': Lo(0, -0.85, -0.04), 'aims': {'lance': (math.pi / 2 + 0.12, 0, -0.05)}}, wings(0.25, -0.2, 0, 0))
    keys = [(0, ready), (7, flare), (12, level, 'in'), (16, lunge, 'out'), (19, over), (23, lunge), (32, ready)]
    bake_action(u, sampler(keys), 32, SPRINGS)


def act_die(u):
    hit = merge(STANCE, {'root': Lo(0, 0.12, 0), 'hips': {'l': (0, 0.05, 0), 'r': (-0.25, 0, 0.1)}, 'spine': R(-0.25), 'chest': R(-0.22), 'head': R(-0.6, 0, 0.2),
        'arm_R': R(0.3, 0.5, 0), 'arm_L': R(0.2, -0.6, 0), 'fore_L': R(-0.6), 'aims': {'lance': (-0.2, -0.3, 0)},
        'halo': {'l': (0, 0.05, 0.1), 'r': (0.4, 0.3, 0)}}, wings(0.6, 0.6, 0.4, 0.3))
    kneel = merge(STANCE, {'root': Lo(0, 0.1, 0), 'hips': {'l': (0, 0.05, -0.42), 'r': (0.25, 0, 0)}, 'thigh_R': R(-1.45), 'shin_R': R(1.7), 'foot_R': R(-0.55),
        'thigh_L': R(-0.5), 'shin_L': R(2.0), 'foot_L': R(-1.4), 'spine': R(0.3), 'chest': R(0.25), 'head': R(0.4),
        'arm_R': R(0.25, 0.45, 0), 'fore_R': R(-0.3), 'arm_L': R(0.15, -0.35, 0), 'fore_L': R(-0.35), 'aims': {'lance': (0.6, -1.2, 0)},
        'halo': {'l': (0, 0.1, -0.12), 'r': (0.9, 0.5, 0), 's': (0.6, 0.6, 0.6)}, 'embers': {'l': (0, 0, -0.1), 's': (0.8, 0.8, 0.8)}},
        wings(0.85, -0.3, 0.3, 0.4))
    flare = merge(kneel, {'chest': R(-0.25), 'head': R(-0.55), 'spine': R(0.05), 'arm_R': R(-0.4, 0.9, 0), 'arm_L': R(-0.4, -0.9, 0),
        'halo': {'l': (0, 0.2, 0.2), 's': (0.01, 0.01, 0.01)}, 'embers': {'l': (0, 0.05, 0.25), 's': (1.5, 1.5, 1.5)}}, wings(1.0, 0.6, 0.6, 0.4))
    fall = merge(STANCE, {'root': {'r': (1.4, 0, 0.35), 'l': (0, 0.05, 0.14)}, 'hips': R(-0.1), 'spine': R(0.05), 'head': R(-0.3, 0, 0.6),
        'thigh_R': R(-0.15, 0.1, 0), 'shin_R': R(0.5), 'thigh_L': R(-0.35, -0.1, 0), 'shin_L': R(0.9), 'foot_L': R(0.3),
        'arm_R': R(-0.6, 1.1, 0), 'fore_R': R(-0.3), 'arm_L': R(-0.4, -1.1, 0), 'fore_L': R(-0.3), 'aims': {'lance': (1.57, -1.2, 0)},
        'halo': Sc(0.01), 'embers': {'l': (0, 0.0, 0.7), 's': (1.8, 1.8, 2.4)}}, wings(0.5, 0.3, 0.2, 0.1))
    bounce = merge(fall, {'root': {'r': (1.32, 0, 0.35), 'l': (0, 0.05, 0.2)}})
    ash = merge(fall, {'halo': Sc(0.01), 'embers': {'l': (0, 0.0, 1.3), 's': (0.01, 0.01, 0.01)},
        'wing_R': {'r': (0, 0.3, 0.5), 's': (0.01, 0.01, 0.01)}, 'wing_L': {'r': (0, -0.3, -0.5), 's': (0.01, 0.01, 0.01)},
        'tail': {'r': (0.4, 0, 0), 's': (0.01, 0.01, 0.01)}})
    keys = [(0, STANCE), (4, hit, 'out'), (13, kneel), (18, kneel), (22, flare), (30, fall, 'in'), (33, bounce), (36, fall), (50, ash), (56, ash)]
    bake_action(u, sampler(keys), 56, SPRINGS)


if __name__ == '__main__':
    u = Unit('fallen_lancer', BONES, PAINT)
    lighten(u)
    build(u)
    print('TRIS', u.tris())
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False),
              ('ability', act_ability, False), ('die', act_die, False)],
             frames={'attack': [0, 6, 8, 11, 14, 22], 'ability': [0, 7, 12, 16, 19, 28], 'die': [4, 13, 22, 30, 40, 56]},
             hit=11, ability_hit=16)
