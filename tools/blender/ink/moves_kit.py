"""Helpers for the units' own moves (tools/blender/ink/moves/<slug>.py): see docs/unit-moves.md. Every name here is there in a moves file,
beside those of the unit's old script. Axes of a pose: x to the unit's left (its _L side is +x), y back (-y is ahead), z up; turning about x by a
positive angle bows it forward, about z by a positive one turns it to its left."""
import math
PI = math.pi; TAU = 2 * math.pi

def clamp(x, a=0., b=1.): return max(a, min(b, x))
def mix(a, b, t): return a + (b - a) * t
def smooth(a, b, x): t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t)
def ease_out(t, p=3.): return 1 - (1 - clamp(t)) ** p          # fast, then slow: a blow that lands
def ease_in(t, p=3.): return clamp(t) ** p                      # slow, then fast: a fall
def ring(t, freq=2., decay=5.): return math.exp(-decay * t) * math.cos(TAU * freq * t) if t >= 0 else 0.    # what still quivers t seconds after a blow
def bump(t, a, b): return math.sin(PI * clamp((t - a) / (b - a))) if a < t < b else 0.                     # 0, up, 0

def cyc(ph, *pts):
    """A smooth loop through (phase, value) points: the shape of one channel over a walk. Phases 0..1, rising."""
    ph %= 1.; n = len(pts); i = max([k for k in range(n) if pts[k][0] <= ph], default=n - 1) if ph >= pts[0][0] else n - 1
    P = lambda k: (pts[k % n][0] + math.floor(k / n), pts[k % n][1])
    a, b, c, d = P(i - 1), P(i), P(i + 1), P(i + 2); q = ph if ph >= b[0] else ph + 1
    if i == n - 1 and ph < pts[0][0]: q = ph + 1
    t = clamp((q - b[0]) / max(1e-6, c[0] - b[0])); h = c[0] - b[0]; m1 = (c[1] - a[1]) / max(1e-6, c[0] - a[0]) * h; m2 = (d[1] - b[1]) / max(1e-6, d[0] - b[0]) * h
    return (2 * t ** 3 - 3 * t * t + 1) * b[1] + (t ** 3 - 2 * t * t + t) * m1 + (-2 * t ** 3 + 3 * t * t) * c[1] + (t ** 3 - t * t) * m2

def line(f, *pts):
    """One channel of a one-off clip: (frame, value) points, eased between them; (frame, value, 'in' | 'out' | 'lin') says how it leaves that point (default: both ends soft)."""
    if f <= pts[0][0]: return pts[0][1]
    for a, b in zip(pts, pts[1:]):
        if f <= b[0]:
            t = (f - a[0]) / (b[0] - a[0]); how = a[2] if len(a) > 2 else ''
            return mix(a[1], b[1], ease_in(t, 2.2) if how == 'in' else ease_out(t, 2.2) if how == 'out' else t if how == 'lin' else t * t * (3 - 2 * t))
    return pts[-1][1]

def step(ph, stride, duty=.5, lift=.2, toe=.5, heel=.25, tuck=0., ahead=0.):
    """One foot of a walk or run on the spot at phase ph (0: it lands ahead): (dy, dz, pitch) of the ankle from its rest place, as legs() takes them.
    stride: how far one loop carries the unit (speed * loop); duty: the share of the loop this foot stands (a walk .55 to .65, a run .3 to .45);
    lift: how high it swings; toe: how far it rolls off its toes; heel: how far the toes point up as it lands; tuck: a run's heel kicked up behind;
    ahead: shifts the whole path forward. While it stands it slides back at exactly the ground's speed, so it is seen to stand still."""
    ph %= 1.; R_ = stride * duty / 2
    if ph < duty:
        s = ph / duty; y = -R_ + 2 * R_ * s; p = mix(-heel, 0, clamp(s / .18)) if s < .5 else toe * smooth(.62, 1., s); z = 0.
    else:
        s = (ph - duty) / (1 - duty); e = s * s * (3 - 2 * s); y = R_ - 2 * R_ * e
        z = lift * math.sin(PI * s) ** .9 + tuck * bump(s, 0., .62); p = mix(toe + 1.2 * tuck, -heel, smooth(.05, .8, s)) + .5 * tuck * bump(s, 0, .7)
    return (y - ahead, z + .13 * math.sin(max(0., p)), p)

