"""Shellback: a fortress on tiptoe. It peeps over its own door, scuttles half sideways behind it, rolling like a boat; the door comes round and shuts on somebody, or the whole of it rears up and comes down.
Dead, it is a bowl: it rocks on its back, and the legs fold up one after another.
Poses: 'ik:fR' ... the four feet's tips, as on() gives them (their way from their rest place, in the ground's frame; r turns the last joint); 'CL', 'CR': the two claws, l the wrist's way from its place at rest and
r the claw's turn, both in the shell's frame ('wL': how far in the ground's frame instead, then l is the place itself); 'pL', 'pR' l = (how far open, 0, 0); 'way' l = (the whole beast's yaw, 0, 0)."""
import os; exec(open(os.path.join(os.path.dirname(__file__), '_four.py')).read(), globals())
V = Vector; REST = U.rest; HULL = [V(p) for p in U.hull]; FEET = {'fR': ('f', -1), 'fL': ('f', 1), 'hR': ('h', -1), 'hL': ('h', 1)}; GMr, HMr = REST['GM'].to_3x3(), REST['HMR'].to_3x3(); MID = V((0, .05, .95))
AXL, AXR = (GMr @ V((0, 1, 0))).normalized(), (HMr @ V((0, 1, 0))).normalized(); TR = Matrix.Translation

def _fr(x, y): x = x.normalized(); y = (y - x * y.dot(x)); y = y.normalized() if y.length > 1e-5 else x.orthogonal().normalized(); return Matrix((x, y, x.cross(y))).transposed()
def _put(u, P, bone, R3, prev):
    """This bone's turn, so that its parts are turned by R3 in the ground's frame."""
    par = u.BONES[bone][0]; L = rig4(u).fk(P, par).to_3x3().normalized().inverted() @ R3; e = L.to_euler('XYZ'); old = prev.get(bone)
    if old is not None: e.make_compatible(old)
    prev[bone] = e.copy(); P[bone] = {**P.get(bone, {}), 'r': tuple(e)}
def _two(u, P, up, lo, end, T, pole, prev, bend=None):
    """Two bones from up's joint to the point T, the joint between them toward `pole`."""
    H_ = u.H; par = u.BONES[up][0]; Mp = rig4(u).fk(P, par); A = Mp @ (H_[up] - H_[par]); a, b = H_[lo] - H_[up], H_[end] - H_[lo]; la, lb = a.length, b.length; D = T - A; L = clamp(D.length, abs(la - lb) + .02, (la + lb) * .997); d = D.normalized()
    q = V(pole); q = q - d * q.dot(d); q = q.normalized() if q.length > 1e-4 else d.orthogonal().normalized(); c = clamp((la * la + L * L - lb * lb) / (2 * la * L), -1, 1); E = A + d * la * c + q * la * math.sqrt(1 - c * c); T = A + d * L; n0 = a.cross(b); n1 = (E - A).cross(T - E)
    _put(u, P, up, _fr(E - A, n1) @ _fr(a, n0).inverted(), prev); _put(u, P, lo, _fr(T - E, n1) @ _fr(b, n0).inverted(), prev); return T
