"""For the units whose clips run on a rig of pseudo-bones (rigkit.Rig: 'ik:FR', 'follow', a pole that leads the hands): the same flowing keys as
moves_kit.play(), but every channel is left to the rig to solve. Load it with exec(open(os.path.join(os.path.dirname(__file__), '_ik.py')).read(), globals())."""

def cells(fn):
    """The names a function inside another one was made with (a unit whose clips are local functions)."""
    return {k: c.cell_contents for k, c in zip(fn.__code__.co_freevars, fn.__closure__ or ())}

def flow(keys):
    """keys: [(frame, pose[, go])]; gives pose(f). go: how it leaves this key: 'snap', 'in', 'out', 'hold'; default: flows through (see play())."""
    X = [k[0] for k in keys]; ch = {}
    F = [{(b, kk, i): z[i] for b, v in k[1].items() for kk, z in v.items() for i in range(3)} for k in keys]
    for c in {c for q in F for c in q}:
        y = [q.get(c, 1. if c[1] == 's' else 0.) for q in F]; ch[c] = (y, _slopes(X, y) if len(X) > 2 else [0.] * len(X))
    def at(f):
        f = clamp(f, X[0], X[-1]); i = max(k for k in range(len(X) - 1) if X[k] <= f); h = X[i + 1] - X[i]; t = (f - X[i]) / h; go = keys[i][2] if len(keys[i]) > 2 else None; P = {}
        for c, (y, m) in ch.items():
            if go: v = mix(y[i], y[i + 1], t if go == 'snap' else ease_in(t, 2.) if go == 'in' else ease_out(t, 2.) if go == 'out' else smooth(.45, 1., t))
            else: a, b = m[i] * h, m[i + 1] * h; v = (2 * t ** 3 - 3 * t * t + 1) * y[i] + (t ** 3 - 2 * t * t + t) * a + (-2 * t ** 3 + 3 * t * t) * y[i + 1] + (t ** 3 - t * t) * b
            P.setdefault(c[0], {}).setdefault(c[1], [0, 0, 0])[c[2]] = v
        return {b: {q: tuple(z) for q, z in v.items()} for b, v in P.items()}
    return at

def solve(u, rig, at, n, loop=False, sec=(), animate=None):
    """Keys every frame of at(f), solved by the rig, with its springs on top."""
    done = {}
    def P(f):
        if f not in done: done[f] = rig.resolve(at(f))
        return done[f]
    (animate or globals()['animate'])(u, P, n, loop=loop, sec=sec, step=1)

def paw(ph, stride, duty=.35, lift=.2, reach=.2, kick=.15, toe=.6, claw=.5, side=0.):
    """One foot of a beast's gallop at phase ph (0: it lands), as an 'ik:' entry. Planted it slides back at the ground's speed; in the air it is flung out kick
    behind, folded up, and reaches past the place where it will land before it comes down."""
    ph %= 1.; R_ = stride * duty / 2
    if ph < duty: s = ph / duty; p = toe * smooth(.6, 1., s); y = -R_ + 2 * R_ * s; z = .09 * math.sin(p)
    else:
        s = (ph - duty) / (1 - duty); v = 2 * R_ / duty * (1 - duty)      # it leaves and arrives at the ground's speed
        y = line_h(s, ((0, R_, v), (.2, R_ + kick, 0), (.82, -R_ - reach, 0), (1, -R_, v))); z = .09 * math.sin(toe) * (1 - s) ** 3 + lift * math.sin(PI * s ** .8) ** 1.2; p = line(s, (0, toe), (.3, toe + claw), (.8, -.35), (1, 0))
    return {'l': (side, y, z), 'r': (p, 0, 0)}
def line_h(s, pts):
    for a, b in zip(pts, pts[1:]):
        if s <= b[0]: h = b[0] - a[0]; t = (s - a[0]) / h; return (2 * t ** 3 - 3 * t * t + 1) * a[1] + (t ** 3 - 2 * t * t + t) * a[2] * h + (-2 * t ** 3 + 3 * t * t) * b[1] + (t ** 3 - t * t) * b[2] * h
    return pts[-1][1]
