"""Brunna Thunderhand: a smith at work, and she loves it. The hammer that no one else can lift lives on her shoulder; she walks under it as if it were a loaf of bread, whistling, and what she does with it
is what one does at an anvil: a blow and the little tap after it, the striker's round swing, and at the end a hand held out for the tool to come back to."""
import os
exec(open(os.path.join(os.path.dirname(__file__), '_dwarf.py')).read(), globals())
import random as _rnd
WEAPON = 'hammer'; SPAN = (.13, .66); PADS = .30; GIVE = .16
MOVES = {'clap4': (12, .06), 'hammer': (10, .04)}
FR, FL = (-.05, .10, 0, 0, -.30), (.06, -.12, 0, 0, .12)
REST, OVER = (-.37, -.35, 1.34), (-.03, .80, .60)          # the hammer lies on the golden shoulder
HIP = (.45, -.03, .98)          # and the other fist on the hip
_cloth = [hang('tab_F', (0, -.22, -1), .38, .42, .34, .25, .8), hang('tab_F2', (0, -.12, -1), .36, .30, .26, .35, .65), hang('tab_B', (0, .42, -1), .28, .32, .26, .25, .7), hang('tab_B2', (0, .30, -1), .26, .28, .22, .30, .55), hang('tab_B3', (0, .28, -1), .26, .26, .20, .30, .5),
          hang('braid_L', (.065, -.215, -.33), .40, .30, .20, .30, .6, .10), hang('braid_L2', (-.03, -.05, -1), .30, .26, .16, .35, .5, .08), hang('braid_R', (-.025, .30, -.32), .44, .30, .20, .30, .6, .10), hang('braid_R2', (0, .06, -1), .30, .26, .16, .35, .5, .08)]
LEAST = {'tab_B': -.04, 'tab_B2': -.10, 'tab_B3': -.12, 'braid_R': -.10, 'braid_R2': -.25}

def st(**k):
    e = k.pop('elb', (1., .55, .05)); d = dict(drop=.06, hips=(.02, 0, -.14), spine=(-.03, 0, -.04), chest=(-.04, 0, -.06), head=(-.36, 0, .0), at=REST, way=OVER, gap=.45, off=1., free=HIP, claw_R=R(0, 0, 0)); d.update(k)
    P = pose(**d); P['@elb'] = Lo(*e); P['spark'] = {'s': (.01, .01, .01), 'r': (0, 0, 0)}; P['sparkH'] = {'s': (.01, .01, .01), 'r': (0, 0, 0)}; return P
def two(**k): d = dict(off=0., elb=(.8, .45, -.4)); d.update(k); return st(**d)          # both fists on the haft
def d_(a, x=0.): return (x, -math.sin(math.radians(a)), math.cos(math.radians(a)))          # a hammer swung over the head: 0 up, 90 ahead, -90 behind

def fin(u, P):
    """Arms, fists and hammer; and the apron goes where the knees push it."""
    e = P.pop('@elb', {'l': (1., .55, .05)})['l']; P = solved(u, P, elbows=((-.8, .5, -.45), e)); a = []
    for q in ('thigh_R', 'thigh_L'): d = _mat(P.get(q, {}).get('r', (0, 0, 0))) @ V((0, 0, -1)); a.append(math.atan2(-d.y, -d.z))          # how far ahead the knee is
    f = max(0., max(a) - .10); b = max(0., -min(a) - .25); own = P.get('tab_F', {}).get('r', (0, 0, 0)); ow2 = P.get('tab_F2', {}).get('r', (0, 0, 0)); tb = P.get('tab_B', {}).get('r', (0, 0, 0))
    P['tab_F'] = R(min(-.62 * f, own[0]) if own[0] <= 0 else -.62 * f + own[0], own[1], own[2]); P['tab_F2'] = R(.40 * f + ow2[0], 0, 0); P['tab_B'] = R(.35 * b + tb[0], tb[1], tb[2]); u.__dict__.setdefault('_ap', []).append((P['tab_F']['r'][0], P['tab_F2']['r'][0])); return P
