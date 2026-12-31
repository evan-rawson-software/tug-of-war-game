"""Wavebreaker: everything he does the sea did first. He rocks with a swell nobody else feels, comes on like a tide with the wave before him, hooks you down over it, or lets the wave itself fall on you; and when he dies it falls on him."""
_h = os.path.dirname(__file__); GRIP = (0, 0, 0); [exec(open(os.path.join(_h, q)).read(), globals()) for q in ('_ik.py', '_undead.py', '_demon.py')]
G = U.WB; GA, GS = V(G['GA']), V(G['GS'])
def basis(z, y): z = V(z).normalized(); y = -V(y); y = (y - z * y.dot(z)); y = y.normalized() if y.length > 1e-3 else z.orthogonal().normalized(); return Matrix((y.cross(z), y, z)).transposed()
A0, S0_ = basis(G['DA'], G['EA']), basis((0, 0, 1), (.10, -1, 0)); OA, OS = V(H['hand_R']) - GA, V(H['hand_L']) - GS
SP = {'kF': dict(w=.6, z=.45, g=.7, kv=(2.5, 0, 0)), 'kB': dict(w=.55, z=.4, g=.8, kv=(2.5, 0, 0)), 'capeA': dict(w=.5, z=.42, g=.7, kv=(2.0, 0, 0)), 'capeB': dict(w=.42, z=.36, g=.9, kv=(2.0, 0, 0)), 'knot': dict(w=.6, z=.32, g=.9, kv=(2, 0, 0)), 'jaw': dict(w=.8, z=.5, g=.4)}
FR, FL = (-.03, .13, 0), (.02, -.13, 0)
def pose(drop=.075, x=0., y=0., bow=0., tw=0., roll=0., head=0., look=0., cock=0., jaw=.04, a=(-.50, -.26, .98), way=(-.22, -.22, 1), edge=(-.1, -1, -.2), s=(.50, -.46, .935), sf=(.42, -1, 0), su=(0, .0, 1), fR=FR, fL=FL, fol=0., turn=(0, 0, 0), lift=0., offR=0., offL=0., **kw):
    """a, way, edge: the axe: where it is held, where its haft points, where its edge looks. s, sf, su: the shield: where it is held, where it faces, which way is up."""
    n = lambda v: Lo(*V(v).normalized())
    return merge({'hips': {'l': (x, y, -drop), 'r': (.08 + .30 * bow, .4 * roll, .35 * tw)}, 'spine': R(.06 + .35 * bow, .3 * roll, .30 * tw), 'chest': R(.06 + .35 * bow, .3 * roll, .35 * tw), 'head': R(-.16 - .75 * bow + head, cock - .5 * roll, -.8 * tw + look), 'jaw': R(jaw),
        '@a': Lo(*a), '@w': n(way), '@e': n(edge), '@s': Lo(*s), '@f': n(sf), '@u': n(su), 'fR': foot(*fR), 'fL': foot(*fL), 'follow': Lo(fol), 'root': {'l': (0, 0, lift), 'r': tuple(turn)}}, kw)
P0 = pose()
def solved(u, P):
    """Feet planted; both fists where their tools are, turned as they are."""
    P = dict(P); g = {k: V(P.pop('@' + k)['l']) for k in 'awesfu'}; f = [P.pop('f' + s) for s in 'RL']; P = plant(u, P, *[(*q['l'], q['r'][0], q['r'][2]) for q in f]); Mr = frame_of(u, P, 'root'); Rr = Mr.to_3x3().normalized(); Cc = frame_of(u, P, 'chest').to_3x3().normalized(); el = {'_R': (-.85, .45, -.25), '_L': (.85, .25, -.45)}
    for sd, at, T_, O in (('_R', g['a'], basis(g['w'], g['e']) @ A0.transposed(), OA), ('_L', g['s'], basis(g['u'], g['f']) @ S0_.transposed(), OS)):
        T_ = Rr @ T_; P = grab(u, P, sd, Mr @ at + T_ @ O, (0, 0, 0), tuple(Cc @ V(el[sd]))); Fo = frame_of(u, P, 'fore' + sd).to_3x3().normalized(); e = (Fo.inverted() @ T_).to_euler('XYZ'); k = 'e' + sd; old = u._arms.get(k)
        if old is not None: e.make_compatible(old)
        u._arms[k] = e.copy(); P['hand' + sd] = {'r': tuple(e)}
    return P
