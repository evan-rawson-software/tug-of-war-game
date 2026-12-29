"""Runecaster: a bell that has learned to walk. The robe swings and tolls from side to side, the staff is the clapper that strikes the ground, and the stones answer every stroke."""
exec(open(os.path.join(os.path.dirname(__file__), '_dwarf.py')).read(), globals())
WEAPON = 'staff'; SPAN = (.14, .56); BUTT = .82; PADS = .3
orb = U.old['ring']; stones_ = U.old['stones']
_cloth = [hang('beard', (0, -.25, -1), .5, .28, .24, .20, .7), hang('panel_F', (0, -.30, -1), .6, .26, .24, .35, .6), hang('panel_B', (0, .40, -1), .6, .26, .24, .35, .6), hang('cape', (0, .48, -1), .46, .28, .26, .35, .5), hang('cape2', (0, .30, -1), .42, .24, .24, .35, .5)]
BACK = {'cape': -.02, 'cape2': -.08, 'panel_B': -.05}
FR, FL = (-.03, .06, 0, 0, -.2), (.03, -.08, 0, 0, .2)
GROUND = (-.52, -.26, 0)
def stood(g=GROUND, f=(-.47, -.24, .86), k=BUTT):
    """The staff with its foot at g, held where it passes f: (at, way)."""
    w = (V(f) - V(g)).normalized(); return dict(at=tuple(V(g) + w * k), way=tuple(w))
def st(drop=.07, rune=1., sk=(0, 0), **k):
    d = dict(drop=drop, hips=(.03, 0, 0), spine=(.06, 0, 0), chest=(.06, 0, 0), head=(-.08, 0, 0), off=1., free=(.50, -.30, .74), gap=.26, **({} if 'at' in k else stood())); d.update(k); return pose(**d, rune=Sc(rune if rune < 1 else 1 + .32 * (rune - 1)), skirt_R=R(sk[0], 0, 0), skirt_L=R(sk[1], 0, 0))
def circle(P, a, w=0., c=(0, 0, 0), rad=.4, th=0., plane='xy', sc=1., bob=1., lift=0.):
    """The three stones: on their round about him at angle a, or (w = 1) on a ring round c."""
    M = Matrix.Rotation(a, 3, 'Z'); O_ = U.old['O']; home = [O_ + M @ (V(s) - O_) + V((0, 0, .07 * bob * math.sin(2 * (U.old['ST_A'][i] + a)) + lift)) for i, s in enumerate(U.old['ST'])]
    to = orb(c, rad, th, plane); q = stones_(a, [h.lerp(t, clamp(w)) for h, t in zip(home, to)], mix(1, sc, clamp(w))); P.update(q); return P
ROUND = TAU / 3
def cast(u, n, keys, ring_, last=None): go(u, n, keys + [(n, st(), dict(fr=FR, fl=FL))], _cloth, lambda f, P: circle(P, TAU * smooth(3, n - 6, f), *ring_(f)), last); held_back(u, n, BACK)

def act_idle(u):
    # he sways about his staff like a bell in the wind; halfway he lifts it and strikes the ground once: he bobs, the beard jumps, and the stones leap up and come slowly down
    n = 72
    def at(f):
        t = TAU * f / n; s = math.sin(2 * t); b = math.sin(3 * t); w = line(f, (24, 0), (37, 1), (41, .96, 'in'), (44, 0)); j = kit.ring((f - 44) / 24, 2.6, 5) * smooth(43, 44, f) * smooth(71, 60, f); up = smooth(43, 47, f) * smooth(70, 49, f)
        P = st(drop=.09 + .025 * b - .05 * w + .06 * j, x=.07 * s, y=.03 * math.sin(4 * t) * .5, hips=(.03 - .05 * w, .10 * s, .10 * s), spine=(.06 - .04 * b - .06 * w, -.04 * s, .06 * s), chest=(.06 - .06 * b - .08 * w + .08 * j, 0, .06 * s), head=(-.08 + .08 * b - .16 * w + .20 * j, .06 * s, .35 * math.sin(t) - .12 * s),
               free=(.50 + .04 * s, -.32 - .06 * b, .76 + .05 * b + .24 * w), **stood((GROUND[0], GROUND[1], .30 * w), (-.47 + .05 * s, -.24, .86 + .30 * w)), rune=1 + .10 * b + .5 * up + .2 * w, sk=(.06 * s, -.06 * s))
        return plant(u, circle(P, ROUND * f / n, lift=.42 * up - .10 * w, bob=1.2), FR, FL)
    round_(u, n, at, _cloth); held_back(u, n, BACK)