def sparks(ev):
    """Sparks jump: (bone, frame, size, frames it lasts)."""
    def do(f, P):
        for b, f0, k, n in ev:
            if f0 <= f < f0 + n: q = _rnd.Random(f * 7 + f0); s = k * (1 - .65 * (f - f0) / n) * q.uniform(.75, 1.1); P[b] = {'s': (s, s, s), 'r': (q.uniform(-3, 3), q.uniform(-1.5, 1.5), q.uniform(-3, 3))}
        return P
    return do
def rest_back(u, n):
    """Tails and braids stay out of her back, and the apron in front of her knees, whatever the springs say."""
    import bpy
    held_back(u, n, LEAST); scn = bpy.context.scene; pb = u.ao.pose.bones; ap = u._ap[:n] + [u._ap[n] if len(u._ap) > n else u._ap[0]]; u._ap = []; rec = []
    for f in range(n + 1): scn.frame_set(f); rec.append((min(ap[f][0] + .05, pb['tab_F'].rotation_euler.x), min(ap[f][1] + .12, pb['tab_F2'].rotation_euler.x)))
    for f, (a, b) in enumerate(rec):
        for q, x in (('tab_F', a), ('tab_F2', b)): scn.frame_set(f); pb[q].rotation_euler.x = x; pb[q].keyframe_insert('rotation_euler', frame=f)
def drive(u, n, keys, ev=(), after=None):
    zap = sparks(ev)
    def last(f, P): P = after(f, P) or P if after else P; return zap(f, fin(u, P))
    kit.play(u, n, keys, _cloth, last); short(u, u.ao.animation_data.action.name); rest_back(u, n)
def round2(u, n, at, ev=()):
    zap = sparks(ev); kit.loop(u, n, lambda f: zap(f % n, fin(u, at(f))), _cloth); short(u, u.ao.animation_data.action.name); rest_back(u, n)
F = lambda dx=0, dy=0, dz=0, p=0, w=0: (FR[0] + dx, FR[1] + dy, dz, p, FR[4] + w)
L = lambda dx=0, dy=0, dz=0, p=0, w=0: (FL[0] + dx, FL[1] + dy, dz, p, FL[4] + w)
def off_(a, d): return tuple(p + q for p, q in zip(a, d))

def act_idle(u):
    # fist on her hip, one boot tapping; then she bounces the hammer off her shoulder, it turns over once in the air and smacks into the gauntlet so that her knees give; a spark jumps, she likes that
    n = 84; A, B = 34, 50
    def at(f):
        t = TAU * f / n; b = math.sin(3 * t); s = math.sin(t); dip = bump(f, 22, 33); up = smooth(30, 35, f) * (1 - smooth(46, 51, f)); hit = kit.ring((f - 50) / 24, 2.2, 6) * smooth(49, 50.5, f) * (1 - smooth(66, 74, f)); bck = smooth(52, 62, f); air = smooth(27, 34, f) * (1 - bck)
        look = bump(f, 58, 80); tap = max(0., math.sin(TAU * f / 10.5)) * (1 - smooth(16, 22, f)) + max(0., math.sin(TAU * (f - 73.5) / 10.5)) * smooth(73, 74, f)
        h = V(REST).lerp(V((-.52, -.50, 1.16)), air); w = V(OVER).normalized().lerp(V((-.08, -.12, 1)), smooth(27, 33, f) * (1 - bck))
        P = st(drop=.06 + .018 * b + .10 * dip - .08 * up + .14 * hit, x=.055 * s, y=.02 * dip, hips=(.02 + .10 * dip - .06 * up + .08 * hit, -.09 * s, -.14 + .05 * s), spine=(-.03 - .035 * b + .10 * dip - .10 * up, .06 * s, -.04), chest=(-.04 - .05 * b + .08 * dip - .12 * up + .10 * hit, .05 * s, -.06 - .16 * air),
               head=(-.36 + .03 * b - .30 * up + .30 * hit + .30 * look, .10 * math.sin(2 * t) - .14 * look, .0 + .50 * math.sin(2 * t) * (1 - air) * (1 - look) * (1 - abs(hit)) - .34 * look), at=(h.x + .055 * s, h.y, h.z - .018 * b - .13 * dip + .20 * up - .16 * hit), way=w, free=(HIP[0] + .05 * s, HIP[1], HIP[2] - .018 * b - .09 * dip + .07 * up - .11 * hit), claw_R=R(0, OPEN * .8 * smooth(A, A + 2, f) * (1 - smooth(B - 1, B + 1, f)), 0))
        return plant(u, P, FR, (FL[0], FL[1], .0 + .10 * .13 * tap, -.28 * tap, FL[4]))
    round2(u, n, at, [('spark', 51, .55, 3), ('spark', 62, .8, 6)])
    flip(u, A, B, 1.0, -1)

