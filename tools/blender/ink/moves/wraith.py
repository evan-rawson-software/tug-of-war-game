"""Wraith: drowned cloth on a current. It has no weight and no hurry: hauls itself through the air hand over hand, hangs, tilts its head at you, and is suddenly all claws, streaming out behind them."""
import os
for _q in ('_undead.py', '_fly.py'): exec(open(os.path.join(os.path.dirname(__file__), _q)).read(), globals())
HIT2 = 10; CLOTHS = ('rF1', 'rF2', 'rR1', 'rR2', 'rL1', 'rL2', 't1', 't2', 't3', 'cape', 'cape2', 'skull')

def arm1(sd, lift=0., fwd=0., twist=0., elift=0., efwd=0., curl=0., slv=0., chn=0.):
    """One arm: lift raises it to the side, fwd swings it ahead, efwd bends the elbow ahead, curl closes the claw (below 0 it spreads)."""
    k = 1 if sd == '_R' else -1; return {'arm' + sd: R(twist, lift * k, fwd * k), 'fore' + sd: R(0, elift * k, efwd * k), 'hand' + sd: R(curl), 'slv' + sd: R(slv), 'chn' + sd: R(chn)}
def ghost(x=0., y=0., z=0., pitch=0., roll=0., yaw=0., rt=(), lt=None, head=(0, 0, 0), jaw=.08, skirt=(.05, 0, 0), soul=1., hood=.1, trail=0., side=0., **kw):
    """The whole of it but the cloth. rt, lt: arm1()'s numbers (lt left out: like rt). trail: the rags blown back; side: they fan out."""
    return merge({'body': {'l': (x, y, z), 'r': (pitch, roll, yaw)}, 'head': R(*head), 'jaw': R(jaw), 'skirt': R(*skirt), 'soul': Sc(soul), 'hoodtip': R(hood), 'nchn': R(-pitch * .6),
        '_T': R(trail), '_F': R(trail), '_C': R(trail), '_R': R(trail, side), '_L': R(trail, side)}, arm1('_R', *rt), arm1('_L', *(rt if lt is None else lt)), kw)
def flow(u, n, keys, after=None, drag=-.22):
    """A one-off clip: the poses eased by curve(), the rags on the old script's springs (they stream back when it shoots ahead)."""
    at = curve(n, keys); run(u, n, [(f, at[f], 'lin') for f in range(n + 1)], extra=after, drag=drag)
def rags(t, k, back, amp, lag=.95):
    """The rags in a loop: one wave that runs from the shoulders to the tail's end. t: the loop's phase, k: waves a loop, back: how far they stream."""
    o = {}
    for nm, (segs, _) in CHAINS.items():
        p0 = {'F': .3, 'R': .8, 'L': 1.3, 'T': 1.6, 'C': .9}[nm]; prev = 0.; ps = 0.
        for i, b in enumerate(segs):
            w = REST[nm] + back * {'F': .65, 'R': .8, 'L': .8, 'T': 1., 'C': .85}[nm] * (1 + .1 * i) + amp * (.16 + .13 * i) * math.sin(k * t - p0 - lag * (i + 1)); s = amp * (.12 + .10 * i) * math.sin(t - p0 - lag * i)
            o[b] = R(w - prev, s - ps, .5 * (s - ps)); prev, ps = w, s
    return o

def idle_at(f, n=64):
    # hangs on a current: sinks and is lifted, one claw floating up as the other sinks; halfway round its head falls on one side and the mouth opens
    t = TAU * f / n; odd = bump(f, 26, 50); z = .13 * math.sin(t - .4) + .04 * math.sin(2 * t); a = math.sin(t); b = math.sin(t - .9)
    P = ghost(.07 * math.sin(t + .8), .08 * math.sin(2 * t), z, .10 + .10 * math.sin(t + .9) - .14 * odd, .09 * math.sin(t + .4), .14 * a,
        (-.15 + .42 * a, .95 + .1 * b, .1, .25 * b, .45 + .2 * b, .35 - .75 * max(0, a)), (-.15 - .42 * a, .95 - .1 * b, .1, -.25 * b, .45 - .2 * b, .35 - .75 * max(0, -a)),
        head=(-.10 + .06 * b + .10 * odd, .62 * odd, -.12 * a + .25 * odd), jaw=.08 + .55 * odd, skirt=(.05 + .12 * math.sin(t - .3), .08 * math.sin(t - .5), 0), soul=1 + .18 * math.sin(2 * t) + .55 * odd, hood=.1 + .14 * math.sin(t - 1.4))
    P = merge(P, {'torso': Sc(1 + .03 * math.sin(2 * t), 1 + .05 * math.sin(2 * t), 1), 'slv_R': R(.22 * math.sin(t - 1.7)), 'slv_L': R(-.22 * math.sin(t - 1.7)), 'chn_R': R(.25 * math.sin(t - 2)), 'chn_L': R(-.25 * math.sin(t - 2))}, rags(t, 2, .12, 1.0))
    P = {b_: v for b_, v in P.items() if b_[0] != '_'}; P['skull'] = P['head']; return P
