"""Fallen Lancer: an angel who fell and won't believe it. Every third step he beats his wings and for a moment it nearly works; he strikes out of that moment, and drops back out of it, heavier each time."""
import os; exec(open(os.path.join(os.path.dirname(__file__), '_human.py')).read(), globals())
GP = tuple(H['lance'] - H['hand_R']); FR, FL = (.20, 0, 0), (-.24, 0, 0); RR = (-.36, -.26, 1.08); RD = (.12, -.62, .80); LL = (.30, -.44, 1.12); SH = (0, 0, -1.0)

def fly(open_=0., up=0., mid=0., tip=0., midup=0.):
    """The wings: open_ spreads them from their folded rest, up lifts them, mid and tip unfold the outer parts."""
    return {'wing_R': R(0, .08 + up, -.55 + open_), 'wing_L': R(0, -.08 - up, .55 - open_), 'wmid_R': R(0, -.1 + midup, -.5 + mid), 'wmid_L': R(0, .1 - midup, .5 - mid), 'wtip_R': R(0, -.15, -.35 + tip), 'wtip_L': R(0, .15, .35 - tip)}
def body(drop=.12, hx=0., hy=0., d=RD, sh=SH, w=(0, 0, 0, 0), halo=1., hal=(0, 0, 0), emb=.01, **kw):
    P = merge({'hips': {'l': (hx, hy, -drop), 'r': (.08, 0, -.12)}, 'spine': R(.08, 0, -.08), 'chest': R(.06, 0, -.10), 'head': R(-.20, 0, .30), 'tab_F': R(.05), 'tab_B': R(.08), 'tail': R(.1), 'tail2': R(.05), 'tail3': R(-.1), 'pennon': R(), 'embers': Sc(emb),
               'halo': {'l': hal, 'r': (0, 0, 0), 's': (halo,) * 3}, 'd:lance': D(*d), 'hold:shield': Lo(.10, 0, 0)}, fly(*w), kw)
    P['aims'] = {'shield': sh}; return P

def round_f(u, n, at):
    got = {}; hold(u, None)
    for f in range(n): got[f] = led(u, at(f), 'lance', GP)
    u.old['bake_action'](u, lambda f: got[f % n], n, SPRINGS, loop=True)
def strike(u, n, keys, first=None, last=None, after=None):
    """play(), then the old script's springs over it (wingtips, tail, half cloak, pennon)."""
    a = dict(R=RR, L=LL, fr=FR, fl=FL, go='snap' if n > 40 else None); got = {}; key = u.key
    def grab_(f, P): got[f] = P
    u.key = grab_
    try: steady(u, lambda: kit.play(u, n, [(0, first or body(), a)] + keys + ([] if last else [(n, body(), a)]), (), lambda f, P: led(u, (after(f, P) or P) if after else P, 'lance', GP)))
    finally: del u.key
    u.old['bake_action'](u, lambda f: got[f], n, SPRINGS)

def act_idle(u):
    # he stands badly, one hoof to the other, tail lashing; then he looks up, opens the wings, trembles on the tips of his hooves to be off; nothing comes of it, and they sink again
    n = 84
    def at(f):
        t = TAU * f / n; b = math.sin(3 * t); s = math.sin(t); up = smooth(30, 42, f) * (1 - smooth(54, 62, f)); q = math.sin(TAU * f / 4) * bump(f, 40, 56); sag = bump(f, 58, 74)
        P = body(.12 + .028 * b * (1 - up) - .11 * up + .07 * sag, .05 * s, .03 * up, tuple(V(RD) + V((.02 * s, .30 * up, .30 * up + .05 * b))), (0, .04 * b, -1.0 + .3 * up), w=(.24 * up + .04 * b, .78 * up + .07 * b - .30 * sag + .07 * q, .42 * up - .1 * sag, .40 * up, .16 * up), hal=(0, 0, .03 * b + .05 * up),
            hips=R(-.06 * up + .04 * sag, .04 * s, .05 * s), spine=R(-.02 * b - .12 * up + .08 * sag), chest=R(-.05 * b - .14 * up + .10 * sag, 0, .08 * s), head=R(.03 * b - .34 * up + .30 * sag, .08 * s, .22 * s * (1 - up) - .20 * up), tail=R(.05 * b, 0, .45 * math.sin(2 * t)), tail2=R(0, 0, .4 * math.sin(2 * t - .8)), tail3=R(0, 0, .4 * math.sin(2 * t - 1.6)), pennon=R(0, 0, .25 * math.sin(4 * t)))
        P = plant(u, P, (FR[0], .05 * up, .45 * up), (FL[0], .05 * up, .45 * up))
        return hold(u, P, right=V(RR) + V((0, -.02 * up, .03 * b + .14 * up)), left=V(LL) + V((.14, .16, .04)) * up + V((0, 0, .03 * b)), grip=GP)
    round_f(u, n, at)

