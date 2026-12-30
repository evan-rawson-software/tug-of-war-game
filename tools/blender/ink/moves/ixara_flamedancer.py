"""Ixara Flamedancer: every move is dance. She runs on her toes with her ribbons behind her, sways and spins a ring on a finger when she waits, and throws out of a dancer's figures: an arabesque, a rising
backhand, a leap with a whole turn in it; her great fire is three turns on one toe with the rings circling her, and a pose for the gallery.
The rig is her own: a pose says where the ball of each foot stands, where each hand is and how its ring lies; legs and arms are solved from that. Hair, tail, ribbons and the skirt's petals are strings of
weights that are swung, blown and spun out by what the body does (cloth()), and lie on the ground when she does."""
import os
exec(open(os.path.join(os.path.dirname(__file__), '_ik.py')).read(), globals())
from mathutils import Vector as V, Matrix, Euler, Quaternion
Z = U.rest; GP, RING, BALL, SH, EL, WR, ANK, KNEE, HIP, grip_frame, frame, GRIP_R = (Z[k] for k in ('GP', 'RING', 'BALL', 'SH', 'EL', 'WR', 'ANK', 'KNEE', 'HIP', 'grip_frame', 'frame', 'GRIP_R'))
BN = U.BONES; ORDER_ = list(BN); I3 = Matrix.Identity(3); SDS = ((-1, 'R'), (1, 'L')); LOOP = {'R': 'loop', 'L': 'ring_L'}
rot = lambda r: Euler(r, 'XYZ').to_matrix(); Rz = lambda a: Matrix.Rotation(a, 3, 'Z'); Rx = lambda a: Matrix.Rotation(a, 3, 'X'); Ry = lambda a: Matrix.Rotation(a, 3, 'Y')
def fr3(x, y): x = x.normalized(); y = (y - x * y.dot(x)).normalized(); return Matrix((x, y, x.cross(y))).transposed()
R0 = {q: RING(s).to_3x3() for s, q in SDS}; G0 = {q: grip_frame(GP[s], R0[q] @ V((1, 0, 0)), EL[s]).to_3x3() for s, q in SDS}

# ---------------------------------------------------------------- a pose
def hand(x, y, z, d=(0, 0, 1), n=(1, 0, 0), e=None):
    """A hand at (x, y, z); its ring lies beyond it along d, its face toward n; e: which way the elbow points."""
    return dict(g=(x, y, z), d=d, n=n, e=e)
def foot(x=0, y=0, z=0, p=0, w=0, k=0): return (x, y, z, p, w, k)          # the ball of the foot from its place at rest; p: the heel up (minus: down); w: turned to her left; k: the knee turned out
def pose(hips=(0, 0, 0), hr=(0, 0, 0), sp=(0, 0, 0), ch=(0, 0, 0), hd=(0, 0, 0), turn=0., R=None, L=None, fr=foot(), fl=foot(), spin=(0, 0), big=(1, 1), free=(0, 0), cR=((0, 0, 1), (0, 0, 1)), cL=((0, 0, 1), (0, 0, 1)), tail=(0, 0, 0), tail2=(0, 0, 0), hair=(0, 0, 0), arms=(0, 0)):
    """spin: how far each ring is turned about its own middle; big: their size (0: gone); free: 1 = out of the hand, at cR / cL (middle, face; in the ground's frame, whatever her turn)."""
    P = {'hips': {'l': hips, 'r': hr}, 'spine': {'r': sp}, 'chest': {'r': ch}, 'head': {'r': hd}, 'turn': {'l': (turn, 0, 0)}, 'tail1': {'r': tail}, 'tail2': {'r': tail2}, 'hair': {'r': hair}}
    for i, (s, q) in enumerate(SDS):
        h = (R, L)[i]; f = (fr, fl)[i]; c = (cR, cL)[i]; P['h' + q] = {'l': h['g'], 'd': tuple(V(h['d']).normalized()), 'n': tuple(V(h['n']).normalized()), 'e': h['e'] or (s * .8, .5, -.4)}
        P['f' + q] = {'l': f[:3], 'r': f[3:]}; P['w' + q] = {'l': (spin[i], big[i], free[i])}; P['c' + q] = {'l': c[0], 'n': tuple(V(c[1]).normalized())}
    return P
def more(P, **k):
    """The same pose with something added: more(P, hips=(0, 0, .02), sp=..., turn=...)."""
    Q = {b: dict(v) for b, v in P.items()}; W_ = dict(hips=('hips', 'l'), hr=('hips', 'r'), sp=('spine', 'r'), ch=('chest', 'r'), hd=('head', 'r'), R=('hR', 'l'), L=('hL', 'l'), turn=('turn', 'l'), tail=('tail1', 'r'), wR=('wR', 'l'), wL=('wL', 'l'), fr=('fR', 'l'), fl=('fL', 'l'))
    for a, v in k.items(): b, c = W_[a]; v = (v, 0, 0) if not hasattr(v, '__len__') else v; Q[b][c] = tuple(x + y for x, y in zip(Q[b][c], v))
    return Q

# ---------------------------------------------------------------- solving it. W: every bone's matrix in the unit's frame, before `turn`
def two(S, T_, a, b, pole):
    """The joint between S and T_ (lengths a, b), bent toward pole; and T_ as far as it can be reached."""
    d = T_ - S; L = clamp(d.length, abs(a - b) + 1e-3, (a + b) * .9985); d.normalize(); pole = V(pole); pole = pole - d * pole.dot(d); pole = pole.normalized() if pole.length > 1e-4 else V((0, 0, -1))
    c = clamp((a * a + L * L - b * b) / (2 * a * L), -1, 1); return S + d * c * a + pole * math.sqrt(max(0, 1 - c * c)) * a, S + d * L
