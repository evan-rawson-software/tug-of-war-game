"""Paladin: an old lion with a halo. He bounds rather than runs, shield first, the maul bouncing on his shoulder; the maul does the fighting and he goes where it goes, round and round if need be; and when he prays, the ground answers."""
import os; exec(open(os.path.join(os.path.dirname(__file__), '_human.py')).read(), globals())
GP = (0, -.02, -.08); FR, FL = (.22, 0, 0), (-.22, 0, 0); RR = (-.36, -.34, 1.18); RD = (.16, .58, .86); LL = (.22, -.46, 1.08)        # seen from above and from his right, whatever leans to his left stands taller
CL = [('cape', (0, .05, -.48), .34, .30, .1), ('cape2', (0, .05, -.46), .30, .28, .1), ('cape3', (0, .05, -.46), .26, .26, .1), ('tab', (0, -.02, -.6), .32, .3), ('tabB', (0, .02, -.6), .32, .3), ('book', (0, 0, -.18), .25, .18)]

def body(drop=.09, hx=0., hy=0., d=RD, sh=(.0, 0, -1.05), burst=.01, glory=.01, halo=1., hup=0., **kw):
    P = merge({'hips': {'l': (hx, hy, -drop), 'r': (0, 0, -.18)}, 'spine': R(.06, 0, -.10), 'chest': R(.02, 0, -.12), 'head': R(-.06, 0, .32), 'cape': R(.06), 'cape2': R(.05), 'cape3': R(.03), 'halo': {'l': (0, 0, hup), 'r': (0, 0, 0), 's': (halo,) * 3},
               'burst': Sc(burst), 'glory': {'l': (0, 0, -.08 if glory < .1 else 0), 's': (glory,) * 3}, 'd:hammer': D(*d), 'hold:shield': Lo(.10, 0, 0)}, kw)
    P['aims'] = {'shield': sh}; return P

def act_idle(u):
    # the maul on his shoulder, he breathes deep and rolls his weight; then he shakes his mane and lifts the maul to the sky, and the halo swells with it
    n = 78
    def at(f):
        t = TAU * f / n; b = math.sin(3 * t); s = math.sin(t); up = smooth(34, 44, f) * (1 - smooth(56, 68, f)); q = math.sin(TAU * (f - 20) / 7) * bump(f, 19, 34)
        P = body(.10 + .030 * b * (1 - up) - .07 * up + .05 * bump(f, 26, 40), .055 * s, .04 * up, tuple(V(RD) * (1 - up) + V((.12, -.10, 1)) * up + V((.0, .06 * b, .0))), (0, .05 * b, -1.05 + .5 * up), halo=1 + .06 * b + .55 * up, hup=.02 * b + .09 * up,
            hips=R(0, .04 * s, .10 * up), spine=R(-.03 * b - .12 * up, 0, .05 * up), chest=R(-.06 * b - .14 * up, .05 * q, .08 * up), head=R(.04 * b + .16 * abs(q) - .26 * up, .22 * q, .16 * s * (1 - up) - .20 * up + .30 * q))
        P = plant(u, P, FR, FL)
        return hold(u, P, right=V(RR) * (1 - up) + V((-.10, -.34, 1.92)) * up + V((0, 0, .03 * b)), left=V(LL) + V((.16, .22, .02)) * up + V((0, 0, .03 * b)), grip=GP)
    round_(u, n, at, 'hammer', GP, CL)

def act_walk(u):
    # a lion's bound: off the back foot, a moment in the air behind the shield, down on the left and the right after it, mane and cloak flying, the maul jumping on the shoulder
    n = 19; S = 2.292 * n / 24
    def at(f):
        ph = (f / n + .12) % 1.; up = cyc(ph, (0, -.02), (.16, -.17), (.40, -.15), (.62, .0), (.84, .12)); land = cyc(ph, (0, .1), (.16, 1), (.42, .55), (.66, -.3), (.88, -.35)); tw = cyc(ph, (0, -.16), (.35, .16), (.7, -.02), (.9, -.2))
        P = body(-up, -.03, -.05, (.16, .66 - .34 * land, .80), (.0, 0, -1.05 + .2 * land), hup=-.05 * land,
            hips=R(.10, .0, -.12 + tw), spine=R(.12 + .12 * land, 0, -tw * .6), chest=R(.06 + .14 * land, 0, -tw * .8), head=R(-.14 - .14 * land, 0, .06 + .5 * tw), cape=R(.42), cape2=R(.20), cape3=R(.15), tab=R(-.25), tabB=R(.4))
        P = plant(u, P, step(ph - .30, S, .36, .22, .75, .22, tuck=.22, ahead=.0), step(ph, S, .36, .30, .7, .34, tuck=.10, ahead=.03))
        return hold(u, P, right=(-.36, -.38, 1.20 + up - .06 * land), left=(.18, -.58 + .06 * land, 1.12 + up + .04 * land), grip=GP)
    round_(u, n, at, 'hammer', GP, CL)