def act_walk(u):
    # two hoofbeats and a wingbeat: he runs, throws himself up, hangs on the wings with his legs drawn under him and the lance out ahead, and comes down again, every time
    n = 20; S = 2.708 * n / 24
    def at(f):
        ph = (f / n + .1) % 1.; up = cyc(ph, (0, -.10), (.14, -.20), (.34, -.16), (.56, .06), (.74, .26), (.90, .12)); land = cyc(ph, (0, .3), (.14, 1), (.36, .5), (.6, -.3), (.8, -.5)); beat = cyc(ph, (.02, .60), (.18, .78), (.42, .62), (.60, -.35), (.74, -.50), (.88, .10)); op = cyc(ph, (0, .55), (.3, .75), (.55, .62), (.72, .20), (.88, .35)); tw = cyc(ph, (0, -.14), (.33, .16), (.7, 0), (.9, -.12))
        P = body(-up, 0, -.05, (.10, -.88 + .06 * land, .46 - .20 * land), (0, 0, -1.0), w=(op, beat, .3 + .4 * max(0, beat), .3 * max(0, beat)), hal=(0, .04, -.05 * land),
            hips=R(.20 - .12 * (up > 0) * up / .26, 0, tw), spine=R(.14 + .10 * land, 0, -tw * .6), chest=R(.08 + .08 * land, 0, -tw * .7), head=R(-.24 - .10 * land, 0, -.10 + .4 * tw), tail=R(-.35 + .2 * land), tail2=R(-.1), tab_F=R(-.3 * (1 - land)), tab_B=R(.3), pennon=R(0, 0, -.2))
        P = plant(u, P, step(ph - .30, S, .27, .20, .8, .15, tuck=.30, ahead=.02), step(ph, S, .29, .30, .7, .2, tuck=.16, ahead=.04))
        return hold(u, P, right=(-.36, -.30, 1.12 + up - .05 * land), left=(.30, -.46 + .05 * land, 1.14 + up + .03 * land), grip=GP)
    round_f(u, n, at)

