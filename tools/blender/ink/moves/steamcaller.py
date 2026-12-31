"""Steamcaller: the shell is the boss and the priest carries it about. It scuttles along under a load that swings a beat behind, forever a step from being pulled over; it listens to the thing on its back as one
listens to a kettle; it blows until its eyes disappear; and in the end the shell simply sits down on it."""
_h = os.path.dirname(__file__); GRIP = (0, 0, 0); [exec(open(os.path.join(_h, q)).read(), globals()) for q in ('_ik.py', '_undead.py', '_demon.py')]
PH = V(H['pipe']); REST = {s: V(H['hand' + s]) - PH for s in ('_R', '_L')}         # both hands as they lie on the pipe
SP = {'shell': dict(w=.42, z=.30, g=.55, kv=(1.1, 0, .9)), 'tailA': dict(w=.5, z=.4, g=.8, kv=(4, 0, 0)), 'tailA2': dict(w=.42, z=.34, g=.9, kv=(3, 0, 0)), 'tailB': dict(w=.55, z=.4, g=.8, kv=(4, 0, 0)), 'tailB2': dict(w=.46, z=.34, g=.9, kv=(3, 0, 0)),
      'rF': dict(w=.6, z=.45, g=.7, kv=(3, 0, 0)), 'rB': dict(w=.6, z=.45, g=.7, kv=(3, 0, 0)), 'beard': dict(w=.6, z=.32, g=.9, kv=(2, 0, 0))}
OUT = {'_R': V((-.34, -.42, .62)), '_L': V((.36, -.42, .62))}

def pose(drop=.045, x=0., y=0., bow=0., tw=0., roll=0., head=0., look=0., cock=0., cheek=1., belly=1., sh=(0, 0, 0), up=(0, 0, 0), boil=1., jet=.01, steam=1., top=1., pipe=(0, 0, 0), off=(0, 0, 0), R_=None, L_=None, offR=0., offL=0., fR=(-.02, .03, 0), fL=(.02, -.04, 0), fol=0., lift=0., turn=(0, 0, 0), **kw):
    """bow: bent farther forward; tw: turned to its left; sh, up: the shell turned and shifted on its back; pipe, off: the pipe turned about the lips and shifted; offR, offL: that hand let go, to its mark R_, L_."""
    return merge({'hips': {'l': (x, y, -drop), 'r': (.25 * bow, .5 * roll, .4 * tw)}, 'chest': R(.75 * bow, .5 * roll, .6 * tw), 'head': R(-.80 * bow + head, cock, -.8 * tw + look), 'cheeks': Sc(cheek, cheek * .94, cheek), 'belly': Sc(belly), 'shell': {'r': tuple(sh), 'l': tuple(up)},
        'boil': Sc(1 + .22 * (boil - 1)), 'jet': Sc(jet), 'v1': Sc(steam), 'v2': Sc(steam), 'v3': Sc(steam), 'crown': Sc(top), 'pipe': {'r': tuple(pipe), 'l': tuple(off)}, 'fR': foot(*fR), 'fL': foot(*fL), 'mR': mark(*(R_ or OUT['_R']), offR), 'mL': mark(*(L_ or OUT['_L']), offL),
        'follow': Lo(fol), 'root': {'l': (0, 0, lift), 'r': tuple(turn)}}, kw)
S0 = pose()