def maul(u, keys, n=28, **k): poles(u, n, [(0, body(), dict(R=RR, L=LL, fr=FR, fl=FL))] + keys + [(n, body(spin=Lo(keys[-1][1].get('spin', Lo(0))['l'][0])), dict(R=RR, L=LL, fr=FR, fl=FL))], 'hammer', GP, CL, **k)
def act_attack(u):
    # he goes up with the maul, both feet off the ground, and comes down under it
    wind = body(-.17, 0, .02, (.16, .55, .80), (.2, 0, -1.3), hup=-.03, hips=R(-.10, 0, -.12), spine=R(-.26, 0, -.12), chest=R(-.28, 0, -.16), head=R(.14, 0, .34))
    hit = body(.32, 0, -.38, (.10, -1, -.52), (-.3, 0, -.2), hup=.10, hips=R(.20, 0, .18), spine=R(.40, 0, .12), chest=R(.34, 0, .16), head=R(-.56, 0, -.30))
    over = merge(hit, {'hips': Lo(0, 0, -.05), 'd:hammer': Lo(0, 0, -.16), 'halo': Lo(0, 0, -.10)}); hop = merge(hit, {'hips': Lo(0, 0, .02), 'd:hammer': Lo(0, 0, .12)})
    A, B = (.16, .09, .7), (-.74, 0, 0)
    maul(u, [(4, body(.30, 0, .10, (-.10, .75, .55), hips=R(.06), spine=R(.16), chest=R(.10), head=R(-.14)), dict(R=(-.44, .0, 1.02), L=(.22, -.46, 1.12), fr=(.24, 0, 0), fl=(-.18, 0, 0))),
              (7, wind, dict(R=(-.12, -.06, 2.02), L=(.26, -.50, 1.30), fr=(.30, .22, .8), fl=(-.12, .30, .2))), (8, merge(wind, {'d:hammer': Lo(0, .2, -.3)}), dict(R=(-.12, .0, 2.04), L=(.26, -.50, 1.30), fr=(.30, .20, .8), fl=(-.30, .30, .0), go='snap')),
              (10, hit, dict(R=(-.14, -.98, .92), L=(.62, .02, 1.08), fr=A, fl=B, go='out')), (12, over, dict(R=(-.14, -.96, .70), L=(.64, .06, 1.02), fr=A, fl=B)), (14, hop, dict(R=(-.14, -.96, .78), L=(.62, .04, 1.05), fr=A, fl=B)), (17, over, dict(R=(-.14, -.96, .70), L=(.62, .04, 1.05), fr=A, fl=B, go='in')),
              (22, body(.16, 0, -.10, (.05, -.35, .95), hips=R(0, 0, .05), spine=R(.05)), dict(R=(-.46, -.46, 1.10), L=(.34, -.44, 1.22), fr=(.20, .03, .1), fl=(-.42, .06, -.1)))])

