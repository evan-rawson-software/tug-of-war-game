"""Kaelith Embermaw: a king who was a dragon first. Standing and walking he wastes nothing: chin up, wings his cloak, the fang carried upright like a sceptre. When he strikes, the dragon comes out: the neck goes long, the wings
open, and what he does he does with all of his weight, once. He holds the fang in one fist, always; the other hand is a claw.
Posed by what they are, in the unit's frame: 'at' his right fist, 'way' where the fang points, 'axle' the line it swings round (_dwarf.py), 'free' the left claw; each wing by its arm, its fingers and the side its first finger lies on
(wing()), solved after the trunk, so that they stay where they are wanted however far he bows; they turn with his heading. 'flame' and 'blaze' are his fire (units/kaelith_embermaw.py): as good as nothing but in `breath` and `dragonform`."""
import os
exec(open(os.path.join(os.path.dirname(__file__), '_dwarf.py')).read(), globals())
from strokes import grip_frame
sin, cos = math.sin, math.cos
WEAPON = 'cleaver'; GIVE = .10
rest_fist = lambda h, s: grip_frame((0, 0, 0), (-.56, -.62, .54), H['fore_R'] - H['hand_R'])          # how his fist is built (fists(), _dwarf.py)
MX = Matrix.Diagonal((-1, 1, 1)); TINY = (.001,) * 3

# ------------------------------------------------------------------ the wings
A0 = H['wtip_L'] - H['wing_L']; F0 = V((.06, .58, -2.14)); S0 = V((.76, -.32, .04)); N0 = F0.cross(S0).normalized()          # as the model has them: the arm, the middle finger, the way from the last finger to the first
def fr_(x, y): x = V(x).normalized(); y = V(y); y = (y - x * y.dot(x)).normalized(); return Matrix((x, y, x.cross(y))).transposed()
def wing(a=A0, f=F0, s=S0, o=0., i=None, bend=0., side='both'):
    """a: where the arm goes from the shoulder; f: the fingers from the wrist; s: the side the first finger lies on; o, i: how far the first and the last finger open from the middle one (radians more than folded); bend: the fingers' lower half bent
    (+ back). Given for the left wing (x outward, -y ahead, z up), in his heading; the right one is its mirror."""
    w = {'@a': Lo(*V(a).normalized()), '@f': Lo(*V(f).normalized()), '@s': Lo(*V(s).normalized()), '@o': Lo(o, o if i is None else i, bend)}
    return {k + sd: dict(v) for k, v in w.items() for sd in (('_R', '_L') if side == 'both' else (side,))}
def euler(u, bone, M):
    e = M.to_euler('XYZ'); mem = u.__dict__.setdefault('_eul', {}); old = mem.get(bone)
    if old is not None: e.make_compatible(old)
    mem[bone] = e.copy(); return tuple(e)
def wings_(u, P, g, Mc, base):
    for sd in ('_R', '_L'):
        a, f, s, o = (V(g[k + sd]['l']) for k in ('@a', '@f', '@s', '@o')); m = (lambda M: MX @ M @ MX) if sd == '_R' else (lambda M: M)
        A = A0.rotation_difference(a).to_matrix(); W = fr_(f, s) @ fr_(F0, S0).inverted(); r = lambda ang: Matrix.Rotation(ang, 3, N0)
        for b, M in (('wing', Mc.inverted() @ base @ m(A)), ('wtip', m(A.inverted() @ W)), ('wout', m(r(o[0]))), ('winn', m(r(-o[1]))), ('wlow', m(Matrix.Rotation(o[2], 3, S0.normalized())))): P[b + sd] = {'r': euler(u, b + sd, M)}
    return P
HALF = wing()                                                                                                     # his cloak
HIGH = wing((.42, .42, .95), (.30, .80, .50), (.10, -.55, .85), .50, .42)                    # up behind him, half open
SHUT = wing((.30, .40, .80), (.02, .62, -.80), (.70, -.45, .0), -.10, -.10)                  # drawn in
BACK = wing((.40, .85, .35), (.16, .96, .16), (.35, -.10, .90), .10, .10)                    # swept back, an arrow's feathers