SHORT = []
def body(P):
    out = {}; W = {}
    def put(b, r=I3, l=V((0, 0, 0)), world=None, s=1.):
        p = BN[b][0]; base = (W[p] @ Matrix.Translation(H[b] - H[p])) if p else Matrix.Translation(H[b])
        if world is not None: r = base.to_3x3().inverted() @ world
        M = Matrix.Translation(l) @ r.to_4x4(); W[b] = base @ M; out[b] = [r.to_quaternion(), V(l), s]
    put('root'); put('hips', rot(P['hips']['r']), V(P['hips']['l'])); [put(b, rot(P[b]['r'])) for b in ('spine', 'chest', 'head')]
    for s, q in SDS:          # legs: the ball of the foot stands, the ankle over it, the knee between
        sd = '_' + q; x, y, z = P['f' + q]['l']; p, w, k = P['f' + q]['r']; w = w - .0 * s; Rf = Rz(w) @ Rx(p); at_ = BALL[s] + V((x, y, z)); an = at_ + Rf @ (ANK[s] - BALL[s])
        S_ = (W['hips'] @ Matrix.Translation(H['thigh' + sd] - H['hips'])).to_translation(); a, b = (KNEE[s] - HIP[s]), (ANK[s] - KNEE[s]); hy = W['hips'].to_3x3() @ V((s * (.22 + k), -1, 0)); kn = V((0, -1, 0)); pole = Rz(w) @ V((s * (.12 + k), -1, 0)) * .6 + hy * .4 + V((0, 0, .15 + .25 * max(0, z)))
        E, T_ = two(S_, an, a.length, b.length, pole); SHORT.append((round((T_ - an).length, 3), q)) if (T_ - an).length > .012 else None; n = (T_ - E).cross(E - S_); n = n if n.length > 1e-5 else V((-1, 0, 0)); A = fr3(E - S_, n) @ fr3(a, V((-1, 0, 0))).inverted()
        put('thigh' + sd, world=A); lo = (A @ b).rotation_difference(T_ - E).to_matrix() @ A; put('shin' + sd, world=lo); put('foot' + sd, world=Rf); air = smooth(.02, .12, z); put('toe' + sd, world=Rz(w) @ Rx(p * mix(.12 if p > 0 else .9, .85, air)))
    for i, (s, q) in enumerate(SDS):          # arms
        sd = '_' + q; h = P['h' + q]; d, n = V(h['d']), V(h['n']); F_ = frame((0, 0, 0), d, n).to_3x3(); g = V(h['l']); S_ = (W['chest'] @ Matrix.Translation(H['arm' + sd] - H['chest'])).to_translation(); a, b = EL[s] - SH[s], WR[s] - EL[s]
        E = S_ + V(h['e']).normalized() * a.length
        for _ in range(4): Rh = grip_frame(g, F_ @ V((1, 0, 0)), E).to_3x3() @ G0[q].inverted(); wr = g - Rh @ (GP[s] - WR[s]); E, T_ = two(S_, wr, a.length, b.length, h['e'])
        n_ = (T_ - E).cross(E - S_); n_ = n_ if n_.length > 1e-5 else V((s, 0, 0)); n0 = b.cross(a); A = fr3(E - S_, n_) @ fr3(a, n0).inverted(); put('arm' + sd, world=A); lo = (A @ b).rotation_difference(T_ - E).to_matrix() @ A; put('fore' + sd, world=lo); put('hand' + sd, world=Rh)
        g = W['hand' + sd] @ (GP[s] - WR[s]); spin, big, free = P['w' + q]['l']; c0 = g + F_ @ V((0, 0, GRIP_R * smooth(0., .35, big))); Rr = F_ @ Ry(spin)          # the ring
        if free > 1e-3:
            fc, fn_ = V(P['c' + q]['l']), V(P['c' + q]['n']); tb = Rz(-P['turn']['l'][0]); fc = tb @ fc; Ff = tb @ frame((0, 0, 0), (0, -1, 0), fn_).to_3x3() @ Ry(spin); c0 = c0.lerp(fc, free); Rr = Rr.to_quaternion().slerp(Ff.to_quaternion(), free).to_matrix()
        b_ = LOOP[q]; base = W['hand' + sd] @ Matrix.Translation(H[b_] - H['hand' + sd]); L_ = base.inverted() @ (Matrix.Translation(c0) @ (Rr @ R0[q].inverted()).to_4x4()); put(b_, L_.to_3x3(), L_.to_translation(), s=max(.01, big))
    return W, out

