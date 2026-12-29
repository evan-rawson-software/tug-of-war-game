"""Shared by the moves of the siege engines and their crews (dawn_cannon, doomflinger, bonehurler): load it with exec(open(...).read(), globals()), then call rigged().
The engine is one stiff thing on its wheels ('E#': where it stands, how far its nose is up, how it rolls to a side, how it slews; about the axle that stays on the ground), its body sways on them
('S#'), and the wheels turn by the way they really go ('go#': metres driven, on top of where it stands). A crewman is written with man(): where he stands, how he leans, and what his hands are on:
a mark is ('e', x, y, z) a point of the engine's body, ('x', ...) of the part named for him (a winch, a lever), ('m', ...) before him (from his feet, turned as he is), ('c', ...) from his chest,
('h', ...) from his head, ('s', d) on the shaft of his tool, d metres on from the other fist. Between two keys a hand goes from one kind of mark to the other. His feet walk by themselves (plan())."""
import os
from mathutils import Vector as V, Matrix, Euler, Quaternion
from rigkit import Rig
from race_undead import place, settle
from kit import R, Lo, Sc, merge
exec(open(os.path.join(os.path.dirname(__file__), '_undead.py')).read(), globals()) if 'toss' not in globals() else None
KINDS = 'exmchs'; T_ = Matrix.Translation

def rigged(wheels, crew, dims):
    """wheels: {bone: radius}. crew: {prefix: dict(base=, tool=(side, which way the tool points at rest) or None, grip=, on=the bone of its 'x' marks)}. dims: BONES' heights of one crewman (races.CREW)."""
    global WH, CREW_, DIM, YF, YB, WXX
    WH, CREW_, DIM = wheels, {p: {**c, 'base': V(c['base'])} for p, c in crew.items()}, dims
    YB = max(H[w].y for w in wheels); YF = min(H[w].y for w in wheels); WXX = max(H[w].x for w in wheels)
    U._legs = Rig(U.BONES, {p + s: (p + 'thigh_' + s, p + 'shin_' + s, p + 'ft_' + s, 1) for p in crew for s in 'RL'}, body='body')

def eng(y=0., nose=0., roll=0., x=0., z=0., yaw=0., go=0., sway=(0, 0, 0), tilt=(0, 0, 0), **kw):
    """The engine: y back from its place, nose up (radians), roll to its left; sway and tilt: its body on the axles."""
    return merge({'E#': {'l': (x, y, z), 'r': (nose, roll, yaw)}, 'S#': {'l': sway, 'r': tilt}, 'go#': Lo(go)}, kw)

ELB = (.75, .55, -.6)
def man(p, at=(0, 0), yaw=0., hips=(0, 0, 0), lean=(0, 0, 0), chest=(0, 0, 0), head=(0, 0, 0), R_=('m', -.34, -.12, .60), L_=('m', .34, -.12, .60), tool=None, fR=(0, 0, 0, 0), fL=(0, 0, 0, 0), air=0., aR=(0, 0, 0, 0), aL=(0, 0, 0, 0), eR=ELB, eL=ELB, wR=(0, 0, 0), wL=(0, 0, 0), up=0.):
    """One of the crew. at: from his place; hips: how they are off his feet's middle (z: down is minus), lean: how the hips turn; fR, fL: (aside, back, up, pitch) of a foot; air: 1: his feet have left the ground
    and hang from him (aR, aL: from where they hang at rest); eR, eL: where the elbows point (outward x, back, up); wR, wL: turns of the hands; up: all of him that high."""
    o = {p + 'base#': {'l': (at[0], at[1], up), 'r': (0, 0, yaw)}, p + 'hips#': {'l': hips, 'r': lean}, p + 'chest': R(*chest), p + 'head': R(*head), p + 'air#': Lo(air), p + 'hand_R': R(*wR), p + 'hand_L': R(*wL)}
    for s, m, ft, a, e in (('R', R_, fR, aR, eR), ('L', L_, fL, aL, eL)):
        w = [1. if k == m[0] else 0. for k in KINDS]; o[p + s + '@' + m[0]] = Lo(*(tuple(m[1:]) + (0, 0, 0))[:3]); o[p + s + '#'] = {'l': tuple(w[:3]), 'r': tuple(w[3:])}
        o[p + 'f' + s + '#'] = {'l': tuple(ft[:3]), 'r': (ft[3], 0, ft[4] if len(ft) > 4 else 0)}; o[p + 'a' + s + '#'] = {'l': tuple(a[:3]), 'r': (a[3], 0, 0)}; o[p + 'e' + s + '#'] = Lo(*e)
    if tool: o[p + 'T@'] = Lo(*V(tool).normalized())
    return o