def go(u, n, at, loop=False, after=None, late=None):
    if isinstance(at, list): at = flow(at)
    hold(u, None); got = {}
    for f in range(n if loop else n + 1): P = at(f); P = (after(f, P) or P) if after else P; got[f] = solved(u, P)
    if loop: got[n] = got[0]
    bake_action(u, lambda f: got[f], n, SP, loop=loop)

def act_idle(u):
    # on a deck that isn't there: he rides the swell from foot to foot, and once a round he lifts the wave and sets it down before him with a thump, and looks over its edge
    n = 72
    def at(f):
        t = TAU * f / n; w = math.sin(2 * t); s = math.sin(t); up = bump(f, 36, 48); th = bump(f, 47, 56); lk = smooth(52, 57, f) * (1 - smooth(65, 71, f))
        return pose(.085 + .030 * w - .05 * up + .06 * th, .085 * s, -.03 * up, bow=.05 * w - .12 * up + .14 * th, tw=.10 * s - .15 * lk, roll=.15 * s, head=-.05 * w, look=.12 * s - .35 * lk, cock=.12 * lk, jaw=.04 + .05 * max(0, w) + .12 * th,
            a=(-.50 + .06 * s, -.26, .98 + .035 * w + .05 * th), way=(-.22 + .16 * s, -.22 + .10 * w, 1), s=(.50 + .05 * s, -.46 - .05 * up - .05 * th, .935 + .030 * w + .15 * up - .02 * th), sf=(.42 + .06 * s, -1, .10 * up), su=(.07 * s, .10 * up + .03 * w, 1))
    go(u, n, at, True)

def act_walk(u):
    # he comes in like the tide: a wide marching roll, chest behind the wave, and the wave rides up on every step and drops with it, the axe asleep on his shoulder
    n = 16; S = 6.5 * .5 / 1.2 * n / 24
    def at(f):
        ph = f / n; t = TAU * ph; land = cyc(2 * ph, (0, .1), (.2, 1), (.55, .1), (.8, -.2)); up_ = cyc(2 * ph, (0, -.12), (.2, -.200), (.56, -.060), (.82, -.045)); sw = math.sin(t - .4); c = math.cos(t)
        P = pose(-up_, .085 * sw, -.05, bow=.34 + .14 * land, tw=.42 * c, roll=.24 * sw, head=-.02, look=-.05, cock=-.05 * sw, jaw=.05 + .14 * land,
                 a=(-.44 + .03 * sw, -.20 + .10 * c, 1.12 + .8 * (up_ + .1) - .02 * land), way=(-.10, .75 - .25 * land, 1), edge=(-.35, -.3, 1), s=(.38 + .05 * sw, -.58 - .07 * c, .99 + .9 * (up_ + .1) - .04 * land), sf=(.30 + .16 * c, -1, .12), su=(.10 * sw, .02 - .30 * land + .10, 1), kF=R(-.35), kB=R(.15), capeA=R(.15))
        P['fR'] = foot(-.02, *step(ph, S, .42, .15, .6, .3, tuck=.06)); P['fL'] = foot(.02, *step(ph + .5, S, .42, .15, .6, .3, tuck=.06)); return P
    go(u, n, at, True)