# ------------------------------------------------------------------ a pose
WAY, AXLE, READY = (-.52, -.22, .82), (.596, -.716, .186), (-.86, -.34, 1.30)
FREE = (.98, -.36, 1.17)
FR, FL = (0, .07, 0, 0, 0), (0, -.09, 0, 0, 0)
TOE = .46          # from his ankle to the claws' ends: a foot that rolls (+) stands on them
def foot(q): q = tuple(q) + (0,) * (5 - len(q)); q = (*q[:2], q[2] + TOE * sin(max(0., q[3])), *q[3:]); return {'l': q[:3], 'r': (q[3], 0, q[4])}
def F(dx=0, dy=0, dz=0, p=0, w=0): return (dx, FR[1] + dy, dz, p, w)
def L(dx=0, dy=0, dz=0, p=0, w=0): return (dx, FL[1] + dy, dz, p, w)
def st(drop=.03, x=0., y=0., hips=(0, 0, 0), spine=(-.04, 0, 0), chest=(-.04, 0, 0), nape=(0, 0, 0), head=(.06, 0, .0), jaw=.05, at=READY, way=WAY, axle=AXLE, free=FREE, elr=(-.75, .55, -.6), ell=(.75, .55, -.6), palm=(0, 0, 0), w=HALF, tail=((0, 0, 0),) * 3, fr=FR, fl=FL, fol=0., long=(0, 0), **kw):
    """long: how far the neck is stretched (ahead, up); fol: 1 = the feet go with the body."""
    P = {'hips': {'l': (x, y, -drop), 'r': tuple(hips)}, 'spine': R(*spine), 'chest': R(*chest), 'nape': R(*nape), 'head': {'r': tuple(head), 'l': (0, -long[0], long[1])}, 'jaw': R(jaw), 'hand_L': R(*palm), 'tail': R(*tail[0]), 'tail2': R(*tail[1]), 'tail3': R(*tail[2]),
         '@at': Lo(*at), '@way': Lo(*V(way).normalized()), '@axle': Lo(*V(axle).normalized()), '@free': Lo(*free), '@elr': Lo(*elr), '@ell': Lo(*ell), '@fr': foot(fr), '@fl': foot(fl), '@fol': Lo(fol)}
    return merge(P, w, kw)
def solved(u, P):
    P = dict(P); g = {k: P.pop(k) for k in list(P) if k[0] == '@'}; v = lambda k: V(g[k]['l'])
    if v('@fol')[0] > 0: P['follow'] = Lo(clamp(v('@fol')[0]))
    P = plant(u, P, *((*g[k]['l'], g[k]['r'][0], g[k]['r'][2]) for k in ('@fr', '@fl'))); Mc = frame_of(u, P, 'chest').to_3x3().normalized(); X = Mc @ V((1, 0, 0)); P = wings_(u, P, g, Mc, Matrix.Rotation(math.atan2(X.y, X.x), 3, 'Z'))
    z = v('@way').normalized(); P = reach_(u, P, '_R', v('@at'), tuple(v('@elr'))); P = reach_(u, P, '_L', v('@free'), tuple(v('@ell'))); P = fists(u, P, '_R', z); P['aims'] = {WEAPON: tuple(lay(z, v('@axle')).to_euler('XYZ'))}
    return P
_soft = [hang('tabard', (0, -.12, -1), .95, .26, .28, .42, .6, .06), hang('tabardB', (.1, 0, -1), .4, .30, .24, .45), hang('tail', (0, .8, -.7), .6, .42, .30, .04, .6, .30), hang('tail2', (.3, .7, -.6), .5, .36, .28, .04, .6, .24), hang('tail3', (.8, 0, -.1), .75, .30, .26, .04, .6, .20)] + [
    hang(b + sd, (s * d[0], *d[1:]), 1.1, k, .32, .03) for sd, s in (('_R', -1), ('_L', 1)) for b, d, k in (('wlow', (.0, .2, -1), .42), ('wout', (.2, .15, -1), .55), ('winn', (-.15, .3, -1), .55))]
def fire(ev):
    """{bone: [(frame, how big), ...]}: his fire, licking."""
    def do(f, P):
        for b in ('flame', 'blaze'):
            k = line(f, *ev[b]) if b in ev else 0.; q = 1 + .13 * sin(f * 2.6) + .08 * sin(f * 4.1 + 1)
            P[b] = {'s': TINY, 'l': (0, 0, 0) if b == 'flame' else P['hips']['l'][:2] + (P['hips']['l'][2] + 1.2,)} if k < .03 else {'s': (k, k * q, k) if b == 'flame' else (k, k, k * q), 'l': (0, 0, 0 if b == 'flame' else -.16), 'r': (0, .9 * sin(f * 1.7), 0) if b == 'flame' else (0, 0, .35 * f)}          # the ring stands a little in the ground; while there is none it is a grain inside him
        return P
    return do
