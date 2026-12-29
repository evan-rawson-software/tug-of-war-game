"""Clansman: a wolf stood up on its hind legs, and he keeps forgetting to. He runs bent double with his nose to the wind, springs instead of stepping, and howls when there is nobody to bite."""
exec(open(os.path.join(os.path.dirname(__file__), '_dwarf.py')).read(), globals())
BAR = {'_R': V((-.42, -.88, -.12)).normalized(), '_L': V((-.74, -.64, .20)).normalized()}          # how the bar lies in each fist at rest
_cloth = [hang('tabard', (0, -.05, -1), .45, .30, .28, .45), hang('tabardB', (0, .05, -1), .45, .28, .28, .45), hang('cloak', (0, .20, -1), .75, .26, .26, .30, .5), hang('hair', (0, -.15, -1), .35, .34, .25, .40)]
FR, FL = (-.05, .20, .02, .12, -.25), (.05, -.20, 0, 0, .15)
def st(drop=.17, x=0., y=0., hips=(.10, 0, -.14), spine=(.20, 0, -.12), chest=(.16, 0, -.14), head=(-.34, 0, .30), jaw=.08, at=(-.60, -.12, 1.10), way=(-.34, -.62, .72), edge=(-.1, -.7, -.7), sat=(.34, -.52, 1.12), face=(.15, -1, .12), up=(0, 0, 1), **kw):
    """at, way, edge: the axe, where it is held, where it points, where its edge looks; sat, face, up: the same for the shield."""
    return merge({'hips': {'l': (x, y, -drop), 'r': tuple(hips)}, 'spine': R(*spine), 'chest': R(*chest), 'head': R(*head), 'jaw': R(jaw), 'arm_R': R(), 'fore_R': R(), 'arm_L': R(), 'fore_L': R(),
                  '@at': Lo(*at), '@way': Lo(*V(way).normalized()), '@axle': Lo(*V(edge).normalized()), '@sat': Lo(*sat), '@face': Lo(*V(face).normalized()), '@up': Lo(*V(up).normalized())}, kw)
def board(z, f): y = -V(f).normalized(); z = V(z); z = (z - y * z.dot(y)); z = z.normalized() if z.length > 1e-3 else y.orthogonal().normalized(); return Matrix((y.cross(z), y, z)).transposed()
def armed(u, P):
    """Both arms and what they carry: each fist turns with its tool, as far as a wrist goes."""
    P = dict(P); g = {k: V(P.pop('@' + k)['l']) for k in ('at', 'way', 'axle', 'sat', 'face', 'up')}
    if not hasattr(u, '_arms'): u._arms = {}
    z = g['way'].normalized(); e = g['axle'] - z * g['axle'].dot(z); e = e.normalized() if e.length > 1e-3 else z.orthogonal().normalized(); A = Matrix((e.cross(z) * -1, -e, z)).transposed(); B = board(g['up'], g['face'])
    for sd, to, bar, el in (('_R', g['at'], z, (-.8, .5, -.3)), ('_L', g['sat'], B @ V((0, 0, 1)), (.8, .5, -.4))):
        P['hand' + sd] = R()
        for _ in range(3):
            P = grab(u, P, sd, to, GRIP, el); F_ = frame_of(u, P, 'fore' + sd).to_3x3().normalized(); b = F_ @ BAR[sd]; t = bar if sd == '_R' or bar.dot(b) > 0 else -bar; q = b.rotation_difference(t)
            if q.angle > 1.15: q = Quaternion(q.axis, 1.15)
            P['hand' + sd] = {'r': tuple((F_.inverted() @ q.to_matrix() @ F_).to_euler('XYZ'))}
        P = grab(u, P, sd, to, GRIP, el)
    P['aims'] = {'axe': tuple(A.to_euler('XYZ')), 'shield': tuple(B.to_euler('XYZ'))}; return P
