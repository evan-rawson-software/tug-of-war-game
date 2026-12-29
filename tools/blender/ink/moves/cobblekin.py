"""Cobblekin: a scrapper of loose stones whose fists are heavier than he is. He gallops on his knuckles, throws himself after his own punches, rattles at every stop, and bursts back into stones."""
exec(open(os.path.join(os.path.dirname(__file__), '_clock.py')).read(), globals())
CLO = [hang('sash', (0, .16, -.74), .75, k=.22, damp=.28, grav=.3, floor=.05), hang('tab', (0, -.05, -.34), .35, k=.3, damp=.28, grav=.4)]
NOD = [spring('head', 0, [('chest', 'r', 0, 1.), ('body', 'l', 2, 3.)], gain=.4, hz=4.5, zeta=.2, lim=.35)]
A0R, A0L = (-.02, -.12, .03, -.3), (.02, -.12, .03, -.3); FR, FL = (-.02, .05, 0), (.02, -.05, 0)
def pose(drop=.02, aR=A0R, aL=A0L, fR=FR, fL=FL, x=0., y=0., turn=(.05, 0, 0), chest=(.05, 0, 0), head=(-.06, 0, 0), pop=0., **kw):
    return merge({'body': {'l': (x, y, -drop), 'r': turn}, 'chest': R(*chest), 'head': {'r': head, 'l': (0, 0, pop)}}, limbs(aR=aR, aL=aL, fR=fR, fL=fL), kw)
def wound(n, k, rattle=()):
    """The key's turns, and the frames at which every stone of him rattles."""
    def go(f, P):
        q = sum(quiver((f - a) / 24, 7., 7.) - (1. if f == a else 0.) for a in rattle) * .09; return merge(P, {'key': R(0, TAU * tick(f, n, k), 0), 'chest': R(0, q, .4 * q), 'head': R(0, -1.4 * q, 0)})
    return go

def act_idle(u):
    # he sits on his fists, sinks and rises with the works; knocks his knuckles together; then the head won't sit right: it hops off, turns, drops back in, and everything rattles
    n = 78
    K = [(0, pose()), (9, pose(.055, chest=(.14, 0, .05), head=(-.02, 0, .10), x=.02), dict(d=5)), (18, pose(.0, chest=(-.04, 0, 0))), (23, pose(.03, (-.10, -.24, .36, -1.4, 0, .5), (.10, -.24, .36, -1.4, 0, -.5), chest=(-.06, 0, 0), head=(-.12, 0, 0))), (27, pose(.0, (.24, -.32, .30, -1.4, 0, .3), (-.24, -.32, .30, -1.4, 0, -.3), chest=(.08, 0, 0)), dict(d=2, z=.7)),
         (31, pose(.03, (-.06, -.26, .34, -1.4, 0, .5), (.06, -.26, .34, -1.4, 0, -.5), chest=(-.04, 0, 0)), dict(d=2)), (35, pose(.0, (.24, -.32, .30, -1.4, 0, .3), (-.24, -.32, .30, -1.4, 0, -.3), chest=(.08, 0, 0)), dict(d=2, z=.7)), (43, pose(.05, chest=(.10, 0, -.10), head=(.0, .15, -.45), x=-.03), dict(d=4)),
         (52, pose(.02, chest=(-.04, 0, 0), pop=.20, head=(-.05, .10, -.45)), dict(d=2.5)), (57, pose(.02, chest=(-.04, 0, 0), pop=.20, head=(-.05, 0, .55)), dict(d=3)), (61, pose(.09, chest=(.14, 0, 0), head=(.05, 0, .0)), dict(d=1.8, z=.6)), (70, pose(.0, chest=(-.02, 0, 0)), dict(d=4))]
    clockwork(u, n, K, True, NOD, CLO, wound(n, 6, (27, 35, 61)))

