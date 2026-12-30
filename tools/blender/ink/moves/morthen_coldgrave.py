"""Morthen Coldgrave: he died standing up and has not bent since. He hangs in the air like something on a hook, comes on as a slow tilted glide with everything he wears dragging after him, and is in no hurry:
every blow is an order. The staff's flame goes out in front of the whole length of him; the free hand rakes; one finger is a sentence. When it goes out of him there was nobody in the robe."""
_h = os.path.dirname(__file__) if 'os' in globals() else __import__('os').path.dirname(__file__)
import os; [exec(open(os.path.join(_h, q)).read(), globals()) for q in ('_ik.py', '_undead.py', '_demon.py')]
from ink import frame as _frame
GR = V(H['staff'])
FL = H['load'] - H['staff']; WR = H['hand_R'] - GR; W0 = (WR - V((0, 0, WR.z))).normalized()
REST = _frame((0, 0, 0), (.10, -.95, .10), (-.12, -.10, -1)).to_3x3()       # how the open hand lies at rest: (along the fingers, back of the hand)
AX = REST @ V((1, 0, 0))
STRIDE = None           # he has no feet
def basis(d, w):
    d = V(d).normalized(); w = V(w); w = (w - d * w.dot(d)).normalized(); return Matrix((w, d.cross(w), d)).transposed()
R0 = basis((0, 0, 1), W0)

class King(Body):
    """The marks of _demon.Body, and: 'mR' is where the right fist holds the staff (which hangs on the root, so that hand and staff go apart when he falls), 'aim:staff' its way; the fist turns to its elbow by itself.
    'lz', 'ly': the way the left hand's fingers go and its back looks; 'curl': Lo(first finger, the other three), 0 open to 1 a fist; 'at': where the shot leaves from: 0 the flame, 1 the left hand."""
    def solve(self, u, P):
        P = dict(P); lz, ly, cu, at_ = (P.pop(k)['l'] for k in ('lz', 'ly', 'curl', 'at')); st = P.pop('aim:staff')['l']; mR = P.pop('mR'); mL = P.pop('mL'); eR = P.pop('eR')['l']; eL = P.pop('eL')['l']; A = {}
        def aim(k, M):
            q = M.to_euler('XYZ'); old = self.mem.get(k)
            if old is not None: q.make_compatible(old)
            self.mem[k] = q.copy(); A[k] = tuple(q)
        RS = aimed_(*st).to_matrix(); aim('staff', RS); P['staff'] = {**P.get('staff', {}), 'l': tuple(V(mR['l']) - GR)}
        hold(u, None) if not hasattr(u, '_arms') else None
        sh = _rig(u).fk(P, 'arm_R').to_translation(); d = RS @ V((0, 0, 1)); w = sh - V(mR['l']) + V(eR).normalized() * .22; RH = basis(d, w) @ R0.inverted(); P['hand_R'] = R(0, 0, 0)
        P = grab(u, P, '_R', V(mR['l']) + RH @ WR, (0, 0, 0), eR); aim('hand_R', RH)
        P['hand_L'] = R(0, 0, 0); P = grab(u, P, '_L', mL['l'], (0, 0, 0), eL); Z = V(lz).normalized(); Y = V(ly); Y = (Y - Z * Y.dot(Z)).normalized(); aim('hand_L', _frame((0, 0, 0), Z, Y).to_3x3() @ REST.inverted())
        for b, k in (('idx', cu[0]), ('fin', cu[1])):
            for q, g in ((b, 1.15), (b + '2', 1.55)): P[q] = {'r': tuple(Matrix.Rotation(-g * k, 3, AX).to_euler('XYZ'))}
        for b, d in (('wisp', REST @ V((0, -.105, -.02))), ('tip', V((0, 0, -.10)))):       # what is shrunk to nothing goes into the palm, or the cup
            z = P[b]['s'][2]
            if z < .06: P[b] = {**P[b], 'l': tuple(d)}
        HL = _rig(u).fk(P, 'hand_L').to_translation() + Z * .30; F_ = V(mR['l']) + RS @ FL; P['load'] = Lo(*(F_.lerp(HL, clamp(at_[0])) - H['load'])); P['aims'] = A
        return P
