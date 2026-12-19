# Rimefiend (Warband): a frost demon archer. Deep frost-blue skin split by glowing rime cracks, a fanged demon face
# with burning eyes, two huge curling horns of ice, a crest of ice crystals, digitigrade legs on clawed feet with ice
# talons, a spined tail ending in an ice spade, leather pauldrons sprouting big ice crystals over team cloth, a team
# tabard front and back under a laced leather jerkin, a back quiver of frost arrows, and a big recurve bow carved from
# ice with glowing ears.
#
# The bow is held in the unit's right hand (-X), as in the game; the left hand (+X) draws. The string is two bones
# (strU, strD) re-aimed every frame at the drawing hand, the limbs flex as it is drawn, and the nocked arrow has its
# own bone that vanishes at the release frame.
# Ability (Ice spikes): the bow swings aside, a cluster of ice spikes grows in the free claw, he rears back with it
# held high, then hurls it with a full-body throw.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import bpy, bmesh
from kit import Unit, R, Lo, Sc, merge
from mathutils import Vector, Matrix, Quaternion
from races import horn, claws, flat
from race_demons import (demon_face, digi_leg, digi_joints, chain_tail, limb_crack, embers, spine_row,
                         sampler, bake_action, lighten, pauldron)

V = Vector

PAINT = {
    'leather':  ('#6e4630', 'leather'),
    'leatherD': ('#4a2e20', 'leather'),
    'team':     ('#e9e5df', 'cloth'),
    'teamD':    ('#c9c3bb', 'cloth'),
    'frost':    ('#8cc8ec', 'fabric'),
    'frostD':   ('#4f8cb8', 'fabric'),
    'gold':     ('#c9963c', 'gold'),
    'steel':    ('#4a5468', 'metal'),
    'skin':     ('#5f80bd', 'skin'),      # frost-blue demon skin, a step darker than Classic
    'skinD':    ('#3b5288', 'skin'),
    'ice':      ('#bfe8fa', 'metal'),
    'iceS':     ('#b5e3f7', 'stone'),
    'iceD':     ('#6fa8cc', 'stone'),
    'claw':     ('#d8f2ff', 'bone'),      # frozen claws
    'woodD':    ('#3f4b60', 'wood'),
    'string':   ('#f2e7cf', 'fabric'),
    'ink':      ('#141020', 'fabric'),
    'glow':     ('#e8f6ff', 'glow'),
    'eye':      ('#f2fbff', 'glow'),
}

GRIP = Vector((0, -0.01, -0.075))           # the fist's centre, from the wrist
HAND_R, HAND_L = Vector((-0.36, -0.01, 0.95)), Vector((0.36, -0.01, 0.95))
G = HAND_R + GRIP                           # the bow's grip
NOCK = HAND_L + GRIP                        # the nocked arrow sits in the drawing fist
BOW_TIP = 0.84                              # grip to the string nocks, up and down
BRACE = 0.25                                # the string sits this far behind the grip
MID = G + Vector((0, BRACE, 0))             # the string's middle at rest
REST = Vector((0.04, 0, 0.06))              # the arrow rest, beside the grip (bow frame)
QTOP = Vector((0.23, 0.33, 1.64))           # quiver mouth and foot (chest frame)
QBOT = Vector((-0.05, 0.31, 1.0))
HEADC = Vector((0, -0.06, 1.72))            # the centre of the head
ANCHOR = Vector((0.07, -0.16, 1.63))        # the drawing hand's anchor at the cheek (head frame)
HIP = 0.95
KR, HR, AR = digi_joints((-0.15, 0, HIP))
KL, HL, AL = digi_joints((0.15, 0, HIP))

BONES = {
    'root':    (None,      (0, 0, 0)),
    'hips':    ('root',    (0, 0, HIP)),
    'spine':   ('hips',    (0, 0, 1.07)),
    'chest':   ('spine',   (0, 0, 1.3)),
    'head':    ('chest',   (0, -0.02, 1.55)),
    'jaw':     ('head',    (0, -0.12, 1.66)),
    'tail':    ('hips',    (0, 0.16, 0.94)),
    'tail2':   ('tail',    (0, 0.5, 0.62)),
    'tail3':   ('tail2',   (0.04, 0.78, 0.32)),
    'tab_F':   ('hips',    (0, -0.19, 1.0)),
    'tab_B':   ('hips',    (0, 0.18, 1.0)),
    'arm_R':   ('chest',   (-0.32, 0, 1.47)),
    'fore_R':  ('arm_R',   (-0.35, 0, 1.2)),
    'hand_R':  ('fore_R',  tuple(HAND_R)),
    'bow':     ('hand_R',  tuple(G)),
    'limbU':   ('bow',     tuple(G)),
    'limbD':   ('bow',     tuple(G)),
    'strU':    ('limbU',   tuple(G + Vector((0, BRACE, BOW_TIP)))),
    'strD':    ('limbD',   tuple(G + Vector((0, BRACE, -BOW_TIP)))),
    'arm_L':   ('chest',   (0.32, 0, 1.47)),
    'fore_L':  ('arm_L',   (0.35, 0, 1.2)),
    'hand_L':  ('fore_L',  tuple(HAND_L)),
    'arrow':   ('hand_L',  tuple(NOCK)),
    'shards':  ('hand_L',  tuple(NOCK + Vector((0, -0.06, -0.02)))),
    'thigh_R': ('hips',    (-0.15, 0, HIP)),
    'shin_R':  ('thigh_R', tuple(KR)),
    'foot_R':  ('shin_R',  tuple(AR)),
    'thigh_L': ('hips',    (0.15, 0, HIP)),
    'shin_L':  ('thigh_L', tuple(KL)),
    'foot_L':  ('shin_L',  tuple(AL)),
    'embers':  ('root',    (0, 0, 1.0)),
}


def fixn(o):
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data); bm.free()
    return o