def _solve(u, P, about):
    P = {b: dict(v) for b, v in P.items()}; g = lambda k, c='l': V(P.get(k, {}).get(c, (0, 0, 0))); prev = u.__dict__.setdefault('_crab', {}); yaw = g('way').x; Y = Matrix.Rotation(yaw, 3, 'Z'); fol = g('follow').x; P['root'] = {'r': (0, 0, yaw)}
    b = P.get('body', {}); M = Euler(b.get('r', (0, 0, 0)), 'XYZ').to_matrix(); q = MID - u.H['body']; l = Y.inverted() @ V(b.get('l', (0, 0, 0))) + q - M @ q; P['body'] = {**b, 'l': tuple(l)}          # it turns about its middle; its way is the ground's
    Mc = rig4(u).fk(P, 'chest') @ TR(-u.H['chest']); low = min((Mc @ p).z for p in HULL)          # the shell lies on the ground, never in it
    if low < .0: P['body']['l'] = (l.x, l.y, l.z - low)
    Mb = rig4(u).fk(P, 'body') @ TR(-u.H['body']); Mc = rig4(u).fk(P, 'chest') @ TR(-u.H['chest']); Rb, Rc = Mb.to_3x3().normalized(), Mc.to_3x3().normalized()
    for f, (k, s) in FEET.items():
        sd = '_L' if s > 0 else '_R'; up, lo, end = [x + sd for x in (('fleg', 'fshin', 'foot') if k == 'f' else ('hleg', 'hshin', 'hfoot'))]; tip = REST['TIP'][k, s]; o, r = g('ik:' + f), P.get('ik:' + f, {}).get('r', (0, 0, 0)); Rt = Y @ Euler(r, 'XYZ').to_matrix(); W0 = Y @ tip + o; W1 = Mb @ (tip + o)
        tipw = W0.lerp(W1, fol); Rf = Rt.to_quaternion().slerp((Rb @ Euler(r, 'XYZ').to_matrix()).to_quaternion(), fol).to_matrix(); T = tipw + Rf @ (u.H[end] - tip); h = Mb @ u.H[up]; out = Rb @ V((s, -.35 if k == 'f' else .45, 0)).normalized(); kn = g('kn:' + f).x; pole = Rb @ V((0, 0, 1 - 1.55 * kn)) + out * (.55 + .45 * kn)
        _two(u, P, up, lo, end, T, pole, prev); _put(u, P, end, Rf, prev)
    for sd, c, w, G0, ax, p in (('_L', 'CL', 'wL', GMr, AXL, 'pL'), ('_R', 'CR', 'wR', HMr, AXR, 'pR')):
        s = 1 if sd == '_L' else -1; wr = u.H['hand' + sd]; k = g(w).x; T = Mc @ (wr + g(c)); R3 = Rc @ Euler(P.get(c, {}).get('r', (0, 0, 0)), 'XYZ').to_matrix()
        if k > 0: T = T.lerp(g(c + 'w'), k); R3 = R3.to_quaternion().slerp(Euler(P.get(c + 'w', {}).get('r', (0, 0, 0)), 'XYZ').to_quaternion(), k).to_matrix()
        _two(u, P, 'arm' + sd, 'fore' + sd, 'hand' + sd, T, Rc @ V((s * .8, .25, -.45)), prev); _put(u, P, 'hand' + sd, R3, prev); P['pinch' + sd] = {'r': tuple(Matrix.Rotation(-g(p).x * s, 3, ax).to_euler('XYZ'))}
    return {k: v for k, v in P.items() if k in u.BONES}
BONES_, H_RAW, SIZE_ = U.raw          # the moves are made at the size it is drawn at
_p4, _l4 = play4, loop4
def raw(u):
    def key(f, P): u.key(f, {b: {c: (tuple(x * SIZE_ for x in v) if c == 'l' else v) for c, v in d.items()} for b, d in P.items()})
    return types.SimpleNamespace(BONES=BONES_, H=H_RAW, key=key)
def play4(u, *a, **k): _p4(raw(u), *a, **k)
def loop4(u, *a, **k): _l4(raw(u), *a, **k)
def S(bone, i, src, gain=.8, hz=2., zeta=.3, lim=.5, ch='r'): return dict(bone=bone, i=i, ch=ch, src=src, gain=gain, hz=hz, zeta=zeta, lim=lim)
SEC = [S('rug_L', 1, [('body', 'r', 1, 1.), ('body', 'l', 2, -1.5)], hz=2.4, lim=.30), S('rug_R', 1, [('body', 'r', 1, 1.), ('body', 'l', 2, 1.5)], hz=2.4, lim=.30), S('rug_B', 0, [('body', 'r', 0, 1.), ('body', 'l', 1, 1.2), ('body', 'l', 2, 1.5)], hz=2.2, lim=.35)] + \
      [S('stalk' + a, i, src, gain=.9, hz=3.2, zeta=.22, lim=.35) for a in ('_R', '_L') for i, src in ((0, [('body', 'r', 0, 1.), ('body', 'l', 1, 1.), ('body', 'l', 2, .8)]), (1, [('body', 'r', 1, 1.), ('body', 'l', 0, 1.)]))] + \
      [S('feel' + a, 0, [('body', 'r', 0, 1.), ('body', 'l', 2, 2.)], gain=.9, hz=2.6, zeta=.2, lim=.5) for a in ('_R', '_L')]
