"""Shared by the flyers (spark_drone, wraith, stormcrow): load it with exec(open(...).read(), globals()) in the moves file.
air() keys a one-off clip from poses, its soft parts on the old script's springs (S(...) specs); round_() a loop. lean() gives the pitch and the roll a thing that hangs under
a rotor or a wing needs to make its way: nose down to speed up, nose up to brake, into the turn. fell() is a drop with bounces."""

class _Rec:
    def __init__(self): self.at = {}
    def key(self, f, P): self.at[f] = P

def curve(n, keys, after=None):
    """moves_kit's play(), but it only gives the poses, frame by frame: {f: pose}."""
    r = _Rec(); kit.play(r, n, keys, (), after); return r.at

def air(u, n, keys, sec=(), after=None):
    """keys as play() takes them; after(f, P) touches each pose before the springs see it."""
    at = curve(n, keys, after); animate(u, lambda f: at[f], n, sec=sec, step=1)

def round_(u, n, at, sec=()):
    animate(u, at, n, loop=True, sec=sec, step=1)

def lean(path, f, n=None, k=.12, w=2.5, top=.9):
    """(pitch, roll) at frame f of something that flies along path(f) -> (x, y, z): k radians for every m/s2 / 10; w: over how many frames it is smoothed. n: a loop."""
    p = (lambda q: V(path(q % n))) if n else (lambda q: V(path(q))); a = (p(f + w) - 2 * p(f) + p(f - w)) / (w / 24) ** 2 * (k / 10)
    return clamp(-a.y, -top, top), clamp(a.x, -top, top)

def fell(f, f0, f1, high, ground, hops=((7, .22), (4, .06))):
    """Height over a fall: from high at f0 (speed 0), on the ground at f1 like a stone, then hops (frames, height)."""
    if f <= f0: return high
    if f <= f1: t = (f - f0) / (f1 - f0); return high + (ground - high) * t * t
    a = f1
    for d, h in hops:
        if f < a + d: t = (f - a) / d; return ground + 4 * h * t * (1 - t)
        a += d
    return ground