KG = King()
SP = {**{k: dict(w=.42, z=.42, g=.8, kv=(1.6, 0, .8)) for k in ('rF1', 'rR1', 'rL1', 'rB1')}, **{k: dict(w=.36, z=.36, g=.8, kv=(1.2, 0, .8)) for k in ('rF2', 'rR2', 'rL2', 'rB2')},
      'c1': dict(w=.42, z=.5, g=.28, kv=(1.2, 0, .5)), 'c2': dict(w=.38, z=.42, g=.42, kv=(1.4, 0, .8)), 'c3': dict(w=.34, z=.38, g=.55, kv=(1.4, 0, 1.2)), 'c4': dict(w=.32, z=.36, g=.7, kv=(1.2, 0, 1.4)), 'key': dict(w=.55, z=.28, kv=(1.5, 0, 0)), 'slv_R': dict(w=.40, z=.34, g=.8, kv=(1.2, 0, 0)), 'slv_L': dict(w=.40, z=.34, g=.8, kv=(1.2, 0, 0)), 'crown': dict(w=.8, z=.4, g=.15)}

def pose(up=.012, y=0., x=0., lean=0., tw=0., roll=0., head=0., look=0., cock=0., jaw=.03, R_=(-.490, -.420, 1.290), st=(0, 0, 0), L_=(.400, -.330, 1.330), lz=(.10, -.95, .25), ly=(-.12, -.10, -1), curl=(.12, .20), at=0., eR=(-.8, .55, -.35), eL=(.85, .45, -.4),
         trail=0., fan=0., twist=0., tr=(0, 0, 0, 0), slv=0., flame=1., wisp=.01, collar=1., key=0., **kw):
    """up: how high he hangs over his rest place. R_, L_: where the right fist and the left wrist are, both carried up with him. trail: the robe blown back; fan: thrown out all round; tr: the train's four joints (+ lifts it)."""
    q = lambda p: (p[0] + x, p[1] + y, p[2] + up)
    return merge({'hips': {'l': (x, y, up), 'r': (.55 * lean, .7 * roll, .40 * tw)}, 'spine': R(.20 * lean, .15 * roll, .25 * tw), 'chest': R(.25 * lean, .15 * roll, .35 * tw), 'head': R(-.85 * lean + head, -.8 * roll + cock, -.90 * tw + look), 'jaw': R(jaw), 'key': R(-.8 * lean + key), 'collar': {'r': (0, 0, 0), 's': (collar,) * 3},
        'rF1': R(.55 * trail - .50 * fan, 0, twist), 'rF2': R(.45 * trail - .35 * fan), 'rR1': R(.55 * trail, .50 * fan, twist), 'rR2': R(.40 * trail, .35 * fan), 'rL1': R(.55 * trail, -.50 * fan, twist), 'rL2': R(.40 * trail, -.35 * fan), 'rB1': R(.50 * trail + .42 * fan, 0, twist), 'rB2': R(.40 * trail + .30 * fan),
        'c1': R(tr[0]), 'c2': R(tr[1]), 'c3': R(tr[2]), 'c4': R(tr[3]), 'slv_R': R(slv), 'slv_L': R(slv), 'tip': Sc(flame), 'wisp': Sc(wisp), 'mR': mark(*q(R_)), 'mL': mark(*q(L_)), 'aim:staff': Lo(*st), 'eR': Lo(*eR), 'eL': Lo(*eL), 'lz': Lo(*lz), 'ly': Lo(*ly), 'curl': Lo(*curl, 0), 'at': Lo(at)}, kw)
S0 = pose()
def lick(f, P, k=.07):
    """The flame is never still."""
    s = P['tip']['s'][0]; return P | {'tip': {'s': (s * (1 - .5 * k * math.sin(f * 2.1)), s * (1 - .5 * k * math.sin(f * 2.1)), s * (1 + k * math.sin(f * 2.1) + .6 * k * math.sin(f * 1.3 + 1)))}}