def put(o=None, r=None, k='CL', w=0.): d = {'l': tuple(o or (0, 0, 0)), 'r': tuple(r or (0, 0, 0))}; return {k + 'w': d, 'w' + k[1]: Lo(w)} if w else {k: d}
def jaw(l=0., r=0.): return {'pL': Lo(l), 'pR': Lo(r)}
def eyes(r=(0, 0), l=(0, 0), up=0., tilt=0.):
    """Each eye by itself: (turned to its left, tipped); up: the stalks stretched."""
    return {'eye_R': R(r[1], 0, r[0]), 'eye_L': R(l[1], 0, l[0]), 'stalk_R': {'r': (tilt, 0, 0), 'l': (0, 0, .10 * up), 's': (1 - .08 * up, 1 - .08 * up, 1 + .32 * up)}, 'stalk_L': {'r': (tilt, 0, 0), 'l': (0, 0, .10 * up), 's': (1 - .08 * up, 1 - .08 * up, 1 + .32 * up)}}
def chew(a, b=None): b = a if b is None else b; return {'mouth_R': R(0, 0, -.45 * a), 'mouth_L': R(0, 0, .45 * b)}
STAND = merge({'body': Lo(0, 0, -.05)}, eyes(), jaw(.12, .1), on(fR=(-.03, 0, 0), fL=(.02, 0, 0), hR=(.02, 0, 0), hL=(-.03, 0, 0)))

def act_idle(u):
    # squats behind the door and chews; rises on its toes to look over it, one eye before the other; sees something, claps the claw twice and sits down again with a thump
    n = 84
    def at(f):
        t = TAU * f / n; b = math.sin(3 * t); up = smooth(16, 27, f) - smooth(48, 55, f); thump = ring((f - 55) / 24, 2.6, 6) * smooth(54, 56, f) if f >= 54 else 0.; m = .5 + .5 * math.sin(6 * t); m2 = .5 + .5 * math.sin(6 * t + 1.9)
        clack = max(0, bump(f, 34, 41)) + max(0, bump(f, 41, 47)); er = line(f, (0, 0), (8, 0), (13, -.75), (22, -.75), (28, .30), (36, .45), (42, -.2), (52, -.2), (60, .5), (68, .5), (75, 0), (84, 0)); el = line(f, (0, 0), (4, .70), (17, .70), (24, -.45), (33, -.45), (38, .35), (50, .1), (64, -.55), (74, -.55), (80, 0), (84, 0))
        return merge(STAND, {'body': {'l': (.07 * math.sin(t), -.05 * up, -.055 + .018 * b + .20 * up - .09 * thump), 'r': (-.11 * up + .03 * thump, .045 * math.sin(t - .5), .05 * math.sin(2 * t) * (1 - up) + .07 * up)}},
            eyes((er, -.05 * up), (el, .06 * b), .9 * smooth(18, 27, f) - .9 * smooth(47, 53, f), -.05 * up), {'stalk_L': {'l': (0, 0, .05 * up * math.sin(t * 5))}}, chew(m * (1 - .5 * up), m2 * (1 - .5 * up)), {'feel_R': R(.3 * m, 0, .3 * b), 'feel_L': R(.3 * m2, 0, -.25 * math.sin(3 * t + 1))},
            put((.04 * up - .02 * math.sin(t), .03 * b * .5, -.16 * up + .02 * b), (.05 * up + .02 * b, 0, .16 * up)), put((-.04 * b * .5, -.05 * m * .5, .04 * b + .12 * up), (.12 * math.sin(2 * t), 0, .2 * math.sin(t)), 'CR'), jaw(.12 + .50 * clack, .1 + .30 * m2))
    loop4(u, n, at, SEC)