LIPS = {'_R': V(H['boil']) - V(H['shell']) + V((-.27, .03, -.02)), '_L': V(H['boil']) - V(H['shell']) + V((.25, .03, -.02))}         # where it takes hold of the shell's own lips
def solved(u, P):
    """Feet planted; both hands on the pipe as they lie on it, turned as it turns; or on the shell's lips ('lip': Lo(right, left)), or on marks of their own (in the breast's space, as it is at rest)."""
    P = dict(P); f = [P.pop('f' + s) for s in 'RL']; m = {'_' + s: P.pop('m' + s) for s in 'RL'}; lip = P.pop('lip', Lo(0))['l']
    P = plant(u, P, *[(*q['l'], q['r'][0], q['r'][2]) for q in f]); M = frame_of(u, P, 'pipe'); Rp = M.to_3x3().normalized(); Mc = frame_of(u, P, 'chest'); Ms = frame_of(u, P, 'shell')
    for i, sd in enumerate(('_R', '_L')):
        w = clamp(m[sd]['r'][0]); k = clamp(lip[i]); s = 1 if sd == '_L' else -1; to = M.to_translation() + Rp @ REST[sd]; to = to.lerp(Ms @ LIPS[sd], k).lerp(Mc @ (V(m[sd]['l']) - V(H['chest'])), w)
        P = grab(u, P, sd, to, (0, 0, 0), tuple(Mc.to_3x3() @ V((.8 * s, .45, -.35)))); Fo = frame_of(u, P, 'fore' + sd).to_3x3().normalized(); q = (Fo.inverted() @ Rp).to_quaternion(); q = q.slerp(Quaternion(), max(w, k))
        if q.angle > 1.3: q = Quaternion(q.axis, 1.3)
        P['hand' + sd] = {'r': tuple(q.to_euler('XYZ'))}
    return P
STIFF = {**SP, 'shell': dict(w=.75, z=.5, g=.30, kv=(.5, 0, .3))}
def go(u, n, at, loop=False, after=None):
    if isinstance(at, list): at = flow(at)
    hold(u, None); got = {}
    for f in range(n if loop else n + 1): P = at(f); P = (after(f, P) or P) if after else P; got[f] = solved(u, P)
    if loop: got[n] = got[0]
    bake_action(u, lambda f: got[f], n, SP if loop else STIFF, loop=loop)

def act_idle(u):
    # from foot to foot under the load; it hitches the shell up with a jerk of its back; then it takes the pipe from its lips, lays its head to one side and listens, and the kettle answers: a puff from the chimney, and quick, back to the pipe
    n = 76
    def at(f):
        t = TAU * f / n; s = math.sin(t); b = math.sin(4 * t); hitch = bump(f, 14, 21); ready = bump(f, 9, 15); li = smooth(30, 37, f) * (1 - smooth(56, 60, f)); boo = bump(f, 55, 65); sim = math.sin(TAU * f / 3.) * (.35 + .65 * li)
        return pose(.055 + .012 * b + .070 * ready - .075 * hitch + .02 * li - .03 * boo, .055 * s, .0, bow=.10 * ready - .12 * hitch + .06 * li + .02 * b - .06 * boo, tw=.10 * s + .60 * li, roll=.12 * s + .10 * li, head=-.05 * b + .10 * li - .20 * boo, look=.10 * s + .75 * li, cock=.05 * s + .40 * li,
            cheek=1.06 + .06 * b - .12 * li, sh=(.012 * sim - .10 * ready + .20 * hitch - .10 * boo, -.05 * s, .02 * sim), up=(0, 0, .10 * hitch + .012 * abs(sim)), boil=1 + .05 * sim + .12 * boo, steam=1 + .18 * math.sin(3 * t) + .5 * boo, top=1 + .10 * math.sin(2 * t + 1) + .75 * boo,
            pipe=(.30 * li, 0, -.25 * li), off=(.03 * li, -.05 * li, -.07 * li), fR=(-.02, .03, .05 * max(0, s) ** 2), fL=(.02, -.04, .05 * max(0, -s) ** 2))
    go(u, n, at, True)