# ---------------------------------------------------------------- what swings: strings of weights
CH = {'hair': dict(k=42, g=6., c=4., d=2., cap=(1.25, 1.1, 1.1)), 'tail': dict(k=150, g=0., c=2., d=13., cap=(.9, .9, .9, .9)), 'rib': dict(k=7, g=5., c=5., d=0., cap=(2.6, 1.3, 1.3)), 'pet': dict(k=70, g=5., c=4., d=4., cap=(1.05, .95))}          # k: how hard each is pulled to its place, g: its weight, c: the air's drag, d: how much of the body's own movement it takes on, cap: how far each link may bend
def cloth(poses, loop_=False, wind=(0, 0, 0), sub=8, limp=None):
    """poses: [(W, turn, P)] a frame each. Gives, a frame each, the turn of every swinging bone against its parent. wind: metres a second (the run's own). limp: (from, to), frames in which all of it loses its spring and only hangs and lies."""
    n = len(poses); cyc_ = 4 if loop_ else 1; st = {}; out = [{} for _ in range(n)]; wind = V(wind); dt = 1 / 24 / sub
    T4 = [Matrix.Rotation(t, 4, 'Z') for _, t, _ in poses]
    def seg(f): W, t, P = poses[f]; M = T4[f]; return {b: M @ W[b] for b in ('hips', 'spine', 'chest', 'head', 'fore_R', 'fore_L', 'thigh_R', 'thigh_L', 'shin_R', 'shin_L', 'foot_R', 'foot_L')}
    WS = [seg(f) for f in range(n)]
    def caps(X):          # the body as fat lines: the trunk, the thighs, the shins
        p = lambda b: X[b].to_translation(); hp = p('hips'); c = [(hp, X['chest'] @ V((0, 0, .14)), .125)]
        for sd in ('_R', '_L'): c += [(p('thigh' + sd), p('shin' + sd), .098), (p('shin' + sd), p('foot' + sd), .062)]
        return c + [(p('head') + V((0, 0, .05)), p('head') + V((0, 0, .16)), .115)]
    CP = [caps(X) for X in WS]
    def out_of(x, cs, r, only):
        for i, (a, b, q) in enumerate(cs):
            if i not in only: continue
            ab = b - a; t = clamp((x - a).dot(ab) / max(ab.length_squared, 1e-9)); c = a + ab * t; d = x - c; l = d.length; m = q + r
            if 1e-6 < l < m: x = c + d * (m / l)
        return x
    seq = [(f, c == cyc_ - 1) for c in range(cyc_) for f in range(n)]; prev = None
    for f, last in seq:
        X1 = WS[f]; X0 = WS[prev] if prev is not None else X1; m = sub if prev is not None else 60
        for ci, (kind, bones, end) in enumerate(Z['chains']):
            K = CH[kind]; lm = smooth(*limp, f) if limp else 0.; par = BN[bones[0]][0]; pts = [H[b] for b in bones] + [V(end)]; rv = [pts[i + 1] - pts[i] for i in range(len(bones))]; key = bones[0]; P = poses[f][2]; only = {'pet': (1, 2, 3, 4), 'rib': (0, 1, 2, 3, 4), 'hair': (0, 5), 'tail': (1, 2)}[kind]
            q0, q1 = X0[par].to_quaternion(), X1[par].to_quaternion(); q1 = -q1 if q0.dot(q1) < 0 else q1; a0, a1 = X0[par] @ (pts[0] - H[par]), X1[par] @ (pts[0] - H[par]); bias = [rot(P.get(b, {}).get('r', (0, 0, 0))).to_quaternion() for b in bones]
            if key not in st:
                x = []; c = a1; Q = q1
                for i, v in enumerate(rv): Q = Q @ bias[i]; c = c + Q @ v; x.append(c)
                st[key] = [x, [V((0, 0, 0)) for _ in rv]]; m = 720
            x, v = st[key]; va = (a1 - a0) * 24
            for j in range(m):
                t = (j + 1) / m; Q = q0.slerp(q1, t) if prev is not None else q1; h = a0.lerp(a1, t) if prev is not None else a1; Qs = []
                for i, r in enumerate(rv):
                    L = r.length; Q = Q @ bias[i]; want = h + Q @ r; o = x[i]; k_ = K['k'] * (1. if i == 0 else .8) * (1 - (.93 if kind != 'pet' else .75) * lm); acc = (want - o) * k_ * (6. / (6. + i)) + V((0, 0, -mix(K['g'], 9., lm))) + (wind - v[i]) * (K['c'] + 3 * lm) + ((v[i - 1] if i else va) - v[i]) * K['d']; nv = v[i] + acc * dt; p = o + nv * dt
                    p = h + (p - h).normalized() * L
                    if kind in ('rib', 'pet', 'hair'): p = out_of(p, CP[f], {'pet': .030, 'rib': .02, 'hair': .035}[kind], only)
                    if p.z < .035: p.z = .035
                    d_ = (p - h).normalized(); w_ = (Q @ r).normalized(); an = w_.angle(d_, 0.); cp = K['cap'][i]
                    if an > cp: d_ = w_.slerp(d_, min(1., cp * (1 + .5 * lm) / an))
                    p = h + d_ * L; v[i] = (p - o) / dt; vm = v[i].length; v[i] = v[i] * (14 / vm) if vm > 14 else v[i]; x[i] = p
                    Q = (Q @ r).rotation_difference(p - h) @ Q; Qs.append(Q); h = p
            if last:
                Q = q1
                for b, q in zip(bones, Qs): out[f][b] = Q.inverted() @ q; Q = q
        prev = f
    return out
STILL = {}
def settled(out, n, over=6):
    """A one-off clip ends as she stands: what still swings comes to rest in its last frames."""
    if not STILL: STILL.update(cloth([(body(stand())[0], 0., stand())], sub=4)[0])
    for f in range(n - over, n + 1): t = smooth(n - over - 1, n, f); out[f] = {b: q.slerp(STILL[b], t) if q.dot(STILL[b]) >= 0 else q.slerp(-STILL[b], t) for b, q in out[f].items()}
    return out