def act_walk(u):
    # half sideways, the door leading: the feet of one corner and the other in turn, the shell rolling over them like a boat, the eyes held level
    n = 13; S_ = 2.083 / SIZE_ * n / 24; YAW = -.50
    def at(f):
        p = (f + .5) / n; t = TAU * p; r = math.sin(t + .5); hop = math.sin(2 * t + .9); kw = dict(duty=.52, lift=.30, toe=.0, heel=.0)
        def ft(ph, dx): dy, dz, _ = step(ph, S_, **kw); sw = max(0, dz); return (dx, dy, dz, -.5 * sw, 0)
        return merge(STAND, {'way': Lo(YAW), 'body': {'l': (.09 * r, -.04 + .03 * hop, .0 + .060 * hop), 'r': (.05 + .035 * math.cos(2 * t), .15 * r, .11 * math.cos(t))}}, on(fR=ft(p, .0), hL=ft(p + .06, .0), fL=ft(p + .5, .0), hR=ft(p + .56, .0)),
            eyes((.42 + .1 * r, .05), (.46 - .1 * r, .05), .25 + .2 * hop, .0), chew(.5 + .5 * hop), put((-.06 + .02 * r, -.05 + .05 * hop, .10 + .06 * hop), (.10 + .05 * hop, -.08 * r, .14)), put((.0, .16 * r, .10 + .05 * hop), (.25 * r, 0, .2), 'CR'), jaw(.10 + .10 * max(0, hop), .1 + .3 * max(0, -hop)), {'feel_R': R(-.3), 'feel_L': R(-.3)})
    loop4(u, n, at, SEC)

HIT, HIT2 = 10, 12
def act_attack(u):
    # it opens the door wide, out to its left, one eye on each side of you; then it comes round with the whole shell behind it and shuts
    wind = merge(STAND, {'body': {'l': (.10, .22, -.10), 'r': (.03, .10, .48)}}, eyes((-.40, 0), (-.5, 0), .5), put((.18, .30, .34), (.55, .15, .62)), put((-.02, .15, -.05), (0, 0, .3), 'CR'), jaw(.95, .4), chew(1.), on(fR=(-.02, -.10, 0), fL=(.10, .12, 0), hR=(-.02, 0, 0), hL=(.02, .06, 0)))
    shut = merge(STAND, {'body': {'l': (-.06, -.50, -.06), 'r': (.10, -.06, -.42)}}, eyes((.35, .2), (.4, .2), -.2), put((-.60, -.10, .30), (1.42, .10, -.02)), put((.05, .30, -.05), (0, 0, -.3), 'CR'), jaw(-.13, .0), chew(.1), on(fR=(-.10, -.05, 0), fL=(-.02, -.62, 0), hR=(-.05, -.12, 0), hL=(.02, -.30, 0)))
    wring = merge(shut, {'body': {'l': (.02, .05, .05), 'r': (-.10, .10, .10)}}, put((.02, .06, .16), (-.18, .45, .06)))
    play4(u, 25, [(0, STAND), (3, merge(STAND, {'body': {'l': (.02, .04, -.12), 'r': (.02, 0, .12)}}, jaw(.3))), (7, wind), (8, merge(wind, {'body': {'l': (0, .02, -.01), 'r': (0, 0, .05)}}, jaw(.06)), 'snap'), (10, shut), (11, merge(shut, {'body': Lo(0, -.03, -.02)}, jaw(-.02))), (14, wring), (16, merge(wring, {'body': Lo(0, .01, -.02)}, put((0, 0, -.03), (.03, -.12, 0)))), (21, merge(STAND, {'body': {'l': (0, -.16, -.03), 'r': (0, 0, -.08)}}, jaw(.10), on(fL=(0, -.20, 0), hL=(0, -.06, 0)))), (25, STAND)], SEC)