def off_ground(u, n):
    """The cloth before him doesn't go through the ground when he crouches: it swings forward, and folds up for the rest."""
    import bpy
    scn = bpy.context.scene; pb = u.ao.pose.bones['tabard']; tip = V((0, -.14, -1.14)); rec = []
    for f in range(n + 1):
        scn.frame_set(f); e = pb.rotation_euler.copy(); A = pb.matrix @ pb.matrix_basis.inverted(); hd = pb.matrix.to_translation(); T3 = A.to_3x3(); a = 0.
        z = lambda a: hd.z + (T3 @ (Matrix.Rotation(-a, 3, 'X') @ e.to_matrix() @ tip)).z
        while z(a) < .08 and a < .60: a += .04
        k = 1. if z(a) >= .04 else clamp((hd.z - .08) / max(.05, hd.z - z(a)), .3, 1.); q = (Matrix.Rotation(-a, 3, 'X') @ e.to_matrix()).to_euler('XYZ', e); rec.append((q, k))
    for f, (q, k) in enumerate(rec): scn.frame_set(f); pb.rotation_euler = q; pb.scale = (1, 1, k); pb.keyframe_insert('rotation_euler', frame=f); pb.keyframe_insert('scale', frame=f)
def drive(u, n, keys, after=None, ev={}, last=None):
    u._eul = {}; burn = fire(ev)
    def fin(f, P):
        if after: P = after(f, P) or P
        P = burn(f, solved(u, P)); return (last(f, P) or P) if last else P
    kit.play(u, n, keys, _soft, fin); off_ground(u, n); short(u, u.ao.animation_data.action.name)
def round2(u, n, at): u._eul = {}; burn = fire({}); kit.loop(u, n, lambda f: burn(f, solved(u, at(f))), _soft); short(u, u.ao.animation_data.action.name)
def shake(f, a, k=1.):
    """What a roar does to the rest of him."""
    p = sin(f * 2.7) * a; q = sin(f * 3.9 + 1) * a; return {'chest': R(.03 * p * k, .02 * q, .04 * q), 'nape': R(.03 * q), 'head': R(.05 * q, .04 * p, .07 * p), 'jaw': R(.06 * p), '@at': Lo(.02 * p, .02 * q, .04 * p), '@free': Lo(.02 * q, .02 * p, .04 * q)}

# ------------------------------------------------------------------ standing, walking, falling
def act_idle(u):
    # he stands as on a dais: a slow breath that lifts the wings, a long look from under the brow to one side and back
    n = 72
    def at(f):
        t = TAU * f / n; b = sin(2 * t); s = sin(t); look = smooth(.1, .5, f / n) * (1 - smooth(.62, .95, f / n)); up = .5 + .5 * sin(2 * t - .7)
        return st(drop=.045 + .022 * b, x=.03 * s, spine=(-.04 - .03 * b, 0, 0), chest=(-.04 - .06 * b, .02 * s, .05 * s), nape=(.03 * b, 0, .10 - .22 * look), head=(.06 + .04 * b - .06 * look, .05 * look, .16 - .42 * look), jaw=.09 + .06 * max(0, b),
                  at=(READY[0] + .02 * s, READY[1], READY[2] + .025 * b), way=(WAY[0] + .05 * s, WAY[1], WAY[2]), free=(FREE[0] + .03 * s, FREE[1] - .02 * b, FREE[2] + .03 * b), w=wing(A0 + V((.05, 0, .07)) * up, F0 + V((.18, .10, 0)) * up, o=.05 * up),
                  tail=((0, 0, 0), (0, 0, .14 * sin(t - .5)), (0, 0, .20 * sin(t - 1.1))))
    round2(u, n, at)