def tube(u, mat, bone, pts, radii, n=8, side=(1, 0, 0), flat=1.0, smooth=True):
    """A tube along a polyline, its radius varying point by point; flat squashes it across `side`."""
    pts = [Vector(p) for p in pts]; m = len(pts)
    verts, faces = [], []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, m - 1)] - pts[max(i - 1, 0)]).normalized()
        s = Vector(side); s = s - t * s.dot(t)
        if s.length < 1e-6: s = t.orthogonal()
        s.normalize(); w = t.cross(s)
        for j in range(n):
            a = 2 * math.pi * j / n
            verts.append(p + s * (radii[i] * math.cos(a)) + w * (radii[i] * flat * math.sin(a)))
    for i in range(m - 1):
        for j in range(n):
            a, b = i * n + j, i * n + (j + 1) % n
            faces.append((a, b, b + n, a + n))
    faces.append(tuple(range(n))[::-1]); faces.append(tuple(range((m - 1) * n, m * n)))
    return fixn(u.poly(mat, bone, verts, faces, smooth=smooth))

def sheet(u, mat, bone, fn, nu, nv, thick=0.02):
    """A cloth sheet: fn(s, t) gives the point for s, t in 0..1."""
    verts = [tuple(fn(i / nu, j / nv)) for j in range(nv + 1) for i in range(nu + 1)]
    faces = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
    return fixn(u.poly(mat, bone, verts, faces, solid=thick, smooth=True))


# ---------- the build ----------
def build_bow(u):
    """An ivory recurve: the limbs bow out toward the target, curl back toward the archer, and the ears flick forward
    again past the string nocks, each ear tipped with a storm spark."""
    line = [(0.0, 0.1), (-0.03, 0.26), (0.0, 0.43), (0.09, 0.6), (0.19, 0.73), (BRACE, BOW_TIP), (0.22, 0.93), (0.14, 1.01), (0.07, 1.05)]
    rad = [0.046, 0.044, 0.04, 0.036, 0.032, 0.028, 0.025, 0.021, 0.017]
    for s, lb in ((1, 'limbU'), (-1, 'limbD')):
        pts = [G + Vector((0, y, s * z)) for y, z in line]
        tube(u, 'ice', lb, pts, rad, n=8, side=(1, 0, 0), flat=0.7)
        tube(u, 'iceD', lb, [G + Vector((0, y - 0.004, s * z)) for y, z in line[5:]], [r * 1.12 for r in rad[5:]], n=6, side=(1, 0, 0), flat=0.75)
        u.ball('glow', lb, 0.045, G + Vector((0, 0.06, s * 1.07)), scale=(1, 1, 1.4), seg=8, rings=5)
        u.cyl('frost', lb, 0.04, 0.04, 0.05, G + Vector((0, -0.01, s * 0.24)), rot=(0.12 * s, 0, 0), n=8)  # cloth wraps
        u.cyl('gold', lb, 0.037, 0.037, 0.018, G + Vector((0, -0.016, s * 0.2)), rot=(0.1 * s, 0, 0), n=8)
        u.cyl('gold', lb, 0.03, 0.03, 0.02, G + Vector((0, BRACE - 0.005, s * BOW_TIP)), n=8)  # string nock rings
    # riser: a carved ivory block, leather grip, a glowing storm rune on its back
    u.box('iceD', 'bow', (0.055, 0.075, 0.27), G + Vector((0, -0.012, 0)), bevel=0.02)
    u.cyl('leatherD', 'bow', 0.042, 0.042, 0.13, G, n=8)
    u.box('glow', 'bow', (0.03, 0.02, 0.09), G + Vector((0, -0.052, 0.0)), rot=(0, 0.6, 0), bevel=0.005)
    for s in (1, -1):  # ice shards growing off the back of the limbs
        for z, ln in ((0.3, 0.16), (0.47, 0.13), (0.64, 0.1)):
            b = G + Vector((0, -0.02, s * z))
            u.spike('iceS', 'limbU' if s > 0 else 'limbD', b, b + Vector((0.0, -ln, s * ln * 0.6)), 0.032, n=4)
    u.box('gold', 'bow', (0.06, 0.08, 0.02), G + Vector((0, -0.012, 0.075)), bevel=0.006)
    u.box('gold', 'bow', (0.06, 0.08, 0.02), G + Vector((0, -0.012, -0.075)), bevel=0.006)
    for s, sb in ((1, 'strU'), (-1, 'strD')):
        u.limb('string', sb, G + Vector((0, BRACE, s * BOW_TIP)), MID, 0.012, n=5)

def build_arrow(u):
    """The nocked arrow along +Z from the nock in the drawing hand: a shaft, an ice head with a frost glow, frost fletching."""
    n0 = NOCK
    u.cyl('woodD', 'arrow', 0.012, 0.012, 0.8, n0 + Vector((0, 0, 0.4)), n=6)
    u.cyl('ice', 'arrow', 0.06, 0.0, 0.2, n0 + Vector((0, 0, 0.86)), n=4, smooth=False)
    u.cyl('woodD', 'arrow', 0.017, 0.017, 0.03, n0 + Vector((0, 0, 0.785)), n=6)
    u.ball('glow', 'arrow', 0.03, n0 + Vector((0, 0, 0.84)), scale=(1, 1, 1.6), seg=6, rings=4)
    for k in range(3):
        a = 2 * math.pi * k / 3
        d = Vector((math.cos(a), math.sin(a), 0))
        u.poly('frost', 'arrow', [n0 + d * 0.012 + Vector((0, 0, 0.05)), n0 + d * 0.012 + Vector((0, 0, 0.2)),
                                  n0 + d * 0.05 + Vector((0, 0, 0.08)), n0 + d * 0.045 + Vector((0, 0, 0.04))], solid=0.008)