OPEN = 1.25
def flip(u, f0, f1, high, turns):
    """The hammer leaves the hand at f0, turns over in the air and is back in it at f1."""
    import bpy
    scn = bpy.context.scene; pb = u.ao.pose.bones['hammer']; M = {}
    for f in range(f0, f1 + 1): scn.frame_set(f); M[f] = pb.matrix.copy()
    g = V((0, 0, .95))          # it turns about its own weight
    for f in range(f0 + 1, f1):
        t = (f - f0) / (f1 - f0); m = M[f]; r = m.to_3x3().normalized(); c = m.to_translation() + r @ g; c.z += 4 * high * t * (1 - t) * .42; r = Matrix.Rotation(TAU * turns * t, 3, 'X') @ r; p = c - r @ g; scn.frame_set(f); place(u, f, 'hammer', p, r.to_euler('XYZ'))

def act_walk(u):
    # a stroll with half a smithy on her shoulder: hips rolling, head nodding to the tune she whistles, the free arm swinging wide; on every fourth step she hitches the hammer up and lets it fall back
    n = 40; S = 1.66 * n / 24 / 2
    def at(f):
        ph = 2 * f / n; t = TAU * ph; c = math.cos(t); s = math.sin(t - .3); up = cyc(2 * ph, (.0, -.055), (.20, -.095), (.60, .045), (.82, .025)); h = bump(f, 25, 35); land = kit.ring((f - 35) / 24, 3., 9) * (f >= 35); bob = math.sin(TAU * f / n * 2 + .6)
        yaw = .20 * c; x = -.075 * s
        P = st(drop=.075 - up + .03 * land, x=x, hips=(.05, -.15 * s, yaw), spine=(-.07, .13 * s, -yaw * .9), chest=(-.10 - .08 * h + .06 * land, .08 * s, -yaw * 1.1 - .06), head=(-.36 + .09 * math.sin(2 * t + .8) - .06 * h, .16 * bob, yaw * .8 + .10 - .65 * math.sin(TAU * f / n + .4)),
               at=(REST[0] + x - .02 * c, REST[1] - .05 * c + .03, REST[2] + up * 1.25 - .0 + .24 * h - .06 * land), way=(OVER[0], OVER[1] - .22 * h, OVER[2] + .14 * h + .07 * math.sin(2 * t - 1.)), free=(.66 + x, -.02 + .44 * c, .84 + up + .12 * abs(c)), elb=(.9, .7, -.1))
        return plant(u, P, step(ph, S, .54, .15, .65, .32, tuck=.04), step(ph + .5, S, .54, .15, .65, .32, tuck=.04), wide=-.03, out=.20)
    round2(u, n, at, [('spark', 36, .45, 3)])

