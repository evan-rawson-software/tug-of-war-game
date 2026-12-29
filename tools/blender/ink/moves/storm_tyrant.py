"""Storm Tyrant: a lord too great to touch the ground. The storm in his staff carries him a hand above it, hooves trailing; he comes on in long leaning surges, one beat of the wings to each, never looks where he is going, and hurls lightning like an order. When the storm lets go of him, he falls like anybody else."""
_h = os.path.dirname(__file__); [exec(open(os.path.join(_h, q)).read(), globals()) for q in ('_ik.py', '_undead.py', '_demon.py')]
class Robed(Body):
    def solve(self, u, P):
        k = P.pop('robe', {'l': (.62, 0, 0)})['l'][0] if 'robe' in P else .62; P = super().solve(u, P)
        for s in ('_R', '_L'): t = P['thigh' + s]['r']; q = P.get('skirt' + s, {}); a = q.get('r', (0, 0, 0)); P['skirt' + s] = {**q, 'r': (a[0] + k * t[0], a[1] + .5 * t[1], a[2])}
        return P
GR = tuple(H['staff'] - H['hand_R']); B = Robed({'R': GR, 'L': (0, -.03, -.09)}, elbows={'R': (-.85, .45, -.4), 'L': (.85, .45, -.4)})
SP = {**SPRINGS, 'tail': dict(w=.45, z=.5, g=.7, kv=(1.5, 0, 0)), 'tail2': dict(w=.42, z=.42, kv=(1, 0, 0)), 'tail3': dict(w=.38, z=.36)}
HANG = dict(fR=(0, .14, 0, .75), fL=(0, .02, .05, .60))          # how the hooves hang, from where he floats
def pose(up=.18, y=.02, x=0., lean=0., tw=0., roll=0., head=0., look=0., cock=0., jaw=0., R_=(-.60, -.34, 1.14), st=(.06, 0, 0), L_=(.50, -.38, 1.28), palm=.35, orb=1., crown=1., cz=0., wl=1., wr=1., fR=HANG['fR'], fL=HANG['fL'], w=(0, 0, 0, 0, 0), eR=(-.85, .45, -.4), eL=(.85, .45, -.4), **kw):
    """up: how high he floats (the hooves' marks are from there); st: the staff (lean, swing, roll); w: wings(open, up, mid, tip, midup)."""
    f = lambda q: (q[0], q[1], q[2] + up, *q[3:]); P = merge(HIDE, {'hips': {'l': (x, y, up), 'r': (.06 + .34 * lean, roll, .35 * tw)}, 'spine': R(.03 + .28 * lean, 0, .30 * tw), 'chest': R(.02 + .30 * lean, -.5 * roll, .35 * tw), 'head': R(-.12 - .78 * lean + head, cock, -.80 * tw + look), 'jaw': R(-jaw), 'hand_L': R(palm), 'hand_R': R(.08),
        'panel_F': R(-.06), 'panel_B': R(.05), 'wing_R': R(0, .08, -.5), 'wing_L': R(0, -.08, .5), 'wmid_R': R(0, -.1, -.45), 'wmid_L': R(0, .1, .45), 'wtip_R': R(0, -.15, -.3), 'wtip_L': R(0, .15, .3), 'tail': R(.08), 'tail2': R(.05), 'tail3': R(-.1),
        'mR': mark(*R_, wr), 'mL': mark(*L_, wl), 'eR': Lo(*eR), 'eL': Lo(*eL), 'aim:staff': Lo(*st), 'fR': foot(*f(fR)), 'fL': foot(*f(fL))}, wings(*w), kw)
    return P | {'orb': {'s': (orb,) * 3}, 'crown': {**P.get('crown', {}), 'l': (0, 0, cz), 's': (crown,) * 3}}
S0 = pose()
def flick(f, P, k=.12):
    """Lightning is never still: the orb and the crown jump."""
    j = math.sin(f * 2.4) * math.sin(f * 1.1 + 1); o = P['orb']['s'][0]; c = P['crown']['s'][0]; return P | {'orb': {'s': (o * (1 + k * j),) * 3}, 'crown': {**P['crown'], 's': (c * (1 - .5 * k * j),) * 2 + (c * (1 + k * j),)}}