HIT = HIT2 = 11; NA = 30
def act_attack(u):
    # the wings go up, the lance comes back under his arm; one beat, both wings slammed down, and it throws all of him forward behind the point
    wind = body(.22, 0, .16, (.12, -1, .12), (0, 0, -.8), w=(.28, .85, .45, .45, .15), hips=R(.02, 0, -.34), spine=R(-.04, 0, -.20), chest=R(-.06, 0, -.24), head=R(-.10, 0, .78))
    hit = body(.10, 0, -.62, (.0, -1, -.06), (.2, 0, .2), w=(.10, -.75, -.10, -.20), hips=R(.42, 0, .26), spine=R(.22, 0, .20), chest=R(.16, 0, .24), head=R(-.62, 0, -.62), tail=R(-.5), tab_B=R(.5))
    over = merge(hit, {'hips': {'l': (0, -.05, -.08), 'r': (-.04, 0, 0)}}); down = body(.30, 0, -.52, (.02, -1, -.14), (.1, 0, -.1), w=(.05, -.40, 0, 0), hips=R(.24, 0, .20), spine=R(.22, 0, .14), chest=R(.18, 0, .18), head=R(-.44, 0, -.46))
    strike(u, NA, [(3, body(.24, 0, .06, (.12, -.85, .45), w=(.25, .25, .3, .2), head=R(-.04)), dict(R=(-.42, -.02, 1.06), L=LL, fr=(.22, 0, 0), fl=(-.22, 0, 0))), (7.5, wind, dict(R=(-.44, .36, 1.14), L=(.26, -.46, 1.20), fr=(.34, 0, 0), fl=(-.14, 0, 0))), (9, merge(wind, {'hips': Lo(0, .02, -.04)}), dict(R=(-.44, .40, 1.14), L=(.26, -.46, 1.20), fr=(.34, 0, .1), fl=(-.26, .16, -.1), go='snap')),
              (11, hit, dict(R=(-.22, -1.18, 1.16), L=(.66, -.30, 1.10), fr=(.20, .34, 1.1), fl=(-.98, .10, -.1), go='out')), (13, over, dict(R=(-.20, -1.24, 1.12), L=(.68, -.26, 1.08), fr=(.14, .26, 1.0), fl=(-.92, 0, 0))), (16, down, dict(R=(-.22, -1.12, 1.00), L=(.62, -.30, 1.06), fr=(-.02, .10, .7), fl=(-.86, 0, 0))), (18, down, dict(R=(-.22, -1.10, 1.00), L=(.60, -.32, 1.06), fr=(-.02, .10, .7), fl=(-.86, 0, 0), go='in')),
              (24, body(.18, 0, -.16, (.10, -.80, .55), w=(.15, .10, .1, .1)), dict(R=(-.34, -.42, 1.08), L=(.36, -.44, 1.12), fr=(.10, .06, .1), fl=(-.46, .06, -.1)))])

def act_attack2(u):
    # the stoop: he leaps, and for a heartbeat he is an angel again, high over them on open wings with the lance turned down; then he falls on it
    high = body(-.42, 0, -.02, (.10, -.72, -.62), (0, 0, -.6), w=(.34, .95, .50, .50, .20), hips=R(-.10, 0, -.16), spine=R(-.20, 0, -.12), chest=R(-.20, 0, -.14), head=R(.28, 0, .34), tail=R(.4), hal=(0, 0, .08))
    hit = body(.30, 0, -.42, (.06, -.72, -.66), (.1, 0, .1), w=(.35, .95, .35, .30, .1), hips=R(.24, 0, .16), spine=R(.34, 0, .10), chest=R(.28, 0, .14), head=R(-.46, 0, -.22), tab_B=R(.4), hal=(0, 0, .10))
    stay = merge(hit, {'hips': Lo(0, .02, -.08)}); fold = merge(stay, {**{k: R(*(-V(v['r']) * .55)) for k, v in fly(.35, .95, .35, .30, .1).items() if k[:5] == 'wing_'}})
    A, B = (.30, .10, .8), (-.70, 0, 0)
    strike(u, NA, [(3, body(.34, 0, .02, (.10, -.70, .30), w=(.45, .60, .4, .3), spine=R(.12), head=R(-.10)), dict(R=(-.40, -.12, 1.02), L=(.30, -.40, 1.00), fr=(.20, 0, 0), fl=(-.20, 0, 0))), (6, merge(high, {'hips': Lo(0, 0, -.12), 'wing_R': R(0, -1.3, 0), 'wing_L': R(0, 1.3, 0)}), dict(R=(-.30, -.12, 1.86), L=(.36, -.44, 1.44), fr=(.24, .26, .9), fl=(-.06, .40, .6))),
              (8, high, dict(R=(-.26, -.08, 2.14), L=(.38, -.44, 1.60), fr=(.30, .44, .9), fl=(-.12, .56, .5))), (9, merge(high, {'hips': Lo(0, -.04, .02)}), dict(R=(-.26, -.08, 2.20), L=(.38, -.44, 1.60), fr=(.30, .42, .9), fl=(-.24, .54, .3), go='snap')),
              (11, hit, dict(R=(-.20, -.92, 1.14), L=(.62, -.20, 1.12), fr=A, fl=B, go='out')), (13, stay, dict(R=(-.20, -.94, 1.02), L=(.62, -.20, 1.04), fr=A, fl=B)), (18, fold, dict(R=(-.20, -.93, 1.02), L=(.58, -.24, 1.04), fr=A, fl=B, go='in')),
              (24, body(.18, 0, -.12, (.10, -.75, .40), w=(.1, .05, 0, 0)), dict(R=(-.34, -.42, 1.08), L=(.36, -.44, 1.10), fr=(.22, .03, .1), fl=(-.42, .05, -.1)))])