HIT = 12; HIT2 = 13
def act_attack(u):
    # the anvil: up on her toes with it, straight down with all her weight; it springs back as it would off an anvil, and she lets it fall once more, a little tap, before it swings home to her shoulder
    n = 32
    gather = two(drop=.17, y=.05, hips=(.10, 0, -.20), spine=(.10, 0, -.10), chest=(.06, 0, -.10), head=(-.15, 0, .30), at=(-.34, -.40, 1.08), way=(.03, .52, .85))
    top = two(drop=-.03, y=.10, hips=(-.12, 0, -.10), spine=(-.20, 0, -.05), chest=(-.24, 0, -.05), head=(-.02, 0, .20), at=(-.12, .0, 1.78), way=d_(-40, -.05), gap=.40)
    fall = two(drop=.06, y=-.16, hips=(.10, 0, 0), spine=(.12, 0, 0), chest=(.12, 0, 0), head=(-.20, 0, 0), at=(-.09, -.50, 1.55), way=d_(38, -.04), gap=.32)
    slam = two(drop=.24, y=-.42, hips=(.24, 0, .08), spine=(.30, 0, .06), chest=(.24, 0, .06), head=(-.48, 0, -.10), at=(-.08, -.92, .72), way=d_(103, -.02), gap=.22)
    spring = merge(slam, {'hips': {'l': (0, .06, .12), 'r': (-.14, 0, 0)}, 'spine': R(-.14), 'chest': R(-.14), 'head': R(.18), '@at': Lo(0, .08, .28), '@way': Lo(0, .10, .72)})
    tap = merge(slam, {'hips': {'l': (0, .06, .05), 'r': (-.05, 0, 0)}, 'spine': R(-.05), 'head': R(.14, .16, .14), '@at': Lo(0, .05, .02)})
    drive(u, n, [(0, st(), dict(fr=F(), fl=L())), (3, gather, dict(fr=F(), fl=L())), (8, top, dict(fr=F(0, .02, .10, .7), fl=L(0, -.12, .16, -.3))), (9, merge(top, {'hips': Lo(0, .02, .01)}), dict(fr=F(0, .02, .11, .75), fl=L(0, -.18, .18, -.3), go='snap')),
                 (11, fall, dict(fr=F(0, .04, .04, .5), fl=L(0, -.44, .06, -.2))), (HIT, slam, dict(fr=F(0, .02, .05, .6), fl=L(0, -.46))), (13, merge(slam, {'hips': Lo(0, 0, -.02)}), dict(fr=F(0, .02, .05, .6), fl=L(0, -.46))), (16, spring, dict(fr=F(0, 0, .03, .4), fl=L(0, -.46), go='in')),
                 (19, tap, dict(fr=F(0, 0, .02, .3), fl=L(0, -.46))), (20, tap, dict(fr=F(0, 0, .02, .3), fl=L(0, -.46))),
                 (25, two(drop=.08, y=-.14, hips=(0, 0, -.05), spine=(-.05, 0, 0), chest=(-.06, 0, 0), head=(-.15, 0, 0), at=(-.20, -.44, 1.36), way=d_(12, -.02), gap=.30, off=.35, free=(.50, -.30, 1.05)), dict(fr=F(0, .01, .05, .1), fl=L(0, -.22, .04))), (29, st(drop=.10, at=off_(REST, (0, 0, -.05))), dict(fr=F(), fl=L())), (n, st(), dict(fr=F(), fl=L()))],
          [('sparkH', HIT, 1.3, 4), ('sparkH', 19, .6, 3)])