def build_quiver(u):
    ax = (QTOP - QBOT).normalized()
    pts = [QBOT + ax * t for t in (0.0, 0.03, 0.25, 0.5, 0.75, 0.6 + 0.0)]
    pts = [QBOT, QBOT + ax * 0.02, QBOT.lerp(QTOP, 0.3), QBOT.lerp(QTOP, 0.7), QTOP]
    tube(u, 'leather', 'chest', pts, [0.06, 0.075, 0.078, 0.083, 0.088], n=10, side=(0, 1, 0))
    u.limb('leatherD', 'chest', QBOT - ax * 0.02, QBOT + ax * 0.05, 0.072, 0.08, n=10)
    for t, mat, r in ((0.97, 'gold', 0.094), (0.35, 'leatherD', 0.084), (0.62, 'leatherD', 0.089)):
        p = QBOT.lerp(QTOP, t)
        rot = ax.to_track_quat('Z', 'Y').to_euler()
        u.torus(mat, 'chest', r, 0.014, p, rot=tuple(rot), seg=12, rseg=4)
    # arrows sticking out with frost fletching
    side = ax.cross(Vector((0, 1, 0))).normalized(); back = ax.cross(side)
    for k, (ds, db, ln) in enumerate(((-0.035, 0.0, 0.17), (0.0, 0.03, 0.22), (0.035, -0.005, 0.19), (0.0, -0.035, 0.15), (0.02, 0.03, 0.2))):
        b = QTOP + side * ds + back * db
        tip = b + ax * ln
        u.limb('woodD', 'chest', b - ax * 0.05, tip, 0.011, n=5)
        mat = 'frost' if k % 2 == 0 else 'frostD'
        for sgn in (-1, 1):
            d = (side * sgn * 0.8 + back * 0.4).normalized()
            u.poly(mat, 'chest', [tip - ax * 0.02, tip - ax * 0.16, tip - ax * 0.13 + d * 0.045, tip - ax * 0.03 + d * 0.04], solid=0.008)
        u.cyl('woodD', 'chest', 0.015, 0.015, 0.025, tip, rot=tuple(ax.to_track_quat('Z', 'Y').to_euler()), n=5)
# ---------- posing ----------
def posed(u, bone, p):
    return u.ao.pose.bones[bone].matrix @ (Vector(p) - u.H[bone])

def ik(u, side, target, pole):
    """Two-bone IK by aims: the upper arm, forearm and hand so the fist's centre lands on target."""
    pbs, H = u.ao.pose.bones, u.H
    up, lo, ha = 'arm' + side, 'fore' + side, 'hand' + side
    S = pbs[up].matrix.to_translation()
    r1 = H[lo] - H[up]; r2 = (H[ha] + GRIP) - H[lo]
    l1, l2 = r1.length, r2.length
    d = Vector(target) - S
    D = max(abs(l1 - l2) + 1e-3, min(d.length, (l1 + l2) * 0.999)); dn = d.normalized()
    a = (l1 * l1 - l2 * l2 + D * D) / (2 * D); h = math.sqrt(max(0.0, l1 * l1 - a * a))
    pv = Vector(pole); pv = (pv - dn * pv.dot(dn)).normalized()
    E = S + dn * a + pv * h; T = S + dn * D
    q1 = r1.normalized().rotation_difference((E - S).normalized())
    q2 = r2.normalized().rotation_difference((T - E).normalized())
    e1, e2 = tuple(q1.to_euler('XYZ')), tuple(q2.to_euler('XYZ'))
    return {up: e1, lo: e2, ha: e2}

def KP(u, f, P, ikspec=None, aimfn=None):
    """Key a pose; ikspec {side: (target_fn(u), pole)} places the fists, aimfn {bone: fn(u) -> euler} aims from the pose."""
    P = dict(P)
    u.key(f, P)
    if ikspec or aimfn:
        aims = {}
        for side, (tf, pole) in (ikspec or {}).items(): aims.update(ik(u, side, tf(u), pole))
        if aims:
            P2 = dict(P); P2['aims'] = dict(aims); P2['aims'].update({k: v for k, v in P.get('aims', {}).items() if k not in aims})
            u.key(f, P2); P = P2
        if aimfn:
            extra = {k: fn(u) for k, fn in aimfn.items()}
            P3 = dict(P); P3['aims'] = dict(P.get('aims', {})); P3['aims'].update(extra)
            u.key(f, P3)

def interp(keys, f):
    if f <= keys[0][0]: return keys[0][1]
    for (f0, v0), (f1, v1) in zip(keys, keys[1:]):
        if f <= f1: return v0 + (v1 - v0) * (f - f0) / (f1 - f0)
    return keys[-1][1]

FLEX = 0.16

def rig_pass(u, n, pull, aimw, show):
    """Per frame: flex the limbs, aim the two string halves at the drawing hand, lay the arrow on the bow and show it."""
    ao, H = u.ao, u.H; pbs = ao.pose.bones; scn = u.scn
    last = None
    for f in range(n + 1):
        scn.frame_set(f); bpy.context.view_layer.update()
        p, w, vis = interp(pull, f), interp(aimw, f), interp(show, f)
        pbs['limbU'].rotation_euler = (-FLEX * p, 0, 0); pbs['limbD'].rotation_euler = (FLEX * p, 0, 0)
        for b in ('limbU', 'limbD'): pbs[b].keyframe_insert('rotation_euler', frame=f)
        bpy.context.view_layer.update()
        nock = pbs['arrow'].matrix.to_translation()
        for sb, lb in (('strU', 'limbU'), ('strD', 'limbD')):
            pb = pbs[sb]
            tip = posed(u, lb, H[sb]); mid = posed(u, lb, MID)
            d0 = MID - H[sb]; l0 = d0.length
            v = mid.lerp(nock, p) - tip
            q = d0.normalized().rotation_difference(v.normalized())
            pb.matrix = Matrix.Translation(tip) @ q.to_matrix().to_4x4() @ Matrix.Diagonal((1, 1, v.length / l0, 1))
            bpy.context.view_layer.update()
            pb.location = (0, 0, 0)
            for path in ('rotation_euler', 'scale', 'location'): pb.keyframe_insert(path, frame=f)
        pa = pbs['arrow']
        loc, rot, sc = pa.matrix.decompose()
        rest = posed(u, 'bow', G + REST)
        qa = Vector((0, 0, 1)).rotation_difference((rest - loc).normalized())
        q = rot.slerp(qa, w) if w > 0 else rot
        s = 1.0 if vis > 0.5 else 0.01
        pa.matrix = Matrix.Translation(loc) @ q.to_matrix().to_4x4() @ Matrix.Diagonal((s, s, s, 1))
        bpy.context.view_layer.update()
        e = pa.rotation_euler.copy()
        if last is not None: e.make_compatible(last)
        pa.rotation_euler = e; last = e.copy(); pa.location = (0, 0, 0); pa.scale = (s, s, s)
        for path in ('rotation_euler', 'scale', 'location'): pa.keyframe_insert(path, frame=f)