def flow_(keys):
    """keys: [(frame, pose[, go])]; gives pose(f), its curves flowing through the keys (go: 'snap', 'in', 'out', 'hold': how it leaves that key). A channel with @ keeps its nearest key where one leaves it out; the others go to rest."""
    X = [k[0] for k in keys]; ch = {}; F = [{(b, kk, i): z[i] for b, v in k[1].items() for kk, z in v.items() for i in range(3)} for k in keys]
    for c in {c for q in F for c in q}:
        if '@' in c[0]: y = [next(F[j][c] for j in sorted(range(len(F)), key=lambda j: abs(j - i)) if c in F[j]) for i in range(len(F))]
        else: y = [q.get(c, 1. if c[1] == 's' else 0.) for q in F]
        ch[c] = (y, _slopes(X, y) if len(X) > 2 else [0.] * len(X))
    def at(f):
        f = clamp(f, X[0], X[-1]); i = max(k for k in range(len(X) - 1) if X[k] <= f); h = X[i + 1] - X[i]; t = (f - X[i]) / h; go = keys[i][2] if len(keys[i]) > 2 else None; P = {}
        for c, (y, m) in ch.items():
            if go: v = mix(y[i], y[i + 1], t if go == 'snap' else ease_in(t, 2.) if go == 'in' else ease_out(t, 2.) if go == 'out' else smooth(.45, 1., t))
            else: a, b = m[i] * h, m[i + 1] * h; v = (2 * t ** 3 - 3 * t * t + 1) * y[i] + (t ** 3 - 2 * t * t + t) * a + (-2 * t ** 3 + 3 * t * t) * y[i + 1] + (t ** 3 - t * t) * b
            P.setdefault(c[0], {}).setdefault(c[1], [1, 1, 1] if c[1] == 's' else [0, 0, 0])[c[2]] = v
        return {b: {q: tuple(z) for q, z in v.items()} for b, v in P.items()}
    return at
from moves_kit import _slopes

def both(*fs):
    """Several timelines at once (the engine's, each man's), each with its own keys."""
    fs = [flow_(q) if isinstance(q, list) else q for q in fs]
    def at(f):
        P = {}
        for q in fs: P.update(q(f))
        return P
    return at

def plan(at, n, p, beat=3.5, first=0, high=.16):
    """Where a man's feet stand while he goes from place to place: step after step, each foot still until its turn comes. Gives {side: fn(f) -> (x, y, yaw, how high, pitch)}."""
    b = lambda f: (lambda q: V((q['l'][0], q['l'][1], q['r'][2])))(at(clamp(f, 0, n))[p + 'base#']); out = {}
    for s, k in (('R', first), ('L', 1 - first)):
        T = [(-1e9, b(0))]; j = 0
        while beat * (2 * j + k) < n: t0 = beat * (2 * j + k); T.append((t0, b(t0 + 1.6 * beat) if t0 + 2.6 * beat < n else b(n))); j += 1
        def foot(f, T=T):
            i = max(q for q in range(len(T)) if T[q][0] <= f); z = T[i][1]
            if i == 0: return (*z, 0., 0.)
            a = T[i - 1][1]; d = (z - a).to_2d().length + .3 * abs(z.z - a.z)
            if d < .02: return (*z, 0., 0.)
            t = clamp((f - T[i][0]) / (beat * 1.08)); e = t * t * (3 - 2 * t); m = min(1., d / .35); return (*a.lerp(z, e), high * m * math.sin(PI * t) ** .9, m * line(t, (0, .5), (.35, .7), (.85, -.3), (1, 0)))
        out[s] = foot
    return out

