"""Firebrand: a stoker who loves his fire more than his eyebrows. The drum on his back throws him about, the gun fights him like a fire hose, and he leans into both, grinning."""
exec(open(os.path.join(os.path.dirname(__file__), '_dwarf.py')).read(), globals())
WEAPON = 'gun'; SPAN = (.16, .46)
CLOTH = lambda w=1.: [hang('beard', (0, -.35, -1), .45, .30, .26, .15, .7), hang('tab_F', (0, -.28, -1), .45, .26, .24, .35, .7), hang('tab_B', (0, .25, -1), .45, .26, .24, .35, .7), hang('tank', (0, 0, 1), .9, .34, .20, 0., .75), hang('smoke', (0, 0, 1), 1.6, .4, .3, 0., .9), hang('pennant', (0, 1, -.45), .4, .2, .2, .2, .6)]
FR, FL = (-.03, .14, 0, 0, -.35), (.03, -.12, 0, 0, .1)
def st(**k):          # he stands half turned, his left shoulder ahead, both hands on the gun at his right hip
    d = dict(drop=.09, hips=(.02, 0, -.16), spine=(.10, 0, -.18), chest=(.08, 0, -.24), head=(-.10, 0, .48), at=(-.36, -.25, .66), way=(.16, -1, .08), gap=.36); d.update(k); fire = d.pop('fire', .01); burst = d.pop('burst', .01); pilot = d.pop('pilot', 1.); puff = d.pop('puff', 1.); swell = d.pop('swell', 1.)
    return pose(**d, fire=Sc(fire), burst=Sc(burst), pilot=Sc(pilot), smoke=Sc(mix(1, puff, .5), mix(1, puff, .5), puff), tank=Sc(swell))
def jet(f, on, off, k=1.):
    """The fire out of the gun on frame f: there at once, roaring, and gone in two frames."""
    if f < on or f > off + 2: return .01
    return k * (.92 + .14 * math.sin(f * 2.4)) * (1 if f <= off else .5 if f == off + 1 else .22)

def act_idle(u):
    # he rocks under the drum; then lifts the gun to his face to see whether it still burns, and it does: a tongue of fire makes him jump, and he shakes with laughter
    n = 72
    def at(f):
        t = TAU * f / n; b = math.sin(3 * t); s = math.sin(2 * t); look = smooth(20, 29, f) - smooth(37, 43, f); pop = bump(f, 35, 44); ha = bump(f, 42, 66) * math.sin(TAU * (f - 42) / 5)
        return plant(u, st(drop=.10 + .035 * b - .06 * pop, x=.07 * s, y=.03 * look + .10 * pop, hips=(.02 - .10 * pop, .09 * s, -.16), spine=(.10 + .05 * look - .14 * pop + .07 * ha, .05 * s, -.18 + .08 * s), chest=(.08 - .09 * b - .16 * pop + .10 * ha, 0, -.24), head=(-.10 + .12 * look - .50 * pop + .14 * ha - .20 * bump(f, 42, 66), 0, .48 - .1 * look + .35 * s * (1 - look)),
            at=(-.36 + .03 * s, -.25 - .02 * look, .66 + .05 * b + .16 * look + .06 * pop), way=(.16 + .10 * look, -1 + .35 * look, .08 + .10 * b + 1.1 * look + .3 * pop), fire=.01 if not 35 <= f <= 38 else (.16, .30, .24, .10)[f - 35], pilot=1 + .2 * math.sin(5 * t) - .5 * look * (f < 35), puff=1 + .25 * math.sin(4 * t) + 1.2 * pop), FR, FL)
    round_(u, n, at, CLOTH())