def hunt(u, n, keys, after=None): kit.play(u, n, keys, _cloth, lambda f, P: armed(u, (after(f, P) or P) if after else P))
def F(dx=0, dy=0, dz=0, p=None): return (FR[0] + dx, FR[1] + dy, FR[2] + dz if p is None else dz, FR[3] if p is None else p, FR[4])
def L(dx=0, dy=0, dz=0, p=0): return (FL[0] + dx, FL[1] + dy, dz, p, FL[4])

def act_idle(u):
    # low and never still, from paw to paw; the nose goes up, sniffs three times, swings round to what it has smelt; the axe turns over once in his fist
    n = 60
    def at(f):
        t = TAU * f / n; s = math.sin(2 * t); b = math.sin(4 * t); sn = bump(f, 14, 40); q = max(0, math.sin(TAU * (f - 16) / 7)) * (16 < f < 37); tw = smooth(42, 55, f) * TAU
        tw += .72; a = math.cos(tw); c = math.sin(tw)
        P = st(drop=.18 + .030 * b - .07 * sn, x=.09 * s, y=-.04 * sn, hips=(.10, .07 * s, -.14 + .08 * s), spine=(.20 - .10 * sn, 0, -.12 - .05 * s), chest=(.16 - .05 * b - .10 * sn, 0, -.14 - .05 * s), head=(-.34 - .30 * sn - .12 * q, -.06 * s, .30 - .55 * smooth(24, 32, f) * smooth(46, 40, f)), jaw=.06 + .10 * max(0, b) + .10 * q,
               at=(-.60 - .02 * s, -.12 + .03 * s, 1.10 + .04 * b + .05 * bump(f, 42, 55)), way=(-.34 - .3 * bump(f, 42, 55), -c * .95, a * .95), edge=(-.1, -a, -c), sat=(.34 + .05 * s, -.52, 1.12 + .035 * b + .05 * sn), face=(.15 + .1 * s, -1, .12))
        return armed(u, plant(u, P, F(0, 0, .03 * max(0, s)), L(0, 0, .04 * max(0, -s))))
    kit.loop(u, n, at, _cloth)

def act_walk(u):
    # the hunt: long springing bounds, bent so far over that the muzzle goes first; the back arches and stretches with every one, axe and shield thrown past each other
    n = 14; S = 3.125 * n / 24
    def at(f):
        ph = f / n + .12; t = TAU * ph; up = cyc(2 * ph, (.0, -.16), (.20, -.27), (.50, -.06), (.78, .02)); land = cyc(2 * ph, (.0, .2), (.2, 1), (.55, 0), (.8, -.5)); c = math.cos(t); s = math.sin(t - .4)
        P = st(drop=-up, x=-.05 * s, y=.02, hips=(.30 + .05 * land, .08 * s, .24 * c), spine=(.30 + .12 * land, .04 * s, -.24 * c), chest=(.20 + .14 * land, .05 * s, -.30 * c), head=(-.70 - .22 * land, 0, .28 * c), jaw=.16 + .18 * max(0, land),
               at=(-.58, -.34 + .46 * c, 1.06 + up * .7 + .12 * abs(c)), way=(-.30, -.30 + .75 * c, .60 - .15 * land), edge=(-.15, -.7, -.5), sat=(.42, -.62 - .30 * c, 1.02 + up * .7 + .08 * abs(c)), face=(.45 + .25 * c, -.8, .10), up=(0, .35, 1))
        return armed(u, plant(u, P, step(ph, S, .30, .30, .8, .15, tuck=.30), step(ph + .5, S, .30, .30, .8, .15, tuck=.30)))
    kit.loop(u, n, at, _cloth)