def go(u, n, at, loop=False, after=None, sp=SP):
    hold(u, None); bake(u, n, at, KG, sp, loop, after=(lambda f, P: lick(f, after(f, P) or P) if after else lick(f, P)) if not loop else after); ground(u, n, loop)

# ------------------------------------------------------------------ nothing of him goes into the ground: the train's joints give way, then the robe's, then he hangs higher
LOW = [(b, V(p)) for b, p in [('c4', (x, 1.20, .06)) for x in (-.30, 0, .30)] + [('c4', (x, .80, .10)) for x in (-.27, .27)] + [('c3', (x, .50, .32)) for x in (-.24, .24)]]
def ground(u, n, loop=False):
    scn = u.scn; pbs = u.ao.pose.bones
    for f in range(n + 1):
        scn.frame_set(f); ch = False
        for it in range(14):
            bad = [(b, pbs[b].matrix @ (p - H[b])) for b, p in LOW]; lo = min(bad, key=lambda q: q[1].z)
            if lo[1].z >= .005: break
            b = lo[0]
            for q, w in ((b, 1.), ('c3' if b == 'c4' else 'c2', .5)):
                L = max(.15, (lo[1] - pbs[q].matrix.to_translation()).length); pbs[q].rotation_euler.x += min(.12, w * (.012 - lo[1].z) / L)
            ch = True; bpy.context.view_layer.update()
        if ch:
            for q in ('c2', 'c3', 'c4'): pbs[q].keyframe_insert('rotation_euler', frame=f)
import bpy

def act_idle(u):
    # he hangs there and it breathes for him: up a hand's breadth, down till the ice of his hem touches; then the free hand comes up before his chest and opens round a wisp of cold; he looks at it, closes the hand, slowly, and it is gone
    n = 88
    def at(f):
        t = TAU * f / n; b = .5 - .5 * math.cos(2 * t); s = math.sin(t); h = smooth(16, 32, f) * (1 - smooth(66, 82, f)); op = smooth(28, 38, f) * (1 - smooth(54, 62, f)); w = smooth(30, 42, f) * (1 - smooth(55, 61, f)); c = smooth(54, 63, f) * (1 - smooth(68, 80, f)); lk = smooth(24, 34, f) * (1 - smooth(60, 72, f))
        return pose(.012 + .150 * b, .03 * math.sin(2 * t), .055 * s, lean=-.05 * b + .10 * lk - .04, tw=.10 * s + .16 * h, roll=.05 * math.sin(t - .6), head=.16 * lk - .02 * b, look=.26 * lk - .12 * s * (1 - lk), cock=.12 * lk, jaw=.03 + .10 * op * lk,
            R_=(-.49, -.42 - .10 * h, 1.290 + .02 * b - .03 * h), st=(.05 * math.sin(2 * t - .5) + .36 * h, .04 * s, .04 * s), L_=(.40 - .16 * h, -.330 - .06 * h, 1.330 + .04 * b + .30 * h), lz=(.10 - .30 * h, -.95 + .45 * h, .25 + .55 * h), ly=(-.12 + .45 * h, -.10 - .75 * h, -1 + .55 * h), curl=(.12 - .22 * op + .75 * c, .22 - .30 * op + .72 * c), wisp=.01 + 1.05 * w * (1 + .12 * math.sin(f * 1.4)),
            trail=.05 * math.sin(2 * t - .8), fan=.09 * b - .02, twist=.05 * math.sin(t - 1), tr=(.04 * math.sin(2 * t - .6), .06 * math.sin(2 * t - 1.3), -.05 * b, -.03), slv=.10 * math.sin(2 * t - 1), flame=1 + .10 * w + .14 * c)
    go(u, n, at, True, lambda f, P: P | {'tip': {'s': (P['tip']['s'][0] * (1 - .035 * math.sin(TAU * 28 * f / n)),) * 2 + (P['tip']['s'][0] * (1 + .07 * math.sin(TAU * 28 * f / n) + .05 * math.sin(TAU * 17 * f / n)),)}})

