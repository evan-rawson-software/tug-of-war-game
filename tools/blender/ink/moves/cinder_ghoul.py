"""Cinder Ghoul: something that has been on fire so long it has gone mad with it. It scrabbles along on all fours, belly to the ground, claws and feet anyhow; springs, clings, bites; beats at the flames on its own back; and in the end they win."""
_h = os.path.dirname(__file__); GRIP = (0, 0, 0); [exec(open(os.path.join(_h, q)).read(), globals()) for q in ('_ik.py', '_undead.py', '_demon.py')]
B = Body({'R': (0, 0, -.05), 'L': (0, 0, -.05)}, elbows={'R': (-1, .35, .25), 'L': (1, .35, .25)})
def go(u, n, at, loop=False, after=None, bias=None):
    if isinstance(at, list): at = flow(at)
    hold(u, None); B.mem = {}; first = None
    for f in range(n if loop else n + 1): P = at(f); P = (after(f, P) or P) if after else P; P = B.solve(u, P); first = first or P; u.key(f, P)
    if loop: u.key(n, first)
    settle(u, CLOTH, n, **({'loop': True} if loop else {}), **({'bias': bias} if bias else {}))
def pose(drop=.26, y=.06, x=0., bow=0., tw=0., roll=0., head=0., look=0., cock=0., jaw=.2, R_=(-.40, -.50, .24), L_=(.40, -.44, .24), claw=(0, 0), wr=1., wl=1., fR=(0, .10, 0), fL=(0, -.12, 0), glow=1., fl=.01, hf=.01, **kw):
    """bow: how far it is bent to the ground (0: squatting on its knuckles, 1: flat out, -1: reared up); tw: turned to its left; claw: the hands bent back; glow, fl, hf: the ember in it, the tongues on its back, those on its head."""
    s = lambda k: {'s': (k,) * 3}
    return merge({'hips': {'l': (x, y, -drop), 'r': (.22 + .22 * bow, roll, .30 * tw)}, 'spine': R(.40 + .30 * bow, 0, .35 * tw), 'chest': R(.34 + .30 * bow, -.5 * roll, .35 * tw), 'head': R(-.90 - .62 * bow + head, cock, -.75 * tw + look), 'jaw': R(jaw), 'hand_R': R(.3 + claw[0], 0, .1), 'hand_L': R(.3 + claw[1], 0, -.1),
        'rag': R(.05), 'hairs': R(.3), 'flap': R(-.1), 'embers': s(glow), 'flare': s(fl), 'hflare': s(hf), 'mR': mark(*R_, wr), 'mL': mark(*L_, wl), 'fR': foot(*fR), 'fL': foot(*fL)}, kw)
S0 = pose()

def act_idle(u):
    # panting like a dog on its knuckles, the head never still; then the fire bites: it jerks upright, beats at its own back with one claw, three times, shakes itself, and sinks down again
    n = 72
    def at(f):
        t = TAU * f / n; b = math.sin(6 * t); up = smooth(33, 37, f) * (1 - smooth(54, 60, f)); q = (f - 37) / 5; slap = (.5 - .5 * math.cos(TAU * q)) if 0 <= q < 3 else 0; sh = math.sin(TAU * f / 3.) * bump(f, 52, 63); g = up * (.35 + .65 * abs(math.sin(f * 1.3)))
        jk = lambda a: smooth(a, a + 2, f); look = .75 * (jk(4) - jk(13)) - .8 * (jk(18) - jk(28))
        return pose(.26 + .035 * b * (1 - up) - .15 * up, .06 + .04 * up, .04 * math.sin(t), bow=.08 * b * (1 - up) - .62 * up, tw=.30 * look * (1 - up) + .38 * up + .10 * sh, roll=.12 * sh, head=.05 * b - .15 * up, look=look - .55 * up, cock=.4 * (jk(20) - jk(28)) + .35 * sh, jaw=.20 + .16 * b + .35 * up,
            R_=(-.40 + .12 * up + .10 * slap * up, -.50 + .62 * up - .22 * slap * up, .24 + 1.22 * up + .42 * slap * up), L_=(.40 + .08 * up, -.44 - .12 * up, .24 + .45 * up), claw=(1.1 * up, .4 * up), glow=1 + .10 * b + .15 * g, fl=.01 + .62 * g * (1 - .4 * slap), hf=.01 + .3 * g)
    go(u, n, at, True)