HIT = HIT2 = 9; ABILITY_HIT = 10
def act_attack(u):
    # the boat-hook: up on his toes behind the wave with the axe laid back over his helmet; it comes down over the wave's crest, bites, and he hauls whatever it bit in under him
    n = 22
    wind = pose(-.02, .0, .12, bow=-.62, tw=-.55, head=.05, jaw=.25, a=(-.30, .16, 1.86), way=(-.12, .95, .35), edge=(0, .35, 1), s=(.34, -.50, 1.00), sf=(.12, -1, .1), su=(0, .15, 1), fR=(-.04, .24, .04, .4), fL=(.03, -.16, .06, -.2))
    hit = pose(.20, -.02, -.30, bow=.60, tw=.55, head=-.08, jaw=.50, a=(-.12, -.92, 1.16), way=(.04, -1, .12), edge=(.05, -.10, -1), s=(.74, -.30, .92), sf=(1, -.45, 0), su=(.12, .22, 1), fR=(-.04, .18, .05, .6), fL=(.03, -.52, 0))
    bite = merge(hit, {'hips': Lo(0, -.02, -.04), '@a': Lo(.01, .02, -.30), '@w': Lo(0, .10, -.42)})
    haul = pose(.22, -.02, -.02, bow=.10, tw=-.25, head=.05, jaw=.35, a=(-.36, -.42, .74), way=(.05, -1, -.05), edge=(0, 0, -1), s=(.62, -.36, .90), sf=(.75, -.8, 0), su=(.05, .15, 1), fR=(-.04, .24, 0, .1), fL=(.03, -.36, 0, -.1))
    go(u, n, [(0, P0), (6, wind), (7, merge(wind, {'@a': Lo(0, .02, .01), 'chest': R(-.04)}), 'snap'), (9, hit), (10.5, bite), (12, merge(bite, {'hips': Lo(0, .01, 0)}), 'in'), (15.5, haul), (n, P0)])

def act_attack2(u):
    # the wave itself: he sinks back behind it as the sea draws back before a breaker, then runs it up and lets it fall, crest first, with all of him under it
    n = 22
    wind = pose(.24, -.02, .26, bow=-.08, tw=.40, head=.02, jaw=.05, a=(-.62, .16, .92), way=(-.55, .75, .55), edge=(-.5, 0, -1), s=(.46, -.36, .90), sf=(.22, -1, .22), su=(.10, .24, 1), fR=(-.05, .26, 0, 0), fL=(.03, -.06, .06, -.3))
    crash = pose(.12, .02, -.36, bow=.50, tw=-.45, head=-.10, jaw=.55, a=(-.66, .04, .98), way=(-.75, .55, .55), edge=(-.4, .1, -1), s=(.16, -1.00, 1.10), sf=(-.02, -1, -.55), su=(-.05, -.62, 1), fR=(-.05, .20, .06, .7), fL=(.03, -.62, 0))
    fall = merge(crash, {'hips': Lo(0, -.03, -.08), 'chest': R(.10), '@s': Lo(0, -.04, -.20), '@f': Lo(0, .28, -.45), '@u': Lo(0, -.32, -.18)})
    back = pose(.14, .02, -.16, bow=.20, tw=-.10, jaw=.15, a=(-.56, -.10, .96), way=(-.4, .25, 1), edge=(-.4, -.6, -.6), s=(.36, -.66, 1.00), sf=(.25, -1, -.05), su=(0, -.10, 1), fR=(-.04, .18, .02, .2), fL=(.03, -.34, .01))
    go(u, n, [(0, P0), (5.5, wind), (7, merge(wind, {'hips': Lo(0, .02, -.02)}), 'snap'), (9, crash), (11, fall), (13.5, merge(fall, {'hips': Lo(0, .01, .01)}), 'in'), (18, back), (n, P0)])

def act_ability(u):
    # the breakwater: the wave heaved off the ground and stamped down on its foot before him, and over its edge he bellows at whatever is coming
    n = 28
    lift_ = pose(-.02, .0, .06, bow=-.30, tw=.05, head=.02, jaw=.1, a=(-.56, -.10, 1.26), way=(-.30, .25, 1), s=(.34, -.50, 1.26), sf=(.10, -1, .15), su=(0, .16, 1), fR=(-.05, .16, 0), fL=(.03, -.20, .16, -.3))
    stamp = pose(.26, .0, -.10, bow=.46, tw=.0, head=-.16, jaw=.15, a=(-.60, -.24, .90), way=(-.45, -.25, 1), s=(.30, -.58, .915), sf=(.10, -1, 0), su=(0, -.05, 1), fR=(-.07, .20, 0), fL=(.05, -.24, 0))
    roar = pose(.12, .0, -.02, bow=-.18, tw=-.10, head=-.10, look=-.12, jaw=.85, a=(-.66, -.10, 1.40), way=(-.45, .10, 1), edge=(-.2, -1, 0), s=(.32, -.58, .925), sf=(.10, -1, 0), su=(0, .03, 1), fR=(-.07, .20, 0), fL=(.05, -.24, 0))
    go(u, n, [(0, P0), (6, lift_), (8, merge(lift_, {'@s': Lo(0, 0, .03)}), 'snap'), (10, stamp), (12, merge(stamp, {'hips': Lo(0, 0, .02)})), (16, roar), (18, merge(roar, {'head': R(0, .06, .14), 'jaw': R(.1)})), (20, merge(roar, {'head': R(0, -.06, -.10)})), (22, roar), (n, P0)])

