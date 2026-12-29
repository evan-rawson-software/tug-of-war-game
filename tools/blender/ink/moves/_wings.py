"""Shared by the big flyers (wyvern_rider, frostwing, gargoyle): load it with exec(...) in the moves file.
Their wingbeat is their walk: the arm drives, wrist and fingers come after it on springs, and the body rises and falls by what the wings do (lift()).
A rider's hands and weapon are led in the frame of the beast that carries him: 'RH', 'LH': Lo(mark) for his fists, 'EL', 'ER': Lo(way the elbow points), 'd:<weapon>': Lo(way it points)."""
import os
exec(open(os.path.join(os.path.dirname(__file__), '_ik.py')).read(), globals())
from mathutils import Vector as V, Matrix, Euler, Quaternion
from kit import R, Lo, Sc, merge
from race_orcbeasts import animate, S
from race_humans import wdir
from moves_kit import _rig, _slopes
from race_undead import place

def wingset(a, w=0., f=0., sweep=0., fold=0., twist=0., d=0., dw=0., dfold=0., names=('wing', 'wtip', 'wfin')):
    """Both wings. a: the arm, + raises it; w, f: wrist and fingers on top of that; sweep: + forward; fold: the hand of the wing laid back; twist: + leading edge down.
    d, dw, dfold: that much more on the right wing and less on the left."""
    o = {}
    for sd, s in (('_R', 1), ('_L', -1)):
        k = fold + s * dfold; o[names[0] + sd] = R(twist, s * (a + s * d), s * sweep); o[names[1] + sd] = R(0, s * (w + s * dw), -s * k)
        if len(names) > 2: o[names[2] + sd] = R(0, s * f, -s * .5 * k)
    return o

def lift(arm, height, n=120, spread=lambda p: 1.):
    """The body's rise and fall over a loop of beats, from the wings: arm(phase) is the arm's angle; what a downstroke pushes lifts, the rest of the time it falls. height: from its lowest to its highest."""
    push = []
    for i in range(n):
        p = i / n; v = (arm(p + .004) - arm(p - .004)) / .008; push.append(max(0., -v) * max(.1, math.cos(arm(p))) * spread(p))
    m = sum(push) / n; z = [0.] * n
    for k in range(1, 9):
        c = sum((push[i] - m) * math.cos(TAU * k * i / n) for i in range(n)) * 2 / n; s = sum((push[i] - m) * math.sin(TAU * k * i / n) for i in range(n)) * 2 / n
        for i in range(n): z[i] -= (c * math.cos(TAU * k * i / n) + s * math.sin(TAU * k * i / n)) / k ** 2
    lo, hi = min(z), max(z); mid = sum(z) / n
    def at(p): q = (p % 1.) * n; i = int(q) % n; t = q - int(q); return mix(z[i], z[(i + 1) % n], t) - mid
    return lambda p: at(p) * height / (hi - lo)

def ridden(u, P, weapon, body='body', arm='rarm', fore='rfore', hand='rhand', gr=(0, 0, 0), gl=(0, 0, 0)):
    """Puts a rider's fists on their marks and his weapon in line, all in the frame of the beast."""
    P = dict(P); q = {k: P.pop(k)['l'] for k in ('RH', 'LH', 'ER', 'EL', 'd:' + weapon) if k in P}; roll = P.pop('roll:' + weapon, Lo(0))['l'][0]
    M = _rig(u).fk({k: v for k, v in P.items() if k != 'aims'}, body) @ Matrix.Translation(-H[body]); T = M.to_3x3()
    if 'RH' in q: P = grab(u, P, '_R', M @ V(q['RH']), gr, tuple(T @ V(q.get('ER', (-.8, .5, -.5)))), arm, fore, hand)
    if 'LH' in q: P = grab(u, P, '_L', M @ V(q['LH']), gl, tuple(T @ V(q.get('EL', (.8, .5, -.5)))), arm, fore, hand)
    if 'd:' + weapon in q:
        d = (T @ V(q['d:' + weapon])).normalized(); P['aims'] = {**P.get('aims', {}), weapon: wdir(d, roll)}
    return P

def fly(u, n, at, sec, loop=False, finish=None):
    """Keys every frame of at(f) with its springs (race_orcbeasts.animate); at: a function, or flow()'s keys. finish(f, P): the last touch on each pose, before the springs."""
    if isinstance(at, list): at = flow(at)
    hold(u, None); done = {}
    def P(f):
        if f not in done: q = at(f); done[f] = (finish(f, q) or q) if finish else q
        return done[f]
    animate(u, P, n, loop=loop, sec=sec, step=1)

def thrown(u, n, items, hop=5):
    """Parts that come off and fly: (bone, f0, f1, where it lies, how it lies (Euler), height of the bow, turns in the air (axis, whole turns)[, height of its hop]). As _undead's toss()."""
    import bpy
    scn = u.scn; at = {}
    for it in items: scn.frame_set(it[1]); bpy.context.view_layer.update(); M = u.ao.pose.bones[it[0]].matrix; at[it[0]] = (M.to_translation(), M.to_3x3().normalized().to_quaternion())
    for f in range(min(it[1] for it in items) + 1, n + 1):
        scn.frame_set(f)
        for it in items:
            b, f0, f1, p1, r1, high, (ax, turns) = it[:7]; h = it[7] if len(it) > 7 else .06; p0, q0 = at[b]
            if f <= f0: continue
            t = clamp((f - f0) / (f1 - f0)); p = p0.lerp(V(p1), t); p.z += 4 * high * t * (1 - t); q = Quaternion(V(ax).normalized(), -TAU * turns * t) @ q0.slerp(Euler(r1, 'XYZ').to_quaternion(), smooth(0, 1, t))
            k = bump(f, f1, f1 + hop); p.z += h * k; q = Quaternion((1, 0, 0), .25 * k * min(1, h / .06)) @ q; place(u, f, b, p, q.to_euler('XYZ'))