HIT = HIT2 = 9
def act_attack(u):
    # the pounce: down on his haunches, off the ground with both legs, the axe behind his ears, and down on them with it
    n = 23
    haunch = st(drop=.40, y=.12, hips=(.30, 0, -.14), spine=(.34, 0, -.12), chest=(.26, 0, -.14), head=(-.78, 0, .30), jaw=.1, at=(-.66, .30, .95), way=(-.35, .9, .3), edge=(-.1, .1, -1), sat=(.40, -.50, .84))
    leap = st(drop=-.24, y=-.16, hips=(-.08, 0, -.16), spine=(-.16, 0, -.14), chest=(-.20, 0, -.20), head=(-.12, 0, .4), jaw=.55, at=(-.34, .02, 2.14), way=(-.12, .85, .45), edge=(0, -.3, 1), sat=(.72, -.44, 1.80), face=(.8, -.5, .3))
    chop = st(drop=.36, y=-.46, hips=(.30, 0, .18), spine=(.42, 0, .16), chest=(.34, 0, .20), head=(-.70, 0, -.3), jaw=.6, at=(-.14, -1.18, .86), way=(.05, -.92, -.35), edge=(0, .3, -1), sat=(.74, -.10, .98), face=(1, -.2, .2))
    hunt(u, n, [(0, st(), dict(fr=F(), fl=L())), (3, haunch, dict(fr=F(), fl=L())), (6, leap, dict(fr=F(0, .16, .62, 1.0), fl=L(0, -.10, .72, .4))), (7, merge(leap, {'hips': Lo(0, -.10, .02)}), dict(fr=F(0, .14, .60, 1.0), fl=L(0, -.22, .66, .2), go='snap')),
                (HIT, chop, dict(fr=F(0, .02, .05, .6), fl=L(0, -.42))), (11, merge(chop, {'hips': Lo(0, -.03, -.05), '@at': Lo(.02, .04, -.14), '@way': Lo(0, .10, -.25)}), dict(fr=F(0, .02, .07, .8), fl=L(0, -.42))), (13, merge(chop, {'hips': Lo(0, -.01, -.03), '@at': Lo(.02, .04, -.12), '@way': Lo(0, .10, -.22)}), dict(fr=F(0, .02, .07, .8), fl=L(0, -.42))),
                (18, st(drop=.22, y=-.16, at=(-.52, -.52, 1.0), way=(-.25, -.40, .9)), dict(fr=F(0, 0, .08, .3), fl=L(0, -.18)))] + [(n, st(), dict(fr=F(), fl=L()))])

def act_attack2(u):
    # he turns his back on them, looking over his shoulder, and whips round with the axe out flat at the end of his arm, both feet off the ground
    n = 24; A = ((0, 0), (5, -2.35), (6, -2.45, 'in'), (9, .85, 'out'), (12, 1.35), (15, 1.30), (n, 0))
    turn_ = st(drop=.34, y=.0, hips=(.18, 0, -.10), spine=(.20, 0, -.20), chest=(.16, 0, -.30), head=(-.40, 0, .9), jaw=.2, at=(-.42, -.62, 1.00), way=(-.55, -.80, .1), edge=(-.8, .55, 0), sat=(.52, -.28, 1.10), face=(.8, -.6, .1))
    whirl = lambda d=0., h=0.: st(drop=.20 + d, y=.0, hips=(.12, 0, 0), spine=(.12, 0, -.10), chest=(.08, .08, -.16), head=(-.24, 0, -.1), jaw=.6, at=(-.92, -.36, 1.16 + h), way=(-.95, -.35, .06), edge=(.35, -.95, 0), sat=(.80, .10, 1.24), face=(.9, .3, .2))
    keys = [(0, feet_on(st(), F(), L())), (5, feet_on(turn_, F(0, -.10, 0, .1), L(0, .06))), (6, feet_on(merge(turn_, {'hips': Lo(0, 0, -.02)}), F(0, -.10, 0, .1), L(0, .06))), (8, feet_on(whirl(-.14, .05), F(0, 0, .16, .4), L(0, 0, .20, .5))), (HIT, feet_on(whirl(-.04), F(0, 0, .06, .3), L(0, 0, .08, .3))), (12, feet_on(whirl(.14, -.06), F(-.04, .06), L(.04, -.06))), (15, feet_on(whirl(.13, -.08), F(-.04, .06), L(.04, -.06))), (20, feet_on(st(drop=.14), F(0, 0, .08, .2), L())), (n, feet_on(st(), F(), L()))]
    fwd = lambda f: line(f, (0, 0), (6, .05), (9, -.34), (15, -.34), (n, 0))
    def after(f, P):
        P = turned(u, P, line(f, *A)); return P
    def step_in(P, y):          # the whole whirl travels
        P = dict(P); P['hips'] = {**P['hips'], 'l': tuple(V(P['hips']['l']) + V((0, y, 0)))}
        for k in ('@at', '@sat'): P[k] = Lo(*(V(P[k]['l']) + V((0, y, 0))))
        return P
    def all_(f, P):
        a = line(f, *A); y = fwd(f)
        for k in ('@fr', '@fl'): q = P[k]; w = Matrix.Rotation(-a, 3, 'Z') @ V((0, y, 0)); P[k] = {**q, 'l': tuple(V(q['l']) + w)}
        for k in ('@sat', '@face', '@up'): P[k] = Lo(*(Matrix.Rotation(a, 3, 'Z') @ V(P[k]['l'])))
        return step_in(turned(u, P, a), y)
    hunt(u, n, keys, all_)

