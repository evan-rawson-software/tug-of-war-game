"""Stone Titan: a hill that has not quite made up its mind to move. No block of him turns until the one under it has: hips, belly, breast, shoulders, and last of all the little king's head; and what he starts nothing stops."""
exec(open(os.path.join(os.path.dirname(__file__), '_dwarf.py')).read(), globals())
PADS = .22; GR = tuple(FIST)
_cloth = [hang('beard', (0, -.10, -1), 1., .50, .34, .15, .8), hang('cloth', (0, -.12, -1), 1.1, .20, .22, .45, .55), hang('clothB', (0, .14, -1), 1.1, .20, .22, .45, .55), hang('chain_R', (0, 0, -1), .7, .22, .16, .5, .5), hang('chain_L', (0, 0, -1), .6, .22, .16, .5, .5)]
def ringed(k): return {'s': (k, k, k) if k > .05 else (.01, .01, .01), 'l': (0, 0, 0) if k > .05 else (0, 0, -8)}          # quake and wake: far under the ground while they are nothing
def st(drop=.18, x=0., y=0., hips=(.05, 0, 0), spine=(.12, 0, 0), chest=(.10, 0, 0), head=(-.18, 0, 0), core=1., pads=(0, 0), **kw):
    return merge({'hips': {'l': (x, y, -drop), 'r': tuple(hips)}, 'spine': R(*spine), 'chest': R(*chest), 'head': R(*head), 'arm_R': R(), 'fore_R': R(), 'arm_L': R(), 'fore_L': R(), 'pad_R': Lo(0, 0, pads[0]), 'pad_L': Lo(0, 0, pads[1]), 'core': Sc(core)}, kw)
RR, LL = (-1.78, -.72, .92), (1.80, -.70, 1.02); FR, FL = (-.10, .16, 0, 0, -.12), (.10, -.14, 0, 0, .12)
def F(dx=0, dy=0, dz=0, p=0): return (FR[0] + dx, FR[1] + dy, dz, p, FR[4])
def L(dx=0, dy=0, dz=0, p=0): return (FL[0] + dx, FL[1] + dy, dz, p, FL[4])
def k(r=RR, l=LL, fr=FR, fl=FL, go=None, el=(-1, .5, -.2), er=(1, .5, -.2)): return {'R': r, 'L': l, 'fr': fr, 'fl': fl, 'grip': GR, 'relbow': el, 'lelbow': er, **({'go': go} if go else {})}
def rings(f, P, q=None, w=None): P['quake'] = ringed(line(f, *q) if q and q[0][0] <= f <= q[-1][0] else .01); P['wake'] = ringed(line(f, *w) if w and w[0][0] <= f <= w[-1][0] else .01); return P
def jolt(f, P, at_, w=1.):
    """The shock of a blow going up through him: breast, then the shoulder blocks, which hop, then the head."""
    a = lambda d, hz=2.6, dec=5.: kit.ring((f - at_ - d) / 24, hz, dec) * w if f > at_ + d else 0.
    for b, z in (('spine', .04 * a(0)), ('chest', .06 * a(1)), ('head', -.18 * a(2.5))): r = P[b]['r']; P[b] = {**P[b], 'r': (r[0] + z, r[1], r[2])}
    for b, d in (('pad_R', 1.), ('pad_L', 2.2)): l = P[b].get('l', (0, 0, 0)); P[b] = {**P[b], 'l': (l[0], l[1], l[2] + .16 * w * bump(f, at_ + d, at_ + d + 5) + .05 * w * bump(f, at_ + d + 5, at_ + d + 9))}
    return P
def blow(u, n, keys, after): go(u, n, [(0, st(), k())] + keys + [(n, st(), k())], _cloth, after)

def act_idle(u):
    # the weight goes from leg to leg and climbs through him block by block; then he brings the hammer up before his face, looks at it as if he had forgotten what it was for, remembers, and lets it drop
    n = 96
    def at(f):
        t = TAU * f / n; s = lambda d=0.: math.sin(2 * t - d); b = lambda d=0.: math.sin(4 * t - d); w = line(f, (36, 0), (54, 1), (66, .97, 'in'), (71, 0)); j = kit.ring((f - 71) / 24, 2.4, 4.5) * smooth(70, 71, f) * smooth(94, 84, f)
        P = st(drop=.20 + .07 * b() + .07 * j - .05 * w, x=.20 * s(), y=.03 * b(1.), hips=(.05, .05 * s(), .05 * s()), spine=(.12 - .04 * b(.5), .05 * s(.5), .05 * s(.5) - .05 * w), chest=(.10 - .08 * b(1.) - .04 * w + .06 * j, .05 * s(.9), .07 * s(.9) - .08 * w), head=(-.18 + .06 * b(1.6) + .16 * w - .16 * j, 0, .40 * math.sin(t - 1.6) * (1 - w) - .28 * w),
               core=1 + .10 * b(1.) + .4 * w, pads=(.09 * b(1.5) + .06 * w + .16 * bump(f, 72, 78), .09 * b(2.1) + .14 * bump(f, 73, 79)))
        P = plant(u, P, FR, FL); r = V((RR[0] + .06 * s(1.), RR[1] + .05 * b(1.), RR[2] + .07 * b(1.))).lerp(V((-1.02, -1.75, 3.00)), w); l = V((LL[0] + .06 * s(1.), LL[1] + .05 * b(1.4), LL[2] + .07 * b(1.4)))
        return solved(u, rings(f, hold(u, P, r, l, GR, GR, (-1, .5, -.2), (1, .5, -.2))))
    kit.loop(u, n, at, _cloth)