def act_idle(u):
    # he hangs there, rising and sinking like something at anchor, the head high; then he lifts his free hand, and the storm in the staff swells up to it and the crown blazes; he looks along the enemy's line, and lets it sink with a flick of the fingers
    n = 96
    def at(f):
        t = TAU * f / n; b = math.sin(2 * t); c = math.cos(2 * t); up = smooth(40, 50, f) * (1 - smooth(68, 74, f)); lk = smooth(48, 53, f) - 2 * smooth(58, 64, f) + smooth(72, 80, f); fl = bump(f, 68, 78); j = math.sin(TAU * f / 6) * math.sin(TAU * f / 16)
        return pose(.20 + .075 * b + .10 * up, .02 + .03 * c, .06 * math.sin(t), lean=-.07 * b - .22 * up + .12 * fl, tw=.12 * math.sin(t) + .22 * up, roll=.05 * math.sin(t - .5), head=-.08 * up, look=.30 * math.sin(t - .8) * (1 - up) + .42 * lk, jaw=.25 * fl,
            R_=(-.60 - .02 * up, -.34 - .05 * up, 1.14 + .03 * b + .12 * up), st=(.06 + .05 * c + .10 * up, .3, 0), L_=(.50 - .30 * up + .22 * fl, -.38 - .12 * up, 1.28 + .05 * b + .42 * up - .10 * fl), palm=.35 - 1.1 * up + .8 * fl, orb=(1 + .10 * j) * (1 + .85 * up), crown=(1 - .08 * j) * (1 + .45 * up), cz=.03 * c + .08 * up,
            fR=(0, .14 - .05 * c, 0, .75 + .10 * b), fL=(0, .02 + .05 * c, .05, .60 - .10 * b), w=(.10 * b + .12 * up, .16 * b + .42 * up, .12 * b + .3 * up, .1 * b + .2 * up, .12 * up), tail=R(.06 * b, 0, .3 * math.sin(t)), tail2=R(0, 0, .36 * math.sin(t - .8)), tail3=R(0, 0, .4 * math.sin(t - 1.6)))
    bake(u, n, at, B, SP, True)

STRIDE = 2.083 * 26 / 24         # he doesn't walk: his feet say nothing of how far he goes
def act_walk(u):
    # a surge: the staff goes out before him, he lies down after it into the wind, the wings come down once, hard, and the robe streams; then he comes upright on the glide, until the next
    n = 26
    def at(f):
        p = f / n; t = TAU * p; s = cyc(p, (.0, .0), (.22, 1.), (.50, .45), (.78, -.55)); beat = cyc(p, (.02, 1.), (.20, -1.), (.42, -.35), (.75, .55)); rise = cyc(p, (.05, -.07), (.32, .13), (.60, .05), (.85, -.05)); b = math.sin(t)
        return pose(.24 + rise, .02 - .20 * s, .10 * math.sin(t + .6), lean=.62 + .55 * s, tw=-.22 * math.sin(t + .3), roll=.14 * math.sin(t + .9), head=.02, jaw=.1 * max(0, s), R_=(-.44, -.62 - .10 * s, 1.26 + rise + .02 * s), st=(.52 + .42 * s, .12 * b, 0), L_=(.66, .06 + .16 * s, 1.18 + rise + .06 * b), palm=-.3, eL=(.7, .8, .2),
            orb=1.12 + .16 * s + .07 * math.sin(4 * t), crown=1.05 + .08 * math.sin(5 * t), cz=.03 * b, fR=(0, .44 + .16 * s, .10 + .05 * s, 1.15), fL=(0, .28 + .20 * s - .08 * b, .10 + .08 * s, 1.0), w=(.05 + .30 * beat, .22 + .55 * beat, .18 + .25 * beat, .12 + .12 * beat, .10 + .22 * beat),
            tail=R(.22 + .16 * s, 0, .22 * b), tail2=R(.12, 0, .28 * math.sin(t - .9)), tail3=R(.05, 0, .32 * math.sin(t - 1.8)), panel_F=R(.10 + .10 * s), panel_B=R(.18 + .12 * s), ribbon=R(.1, 0, .3 * b))
    bake(u, n, at, B, SP, True)