def act_walk(u):
    # tolling: the whole bell heels over one foot, hangs there, and swings across to the other; every second step the staff strikes the ground ahead and he hauls himself past it
    n = 20; S = 1.875 * n / 24
    def at(f):
        ph = f / n + .07; t = TAU * ph; up = cyc(2 * ph, (.0, -.10), (.20, -.17), (.55, .0), (.80, .04)); s = math.sin(t - .3); land = cyc(2 * ph, (.0, 0), (.18, 1), (.55, 0), (.8, -.3)); g = step(ph + .42, S, .50, .34, 0, 0)
        r = step(ph, S, .42, .16, .5, .2); l = step(ph + .5, S, .42, .16, .5, .2); G = V((-.56, -.34 + g[0] * .92, g[1])); fist = V((-.50 - .05 * s, -.34 + .16 * math.cos(t + .9), .90 + up * .6 + .25 * g[1]))
        P = st(drop=.10 - up, x=-.13 * s, hips=(.10 + .05 * land, -.24 * s, .16 * math.cos(t)), spine=(.10 + .06 * land, .10 * s, -.10 * math.cos(t)), chest=(.08 + .08 * land, .07 * s, -.14 * math.cos(t)), head=(-.20 - .12 * land, .08 * s, .06 * math.cos(t)), free=(.56, -.20 + .24 * math.cos(t), .72 + up + .10 * abs(s)), rune=1 + .15 * land,
               sk=(clamp(r[0], -.4, .4) * .9, clamp(l[0], -.4, .4) * .9), **stood(G, fist))
        return plant(u, circle(P, ROUND * f / n, bob=1.8), r, l, out=.2)
    round_(u, n, at, _cloth); held_back(u, n, BACK)

HIT = HIT2 = 12
F = lambda dx=0, dy=0, dz=0, p=0: (FR[0] + dx, FR[1] + dy, dz, p, FR[4])
L = lambda dx=0, dy=0, dz=0, p=0: (FL[0] + dx, FL[1] + dy, dz, p, FL[4])
def act_attack(u):
    # the cast: both fists take the staff, he hangs it far back over his hood with the stones gathering at its claws, up on his toes; and whips it over like a man with a long rod, the whole bell behind it
    n = 34
    lift = st(drop=.20, y=.08, hips=(.06, 0, -.20), spine=(.04, 0, -.16), chest=(.02, 0, -.20), head=(-.12, 0, .40), at=(-.36, -.10, .84), way=(-.12, .35, 1), off=0., rune=1.2)
    back = st(drop=.01, y=.18, hips=(-.20, 0, -.16), spine=(-.20, 0, -.10), chest=(-.22, 0, -.10), head=(-.08, 0, .30), at=(-.16, .10, 1.36), way=(-.10, .90, .42), off=0., rune=1.8, sk=(-.10, -.10))
    whip = st(drop=.22, y=-.32, hips=(.22, 0, .06), spine=(.28, 0, .06), chest=(.24, 0, .06), head=(-.45, 0, -.1), at=(-.14, -.72, 1.00), way=(0, -.96, .30), off=0., rune=2., sk=(.30, -.50))
    over = merge(whip, {'hips': Lo(0, -.03, -.03), '@at': Lo(0, .02, -.12), '@way': Lo(0, -.05, -.38)})
    cast(u, n, [(0, st(), dict(fr=F(), fl=L())), (4, lift, dict(fr=F(), fl=L())), (8, back, dict(fr=F(0, .08, .02, .3), fl=L(0, -.10, .12, -.4))), (10, merge(back, {'hips': Lo(0, .02, .0)}), dict(fr=F(0, .08, .02, .3), fl=L(0, -.14, .14, -.4), go='snap')),
                (HIT, whip, dict(fr=F(0, .08, .06, .7), fl=L(0, -.44))), (14, over, dict(fr=F(0, .06, .08, .8), fl=L(0, -.44))), (18, over, dict(fr=F(0, .02, .02, .3), fl=L(0, -.42))),
                (25, st(drop=.12, y=-.10, at=(-.42, -.40, .95), way=(-.05, -.30, 1), off=.6, sk=(.05, -.2)), dict(fr=F(), fl=L(0, -.18, .05)))],
         lambda f: (smooth(1, 6, f) * smooth(26, 14, f), (V((-.20, .55, 1.95)) if f < 10 else V((-.20, .55, 1.95)).lerp(V((-.1, -2.2, 1.35)), smooth(9.5, 13, f)) - V((0, .5 * smooth(13, 17, f), 0))), .34 if f < 10 else .34 + .5 * smooth(10, 16, f), f * .45, 'xy' if f < 10 else 'xz', 1.15))