def act_attack2(u):
    # up on its hind legs, belly and all, the forelegs feeling the air; and the whole front of it comes down on you, door first
    up = merge(STAND, {'body': {'l': (0, .20, .34), 'r': (-.72, .06, .05)}}, eyes((-.2, .5), (.2, .5), 1.), put((-.10, .10, .52), (.25, 0, .10)), put((.05, .02, .50), (.4, 0, .3), 'CR'), jaw(.75, .6), chew(1.), on(fR=(-.02, -.35, 1.25, .6, 0), fL=(.02, -.20, 1.05, .6, 0), hR=(.0, -.06, 0), hL=(.0, -.02, 0)))
    crash = merge(STAND, {'body': {'l': (0, -.42, -.26), 'r': (.26, 0, 0)}}, eyes((0, .2), (0, .2), -.4, .1), put((-.42, -.42, .16), (1.50, 0, -.10)), put((.05, -.20, -.16), (.8, 0, .1), 'CR'), jaw(.05, 0), on(fR=(-.16, -.44, 0), fL=(.14, -.50, 0), hR=(0, -.06, 0), hL=(0, -.02, 0)))
    play4(u, 26, [(0, STAND), (3, merge(STAND, {'body': {'l': (0, .08, -.20), 'r': (.06, 0, 0)}}, on(hR=(0, -.06, 0), hL=(0, -.02, 0)))), (8, up), (9, merge(up, {'body': {'l': (0, .02, .03), 'r': (-.04, 0, 0)}}), 'in'), (12, crash), (13, merge(crash, {'body': Lo(0, 0, -.05)})), (15, merge(crash, {'body': {'l': (0, .02, .07), 'r': (-.06, .03, 0)}})), (17, merge(crash, {'body': Lo(0, 0, -.01)})), (22, merge(STAND, {'body': Lo(0, -.12, .0)}, on(fR=(0, -.12, 0), fL=(0, -.24, 0)))), (26, STAND)], SEC)

ABILITY_HIT = 8
def act_ability(u):
    # shuts itself: the shell drops to the ground, the door is pulled across, the eyes go in; it waits, one eye comes out to see whether it is over
    shut = merge(STAND, {'body': {'l': (0, .04, -.33), 'r': (.06, 0, 0)}}, eyes((.2, .1), (-.2, .1), -1.4, .5), put((-.50, .12, .20), (0, 0, .30)), put((.16, .02, -.10), (0, 0, -.5), 'CR'), jaw(-.12, 0), chew(0), on(fR=(.06, .04, 0, 0, 0), fL=(-.06, .04, 0, 0, 0), hR=(.06, -.06, 0, 0, 0), hL=(-.06, -.06, 0, 0, 0)))
    peep = merge(shut, eyes((.4, -.1), (0, 0), 0.), {'stalk_R': {'r': (-.5, 0, 0), 'l': (0, 0, .24), 's': (.96, .96, 1.7)}})
    play4(u, 32, [(0, STAND), (4, merge(STAND, {'body': {'l': (0, .02, .14), 'r': (-.06, 0, 0)}}, jaw(.5), eyes(up=.6))), (8, shut), (9, merge(shut, {'body': Lo(0, 0, -.03)})), (11, merge(shut, {'body': Lo(0, 0, .02)})), (15, shut), (20, peep), (24, merge(peep, {'eye_R': R(0, 0, -.9)})), (32, STAND)], SEC)