def act_idle(u): loop(u, 64, idle_at)

def act_walk(u):
    # hand over hand: one claw reaches far out, takes hold of nothing, and the whole length of it is pulled past; it rises on each pull, sinks as it reaches
    n = 32
    def reach(ph): return dict(lift=cyc(ph, (.0, .85), (.2, .45), (.45, -.55), (.62, -.10), (.82, .85)), fwd=cyc(ph, (.0, 1.55), (.12, 1.5), (.45, -.35), (.62, -.45), (.82, .75)), twist=.15, elift=cyc(ph, (.0, .1), (.45, -.2), (.7, .3)), efwd=cyc(ph, (.0, -.05), (.25, .75), (.45, .3), (.7, .55), (.88, .4)),
        curl=cyc(ph, (.0, -.55), (.12, .5), (.4, .9), (.7, .4), (.88, -.6)), slv=cyc(ph, (.0, .1), (.3, -.35), (.5, .55), (.8, .5)), chn=cyc(ph, (.0, 0), (.3, -.4), (.55, .8), (.8, .4)))
    def at(f):
        ph = f / n; t = TAU * ph; q = 2 * ph; a = math.sin(t - .25); z = .17 * cyc(q, (.0, -.55), (.22, .1), (.46, 1.), (.75, -.1)); y = .20 * cyc(q, (.0, .7), (.3, -.7), (.48, -1.), (.8, .5)); p = .46 + .20 * cyc(q, (.0, .9), (.4, -1.), (.75, .3))
        P = ghost(.12 * a, y, z, p, -.24 * math.cos(t - .5), .26 * math.cos(t - .1), tuple(reach(ph).values()), tuple(reach(ph + .5).values()), head=(-.55 * p - .05, .12 * math.cos(t - .5), -.2 * math.cos(t - .1)), jaw=.1 + .22 * max(0, math.sin(2 * t)),
            skirt=(.10 + .16 * math.sin(2 * t - .6), .10 * math.sin(t - .6), 0), soul=1 + .25 * math.sin(2 * t), hood=.25 + .16 * math.sin(2 * t - 1.6))
        P = merge(P, rags(t, 2, .34, 1.15)); P = {b: v for b, v in P.items() if b[0] != '_'}; P['skull'] = P['head']; return P
    loop(u, n, at)

STAND = {k: v for k, v in idle_at(0).items() if k not in CLOTHS}

def act_attack(u):      # (its shot leaves from where it hangs, so it lunges out of its own back swing, not far past its place)
    # drawn thin and tall, claws hooked high behind the hood; then it pours forward, flat behind them, mouth wide, and is sucked back in an arc
    wind = ghost(0, .60, .34, -.62, .05, .1, (1.45, -.35, -.3, .35, .2, -1.0), head=(-.25, 0, 0), jaw=.5, skirt=(-.25, 0, 0), soul=1.3, side=.2)
    rake = ghost(0, -.38, -.02, .92, 0, 0, (1.2, 1.5, .1, .1, -.1, -.35), head=(-.75, 0, 0), jaw=.95, skirt=(.35, 0, 0), soul=1.9, hood=-.2, trail=.3)
    grab_ = ghost(0, -.52, -.20, 1.08, .06, -.06, (.45, 1.6, .3, -.1, .25, 1.2), head=(-.7, .1, 0), jaw=.5, skirt=(.4, 0, 0), soul=1.5, trail=.35)
    back = ghost(.06, -.22, .16, .20, -.22, -.18, (.25, .5, .1, .2, .5, .1), (-.2, 1.2, .1, 0, .4, .4), head=(-.1, .2, .1), jaw=.15)
    flow(u, 26, [(0, STAND), (6, wind), (7, wind, dict(go='snap')), (10, rake, dict(go='out')), (13, grab_), (19, back), (26, STAND)])

def act_attack2(u):
    # folds its claws over its chest, tips over and comes like an auger, once round itself, then throws them open
    fold_ = ghost(.05, .52, -.16, .25, .75, .2, (-.5, 1.35, .2, 0, 1.25, .9), head=(.1, 0, 0), jaw=.1, skirt=(-.1, 0, 0), soul=.8)
    bore = ghost(0, .08, .16, 1.10, -2.9, 0, (-.4, 1.5, .2, 0, 1.2, .8), head=(-.6, 0, 0), jaw=.3, skirt=(.2, 0, 0), soul=1.2, trail=.2)
    burst = ghost(0, -.40, .10, .72, -TAU, 0, (.85, .75, 0, .35, -.15, -.95), head=(-.8, 0, 0), jaw=1., skirt=(.3, 0, 0), soul=2., side=.5, trail=.2)
    over = ghost(0, -.42, -.02, .60, -TAU - .12, .1, (.55, .25, .1, .2, -.2, -.6), head=(-.6, 0, 0), jaw=.7, skirt=(.25, 0, 0), soul=1.6, side=.4)
    end = merge(STAND, {'body': {'r': (0, -TAU, 0)}})
    flow(u, 26, [(0, STAND), (5, fold_, dict(go='in')), (8, bore, dict(go='snap')), (10, burst, dict(go='out')), (13, over), (19, ghost(-.04, -.14, .14, .05, -TAU + .2, .15, (-.1, .9, .1, 0, .4, .1), (.3, .6, .1, .2, .4, -.2), head=(-.1, 0, 0), jaw=.2)), (26, end)])