# ---------------------------------------------------------------- solving
def _rig(u):
    from rigkit import Rig
    if not hasattr(u, '_legs'):
        B = u.BONES; ch = {}
        for a, th, sh, ft, bend in (('_R', 'thigh_R', 'shin_R', 'foot_R', 1), ('_L', 'thigh_L', 'shin_L', 'foot_L', 1)):
            if all(b in B for b in (th, sh, ft)): ch[a] = (th, sh, ft, bend)
        u._legs = Rig(B, ch, body='hips' if 'hips' in B else next(iter(B)))
    return u._legs

def plant(u, P, fr=(0, 0, 0), fl=(0, 0, 0), wide=0., out=0.):
    """Puts both feet where they belong, whatever the root and the hips do (they may lean, turn and drop): fr, fl = (dy, dz, pitch) of each ankle from its
    rest place, as step() gives them, or (dx, dy, dz, pitch, yaw). wide: both feet that much farther out; out: toes turned out. Use it in place of legs()."""
    P = {k: v for k, v in P.items() if k not in ('thigh_R', 'shin_R', 'foot_R', 'thigh_L', 'shin_L', 'foot_L')}
    for sd, q, s in (('_R', fr, -1), ('_L', fl, 1)):
        dx, dy, dz, p, w = (0, *q, 0) if len(q) == 3 else q; P['ik:' + sd] = {'l': (dx + s * wide, dy, dz), 'r': (p, 0, w + s * out)}
    aims = P.pop('aims', None); P = _rig(u).resolve(P)
    if aims is not None: P['aims'] = aims
    return P

def _mat(r):
    from mathutils import Euler
    return Euler(r, 'XYZ').to_matrix()

def grab(u, P, sd, to, grip=None, elbow=None, arm='arm', fore='fore', hand='hand'):
    """One hand's grip on a point of the unit's frame: solves arm + forearm. sd: '_R' or '_L' (or a rider's: arm='rarm' ...). grip: the point it holds with, from
    the hand's joint (default: the old script's GRIP). elbow: which way the elbow points, in the unit's frame (default: out, back and down).
    The hand's own turn (P['hand_R']) is kept. Out of reach: the arm is stretched toward it."""
    from mathutils import Matrix, Vector as V
    a_, f_, h_ = arm + sd, fore + sd, hand + sd; rig = _rig(u); H_ = u.H; P = dict(P); s = 1 if sd == '_L' else -1
    if grip is None: grip = u.old.get('GRIP', (0, 0, 0))
    par = u.BONES[a_][0]; Mp = rig.fk(P, par) @ Matrix.Translation(H_[a_] - H_[par]); S = Mp.to_translation(); Rp = Mp.to_3x3().normalized()
    a = H_[f_] - H_[a_]; b = (H_[h_] - H_[f_]) + _mat(P.get(h_, {}).get('r', (0, 0, 0))) @ V(grip); d = V(to) - S; L = clamp(d.length, abs(a.length - b.length) + 1e-3, (a.length + b.length) * .999); d = d.normalized()
    pole = V(elbow or (.75 * s, .55, -.6)); pole = pole - d * pole.dot(d); pole = pole.normalized() if pole.length > 1e-4 else V((0, 0, -1))
    c = (a.length_squared + L * L - b.length_squared) / (2 * a.length * L); al = math.acos(clamp(c, -1, 1)); E = d * math.cos(al) * a.length + pole * math.sin(al) * a.length; T = d * L
    def fr(x, y): x = x.normalized(); y = (y - x * y.dot(x)).normalized(); return Matrix((x, y, x.cross(y))).transposed()
    n = (T - E).normalized().cross(E.normalized()); n = n if n.length > 1e-4 else d.cross(pole)
    A = Rp.inverted() @ fr(E, n) @ fr(a, V((1, 0, 0))).inverted(); loc = (Rp @ A).inverted() @ (T - E); F = b.rotation_difference(loc).to_matrix()
    mem = u.__dict__.setdefault('_arms', {})
    for bone, M in ((a_, A), (f_, F)):
        e = M.to_euler('XYZ'); old = mem.get(bone)
        if old is not None: e.make_compatible(old)
        mem[bone] = e.copy(); P[bone] = {**P.get(bone, {}), 'r': tuple(e)}
    return P