def act_ability(u):
    # the Chain hook: out it goes at once, off the shield arm, with a crack of the wings; it bites and nearly has him off his hooves; he stamps the lance into the ground, leans back on it and hauls, wings beating, once, twice, till what he caught lies in front of him
    n = 34; up = (.05, .10, 1)
    back = body(.10, 0, .12, (.08, -.20, 1), (0, 0, -.2), w=(.45, .60, .4, .3), hips=R(-.04, 0, .30), spine=R(-.08, 0, .20), chest=R(-.10, 0, .30), head=R(-.05, 0, -.60))
    cast = body(.16, 0, -.34, (.04, .12, 1), (0, .5, -1.5), w=(.20, -.55, .1, 0), hips=R(.20, 0, -.40), spine=R(.18, 0, -.20), chest=R(.14, 0, -.32), head=R(-.40, 0, .86))
    bite = body(.10, 0, -.44, up, (0, .4, -1.5), w=(.35, .10, .3, .2), hips=R(.28, 0, -.46), spine=R(.20, 0, -.22), chest=R(.18, 0, -.34), head=R(-.46, 0, .96))
    def haul(k, drop, beat, **q): return merge(body(drop, 0, .10 + .24 * k, (.05, .10 + .22 * k, 1), (0, .2, -1.1 + .5 * k), w=(.24, beat, .3, .3), hips=R(-.10 - .14 * k, 0, -.20 + .50 * k), spine=R(-.06 - .12 * k, 0, -.08 + .22 * k), chest=R(-.04 - .12 * k, 0, -.12 + .34 * k), head=R(-.04 + .12 * k, 0, .42 - 1.02 * k)), q)
    done = body(.14, 0, .14, (.04, -.30, 1), (0, 0, -.5), w=(.20, .80, .4, .4, .15), hips=R(-.10, 0, .10), spine=R(-.14, 0, .05), chest=R(-.18, 0, .10), head=R(.18, 0, -.10))
    A, B = (.26, 0, 0), (-.52, 0, 0); G_ = (-.40, -.22, 1.12)
    strike(u, n, [(2, back, dict(R=(-.40, -.20, 1.16), L=(.60, .34, 1.52), fr=(.24, 0, 0), fl=(-.22, .10, -.1), go='snap')), (4, cast, dict(R=(-.42, -.16, 1.10), L=(.16, -1.02, 1.52), fr=(.24, .05, .4), fl=(-.62, 0, 0))), (6, bite, dict(R=G_, L=(.14, -1.12, 1.44), fr=(.22, .08, .6), fl=(-.62, 0, 0), go='in')),
              (9, haul(.55, .30, -.30), dict(R=G_, L=(.40, -.18, 1.20), fr=A, fl=B)), (11, haul(.1, .22, .85), dict(R=G_, L=(.22, -.66, 1.30), fr=A, fl=B)), (16, haul(1., .38, -.45), dict(R=G_, L=(.56, .30, 1.10), fr=A, fl=B)), (18, haul(.9, .34, -.2), dict(R=G_, L=(.56, .28, 1.10), fr=A, fl=B)),
              (22, done, dict(R=(-.38, -.26, 1.24), L=(.62, -.06, 1.26), fr=(.22, 0, 0), fl=(-.36, 0, 0))), (26, done, dict(R=(-.38, -.26, 1.24), L=(.60, -.08, 1.26), fr=(.22, 0, 0), fl=(-.36, 0, 0)))])