def act_walk(u):
    # a slow tilted glide: he leans on nothing, the staff upright before him like a lantern in a procession, the free arm left behind; he drifts from one side to the other and never looks at the ground
    n = 44
    def at(f):
        t = TAU * f / n; s = math.sin(t); c = math.cos(t); s2 = math.sin(2 * t)
        return pose(.17 + .055 * math.sin(2 * t - .4), -.04 + .05 * s2, .13 * s, lean=.66 + .09 * math.sin(2 * t + .5), tw=-.16 * c, roll=.15 * math.cos(t - .3), head=.06, look=.05 * s, R_=(-.34, -.62 - .03 * s2, 1.36), st=(-.03 + .05 * s2, 0, 0), L_=(.50 + .03 * s, .16 + .05 * s2, 1.16 + .04 * s2), lz=(.35, .35, -.85), ly=(.75, -.60, .10), curl=(.22, .34), eL=(.7, .7, .2),
            trail=.50 + .10 * s2, fan=.04, twist=.10 * c, tr=(-.12 + .03 * s2, -.12 + .06 * math.sin(2 * t - .8), .10 + .09 * math.sin(2 * t - 1.6), .02 + .12 * math.sin(2 * t - 2.4)), slv=.45 + .12 * math.sin(2 * t - 1.2), flame=1.06)
    go(u, n, at, True, lambda f, P: P | {'tip': {'s': (1.04,) * 2 + (1.06 + .08 * math.sin(TAU * 14 * f / n) + .05 * math.sin(TAU * 9 * f / n),), 'r': (.32, 0, 0)}})

HIT = HIT2 = 14
def act_attack(u):
    # the order: he draws himself up and back, the staff laid back over his shoulder, its flame shrunk to a coal; then the whole length of him tips and goes after it, and he is one line from the train to the fire
    n = 38
    dip = pose(.02, .05, lean=.22, tw=-.30, R_=(-.46, -.18, 1.20), st=(-.20, 0, 0), L_=(.34, -.42, 1.34), flame=.8)
    back = pose(.22, .22, lean=-.62, tw=-.75, head=-.04, jaw=.12, R_=(-.40, .16, 1.58), st=(-1.02, .10, 0), L_=(.26, -.66, 1.72), lz=(-.05, -.85, .5), ly=(.1, .5, .85), curl=(.0, .10), eR=(-.9, .3, .3), flame=.50, trail=-.10, fan=.12, tr=(-.05, -.06, 0, 0), slv=-.2, collar=1.04)
    hit = pose(.20, -.42, lean=1.16, tw=.30, head=.0, jaw=.42, R_=(-.16, -.70, 1.42), st=(1.50, .04, 0), L_=(.62, .30, 1.44), lz=(.55, .75, .2), ly=(.6, -.4, .7), curl=(-.05, .05), eR=(-.8, .3, .5), eL=(.7, .5, .4), flame=2.0, trail=.62, tr=(-.15, -.12, .05, .10), slv=.6)
    stick = pose(.17, -.47, lean=1.22, tw=.34, jaw=.36, R_=(-.15, -.72, 1.40), st=(1.54, .05, 0), L_=(.63, .32, 1.42), lz=(.55, .75, .2), ly=(.6, -.4, .7), curl=(-.05, .05), eR=(-.8, .3, .5), eL=(.7, .5, .4), flame=1.45, trail=.70, tr=(-.15, -.12, .05, .10), slv=.6)
    rise = pose(.20, -.10, lean=.18, tw=.15, R_=(-.34, -.46, 1.42), st=(.56, 0, 0), L_=(.52, -.10, 1.36), lz=(.3, -.6, -.4), ly=(.2, -.5, .6), flame=.9, trail=.15)
    go(u, n, [(0, S0), (4, dip), (10, back), (11.5, merge(back, {'hips': Lo(0, .02, .01), 'aim:staff': Lo(-.06, 0, 0)}), 'snap'), (14, hit, 'out'), (18, stick), (27, rise), (33, merge(S0, {'hips': Lo(0, 0, .13), 'mR': Lo(0, 0, .09), 'mL': Lo(0, 0, .09)})), (n, S0)])