def act_walk(u):
    # a landslip on two legs: the hips set out, the belly comes after, then the breast, then the shoulders, and the head is a whole beat late; every foot goes down like a gatepost and the blocks on him hop
    n = 30; S = 2.0833 * n / 24
    def at(f):
        ph = f / n + .08; t = TAU * ph; c = lambda d=0.: math.cos(t - d); s = lambda d=0.: math.sin(t - d); up = cyc(2 * ph, (.0, -.16), (.15, -.40), (.48, -.10), (.80, .02)); land = lambda d: cyc(2 * ph - d, (0, 0), (.15, 1), (.45, .1), (.75, -.2))
        hy, cy, ky = .20 * c(), -.26 * c(.6), .12 * c(1.4); hr, cr = -.05 * s(.1), -.15 * s(.6)
        P = st(drop=.20 - up, x=-.30 * s(.1), y=-.04, hips=(.10 + .04 * land(0), hr, hy), spine=(.14 + .07 * land(.05), (cr - hr) / 2, (cy - hy) / 2), chest=(.10 + .11 * land(.10), (cr - hr) / 2, (cy - hy) / 2), head=(-.20 - .05 * land(.10) + .24 * land(.26), -cr * .7, ky - cy), core=1 + .25 * land(.1), pads=(.14 * land(.18) + .03, .14 * land(.24) + .03))
        P = plant(u, P, step(ph, S, .60, .42, .40, .22), step(ph + .5, S, .60, .42, .40, .22), wide=.12, out=.12)
        r = (-1.78 - .30 * s(.4), -.55 + .95 * c(.45), 1.02 + up * .8 + .34 * abs(c(.45)) ** 1.5); l = (1.80 - .30 * s(.4), -.55 - .85 * c(.55), 1.10 + up * .8 + .30 * abs(c(.55)) ** 1.5)
        return solved(u, rings(f, hold(u, P, r, l, GR, GR, (-1, .5, -.2), (1, .5, -.2))))
    kit.loop(u, n, at, _cloth)

HIT = HIT2 = 18
def act_attack(u):
    # the hammer goes up slowly, because it is a house; it stands over his own crags, and he with it on one leg; and then the hill comes down
    n = 43
    gather = st(drop=.50, y=.12, hips=(.12, 0, -.10), spine=(.22, 0, -.10), chest=(.18, 0, -.10), head=(-.30, 0, .25))
    top = st(drop=.10, y=.36, hips=(-.14, -.03, -.16), spine=(-.14, 0, -.14), chest=(-.18, .05, -.20), head=(.05, 0, .38), core=1.5, pads=(.16, .04))
    slam = st(drop=.74, y=-.72, hips=(.34, 0, .10), spine=(.38, 0, .12), chest=(.34, 0, .16), head=(-.40, 0, -.2), core=1.8)
    blow(u, n, [(4, gather, k((-1.95, .35, .85))), (10, merge(top, {'hips': Lo(0, -.06, -.12), 'spine': R(.04)}), k((-1.30, .75, 4.15), (1.95, -1.35, 2.05), F(0, .04), L(0, -.06, .16, -.2))), (14, top, k((-.62, .62, 5.12), (2.05, -1.70, 2.35), F(0, .04), L(0, -.20, .52, -.35))), (15, merge(top, {'hips': Lo(0, .03, .02)}), k((-.58, .70, 5.16), (2.08, -1.72, 2.42), F(0, .04), L(0, -.26, .56, -.35), 'snap')),
                (17, st(drop=.34, y=-.36, hips=(.12, 0, 0), spine=(.12, 0, 0), chest=(.08, 0, 0), head=(-.25, 0, 0), core=1.7), k((-1.00, -1.90, 4.00), (2.00, -1.20, 1.60), F(0, .02, .04, .3), L(0, -.88, .08, -.1), el=(-.5, .7, .8))), (HIT, slam, k((-1.30, -3.02, .46), (1.95, -1.10, .95), F(0, -.02, .12, .6), L(0, -.95), el=(-.5, .7, .8))),
                (21, merge(slam, {'hips': Lo(0, .02, .12), 'chest': R(-.04)}), k((-1.30, -3.00, .46), (1.95, -1.05, 1.10), F(0, -.06, .16, .6), L(0, -.95), el=(-.5, .7, .8))), (25, merge(slam, {'hips': Lo(0, .04, .02)}), k((-1.32, -2.98, .46), (1.92, -1.10, .92), F(0, -.12, .03, .2), L(0, -.95), el=(-.5, .7, .8))),
                (34, st(drop=.40, y=-.32, hips=(.14, .04, .02), spine=(.20, .03, .04), chest=(.18, 0, .06), head=(-.30, 0, 0)), k((-1.70, -1.85, .95), (1.86, -.95, .98), F(0, -.14), L(0, -.56, .14, -.1)))],
         lambda f, P: rings(f, jolt(f, P, HIT), ((18, .5), (22, 1.5), (27, 1.7), (29, .2))))