# ---------- the build ----------
def build(u):
    H = u.H
    side = lambda sx, name: name + ('_L' if sx > 0 else '_R')
    # ----- legs: digitigrade frost-blue legs, frost wraps, ice knee crystals, clawed feet with ice talons -----
    for sx in (-1, 1):
        th, sh, ft = side(sx, 'thigh'), side(sx, 'shin'), side(sx, 'foot')
        knee, hock, ank = digi_leg(u, th, sh, ft, (0.15 * sx, 0, HIP), 1.0, 'skin', 'skinD', 'skinD', glow='glow', talons='claw')
        u.ball('iceD', sh, 0.085, knee + V((0, -0.04, 0.01)), scale=(1, 0.85, 1.0), seg=8, rings=5)
        u.spike('iceS', sh, knee + V((0, -0.08, 0.02)), knee + V((0.03 * sx, -0.26, 0.16)), 0.05, n=5)
        u.spike('iceS', sh, knee + V((0.05 * sx, -0.05, 0.03)), knee + V((0.14 * sx, -0.14, 0.14)), 0.035, n=4)
        for t in (0.3, 0.55, 0.8):
            p = knee.lerp(hock, t)
            u.torus('frostD' if t != 0.55 else 'frost', sh, 0.09 - 0.02 * t, 0.018, p, rot=(0.95, 0, 0), seg=10, rseg=4)
        u.spike('iceS', sh, hock + V((0, 0.03, 0.03)), hock + V((0.02 * sx, 0.18, 0.14)), 0.035, n=4)
    # ----- hips: a leather kilt, belt with gold buckle, big team tabards front and back, a frost sash -----
    u.box('leather', 'hips', (0.42, 0.3, 0.22), (0, 0, 0.94), taper=(1.1, 1.05), bevel=0.06)
    u.box('leatherD', 'hips', (0.47, 0.34, 0.07), (0, 0, 1.02), bevel=0.02)
    u.box('gold', 'hips', (0.1, 0.04, 0.09), (0, -0.18, 1.02), bevel=0.015)
    u.ball('glow', 'hips', 0.026, (0, -0.205, 1.02), scale=(1, 0.6, 1.1), seg=6, rings=4)
    for sx in (-1, 1):
        u.box('leather', 'hips', (0.16, 0.22, 0.2), (0.23 * sx, -0.0, 0.9), rot=(0, -0.3 * sx, 0), bevel=0.035)
        u.box('leatherD', 'hips', (0.09, 0.08, 0.1), (0.2 * sx, -0.16, 0.95), bevel=0.02)   # pouches
    tab = [(-0.15, 0.0), (0.15, 0.0), (0.16, -0.36), (0.08, -0.3), (0.03, -0.44), (-0.03, -0.32), (-0.09, -0.42), (-0.16, -0.34)]
    u.plate('frostD', 'tab_F', [(x * 1.14, z * 1.05 + 0.012) for x, z in tab], (0, -0.19, 1.0), rot=(-0.1, 0, 0), thick=0.02)
    u.plate('team', 'tab_F', tab, (0, -0.2, 0.995), rot=(-0.1, 0, 0), thick=0.024)
    snow = []
    for i in range(12):
        a = math.pi / 2 + i * math.pi / 6; r = 0.075 if i % 2 == 0 else 0.03
        snow.append((r * math.cos(a), r * math.sin(a) - 0.17))
    u.plate('frost', 'tab_F', snow, (0, -0.225, 0.995), rot=(-0.1, 0, 0), thick=0.014)   # a frost-star sigil
    tabB = [(x * 1.25, z * 1.2) for x, z in tab]
    u.plate('frostD', 'tab_B', [(x * 1.12, z * 1.04 + 0.012) for x, z in tabB], (0, 0.19, 1.0), rot=(0.12, 0, 0), thick=0.02)
    u.plate('teamD', 'tab_B', tabB, (0, 0.2, 0.995), rot=(0.12, 0, 0), thick=0.024)
    # ----- tail: spined, ending in an ice spade -----
    tp = [V((0, 0.14, 0.95)), V((0, 0.32, 0.82)), V((0, 0.48, 0.64)), V((0.02, 0.62, 0.46)), V((0.06, 0.76, 0.32)), V((0.13, 0.9, 0.22)), V((0.22, 1.02, 0.18))]
    chain_tail(u, ['tail', 'tail', 'tail2', 'tail2', 'tail3', 'tail3'], tp, 0.07, 'skin', tipmat='iceS', spines='iceS')
    # ----- torso: team tunic, laced leather jerkin, a crossed baldric, a frost fur collar, spine crystals -----
    u.box('team', 'spine', (0.42, 0.29, 0.26), (0, 0, 1.13), taper=(1.12, 1.08), bevel=0.08)
    u.box('team', 'chest', (0.54, 0.34, 0.32), (0, 0, 1.37), taper=(1.12, 1.0), bevel=0.1, seg=2)
    u.box('leather', 'chest', (0.44, 0.08, 0.32), (0, -0.15, 1.33), taper=(1.12, 1.0), bevel=0.035)
    u.box('leather', 'chest', (0.44, 0.08, 0.32), (0, 0.15, 1.35), taper=(1.12, 1.0), bevel=0.035)
    u.box('leatherD', 'spine', (0.4, 0.08, 0.13), (0, -0.13, 1.12), bevel=0.025)
    for k in range(3):   # laces
        u.box('frost', 'chest', (0.12, 0.02, 0.018), (0, -0.195, 1.24 + 0.08 * k), bevel=0.0)
    u.box('leatherD', 'chest', (0.07, 0.03, 0.7), (0.0, -0.205, 1.3), rot=(0, -0.72, 0), bevel=0.01)
    u.box('gold', 'chest', (0.06, 0.035, 0.06), (-0.03, -0.225, 1.28), rot=(0, -0.72, 0), bevel=0.01)
    u.box('leatherD', 'chest', (0.07, 0.03, 0.58), (0.0, 0.2, 1.3), rot=(0, 0.72, 0), bevel=0.01)
    u.torus('frost', 'chest', 0.16, 0.055, (0, 0.0, 1.5), rot=(0.1, 0, 0), seg=14, rseg=5)
    for i in range(7):   # shaggy rime fur round the collar
        a = math.pi * (0.15 + 0.7 * i / 6)
        p = V((0.16 * math.cos(a + math.pi / 2 + 0.3), 0.16 * math.sin(a + math.pi / 2 + 0.3), 1.49))
        u.spike('frostD' if i % 2 else 'frost', 'chest', p, p + V((0.06 * math.cos(a + math.pi / 2 + 0.3), 0.05 * math.sin(a + math.pi / 2 + 0.3), -0.1)), 0.04, n=4)
    for sx in (-1, 1): u.spike('iceS', 'chest', (0.1 * sx, 0.15, 1.45), (0.17 * sx, 0.3, 1.66), 0.05, n=5)
    u.spike('iceS', 'chest', (0, 0.16, 1.36), (0, 0.33, 1.48), 0.05, n=5)
    build_quiver(u)
    # ----- head: a demon face, huge curling ice horns, an ice crest -----
    u.limb('skinD', 'head', (0, 0.02, 1.5), (0, -0.02, 1.66), 0.08, n=8)
    demon_face(u, 'head', HEADC, 0.155, 'skin', 'skinD', 'eye', 'ink', 'claw', jaw='jaw')
    for sx in (-1, 1):
        hp = [(0.09 * sx, -0.04, 1.82), (0.19 * sx, -0.03, 1.92), (0.29 * sx, 0.02, 2.0), (0.36 * sx, 0.12, 2.04), (0.37 * sx, 0.25, 2.02), (0.33 * sx, 0.35, 1.94), (0.27 * sx, 0.38, 1.86)]
        tube(u, 'iceS', 'head', hp, [0.07, 0.064, 0.055, 0.044, 0.032, 0.018, 0.005], n=7, side=(0, 1, 0))
        for t in (0.2, 0.5, 0.8):
            p = V(hp[0]).lerp(V(hp[2]), t)
            u.torus('iceD', 'head', 0.066 - 0.012 * t, 0.012, p, rot=(0, -0.8 * sx, 0), seg=8, rseg=3)
    for k in (-1, 0, 1):
        u.spike('iceS', 'head', HEADC + V((0.06 * k, 0.06, 0.12)), HEADC + V((0.1 * k, 0.2, 0.28 - 0.04 * abs(k))), 0.04, n=4)   # crest crystals
    # ----- arms: leather pauldrons sprouting big ice crystals over team cloth, frost-blue arms with rime cracks,
    # leather bracers, big hands with frozen claws -----
    for sx in (-1, 1):
        ar, fo, ha = side(sx, 'arm'), side(sx, 'fore'), side(sx, 'hand')
        S = H[ar]
        pc = [(-0.13, 0.0), (0.13, 0.0), (0.14, -0.24), (0.06, -0.19), (0.01, -0.3), (-0.05, -0.2), (-0.13, -0.27)]
        u.plate('team', ar, pc, S + V((0.2 * sx, 0.0, -0.08)), rot=(0, 0.15 * sx, math.pi / 2), thick=0.024)
        pauldron(u, 'leather', 'leatherD', 'steel', ar, S, sx, s=0.6, rivet='gold')
        for k, (dx, dy, ln, r) in enumerate(((0.05, 0.0, 0.32, 0.06), (0.15, -0.07, 0.22, 0.05), (0.13, 0.08, 0.24, 0.05), (0.2, 0.02, 0.16, 0.04))):
            b = S + V((dx * sx, dy, 0.08))
            u.spike('iceS' if k % 2 == 0 else 'iceD', ar, b, b + V((0.45 * ln * sx, dy * 0.8, ln)), r, n=5)
        u.limb('skin', ar, S + V((0.01 * sx, 0, -0.06)), H[fo], 0.088, 0.075, n=10)
        u.ball('skin', ar, 0.08, S.lerp(H[fo], 0.5) + V((0, 0.015, 0)), scale=(1, 1, 1.3), seg=8, rings=5)
        limb_crack(u, ar, S + V((0, 0, -0.1)), H[fo] + V((0, 0, 0.03)), 0.085, 0.075, (sx, -0.6, 0), k=3, seed=1 if sx > 0 else 0)
        u.ball('skinD', fo, 0.076, H[fo], seg=8, rings=6)
        w = H[ha]
        u.limb('skin', fo, H[fo], w, 0.075, 0.064, n=8)
        u.limb('leather', fo, H[fo].lerp(w, 0.3), w + V((0, 0, 0.01)), 0.085, 0.092, n=10)
        for t in (0.45, 0.8): u.torus('leatherD', fo, 0.093, 0.014, H[fo].lerp(w, t), seg=10, rseg=4)
        u.spike('iceS', fo, H[fo].lerp(w, 0.5) + V((0.07 * sx, 0.02, 0)), H[fo].lerp(w, 0.5) + V((0.18 * sx, 0.07, 0.08)), 0.03, n=4)
        g = w + GRIP
        u.ball('skin', ha, 0.08, g, scale=(0.9, 1.0, 1.15), seg=8, rings=6)
        u.box('skin', ha, (0.13, 0.09, 0.1), g + V((0.0, -0.045, -0.015)), bevel=0.035)
        u.limb('skin', ha, g + V((-0.06 * sx, -0.02, 0.02)), g + V((-0.075 * sx, -0.09, -0.04)), 0.03, 0.024, n=6)
        for k in (-1, 0, 1): u.spike('claw', ha, g + V((0.032 * k, -0.09, -0.04)), g + V((0.038 * k, -0.135, -0.1)), 0.018, n=4)
    build_bow(u)
    # ----- the ice-spike cluster for the ability (hidden until then): a frost core bristling with shards -----
    c = H['shards']
    u.ball('glow', 'shards', 0.1, c, seg=8, rings=5)
    for i, (dx, dy, dz) in enumerate(((0, -1, 0.2), (0.7, -0.5, 0.5), (-0.7, -0.5, 0.4), (0.3, -0.3, 1), (-0.4, -0.4, -0.6), (0.6, -0.2, -0.5), (0, 0.3, 0.9))):
        d = V((dx, dy, dz)).normalized()
        u.spike('iceS' if i % 2 else 'ice', 'shards', c + d * 0.04, c + d * (0.42 - 0.05 * (i % 3)), 0.06, n=4)
    embers(u, 'embers', (0, 0, 1.0), n=12, spread=0.45, size=0.05)