def act_walk(u):
    # the scrabble: hands and feet snatch at the ground crosswise, far too fast, the hump stays low and squirms from side to side, the head swings and snaps
    n = 14; S_ = 2.083 * n / 24
    def at(f):
        p = (f / n + .07) % 1; t = TAU * p; c = math.cos(t); s = math.sin(t); hop = cyc(2 * p, (0, -.02), (.2, -.07), (.65, .07))
        P = pose(.30 - hop, .12, .05 * s, bow=.92 + .10 * math.sin(2 * t), tw=-.42 * math.cos(t - .5), roll=.16 * math.sin(t - .4), head=.12 * math.sin(2 * t + 1), look=.40 * math.sin(t + .8), jaw=.30 + .25 * math.sin(2 * t), glow=1.08, fl=.22 + .10 * math.sin(2 * t), hf=.18, flap=R(.3))
        for k, ph, x in (('mR', p + .5, -.44), ('mL', p, .44)): y, z, a = step(ph + .06, S_, .40, .26, .5, .2, tuck=.06); P[k] = mark(x, -.62 + y, .10 + z); P['hand' + ('_R' if k == 'mR' else '_L')] = R(.35 - .9 * a - 1.0 * max(0, z), 0, 0)
        for k, ph, x in (('fR', p, -.07), ('fL', p + .5, .07)): y, z, a = step(ph, S_, .40, .20, .8, .1, tuck=.10, ahead=.02); P[k] = foot(x, y, z, a)
        return P
    go(u, n, at, True, bias=(0, .7, .2))

HIT = HIT2 = 9
def act_attack(u):
    # the spring: flat to the ground, then both claws are over its head and it is in the air, all mouth; it lands on them with everything, and rakes back through
    low = pose(.42, .20, bow=.55, head=.1, jaw=.1, R_=(-.42, -.42, .12), L_=(.42, -.38, .12), fR=(0, .16, 0, .3), fL=(0, .02, 0, .2))
    air = pose(-.20, -.08, bow=-1.15, head=-.25, jaw=.85, R_=(-.42, -.02, 2.38), L_=(.42, -.06, 2.42), claw=(-.7, -.7), fR=(0, .20, .30, .8), fL=(0, .02, .38, .6), glow=1.2, fl=.7, hf=.5)
    hit = pose(.34, -.44, bow=.55, head=-.05, jaw=.9, R_=(-.20, -1.32, .85), L_=(.22, -1.30, .80), claw=(.3, .3), fR=(-.03, .02, 0, .3), fL=(.03, -.56, 0), glow=1.35, fl=1.0, hf=.7)
    rake = pose(.40, -.42, bow=.80, head=.15, jaw=.15, R_=(-.48, -.52, .22), L_=(.50, -.42, .20), claw=(1.0, 1.0), fR=(-.03, .02, 0, .35), fL=(.03, -.56, 0), glow=1.1, fl=.35, hf=.2)
    go(u, 23, [(0, S0), (3, low), (4, low, 'in'), (7, air, 'in'), (9, hit, 'out'), (11.5, rake), (14, merge(rake, {'head': R(0, .25, .3)})), (19, pose(.18, -.12, bow=.1, R_=(-.40, -.55, .40), L_=(.40, -.50, .34), fR=(0, .08, .08, .2), fL=(0, -.32, 0))), (23, S0)])

def act_attack2(u):
    # the clinch: it rears up with its arms thrown right open like a door, falls on its victim, snaps them shut behind its back, bites, and worries it like a rat
    open_ = pose(-.02, .16, bow=-.95, head=-.35, jaw=1.0, R_=(-1.12, .08, 1.55), L_=(1.12, .04, 1.60), claw=(-.5, -.5), fR=(0, .14, 0), fL=(0, -.02, .16, -.3), glow=1.25, fl=.55, hf=.3)
    shut = pose(.22, -.52, bow=.25, tw=.12, head=.25, jaw=.95, R_=(-.06, -1.18, 1.02), L_=(.10, -1.10, 1.16), claw=(.8, .8), fR=(-.03, .10, .05, .5), fL=(.03, -.58, 0), glow=1.35, fl=.9, hf=.6)
    bite = merge(shut, {'hips': Lo(0, -.05, -.05), 'head': R(.30), 'jaw': R(-.85)}); w = lambda k: merge(bite, {'chest': R(0, .08 * k, .28 * k), 'head': R(-.1, .45 * k, .22 * k), 'hips': {'l': (.05 * k, .02, 0)}})
    go(u, 23, [(0, S0), (3, pose(.36, .14, bow=.35, tw=-.2, R_=(-.60, -.25, .35), L_=(.60, -.25, .35))), (6, open_), (7, merge(open_, {'hips': Lo(0, .02, .02)}), 'snap'), (9, shut, 'snap'), (10, bite), (12, w(1)), (14, w(-1)), (16, w(.6)), (19.5, pose(.20, -.16, bow=.05, R_=(-.48, -.60, .50), L_=(.45, -.55, .50), fR=(0, .10, 0), fL=(0, -.34, .10, .2))), (23, S0)])