ABILITY_HIT = 20
def act_ability(u):
    # the war song: axe on shield, twice, with a stamp; then he folds up, and all of it goes out of him at the sky, up on his toes, arms flung wide
    n = 36
    up = lambda k: st(drop=.12, y=.02, hips=(.0, 0, -.10), spine=(.02, 0, -.14), chest=(-.04, 0, -.24), head=(-.24, 0, .4), jaw=.35, at=(-.66, -.42, 1.62), way=(-.4, .2, 1), edge=(.6, -.8, 0), sat=(.18, -.66, 1.22 + k))
    hit = st(drop=.24, y=-.06, hips=(.14, 0, .06), spine=(.18, 0, .06), chest=(.14, 0, .12), head=(-.40, 0, -.1), jaw=.1, at=(-.40, -.84, 1.16), way=(.45, -.45, .75), edge=(.8, .5, 0), sat=(.24, -.60, 1.14))
    fold = st(drop=.40, y=.06, hips=(.34, 0, 0), spine=(.44, 0, 0), chest=(.38, 0, 0), head=(.10, 0, 0), jaw=0., at=(-.36, -.72, .80), way=(.2, -.9, -.3), edge=(0, .3, -1), sat=(.30, -.70, .86), face=(0, -.7, -.7))
    howl = lambda k: st(drop=-.04, y=.10, hips=(-.12, 0, 0), spine=(-.24, 0, 0), chest=(-.30, .03 * k, .05 * k), head=(-.80 + .05 * k, 0, .06 * k), jaw=.75 + .06 * k, at=(-.52, -.02, 2.26 + .02 * k), way=(-.25, .15, 1), edge=(-.2, -1, 0), sat=(.94, .0, 1.90 + .02 * k), face=(.7, -.6, .5))
    S0 = lambda z=0: dict(fr=F(), fl=L(0, 0, z, -.2 if z else 0))
    toes = lambda go=None: dict(fr=(-.05, .12, .08, .75, -.25), fl=(.05, -.02, .08, .75, .25), **({'go': go} if go else {}))
    hunt(u, n, [(0, st(), S0()), (3, up(0), S0(.16)), (4, up(.02), {**S0(.18), 'go': 'snap'}), (6, hit, S0()), (9, up(0), S0(.16)), (10, up(.02), {**S0(.18), 'go': 'snap'}), (12, hit, S0()), (16, fold, S0()), (17, merge(fold, {'hips': Lo(0, 0, -.02)}), {**S0(), 'go': 'in'}),
                (20, howl(0), toes()), (23, howl(1), toes()), (26, howl(-1), toes()), (29, howl(.5), toes()), (n, st(), S0())])