def act_walk(u):
    # a king's stride: long, unhurried, the weight set down on each foot and the shoulders going round over it, head level, the fang upright, the cloak of his wings swinging behind
    n = 24; S = 1.83 * n / 24
    def at(f):
        ph = f / n; t = TAU * ph; c = cos(t); s = sin(t - .35); up = cyc(2 * ph, (.0, -.125), (.20, -.185), (.55, -.060), (.80, -.075)); land = cyc(2 * ph, (.0, .2), (.18, 1), (.50, 0), (.80, -.1)); yaw = .22 * c
        P = st(x=-.07 * s, y=-.03, hips=(.05 + .03 * land, .07 * s, yaw), spine=(.02 + .05 * land, -.05 * s, -yaw * .9), chest=(.0 + .05 * land, -.08 * s, -yaw * 1.3), nape=(.02 - .03 * land, 0, yaw * .5), head=(-.04 - .10 * land, .04 * s, yaw * .9), jaw=.08 + .08 * max(0, land),
               at=(-.74, -.46 + .08 * c, 1.44 + .8 * up), way=(-.34 + .03 * s, .80, .56 + .07 * land), axle=(.98, .1, .1), elr=(-.9, .5, -.3), free=(.86, -.18 + .40 * c, 1.20 + .8 * up + .10 * abs(c)), w=wing(A0 + V((.04, .05, .05 * land)), F0 + V((.12, .40 + .22 * land, 0)), o=.08 + .05 * land),
               tail=((-.10, 0, .16 * s), (-.05, 0, .22 * sin(t - 1.2)), (0, 0, .30 * sin(t - 2.)))); P['hips']['l'] = (P['hips']['l'][0], P['hips']['l'][1], up)
        for k, p in (('@fr', ph), ('@fl', ph + .5)): dy, dz, q = step(p, S, .56, .17, .45, .16, tuck=.03); P[k] = foot((0, dy, dz - .13 * sin(max(0., q)) - (TOE - .20) * sin(max(0., q)) * smooth(.56, .75, p % 1.), q, 0))
        return P
    round2(u, n, at)

def _old():
    """The falling is the grunt's still, on his bones, from his own stance."""
    g = U.old; st0, Rr = g['stance'], g['R']; y = V(lay(WAY, AXLE).to_euler('XYZ'))
    g['stance'] = lambda u, *a, **kw: merge(st0(u, *a, **kw), {'spine': Rr(-.14), 'chest': Rr(-.10), 'head': Rr(.16), 'arm_L': Rr(.06, .02, 0), 'fore_L': Rr(-.25)})
    g['READY_R'] = V(READY); g['READY_AIM'] = tuple(y); g['GRIP'] = V((0, 0, 0)); g['CLOTH'] = lambda: list(_soft) + [hang(b + sd, (s * d[0], *d[1:]), l, k, .30, .05) for sd, s in (('_R', -1), ('_L', 1)) for b, d, l, k in (('wing', (.6, .2, .7), .8, .60), ('wtip', (.1, .25, -1), 1.1, .45))]
_old()
def act_die(u):
    # a blow to the face; he reels, his knees go, the fang drops out of his fist, and he comes down on his face under his wings
    was['die'](u); pb = u.ao.pose.bones
    for f in range(51):
        u.scn.frame_set(f); h = pb['hips'].matrix.to_translation()
        for b in ('flame', 'blaze'): pb[b].scale = TINY; pb[b].location = (0, 0, 0) if b == 'flame' else h; pb[b].keyframe_insert('scale', frame=f); pb[b].keyframe_insert('location', frame=f)
    off_ground(u, 50)