def act_attack2(u):
    # the rake: the free hand goes far out and up behind him and a shard freezes over the open claw; he turns the whole of himself round after it, right across, and it leaves the fingers as they pass
    n = 38
    dip = pose(.03, .04, lean=.10, tw=.25, L_=(.52, -.20, 1.30), curl=(.4, .5), flame=.9)
    back = pose(.24, .16, lean=-.30, tw=1.05, roll=-.14, head=-.02, look=-.1, jaw=.10, R_=(-.30, -.62, 1.34), st=(.25, .3, 0), L_=(.68, .42, 1.92), lz=(.35, .45, .85), ly=(.65, .55, -.45), curl=(-.10, -.10), eL=(.8, .5, .2), wisp=1.9, at=1., fan=.16, twist=.25, tr=(-.05, 0, .05, 0), flame=.8)
    hit = pose(.12, -.34, lean=.62, tw=-.85, roll=.10, jaw=.45, R_=(-.72, .16, 1.34), st=(-.30, .5, 0), L_=(.10, -.98, 1.46), lz=(-.25, -.95, .05), ly=(.55, -.15, .75), curl=(-.05, .0), eR=(-.7, .8, 0), eL=(.9, -.1, .5), wisp=1.6, at=1., trail=.35, fan=.10, twist=-.30, slv=.5, tr=(-.1, -.05, .05, .05))
    thru = pose(.08, -.40, lean=.72, tw=-1.30, roll=.14, jaw=.35, R_=(-.74, .26, 1.34), st=(-.34, .6, 0), L_=(-.46, -.72, 1.16), lz=(-.85, -.40, -.35), ly=(.30, -.80, .50), curl=(.20, .30), eR=(-.7, .8, 0), eL=(.9, -.1, .5), wisp=.01, at=1., trail=.35, fan=.12, twist=-.40, slv=.4, tr=(-.1, -.05, .05, .05))
    rise = pose(.16, -.08, lean=.12, tw=-.35, R_=(-.52, -.12, 1.30), st=(-.05, .1, 0), L_=(.22, -.52, 1.26), lz=(-.2, -.9, -.1), ly=(.1, -.3, -.9), curl=(.25, .35), flame=1.05, trail=.08)
    def after(f, P):
        if f >= 14: P = P | {'wisp': Sc(.01)}
        return P
    go(u, n, [(0, S0), (4, dip), (10, back), (11.5, merge(back, {'hips': Lo(0, .02, .01), 'mL': Lo(.01, .03, .03)}), 'snap'), (14, hit, 'snap'), (16, thru, 'out'), (20, merge(thru, {'hips': R(0, 0, -.06), 'mL': Lo(-.02, .03, -.02)})), (28, rise), (n, S0)], after=after)