def act_walk(u):
    # a gallop on four: both fists down ahead, one a beat before the other, he swings through between them, lands on his little feet and is off the ground again
    global GEARS
    n = 14; S_ = 2.29 * n / 24; old = GEARS; hd = .40; r = S_ * hd / 2
    def fist_(ph, s):       # where a hand is, from its rest place, in the unit's frame
        ph %= 1.
        if ph < hd: y, z, p = -.24 - r + 2 * r * ph / hd, -.155, -.25 + .55 * ph / hd
        else: q = (ph - hd) / (1 - hd); e = q * q * (3 - 2 * q); y, z, p = -.24 + r - 2 * r * e - .28 * bump(q, .35, 1), -.155 + .80 * math.sin(PI * q ** .9), .3 - 2.0 * bump(q, 0, 1) - .55 * q
        return (s * (.02 + .10 * bump(ph, hd, 1)), y, z, p, 0, 0)
    def at(f):
        ph = (f + 3) / n % 1.; t = TAU * ph
        up = cyc(ph, (.02, -.16), (.24, .02), (.46, -.12), (.58, -.16), (.80, .24)); pit = cyc(ph, (.0, .78), (.22, .42), (.46, -.16), (.60, .05), (.82, .52)); hit = cyc(ph, (.0, 0), (.08, 1), (.3, 0), (.50, .8), (.7, 0)); lead = math.sin(t)
        P = pose(-up, fist_(ph, -1), fist_(ph - .10, 1), x=.03 * math.sin(t + .5), y=.02 - .13 * math.sin(TAU * (ph - .55)), turn=(pit, .05 * lead, .16 * math.cos(t)), chest=(.34 + .10 * hit - .3 * bump(ph, .5, .95), 0, .10 * math.cos(t)), head=(-.55 - .5 * pit + .30 * hit, 0, -.2 * math.cos(t)), pop=.05 * hit, key=R(0, TAU * tick(f, n, 3), 0), sash=R(.25))
        P.update(feet_((-.02, *step(ph - .40, S_, .29, .13, .6, .35, tuck=.10), 0), (.02, *step(ph - .33, S_, .29, .13, .6, .35, tuck=.10), 0))); return P
    GEARS = type(old)(U.BONES, {**old.chains, 'aR': (*old.chains['aR'][:4], 'root'), 'aL': (*old.chains['aL'][:4], 'root')})
    try: run(u, n, at, True, NOD, CLO)
    finally: GEARS = old

HIT, HIT2 = 9, 9
def act_attack(u):
    # crouch, and up: he heaves both boulders over his head and they take him off the ground with them; he comes down behind them, feet flying out
    n = 24
    crouch = pose(.13, (.02, .16, .02, .4), (-.02, .16, .02, .4), y=.05, turn=(.25, 0, 0), chest=(.25, 0, 0), head=(-.45, 0, 0))
    up = pose(-.44, (.14, .02, .98, -2.9), (-.14, .02, .98, -2.9), (-.04, .16, .46, .9), (.04, .10, .42, .8), y=-.10, turn=(-.25, 0, 0), chest=(-.35, 0, 0), head=(.25, 0, 0), pop=.08)
    slam = pose(.12, (.30, -.46, .02, -.5), (-.30, -.46, .02, -.5), (-.08, .16, .10, .9), (.08, .10, .06, .8), y=-.34, turn=(.50, 0, 0), chest=(.50, 0, 0), head=(-.75, 0, 0), sash=R(-.3))
    sit = pose(.12, (.26, -.44, .06, -.5), (-.26, -.44, .06, -.5), (-.06, .05, 0), (.06, -.10, 0), y=-.28, turn=(.34, 0, 0), chest=(.40, 0, 0), head=(-.55, 0, 0), sash=R(-.2))
    clockwork(u, n, [(0, pose()), (3, crouch, dict(d=2.5)), (6.2, up, dict(d=2.8, z=1.4)), (HIT, slam, dict(d=1.9, z=.8)), (14, sit, dict(d=3)), (20, pose(.05, y=-.08), dict(d=4)), (n, pose(), dict(d=3, z=1.5))], False, NOD, CLO, wound(n, 4, (HIT, )))

def act_attack2(u):
    # the windmill: the right fist is spun up round its shoulder, once, twice, faster, until it goes off and drags the rest of him along behind it
    n = 24; SHO = V((-.40, 0, .92)) - V(U.H['hand_R'])
    lean = pose(.07, aL=(.04, -.30, .30, -1.2), fR=(-.04, .16, 0), fL=(.04, -.14, 0), y=.08, turn=(-.10, 0, -.22), chest=(-.12, 0, -.40), head=(.05, 0, .60))
    punch = pose(.03, (.10, -.74, .46, -1.55, 0, 0), (.14, .34, .40, .9), (-.02, .20, .20, .9), (.05, -.40, 0), y=-.46, turn=(.34, 0, .02), chest=(.20, 0, .12), head=(-.45, 0, -.10), pop=.08)
    after_ = pose(.09, (.14, -.70, .26, -1.4, 0, 0), (.14, .34, .34, .7), (-.02, -.08, 0), (.05, -.38, 0), y=-.44, turn=(.32, .05, .06), chest=(.26, 0, .16), head=(-.45, 0, -.15))
    def mill(f, P):
        w = smooth(0, 2.5, f) * (1 - smooth(HIT2 - 1.6, HIT2, f)); P = wound(n, 5, (HIT2,))(f, P)
        if w > 0:
            a = -.2 + 1.86 * TAU * (clamp(f / 8.) ** 1.45); c = SHO + V((-.17, -.05 - .50 * math.sin(a), -.50 * math.cos(a) + .04)); d = P['ik:aR']; P['ik:aR'] = {'l': tuple(V(d['l']).lerp(c, w)), 'r': (mix(d['r'][0], -((a + PI) % TAU - PI), w), *d['r'][1:])}
        return P
    clockwork(u, n, [(0, pose()), (4, lean, dict(d=4)), (HIT2, punch, dict(d=2.2, z=.85)), (13, after_, dict(d=3)), (20, pose(.05, y=-.10, fL=(.03, -.12, 0)), dict(d=4)), (n, pose(), dict(d=3, z=1.5))], False, NOD, CLO, mill)