def act_ability(u):
    # Soul harvest: swells up, arms thrown wide, skull back; tears the air in to its chest, folds up round the soul that flares there, and floats open again
    wide = ghost(0, .22, .46, -.55, 0, 0, (1.05, -.35, -.35, .1, -.1, -.9), head=(-.55, 0, 0), jaw=.85, skirt=(-.25, 0, 0), soul=1.5, hood=-.1, side=.55, trail=-.1); hold_ = merge(wide, {'body': {'l': (0, .04, .08), 'r': (-.08, 0, 0)}, '_R': R(0, .2), '_L': R(0, .2)}); hold_['soul'] = Sc(1.8)
    tear = ghost(0, -.20, .04, .85, 0, 0, (-.35, 1.62, .3, -.1, 1.05, 1.35), head=(.45, 0, 0), jaw=.25, skirt=(.55, 0, 0), soul=2.9, hood=.4, trail=-.2); ball = ghost(0, -.12, -.20, 1.0, 0, 0, (-.45, 1.6, .3, -.1, 1.2, 1.4), head=(.5, 0, 0), jaw=.1, skirt=(.6, 0, 0), soul=2.4, hood=.4, trail=-.25)
    def strain(f, P):
        k = smooth(6, 10, f) * (1 - smooth(14, 16, f)) * .07 * math.sin(f * 2.6)
        for s in ('arm_R', 'arm_L'): r = P[s]['r']; P[s] = dict(P[s], r=(r[0], r[1] + k, r[2]))
        return P
    flow(u, 34, [(0, STAND), (9, wide, dict(go='out')), (14, hold_), (15, hold_, dict(go='snap')), (18, tear, dict(go='out')), (22, ball), (28, ghost(0, .02, .16, -.08, 0, 0, (.15, .7, .1, .1, .3, -.2), head=(-.2, 0, 0), jaw=.3, soul=1.4)), (34, STAND)], strain)

def act_die(u):
    # the blow bends it double; it is spun up into the air like a rag in a chimney and there is less of it with every turn, until collar, ribs and skull drop out of nothing
    n = 46; W3 = TAU * 2
    hit = ghost(0, .50, .10, -.85, .15, .3, (.9, .9, -.2, .3, -.2, -.8), head=(.5, 0, 0), jaw=.9, skirt=(.7, 0, 0), soul=1.8); up1 = ghost(.04, .36, .34, -.35, .2, 2.2, (1.2, -.1, -.3, .1, -.1, -1.), head=(-.7, 0, 0), jaw=1., skirt=(-.1, 0, 0), soul=2., side=.7)
    up2 = ghost(0, .22, .62, -.15, -.1, 7., (1.5, -.1, -.3, .1, -.1, -1.), head=(-.7, 0, 0), jaw=1., skirt=(-.2, 0, 0), soul=2.2, side=.9); top = ghost(0, .16, .70, -.05, 0, W3 - .6, (1.6, 0, -.2, 0, 0, -.8), head=(-.4, 0, 0), jaw=.7, skirt=(0, 0, 0), soul=1.6, side=.9)
    G = -1.62; f0, f1 = 15, 25
    def gone(f, P):
        for b, a, c in (('skirt', 8, 16), ('cape', 7, 15), ('arm_R', 9, 17), ('arm_L', 10, 17), ('head', 8, 15), ('torso', 9, 17)): s = 1 - .99 * smooth(a, c, f); P[b] = {**P.get(b, {}), 's': (s,) * 3}
        k = smooth(9, 24, f); P['soul'] = {'l': (0, -.1 * k, 1.0 * k), 's': (2.2 * (1 - .995 * smooth(14, 25, f)),) * 3}
        P['nchn'] = R(.5 * math.sin(f * .8) * max(0, 1 - f / 34))
        if f >= f0:
            z = fell(f, f0, f1, .70, G, ((7, .24), (4, .07))); t = clamp((f - f0) / (f1 - f0)); e = ease_out((f - f1) / 9, 2.); P['body'] = {'l': (0, .16 + .06 * t, z), 'r': (-.05 + .5 * t + .12 * e, .5 * t - .35 * e, W3 - .6 + .9 * t + .25 * e)}
        P['jaw'] = R(line(f, (0, .2), (3, 1.), (14, .8), (30, .35)))
        return P
    flow(u, n, [(0, STAND, dict(go='snap')), (3, hit, dict(go='out')), (8, up1), (13, up2), (16, top), (n, top)], gone, drag=-.1)
    toss(u, n, [('skull', 14, 27, (.42, -.62, .09), (.25, .95, .55), .10, ((1, .2, 0), -1.), .26)], hop=7)