def act_attack2(u):
    # the striker's round swing: the hammer rolls backward off her shoulder, round behind and low past her hip, and comes up from under them with her whole back in it; it goes on over her head by itself and thumps home on the shoulder
    n = 32
    roll = two(drop=.14, x=-.06, y=.08, hips=(.04, 0, -.50), spine=(.02, 0, -.30), chest=(.0, 0, -.35), head=(-.05, 0, .85), at=(-.52, -.10, 1.22), way=(-.42, .86, .12), axle=(0, 0, 1), gap=.24, off=.5, free=(.10, -.35, 1.05))
    low = two(drop=.28, x=-.08, y=.10, hips=(.14, 0, -.70), spine=(.12, 0, -.35), chest=(.14, 0, -.40), head=(-.22, 0, 1.10), at=(-.52, .02, .98), way=(-.62, .62, -.42), axle=(0, 0, 1), gap=.22)
    under = two(drop=.24, x=-.02, y=-.16, hips=(.14, 0, -.15), spine=(.12, 0, -.10), chest=(.10, 0, -.15), head=(-.22, 0, .30), at=(-.42, -.46, .94), way=(-.60, -.62, -.40), axle=(0, 0, 1), gap=.22)
    rip = two(drop=.05, x=.02, y=-.34, hips=(-.06, 0, .30), spine=(-.05, 0, .16), chest=(-.05, 0, .20), head=(-.10, 0, -.25), at=(-.05, -.80, 1.20), way=(.05, -.98, .10), axle=(.3, 0, 1), gap=.22)
    over = two(drop=-.02, x=.04, y=-.30, hips=(-.14, 0, .42), spine=(-.18, 0, .16), chest=(-.20, 0, .22), head=(-.16, 0, -.30), at=(.02, -.50, 1.76), way=(.22, -.30, .92), axle=(.6, 0, .8), gap=.24, off=.4, free=(.55, -.60, 1.45))
    home = st(drop=.02, y=-.14, hips=(-.05, 0, .05), spine=(-.10, 0, 0), chest=(-.12, 0, 0), head=(-.20, 0, .02), at=(-.30, -.36, 1.50), way=(.06, .30, .95), free=(.62, -.40, 1.10))
    drive(u, n, [(0, st(), dict(fr=F(), fl=L())), (4, roll, dict(fr=F(-.02, .06), fl=L(0, -.02))), (8, low, dict(fr=F(-.02, .08, 0, 0, -.3), fl=L(0, -.04, .08, -.3))), (9, merge(low, {'hips': Lo(0, .02, -.01)}), dict(fr=F(-.02, .08, 0, 0, -.3), fl=L(0, -.12, .10, -.3), go='snap')),
                 (11, under, dict(fr=F(0, .06, .03, .4), fl=L(0, -.40, .02, -.1))), (HIT2, rip, dict(fr=F(0, .0, .08, .8, .2), fl=L(0, -.42))), (15, over, dict(fr=F(.02, -.06, .14, .9, .3), fl=L(0, -.42, .03, .3))), (18, merge(over, {'hips': Lo(0, .02, -.01), '@at': Lo(-.03, .04, -.02), '@way': Lo(-.04, .12, 0)}), dict(fr=F(.02, -.10, .12, .7, .3), fl=L(0, -.42, .02, .2))),
                 (23, home, dict(fr=F(0, -.04, .03, .2), fl=L(0, -.26))), (27, st(drop=.13, hips=(.06, 0, -.10), at=off_(REST, (0, 0, -.08)), head=(-.12, .10, .02), free=off_(HIP, (0, 0, -.06))), dict(fr=F(), fl=L(0, -.04))), (n, st(), dict(fr=F(), fl=L()))],
          [('sparkH', HIT2, 1.2, 4)])

def act_clap4(u):
    # Thunderclap: she goes up with it, both boots off the ground, and drives it into the earth between her feet; the ground throws her braids and apron up; she hangs over the haft, looks up from under her brow and shakes with laughter
    n = 36; k = MOVES['clap4'][0]
    dip = two(drop=.24, y=.02, hips=(.12, 0, -.10), spine=(.12, 0, 0), chest=(.10, 0, 0), head=(-.25, 0, .10), at=(-.30, -.38, 1.10), way=(.03, .40, .92))
    leap = two(drop=-.24, y=-.02, hips=(-.14, 0, 0), spine=(-.22, 0, 0), chest=(-.24, 0, 0), head=(-.10, 0, 0), at=(-.10, -.05, 1.98), way=d_(-32, -.03), gap=.30)
    slam = two(drop=.30, y=-.18, hips=(.34, 0, 0), spine=(.34, 0, 0), chest=(.26, 0, 0), head=(-.50, 0, 0), at=(-.10, -.62, 1.00), way=d_(136, .02), gap=.20)
    toss_ = merge(slam, {'hips': {'l': (0, .04, .20), 'r': (-.12, 0, 0)}, 'spine': R(-.10), 'chest': R(-.10), 'head': R(.30), '@at': Lo(0, .02, .05), 'tab_F': R(-.75), 'tab_F2': R(-.45), 'tab_B': R(.85), 'tab_B2': R(.45), 'tab_B3': R(.30), 'braid_L': R(-.9), 'braid_R': R(.9)})
    hang_ = merge(slam, {'hips': {'l': (0, .02, .02), 'r': (0, 0, 0)}, 'head': R(.10)}); grin = merge(slam, {'hips': {'l': (0, .02, .06), 'r': (-.04, 0, 0)}, 'spine': R(-.05), 'head': R(-.12, .20, .15)})
    WR, WL = F(-.12, -.04, 0, 0, -.25), L(.12, .02, 0, 0, .25)
    def laugh(f, P): q = math.sin(TAU * (f - 21) / 4) * bump(f, 20, 30); P['chest'] = R(P['chest']['r'][0] + .09 * q, 0, P['chest']['r'][2]); P['hips'] = {**P['hips'], 'l': off_(P['hips']['l'], (0, 0, .030 * q))}; return P
    drive(u, n, [(0, st(), dict(fr=F(), fl=L())), (3, dip, dict(fr=F(), fl=L())), (8, leap, dict(fr=F(-.04, .06, .26, .6), fl=L(.04, .08, .30, .5))), (9, merge(leap, {'hips': Lo(0, 0, .02)}), dict(fr=F(-.05, .06, .28, .6), fl=L(.05, .06, .32, .5), go='snap')),
                 (k, slam, dict(fr=WR, fl=WL)), (k + 1, merge(slam, {'hips': Lo(0, 0, -.03)}), dict(fr=WR, fl=WL)), (k + 4, toss_, dict(fr=off_(WR, (0, 0, .07, .3, 0)), fl=off_(WL, (0, 0, .09, .3, 0)))), (k + 7, hang_, dict(fr=WR, fl=WL)), (k + 10, grin, dict(fr=WR, fl=WL)), (k + 15, grin, dict(fr=WR, fl=WL)),
                 (32, st(drop=.09, y=.02, spine=(-.08, 0, 0), at=(-.34, -.40, 1.44), way=(.02, .35, .93), free=(.56, -.20, 1.05)), dict(fr=F(-.03, 0, .04), fl=L(.02))), (n, st(), dict(fr=F(), fl=L()))],
          [('sparkH', k, 2.0, 9), ('spark', k, 1.1, 6), ('spark', k + 13, .7, 4)], laugh)

