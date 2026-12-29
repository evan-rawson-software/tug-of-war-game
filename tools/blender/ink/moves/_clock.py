"""Clockwork: what the automata's own moves share. A wheel turns a notch, the limb jumps to its next pose, shoots a little past it, rattles, stands.
Load it in a moves file with exec(open(...).read(), globals()). Poses are {bone: R(...) | Lo(...)}, with hands and feet given by limbs(): 'ik:fR'/'ik:fL' where a foot is
(the unit's frame), 'ik:aR'/'ik:aL' where a hand is, from its rest place on the chest, and how it is turned there."""
from rigkit import Rig as _Rig, S as spring
import race_orcs as _ro
from race_orcbeasts import animate as _animate
hang = _ro.hang
GEARS = _Rig(U.BONES, {'fR': ('leg_R', 'shin_R', 'foot_R', 1), 'fL': ('leg_L', 'shin_L', 'foot_L', 1), 'aR': ('arm_R', 'fore_R', 'hand_R', -1, 'chest'), 'aL': ('arm_L', 'fore_L', 'hand_L', -1, 'chest')}) if 'leg_R' in U.BONES else None
_DEF = {'r': (0., 0., 0.), 'l': (0., 0., 0.), 's': (1., 1., 1.)}

def feet_(fr, fl):
    """Both feet from step(): (dy, dz, pitch), or (dx, dy, dz, pitch, yaw)."""
    o = {}
    for k, q in (('ik:fR', fr), ('ik:fL', fl)): dx, dy, dz, p, w = (0, *q, 0) if len(q) == 3 else q; o[k] = {'l': (dx, dy, dz), 'r': (p, 0, w)}
    return o

def quiver(t, freq=2., decay=5.):
    """moves_kit's ring(), which the automata's own ring() (a mesh) hides."""
    return math.exp(-decay * t) * math.cos(TAU * freq * t) if t >= 0 else 0.

def snap(t, z=1.05):
    """0 to 1 as clockwork goes there: at full speed from t = 0, there at t = 1, past it, back, still by 4. z: how soon it is still (.6 rattles, 1.6 barely)."""
    return 0. if t <= 0 else 1 - math.cos(PI / 2 * t) * math.exp(-z * t)

def notch(f, *pts, d=3., z=1.05, n=None):
    """One channel in notches: (frame, value) says where it stands from that frame on; it starts for it d frames earlier. n: a loop of n frames. A point may carry its own d: (frame, value, d)."""
    pts = [(p[0], p[1], p[2] if len(p) > 2 else d) for p in pts]; v = pts[-1][1] if n else pts[0][1]; prev = v
    for m in (range(-3, 2) if n else (0,)):
        prev = pts[-1][1] if n else pts[0][1]
        for a, x, w in pts: v += (x - prev) * snap((f - (a + m * (n or 0) - w)) / w, z); prev = x
    return v

def clockwork(u, n, keys, looped=False, sec=(), cloth=(), after=None, d=3., z=1.05, lift=.35, solved=None):
    """Keys a clip in notches. keys: [(frame, pose, how)]: the pose is reached at that frame. how: d (frames it takes to get there), z (its rattle, see snap()),
    soft=True (no notch: it eases there over d frames), lin=True. The feet never overshoot, and a foot that changes place is lifted there (lift: times the way).
    after(f, P): a last touch on each pose before the limbs are solved; solved(f, P): one after it (the whole block tipped over by its root, say). sec: springs by spring(); cloth: chains by hang()."""
    ks = [(k[0], k[1], k[2] if len(k) > 2 else {}) for k in keys]; flat = [{(b, c, i): x for b, v in P.items() for c, q in v.items() for i, x in enumerate(q)} for _, P, _ in ks]; chan = sorted({c for q in flat for c in q})
    val = {c: [q.get(c, _DEF[c[1]][c[2]]) for q in flat] for c in chan}
    def E(c, t, d_, how):
        if t <= 0: return 0.
        if how.get('lin'): return min(1., t / d_)
        if how.get('soft') or c[0] in ('ik:fR', 'ik:fL', 'follow') or (c[0] == 'root' and not how.get('rootsnap')): return smooth(0, 1, t / d_)
        return snap(t / d_, how.get('z', z))
    def at(f):
        P = {}
        for c in chan:
            v = val[c]; x = v[-1] if looped else v[0]
            for m in (range(-3, 2) if looped else (0,)):
                for i, (a, _, how) in enumerate(ks):
                    if i == 0 and not looped: continue
                    dv = v[i] - v[i - 1]; w = how.get('d', d)
                    if dv: x += dv * E(c, f - (a + m * n - w), w, how)
            P.setdefault(c[0], {}).setdefault(c[1], list(_DEF[c[1]]))[c[2]] = x
        for ft in ('ik:fR', 'ik:fL'):       # a foot on its way is off the ground
            if ft not in P: continue
            for m in (range(-1, 2) if looped else (0,)):
                for i, (a, _, how) in enumerate(ks):
                    if i == 0 and not looped: continue
                    w = how.get('d', d); q = [val.get((ft, 'l', j), [0.] * len(ks)) for j in (0, 1)]; far = math.hypot(*[g_[i] - g_[i - 1] for g_ in q]); t = (f - (a + m * n - w)) / w
                    if far > .02 and 0 < t < 1 and not how.get('slide'): P[ft]['l'][2] += min(.22, lift * far) * math.sin(PI * t)
        P = {b: {c: tuple(q) for c, q in v.items()} for b, v in P.items()}
        return (after(f % n if looped else f, P) or P) if after else P
    run(u, n, at, looped, sec, cloth, solved)