# ---------- animation ----------
HIDE = {'arrow': Sc(0.01), 'shards': Sc(0.01), 'embers': Sc(0.01)}
# relaxed ready stance: a demon's forward lean on bent digitigrade legs, the bow low and forward in the right hand
STANCE = merge(HIDE, {
    'hips': {'r': (0.1, 0, 0), 'l': (0, 0.02, -0.04)}, 'spine': R(0.06), 'chest': R(0.02), 'head': R(-0.14),
    'thigh_R': R(-0.3, 0.04, 0), 'shin_R': R(0.42), 'foot_R': R(-0.2), 'thigh_L': R(-0.2, -0.04, 0), 'shin_L': R(0.32), 'foot_L': R(-0.2),
    'arm_R': R(-0.2, 0.14, 0.05), 'fore_R': R(-0.45, 0, 0), 'hand_R': R(0.1),
    'arm_L': R(0.0, -0.16, 0), 'fore_L': R(-0.45, 0, -0.1), 'hand_L': R(0.2),
    'tail': R(0.08), 'tail2': R(0.05), 'tail3': R(-0.1), 'tab_F': R(0.04), 'tab_B': R(0.06),
    'aims': {'bow': (1.1, 0.0, 0.1)},
})

SPRINGS = {
    'tab_F': dict(w=0.5, z=0.35, kv=(6, 0, 0)), 'tab_B': dict(w=0.45, z=0.35, kv=(5, 0, 0)),
    'tail': dict(w=0.5, z=0.4, g=0.8, kv=(3, 0, 0)), 'tail2': dict(w=0.45, z=0.35, kv=(2, 0, 0)), 'tail3': dict(w=0.4, z=0.3),
}