def act_hammer(u):
    # she leans right back and heaves it over her head with both arms, and goes after it so far that one leg flies up; then she stands there with the gauntlet out, fingers spread and crackling, as sure of it as of a dog;
    # crooks them, pulls, and takes the weight of it with a step back
    n = 38; k = MOVES['hammer'][0]
    back = two(drop=.10, y=.24, hips=(-.22, 0, -.35), spine=(-.22, 0, -.20), chest=(-.22, 0, -.25), head=(.05, 0, .60), at=(-.20, .22, 1.62), way=d_(-85, -.08), gap=.30)
    loose = two(drop=.04, y=-.40, hips=(.14, 0, .20), spine=(.16, 0, .14), chest=(.14, 0, .20), head=(-.30, 0, -.20), at=(-.16, -.98, 1.66), way=d_(62, -.02), gap=.22, off=.25, free=(.30, -.90, 1.50))
    after_ = st(drop=.16, y=-.50, hips=(.42, 0, .42), spine=(.30, 0, .20), chest=(.22, 0, .25), head=(-.62, 0, -.45), at=(.10, -1.02, .92), way=(.05, -.45, .90), free=(.74, .10, .92), claw_R=R(0, OPEN, 0))
    wait = st(drop=.10, y=-.06, hips=(-.02, 0, .50), spine=(-.04, 0, .16), chest=(-.05, 0, .22), head=(-.16, .06, -.80), at=(-.24, -.74, 1.42), way=(-.05, -.20, .98), claw_R=R(0, OPEN, 0), free=(.40, .12, .96))
    call = merge(wait, {'hips': Lo(0, .03, .01), 'head': R(-.06, .10, 0), '@at': Lo(-.02, .05, .08), 'claw_R': R(0, -.55, 0)})
    pull = st(drop=.13, y=.10, hips=(-.12, 0, -.20), spine=(-.12, 0, -.15), chest=(-.14, 0, -.25), head=(-.05, 0, .42), at=(-.48, -.30, 1.66), way=(-.06, .10, .99), free=(.62, -.30, 1.10))
    drive(u, n, [(0, st(), dict(fr=F(), fl=L())), (6, back, dict(fr=F(0, .10), fl=L(0, -.10, .20, -.5))), (7, merge(back, {'hips': Lo(0, .02, 0)}), dict(fr=F(0, .10), fl=L(0, -.18, .22, -.5), go='snap')), (k, loose, dict(fr=F(0, .04, .10, .8), fl=L(0, -.44))),
                 (k + 3, after_, dict(fr=F(.02, .12, .42, 1.1), fl=L(0, -.44, 0, 0, .1))), (k + 5, merge(after_, {'hips': Lo(0, .03, .02), '@at': Lo(-.06, 0, .08)}), dict(fr=F(.02, .10, .36, 1.0), fl=L(0, -.44, 0, 0, .1))), (k + 9, wait, dict(fr=F(-.02, .16, 0, 0, -.5), fl=L(0, -.16))), (k + 13, merge(wait, {'@at': Lo(0, -.03, .02)}), dict(fr=F(-.02, .16, 0, 0, -.5), fl=L(0, -.16))),
                 (k + 16, call, dict(fr=F(-.02, .16, 0, 0, -.5), fl=L(0, -.16), go='in')), (k + 19, pull, dict(fr=F(0, .22, 0), fl=L(0, -.04, .06, -.2))), (k + 22, merge(pull, {'hips': {'l': (0, .03, -.07), 'r': (.04, 0, 0)}, '@at': Lo(0, .02, -.14), 'head': R(.1)}), dict(fr=F(0, .20), fl=L())), (n, st(), dict(fr=F(), fl=L()))],
          [('spark', k, 1.0, 4), ('spark', k + 7, .8, 5), ('spark', k + 12, .95, 9), ('spark', k + 21, .8, 4)])