def act_die(u):
    # he never could stay on his feet: the blow takes him clean over backwards, heels above his ears, and he comes down flat on the wolf's nose; the axe turns in the air and stands in the ground; the shield bowls away and spins itself flat
    n = 48; lie = lambda **k: st(**{**dict(hips=(0, 0, 0), spine=(.0, 0, 0), chest=(0, 0, 0), jaw=.5), **k})
    hit = st(drop=-.06, y=.16, hips=(-.40, 0, .1), spine=(-.32, 0, .1), chest=(-.34, 0, .1), head=(-.60, 0, .2), jaw=.8, at=(-.86, -.40, 1.70), sat=(.86, -.40, 1.62))
    over = lie(drop=-.30, y=.56, hips=(-2.3, 0, .1), spine=(.10, 0, 0), chest=(.10, 0, 0), head=(-.2, 0, 0), jaw=.6, at=(-.80, 1.10, .70), sat=(.80, 1.15, .70))
    flat = lie(drop=.72, y=.62, hips=(-TAU + 1.50, 0, .16), spine=(-.03, 0, 0), chest=(-.04, 0, 0), head=(-.34, 0, .5), at=(-.74, -.10, .12), sat=(.72, -.34, .12))
    legs = lambda a, b, z=0., w=0.: dict(fr=(-.05, 0, 0, a, 0), fl=(.05, 0, w, b, 0))
    def after(f, P): P['follow'] = Lo(smooth(2, 6, f)); return P
    hunt(u, n, [(0, st(), dict(fr=F(), fl=L(), go='snap')), (3, hit, dict(fr=(-.05, .05, .16, -.3, 0), fl=(.05, -.10, .24, -.5, 0))), (9, over, legs(.3, .6)), (15, flat, {**legs(.8, 1.0), 'go': 'out'}), (18, merge(flat, {'hips': {'l': (0, .08, .12), 'r': (.10, 0, 0)}, 'head': R(.25)}), dict(fr=(-.05, .10, .06, .5, 0), fl=(.05, .20, .10, .4, 0))),
                (22, merge(flat, {'hips': Lo(0, .12, 0)}), legs(.8, 1.0)), (n, merge(flat, {'hips': Lo(0, .12, 0)}), legs(.8, 1.0))], after)
    toss(u, n, [('axe', 3, 20, (-.62, -.72, .52), (PI - .35, .12, .5), .75, ((1, 0, 0), 1), .0)])
    import bpy
    scn = bpy.context.scene; scn.frame_set(3); p0 = u.ao.pose.bones['shield'].matrix.to_translation(); r = .37          # the shield: down on its rim, off in a bow, and round and round till it lies
    for f in range(4, n + 1):
        scn.frame_set(f); t = clamp((f - 3) / 27); a = 1.15 * t; p = V((p0.x + .10 + .75 * math.sin(a) * t, p0.y - 1.15 * ease_out(t, 1.6), 0)); z = max(r, p0.z + 1.6 * (f - 3) / 24 - 9. * ((f - 3) / 24) ** 2) if f < 16 else r
        roll = -(p.y - p0.y) / r; tip = ease_in((f - 24) / 14, 1.6) if f > 24 else 0.; wob = .25 * math.sin((f - 24) * 1.1) * (1 - tip) * (f > 24)
        N = Matrix.Rotation(-PI / 2 + .5 * a, 3, 'Z') @ Matrix.Rotation(-tip * PI / 2 * .96 + wob * .4, 3, 'X') @ Matrix.Rotation(roll, 3, 'Y'); p.z = mix(z, .10, smooth(0, 1, tip)); place(u, f, 'shield', p, N.to_euler('XYZ'))