def act_attack2(u):
    # the great swing: hauled back as far as it will go, then let loose level across them; and it is too heavy to stop, so he goes round with it, cloak and mane and all, and comes up where he began
    s = lambda P, a: {**P, 'spin': Lo(a)}
    wind = body(.24, 0, .06, (-.35, .92, .18), (0, 0, -1.5), hips=R(.04, 0, -.60), spine=R(.08, 0, -.32), chest=R(.02, 0, -.40), head=R(-.04, 0, 1.10))
    hit = body(.24, 0, -.20, (-.10, -1, .06), (0, 0, .2), hips=R(.08, -.08, .20), spine=R(.12, -.05, .16), chest=R(.06, 0, .20), head=R(-.20, 0, -.30), hup=.05)
    swept = body(.16, 0, -.06, (.10, -1, .10), (0, 0, .4), hips=R(-.04, -.10, .20), spine=R(-.04, 0, .16), chest=R(-.06, 0, .20), head=R(-.06, 0, .30), hup=.06)
    maul(u, [(6, s(wind, 0), dict(R=(-.70, .28, 1.14), L=(.10, -.56, 1.16), fr=(.34, 0, 0), fl=(-.16, 0, 0))), (8, s(wind, -.12), dict(R=(-.70, .32, 1.13), L=(.08, -.56, 1.30), fr=(.34, 0, 0), fl=(-.20, .06, 0), go='snap')),
              (10, s(hit, .05), dict(R=(-.26, -.86, 1.24), L=(.62, -.10, 1.22), fr=(.24, .08, .6), fl=(-.46, 0, 0))), (12, s(hit, .30), dict(R=(-.20, -.90, 1.24), L=(.62, -.06, 1.22), fr=(.22, .10, .7), fl=(-.48, 0, 0), go='in')), (15, s(swept, 1.9), dict(R=(-.20, -.80, 1.32), L=(.62, .02, 1.26), fr=(.20, .10, .6), fl=(-.30, 0, 0))),
              (18, s(swept, 3.9), dict(R=(-.20, -.78, 1.38), L=(.62, .06, 1.28), fr=(.14, .16, .6), fl=(-.12, .0, 0))), (21, s(merge(swept, {'d:hammer': Lo(-.1, .2, .35)}), 5.55), dict(R=(-.28, -.68, 1.38), L=(.54, -.12, 1.28), fr=(.18, .06, .3), fl=(-.18, .03, 0))),
              (24, s(body(.18, 0, 0, (.10, .15, .95)), TAU), dict(R=(-.42, -.40, 1.18), L=(.28, -.46, 1.24), fr=(.24, 0, 0), fl=(-.24, 0, 0)))])

def act_ability(u):
    # Consecrate: he heaves the maul to the sky in both fists and hangs there on his toes under the swelling halo; then it goes down head first like a post, he on one knee behind it with his brow to the haft, and the light runs out over the ground
    n = 38
    low = body(.30, 0, .06, (-.30, -.55, -.60), (0, 0, -.6), hips=R(.14, 0, -.25), spine=R(.22, 0, -.15), chest=R(.14, 0, -.12), head=R(-.10, 0, .3))
    top = body(-.10, 0, .02, (.0, .10, 1), (0, 0, -.2), hips=R(-.06, 0, .10), spine=R(-.22, 0, .10), chest=R(-.24, 0, .14), head=R(-.34, 0, 0), halo=1.5, hup=.08)
    down = body(.44, 0, -.26, (.02, -.26, -1), (0, 0, -.3), burst=1.4, glory=.55, halo=1.3, hips=R(.16, 0, .10), spine=R(.24, 0, .08), chest=R(.20, 0, .12), head=R(.02, 0, -.05))
    pray = merge(down, {'head': R(.24), 'chest': R(.05), 'hips': Lo(0, 0, -.02)}); pray['burst'], pray['glory'], pray['halo'] = Sc(.6), {'l': (0, 0, 0), 's': (1.25,) * 3}, {'l': (0, 0, .06), 'r': (0, 0, 0), 's': (1.7,) * 3}
    knee, foot = (.44, .05, .95), (-.52, 0, 0); g = Lo(-.17)
    for P in (low, top, down, pray): P['gap'] = g
    first, last = body(gap=Lo(-.17), free=Lo(*LL), off=Lo(1)), body(gap=Lo(-.17), free=Lo(*LL), off=Lo(1))
    for P in (low, top, down, pray): P.update(free=Lo(*LL), off=Lo(0))
    k = lambda f, P, r, a, b, **q: (f, P, dict(R=r, fr=a, fl=b, **q))
    poles(u, n, [k(0, first, RR, FR, FL), k(6, low, (-.34, -.18, .92), (.24, 0, 0), (-.20, 0, 0)), k(12, top, (-.10, -.22, 2.02), (.16, .07, .6), (-.10, .06, .5)), k(18, merge(top, {'hips': Lo(0, .02, .03), 'halo': Lo(0, 0, .03)}), (-.10, -.19, 2.06), (.16, .10, .75), (-.10, .09, .65), go='snap'),
        k(21, down, (-.05, -.90, 1.04), knee, foot, go='out'), k(23, merge(down, {'hips': Lo(0, 0, .03), 'glory': Lo(0, 0, .0)}), (-.05, -.90, 1.07), knee, foot), k(29, pray, (-.05, -.90, 1.04), knee, foot), k(30, merge(pray, {}), (-.05, -.90, 1.04), knee, foot),
        k(34, body(.16, 0, -.10, (.05, -.45, .9), gap=g, free=Lo(*LL), off=Lo(1)), (-.40, -.44, 1.12), (.24, .05, .2), (-.34, .04, 0)), k(n, last, RR, FR, FL)], 'hammer', GP, CL,
        after=lambda f, P: {**P, **({'burst': Sc(.01), 'glory': {'l': (0, 0, -.08), 's': (.01,) * 3}} if not 19 <= f <= 30 else {})})