def act_walk(u):
    # the kettle carrier's scuttle: bent under it, four quick little steps a second on flat wet feet, and the shell swings from side to side a beat late and pulls the priest after it
    n = 12; S = 2.5 * n / 24
    def at(f):
        ph = f / n; t = TAU * ph; land = cyc(2 * ph, (0, .2), (.2, 1), (.55, .1), (.8, -.2)); up_ = cyc(2 * ph, (0, -.060), (.2, -.115), (.55, -.020), (.8, .005)); sw = math.sin(t - .5); lag = math.sin(t - 1.5)
        P = pose(-up_, .050 * sw, -.03, bow=.36 + .16 * land, tw=.24 * math.cos(t), roll=.13 * sw, head=.06 * land, look=.0, cock=-.08 * sw, cheek=1.02 + .10 * land, sh=(.16 - .46 * land, .24 * lag, .08 * lag), up=(.02 * lag, 0, .05 - .08 * land), boil=1 + .08 * land, steam=1 + .35 * max(0, -land + .5), top=1.05 + .3 * land, rF=R(-.42), rB=R(.22))
        P['fR'] = foot(-.015, *step(ph, S, .31, .105, .55, .2, tuck=.05)); P['fL'] = foot(.015, *step(ph + .5, S, .31, .105, .55, .2, tuck=.05)); return P
    go(u, n, at, True)

HIT = HIT2 = 10; ABILITY_HIT = 12
FEET = dict(fR=(-.02, .03, 0), fL=(.02, -.04, 0))
def shiver(a, b, k):          # the shell rattles on its back from frame a to b, more and more
    def on_(f, P):
        q = smooth(a, b, f) * (f < b + .5) * k * math.sin(TAU * f / 2.6); return merge(P, {'shell': {'r': (.5 * q, q, .4 * q), 'l': (0, 0, abs(q) * .12)}}) if q else P
    return on_
def act_attack(u):
    # one long breath that pulls the whole little body up and back and the shell with it; then all of it goes through the pipe: a lunge, cheeks like two moons, and the jet stands straight out of the shell's mouth
    n = 24
    breath = pose(-.015, 0, .11, bow=-.80, head=-.12, cheek=.92, belly=1.38, sh=(-.20, 0, 0), up=(0, .03, .02), boil=.80, steam=.35, top=.5, fR=(-.03, .10, 0), fL=(.03, -.09, .05, -.35))
    top = merge(breath, {'hips': Lo(0, .02, .01), 'chest': R(-.06)}); top['cheeks'] = Sc(1.15); top['belly'] = Sc(1.45); top['boil'] = Sc(.94)
    blow = pose(.10, 0, -.20, bow=.42, head=-.10, cheek=1.62, belly=1.05, sh=(.16, 0, 0), up=(0, -.07, .03), boil=1.25, jet=1.0, steam=1.6, top=1.7, fR=(-.03, .10, .035, .55), fL=(.03, -.32, 0))
    hold_ = merge(blow, {'hips': Lo(0, .03, -.015), 'chest': R(-.06), 'shell': R(-.10)}); hold_['cheeks'] = Sc(1.50); hold_['jet'] = Sc(.75, 1.25, .75)
    out = merge(blow, {'hips': Lo(0, .05, .0), 'chest': R(-.05), 'shell': R(-.16)}); out['cheeks'] = Sc(1.05); out['jet'] = Sc(.10, .9, .10); out['v1'] = out['v2'] = out['v3'] = Sc(1.2)
    slump = pose(.09, 0, -.08, bow=.25, head=.18, cheek=.90, belly=.92, sh=(.04, 0, 0), boil=.95, steam=.9, fR=(-.02, .06, 0, .05), fL=(.02, -.16, .02, .1))
    go(u, n, [(0, S0), (7, breath), (8.2, top, 'in'), (10, blow), (12, hold_), (15, out), (19, slump), (n, S0)])