def _cast(u):
    # the sentence: he goes tall, the hand drawn in to the shoulder; the staff is swept away behind him and one long finger comes out, the arm to its full length, at one of them; he holds it there, quite still; and closes the hand
    n = 46
    draw = pose(.20, .12, lean=-.42, tw=.55, head=-.06, R_=(-.52, -.10, 1.34), st=(-.10, 0, 0), L_=(.26, -.10, 1.88), lz=(-.1, -.5, .9), ly=(.2, .9, .4), curl=(.25, .75), eL=(.9, .4, .1), fan=.10, flame=.8)
    point = pose(.26, -.16, lean=.16, tw=-.62, roll=.02, head=.02, look=.0, jaw=.30, R_=(-.66, .44, 1.40), st=(-1.05, .55, 0), L_=(.10, -.82, 1.72), lz=(-.02, -1, -.06), ly=(.15, -.05, 1), curl=(-.10, .98), eR=(-.6, .9, 0), eL=(.9, .2, -.3), trail=.12, fan=.24, twist=-.10, tr=(-.05, .0, .10, .10), slv=.15, flame=1.5, collar=1.10)
    still = merge(point, {'hips': Lo(0, -.02, .03), 'mR': Lo(0, 0, .03), 'mL': Lo(0, -.02, .02)})
    shut = pose(.10, -.02, lean=.40, tw=-.10, head=.12, jaw=.04, R_=(-.62, .30, 1.40), st=(-.80, .45, 0), L_=(.14, -.52, 1.44), lz=(-.05, -.80, .55), ly=(.3, -.5, .8), curl=(1., 1.), eR=(-.6, .9, 0), eL=(.9, .2, -.4), fan=-.05, trail=.05, slv=.1, flame=2.0, collar=1.0)
    go(u, n, [(0, S0), (7, draw), (10, merge(draw, {'hips': Lo(0, .02, .02), 'mL': Lo(0, .03, .02)}), 'snap'), (14, point, 'out'), (16, still), (24, merge(still, {'hips': Lo(0, 0, .02), 'mL': Lo(0, 0, .02), 'mR': Lo(0, 0, .02)}), 'snap'), (28, shut, 'out'), (33, merge(shut, {'tip': {}})), (40, pose(.10, 0, lean=.05, curl=(.45, .5), R_=(-.50, -.02, 1.32), st=(-.25, .15, 0))), (n, S0)])

def _blizzard(u):
    # the blizzard: he folds down over the staff, till his hem lies on the ground; and goes up half a metre with both arms thrown wide and the head back, and robe, sleeves and train stand out round him like a star; he turns in it; and sinks
    n = 56
    fold = pose(-.0, .04, lean=.62, tw=.10, head=.25, R_=(-.24, -.44, 1.16), st=(.12, .1, 0), L_=(.16, -.46, 1.24), lz=(-.5, -.6, .4), ly=(.4, -.7, -.3), curl=(.9, .9), flame=.45, fan=-.10, trail=-.05, collar=.9)
    star = pose(.56, .02, lean=-.46, tw=0, head=-.34, jaw=.55, R_=(-.48, -.42, 2.10), st=(.16, -.3, 0), L_=(.46, .36, 2.24), lz=(.40, .40, .95), ly=(.30, .80, -.40), curl=(-.22, -.22), eR=(-.9, .2, -.4), eL=(.9, .6, -.3), flame=1.9, fan=1.05, twist=.30, tr=(.42, .30, .22, .20), slv=.0, collar=1.22)
    def after(f, P):
        if 15 <= f <= 42:
            k = smooth(15, 19, f) * (1 - smooth(36, 42, f)); j = (1 if f % 2 else -1) * .012 * k; w = math.sin((f - 15) * .62) * k; P = merge(P, {'hips': {'l': (j, 0, .035 * w), 'r': (0, 0, .22 * math.sin((f - 15) * .23) * k)}, 'mR': Lo(j, 0, .035 * w), 'mL': Lo(-j, 0, .035 * w), 'c3': R(.10 * math.sin(f * .7) * k), 'c4': R(.16 * math.sin(f * .7 - .8) * k), 'rR2': R(0, .12 * math.sin(f * .8) * k), 'rL2': R(0, .12 * math.sin(f * .8 + 1) * k), 'rF2': R(.12 * math.sin(f * .8 + 2) * k)})
        return P
    sink = pose(.16, .02, lean=.05, R_=(-.50, -.18, 1.38), st=(0, 0, 0), L_=(.52, -.26, 1.42), lz=(.2, -.9, 0), ly=(0, -.1, -1), curl=(.1, .1), flame=1.0, fan=.18)
    go(u, n, [(0, S0), (8, fold), (10.5, merge(fold, {'hips': Lo(0, 0, .0), 'mR': Lo(0, 0, -.02)}), 'in'), (15, star, 'out'), (19, merge(star, {'hips': Lo(0, 0, .05), 'mR': Lo(0, 0, .06), 'mL': Lo(0, 0, .06)})), (38, merge(star, {'hips': Lo(0, 0, .0)})), (48, sink), (n, S0)], after=after)

