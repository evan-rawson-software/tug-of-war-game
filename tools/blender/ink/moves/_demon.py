"""Shared by the moves of the demons (greater_demon, cinder_ghoul, rimefiend, storm_tyrant), whose old scripts swing their tails and rags by bake_action()'s springs.
Load it after _ik.py. A pose is {bone: R(...) | Lo(...)} with four marks of its own, all of them interpolated by flow(): 'fR', 'fL' (each ankle, from its rest place:
foot(dx, dy, dz, pitch, yaw)) and 'mR', 'mL' (each hand's mark, mark(x, y, z, w): a point of the unit's frame, w: how far the hand is on it, 0 leaves the arm as posed);
'eR', 'eL' (which way the elbows point); and what it carries: 'aim:<bone>': Lo(lean, swing, roll): lean from upright toward ahead, swung about the upright (+ to its left), rolled about itself."""
from mathutils import Vector as V, Matrix, Euler
def foot(dx=0, dy=0, dz=0, p=0, w=0): return {'l': (dx, dy, dz), 'r': (p, 0, w)}
def mark(x, y, z, w=1.): return {'l': (x, y, z), 'r': (w, 0, 0)}
def aimed_(lean, swing, roll): return (Matrix.Rotation(swing, 3, 'Z') @ Matrix.Rotation(lean, 3, 'X') @ Matrix.Rotation(roll, 3, 'Z')).to_euler('XYZ')
def swap_(P, **k):
    """P with some entries put in place of its own (merge() adds)."""
    return {**P, **k}

class Body:
    """grips: where each hand holds, from its joint. hung: marks that follow a carried thing: {'L': ('staff', point)}; the mark's w counts all the same."""
    def __init__(self, grips=None, hung=None, elbows=None): self.g = {'R': (0, 0, -.1), 'L': (0, 0, -.1), **(grips or {})}; self.hung = hung or {}; self.e = {'R': (-.75, .55, -.6), 'L': (.75, .55, -.6), **(elbows or {})}; self.mem = {}
    def solve(self, u, P):
        P = dict(P); f = [P.pop('f' + s, foot()) for s in 'RL']; m = {s: P.pop('m' + s, None) for s in 'RL'}; e = {s: P.pop('e' + s, None) for s in 'RL'}; A = {}
        for k in [k for k in P if k.startswith('aim:')]:
            q = aimed_(*P.pop(k)['l']); old = self.mem.get(k)
            if old is not None: q.make_compatible(old)
            self.mem[k] = q.copy(); A[k[4:]] = tuple(q)
        P = plant(u, P, *[(*q['l'], q.get('r', (0, 0, 0))[0], q.get('r', (0, 0, 0))[2]) for q in f])
        if A: P['aims'] = {**P.get('aims', {}), **A}
        for s in 'RL':
            if m[s] is None: continue
            w = clamp(m[s]['r'][0]); to = m[s]['l']
            if s in self.hung: to = V(on(u, P, *self.hung[s])) + V(to)
            if w <= 0: continue
            sd = '_' + s; Q = grab(u, P, sd, to, self.g[s], e[s]['l'] if e[s] else self.e[s])
            if w < 1:
                for b in ('arm' + sd, 'fore' + sd):
                    a = Euler(P.get(b, {}).get('r', (0, 0, 0)), 'XYZ').to_quaternion(); q = Euler(Q[b]['r'], 'XYZ').to_quaternion(); Q[b] = {**Q[b], 'r': tuple(a.slerp(q, w).to_euler('XYZ'))}
            P = Q
        return P

def bake(u, n, at, body, springs=None, loop=False, after=None):
    """Keys a clip: at is flow(keys), a list of keys, or a function of the frame. after(f, P) touches each pose before it is solved."""
    if isinstance(at, list): at = flow(at)
    hold(u, None); body.mem = {}; got = {}
    for f in range(n if loop else n + 1): P = at(f); P = (after(f, P) or P) if after else P; got[f] = body.solve(u, P)
    if loop: got[n] = got[0]
    bake_action(u, lambda f: got[f], n, springs, loop=loop)