def burst(P, prog, high=.3, spin=1., wide=0.):
    """Every stone on its own way between its place in the solved pose P (prog 0) and the heap (1), over a hop of its own (high, and that far out: wide), tumbling. prog(bone name, k) -> 0..1."""
    from mathutils import Euler, Matrix
    out, W = {}, {}
    for i, (b, (par, h)) in enumerate(GEARS.B.items()):
        d = P.get(b, {}); L0 = Matrix.Translation(d.get('l', (0, 0, 0))) @ Euler(d.get('r', (0, 0, 0)), 'XYZ').to_matrix().to_4x4(); base = W[par] @ Matrix.Translation(GEARS.H[b] - GEARS.H[par]) if par else Matrix.Translation(GEARS.H[b])
        if b in PILE:
            k = clamp(prog(b)); M0 = GEARS.fk(P, b); pos, rot = PILE[b]; hop = high * (.7 + .6 * ((i * 37) % 10) / 10); p = M0.to_translation().lerp(V(pos), k) + (V((pos[0], pos[1], 0)).normalized() * wide + V((0, 0, hop))) * 4 * k * (1 - k)
            q = M0.to_3x3().normalized().to_quaternion().slerp(Euler(rot, 'XYZ').to_quaternion(), k); tw = Matrix.Rotation(TAU * spin * k * (1 if i % 2 else -1), 3, V((1, .4 * (i % 3 - 1), .3)).normalized()); M = Matrix.Translation(p) @ (q.to_matrix() @ tw).to_4x4(); L = base.inverted() @ M
            out[b] = {'l': tuple(L.to_translation()), 'r': tuple(L.to_euler('XYZ'))}; W[b] = M
        else: out[b] = d; W[b] = base @ L0
    return out

ABILITY_HIT = 10
def act_ability(u):
    # out of the heap: feet, legs, trunk jump into place one on the other, the fists fly in with a clack, the head comes down last from high up; a hop for joy and a rattle
    n = 22
    def solved(f, P): return burst(P, lambda b: 1 - smooth(0, 1, (f - .5 - 9.5 * ORDER[b.split('_')[0]]) / 4.2), .55 if f > 0 else 0, 1., .22) if f < 11 else P
    clockwork(u, n, [(0, pose(.06, chest=(.1, 0, 0))), (9, pose(.0), dict(d=4)), (11.5, pose(.12, (-.04, -.10, -.04), (.04, -.10, -.04), chest=(.22, 0, 0), head=(.1, 0, 0)), dict(d=2, z=.8)), (15, pose(-.26, (-.12, -.10, .80, -2.4, -.3), (.12, -.10, .80, -2.4, .3), (-.05, .05, .24, .5), (.05, .0, .24, .5), chest=(-.20, 0, 0), head=(-.25, 0, 0), pop=.07), dict(d=2.5)), (18.5, pose(.09, chest=(.15, 0, 0)), dict(d=2.2, z=.8)), (n, pose(), dict(d=3, z=1.5))],
              False, (), (), wound(n, 5, (11, 18)), solved=solved)

def act_die(u):
    # one blow and there is no more Cobblekin: he goes up in stones, they come down all round with a bounce, and the head last, on the top of the heap
    n = 44
    hit = pose(-.10, (-.16, .0, .46, -.8, -.4), (.16, .0, .46, -.8, .4), (-.06, -.05, .10, -.4), (.06, -.14, .14, -.4), y=.12, turn=(-.35, 0, .15), chest=(-.35, 0, .2), head=(-.45, .2, .4), pop=.16)
    def solved(f, P):
        if f < 2: return P
        late = lambda b: 5. if b == 'head' else 1.5 * (len(b) % 3); k = lambda b: ((f - 2) / (13. + late(b))); Q = burst(P, lambda b: k(b) ** .92 if k(b) > 0 else 0., .78, 1., .42)
        for b in PILE:       # each its little bounce
            a = 2 + 13. + late(b); h = (.13 if b in ('head', 'hand_R', 'hand_L') else .07) * bump(f, a, a + 6)
            if h and b in ('head', 'hand_R', 'hand_L', 'foot_R', 'foot_L', 'arm_R', 'arm_L'): Q = put(Q, b, GEARS.fk(Q, b).to_translation() + V((0, 0, h)), tuple(GEARS.fk(Q, b).to_3x3().normalized().to_euler('XYZ')))
        return Q
    clockwork(u, n, [(0, pose()), (2.5, hit, dict(d=2.5, z=1.5)), (n, hit)], False, (), (), solved=solved)