# ------------------------------------------------------------------ the blows
HIT = HIT2 = 10
def act_attack(u):
    # judgement: he draws himself up with the fang straight over his head, the left claw on the one he means; then a long step and all of it comes down before him, to a hand's breadth over the ground, and stays there
    n = 26
    dip = st(drop=.20, y=.05, hips=(.04, 0, -.18), spine=(.06, 0, -.12), chest=(.04, 0, -.16), nape=(.05, 0, .15), head=(-.05, 0, .25), at=(-.92, .02, 1.42), way=(-.30, .52, .80), axle=(1, -.1, .1), free=(.90, -.55, 1.45), w=SHUT, fr=F(0, .08), fl=L())
    wind = st(drop=-.03, y=.20, hips=(-.08, 0, -.30), spine=(-.18, .05, -.20), chest=(-.22, .05, -.26), nape=(.12, 0, .25), head=(.14, 0, .40), jaw=.30, at=(-.44, .20, 2.72), way=(.10, .34, .94), axle=(1, 0, 0), free=(.52, -.78, 2.02), elr=(-1, .1, .2), ell=(.8, 0, -.7), palm=(-.9, 0, 0), w=wing((.50, .55, .75), (.12, .80, -.75), (.6, -.4, .3), .10), fr=F(0, .10), fl=L(0, .06, .10, -.3))
    side = st(drop=.12, y=-.12, hips=(.06, 0, .0), spine=(.12, 0, .02), chest=(.10, 0, .02), nape=(.05, 0, .0), head=(-.18, 0, .02), jaw=.5, at=(-.38, -.62, 2.42), way=(.06, -.48, .86), axle=(1, 0, 0), free=(.82, -.45, 1.75), elr=(-1, .1, -.1), w=wing((.55, .65, .60), (.25, .95, -.30), (.5, -.2, .6), .12), fr=F(0, .10, 0, .2), fl=L(0, -.50, .08, -.2))
    cut = st(drop=.32, y=-.42, hips=(.16, 0, .16), spine=(.30, 0, .14), chest=(.26, 0, .18), nape=(.10, 0, -.10), head=(-.62, 0, -.25), jaw=.65, at=(-.24, -1.36, 1.34), way=(.06, -.97, -.12), axle=(1, .05, 0), free=(1.05, .10, 1.45), elr=(-1, .2, -.3), w=BACK, fr=F(0, .12, 0, .5), fl=L(0, -.66))
    over = merge(cut, {'hips': {'l': (0, -.05, -.06), 'r': (.03, 0, .04)}, 'spine': R(.06), 'chest': R(.05, 0, .04), 'head': R(-.12), '@at': Lo(.04, -.02, -.33), '@way': Lo(.02, .04, -.22), '@free': Lo(.03, .18, -.05)})
    rec = st(drop=.18, y=-.20, hips=(.05, 0, .02), spine=(.08, 0, .02), chest=(.06, 0, .02), head=(-.10, 0, .0), jaw=.15, at=(-.66, -.88, 1.30), way=(-.20, -.82, .50), axle=(1, -.2, .1), free=(1.02, -.18, 1.22), w=wing(A0 + V((.05, .15, .1)), F0 + V((.3, 1.0, .4)), o=.15), fr=F(0, .04, 0, .2), fl=L(0, -.36))
    drive(u, n, [(0, st()), (3, dip), (7, wind), (8, merge(wind, {'hips': Lo(0, .03, .02), '@at': Lo(0, .04, .02)}), dict(go='snap')), (9, side, dict(go='snap')), (HIT, cut, dict(go='out')), (12, over), (15, merge(over, {'hips': Lo(0, .01, -.02)})), (20, rec), (n, st())])

def act_attack2(u):
    # the other way: he folds up over his left hip, wings shut, the fang behind him; then he rips it up backhanded through all that stands there, the right foot going in with it, and stands over them with the blade at the sky and his wings flung open
    n = 26
    wind = st(drop=.36, x=.04, y=.08, hips=(.12, 0, .42), spine=(.26, 0, .30), chest=(.24, -.05, .34), nape=(.02, 0, -.30), head=(-.42, 0, -.60), jaw=.10, at=(.34, -.62, 1.10), way=(.72, .68, -.06), axle=(.1, -.3, -1), free=(.98, .10, 1.12), elr=(-.5, -.6, .4), w=SHUT, tail=((0, 0, -.2),) * 3, fr=F(0, .02, .0, .1), fl=L())
    side = st(drop=.24, y=-.18, hips=(.06, 0, .14), spine=(.12, 0, .06), chest=(.08, 0, .06), nape=(.04, 0, -.05), head=(-.22, 0, -.12), jaw=.45, at=(.02, -1.05, 1.30), way=(.62, -.74, .02), axle=(-.2, -.2, -1), free=(1.05, .10, 1.55), elr=(-.8, -.2, .2), w=wing((.7, .3, .7), (.5, .8, -.1), (.4, -.2, .8), .3), fr=F(0, -.44, .08, -.2), fl=L(0, .04, 0, .2))
    cut = st(drop=.10, x=-.03, y=-.38, hips=(-.02, 0, -.18), spine=(-.04, 0, -.14), chest=(-.10, 0, -.18), nape=(.04, 0, .10), head=(.0, 0, .22), jaw=.65, at=(-.66, -1.06, 1.98), way=(-.16, -.92, .34), axle=(-.9, .0, -.4), free=(1.18, .0, 1.80), elr=(-.9, .2, -.2), w=wing((.75, .50, .55), (.50, .90, -.12), (.25, -.35, .80), .25, .20), fr=F(0, -.72), fl=L(0, .08, 0, .4))
    over = st(drop=.02, x=-.05, y=-.36, hips=(-.08, 0, -.34), spine=(-.16, 0, -.22), chest=(-.24, .05, -.30), nape=(.04, 0, .25), head=(.10, 0, .45), jaw=.5, at=(-.94, -.86, 2.42), way=(-.16, -.20, .96), axle=(-.95, .1, -.2), free=(1.24, .22, 1.72), elr=(-.8, .3, -.5), w=wing((.62, .62, .72), (.36, .92, .12), (.20, -.40, .85), .26, .22), tail=((0, 0, .25),) * 3, fr=F(0, -.72), fl=L(0, .10, 0, .5))
    rec = st(drop=.09, y=-.16, hips=(0, 0, -.12), chest=(-.05, 0, -.10), head=(.05, 0, .18), at=(-.98, -.56, 1.72), way=(-.42, -.25, .88), w=wing(A0 + V((.15, .1, .2)), F0 + V((.9, .7, .6)), o=.25), free=(1.08, -.15, 1.32), fr=F(0, -.32, .05), fl=L(0, .03, 0, .2))
    drive(u, n, [(0, st()), (6, wind), (8, merge(wind, {'hips': Lo(.02, .02, -.03), '@at': Lo(.02, .02, -.02)}), dict(go='snap')), (9, side, dict(go='snap')), (HIT2, cut, dict(go='out')), (12, over), (15, merge(over, {'hips': Lo(0, -.01, .01), '@at': Lo(.0, .03, .01)})), (21, rec), (n, st())])

