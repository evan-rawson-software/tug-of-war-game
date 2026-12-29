"""Shared by the moves of the elves in long robes (spiresinger, flame_adept): load it with exec(...) in the moves file, after CLOTH is set.
A bell of a robe hides the feet, so what is seen of a step is the hips' path and the hem that lags behind it."""
from mathutils import Vector as V, Matrix, Euler, Quaternion
from moves_kit import _rig
exec(open(os.path.join(os.path.dirname(__file__), '_undead.py')).read(), globals())      # toss()

def robe(P, k=.75):
    """The robe's two halves go with the thighs under them. P['flare'] = Lo(0..1, 0, 0) spreads it, as a turn does."""
    w = P.pop('flare', {'l': (0, 0, 0)})['l'][0]
    for s, sg in (('_R', 1), ('_L', -1)):
        q = P.get('thigh' + s, {}).get('r', (0, 0, 0)); a = P.get('skirt' + s, {}).get('r', (0, 0, 0))
        P['skirt' + s] = {'r': (k * clamp(q[0], -1.2, .8) + a[0], .5 * q[1] + a[1] + .22 * w * sg, a[2]), 's': (1 + .22 * w, 1 + .22 * w, 1 - .10 * w)}
    return P

def perform(u, n, keys, base, cloth, after=None):
    """play() where every key fills up from base (hands, feet, elbows, grips) and the robe follows the legs. after(f, P) sees each frame's solved pose."""
    def last(f, P):
        P = robe(P); return (after(f, P) or P) if after else P
    kit.play(u, n, [(k[0], k[1], {**base, **(k[2] if len(k) > 2 else {})}) for k in keys], (), last); follow(u, n, cloth)

def round_robe(u, n, at, cloth):
    """loop() for a robe. at(f) gives the solved pose."""
    kit.loop(u, n, lambda f: robe(at(f))); follow(u, n, cloth, loop=True)