def act_idle(u):
    n = 60
    def pf(f):
        t = 2 * math.pi * f / n; b = math.sin(t); look = math.sin(t - 0.8) ** 3
        return merge(STANCE, {'chest': R(-0.045 * b, 0, 0.03 * look), 'spine': R(0.015 * b), 'head': R(0.03 * math.sin(t + 0.6), 0, 0.22 * look),
            'hips': {'l': (0.012 * b, 0, -0.012 * (1 - math.cos(t))), 'r': (0, 0, 0.02 * b)},
            'arm_R': R(0.02 * b), 'arm_L': R(0.03 * b), 'fore_L': R(-0.05 * b), 'hand_L': R(0.12 * math.sin(3 * t)),
            'tail': R(0.06 * b, 0, 0.25 * math.sin(t)), 'tail2': R(0, 0, 0.3 * math.sin(t - 0.8)), 'tail3': R(0, 0, 0.3 * math.sin(t - 1.6)),
            'aims': {'bow': (1.1 + 0.04 * b, 0.0, 0.1 + 0.05 * look)}})
    bake_action(u, pf, n, SPRINGS, loop=True)


def act_walk(u):
    # a predator's prowl: long digitigrade strides, low and forward, the bow carried low, the free claw swinging
    n = 24
    def pf(f):
        t = 2 * math.pi * f / n; s, c = math.sin(t), math.cos(t)
        legR, legL = -0.52 * s, 0.52 * s
        kR = max(0, math.sin(t + 1.3)) ** 1.5 * 0.95; kL = max(0, math.sin(t + 1.3 + math.pi)) ** 1.5 * 0.95
        return merge(STANCE, {
            'hips': {'l': (0.03 * s, 0, -0.045 * abs(c) + 0.01), 'r': (0.08, 0, 0.13 * s)},
            'spine': R(0.05, 0, -0.08 * s), 'chest': R(0.03 * abs(c), 0, -0.09 * s), 'head': R(-0.06 * abs(c), 0, 0.09 * s),
            'thigh_R': R(legR), 'shin_R': R(kR), 'foot_R': R(-legR * 0.5 - kR * 0.45),
            'thigh_L': R(legL), 'shin_L': R(kL), 'foot_L': R(-legL * 0.5 - kL * 0.45),
            'arm_R': R(-0.12 * s), 'fore_R': R(-0.1), 'arm_L': R(-0.4 * s, 0, 0), 'fore_L': R(-0.2 - 0.2 * max(0, -s)),
            'tail': R(-0.05, 0, 0.22 * s), 'tail2': R(0, 0, 0.25 * math.sin(t - 0.9)), 'tail3': R(0, 0, 0.3 * math.sin(t - 1.8)),
            'tab_F': R(-0.22 * max(0, -legR) - 0.22 * max(0, -legL)),
            'aims': {'bow': (1.2 + 0.06 * s, 0.0, 0.1)}})
    bake_action(u, pf, n, SPRINGS, loop=True)


# the shooting stance: side-on, the bow shoulder (-X) toward the target, the head turned back to look down the arrow
AIM = {'hips': {'r': (0.05, 0, 0.5), 'l': (0, 0.02, -0.05)}, 'spine': R(-0.03, 0, 0.28), 'chest': R(-0.03, 0.04, 0.22), 'head': R(0.04, -0.05, -0.92),
       'thigh_R': R(-0.5, 0.12, 0), 'shin_R': R(0.55), 'foot_R': R(-0.1, 0, -0.3), 'thigh_L': R(0.0, -0.1, 0), 'shin_L': R(0.45), 'foot_L': R(-0.25, 0, -0.35),
       'tail': R(0.05, 0, -0.35), 'tail2': R(0.1, 0, -0.3)}