def bake(u, n, at, loop_=False, wind=(0, 0, 0), stay=False, limp=None):
    """Keys a clip on every frame: at(f) gives a pose."""
    SHORT.clear(); fr_ = list(range(n if loop_ else n + 1)); S_ = []
    for f in fr_: P = at(f); k = len(SHORT); W, o = body(P); SHORT[k:] = [(f, *x) for x in SHORT[k:]]; S_.append((W, P['turn']['l'][0], P, o))
    if SHORT and os.environ.get('SAY'): print('LEG SHORT in a clip of', n, SHORT)
    sw = cloth([s[:3] for s in S_], loop_, wind, limp=limp); mem = {}; sw = sw if loop_ or stay else settled(sw, n)
    for f in fr_ + ([n] if loop_ else []):
        W, t, P, o = S_[f % len(S_)]; K_ = {}
        for b, (q, l, s) in o.items(): K_[b] = (q, l, s)
        for b, q in sw[f % len(S_)].items(): K_[b] = (q, V((0, 0, 0)), 1.)
        K_['root'] = (Rz(t).to_quaternion(), V((0, 0, 0)), 1.); Q_ = {}
        for b, (q, l, s) in K_.items():
            e = q.to_euler('XYZ')
            if b in mem: e.make_compatible(mem[b])
            mem[b] = e.copy(); Q_[b] = {'r': tuple(e), 'l': tuple(l), 's': (s, s, s)}
        if b == 'root' or True: Q_['root']['r'] = (0, 0, t)
        u.key(f, Q_)

# ================================================================ her figures
UPR = hand(-.28, .44, 1.87, d=(-.12, .80, .85), n=(1., -.28, .05), e=(-1, .5, .1))          # the right ring over and behind her
OUTL = hand(.38, -.42, 1.26, d=(.12, -1., .28), n=(1., .10, .12), e=(.9, .2, -.5))          # the left one held out before her
def stand(k=0.):
    return pose(hips=(-.070, .085, -.050), hr=(-.06, -.20, -.28), sp=(-.12, .20, .02), ch=(-.13, .15, -.14), hd=(.08, -.14, .36), R=UPR, L=OUTL, fr=foot(.03, .17, 0, .02, -.55, .2), fl=foot(-.05, -.245, 0, .46, .12, .1), tail=(0, 0, .3))

def gone(at, hit, back=(15, 18), q='R'):
    """The ring leaves her hand on frame hit; it flares up again between the fingers, spinning, in the frames of back."""
    a, b = back
    def f_(f):
        P = at(f); x = P['w' + q]['l']; k = 1. if f <= hit - 1 else 0. if f < a else smooth(a, b, f) * (1 + .22 * bump(f, a + 1, b + 3)); P['w' + q] = {'l': (x[0] - 5. * (1 - smooth(a, b + 2, f)) * (f >= hit), k, x[2])}; return P
    return f_

def act_idle(u):
    # hips drawing a slow eight and the shoulders answering; she sets the ring on her left hand spinning round a finger, beats time twice with the pointed foot, and tosses the whip of hair
    n = 72
    def at(f):
        t = TAU * f / n; a, b = math.sin(t), math.sin(2 * t); br = math.sin(3 * t); w = smooth(16, 50, f); go = bump(f, 14, 52); tap = max(bump(f, 53, 60), bump(f, 61, 68)); tos = bump(f, 30, 44)
        return pose(hips=(-.070 + .085 * a, .085 + .030 * b, -.050 + .014 * br - .030 * abs(a)), hr=(-.06, -.20 - .20 * a, -.28 + .18 * b), sp=(-.12 + .02 * br, .20 + .23 * a, .02 - .08 * b), ch=(-.13 - .04 * br, .15 + .21 * a, -.14 - .14 * b), hd=(.08 - .16 * tos, -.14 - .14 * a - .26 * tos, .36 + .12 * b),
                    R=hand(-.28 - .12 * go, .44 + .12 * go + .05 * a, 1.87 - .40 * go + .035 * br, d=(-.12 - .13 * go, .80 + .35 * go, .85 - .42 * go), n=(1., -.28 + .15 * a, .05 + .25 * go), e=(-1, .5, .1 - .3 * go)),
                    L=hand(.38 + .03 * a, -.42 + .05 * go, 1.26 + .36 * go + .03 * b, d=(.12, -1. + .75 * go, .28 + .9 * go), n=(1., .10, .12), e=(.9, .2, -.5)),
                    fr=foot(.03, .17, 0, .02, -.55, .2), fl=foot(-.05, -.245, .090 * tap, .46 + .25 * tap, .12, .1 + .1 * tap), spin=(.25 * a, 3 * TAU * w), tail=(.10 * b, .12 * a, .3 + .35 * math.sin(t + .8)), tail2=(.15 * a, 0, .3 * a), hair=(0, 0, .15 * a))
    bake(u, n, at, True)

SPEED = 2.6          # metres a second: between her pace at a usual unit's size (2.92) and at a hero's (2.33)
STRIDE = SPEED * 18 / 24
def trip(ph, S, duty=.34, x=0., kick=.20, reach=.10):
    """The ball of one foot in a run on the toes: it stands a moment, the heel flies up behind, and it comes down pointed."""
    ph %= 1.; A = S * duty / 2
    if ph < duty: s = ph / duty; return foot(x, -A + 2 * A * s, 0, line(s, (0, .30), (.35, .12), (1, .85, 'in')))
    s = (ph - duty) / (1 - duty); v = 2 * A / duty * (1 - duty); y = line_h(s, ((0, A, v), (.22, A + kick, 0), (.84, -A - reach, 0), (1, -A, v)))
    return foot(x, y, .40 * math.sin(PI * s ** .72) ** 1.25, line(s, (0, .85), (.28, 1.55), (.74, .25), (1, .30)))