def hold(u, P, right=None, left=None, grip=None, lgrip=None, relbow=None, lelbow=None):
    """Both hands on their marks (points of the unit's frame): see grab(). A left mark given as a name or a (bone, point) pair follows that bone: a second hand on a shaft."""
    if P is None: u._arms = {}; return
    if right is not None: P = grab(u, P, '_R', right, grip, relbow)
    if left is not None:
        if isinstance(left, tuple) and isinstance(left[0], str): left = on(u, P, *left)
        P = grab(u, P, '_L', left, lgrip if lgrip is not None else grip, lelbow)
    return P

def on(u, P, bone, point):
    """Where a point of a bone (from its joint, as at rest) is in pose P, its aim included."""
    from mathutils import Vector as V
    M = _rig(u).fk({k: v for k, v in P.items() if k != 'aims'}, bone); R_ = M.to_3x3()
    aim = P.get('aims', {}).get(bone)
    if aim is not None:
        from mathutils import Matrix
        R_ = Matrix.Rotation(aim[2], 3, 'Z') @ Matrix.Rotation(aim[1], 3, 'Y') @ Matrix.Rotation(aim[0], 3, 'X')
    return M.to_translation() + R_ @ V(point)

# ---------------------------------------------------------------- whole clips
def loop(u, n, at, cloth=(), every=1):
    """Keys a loop: at(f) gives the pose at frame f; the last frame is the first one again."""
    hold(u, None); first = None
    for f in range(0, n, every):
        P = at(f); first = first or P; u.key(f, P)
    u.key(n, first)
    if cloth: u.old['secondary'](u, n, list(cloth), loop=True)

def _slopes(x, y):
    """Slopes that go through the keys in one sweep and never beyond them: a channel only stops where it turns back."""
    n = len(x); h = [x[i + 1] - x[i] for i in range(n - 1)]; d = [(y[i + 1] - y[i]) / h[i] for i in range(n - 1)]; m = [0.] * n
    for i in range(1, n - 1):
        if d[i - 1] * d[i] > 0: w1 = 2 * h[i] + h[i - 1]; w2 = h[i] + 2 * h[i - 1]; m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    return m

