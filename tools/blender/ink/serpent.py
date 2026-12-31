"""serpent.py: a body that is a rope. A pose is a line through a few points, from the root of the skull to the tip of the tail; everything on the body has its place s along it (metres from the skull),
so its length never changes whatever the line does. Used by units/coinwyrm.py (the shape at rest) and moves/coinwyrm.py (every frame of every clip)."""
from forge import V, Matrix, spline
import bisect
XX = V((1, 0, 0))

class Rope:
    """The line through P. at(s) -> its frame there: a matrix whose x is the body's left, y the way to the tail, z its back; s < 0 and s past the end run on straight.
    twist: fn(s) -> how far the back is turned about the line there. up: 1 keeps its flanks square to the side one sees it from (waves, rings that stand); 0 for a body curled up flat, like a coil on a floor."""
    def __init__(self, P, twist=None, n=16, up=1.):
        C = spline(P, (len(P) - 1) * n + 1); self.C = [C[0]]; self.S = [0.]; self.twist = twist
        for a, b in zip(C, C[1:]):
            d = (b - a).length
            if d > 1e-6: self.C.append(b); self.S.append(self.S[-1] + d)
        C = self.C; m = len(C); self.T = [(C[min(i + 1, m - 1)] - C[max(i - 1, 0)]).normalized() for i in range(m)]; t = self.T[0]
        u = XX.cross(t); self.U = [u.normalized() if u.length > .2 else V((0, 0, 1))]       # its back, carried along the line without twisting: right for any wave or ring, standing or lying
        for a, b in zip(self.T, self.T[1:]): u = a.rotation_difference(b) @ self.U[-1]; self.U.append((u - b * u.dot(b)).normalized())
        if up > 0:
            for i, (t, u) in enumerate(zip(self.T, self.U)):
                q = XX.cross(t); k = up * max(0., min(1., (q.length - .15) / .45))
                if k > 0: q.normalize(); a = u.angle(q, 0.) * k; self.U[i] = (Matrix.Rotation(a if u.cross(q).dot(t) > 0 else -a, 3, t) @ u).normalized()
        self.L = self.S[-1]
    def at(self, s):
        S_, C = self.S, self.C
        if s <= 0: p, t, u = C[0] + self.T[0] * s, self.T[0], self.U[0]
        elif s >= self.L: p, t, u = C[-1] + self.T[-1] * (s - self.L), self.T[-1], self.U[-1]
        else:
            i = max(0, bisect.bisect_right(S_, s) - 1); k = (s - S_[i]) / (S_[i + 1] - S_[i]); p = C[i].lerp(C[i + 1], k); t = self.T[i].lerp(self.T[i + 1], k).normalized(); u = self.U[i].lerp(self.U[i + 1], k); u = (u - t * u.dot(t)).normalized()
        x = t.cross(u).normalized(); M = Matrix((x, t, u)).transposed().to_4x4(); M.translation = p
        return M @ Matrix.Rotation(self.twist(s), 4, 'Y') if self.twist else M
    def near(self, p, lo=0, hi=1e9):
        """How far along the line a point is."""
        i = min((j for j in range(len(self.C)) if lo <= self.S[j] <= hi), key=lambda j: (self.C[j] - p).length_squared); return self.S[i] + max(-.05, min(.05, (p - self.C[i]).dot(self.T[i])))