def act_walk(u):
    # a light run on her toes, the rings held out behind her like wings and beating a little, everything she wears lying on the wind
    n = 18
    def at(f):
        ph = f / n; t = TAU * ph; c, s = math.cos(t), math.sin(t); up = cyc(2 * ph, (.0, -.020), (.30, -.085), (.60, .015), (.84, .055)); wing = cyc(2 * ph, (.05, .02), (.36, -.05), (.80, .06))
        w = lambda q, k: hand(q * (.60 - .02 * k), .12 + .17 * k, 1.33 + wing + .7 * up, d=(q * .42, .80 - .25 * k, .42 + 2.5 * wing), n=(-q * .16, .12, .95), e=(q * .7, .5, -.5))
        return pose(hips=(.022 * s, -.02, -.015 + up), hr=(.24, .07 * s, .20 * c), sp=(.02 + .4 * up, -.05 * s, -.16 * c), ch=(-.08 - .5 * up, -.05 * s, -.22 * c), hd=(-.16 + .3 * up, 0, .18 * c), R=w(-1, c), L=w(1, -c), fr=trip(ph, STRIDE, x=.05), fl=trip(ph + .5, STRIDE, x=-.05), spin=(-TAU * ph, TAU * ph), tail=(-.30 + .8 * up, 0, .16 * s), tail2=(.1, 0, .22 * s), hair=(-.1, 0, 0))
    bake(u, n, at, True, wind=(0, SPEED * 1.15, .55))

HIT = HIT2 = 9
def act_attack(u):
    # she turns her back on the foe with the ring stretched out behind her as far as it goes, unwinds, and lets it fly over the front foot, tipping after it into an arabesque: one long line from the hand to the lifted toes
    n = 22; S0 = stand()
    coil = pose(hips=(-.03, .13, -.17), hr=(.06, -.10, -.25), sp=(.02, -.10, -.25), ch=(-.05, -.14, -.35), hd=(.0, .10, 1.05), turn=-1.25, R=hand(-.66, .22, 1.24, d=(-.75, .60, -.10), n=(.25, .25, .95), e=(-.6, .3, -.7)), L=hand(.16, -.52, 1.36, d=(-.4, -.8, .4), n=(.4, .2, .9), e=(1, -.2, -.3)), fr=foot(.05, .20, 0, .0, -.25, .25), fl=foot(-.10, -.12, 0, .60, .5, .25), spin=(1.2, 0))
    cast = pose(hips=(-.02, -.16, -.05), hr=(.22, .04, .10), sp=(.06, .0, .12), ch=(.02, .02, .22), hd=(-.24, 0, -.18), turn=.05, R=hand(-.14, -.80, 1.40, d=(.05, -1, .16), n=(.45, .10, .88), e=(-.8, .1, -.5)), L=hand(.56, .20, 1.40, d=(.45, .85, .20), n=(-.5, .1, .85), e=(.8, .3, -.4)), fr=foot(.02, .46, .22, 1.10, -.1, .1), fl=foot(-.07, -.34, 0, .10, .1, .1), spin=(-1.5, 0))
    line_ = pose(hips=(-.03, -.24, -.045), hr=(.60, .03, .22), sp=(-.02, .0, .10), ch=(-.16, .04, .20), hd=(-.46, 0, -.24), turn=.12, R=hand(.10, -.82, 1.28, d=(.35, -.9, -.05), n=(.35, .10, .92), e=(-.8, 0, -.5)), L=hand(.62, .30, 1.36, d=(.45, .85, .30), n=(-.5, .1, .85), e=(.8, .3, -.4)), fr=foot(.06, .84, .84, 1.62, -.1, .15), fl=foot(-.07, -.34, 0, .34, .1, .05), spin=(-3, 0))
    back = pose(hips=(-.03, .0, -.07), hr=(.06, -.05, -.10), sp=(-.04, .05, .0), ch=(-.08, .05, -.04), hd=(-.04, 0, .15), turn=.02, R=hand(-.42, -.24, 1.52, d=(-.15, -.35, 1.), n=(1., -.3, .15), e=(-1, .2, -.2)), L=hand(.52, -.16, 1.24, d=(.35, -.8, .30), n=(.75, .15, .55), e=(.9, .3, -.5)), fr=foot(.04, .28, .10, .60, -.35, .2), fl=foot(-.06, -.31, 0, .12, .1, .1), spin=(0, 0))
    bake(u, n, gone(flow([(0, S0), (4, coil), (5, more(coil, hips=(0, .012, -.012), turn=-.10, R=(-.01, .02, .01)), 'snap'), (HIT, cast, 'out'), (12, line_), (14, more(line_, hips=(0, -.01, .012), hr=(.03, 0, 0), fr=(0, 0, .03))), (18.5, back), (n, S0)]), HIT))