def play(u, n, keys, cloth=(), after=None):
    """Keys a one-off clip on every frame, so that feet and hands stay put between the poses. keys: [(frame, pose, how)], how a dict (or left out):
      R, L: the hands' marks in the unit's frame; fr, fl: the feet as plant() takes them; relbow, lelbow; grip, lgrip (these two aren't blended)
      go: how it leaves this key: 'snap' (at full speed at once: the blow), 'in' (slow, then fast), 'out' (fast, then slow), 'hold' (stays, then goes); default: flows through.
    A pose is {bone: R(...) | Lo(...)}, with 'aims'. Hands or feet given in one key must be given in all. after(f, P): a last touch on each frame's solved pose (a shiver, a dropped weapon)."""
    hold(u, None); ks = [(k[0], k[1], k[2] if len(k) > 2 else {}) for k in keys]; X = [k[0] for k in ks]; ch = {}
    def flat(P, how):
        o = {}
        for b, v in P.items():
            if b == 'aims': o.update({('aims', q, i): a[i] for q, a in v.items() for i in range(3)}); continue
            for kk, z in v.items(): o.update({(b, kk, i): z[i] for i in range(3)})
        for q in ('R', 'L', 'fr', 'fl', 'relbow', 'lelbow'):
            if q in how and not (isinstance(how[q], tuple) and isinstance(how[q][0], str)): o.update({('how', q, i): z for i, z in enumerate(how[q])})
        return o
    F = [flat(P, h) for _, P, h in ks]
    for c in {c for q in F for c in q}:
        y = [q.get(c, 1. if c[1] == 's' else 0.) for q in F] if c[0] not in ('aims', 'how') else [next((F[j][c] for j in sorted(range(len(F)), key=lambda j: abs(j - i)) if c in F[j])) for i in range(len(F))]
        ch[c] = (y, _slopes(X, y) if len(X) > 2 else [0.] * len(X))
    def val(c, f):
        y, m = ch[c]
        if f <= X[0]: return y[0]
        if f >= X[-1]: return y[-1]
        i = max(k for k in range(len(X) - 1) if X[k] <= f); h = X[i + 1] - X[i]; t = (f - X[i]) / h; go = ks[i][2].get('go')
        if go == 'snap': return mix(y[i], y[i + 1], t)
        if go == 'in': return mix(y[i], y[i + 1], ease_in(t, 2.))
        if go == 'out': return mix(y[i], y[i + 1], ease_out(t, 2.))
        if go == 'hold': t = smooth(.45, 1., t); return mix(y[i], y[i + 1], t)
        a, b = m[i] * h, m[i + 1] * h; return (2 * t ** 3 - 3 * t * t + 1) * y[i] + (t ** 3 - 2 * t * t + t) * a + (-2 * t ** 3 + 3 * t * t) * y[i + 1] + (t ** 3 - t * t) * b
    names = [h for _, _, h in ks if h]; named = {q: h[q] for h in names for q in ('L', 'R') if q in h and isinstance(h[q], tuple) and isinstance(h[q][0], str)}
    for f in range(n + 1):
        P = {}; how = {}
        for c in ch:
            v = val(c, f)
            if c[0] == 'aims': P.setdefault('aims', {}).setdefault(c[1], [0, 0, 0])[c[2]] = v
            elif c[0] == 'how': how.setdefault(c[1], {})[c[2]] = v
            else: P.setdefault(c[0], {}).setdefault(c[1], [1, 1, 1] if c[1] == 's' else [0, 0, 0])[c[2]] = v
        P = {b: ({q: tuple(z) for q, z in v.items()}) for b, v in P.items()}; how = {q: tuple(v[i] for i in sorted(v)) for q, v in how.items()}
        if 'fr' in how or 'fl' in how: P = plant(u, P, how.get('fr', (0, 0, 0)), how.get('fl', (0, 0, 0)))
        L_ = named.get('L', how.get('L')); R_ = named.get('R', how.get('R')); k0 = next((h for h in names if 'grip' in h or 'lgrip' in h), {})
        P = hold(u, P, R_, L_, k0.get('grip'), k0.get('lgrip'), how.get('relbow'), how.get('lelbow'))
        if after: P = after(f, P) or P
        u.key(f, P)
    if cloth: u.old['secondary'](u, n, list(cloth))

def retime(fn, *pts):
    """The same clip at another pace: pts = (frame as made, frame it is played on), rising, from the first frame to the last. A long move made short enough for a fight without hurrying its great moment."""
    def run(u):
        import kit
        fn(u)
        def at(x):
            for a, b in zip(pts, pts[1:]):
                if x <= b[0]: return a[1] + (x - a[0]) * (b[1] - a[1]) / (b[0] - a[0])
            return pts[-1][1] + x - pts[-1][0]
        for c in kit.fcurves_of(u.ao.animation_data.action):
            for k in c.keyframe_points: h, m, l = (at(q[0]) for q in (k.handle_left, k.co, k.handle_right)); k.handle_left[0], k.co[0], k.handle_right[0] = h, m, l
            c.update()
    return run