def act_die(u):
    # the blow takes it under the chin and turns it over like a dish; it rocks there on its back, lower each time, and the legs fold in, one, two, three, and the last one after a while
    n = 58; T = lambda th: {'body': {'r': (th, 0, 0)}}; sp = dict(fR=(-.10, -.10, .10, -.3, 0), fL=(.10, -.10, .10, -.3, 0), hR=(-.12, .12, .15, .3, 0), hL=(.12, .12, .15, .3, 0))
    IN = {'fR': (.98, .28, .10, 0, 0), 'fL': (-.92, .40, .02, 0, 0), 'hR': (.90, -.62, .10, 0, 0), 'hL': (-1.02, -.74, .0, 0, 0)}
    base = flow4([(0, merge(STAND, {'body': Lo(0, 0, 0)}), 'snap'), (3, merge(STAND, {'body': {'l': (0, .10, .22), 'r': (-.55, .05, 0)}}, jaw(.7, .6), chew(1.), eyes((-.6, .3), (.6, .3), 1.))), (8, merge(STAND, {'body': {'l': (0, .30, .62), 'r': (-1.55, .06, .04)}}, jaw(.9, .6), chew(1.), eyes((-.9, .3), (.9, .3), .8))),
        (14, merge(STAND, {'body': {'l': (0, .52, .20), 'r': (-2.85, .05, .06)}}, jaw(.7, .6), chew(1.), eyes((-1., 0), (.8, 0), .3)), 'out'), (n, merge(STAND, {'body': {'l': (0, .62, .15), 'r': (-2.85, .05, .06)}}, jaw(.42, .3), chew(.6), eyes((-1.2, .2), (.5, -.3), .0)))])
    def at(f):
        P = base(f); rock = .52 * math.exp(-(f - 14) / 10.) * math.cos(TAU * (f - 14) / 12.5) if f >= 14 else 0.
        if f >= 14: b = P['body']; P['body'] = {'l': (b['l'][0], .60 - .62 * rock + .06, -.9), 'r': (-2.97 + rock * .62 + (-2.85 + 2.97 - .3224) * math.exp(-(f - 14) / 2.), b['r'][1] + .10 * math.sin(TAU * (f - 14) / 17) * math.exp(-(f - 14) / 14), b['r'][2] + .16 * smooth(14, 40, f))}
        P['follow'] = Lo(smooth(1, 5, f))
        for i, k in enumerate(('hR', 'fL', 'hL', 'fR')):
            c = smooth(20 + 6 * i + 3 * (i == 3), 27 + 6 * i + 3 * (i == 3), f); a = sp[k]; tw = .10 * math.sin(f * 1.7 + i * 2) * (1 - c) * smooth(4, 10, f); e = smooth(0, 6, f); P['ik:' + k] = {'l': tuple(mix(a[j] * e, IN[k][j], c) + tw * (j == 2) for j in range(3)), 'r': (a[3] * e * (1 - c), (-.9 if k[1] == 'R' else .9) * c, 0)}; P['kn:' + k] = Lo(c)
        # the arms fly up, and are left lying where they fall
        k = smooth(8, 20, f); q = line(f, (0, 0), (4, 1), (30, 1)); P['CL'] = {'l': (.10 * q, .10 * q, .30 * q), 'r': (-.35 * q, .25 * q, 0)}; P['wL'] = Lo(k); z = .22 + .16 * bump(f, 20, 27) + .06 * bump(f, 27, 32); P['CLw'] = {'l': (1.18, 1.28, z), 'r': (-1.50, .0, -.55)}
        P['CR'] = {'l': (-.05 * q, .05 * q, .25 * q), 'r': (-.3 * q, 0, 0)}; P['wR'] = Lo(k); P['CRw'] = {'l': (-1.12, 1.38, .28 + .10 * bump(f, 21, 27)), 'r': (-1.7, 0, .5)}; return P
    _write(raw(u), n, at, SEC, None, None, False)
def flow4(keys):
    """moves_kit.play()'s curves, as a pose for any frame."""
    got = {}; K.play(types.SimpleNamespace(key=lambda f, P: got.__setitem__(f, P)), keys[-1][0], [(k[0], k[1], {'go': k[2]} if len(k) > 2 else {}) for k in keys]); return lambda f: {b: dict(v) for b, v in got[f].items()}