def act_die(u):
    # the flame goes out, and he with it: one jolt back, and there is nobody in the robe. It comes straight down, empty, and lies flat; the skull drops through the collar on to it, the crown rings off it and rolls away
    n = 52
    jolt = pose(.16, .16, lean=-.80, tw=.35, head=-.30, jaw=.60, R_=(-.60, .02, 1.60), st=(-.30, .3, 0), L_=(.66, -.05, 1.86), lz=(.6, .2, .8), ly=(.3, .9, -.1), curl=(-.2, -.2), flame=1.8, fan=.35, tr=(.2, .1, .1, 0))
    out = pose(.18, .20, lean=-.60, tw=.40, head=-.20, jaw=.70, R_=(-.62, .04, 1.60), st=(-.30, .3, 0), L_=(.62, -.10, 1.80), lz=(.5, .1, .5), ly=(.3, .9, -.1), curl=(.1, .2), flame=.02, fan=.35, tr=(.2, .1, .1, 0))
    lies = {'rF1': R(-1.42), 'rB1': R(1.42), 'rR1': R(0, 1.42), 'rL1': R(0, -1.42)}      # the robe opens on the air under it and settles in a ring
    down = pose(-1.09, .12, tw=.20, jaw=.5, R_=(-.55, -.30, 1.24), st=(0, 0, 0), L_=(.55, -.34, 1.28), lz=(.4, -.7, .10), ly=(.1, .2, 1), curl=(.3, .3), flame=.02, tr=(.30, .10, -.20, -.30), spine=R(.25), chest=R(.20), **lies)
    flat = pose(-1.10, .14, tw=.12, jaw=.12, R_=(-.52, -.60, 1.24), st=(0, 0, 0), L_=(.52, -.62, 1.26), lz=(.4, -.7, .06), ly=(.1, .2, 1), curl=(.3, .3), flame=.02, tr=(-.30, .04, -.52, -.52), spine=R(.76), chest=R(.70), **lies)
    def after(f, P):
        k = smooth(7, 17, f); P = dict(P)
        for b, s in (('hipsB', (1.5, 1.5, .10)), ('spineB', (1.25, 1.1, .30)), ('chestB', (1.25, .7, .60)), ('rF1', (1, .35, .74)), ('rB1', (1, .35, .74)), ('rR1', (.35, 1, .74)), ('rL1', (.35, 1, .74)), ('slv_R', (1, 1, .12)), ('slv_L', (1, 1, .12)), ('key', (1, 1, .5)), ('jaw', (1, 1, .62))): P[b] = {**P.get(b, {}), 's': tuple(mix(1, q, k) for q in s)}
        return P
    dead = {**SP, **{b: dict(w=.7, z=.7, g=.4) for b in ('rF1', 'rF2', 'rR1', 'rR2', 'rL1', 'rL2', 'rB1', 'rB2', 'c1', 'c2')}}
    go(u, n, [(0, S0, 'snap'), (3, jolt), (6, out, 'in'), (16, down, 'in'), (22, flat), (24, merge(flat, {'hips': Lo(0, 0, .03)})), (27, flat), (n, flat)], after=after, sp=dead)
    toss(u, n, [('head', 6, 19, (.06, -.92, .06), (-.42, .22, .40), .16, ((1, 0, 0), 0), .18), ('crown', 5, 25, (.10, -1.52, .13), (1.45, .25, .6), .50, ((1, .15, 0), 1.), .16), ('staff', 6, 24, (-.66, -.42, .17), (PI / 2, 0, -.40), .10, ((1, 0, 0), 0), .08)], hop=7)

# his two abilities, named like the battle's events, at the pace of a fight
act_cast = retime(_cast, (0, 0), (14, 11), (28, 23), (46, 38))
act_blizzard = retime(_blizzard, (0, 0), (15, 11), (40, 28), (56, 38))
MOVES = {'cast': (11, .12), 'blizzard': (11, .30)}