def act_die(u):
    # knocked clean off her feet, the hammer still on its way up: she lands flat on her back, boots in the air; then it comes down too, stands on its head in the ground beside her, and quivers
    n = 48; lay0 = dict(off=1.)
    hit = st(drop=-.10, y=.18, hips=(-.35, 0, .15), spine=(-.30, 0, .05), chest=(-.30, 0, .05), head=(-.55, 0, .2), at=(-.62, -.05, 1.80), way=d_(5, -.15), free=(.95, -.10, 1.50), claw_R=R(0, OPEN, 0))
    air = st(drop=-.12, y=.46, hips=(-1.05, 0, .12), spine=(-.10, 0, 0), chest=(-.10, 0, 0), head=(-.45, 0, .2), at=(-1.00, .30, 1.52), way=(0, -1, 0), free=(1.0, .35, 1.42), claw_R=R(0, OPEN, 0))
    flat = st(drop=.46, y=.44, hips=(-1.50, 0, .10), spine=(-.03, 0, 0), chest=(-.04, 0, 0), head=(-.05, 0, .30), at=(-.96, 1.02, .22), way=(0, -1, 0), free=(.94, 1.02, .18), claw_R=R(0, OPEN * .8, 0))
    jolt = merge(flat, {'hips': {'l': (0, 0, .07), 'r': (.06, 0, 0)}, 'spine': R(.12), 'chest': R(.10), 'head': R(.30), '@at': Lo(0, 0, .16), '@free': Lo(0, 0, .16)})
    legs = lambda a, b, z=0.: dict(fr=(-.05, 0, z, a, -.3), fl=(.05, 0, z, b, .3))
    drive(u, n, [(0, st(), dict(fr=F(), fl=L(), go='snap')), (3, hit, dict(fr=(-.05, -.10, .12, -.4, -.3), fl=(.05, -.22, .18, -.5, .2))), (8, air, dict(fr=(-.06, -.12, .62, -.8, -.3), fl=(.06, -.20, .80, -.9, .3))), (13, flat, dict(fr=(-.08, .10, .55, -.9, -.4), fl=(.08, .10, .72, -1.0, .4), go='out')), (17, merge(flat, {'hips': Lo(0, 0, .09), 'head': R(-.2)}), dict(fr=(-.08, .02, .30, -.4, -.4), fl=(.08, .02, .46, -.6, .4))),
                 (21, flat, legs(.1, .3)), (24, flat, {**legs(.1, .3), 'go': 'snap'}), (26, jolt, dict(fr=(-.08, .02, .16, -.2, -.4), fl=(.08, .02, .22, -.2, .4))), (31, merge(flat, {'head': R(0, 0, .25)}), legs(.2, .4)), (n, merge(flat, {'head': R(0, 0, .25)}), legs(.2, .4))],
          [('sparkH', 24, 1.6, 6), ('spark', 2, 1.0, 5)])
    e = lay((.04, -.06, -1), (1, 0, 0)).to_euler('XYZ')
    toss(u, n, [('hammer', 3, 24, (-1.02, .10, 1.50), tuple(e), .95, ((1, 0, 0), 1), .03)], 5)