def frames_(P, bone): return U._legs.fk(P, bone)
def eul(M, mem, key):
    e = M.to_3x3().normalized().to_euler('XYZ'); o = mem.get(key)
    if o is not None: e.make_compatible(o)
    mem[key] = e.copy(); return tuple(e)
def rot_(r): return Euler(r, 'XYZ').to_matrix().to_4x4()

def solved(P, f, plans, mem):
    """Turns a written pose into the bones'."""
    o = {b: v for b, v in P.items() if '#' not in b and '@' not in b}; g = lambda k, q='l': P.get(k, {}).get(q, (0., 0., 0.))
    x, y, z = g('E#'); nose, roll, yaw = g('E#', 'r'); py = YB if nose > 0 else YF; pz = max(H[w].z for w in WH) if nose > 0 else min(H[w].z for w in WH); px = math.copysign(WXX, roll)
    piv = lambda c, M: T_(V(c)) @ M @ T_(-V(c))
    G = T_((x, y, z)) @ piv((0, YB, 0), Matrix.Rotation(yaw, 4, 'Z')) @ piv((px, 0, 0), Matrix.Rotation(roll, 4, 'Y')) @ piv((0, py, pz), Matrix.Rotation(-nose, 4, 'X'))
    def put(b, M): L = T_(-H[b]) @ M; o[b] = {**o.get(b, {}), 'l': tuple(L.to_translation()), 'r': eul(L, mem, b)}
    B = G @ T_(H['body']) @ T_(V(g('S#'))) @ rot_(g('S#', 'r')); put('body', B)
    for w, r in WH.items(): q = o.get(w, {}); t = q.get('r', (0, 0, 0)); put(w, G @ T_(H[w] + V(q.get('l', (0, 0, 0)))) @ Matrix.Rotation(t[2], 4, 'Z') @ Matrix.Rotation(t[1], 4, 'Y') @ Matrix.Rotation((g('go#')[0] - y) / r + t[0], 4, 'X'))
    for p, c in CREW_.items():
        b = c['base']; at_ = g(p + 'base#'); yw = g(p + 'base#', 'r')[2]; Mb = T_(V((b.x + at_[0], b.y + at_[1], 0))) @ Matrix.Rotation(yw, 4, 'Z'); air = clamp(g(p + 'air#')[0]); fs = {}
        for s in 'RL':
            st = plans[p][s](f) if p in plans else None; fs[s] = st
        bob = sum(q[3] for q in fs.values() if q) * .28 * (1 - air); hz = H[p + 'hips'].z
        Mh = Mb @ T_(V((0, 0, hz + at_[2] + bob - (.05 if bob > .003 else 0) * min(1, bob / .03))) + V(g(p + 'hips#'))) @ rot_(g(p + 'hips#', 'r')); put(p + 'hips', Mh)
        for s in 'RL':
            a_ = H[p + 'ft_' + s]; d = V(g(p + 'f' + s + '#')); r = g(p + 'f' + s + '#', 'r'); q = fs[s]
            Mf = Mb if q is None else T_(V((b.x + q[0], b.y + q[1], q[3]))) @ Matrix.Rotation(q[2], 4, 'Z')
            pit = r[0] + (q[4] if q else 0); Mg = Mf @ T_(a_ - b + d + V((0, 0, .10 * math.sin(max(0, pit))))) @ rot_((pit, 0, r[2]))
            if air > 0: Ma = Mh @ T_(a_ - H[p + 'hips'] + V(g(p + 'a' + s + '#'))) @ rot_((g(p + 'a' + s + '#', 'r')[0], 0, 0)); Mg = Matrix.LocRotScale(Mg.to_translation().lerp(Ma.to_translation(), air), Mg.to_quaternion().slerp(Ma.to_quaternion(), air), None)
            o['ik:' + p + s] = {'l': tuple(Mg.to_translation() - a_), 'r': tuple(Mg.to_euler('XYZ'))}
        c['Mb'] = Mb
    o = U._legs.resolve(o)
    for p, c in CREW_.items():
        for s in 'RL': 
            for q in ('thigh_', 'shin_', 'ft_'): o[p + q + s] = {**o[p + q + s], 'r': eul(rot_(o[p + q + s]['r']), mem, p + q + s)}
        Mb = c['Mb']; Mc = frames_(o, p + 'chest'); Mk = frames_(o, p + 'head'); tl = c.get('tool'); order = ((tl[0], 'L' if tl[0] == 'R' else 'R') if tl else ('R', 'L')); fist = None
        for s in order:
            w = dict(zip(KINDS, g(p + s + '#') + g(p + s + '#', 'r'))); tot = 0.; m = V((0, 0, 0))
            for k, v in w.items():
                if abs(v) < 1e-4: continue
                q = V(g(p + s + '@' + k))
                if k == 'e': q = B @ (q - H['body'])
                elif k == 'x': q = frames_(o, c['on']) @ (q - H[c['on']])
                elif k == 'm': q = Mb @ q
                elif k == 'c': q = Mc @ q
                elif k == 'h': q = Mk @ q
                elif k == 's': q = fist[0] + fist[1] * q.x
                m += q * v; tot += v
            m = m / (tot or 1); sx = 1 if s == 'L' else -1; e = V(g(p + 'e' + s + '#')); e = Mc.to_3x3() @ V((e.x * sx, e.y, e.z)); hb = p + 'hand_' + s; gr = V(c.get('grip', (0, 0, 0)))
            kw = dict(arm=p + 'arm', fore=p + 'fore', hand=p + 'hand')
            if tl and s == tl[0]:
                way = (Mb.to_3x3() @ V(g(p + 'T@'))).normalized(); W = Mb.to_3x3()
                for _ in range(3):
                    o = kit.grab(U, o, '_' + s, m - W @ gr, (0, 0, 0), e, **kw); Fw = frames_(o, p + 'fore_' + s).to_3x3().normalized(); W = (Fw @ V(tl[1])).rotation_difference(way).to_matrix() @ Fw
                o[hb] = {'r': eul(Fw.inverted() @ W, mem, hb)}; fist = (frames_(o, hb) @ gr, way)
            else: o = kit.grab(U, o, '_' + s, m, gr, e, **kw)
    return o

def shoot(u, n, at, loop=False, walk=(), cloth=None, beat=None, after=None):
    """Keys a clip from at(f). walk: the men whose feet go by themselves (plan). cloth(u, n): swings the soft parts. after(f, P): a last touch on the written pose."""
    kit.hold(u, None); mem = {}; plans = {p: plan(at, n, p, *((beat or {}).get(p, ()))) for p in walk}; first = None
    for f in range(n + 1):
        P = at(f); P = (after(f, P) or P) if after else P; P = solved(P, f, plans, mem)
        if loop and f == n: P = {**first, **{w: {**first[w], 'r': eul(rot_(first[w]['r']), mem, w)} for w in WH}}
        first = first or P; u.key(f, P)
    if cloth: cloth(u, n, loop)

def shake(f, f0, hz=5., decay=3.):
    """What still quivers after a jolt at frame f0: 0 before it, then a dying swing that starts at 0."""
    t = (f - f0) / 24; return 0. if t <= 0 else math.exp(-decay * t) * math.sin(TAU * hz * t)