HIT = HIT2 = 14
def act_attack(u):
    # the sentence: the wings take him up with the staff thrown back over his crown and the storm swelling in it; he leans right down out of the air behind it, and the bolt goes where it points; the kick sets him upright again
    coil = pose(.06, .10, lean=.42, tw=-.40, R_=(-.52, -.12, .98), st=(-.20, 0, 0), L_=(.22, -.50, 1.20), palm=.6, orb=.7, crown=.85, w=(-.10, -.25, -.05, -.1))
    high = pose(.56, .22, lean=-.85, tw=-.55, head=-.05, jaw=.35, R_=(-.46, .02, 2.18), st=(-.72, -.10, 0), L_=(.50, -.72, 1.95), palm=-.5, orb=2.0, crown=1.45, cz=.08, w=(.30, .80, .40, .35, .25), eR=(-1, .1, .2), fR=(0, .26, -.04, 1.0), fL=(0, .02, .16, .6), tail=R(-.3, 0, -.2))
    cast_ = pose(.16, -.34, lean=1.05, tw=.55, jaw=.75, R_=(-.12, -.98, 1.34), st=(1.50, 0, 0), L_=(.78, .22, 1.62), palm=-.4, orb=2.5, crown=1.6, cz=.05, w=(-.05, -.55, -.05, -.25, -.2), fR=(0, .52, .22, 1.3), fL=(0, .30, .10, 1.0), eL=(.6, .8, .3), tail=R(.45, 0, .2), panel_B=R(.35))
    kick = pose(.30, .08, lean=.05, tw=.30, head=-.05, jaw=.4, R_=(-.26, -.70, 1.62), st=(.78, .05, 0), L_=(.74, -.05, 1.56), palm=-.2, orb=.75, crown=1.2, w=(.15, .35, .2, .2), fR=(0, .10, .08, .3), fL=(0, -.14, .14, .2), tail=R(-.2, 0, .2))
    rest = pose(.24, .06, lean=-.12, tw=.12, R_=(-.48, -.50, 1.36), st=(.34, 0, 0), L_=(.60, -.28, 1.38), orb=.85, w=(.08, .15, .1))
    bake(u, 36, [(0, S0), (4, coil), (10, high), (11.5, merge(high, {'hips': Lo(0, .02, .02), 'aim:staff': Lo(-.06, 0, 0)}), 'snap'), (14, cast_, 'out'), (16, merge(cast_, {'hips': Lo(0, -.03, -.03)}) | {'orb': Sc(1.5)}), (20, kick), (27, rest), (36, S0)], B, SP, after=flick)