def act_attack2(u):
    # no pipe this time: it takes the shell by its lips, leans back to back with it, heaves the tower up over its own bald head and slams the mouth down before its feet, and a gust rolls out of it
    n = 24; both = Lo(1, 1)
    take = pose(.10, 0, .04, bow=.15, head=.1, cheek=1.1, sh=(-.05, 0, 0), up=(0, 0, .02), lip=Lo(.9, .9))
    heave = pose(-.01, 0, .10, bow=-.95, head=.25, cheek=1.15, belly=1.1, sh=(-.38, .10, .10), up=(0, .02, .11), steam=1.5, top=1.6, boil=1.1, lip=both, fR=(-.04, .12, 0), fL=(.04, -.10, .09, -.3))
    slam = pose(.13, 0, -.22, bow=.74, head=.50, cheek=1.2, sh=(.74, 0, 0), up=(0, -.17, .30), boil=1.3, jet=.95, steam=.8, top=1.8, lip=both, fR=(-.05, .14, .05, .7), fL=(.05, -.36, 0))
    press = merge(slam, {'hips': Lo(0, -.015, -.025), 'shell': {'r': (.06, 0, 0), 'l': (0, 0, -.03)}}); press['jet'] = Sc(1.25, 1.1, 1.25)
    lift_ = merge(slam, {'hips': Lo(0, .03, .02), 'shell': {'r': (-.10, 0, 0), 'l': (0, 0, .0)}}); lift_['jet'] = Sc(.5, .12, .5)
    back = pose(.06, 0, -.10, bow=.10, head=.10, sh=(.30, 0, 0), up=(0, -.04, .14), steam=1.1, lip=Lo(.8, .8), fR=(-.03, .08, .02, .2), fL=(.03, -.18, .02, .1))
    go(u, n, [(0, S0), (3, take), (6.2, heave), (7.4, merge(heave, {'shell': R(-.06), 'chest': R(-.05)}), 'in'), (9.4, slam), (11.2, press), (14.5, lift_), (19, back), (n, S0)])

def act_ability(u):
    # all of it at once: it squats and hugs the pipe while the kettle rattles harder and harder; then every hole lets go, and the blast lifts the little priest off both feet and sets it down on its heels a step behind
    n = 28
    squat = pose(.15, 0, -.03, bow=.42, head=.22, cheek=1.25, belly=1.25, sh=(.05, 0, 0), up=(0, 0, -.02), boil=1.15, steam=1.3, top=.7, fR=(-.07, .05, 0, 0, -.25), fL=(.07, -.03, 0, 0, .25))
    burst_ = merge(squat, {'hips': Lo(0, 0, -.025)}); burst_['cheeks'] = Sc(1.55); burst_['boil'] = Sc(1.07); burst_['shell'] = {'r': (.05, 0, 0), 'l': (0, 0, .02), 's': (1.07, 1.07, 1.07)}; burst_['crown'] = Sc(.4)
    boom = pose(-.10, 0, .16, bow=-.55, head=-.35, cheek=1.70, belly=1.1, sh=(.92, 0, 0), up=(0, -.12, .14), boil=1.4, jet=1.45, steam=3.0, top=3.0, fR=(-.08, -.16, .20, -.55), fL=(.08, -.24, .16, -.55))
    fly = merge(boom, {'hips': Lo(0, .10, -.01), 'chest': R(-.05)}); fly['jet'] = Sc(1.55, 1.30, 1.55); fly['v1'] = fly['v2'] = fly['v3'] = Sc(2.6); fly['crown'] = Sc(2.7); fly['cheeks'] = Sc(1.5)
    heels = pose(.13, 0, .30, bow=.10, head=.10, cheek=1.0, sh=(-.16, 0, 0), jet=1, steam=1.5, top=1.6, fR=(-.06, .20, 0, -.10, -.2), fL=(.06, .10, 0, -.20, .2)); heels['jet'] = Sc(.35, 1.0, .35)
    puffed = pose(.12, 0, .20, bow=.35, head=.25, cheek=.85, belly=.9, sh=(.04, 0, 0), steam=.7, top=1.0, fR=(-.05, .14, 0, 0, -.1), fL=(.05, .05, 0, 0, .1))
    go(u, n, [(0, S0), (5, squat), (10, burst_, 'in'), (12, boom), (14.5, fly), (18, heels), (22, puffed), (n, S0)], after=shiver(3, 10, .13))