def act_attack2(u):
    # the stroke: the staff goes straight up at arm's length, the stones wind up round it; then he brings its foot down like a clapper, squatting to it, left palm flung out at them, and the bolt jumps from the top
    n = 34; at0 = GROUND
    low = st(drop=.22, y=.05, hips=(.12, 0, .12), spine=(.14, 0, .08), chest=(.10, 0, .10), head=(-.10, 0, -.1), free=(.30, -.30, .62), sk=(.05, -.05), rune=1.1)
    high = st(drop=-.01, y=.06, hips=(-.12, .05, -.14), spine=(-.16, .05, -.08), chest=(-.20, .06, -.10), head=(-.35, 0, .1), at=(-.40, -.12, 1.42), way=(-.06, .04, 1), free=(.62, .10, 1.30), rune=1.8)
    clap = st(drop=.25, y=-.16, hips=(.18, 0, -.10), spine=(.20, 0, -.10), chest=(.18, 0, -.16), head=(-.45, 0, .22), free=(.18, -.72, 1.06), rune=2.2, sk=(.15, -.30), **stood((-.46, -.52, 0), (-.44, -.62, .84)))
    cast(u, n, [(0, st(), dict(fr=F(), fl=L())), (4, low, dict(fr=F(), fl=L())), (8, high, dict(fr=F(0, 0, .02, .4), fl=L(0, 0, .02, .4))), (10, merge(high, {'hips': Lo(0, 0, .02), '@at': Lo(0, 0, .03)}), dict(fr=F(0, 0, .03, .5), fl=L(0, 0, .03, .5), go='snap')),
                (HIT, clap, dict(fr=F(0, .04), fl=L(0, -.30))), (14, merge(clap, {'hips': Lo(0, 0, .06), 'head': R(.12)}), dict(fr=F(0, .04), fl=L(0, -.30))), (17, clap, dict(fr=F(0, .04), fl=L(0, -.30))), (21, merge(clap, {'hips': Lo(0, .02, .02)}), dict(fr=F(0, .04), fl=L(0, -.30))),
                (28, st(drop=.09, y=-.03, **stood((GROUND[0], GROUND[1] - .10, .14), (-.47, -.30, 1.0))), dict(fr=F(), fl=L(0, -.10, .04)))],
         lambda f: (smooth(2, 8, f) * smooth(27, 16, f), (V((-.42, -.12, 2.05 if f < 10 else mix(2.05, 1.90, smooth(10, 12, f)))) if f < 11 else V((-.42, -.4, 1.90)).lerp(V((-.1, -2.0, 1.4)), smooth(11.5, 17, f))), .34 + .55 * smooth(11, 16, f), f * .55, 'xy' if f < 12 else 'xz', 1.15))