def act_attack2(u):
    # the wheel: he spins once about himself in the air, robe and wings flung out, the staff at arm's length drawing a ring of light; and stops dead, the claw of it in their faces
    def turned_(P, a):        # the whole of him, marks and all, turned about the upright through his middle
        M = Matrix.Rotation(a, 3, 'Z'); Q = dict(P)
        for m in ('mR', 'mL', 'eR', 'eL'): Q[m] = {**P[m], 'l': tuple(M @ V(P[m]['l']))}
        l = P['aim:staff']['l']; Q['aim:staff'] = Lo(l[0], l[1] + a, l[2]); h = P['hips']; Q['hips'] = {'l': tuple(M @ V(h['l'])), 'r': tuple((M @ Euler(h['r'], 'XYZ').to_matrix()).to_euler('XYZ'))}
        for k in ('fR', 'fL'): d = V(P[k]['l']); r0 = V(H['foot_' + k[1]]); at = M @ (r0 + d); Q[k] = {'l': tuple(at - r0), 'r': (P[k]['r'][0], 0, P[k]['r'][2] + a)}
        return Q
    coil = pose(.10, .06, lean=.20, tw=-.70, R_=(-.66, .02, 1.12), st=(.55, -1.5, 0), L_=(.10, -.56, 1.30), palm=.5, orb=.8, w=(-.05, -.2, 0, -.1))
    out = pose(.42, .0, lean=.05, tw=-.15, roll=-.08, jaw=.3, R_=(-.98, -.20, 1.52), st=(1.42, -1.45, 0), L_=(.96, .02, 1.66), palm=-.5, orb=1.7, crown=1.35, w=(.40, .45, .45, .4, .1), eR=(-.4, .9, 0), eL=(.4, .9, 0), fR=(-.05, .24, .10, 1.1), fL=(.05, .16, .16, 1.0), panel_F=R(-.35), panel_B=R(.35))
    stop = pose(.22, -.30, lean=.55, tw=.85, jaw=.7, R_=(.06, -.98, 1.40), st=(1.50, .02, 0), L_=(.70, .42, 1.40), palm=-.6, orb=2.4, crown=1.55, w=(.25, -.15, .15, 0, 0), fR=(0, .34, .16, 1.0), fL=(0, -.02, .08, .5), eL=(.4, .9, .3), tail=R(.2, 0, .5))
    rest = pose(.28, .06, lean=-.15, tw=.35, R_=(-.34, -.66, 1.46), st=(.60, .1, 0), L_=(.64, -.10, 1.42), orb=.8, w=(.12, .22, .15, .1))
    at = flow([(0, S0), (5, coil), (9, out), (11.5, merge(out, {'hips': Lo(0, -.05, .02)})), (14, stop, 'out'), (17, merge(stop, {'hips': Lo(0, .04, .02)}) | {'orb': Sc(1.3)}), (20, merge(stop, {'hips': Lo(0, .12, .06), 'aim:staff': Lo(-.25, 0, 0)}) | {'orb': Sc(.8)}), (28, rest), (36, S0)])
    def after(f, P): a = line(f, (3, 0), (6, -.45), (14, TAU, 'lin')) if f < 14 else 0; return turned_(flick(f, P), a) if a else flick(f, P)
    bake(u, 36, at, B, {k: v for k, v in SP.items() if not k.startswith(('tail', 'wtip', 'wmid', 'panel', 'crown', 'ribbon'))} | {k: {**SP[k], 'kv': (0, 0, 0), 'g': 0. if k in ('crown', 'ribbon') else .25} for k in SP}, after=after)

ABILITY_HIT = 16
def act_ability(u):
    # Tempest: he folds up small round the staff, sinks till his hem lies on the ground, everything in him drawn in; and is hurled up into the sky at the end of it, wings from edge to edge, the crown a blaze; he hangs there while it breaks, shaking, and is set down
    small = pose(.0, .08, lean=.85, tw=.15, head=.35, R_=(-.26, -.46, .98), st=(.22, .2, 0), L_=(.02, -.50, 1.14), palm=.8, orb=.45, crown=.6, w=(-.12, -.30, -.10, -.1), fR=(0, .10, 0, .2), fL=(0, -.06, 0, 0))
    sky = pose(.92, .06, lean=-1.0, tw=-.25, head=-.20, jaw=.9, R_=(-.34, -.12, 2.86), st=(-.06, 0, 0), L_=(.92, -.16, 2.62), palm=-.7, orb=2.6, crown=2.0, cz=.16, w=(.42, .85, .60, .45, .30), eR=(-1, .1, 0), eL=(1, .2, 0), fR=(-.03, .12, -.10, 1.1), fL=(.03, -.04, .16, .7), tail=R(-.35), panel_F=R(.15))
    sink = pose(.12, .04, lean=.30, R_=(-.58, -.40, 1.06), st=(.16, 0, 0), L_=(.62, -.34, 1.14), orb=1.1, crown=1.1, w=(.25, -.10, .2, .1))
    def after(f, P):
        P = flick(f, P, .18)
        if 16 <= f <= 30: j = (1 if f % 2 else -1) * (1 - (f - 16) / 16); P = merge(P, {'hips': Lo(.025 * j, 0, .02 * j), 'chest': R(0, .04 * j, 0), 'head': R(0, -.06 * j, 0), 'mR': Lo(.02 * j, 0, .02 * j)})
        return P
    bake(u, 40, [(0, S0), (7, small), (11, merge(small, {'hips': Lo(0, 0, -.03)}), 'in'), (16, sky, 'out'), (19, merge(sky, {'hips': Lo(0, 0, .07), 'mR': Lo(0, 0, .07), 'mL': Lo(.04, 0, .02)}, wings(0, -.15))), (26, merge(sky, {'hips': Lo(0, 0, -.02), 'mR': Lo(0, 0, -.02)}, wings(-.05, -.30))), (33, sink), (40, S0)], B, SP, after=after)