def act_die(u):
    # felled like an oak: the blow bends him back over his heels, arms wide, and he goes down on his back his whole length; the maul lands on its head, stands a moment and keels over, and the halo, jolted off, rings itself out on the ground like a dropped coin
    n = 48
    def b(drop, hy, hips, spine, chest, head, cR, cL, cw=1., fol=0., cape=.06):
        P = body(drop, 0, hy, sh=(0, 0, 0)); del P['aims'], P['hold:shield']; P.update({'hips': {'l': (0, hy, -drop), 'r': hips}, 'spine': R(*spine), 'chest': R(*chest), 'head': R(*head), 'cape': R(cape), 'c_R': Lo(*cR), 'c_L': Lo(*cL), 'cw': Lo(cw, cw, 0), 'follow': Lo(fol)}); return P
    k0 = body(c_R=Lo(-.5, -.2, .2), c_L=Lo(.5, -.2, .2), cw=Lo(0), follow=Lo(0)); del k0['aims'], k0['hold:shield']
    hit = b(-.10, .22, (-.24, 0, .05), (-.34, 0, .05), (-.34, 0, .05), (-.55, 0, .1), (-.66, .10, .26), (.66, .10, .20))
    reel = b(.08, .42, (-.34, 0, -.05), (-.10, 0, 0), (-.06, 0, 0), (.20, 0, .1), (-.62, -.22, .20), (.62, -.24, .10), fol=.3)
    flat = b(.80, .62, (-1.50, 0, .0), (.0, 0, 0), (.02, 0, 0), (.10, 0, .5), (-.70, -.02, .30), (.70, .00, .16), fol=1., cape=-.05)
    bnc = merge(flat, {'hips': {'l': (0, 0, .10), 'r': (.08, 0, 0)}, 'head': R(-.2)})
    k = lambda f, P, r, l, **q: (f, P, dict(R=RR, L=LL, fr=r, fl=l, **q))
    poles(u, n, [k(0, k0, FR, FL, go='snap'), k(3, hit, (.10, .10, -.4), (-.34, .22, -.6)), k(6, merge(hit, {'hips': Lo(0, .08, -.04)}), (.40, .03, -.2), (-.20, .20, -.5)), k(12, reel, (.44, 0, -.3), (.10, .02, -.4), go='in'), k(21, flat, (.04, .0, .5), (-.02, .0, .4)), k(24, bnc, (.0, -.10, .3), (-.04, -.16, .2)), k(27, flat, (.04, .0, .5), (-.02, .0, .4)), k(n, flat, (.04, .0, .5), (-.02, .0, .4))],
        'hammer', GP, [c[:4] + ((.02 if 'cape' in c[0] else .5),) for c in CL])
    up = V((-.30, -.80, .0)); X = (1, 0, 0)
    toss(u, n, [('hammer', 2, 16, tuple(up + V((0, 0, 1.14))), (PI, 0, 0), .55, (X, 0), 0)], hop=4)
    for f in range(17, n + 1):       # it stands on its head, thinks about it, and falls to the camera's side
        a = 1.38 * ease_in(clamp((f - 21) / 9), 2.2) - .10 * bump(f, 30, 35) + .04 * math.sin(f * 1.6) * bump(f, 16, 22); place(u, f, 'hammer', up + V((-1.02 * math.sin(a), 0, .12 + 1.02 * math.cos(a))), Euler((0, a, 0)).to_matrix().to_4x4().__matmul__(Euler((PI, 0, 0)).to_matrix().to_4x4()).to_euler())
    c = V((-.78, .42, 0)); r0 = .30
    toss(u, n, [('halo', 2, 15, (c.x, c.y, r0), (0, 0, .2), .70, (X, 1), .14)], hop=5)
    for f in range(21, n + 1):       # and the halo spins down like a coin
        s = clamp((f - 21) / 19); tilt = PI / 2 * smooth(0, 1, s) if s < 1 else PI / 2; place(u, f, 'halo', c + V((0, 0, .03 + r0 * math.cos(tilt))), (tilt, 0, .2 + 14 * s))
