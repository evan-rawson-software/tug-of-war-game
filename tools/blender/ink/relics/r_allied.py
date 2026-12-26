"""Allied Standard: two flags crossed, one blue and one gold, bound together. In co-op the whole team's top faction and element count one higher."""
from relic import *
R = Relic('r_allied', el='Light', cloth=('#3a74e4', '#2448a6', '#101d50'), hair=('#ffd23a', '#d98f1c', '#5a3212'), wood=('#a8693a', '#70402a', '#2c1618'), bone=('#fff6e0', '#c3b2c0', '#54475c'))
A = math.radians(24); K = V((0, 0, -.34))
for s, pal, y in ((1, 'hair', .06), (-1, 'cloth', -.07)):
    d = V((s * S(A), 0, C(A))); k = V((s * C(.42), 0, -S(.42))); o = K + V((0, y, 0))
    T(tube([o - d * .46, o + d * 1.12], [.060, .060], 8, 2), 'wood', 1.5)
    leaf([o + d * 1.10, o + d * 1.18, o + d * 1.38], [.04, .115, 0], .6, (0, -1, 0), 0, 'steel', 1.2)
    T(ball(.085, o - d * .47, n=10, rings=6), 'metal', 1.2)
    def fn(u, v): return o + d * (1.07 - .80 * v) + k * (.54 * u * (1 - .34 * (1 - abs(2 * v - 1)) * u)) + V((0, -.07 * S(u * 6.) - .03, -.10 * u * u + .05 * S(u * 6)))
    sheet(fn, 9, 8, .035, pal, pal, 1.8, 40, ref=(0, 5, 0))
# the gold ring that binds them
q = lambda r, y: ring((0, y, K.z), r, r, 8, 2., (1, 0, 0), (0, 0, 1), pi / 8)
T(loft([q(.17, -.10), q(.19, -.19), q(.13, -.26)], smooth=0), 'metal', 1.6)
R.finish(yaw=0, pitch=6)