def act_attack2(u):
    # the other way: she folds down over her left hip with the ring behind it, then steps through on the other foot and unrolls all the way up, the backhand opening her from the floor to the fingertips
    n = 22; S0 = stand()
    fold = pose(hips=(.05, .06, -.38), hr=(.36, .10, .30), sp=(.30, .12, .30), ch=(.24, .10, .36), hd=(-.42, -.05, -.95), turn=.62, R=hand(.30, -.16, .72, d=(.60, .75, -.15), n=(.15, -.30, .95), e=(-.5, -.9, -.1)), L=hand(.56, .34, 1.12, d=(.35, .80, .55), n=(.9, -.1, .3), e=(.9, .3, .1)), fr=foot(.06, .26, 0, .75, -.2, .1), fl=foot(.0, -.10, 0, .0, .25, .3), spin=(-1.5, 0))
    cast = pose(hips=(.0, -.16, -.06), hr=(.05, -.04, -.18), sp=(-.10, -.04, -.18), ch=(-.14, -.06, -.26), hd=(-.02, 0, .50), turn=-.22, R=hand(-.24, -.74, 1.56, d=(-.15, -1., .40), n=(.75, -.25, .60), e=(-.9, .1, -.4)), L=hand(.54, .26, 1.06, d=(.45, .75, -.35), n=(.80, -.2, .55), e=(.8, .4, -.2)), fr=foot(-.02, -.36, 0, .25, -.1, .1), fl=foot(-.02, .30, 0, .70, .3, .15), spin=(2., 0))
    open_ = pose(hips=(-.02, -.17, .025), hr=(-.10, -.08, -.26), sp=(-.14, -.06, -.18), ch=(-.16, -.06, -.28), hd=(-.04, .12, .66), turn=-.36, R=hand(-.10, .10, 2.08, d=(.05, .25, 1.), n=(1., -.2, .1), e=(-1, .2, .1)), L=hand(.62, .24, 1.02, d=(.55, .60, -.45), n=(.75, -.2, .6), e=(.8, .5, .1)), fr=foot(-.02, -.36, 0, .62, -.1, .1), fl=foot(-.02, .33, .07, 1.10, .3, .1), spin=(4., 0))
    back = pose(hips=(-.03, -.02, -.08), hr=(-.02, -.10, -.22), sp=(-.12, .05, -.02), ch=(-.14, .02, -.12), hd=(.02, 0, .35), turn=-.12, R=hand(-.36, .14, 1.88, d=(-.15, .35, 1.), n=(1., -.3, .1), e=(-1, .3, .1)), L=hand(.52, -.12, 1.12, d=(.4, -.7, .15), n=(.8, .1, .5), e=(.9, .3, -.4)), fr=foot(.02, -.08, .07, .4, -.35, .2), fl=foot(-.04, .02, .05, .6, .15, .1), spin=(TAU, 0))
    bake(u, n, gone(flow([(0, S0), (4.5, fold), (6, more(fold, hips=(0, .01, -.012), sp=(.03, 0, .03)), 'snap'), (HIT, cast, 'out'), (12, open_), (14, more(open_, hips=(0, 0, .010), ch=(-.03, 0, 0), R=(0, .02, .02))), (18.5, back), (n, S0)]), HIT2))

def act_throw(u):
    # the great throw: down into both knees, up off them in a leap with a whole turn in it, knee drawn up and both rings over her head; she lands reaching back, and the throw goes through the floor
    n = 36; S0 = stand(); T = -TAU
    dip = pose(hips=(.02, .05, -.33), hr=(.30, .06, .25), sp=(.18, .05, .18), ch=(.10, .05, .20), hd=(-.30, 0, -.45), turn=.75, R=hand(.12, -.52, .92, d=(.7, -.5, -.2), n=(.4, .1, .9), e=(-.8, -.3, -.2)), L=hand(.58, .24, .98, d=(.6, .7, -.2), n=(-.3, .1, .95), e=(.8, .4, 0)), fr=foot(.0, .10, 0, .15, -.3, .35), fl=foot(-.02, -.12, 0, .15, .4, .35))
    def air(k, z, w, **kw): return pose(hips=(0, .0, z), hr=(-.05, 0, 0), sp=(-.12, 0, 0), ch=(-.14, 0, -.05), hd=(.05, 0, .0), turn=w, R=hand(-.26, -.02, 2.08, d=(-.35, 0, 1.), n=(.2, -.95, .2), e=(-1, .1, -.2)), L=hand(.26, -.02, 2.08, d=(.35, 0, 1.), n=(-.2, -.95, .2), e=(1, .1, -.2)), fr=foot(.03, -.06, z + .36, .95, -.5, .75), fl=foot(-.08, .02, z + .04, 1.15, 0, 0), spin=(k, -k))
    land = pose(hips=(-.03, .12, -.12), hr=(.02, -.12, -.22), sp=(-.10, -.14, -.22), ch=(-.14, -.18, -.32), hd=(.05, .15, .95), turn=T - .75, R=hand(-.62, .26, 1.66, d=(-.55, .55, .55), n=(.45, -.55, .70), e=(-.8, .3, -.3)), L=hand(.34, -.50, 1.42, d=(.1, -1., .2), n=(.5, .1, .85), e=(1, 0, -.3)), fr=foot(.04, .24, 0, .05, -.3, .25), fl=foot(-.04, -.40, .22, .35, .1, .1), spin=(9, -9))
    down = pose(hips=(-.02, -.22, -.46), hr=(.52, .02, .12), sp=(.22, 0, .10), ch=(.16, 0, .22), hd=(-.62, 0, -.30), turn=T, R=hand(-.02, -1.00, .62, d=(.05, -1., -.10), n=(.25, -.15, .95), e=(-.8, .2, .2)), L=hand(.50, .30, 1.42, d=(.35, .60, .90), n=(.90, -.2, -.2), e=(.8, .1, .3)), fr=foot(.04, .57, 0, .85, -.1, .1), fl=foot(-.06, -.62, 0, -.10, .08, .25), spin=(12, -9))
    low = pose(hips=(-.02, -.24, -.50), hr=(.66, .02, .20), sp=(.24, 0, .12), ch=(.18, 0, .30), hd=(-.78, 0, -.36), turn=T + .05, R=hand(.16, -.98, .34, d=(.45, -.9, -.05), n=(.2, -.1, .97), e=(-.8, .2, .3)), L=hand(.52, .34, 1.52, d=(.35, .45, 1.), n=(.90, -.3, -.2), e=(.8, .1, .3)), fr=foot(.04, .60, 0, .95, -.1, .1), fl=foot(-.06, -.62, 0, -.10, .08, .25), spin=(14, -9))
    rise = pose(hips=(-.03, -.06, -.14), hr=(.10, -.04, -.10), sp=(-.02, .04, 0), ch=(-.06, .05, -.02), hd=(-.06, 0, .15), turn=T, R=hand(-.40, -.34, 1.40, d=(-.1, -.5, 1.), n=(1., -.3, .15), e=(-1, .2, -.3)), L=hand(.50, -.10, 1.30, d=(.35, -.75, .35), n=(.75, .1, .55), e=(.9, .3, -.5)), fr=foot(.03, .34, .05, .5, -.35, .2), fl=foot(-.05, -.40, 0, .10, .1, .1), spin=(4 * TAU - 7, -TAU - 3))
    at = flow([(0, S0), (5, dip), (6.5, more(dip, hips=(0, 0, -.015)), 'snap'), (9, air(2.5, .20, -1.3)), (11.5, air(5, .34, -3.3)), (14, air(7.5, .20, -5.4)), (17, land), (18, more(land, hips=(0, .01, -.02), turn=-.05), 'snap'), (20, down, 'out'), (23, low), (26, more(low, hips=(0, 0, .015))), (31.5, rise), (n, more(S0, turn=T, wR=(4 * TAU, 0, 0), wL=(-TAU * 2, 0, 0)))])
    bake(u, n, gone(at, 20, (28, 32)))