def run(u, n, at, looped=False, sec=(), cloth=(), solved=None):
    """Keys a clip from at(f), limbs solved on every frame, then its springs and cloths."""
    def P(f): Q = GEARS.resolve(at(f)); return solved(f, Q) if solved else Q
    _animate(u, P, n, loop=looped, sec=sec)
    if cloth: _ro.secondary(u, n, list(cloth), loop=looped)

def turned(w, p, r=0.):
    """How a hand is turned: first about the upright by w, then bowed forward by p, then leaned to its left (+) by r: as the three angles limbs() takes."""
    from mathutils import Matrix
    return tuple((Matrix.Rotation(r, 3, 'Y') @ Matrix.Rotation(p, 3, 'X') @ Matrix.Rotation(w, 3, 'Z')).to_euler('XYZ'))

def put(P, bone, at, r=(0, 0, 0), w=1.):
    """A bone let go of its parent (a dropped rifle, a lost hat): in the solved pose P it stands at the point `at`, turned by r, both in the unit's frame. w: 0 still in its place, 1 let go."""
    from mathutils import Euler, Matrix
    M0 = GEARS.fk(P, bone); d = P.get(bone, {}); par = U.BONES[bone][0]; B = GEARS.fk(P, par) @ Matrix.Translation(GEARS.H[bone] - GEARS.H[par])
    p = M0.to_translation().lerp(V(at), w); q = M0.to_3x3().normalized().to_quaternion().slerp(Euler(r, 'XYZ').to_quaternion(), w); L = B.inverted() @ (Matrix.Translation(p) @ q.to_matrix().to_4x4())
    return {**P, bone: {**d, 'l': tuple(L.to_translation()), 'r': tuple(L.to_euler('XYZ'))}}

class Held:
    """The clockwork's skeleton with both hands on something they carry: a hand is on its grip (a point of `tool`, at rest) unless freed: 'free_R' {'l': (1, 0, 0)} gives it to 'ik:aR' as usual.
    'grip_R' {'l': ...} slides it along the tool."""
    def __init__(self, tool, grip_R, grip_L):
        self.inner = GEARS; self.H = GEARS.H; self.tool = tool; self.g = {'R': V(grip_R), 'L': V(grip_L)}; self.fk = GEARS.fk
    def resolve(self, P):
        from mathutils import Euler, Matrix
        P = dict(P); T = {k: v for k, v in P.items() if not k.startswith(('ik:', 'follow'))}; Mc = self.fk(T, 'chest'); Mg = self.fk(T, self.tool); I = Mc.inverted() @ Mg
        for s in 'RL':
            w = P.pop('free_' + s, {}).get('l', (0,))[0]; sl = V(P.pop('grip_' + s, {}).get('l', (0, 0, 0))); q = P.get('ik:a' + s, {}); h = self.H['hand_' + s]; c = self.H['chest']
            on_ = c + I @ (self.g[s] + sl - self.H[self.tool]); off = h + V(q.get('l', (0, 0, 0))); qa = I.to_3x3().normalized().to_quaternion(); qb = Euler(q.get('r', (0, 0, 0)), 'XYZ').to_quaternion(); w = clamp(w)
            P['ik:a' + s] = {'l': tuple(on_.lerp(off, w) - h), 'r': tuple(qa.slerp(qb, w).to_euler('XYZ'))}
        return self.inner.resolve(P)