def anchor(u): return posed(u, 'head', ANCHOR)
def grip_t(u): return anchor(u) + Vector((-0.07, -0.68, -0.02))
def nock_t(u):
    a, g = anchor(u), grip_t(u)
    return g + (a - g).normalized() * BRACE + Vector((0.0, 0, -0.01))
def draw_t(u): return anchor(u) + Vector((0.035, 0.05, -0.025))
POLE_DRAW = (0.35, 1.0, 0.25)
POLE_BOW = (-1.0, 0.1, -0.5)

def act_attack(u):
    # reach back to the quiver, nock, a deep draw with the body coiling, a held breath, release on frame 12, the bow
    # arm kicks and the drawing claw flies back, then back to the prowl
    n = 28
    legs = {k: v for k, v in AIM.items() if k in ('thigh_R', 'shin_R', 'foot_R', 'thigh_L', 'shin_L', 'foot_L')}
    reach = merge(STANCE, legs, {'hips': {'r': (0, 0, 0.25), 'l': (0, 0.02, -0.04)}, 'spine': R(-0.02, 0, 0.12), 'chest': R(-0.05, 0.05, 0.12), 'head': R(-0.05, 0, -0.25),
                   'arm_R': R(-0.75, 0.15, 0), 'fore_R': R(-0.6), 'aims': {'bow': (0.55, 0, 0.1)}, 'tail': R(0.05, 0, -0.2)})
    lift = merge(reach, {'chest': R(-0.04, 0, 0.1), 'head': R(-0.03, 0, -0.35), 'arm_R': R(-0.4, 0, 0), 'aims': {'bow': (0.25, 0, 0)}})
    aim = merge(STANCE, AIM, {'aims': {'bow': (0.0, -0.16, 0.0)}})
    draw = merge(aim, {'chest': R(-0.08, 0.02, 0.0), 'spine': R(-0.04), 'head': R(0.02, -0.04), 'tail': R(-0.15, 0, -0.1)})
    hold = merge(draw, {'chest': R(-0.01), 'head': R(0.005)})
    loose = merge(draw, {'chest': R(-0.05, 0, -0.06), 'head': R(-0.05), 'tail': R(0.2, 0, 0.15), 'aims': {'bow': (0.25, -0.1, 0.0)}})
    follow = merge(aim, {'chest': R(-0.02, 0, -0.08), 'tail': R(0.1, 0, 0.2), 'aims': {'bow': (0.38, -0.08, 0.0)}})
    settle = merge(STANCE, {'hips': {'r': (0.1, 0, 0.2)}, 'spine': R(0, 0, 0.1), 'head': R(0, 0, -0.25), 'aims': {'bow': (0.8, 0, 0.05)}})
    qtop = lambda u: posed(u, 'chest', QTOP) + Vector((0, 0.0, 0.03))
    qaxis = lambda u: (posed(u, 'chest', QTOP) - posed(u, 'chest', QBOT)).normalized()
    down = lambda u: tuple(Vector((0, 0, 1)).rotation_difference(-qaxis(u)).to_euler('XYZ'))
    KP(u, 0, STANCE)
    KP(u, 3, reach, {'_L': (qtop, (0.3, -0.5, 1.0))}, aimfn={'arrow': down})
    KP(u, 5, lift, {'_L': (lambda u: qtop(u) + qaxis(u) * 0.36, (0.6, -0.4, 0.6))}, aimfn={'arrow': down})
    KP(u, 7, merge(aim, {'aims': {'arrow': (math.pi / 2, 0, 0)}}), {'_R': (grip_t, POLE_BOW), '_L': (nock_t, POLE_DRAW)})
    KP(u, 10, draw, {'_R': (grip_t, POLE_BOW), '_L': (draw_t, POLE_DRAW)})
    KP(u, 11, hold, {'_R': (grip_t, POLE_BOW), '_L': (draw_t, POLE_DRAW)})
    KP(u, 12, loose, {'_R': (lambda u: grip_t(u) + Vector((0.0, -0.02, -0.03)), POLE_BOW),
                      '_L': (lambda u: anchor(u) + Vector((0.2, 0.24, 0.05)), (0.4, 0.6, 0.5))})
    KP(u, 15, follow, {'_R': (lambda u: grip_t(u) + Vector((0.0, 0.0, -0.06)), POLE_BOW),
                       '_L': (lambda u: anchor(u) + Vector((0.2, 0.22, -0.02)), (0.4, 0.6, 0.3))})
    KP(u, 21, settle)
    KP(u, n, STANCE)
    u.linear_at(11)
    rig_pass(u, n, pull=[(0, 0), (7, 0.05), (10, 1), (11, 1.04), (12, 0)], aimw=[(0, 0), (5, 0), (7, 1), (12, 1), (13, 0)],
             show=[(0, 0), (2, 0), (3, 1), (11, 1), (12, 0)])