def act_attack2(u):
    # the other fist is still a boulder, and he throws it like one: the hips turn first, the breast hangs back, then lets go, and it comes round low from behind him and takes all that stands there with it
    n = 43
    coil = st(drop=.46, x=.16, y=.10, hips=(.08, 0, .34), spine=(.12, .04, .26), chest=(.10, .06, .40), head=(-.22, 0, -.80), core=1.3, pads=(.04, .12))
    lead = st(drop=.50, x=.02, y=-.20, hips=(.12, 0, -.16), spine=(.16, 0, .22), chest=(.12, .04, .38), head=(-.26, 0, -.40), core=1.5)
    hit = st(drop=.52, x=-.10, y=-.50, hips=(.16, 0, -.34), spine=(.22, 0, -.14), chest=(.20, -.05, .04), head=(-.34, 0, .36), core=1.8)
    past = st(drop=.44, x=-.22, y=-.44, hips=(.12, 0, -.44), spine=(.18, -.04, -.40), chest=(.14, -.06, -.46), head=(-.26, 0, .95), core=1.5, pads=(.0, .18))
    e = dict(er=(.7, .8, .3))
    blow(u, n, [(5, st(drop=.34, x=.08, y=.04, hips=(.06, 0, .14), spine=(.12, 0, .16), chest=(.10, 0, .22), head=(-.18, 0, -.45)), k((-1.70, -1.15, 1.20), (2.15, .25, 1.00))), (12, coil, k((-1.15, -1.90, 1.70), (2.00, 1.75, 1.15), F(0, .06), L(0, .02, 0, 0), **e)), (14, merge(coil, {'hips': Lo(.02, .03, -.03)}), k((-1.12, -1.92, 1.72), (1.95, 1.85, 1.15), F(0, .06), L(0, .02, 0, 0), **e)),
                (16, lead, k((-1.60, -1.10, 1.50), (2.30, .55, .85), F(0, -.50, .16, -.1), L(0, .06, .02, .2), 'snap', **e)), (HIT, hit, k((-2.00, .0, 1.60), (.62, -2.95, .85), F(0, -.86), L(0, .04, .10, .5), **e)), (21, past, k((-2.10, .85, 1.70), (-1.35, -2.40, 1.55), F(0, -.86), L(0, .0, .14, .6), **e)), (25, merge(past, {'hips': Lo(0, .03, -.03)}), k((-2.10, .90, 1.60), (-1.40, -2.30, 1.50), F(0, -.86), L(0, -.04, .10, .4), **e)),
                (34, st(drop=.32, x=-.06, y=-.18, hips=(.08, 0, -.14), spine=(.14, 0, -.14), chest=(.12, 0, -.14), head=(-.22, 0, .30)), k((-1.90, -.35, 1.10), (1.20, -1.80, 1.40), F(0, -.42, .12, -.1), L(0, .0)))],
         lambda f, P: rings(f, jolt(f, P, HIT, .7)))