def _inferno(u):
    # her great fire: she gathers herself over her knees with the rings crossed, rises on one toe and goes round, two turns, the free leg whipping her on, the rings let go to circle her at arm's length;
    # then she stops dead, arms up, for the gallery
    n = 56; S0 = stand(); T = -2 * TAU
    gather = pose(hips=(.0, .06, -.42), hr=(.46, 0, .10), sp=(.34, 0, .08), ch=(.30, 0, .10), hd=(.10, 0, -.15), turn=.85, R=hand(.16, -.40, .72, d=(.6, -.4, .35), n=(.2, -.9, .3), e=(-.9, -.3, 0)), L=hand(-.16, -.46, .82, d=(-.6, -.4, .45), n=(-.2, -.9, .3), e=(.9, -.3, 0)), fr=foot(.02, .16, 0, .45, -.3, .4), fl=foot(-.02, -.06, 0, .25, .3, .4))
    AX = (-.102, .062)          # the ball of the left foot, on the spot she turns round
    def turn_(w, leg, z=.05, sway=0.):          # leg: 1 = out to the side, 0 = drawn up to the knee
        return pose(hips=(.02 - .10 * leg, .035, z), hr=(-.03, .10 * leg, 0), sp=(-.08, .03 * leg, 0), ch=(-.12, sway, 0), hd=(.02, -sway, 0), turn=w, R=hand(-.68, -.05, 1.50 + .05 * leg, d=(-1, 0, .10), n=(.1, 0, 1), e=(-.6, .5, -.6)), L=hand(.68, -.05, 1.50 + .05 * leg, d=(1, 0, .10), n=(-.1, 0, 1), e=(.6, .5, -.6)),
                    fr=foot(mix(.06, -.72, leg), mix(-.06, -.10, leg), mix(.42, .70, leg), mix(.95, 1.25, leg), mix(-.6, -1.35, leg), mix(.9, .1, leg)), fl=foot(*AX, 0, .72, .1, .05))
    fin = pose(hips=(-.05, .0, .02), hr=(-.10, -.16, -.20), sp=(-.20, .12, 0), ch=(-.26, .12, -.04), hd=(-.10, -.05, .22), turn=T, R=hand(-.24, .30, 2.02, d=(-.25, .75, 1.), n=(1., -.30, .1), e=(-1, .4, 0)), L=hand(.26, -.22, 2.06, d=(.25, -.70, 1.), n=(1., .30, .1), e=(1, -.2, 0)), fr=foot(.06, .10, 0, .30, -.5, .15), fl=foot(-.14, -.18, 0, .62, .25, .15))
    W0, W1 = 9., 41.
    base = flow([(0, S0), (5, gather), (7.5, more(gather, hips=(0, 0, -.02), sp=(.04, 0, 0))), (12, turn_(0, .9)), (16, turn_(0, 0)), (21, turn_(0, 1., sway=.06)), (25, turn_(0, 0)), (30, turn_(0, 1., sway=-.06)), (34, turn_(0, .0)), (38, turn_(0, .0, .03)), (42, fin), (44, more(fin, hips=(0, .012, -.012), sp=(-.03, 0, 0))), (48, fin), (n, S0)])
    def at(f):
        P = base(f); q = clamp((f - W0) / (W1 - W0)); w = line(f, (0, 0), (6, .85), (W0 - 1.5, .95)) if f < W0 - 1.5 else None          # one long turn: wound up, let go, even in the middle, spent at the end
        if w is None: s = (f - (W0 - 1.5)) / (W1 - W0 + 1.5); s = clamp(s); a = .16; b = .22; k = 1 / (1 - a / 2 - b / 2); g = (s * s / (2 * a) if s < a else s - a / 2 if s < 1 - b else 1 - b / 2 - a / 2 - (1 - s) ** 2 / (2 * b)) * k; w = mix(.95, T, g)
        P['turn'] = {'l': (w, 0, 0)}; fr_ = smooth(12, 15, f) * (1 - smooth(38, 42, f)); ph = 1.45 * w - .4; ex = .16 * bump(f, 24, 33); r = .98 + ex
        for q_, a in (('R', PI), ('L', 0.)):
            x = V((math.cos(ph + a), math.sin(ph + a), 0)); P['c' + q_] = {'l': tuple(x * r + V((0, 0, 1.42 + .16 * math.sin(ph + a - w * .5)))), 'n': tuple((V((0, 0, 1)) + x * .30).normalized())}; sg = 1 if q_ == 'R' else -1
            P['w' + q_] = {'l': (sg * (-2.2) * max(0, f - 8) * (1 - .0) if f < 42 else sg * (-2.2) * 34 + sg * (2.2 * 34 - 12 * TAU) * smooth(42, n, f), 1 + .12 * fr_, fr_)}
        return P
    bake(u, n, at)