def act_ability(u):
    # Ice spikes: the bow swings aside, a cluster of ice spikes grows in the free claw, he rears back with it held
    # high over his horns, then hurls it with a full-body throw (it leaves the claw on frame 17)
    gather = merge(STANCE, {'hips': {'l': (0, 0.02, -0.08), 'r': (0.15, 0, -0.1)}, 'spine': R(0.12), 'chest': R(0.1, 0, -0.1), 'head': R(0.05, 0, 0.2),
        'thigh_R': R(-0.5), 'shin_R': R(0.7), 'thigh_L': R(-0.4), 'shin_L': R(0.6),
        'arm_R': R(0.15, 0.55, 0), 'fore_R': R(-0.25), 'aims': {'bow': (1.6, 0.4, 0.4)},
        'arm_L': R(-0.9, -0.15, -0.5), 'fore_L': R(-1.5), 'hand_L': R(0.1), 'shards': Sc(0.55)})
    rear = merge(STANCE, {'root': Lo(0, 0.1, 0), 'hips': {'l': (0, 0.02, 0.0), 'r': (-0.12, 0, -0.4)}, 'spine': R(-0.22, 0, -0.25), 'chest': R(-0.25, 0, -0.25), 'head': R(-0.35, 0, 0.3),
        'thigh_R': R(-0.75), 'shin_R': R(0.6), 'foot_R': R(0.0), 'thigh_L': R(0.15), 'shin_L': R(0.55),
        'arm_R': R(-0.7, 0.6, 0), 'fore_R': R(-0.3), 'aims': {'bow': (1.3, 0.5, 0.6)},
        'arm_L': R(-2.9, -0.45, 0), 'fore_L': R(-1.0), 'hand_L': R(0.4), 'shards': Sc(1.6),
        'tail': R(-0.35, 0, -0.2), 'tail2': R(-0.2)})
    hurl = merge(STANCE, {'root': Lo(0, -0.2, 0), 'hips': {'l': (0, -0.02, -0.08), 'r': (0.22, 0, 0.4)}, 'spine': R(0.25, 0, 0.22), 'chest': R(0.3, 0, 0.25), 'head': R(-0.25, 0, -0.1),
        'thigh_R': R(0.3), 'shin_R': R(0.4), 'foot_R': R(-0.35), 'thigh_L': R(-1.0), 'shin_L': R(0.95), 'foot_L': R(-0.05),
        'arm_R': R(0.4, 0.7, 0), 'fore_R': R(-0.2), 'aims': {'bow': (1.9, 0.5, 0.5)},
        'arm_L': R(-1.55, -0.1, 0.25), 'fore_L': R(-0.05), 'hand_L': R(-0.2), 'shards': Sc(1.5),
        'tail': R(0.25, 0, 0.3), 'tail2': R(0.2)})
    gone = merge(hurl, {'shards': Sc(0.01), 'arm_L': R(-0.15)})
    follow = merge(hurl, {'root': Lo(0, -0.22, 0), 'chest': R(0.12, 0, 0.15), 'arm_L': R(0.8, 0.3, 0.45), 'fore_L': R(-0.3), 'shards': Sc(0.01)})
    keys = [(0, STANCE), (7, gather), (13, rear, 'in'), (16, hurl, 'lin'), (17, gone, 'out'), (21, follow), (34, STANCE)]
    bake_action(u, sampler(keys), 34, SPRINGS)


def act_die(u):
    # an arrow strikes: it reels back, drops the bow, sinks to its knees, the rime inside it bursts out in frost
    # motes, it pitches forward onto its face and the tail crumbles away
    hit = merge(STANCE, {'root': Lo(0, 0.1, 0), 'hips': {'l': (0, 0.05, 0), 'r': (-0.15, 0, 0.1)}, 'spine': R(-0.25), 'chest': R(-0.25, 0, 0.1), 'head': R(-0.45, 0, 0.1),
        'arm_R': R(0.2, 0.5, 0), 'fore_R': R(-0.2), 'arm_L': R(-0.3, -0.6, 0), 'fore_L': R(-0.9), 'tail': R(0.35, 0, 0.2), 'tail2': R(0.3),
        'aims': {'bow': (1.6, 0.3, 0.5)}})
    kneel = merge(STANCE, {'root': Lo(0, 0.08, 0), 'hips': {'l': (0, 0.05, -0.36), 'r': (0.2, 0, 0)}, 'thigh_R': R(-1.4), 'shin_R': R(1.7), 'foot_R': R(-0.5),
        'thigh_L': R(-0.5), 'shin_L': R(2.0), 'foot_L': R(-1.3), 'spine': R(0.35), 'chest': R(0.2), 'head': R(0.5),
        'arm_R': R(0.1, 0.35, 0), 'fore_R': R(-0.3), 'arm_L': R(-0.25, -0.15, 0), 'fore_L': R(-0.6), 'tail': R(-0.35, 0, -0.2), 'tail2': R(-0.4, 0, 0.3),
        'aims': {'bow': (1.75, 0.0, 0.3)}, 'embers': {'l': (0, 0, -0.1), 's': (0.7, 0.7, 0.7)}})
    burst = merge(kneel, {'chest': R(-0.3), 'head': R(-0.6), 'spine': R(0.0), 'arm_L': R(-0.5, -0.8, 0), 'embers': {'l': (0, 0.05, 0.25), 's': (1.5, 1.5, 1.5)}})
    fall = merge(STANCE, {'root': {'r': (1.45, 0, 0.15), 'l': (0, 0.1, 0.12)}, 'hips': R(0.0), 'spine': R(-0.1), 'chest': R(-0.1, 0, 0.1), 'head': R(-0.45, 0, 0.5),
        'thigh_R': R(0.1, 0.12, 0), 'shin_R': R(0.5), 'foot_R': R(0.5), 'thigh_L': R(-0.2, -0.08, 0), 'shin_L': R(0.9), 'foot_L': R(0.5),
        'arm_R': R(0.35, 1.3, 0), 'fore_R': R(-0.3), 'arm_L': R(-0.4, -1.0, 0), 'fore_L': R(-1.2), 'tail': R(-0.9, 0, 0.3), 'tail2': R(-0.5, 0, 0.5),
        'aims': {'bow': (1.57, 1.57, -0.5)}, 'embers': {'l': (0, 0, 0.6), 's': (1.8, 1.8, 2.2)}})
    bounce = merge(fall, {'root': {'r': (1.37, 0, 0.15), 'l': (0, 0.1, 0.18)}})
    gone = merge(fall, {'embers': {'l': (0, 0, 1.2), 's': (0.01, 0.01, 0.01)}, 'tail': {'r': (-0.9, 0, 0.3), 's': (0.01, 0.01, 0.01)}})
    keys = [(0, STANCE), (4, hit, 'out'), (13, kneel), (18, kneel), (22, burst), (30, fall, 'in'), (33, bounce), (36, fall), (50, gone), (54, gone)]
    bake_action(u, sampler(keys), 54, SPRINGS)


if __name__ == '__main__':
    u = Unit('rimefiend', BONES, PAINT)
    lighten(u)
    build(u)
    print('TRIS', u.tris())
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False),
              ('ability', act_ability, False), ('die', act_die, False)],
             frames={'attack': [0, 3, 7, 10, 12, 16], 'ability': [0, 7, 13, 16, 21, 30], 'die': [4, 13, 22, 30, 40, 54]},
             hit=12, ability_hit=17)