EDGE = [V((0, y, z)) - V(H['shell']) for y, z in ((.10, .70), (.34, .66), (.52, .78), (.62, 1.00), (.72, 1.30), (.80, 1.62), (.84, 1.84), (-.24, 1.0))]          # the shell seen from the side: what it rolls over on
def act_die(u):
    # struck, it stands a moment on its heels, arms going round like a mill; but the shell has already made up its mind, and sits down backward with the priest on top; it rocks, feet in the air, and the kettle gives one last puff
    n = 48
    hit = pose(.0, 0, .06, bow=-.65, head=-.55, cheek=1.35, sh=(-.15, 0, .1), steam=1.8, top=1.8, offR=1, offL=1, R_=(-.46, -.20, 1.02), L_=(.46, -.24, 1.04), fR=(-.03, .04, 0, -.2), fL=(.03, -.10, .08, -.5), pipe=(-.7, .1, 0))
    tee = pose(-.01, 0, .10, bow=-.70, head=.15, look=.3, cheek=.95, sh=(-.35, 0, 0), up=(0, .03, 0), offR=1, offL=1, R_=(-.50, -.30, .72), L_=(.44, -.06, 1.12), fR=(-.03, .04, 0, -.35), fL=(.03, -.14, .13, -.6), pipe=(-.9, .2, 0), turn=(-.12, 0, 0))
    over = pose(.02, 0, .06, bow=-.42, head=.45, cheek=1.1, sh=(-.10, 0, 0), offR=1, offL=1, R_=(-.42, -.45, 1.00), L_=(.46, -.42, 1.02), fR=(-.05, -.12, .02, -.4), fL=(.05, -.26, .08, -.5), fol=.8, pipe=(-.9, .2, 0), turn=(-.62, .05, 0))
    lies = dict(offR=1, offL=1, R_=(-.50, .02, .78), L_=(.50, .0, .86), fol=1., pipe=(-1.2, .5, .3))
    down = pose(.03, 0, .04, bow=-.20, head=-.35, look=.3, cheek=1.3, sh=(.05, 0, 0), fR=(-.06, -.20, .10, .3), fL=(.06, -.28, .20, .1), steam=1.7, top=2.0, turn=(-1.10, .10, .05), **lies)
    flat = pose(.03, 0, .04, bow=-.16, head=-.45, look=.75, cheek=.9, belly=.95, sh=(.05, 0, 0), fR=(-.08, -.10, .04, .7), fL=(.08, -.20, .10, .5), steam=.5, top=.5, turn=(-1.02, .20, .08), **lies)
    def after(f, P):
        rock = .16 * math.sin(TAU * (f - 19) / 12) * math.exp(-(f - 19) / 8) if f > 19 else 0; hop = .07 * bump(f, 19, 25); M = frame_of(u, {k: v for k, v in P.items() if k in ('root', 'hips', 'chest', 'shell')}, 'shell'); z = max(0., max(-(M @ q).z for q in EDGE))
        kick = bump(f, 27, 33) * math.sin(TAU * (f - 27) / 3.); last = bump(f, 35, 44); P = merge(P, {'root': {'l': (0, 0, z + hop), 'r': (.4 * rock, rock, 0)}, 'fL': Lo(0, .07 * kick, .03 * kick)}); P['crown'] = Sc(P['crown']['s'][0] + 1.9 * last); P['cheeks'] = Sc(P['cheeks']['s'][0] * (1 + .25 * last)); return P
    go(u, n, [(0, S0, 'snap'), (3, hit), (8, tee), (11, merge(tee, {'mR': Lo(.05, .20, .30), 'mL': Lo(.02, -.2, -.36), 'root': R(-.06), 'hips': Lo(0, .03, 0)}), 'in'), (15, over, 'snap'), (19, down), (26, flat), (n, flat)], after=after)