# ------------------------------------------------------------------ his abilities, by the names of the battle's events: the key frame, and how long after its event that moment comes
MOVES = {'breath': (9, .17), 'wings': (19, .50), 'dragonform': (11, .46)}
def act_breath(u):
    # he draws breath: up on his toes, chest out, neck and head right back, wings lifting; then the neck shoots out low and long and he drags the fire across all of them, from his right to his left
    n = 24; fang = dict(at=(-1.06, .42, 1.42), way=(-.34, .92, .28), axle=(1, .3, 0), elr=(-.6, .8, .1))
    rear = st(drop=-.05, y=.26, hips=(-.14, 0, -.08), spine=(-.24, 0, -.06), chest=(-.30, 0, -.10), nape=(-.34, 0, -.05), head=(.44, 0, .0), jaw=.12, long=(-.02, .30), at=(-1.04, .18, 1.62), way=(-.44, .72, .52), axle=(1, .3, 0), free=(.92, .28, 1.62), palm=(.3, 0, 0), w=wing((.50, .80, .66), (.36, .92, .24), (.14, -.42, .88), .46, .38), tail=((.2, 0, 0),) * 3, fr=F(0, .10), fl=L(0, .06, .08, -.3))
    def blow(a, k=0.): return st(drop=.40 + k, x=-.10 * a, y=-.30, hips=(.24, 0, .10 * a), spine=(.36, 0, .16 * a), chest=(.34, 0, .24 * a), nape=(.55, 0, .34 * a), head=(-1.38, 0, .42 * a), jaw=.85, long=(.22, .02), free=(1.10, -.10 - .15 * a, 1.05), palm=(.4, 0, 0), w=wing((.55, .70, .62), (.40, .88, .30), (.22, -.30, .88), .36, .30), tail=((.25, 0, -.12 * a),) * 3, fr=F(-.05, .22, 0, .35), fl=L(.05, -.62), **fang)
    drive(u, n, [(0, st()), (4, merge(rear, {'nape': R(.15), 'hips': Lo(0, -.06, -.03)})), (6.5, rear, dict(go='snap')), (9, blow(-1.), dict(go='out')), (13, blow(-.05, .02)), (17, blow(1.)), (20, st(drop=.20, y=-.16, hips=(.10, 0, .05), spine=(.14, 0, .06), chest=(.10, 0, .08), nape=(.15, 0, .1), head=(-.40, 0, .15), jaw=.2, long=(.04, 0), at=(-1.0, .0, 1.38), way=(-.52, .42, .74), axle=(.9, -.2, .1), w=wing(A0 + V((.1, .2, .1)), F0 + V((.3, .9, .6)), o=.15), fr=F(0, .08), fl=L(0, -.34, .05))), (n, st())],
          ev={'flame': [(7.5, 0), (9, 1.), (11, 1.15), (16.5, 1.0), (19, 0)]})

