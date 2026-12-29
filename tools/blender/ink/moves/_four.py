"""Helpers for beasts on four legs, on rigkit's leg solver (moves_kit's plant() and play() know two feet). Load it with
exec(open(os.path.join(os.path.dirname(__file__), '_four.py')).read(), globals()). Feet: fR, fL (fore), hR, hL (hind).
A pose is {bone: R(...)}, with feet as on(fR=(dy, dz, pitch), hL=(dx, dy, dz, pitch, yaw), ...): each ankle's way from its rest place and the foot's turn, both in the
ground's frame whatever the body does; a foot left out stands at rest. 'follow': ride(1.) lets the feet ride with the body (falls)."""
import types, rigkit, moves_kit as K
from race_orcbeasts import S as Sec, _get as _chan
from mathutils import Matrix, Euler, Vector
CH4 = {'fR': ('fleg_R', 'fshin_R', 'foot_R', 1), 'fL': ('fleg_L', 'fshin_L', 'foot_L', 1), 'hR': ('hleg_R', 'hshin_R', 'hfoot_R', -1), 'hL': ('hleg_L', 'hshin_L', 'hfoot_L', -1)}
def rig4(u):
    if not hasattr(u, '_four'): u._four = rigkit.Rig(u.BONES, CH4, body='body')
    return u._four
def on(**k):
    out = {}
    for f, q in k.items(): dx, dy, dz, p, w = (0, *q, 0) if len(q) == 3 else q; out['ik:' + f] = {'l': (dx, dy, dz), 'r': (p, 0, w)}
    return out
def ride(w): return {'follow': {'l': (w, 0, 0)}}
def paces(t, S_, **k):
    """The feet of a gait at phase t: each foot's own (phase it lands at, {step()'s keywords})."""
    return on(**{f: K.step(t - at, S_, **kw) for f, (at, kw) in k.items()})
def _solve(u, P, about):
    P = dict(P)
    if about is not None and 'body' in P:       # the body turns about this point, and its 'l' moves this point
        b = P['body']; M = Euler(b.get('r', (0, 0, 0)), 'XYZ').to_matrix(); q = Vector(about) - u.H['body']; P['body'] = {**b, 'l': tuple(Vector(b.get('l', (0, 0, 0))) + q - M @ q)}
    for f in CH4: P.setdefault('ik:' + f, {'l': (0, 0, 0), 'r': (0, 0, 0)})
    aims = P.pop('aims', None); P = rig4(u).resolve(P)
    if aims is not None: P['aims'] = aims
    return P
def _write(u, n, at, sec, about, after, shut):
    """Solves and keys every frame; what hangs (sec: rigkit's S(...) springs) trails behind the body. shut: a loop, its springs run in first."""
    raw = {}
    def P_(f):
        if f not in raw: raw[f] = at(f)
        return raw[f]
    st = [[sum(w * _chan(P_(0), b, c, i) for b, c, i, w in s['src']), 0.] for s in sec]; out = {}
    for f in range(-3 * n if shut else 0, n + 1):
        P = P_(f % n if shut else f); add = []
        for s, q in zip(sec, st):
            sig = sum(w * _chan(P, b, c, i) for b, c, i, w in s['src']); w0 = TAU * s['hz']
            for _ in range(4): q[1] += (w0 * w0 * (sig - q[0]) - 2 * s['zeta'] * w0 * q[1]) / 96; q[0] += q[1] / 96
            a = s['gain'] * (q[0] - sig); lim = s.get('lim') or 9.; add.append(lim * math.tanh(a / lim))
        if f < 0: continue
        P = {b: dict(v) for b, v in P.items()}
        for s, a in zip(sec, add): d = P.setdefault(s['bone'], {}); v = list(d.get(s['ch'], (0, 0, 0))); v[s['i']] += a; d[s['ch']] = tuple(v)
        P = _solve(u, P, about); P = (after(f, P) or P) if after else P; out[f] = P
    if shut: out[n] = out[0]
    for f in sorted(out): u.key(f, out[f])
def loop4(u, n, at, sec=(), about=None, after=None): _write(u, n, at, sec, about, after, True)
def play4(u, n, keys, sec=(), about=None, after=None):
    """moves_kit.play() for four feet: keys [(frame, pose, how it leaves: '' flows, 'snap', 'in', 'out', 'hold')]. A foot that goes from one place on the ground to another lifts on the way."""
    got = {}; K.play(types.SimpleNamespace(key=lambda f, P: got.__setitem__(f, P)), n, [(k[0], k[1], {'go': k[2]} if len(k) > 2 and k[2] else {}) for k in keys])
    for a, b in zip(keys, keys[1:]):
        if 'follow' in a[1] or 'follow' in b[1]: continue
        for ft in CH4:
            p, q = (Vector(k[1].get('ik:' + ft, {}).get('l', (0, 0, 0))) for k in (a, b)); d = (p - q).xy.length
            if d > .05 and max(p.z, q.z) < .03:
                for f in range(a[0] + 1, b[0]): g = got[f].setdefault('ik:' + ft, {'l': (0, 0, 0), 'r': (0, 0, 0)}); w = math.sin(PI * (f - a[0]) / (b[0] - a[0])) ** .7; g['l'] = (g['l'][0], g['l'][1], g['l'][2] + min(.24, .06 + .35 * d) * w); g['r'] = (g['r'][0] + min(.5, d) * w, *g['r'][1:])
    _write(u, n, lambda f: got[f], sec, about, after, False)
def lay(u, P, bone, at, turn, k=1., s=None):
    """Puts a bone at a place of the unit's frame with a turn (Euler, or a 3x3) of its own, whatever its parent does; k: how far from where the pose has it, its aim included (0), to there (1); take the aim away afterwards."""
    r = rig4(u); A = {b: v for b, v in P.items() if b != 'aims'}; M0 = r.fk(A, bone); par = u.BONES[bone][0]; base = r.fk(A, par) @ Matrix.Translation(u.H[bone] - u.H[par])
    T_ = turn if hasattr(turn, 'to_quaternion') else Euler(turn, 'XYZ'); aim = P.get('aims', {}).get(bone)
    was_ = Matrix.Rotation(aim[2], 3, 'Z') @ Matrix.Rotation(aim[1], 3, 'Y') @ Matrix.Rotation(aim[0], 3, 'X') if aim else M0.to_3x3().normalized(); q = was_.to_quaternion().slerp(T_.to_quaternion(), k); M = base.inverted() @ (Matrix.Translation(M0.to_translation().lerp(Vector(at), k)) @ q.to_matrix().to_4x4())
    P[bone] = {**P.get(bone, {}), 'l': tuple(M.to_translation()), 'r': tuple(M.to_euler('XYZ'))}; return P