def act_die(u):
    # struck out of a turn: it goes on without her, arms flung out, once round on one toe; then the knees go and she sinks out of it like a dropped scarf, down along her side, the hair and the ribbons last.
    # One ring drops where she stood and lies still; the other rolls off by itself and tips over
    n = 52; S0 = stand(); T = -TAU - 1.35
    hit = pose(hips=(.0, .10, .03), hr=(-.28, .0, -.2), sp=(-.34, .05, -.15), ch=(-.36, .05, -.2), hd=(-.45, .15, -.3), turn=-.9, R=hand(-.60, .16, 1.74, d=(-.6, .4, .7), n=(.6, -.6, .4), e=(-.8, .4, -.2)), L=hand(.60, .02, 1.70, d=(.7, .0, .7), n=(.2, -.8, .5), e=(.8, .4, -.2)), fr=foot(.06, .16, .10, .7, -.3, .2), fl=foot(-.10, .02, 0, .55, .1, .1))
    top = pose(hips=(.02, .12, .0), hr=(-.20, -.12, 0), sp=(-.26, -.10, 0), ch=(-.26, -.12, 0), hd=(-.35, -.25, .2), turn=-4.0, R=hand(-.66, .06, 1.52, d=(-1, 0, .3), n=(0, -1, 0), e=(-.8, .4, -.2)), L=hand(.66, .06, 1.62, d=(1, 0, .3), n=(0, -1, 0), e=(.8, .4, -.2)), fr=foot(.0, .10, .20, 1.0, -.4, .6), fl=foot(-.10, .04, 0, .70, .1, .1))
    sink = pose(hips=(-.06, .14, -.46), hr=(.02, -.34, 0), sp=(.06, -.28, 0), ch=(.06, -.26, .1), hd=(.15, -.40, .2), turn=-6.6, R=hand(-.62, .10, .92, d=(-1, 0, -.3), n=(0, -1, 0), e=(-.6, .5, .3)), L=hand(.42, -.10, 1.44, d=(1, 0, .3), n=(0, -1, 0), e=(.8, .1, -.4)), fr=foot(.02, .16, 0, .9, -.2, .1), fl=foot(-.08, .02, 0, .8, .1, .1))
    flat = pose(hips=(-.16, .06, -.870), hr=(.10, -1.40, .05), sp=(.12, -.10, 0), ch=(.10, -.02, .15), hd=(.05, .16, .30), turn=T, R=hand(-1.02, -.22, .070, d=(-1, 0, .1), n=(0, -1, 0), e=(-.3, -1, -.1)), L=hand(-.52, -.52, .085, d=(1, 0, .3), n=(0, -1, 0), e=(.4, -.6, .8)), fr=foot(.52, .06, .035, 1.2, -1.3, .1), fl=foot(.36, .16, .10, 1.3, -1.2, .1), tail=(0, .9, .4))
    base = flow([(0, S0, 'snap'), (3, hit), (10, top), (17, sink, 'in'), (25, flat), (28, more(flat, hips=(0, 0, .045), hr=(0, .06, 0), hd=(0, -.15, 0), R=(0, 0, .02), L=(0, 0, .02))), (32, flat), (n, flat)])
    def at(f):
        P = base(f); k = smooth(3, 5, f)
        # right: up out of the hand, down on its rim ahead of her, away in a curve, and over
        y0, x0 = -.30, -.55; roll = clamp((f - 13) / 26); d = 1 - (1 - roll) ** 1.9; a = d * 1.35; x, y = x0 - .10 - .45 * (1 - math.cos(a)), y0 - .25 - .62 * math.sin(a); tip = smooth(31, 42, f); fall_ = tip ** 2.2; wob = .10 * kit.ring((f - 42) / 24, 5, 7) if f > 42 else 0
        if f < 13: q = clamp((f - 3) / 10); c = V((-.62, .10, 1.95)).lerp(V((x0 - .10, y0 - .25, .315)), q); c.z += 4 * .32 * q * (1 - q)
        else: c = V((x, y, mix(.315, .045, fall_) + .05 * bump(f, 13, 17)))
        lean = mix(0, PI / 2, fall_) - wob; n_ = V((math.cos(a), -math.sin(a) * .9, 0)).normalized() * math.cos(lean) + V((0, 0, 1)) * math.sin(lean); P['cR'] = {'l': tuple(c), 'n': tuple(n_.normalized())}; P['wR'] = {'l': (-3. * clamp((f - 3) / 10) - 2.7 * d - .5 * tip, 1, k)}
        # left: straight down flat, a bounce, a shiver
        q = clamp((f - 3) / 12); c = V((.70, .02, 1.75)).lerp(V((.62, -.10, .045)), q ** 1.0); c.z = mix(1.75, .045, q ** 2) + .10 * bump(f, 15, 21); sh = .14 * kit.ring((f - 15) / 24, 4, 5) if f > 15 else 0; n_ = V((math.sin(5 * (1 - q)) * .8 + sh, sh * .5, .35 + .65 * q)); P['cL'] = {'l': tuple(c), 'n': tuple(n_.normalized())}; P['wL'] = {'l': (5 * q, 1, k)}
        return P
    bake(u, n, at, stay=True, limp=(16, 27))

# her long spin at the pace of a fight
act_inferno = retime(_inferno, (0, 0), (28, 18), (44, 29), (56, 38))
MOVES = {'throw': (20, .12), 'inferno': (18, .30)}