def act_wings(u):
    # down until the ground has all of him, the fang out behind; then the wings snap open and he is gone. Over the top he hangs, legs drawn up; the wings shut, he falls on the point; and lands on one knee behind it, the claw on the ground, the wings thrown up to stop him
    n = 32
    crouch = st(drop=.56, y=.06, hips=(.30, 0, -.05), spine=(.34, 0, 0), chest=(.26, 0, -.05), nape=(.0, 0, .0), head=(-.85, 0, .05), jaw=.08, at=(-.98, .20, .92), way=(-.22, .96, .10), axle=(1, .2, 0), elr=(-.6, .8, .3), free=(.62, -.72, .50), w=wing((.45, .40, .95), (.18, .80, -.55), (.6, -.5, .3), .05), tail=((.2, 0, 0),) * 3, fr=F(-.10, .10, 0, 0, -.2), fl=L(.10, -.12, 0, 0, .2))
    off = st(drop=-.42, y=-.16, hips=(.10, 0, 0), spine=(-.06, 0, 0), chest=(-.14, 0, 0), nape=(-.10, 0, 0), head=(-.20, 0, 0), jaw=.35, at=(-1.02, .22, 1.95), way=(-.24, .92, -.20), axle=(1, .2, 0), elr=(-.6, .8, -.2), free=(1.02, .20, 1.95), w=wing((.97, .06, .25), (.93, .34, -.16), (.22, -.90, .38), .74, .66, .12), tail=((.35, 0, 0), (.1, 0, 0), (0, 0, 0)), fol=1., fr=F(0, .22, -.26, .9), fl=L(0, .30, -.33, 1.0))
    push = st(drop=.0, y=-.16, hips=(.14, 0, 0), spine=(.06, 0, 0), chest=(.0, 0, 0), nape=(-.05, 0, 0), head=(-.35, 0, 0), jaw=.25, at=(-1.02, .22, 1.50), way=(-.24, .95, -.10), axle=(1, .2, 0), elr=(-.6, .8, .0), free=(.95, .0, 1.35), w=wing((.85, .20, .60), (.70, .55, -.25), (.35, -.45, .70), .45, .40), tail=((.3, 0, 0), (.1, 0, 0), (0, 0, 0)), fr=F(0, .10, 0, .65), fl=L(0, .02, 0, .6))
    top = st(drop=-.98, y=-.10, hips=(-.10, 0, 0), spine=(.12, 0, 0), chest=(-.06, 0, 0), nape=(.15, 0, 0), head=(-.05, 0, 0), jaw=.45, at=(-.58, .10, 3.42), way=(.04, .70, .70), axle=(1, 0, 0), elr=(-1, .1, .2), free=(.70, -.70, 2.85), palm=(-.6, 0, 0), w=wing((.70, .28, .95), (.55, .62, .72), (.12, -.62, .80), .62, .55), tail=((-.1, 0, 0),) * 3, fol=1., fr=F(-.04, -.34, .22, .5), fl=L(.04, -.42, .34, .4))
    stoop = st(drop=-.62, y=-.20, hips=(.42, 0, 0), spine=(.30, 0, 0), chest=(.22, 0, 0), nape=(.10, 0, 0), head=(-.60, 0, 0), jaw=.7, at=(-.40, -.92, 2.30), way=(.06, -.78, -.62), axle=(1, 0, 0), elr=(-1, .3, .3), free=(.98, .18, 2.45), w=BACK, tail=((.3, 0, 0), (.25, 0, 0), (0, 0, 0)), fol=1., fr=F(0, .26, -.18, .9), fl=L(0, -.10, .16, .4))
    land = st(drop=.62, y=-.10, hips=(.22, 0, .06), spine=(.30, 0, .04), chest=(.24, 0, .05), nape=(.05, 0, 0), head=(-.62, 0, -.05), jaw=.5, at=(-.42, -.98, 1.02), way=(.04, -.90, -.43), axle=(1, 0, 0), elr=(-1, .2, .1), free=(.68, -.80, .40), ell=(.9, .4, .2), palm=(-.7, 0, 0), w=wing((.62, .30, .95), (.50, .55, .85), (.15, -.70, .65), .60, .50), tail=((.15, 0, 0), (.1, 0, 0), (0, 0, 0)), fr=F(-.02, .50, -.10, .95), fl=L(.04, -.40))
    held = merge(land, {'hips': Lo(0, -.02, -.04), 'head': R(.10), '@at': Lo(0, .0, -.05)}, wing(V((0, .10, -.08)), V((.0, .15, -.16)), V((0, 0, 0)), -.08))
    rise = st(drop=.24, y=-.10, hips=(.08, 0, .04), spine=(.10, 0, 0), chest=(.06, 0, 0), head=(-.12, 0, 0), at=(-.72, -.76, 1.22), way=(-.18, -.62, .74), axle=(1, -.2, .1), free=(.98, -.40, 1.02), w=wing(A0 + V((.15, .1, .25)), F0 + V((.7, 1.1, .8)), o=.25), fr=F(0, .20, 0, .4), fl=L(0, -.22))
    over_ = merge(stoop, {'hips': {'l': (0, .05, .22), 'r': (-.24, 0, 0)}, 'spine': R(-.10), 'chest': R(-.14), 'head': R(.25), '@at': Lo(-.08, .35, .85), '@way': Lo(0, .55, 1.65)}, wing(V((.25, -.2, .5)), V((.3, -.1, .3)), V((0, -.2, 0)), .25, .25))          # the turn
    drive(u, n, [(0, st()), (5, crouch), (7, merge(crouch, {'hips': Lo(0, .01, -.03)}), dict(go='snap')), (8.2, push), (9.4, off), (13, top), (14.5, merge(top, {'hips': Lo(0, -.02, .0)})), (15.7, over_), (17, stoop, dict(go='snap')), (19, land, dict(go='out')), (21, held), (24, merge(held, {'hips': Lo(0, .01, .02)})), (28, rise), (n, st())])