def act_walk(u):
    # a top-heavy scurry: quick short steps, never quite under the load; at every step the drum swings out to that side and slaps him down and on, the gun jabbing at the sky and the ground
    n = 14; S = 1.875 * n / 24
    def at(f):
        ph = f / n + .16; t = TAU * ph; up = cyc(2 * ph, (.0, -.03), (.22, -.15), (.55, .02), (.80, .08)); land = cyc(2 * ph, (.0, .0), (.22, 1), (.60, .0), (.8, -.35)); s = math.sin(t - .5); c = math.cos(t)
        P = st(drop=.10 - up, x=-.10 * s, hips=(.12 + .05 * land, -.20 * s, -.14 + .24 * c), spine=(.20 + .12 * land, .14 * s, -.15 - .16 * c), chest=(.10 + .14 * land, .06 * s, -.22 - .16 * c), head=(-.32 - .26 * land, .05 * s, .46 + .08 * c),
               at=(-.37 - .04 * s, -.30 - .08 * c, .72 + up * .8 - .05 * land), way=(.16 + .08 * s, -1, .12 - .30 * land + .06 * c), pilot=1 + .3 * math.sin(2 * t), puff=1.3 + .7 * land)
        return plant(u, P, step(ph, S, .38, .26, .7, .35, tuck=.12), step(ph + .5, S, .38, .26, .7, .35, tuck=.12), wide=.05, out=.15)
    round_(u, n, at, CLOTH())

HIT = HIT2 = 9
def shot(u, keys, jets, n=24):
    def after(f, P):
        k = max(jet(f, *j) for j in jets); P['fire'] = Sc(k); q = math.sin(f * 2.9) * min(1, k); P['pilot'] = Sc(1.6 if k > .3 else P['pilot']['s'][0]); P['smoke'] = {'s': (1.15, 1.15, 1.6) if k > .3 else P['smoke']['s']}
        if k > .3: P['@way'] = Lo(*(a + b for a, b in zip(P['@way']['l'], (.05 * q, 0, .05 * math.cos(f * 2.3))))); P['chest'] = {'r': tuple(a + b for a, b in zip(P['chest']['r'], (.02 * q, 0, .03 * q)))}
        return P
    go(u, n, [(0, st(), dict(fr=FR, fl=FL))] + keys + [(n, st(), dict(fr=FR, fl=FL))], CLOTH(), after)

def act_attack(u):
    # he rocks back and hauls the muzzle to the sky while the drum chokes and swells; slams it down level with a stride; and the jet shoves him back on his heels, the muzzle climbing, till he has wrestled it down
    F = lambda dx=0, dy=0, dz=0, p=0: (FR[0] + dx, FR[1] + dy, dz, p, FR[4]); L = lambda dx=0, dy=0, dz=0, p=0: (FL[0] + dx, FL[1] + dy, dz, p, FL[4])
    wind = st(drop=.10, y=.20, hips=(-.16, 0, -0.22), spine=(-.20, 0, -0.19), chest=(-.22, 0, -0.24), head=(.05, 0, 0.54), at=(-.40, .02, .74), way=(.10, -.50, 1.), pilot=.4, puff=.5, swell=1.10)
    blast = st(drop=.24, y=-.24, hips=(.14, 0, -0.11), spine=(.24, 0, -0.17), chest=(.20, 0, -0.22), head=(-.38, 0, 0.41), at=(-.32, -.50, .62), way=(.10, -1, .02), swell=.95)
    kick = st(drop=.16, y=.02, hips=(-.10, 0, -0.14), spine=(-.06, 0, -0.19), chest=(-.12, 0, -0.24), head=(-.05, 0, 0.48), at=(-.37, -.18, .80), way=(.14, -1, .60))
    down = st(drop=.24, y=-.10, hips=(.12, 0, -0.12), spine=(.20, 0, -0.17), chest=(.16, 0, -0.22), head=(-.32, 0, 0.42), at=(-.33, -.36, .62), way=(.12, -1, -.02))
    shot(u, [(3, st(drop=.20, y=.04, hips=(.10, 0, -0.20), spine=(.16, 0, -0.19), chest=(.10, 0, -0.24), head=(-.12, 0, 0.51), at=(-.38, -.06, .60), way=(.14, -1, .10), pilot=.6), dict(fr=F(), fl=L())),
             (6, wind, dict(fr=F(0, .10), fl=L(0, .04, .10, -.3))), (7, wind, dict(fr=F(0, .10), fl=L(0, .0, .12, -.3), go='snap')), (HIT, blast, dict(fr=F(0, .10, .04, .4), fl=L(0, -.34))),
             (12, kick, dict(fr=F(0, .18), fl=L(0, -.18, .03, -.25))), (15, down, dict(fr=F(0, .18), fl=L(0, -.14))), (18, merge(down, {'hips': Lo(0, .03, .02), '@way': Lo(0, 0, .12)}), dict(fr=F(0, .14), fl=L(0, -.12)))], [(HIT, 16)])