ABILITY_HIT = 12
def act_ability(u):
    # Cinderburst: it knots itself up round the fire, shuddering; and is blown open, off its feet, arms and jaw as wide as they go, fire out of every crack; it hangs in the blaze, twitching, and drops back on its knuckles, smoking
    knot = pose(.44, .10, bow=.75, head=.75, jaw=.0, R_=(.10, -.36, .52), L_=(-.10, -.34, .60), claw=(.9, .9), glow=.7)
    burst = pose(-.24, .06, bow=-1.45, head=-.55, jaw=1.05, R_=(-1.12, .30, 1.90), L_=(1.12, .28, 1.95), claw=(-.7, -.7), fR=(-.12, .10, .26, .5), fL=(.12, -.06, .30, .4), glow=1.5, fl=1.6, hf=1.6, hairs=R(.6))
    stand = pose(.04, .10, bow=-1.25, head=-.45, jaw=.9, R_=(-1.10, .22, 1.62), L_=(1.10, .20, 1.66), claw=(-.5, -.5), fR=(-.10, .12, 0), fL=(.10, -.06, 0), glow=1.35, fl=1.25, hf=1.2)
    spent = pose(.34, -.02, bow=.40, head=.35, jaw=.45, R_=(-.46, -.56, .18), L_=(.46, -.52, .18), glow=.8, fl=.12, hf=.05)
    def tw(f, P):
        if f <= 10: a = .035 * smooth(2, 9, f) * (1 if f % 2 else -1); return merge(P, {'hips': Lo(a, 0, 0), 'chest': R(0, 2 * a, 0), 'embers': {'s': (1 + 4 * abs(a),) * 3}})
        if 13 < f < 27: s = (1 if f // 2 % 2 else -1) * (1 - (f - 13) / 14); return merge(P, {'chest': R(0, .10 * s, .08 * s), 'head': R(0, -.15 * s, .15 * s), 'flare': {'s': (1 + .12 * s, 1 + .1 * s, 1 - .12 * s)}, 'mR': Lo(0, 0, .05 * s), 'mL': Lo(0, 0, -.05 * s)})
    go(u, 36, [(0, S0), (5, knot), (10, merge(knot, {'hips': Lo(0, 0, -.03)}), 'snap'), (12, burst, 'out'), (15, stand), (23, stand), (28, spent), (31, merge(spent, {'hips': Lo(0, 0, .05)})), (36, S0)], after=tw)

def act_die(u):
    # the fire gets out: it is thrown up arching, screaming, wide open; and comes apart in the air. Skull and arms go their own ways, burning; the rest drops on its face under the mantle and goes dark
    n = 46
    up = pose(-.42, .08, bow=-1.5, head=-.5, jaw=1.1, R_=(-1.0, .20, 2.05), L_=(1.02, .15, 2.10), claw=(-.7, -.7), fR=(-.16, .12, .50, .7), fL=(.16, .0, .60, .5), glow=1.7, fl=1.9, hf=1.7)
    top = pose(-.50, .04, bow=-.9, head=-.2, jaw=.9, R_=(-1.0, .10, 2.0), L_=(1.02, .05, 2.05), fR=(-.14, .30, .55, 1.0), fL=(.14, .20, .60, 1.0), glow=1.3, fl=1.3, hf=1.2)
    flat = merge(pose(.74, .06, bow=.15, tw=.15, wr=0, wl=0, fR=(-.14, .74, .05, 1.35), fL=(.16, .62, .06, 1.35), glow=.75, fl=.01, hf=.01), {'hips': R(1.10, .05, .1), 'spine': R(-.25), 'chest': R(-.25)}); bnc = merge(flat, {'hips': {'l': (0, .02, .09), 'r': (-.12, 0, 0)}})
    def dark(f, P):
        k = line(f, (4, 1.9, 'lin'), (12, 1.1), (18, .01)); g = line(f, (17, .85), (24, 1.05), (36, .01)); w = 1 - smooth(9, 13, f); P = dict(P)
        if f >= 4: P['flare'] = {'s': (k, k, k)}; P['hflare'] = {'s': (max(.01, line(f, (4, 1.6), (20, .7), (32, .01))),) * 3}
        if f >= 17: P['embers'] = {'s': (g,) * 3}
        if f >= 6:
            for m in ('mR', 'mL'): P[m] = {'l': P[m]['l'] if f < 9 else (up[m]['l'][0], .1, max(.3, 2.05 - .14 * (f - 8))), 'r': (w, 0, 0)}
        return P
    go(u, n, [(0, S0, 'snap'), (3, up), (6, top), (8, top, 'in'), (15, flat), (18, bnc), (21, flat), (n, flat)], after=dark)
    import bpy
    pb = u.ao.pose.bones['rag']
    for f in range(9, n + 1): bpy.context.scene.frame_set(f); e = pb.rotation_euler.copy(); k = smooth(9, 19, f); pb.rotation_euler = (mix(e.x, -.30, k), mix(e.y, 0, k), mix(e.z, 0, k)); pb.keyframe_insert('rotation_euler', frame=f)
    toss(u, n, [('head', 5, 21, (-.35, -1.45, .16), (.7, .5, .9), 1.0, ((1, .2, 0), 1.5), .20), ('arm_R', 6, 18, (-1.05, .30, .08), (1.45, .4, -1.0), .75, ((1, 0, .3), 1), .14), ('arm_L', 6, 20, (.95, -.65, .08), (1.5, -.6, .7), .95, ((-1, .2, .3), 1), .14)])