def act_dragonform(u):
    # the king is done with it: he folds up over his own heart, wings shut round him; it tears him open, arms, wings and jaws at the sky, and the roar does not end: he grows with it, and the fire climbs. The game puts the dragon there on the last frame, so it ends on that pose
    n = 28; G = 1.15
    fold = st(drop=.44, y=.04, hips=(.22, 0, 0), spine=(.32, 0, 0), chest=(.32, 0, 0), nape=(.40, 0, 0), head=(.20, 0, 0), jaw=.0, at=(-.52, -.70, 1.10), way=(-.62, .62, .40), axle=(.8, .5, .2), free=(.34, -.80, 1.30), palm=(.8, 0, 0), w=wing((.55, -.10, .75), (-.10, -.32, -.95), (.55, -.60, 0), -.12, -.05), tail=((.1, 0, .3),) * 3, fr=F(-.10, .06, 0, 0, -.2), fl=L(.10, -.02, 0, 0, .2))
    def burst(k=0.): return st(drop=.10 - .05 * k, y=-.08, hips=(-.02, 0, 0), spine=(-.12, 0, 0), chest=(-.20, 0, 0), nape=(-.16 - .05 * k, 0, 0), head=(-.52, 0, 0), jaw=1.05, long=(.06, .14), at=(-1.16, -.66, 2.34), way=(-.34, -.40, .85), axle=(.9, -.3, .2), free=(1.28, -.20, 2.46), palm=(.5, 0, 0), elr=(-.5, .5, -.7), ell=(.5, .7, -.6),
                               w=wing((.70, .55, .85), (.58 - .06 * k, .78, .42 + .14 * k), (.08, -.46, .86), .58 + .06 * k, .54), tail=((.30, 0, .1), (.35, 0, .2), (.2, 0, .2)), fr=F(-.16, .06, 0, 0, -.25), fl=L(.16, -.04, 0, 0, .25))
    def last(f, P):
        k = 1 + (G - 1) * smooth(14, 28, f) ** 1.2 + .02 * bump(f, 10, 14); P['root'] = {'s': (k, k, k)}; P[WEAPON] = {**P.get(WEAPON, {}), 's': (k, k, k)}; return P
    drive(u, n, [(0, st()), (5, fold), (8, merge(fold, {'hips': Lo(0, .01, -.04)}), dict(go='snap')), (10, burst(-1.)), (12, burst(.2)), (20, burst(.6)), (n, burst(1.))], after=lambda f, P: merge(P, shake(f, .6 * bump(f, 5, 9) + smooth(10, 12, f))), last=last,
          ev={'blaze': [(8, 0), (11, .75), (16, .85), (28, 1.05)], 'flame': [(9, 0), (11, .55), (24, .6), (28, .7)]})