def act_attack2(u):
    # a squat with the gun between his knees, then a hop, and he has it up over his head and pours the fire down on them, belly first
    F = lambda dx=0, dy=0, dz=0, p=0: (FR[0] + dx, FR[1] + dy, dz, p, FR[4]); L = lambda dx=0, dy=0, dz=0, p=0: (FL[0] + dx, FL[1] + dy, dz, p, FL[4])
    squat = st(drop=.27, y=.06, hips=(.24, 0, -0.17), spine=(.26, 0, -0.19), chest=(.20, 0, -0.20), head=(-.50, 0, 0.48), at=(-.36, -.24, .46), way=(.16, -1, -.30), pilot=.5, puff=.5, swell=1.10)
    over = lambda d=0., y=0., w=-.22, z=1.42: st(drop=.04 + d, y=-.10 + y, hips=(-.16, 0, -0.11), spine=(-.14, 0, -0.14), chest=(-.10, 0, -0.16), head=(.12, 0, 0.35), at=(-.30, -.22 + y, z - d), way=(.10, -1, w), gap=.32)
    shot(u, [(4, squat, dict(fr=F(), fl=L())), (6, merge(squat, {'hips': Lo(0, .02, -.02)}), dict(fr=F(), fl=L(), go='snap')), (HIT, over(), dict(fr=F(-.02, .0, .02, .3), fl=L(.02, -.26))),
             (11, over(.10, .12, .10, 1.44), dict(fr=F(-.02, .12), fl=L(.02, -.20, .02, -.2))), (14, over(.05, .04, -.36), dict(fr=F(-.02, .12), fl=L(.02, -.16))), (17, over(.12, .06, -.20, 1.38), dict(fr=F(-.02, .10), fl=L(.02, -.14))),
             (20, st(drop=.16, y=-.02, head=(-.2, 0, 0.48), at=(-.37, -.26, .92), way=(.16, -1, .05)), dict(fr=F(0, .06), fl=L(0, -.08)))], [(HIT, 16)])

ABILITY_HIT = 9
def act_ability(u):
    # feet wide, he hangs on to the gun and swings it with his whole body from his right across to his left and back; when it chokes he throws his head back and roars
    n = 40; A = [(8, -.62), (15, .05), (21, .66), (23, .66), (31, -.35), (34, -.35)]
    W1 = dict(fr=(-.10, .16, 0, 0, -.5), fl=(.10, -.16, 0, 0, .35))
    def sw(a, lean=.0, z=.64):
        d = V((math.sin(a) * 1., -math.cos(a), .02)); c, s = math.cos(a), math.sin(a); p = V((-.33, -.36, z)); q = V((p.x * c - p.y * s, p.x * s + p.y * c, p.z))
        return st(drop=.20, x=.10 * a, y=-.08 + lean, hips=(.10 - lean, .10 * a, -.16 + a * .5), spine=(.14 - lean, 0, -.18 + a * .28), chest=(.12, 0, -.24 + a * .22), head=(-.28, 0, .48 - a * .25), at=q, way=d)
    keys = [(0, st(), dict(fr=FR, fl=FL)), (4, st(drop=.18, y=.16, hips=(-.12, 0, -.60), spine=(-.12, 0, -.32), chest=(-.12, 0, -.30), head=(0, 0, 1.1), at=(-.50, .02, .76), way=(-.35, -.7, .8), pilot=.4, puff=.4, swell=1.12), W1), (6, st(drop=.20, y=.16, hips=(-.10, 0, -.66), spine=(-.12, 0, -.34), chest=(-.12, 0, -.30), head=(0, 0, 1.15), at=(-.50, .03, .74), way=(-.4, -.7, .8), pilot=.4, puff=.4, swell=1.14), {**W1, 'go': 'snap'})]
    keys += [(f, sw(a, .04 if f in (15, 31) else 0), W1) for f, a in A] + [(37, st(drop=.10, y=.08, hips=(-.06, 0, -.30), spine=(-.12, 0, -.25), chest=(-.16, 0, -.28), head=(-.35, 0, .6), at=(-.40, -.12, .80), way=(.1, -.7, .7), puff=2.), W1), (n, st(), dict(fr=FR, fl=FL))]
    def after(f, P):
        k = jet(f, 8, 33, 1.08); P['fire'] = Sc(k); q = min(1, k)
        if k > .3: P['pilot'] = Sc(1.6); P['smoke'] = Sc(1.15, 1.15, 1.6); P['@at'] = Lo(*(a + b for a, b in zip(P['@at']['l'], (0, .025 * math.sin(f * 2.6), .02 * math.cos(f * 2.1))))); P['@way'] = Lo(*(a + b for a, b in zip(P['@way']['l'], (0, 0, .05 * math.sin(f * 2.3)))))
        return P
    go(u, n, keys, CLOTH(), after)