def act_die(u):
    # the storm lets go of him: a flash, the crown bursts, he is flung up and over backwards with the staff torn out of his hand; and there is nothing under him. He lands on his back, on his own wings, spread out like a carpet; the staff comes down after him, and its light goes out
    n = 50; no = (0, 0, 0, 0, 0)
    hit = pose(.42, .24, lean=-1.35, tw=.35, head=-.35, jaw=.9, R_=(-.98, -.02, 2.02), st=(-.35, -.4, 0), L_=(.96, -.10, 2.05), palm=-.6, orb=2.2, crown=2.2, cz=.15, w=(.45, -.10, .35, .1, -.1), fR=(0, -.10, .10, -.1), fL=(0, -.26, .24, -.3), tail=R(.4))
    fly = pose(.36, .50, lean=-2.4, tw=.20, head=.20, jaw=.6, R_=(-1.0, .42, 1.85), st=(-.8, -.4, 0), L_=(.98, .34, 1.95), palm=-.4, orb=1.4, crown=.01, cz=.8, w=(.35, -.55, .2, -.2, -.3), fR=(0, -.40, .55, -.8), fL=(0, -.55, .75, -1.0), tail=R(.1), panel_F=R(-.4))
    flat = merge(pose(0, .40, jaw=.4, R_=(-1.02, 1.18, .12), L_=(.98, 1.32, .12), orb=.8, crown=.01, cz=.8, w=(.95, -.35, .50, .30, -.1), fR=(-.10, -.55, .02, -.9), fL=(.14, -.48, .02, -1.0)), {'hips': {'l': (0, .02, -.80), 'r': (-1.52, .03, .10)}, 'spine': R(-.02), 'chest': R(-.04), 'head': R(.06, .1, -.35), 'tail': R(-.95, 0, .3), 'tail2': R(.1, 0, .3), 'tail3': R(.3, 0, .3), 'panel_F': R(.10), 'panel_B': R(-.1)})
    bnc = merge(flat, {'hips': {'l': (0, .03, .13), 'r': (.12, 0, 0)}, 'head': R(.3), 'fR': foot(0, 0, .16), 'fL': foot(0, 0, .24)}, wings(.1, .25))
    def after(f, P):
        q = line(f, (3, 2.2, 'lin'), (12, 1.3), (26, 1.0), (34, .25)); k = (f - 14) / 20; P = P | {'orb': {'s': (q * (1 + .15 * math.sin(f * 2.4) * (f < 34)),) * 3}}
        if 0 <= k <= 1: e = max(.01, 1.6 * math.sin(PI * min(1, k + .12)) if k < .86 else .01); P['embers'] = {'l': (0, .5, mix(-.9, .7, k)), 's': (e,) * 3}
        return P
    bake(u, n, [(0, S0, 'snap'), (3, hit), (8, fly, 'in'), (15, flat), (18, bnc), (21, flat), (n, flat)], B, SP, after=after)
    toss(u, n, [('staff', 4, 25, (-.95, .55, .07), (PI / 2, 0, -.35), 1.15, ((1, 0, .25), 1), .12)])