ABILITY_HIT = 21
def act_ability(u):
    # Rune of Weakness: he writes it on the air with the staff, in strokes as long as himself: down, up across, and the bar; the stones turn before him as the ring round it; and he drives the staff through the middle to seal it
    n = 40; C = V((-.12, -1.55, 1.30))
    w = lambda at, way, **k: st(at=at, way=way, off=0., **{**dict(rune=1.7, sk=(.12, -.22), gap=.3), **k})
    top = w((-.34, -.30, 1.22), (-.10, -.55, .85), drop=.02, y=-.02, hips=(-.06, 0, -.10), spine=(-.08, 0, -.06), chest=(-.10, 0, -.10), head=(-.15, 0, .2))
    down = w((-.30, -.52, .84), (-.10, -.92, -.42), drop=.24, y=-.12, hips=(.20, 0, 0), spine=(.22, 0, 0), chest=(.18, 0, 0), head=(-.20, 0, 0))
    across = w((-.10, -.46, 1.12), (.62, -.70, .42), drop=.08, x=.10, y=-.08, hips=(.02, .10, .30), spine=(.04, .05, .20), chest=(.02, 0, .20), head=(-.10, 0, -.4))
    bar = w((-.38, -.40, 1.02), (-.72, -.72, .16), drop=.14, x=-.10, y=-.06, hips=(.08, -.10, -.30), spine=(.08, -.05, -.20), chest=(.06, 0, -.20), head=(-.12, 0, .5))
    coil = w((-.30, .16, 1.02), (-.04, -1., .16), drop=.16, y=.18, hips=(-.08, 0, -.45), spine=(-.06, 0, -.25), chest=(-.06, 0, -.25), head=(-.10, 0, .85), rune=1.3)
    seal = w((-.18, -.78, 1.06), (.02, -1., .10), drop=.22, y=-.36, hips=(.20, 0, .10), spine=(.24, 0, .06), chest=(.18, 0, .06), head=(-.42, 0, -.1), rune=2.4, sk=(.30, -.50), gap=.22)
    S1 = dict(fr=F(0, .06), fl=L(0, -.22))
    cast(u, n, [(0, st(), dict(fr=F(), fl=L())), (4, top, S1), (5, merge(top, {'hips': Lo(0, .01, 0)}), S1), (8, down, S1), (11, across, S1), (12, across, S1), (15, bar, S1), (18, coil, dict(fr=F(0, .08), fl=L(0, -.16, .10, -.3))), (19, merge(coil, {'hips': Lo(0, .02, 0)}), dict(fr=F(0, .08), fl=L(0, -.18, .12, -.3), go='snap')),
                (21, seal, dict(fr=F(0, .08, .06, .7), fl=L(0, -.50))), (24, merge(seal, {'hips': Lo(0, .03, .02), '@at': Lo(0, .06, .02)}), dict(fr=F(0, .06, .05, .6), fl=L(0, -.50))), (28, merge(seal, {'hips': Lo(0, .04, .03), '@at': Lo(0, .08, .02)}), dict(fr=F(0, .02, .02, .3), fl=L(0, -.48))),
                (34, st(drop=.12, y=-.10, at=(-.42, -.40, .95), way=(-.05, -.30, 1), off=.6, sk=(.05, -.2)), dict(fr=F(), fl=L(0, -.18, .05)))],
         lambda f: (smooth(2, 7, f) * smooth(34, 25, f), C - V((0, .7 * smooth(20, 25, f), 0)), .50 - .20 * smooth(17, 20, f) + .45 * smooth(20, 25, f), .16 * f + 2.2 * smooth(15, 24, f), 'xz', 1.25))