ABILITY_HIT = 12
def act_ability(u):
    # waking: a heap of rock with its face in its knees; the light comes up in the cracks, one shoulder grinds loose, then the other; and the heap stands up all at once and throws its arms wide
    n = 34; W = lambda dz=0.: (F(-.06, -.05), L(.06, .05))
    heap = st(drop=.92, y=.10, hips=(.36, 0, 0), spine=(.52, 0, 0), chest=(.46, 0, 0), head=(.42, 0, 0), core=.25, pads=(-.12, -.12))
    stir = st(drop=.86, y=.08, hips=(.32, .04, 0), spine=(.46, .05, 0), chest=(.38, .08, 0), head=(.10, 0, .2), core=1.1, pads=(.16, -.05))
    push = st(drop=.62, y=-.08, hips=(.30, -.03, 0), spine=(.38, -.04, 0), chest=(.30, -.05, 0), head=(-.20, 0, -.1), core=1.5, pads=(.05, .16))
    roar = st(drop=-.02, y=.16, hips=(-.12, 0, 0), spine=(-.18, 0, 0), chest=(-.24, 0, 0), head=(-.48, 0, 0), core=2., pads=(.20, .20))
    dn = lambda: k((-1.35, -1.45, .42), (1.35, -1.45, .44), *W()); ups = lambda q, go=None: k((-2.55, -.55, 4.15 + q), (2.55, -.55, 4.15 + q), *W(), go=go, el=(-.6, .8, -.4), er=(.6, .8, -.4))
    go(u, n, [(0, heap, dn()), (4, stir, dn()), (8, push, dn()), (9, merge(push, {'hips': Lo(0, 0, -.05)}), {**dn(), 'go': 'snap'}), (12, roar, ups(0)), (15, merge(roar, {'hips': Lo(0, .02, -.05), 'head': R(-.06, 0, .10)}), ups(.10)), (19, merge(roar, {'hips': Lo(0, .02, -.02), 'head': R(-.02, 0, -.10)}), ups(.02)), (22, merge(roar, {'hips': Lo(0, 0, -.06)}), ups(.0)), (n, st(), k())],
       _cloth, lambda f, P: rings(f, jolt(f, P, 12, .8), None, ((9, .3), (12, .95), (17, 1.4), (22, 1.5), (24, .2))))

def act_die(u):
    # the light goes out and he is only stones again: the knees shear and he comes straight down on himself, the arms drop off to either side, and when the heap has settled the king's head rolls down the front of it and lies looking at the sky
    n = 56
    hit = st(drop=.06, y=.26, hips=(-.12, 0, .04), spine=(-.18, 0, .04), chest=(-.20, 0, .05), head=(-.45, .05, .2), core=2.4, pads=(.14, .14))
    going = st(drop=.46, y=.10, hips=(.05, .06, 0), spine=(.20, .05, 0), chest=(.12, 0, 0), head=(.35, .05, .1), core=.4)
    down = st(drop=.96, y=.16, hips=(.16, .05, .04), spine=(.42, .04, 0), chest=(.38, .05, .03), head=(.40, 0, 0), core=.01, pads=(-.26, -.16))
    sit = lambda q=0.: ((-.30, -.95, .10 + q, -.75, -.40), (.34, -1.05, .10 + q, -.70, .45))
    def kk(r, l, a, b, go=None): return k(r, l, a, b, go)
    def after(f, P):
        P = jolt(f, P, 13, 1.2); g = lambda d, a: .05 * kit.ring((f - d) / 24, 3., 7.) * (f > d) * a; r = P['hips']['r']; P['hips'] = {**P['hips'], 'r': (r[0] + g(17, 1), r[1] + g(17, 1.), r[2])}; return rings(f, P)
    def limp(f, P):          # once they are off, the arms lie straight
        for sd, a in (('_R', 6), ('_L', 8)):
            q = 1 - smooth(a, a + 8, f)
            for b in ('fore', 'hand'): P[b + sd] = {**P.get(b + sd, {}), 'r': tuple(v * q for v in P.get(b + sd, {}).get('r', (0, 0, 0)))}
        return P
    go(u, n, [(0, st(), k(go='snap')), (3, hit, kk((-2.15, -.75, 2.0), (2.15, -.75, 2.1), F(0, 0), L(0, -.10, .10, -.2))), (7, going, kk((-1.85, -.85, .95), (1.90, -.80, 1.1), F(-.05, -.10), L(.05, -.20), 'in')), (13, down, kk((-1.7, -1.2, .5), (1.8, -1.2, .5), *sit())), (16, merge(down, {'hips': Lo(0, 0, .09)}), kk((-1.7, -1.2, .5), (1.8, -1.2, .5), *sit(.05))),
              (19, down, kk((-1.7, -1.2, .5), (1.8, -1.2, .5), *sit())), (n, down, kk((-1.7, -1.2, .5), (1.8, -1.2, .5), *sit()))], _cloth, after, limp)
    toss(u, n, [('arm_R', 6, 15, (-1.75, -.10, .42), (-PI / 2 + .02, .10, -.62), .25, ((0, 1, 0), 0), .12), ('arm_L', 8, 19, (1.72, .10, .40), (-PI / 2 + .02, -.2, .80), .30, ((0, 1, 0), 0), .10), ('head', 15, 27, (.05, -2.45, .50), (-.92, .10, .35), .35, ((1, 0, 0), -1), .10)], 6)