BACK = [('hips', V((0, .26, .74))), ('hips', V((0, .22, .50))), ('chest', V((0, .30, 1.05))), ('chest', V((0, .27, 1.24))), ('head', V((0, .06, 1.42))), ('head', V((0, .02, 1.60)))]
def act_die(u):
    # knocked off both feet onto his back; the wave is left standing by itself on the shore; it leans out, draws back, hangs a moment with its claws open, and comes down over him
    n = 50
    hit = pose(-.05, 0, .16, bow=-.60, tw=.25, head=-.30, jaw=.8, a=(-.78, -.10, 1.45), way=(-.7, .5, 1), s=(.62, -.30, 1.35), fR=(-.05, -.04, .10, -.5), fL=(.04, -.20, .16, -.6), turn=(-.15, 0, 0))
    air = pose(.0, 0, .20, bow=-.40, tw=.10, head=.20, jaw=.7, a=(-.86, -.30, 1.10), way=(-1, .2, .6), s=(.72, -.30, 1.30), fR=(-.06, -.16, .14, -.4), fL=(.05, -.26, .20, -.3), fol=.7, turn=(-.85, .05, 0), lift=.12)
    flat = pose(.0, 0, .10, bow=-.12, tw=.0, head=.10, look=.35, jaw=.35, a=(-.84, .10, 1.24), way=(-1, .1, .3), s=(.80, .10, 1.20), fR=(-.10, -.04, .0, .3), fL=(.10, -.10, .04, .2), fol=1., turn=(-1.50, .03, .06))
    bnc = merge(flat, {'hips': Lo(0, .02, 0), 'root': R(.12), 'head': R(-.3), 'fR': Lo(0, -.08, .0), 'fL': Lo(0, -.12, .02)})
    oof = merge(flat, {'head': R(-.25), 'fR': Lo(0, -.10, 0), 'fL': Lo(0, -.14, 0)})
    def after(f, P):
        q = {k: v for k, v in P.items() if k in ('root', 'hips', 'spine', 'chest', 'head')}; z = max(0., max(-(frame_of(u, q, b) @ (p - V(H[b]))).z for b, p in BACK)); return merge(P, {'root': Lo(0, 0, z + .10 * bump(f, 14, 19))})
    go(u, n, [(0, P0, 'snap'), (3, hit), (8, air), (13.5, flat), (16.5, bnc), (20, flat), (34, flat, 'snap'), (35.5, oof), (39, flat), (n, flat)], after=after)
    toss(u, n, [('axe', 3, 19, (-1.02, .30, .07), tuple((basis((-.45, -.9, .03), (.9, -.45, .02)) @ A0.transposed()).to_euler('XYZ')), .75, ((1, 0, 0), 1.), .10)])
    import bpy
    scn = bpy.context.scene; scn.frame_set(3); p0 = u.ao.pose.bones['shield'].matrix.to_translation(); FT = V((-.075, -.05, -.93)); foot0 = V((.30, -.50, .02))          # the wave on its foot; a: how far it leans back over him
    for f in range(3, n + 1):
        k = smooth(3, 7, f); a = line(f, (3, .10), (8, -.16), (13, .10), (19, -.30), (23, -.26), (33, 1.16, 'in'), (36, 1.02), (39, 1.10), (n, 1.10)) if f < 23 else line(f, (23, -.26, 'in'), (33.5, 1.16, 'out'), (35.5, 1.02), (38, 1.11), (n, 1.10))
        rz = mix(.40, .02, smooth(3, 26, f)); M = Matrix.Rotation(rz, 3, 'Z') @ Matrix.Rotation(-a, 3, 'X') @ Matrix.Rotation(.10, 3, 'Y'); ft = foot0 + V((0, 0, .10 * bump(f, 3, 9))) + V((-.20, .36, 0)) * smooth(23, 33, f); scn.frame_set(f); place(u, f, 'shield', p0.lerp(ft - M @ FT, k), M.to_euler('XYZ'))