def act_die(u):
    # the drum bursts open on his back and goes off like a rocket: it tears him off his feet, heels over head, and slams him down on his face, with the drum still spitting on top of him
    n = 46; fly = dict(off=1., follow=Lo(1.))
    hit = st(drop=-.02, y=-.10, hips=(.30, 0, -.1), spine=(-.20, 0, 0), chest=(-.30, 0, 0), head=(-.55, 0, .3), at=(-.75, -.45, .95), way=(-.4, -1, .5), burst=1.1, puff=2.2, free=(.80, -.40, 1.05), swell=1.12, off=1.)
    up = st(drop=-.52, y=-.34, hips=(1.05, .1, .25), spine=(-.10, 0, 0), chest=(-.15, 0, 0), head=(-.55, 0, .2), at=(-.72, -.55, 1.70), way=(-.6, -1, .6), burst=1.3, puff=2.4, free=(.74, -.55, 1.75), **fly)
    turn_ = st(drop=-.36, y=-.62, hips=(1.75, .1, .30), spine=(.0, 0, 0), chest=(.0, 0, 0), head=(-.35, 0, .2), at=(-.72, -1.05, .95), way=(-.6, -1, 0), burst=1.0, puff=1.6, free=(.70, -1.05, 1.0), **fly)
    flat = st(drop=.36, y=-.55, hips=(1.62, .02, .22), spine=(-.04, 0, 0), chest=(-.06, 0, 0), head=(-.35, 0, .75), at=(-.66, -.92, .10), way=(-.6, -1, 0), burst=.45, puff=.6, free=(.72, -1.02, .10), pilot=.01, **fly)
    legs = lambda a, b: dict(fr=(-.03, 0, 0, a, 0), fl=(.03, 0, 0, b, 0))
    def after(f, P):
        q = .01 if f > 27 else 1 + .25 * math.sin(f * 2.5); P['burst'] = Sc(P['burst']['s'][0] * q if 1 <= f <= 27 else .01); P['pilot'] = Sc(max(.01, 1 - f / 14)); P['follow'] = Lo(smooth(2, 5, f)); return P
    go(u, n, [(0, st(follow=Lo(0.)), dict(fr=FR, fl=FL, go='snap')), (3, hit, dict(fr=(-.03, .10, .10, .6, 0), fl=(.03, .0, .06, .5, 0))), (8, up, legs(.5, .2)), (12, turn_, legs(.7, .4)), (17, flat, {**legs(.9, 1.1), 'go': 'out'}),
              (20, merge(flat, {'hips': {'l': (0, -.05, .13), 'r': (-.10, 0, 0)}, 'head': R(.25)}), legs(.4, .5)), (23, flat, legs(.9, 1.1)), (n, flat, legs(.9, 1.1))], CLOTH(), after)
    toss(u, n, [('gun', 3, 18, (-.62, -1.35, .16), (PI / 2, 0, .75), .55, ((1, 0, 0), -1), .10)])