def act_die(u):
    # the blow knocks him into the air and the wings, by themselves, catch him: two beats, three, he hangs there with his hooves off the ground; then the halo goes out, and he falls the second time, on his face, the wings coming down over him
    n = 54
    def b(z, hy, pitch, spine, head, cR, cL, w, cw=1., fol=0., halo=1., emb=.01, yaw=0., hal=(0, 0, 0)):
        P = body(-z, 0, hy, w=w, halo=halo, emb=emb, hal=hal); del P['aims'], P['hold:shield']; P.update({'hips': {'l': (0, hy, z), 'r': (pitch, 0, yaw)}, 'spine': R(spine), 'chest': R(spine), 'head': R(*head), 'c_R': Lo(*cR), 'c_L': Lo(*cL), 'cw': Lo(cw, cw, 0), 'follow': Lo(fol)}); return P
    k0 = body(c_R=Lo(-.5, -.2, .1), c_L=Lo(.5, -.2, .1), cw=Lo(0), follow=Lo(0)); del k0['aims'], k0['hold:shield']
    aR, aL = (-.68, -.02, .16), (.68, -.02, .10)
    hit = b(.14, .22, -.35, -.22, (-.45, 0, .1), aR, aL, (.30, .95, .4, .4, .1), fol=.6)
    h1 = b(.24, .34, -.20, -.08, (.30, 0, -.1), (-.62, -.10, -.20), (.62, -.10, -.24), (.25, -.65, .1, 0), fol=.8, hal=(0, .02, .06))
    h2 = b(.36, .36, -.24, -.12, (-.30, .0, .1), (-.66, .0, -.05), (.66, .0, -.10), (.30, .95, .5, .4, .2), fol=.8, hal=(0, .02, .08))
    h3 = b(.40, .34, -.05, .02, (.20, .1, .2), (-.60, -.12, -.22), (.60, -.12, -.28), (.30, -.40, .1, 0), fol=.8, halo=.7)
    out = b(.30, .30, .40, .16, (.55, .1, .1), (-.55, -.25, -.10), (.55, -.25, -.16), (.30, .40, .0, -.1), fol=.9, halo=.01)
    flat = b(-.78, .12, 1.50, .03, (-.30, 0, .7), (-.62, -.10, .34), (.66, -.06, .06), (.95, .22, .35, .3), fol=1., halo=.01, emb=1.2)
    flop = b(-.78, .12, 1.50, .03, (-.30, 0, .7), (-.62, -.10, .34), (.66, -.06, .06), (1.12, .06, .42, .32), fol=1., halo=.01, emb=.01); flop['embers'] = {'l': (0, 0, .5), 's': (.01,) * 3}
    bnc = merge(flat, {'hips': {'l': (0, .02, .11), 'r': (-.09, 0, 0)}, 'head': R(.25), 'embers': Lo(0, 0, .15)})
    for P in (flat, bnc): P['wing_R'] = R(0, .35, .20); P['wing_L'] = R(0, -.35, -.20)
    k = lambda f, P, r, l, **q: (f, P, dict(R=RR, L=LL, fr=r, fl=l, **q))
    da, db = (.06, .06, .7), (-.10, .10, .8); X, Y = (.02, -.04, 1.2), (.06, .02, 1.3)
    strike(u, n, [k(3, hit, (.05, .10, .2), (-.28, .16, .1)), k(8, h1, da, db), k(12, h2, (.10, .02, .5), (-.02, .06, .6)), k(17, h3, da, db), k(20, out, (.10, .05, .7), (-.02, .10, .8), go='in'), k(27, flat, X, Y), k(30, bnc, (.02, .06, 1.1), (.06, .12, 1.2)), k(33, flat, X, Y), k(39, flop, X, Y), k(n, flop, X, Y)], first=k0, last=True)
    toss(u, n, [('lance', 2, 21, (-.78, -.20, .10), (PI / 2, 0, -.12), 1.05, ((.25, 0, 1), 1.), .14)], hop=6)