def act_die(u):
    # knocked over like a bell off its hook: back he goes, boots in the air, and rocks there on the round of his back; the stones drop dead out of the air, and last his staff, which had gone on standing, comes down
    n = 48; w0 = dict(follow=Lo(1.)); lie = {'skirt_R': {'r': (0, 0, 0), 's': (.92, .62, .92)}, 'skirt_L': {'r': (0, 0, 0), 's': (.92, .62, .92)}}
    hit = st(drop=-.05, y=.16, hips=(-.32, 0, .10), spine=(-.25, 0, 0), chest=(-.28, 0, 0), head=(-.50, 0, .2), at=(-.62, -.28, 1.05), way=(0, 0, 1), free=(.78, -.30, 1.30), rune=.8, sk=(-.35, -.45))
    tip = st(drop=.16, y=.46, hips=(-1.15, 0, .06), spine=(.05, 0, 0), chest=(.10, 0, 0), head=(-.10, 0, .1), at=(-.80, .25, 1.05), way=(0, 0, 1), free=(.86, .25, 1.10), rune=.6, sk=(-.30, -.30), **w0)
    back = lambda a, h=0.: merge(st(drop=.22 + h, y=.44, hips=(-1.62 - a, 0, .08), spine=(.10, 0, 0), chest=(.12, 0, 0), head=(.10, 0, .25), at=(-.80, .74, .16 + .3 * max(0, -a)), way=(0, 0, 1), free=(.82, .70, .16 + .3 * max(0, -a)), rune=.01, off=1., sk=(-.10, -.10), **w0), {'cape': R(-.1)})
    legs = lambda a, b, z=0.: dict(fr=(-.02, -.05 - z, .10, a, -.3), fl=(.02, -.02 - z, .06, b, .3))
    def scale(f, P):
        k = smooth(6, 14, f)
        for b in ('skirt_R', 'skirt_L'): P[b] = {**P[b], 's': (mix(1, .92, k), mix(1, .60, k), mix(1, .92, k))}
        return P
    def after(f, P): P['follow'] = Lo(smooth(2, 7, f)); return P
    go(u, n, [(0, st(follow=Lo(0.)), dict(fr=F(), fl=L(), go='snap')), (3, hit, dict(fr=(-.03, -.08, .14, -.5, -.2), fl=(.03, -.20, .18, -.6, .2))), (8, tip, {**legs(-.4, -.2, .1), 'go': 'in'}), (12, back(.0), legs(-.2, .1, .1)), (16, back(.34, -.06), legs(-.4, 0, .16)), (20, back(-.12), legs(.2, .4)), (24, back(.14, -.02), legs(0, .3, .08)), (28, back(0), legs(.1, .4)), (n, back(0), legs(.1, .4))],
       _cloth, lambda f, P: scale(f, circle(after(f, P), .02 * f)))
    held_back(u, n, {'cape': -.35, 'cape2': -.2}); B = U.old['O']; items = []
    toss(u, n, [('staff', 3, 14, (-.62, -.30, .81), (-.05, .02, 0), .06, ((1, 0, 0), 0), .0)])
    import bpy
    for f in range(14, n + 1):          # the staff stands, leans, and falls on its foot
        bpy.context.scene.frame_set(f); a = line(f, (14, -.05), (18, .03), (21, -.02), (32, -1.44, 'in')) if f <= 21 else -.02 - 1.50 * ease_in((f - 21) / 10, 2.4) + .10 * bump(f, 31, 35); e = V((0, -math.sin(a), math.cos(a))) * .81; place(u, f, 'staff', (-.62 + .10 * smooth(21, 31, f), -.30 + e.y, max(.10, .0 + e.z)), (a, 0, -.12 * smooth(21, 31, f)))
    for i, (x, y, f1) in enumerate(((.62, -.42, 11), (-.75, .10, 14), (-.30, -.75, 17))):
        toss(u, n, [('st%d' % (i + 1), 3, f1, (x, y, .05), (PI / 2, .2 * i, .8 * i + .4), .16, ((1, .3 * i, 0), .5), .10)], 5)
