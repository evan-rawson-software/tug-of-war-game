"""Shared by the moves of pikeman, paladin, winterguard_knight, ember_archer and fallen_lancer: load it with exec(...) in the moves file.
Long weapons built pointing up are led by a direction ('d:pike': Lo(x, y, z)), which blends without detours; they slide through the right hand ('sl': Lo(s), metres toward the tip),
and the left hand can hold on farther up ('gap': Lo(metres from the right hand)), or let go to a mark of its own ('free': Lo(mark), 'off': Lo(0..1)).
In a fall the hands go with the body: 'c_R', 'c_L': Lo(mark, from the chest's joint, in the chest's own frame), 'cw': Lo(weight right, weight left, 0)."""
exec(open(os.path.join(os.path.dirname(__file__), '_undead.py')).read(), globals()) if 'toss' not in globals() else None
import os
from race_humans import wdir, follow
from kit import R, Lo, Sc, merge

_grab = kit.grab
def grab(u, P, sd, to, grip=None, elbow=None, arm='arm', fore='fore', hand='hand'):
    """The kit's, but in a one-off clip (steady()) the elbow remembers where it was, so it swings round to where it is wanted instead of flipping over when the hand passes its line."""
    mem = u.__dict__.get('_elb')
    if mem is not None:
        par = U.BONES[arm + sd][0]; S = _rig(u).fk({k: v for k, v in P.items() if k != 'aims'}, par) @ (H[arm + sd] - H[par]); d = (V(to) - S).normalized(); s = 1 if sd == '_L' else -1
        w = V(elbow or (.75 * s, .55, -.6)).normalized(); w = w - d * w.dot(d); was_ = mem.get(sd)
        if was_ is not None: o = was_ - d * was_.dot(d); w = w * .30 + (o.normalized() if o.length > 1e-3 else o) * .70 * (1 if w.dot(o) > -.2 * w.length else .8)
        if w.length > 1e-3: mem[sd] = w.normalized(); elbow = tuple(w.normalized())
    return _grab(u, P, sd, to, grip, elbow, arm, fore, hand)
def steady(u, fn):
    """Runs fn() with such elbows."""
    u._elb = {}; kit.grab = grab
    try: return fn()
    finally: kit.grab = _grab; del u._elb

def D(x, y, z): return {'l': tuple(V((x, y, z)).normalized())}

def loose(u, P, grip):
    w = P.pop('cw', None); marks = {sd: P.pop('c' + sd, None) for sd in ('_R', '_L')}
    if w is None: return P
    Q = {k: v for k, v in P.items() if k != 'aims'}; C = _rig(u).fk(Q, 'chest')
    for i, sd in enumerate(('_R', '_L')):
        k = clamp(w['l'][i])
        if marks[sd] is None or k <= 0: continue
        to = C @ V(marks[sd]['l'])
        if k < 1: to = (_rig(u).fk(Q, 'hand' + sd) @ V(grip)).lerp(to, k)
        P = grab(u, P, sd, to, grip, tuple(C.to_3x3() @ V((-.8 if sd == '_R' else .8, .5, -.4))))
    return P

def led(u, P, bone, grip, lgrip=None, lelbow=None):
    """... and last of all 'spin': Lo(angle) turns the whole finished figure, feet, weapon and all, about where it stands."""
    P = dict(P); a = P.pop('spin', Lo(0))['l'][0]; P = _led(u, P, bone, grip, lgrip, lelbow)
    if 'hold:shield' in P:      # Lo(x, y, z): where the shield's joint is from the left fist, in the shield's own turn (its aim)
        o = P.pop('hold:shield')['l']; Q = {k: v for k, v in P.items() if k != 'aims'}; F = _rig(u).fk(Q, U.BONES['shield'][0]); x, y, z = P['aims']['shield']
        to = _rig(u).fk(Q, 'hand_L') @ V(grip) + Euler((x, y, z), 'XYZ').to_matrix() @ V(o); at = F @ (H['shield'] - H[U.BONES['shield'][0]]); P['shield'] = {**P.get('shield', {}), 'l': tuple(F.to_3x3().inverted() @ (to - at))}
    if a: P['root'] = merge({'root': P.get('root', {})}, {'root': R(0, 0, a)})['root']; P['aims'] = {b: (x, y, z + a) for b, (x, y, z) in P.get('aims', {}).items()}
    return P

def _led(u, P, bone, grip, lgrip=None, lelbow=None):
    """Finishes a pose: turns 'd:<bone>', 'sl', 'gap', 'free', 'off' into an aim, a place and a left hand."""
    P = dict(P); lead = P.pop('d:' + bone, None); s = P.pop('sl', Lo(0))['l'][0]; gap = P.pop('gap', None); free = P.pop('free', None); off = clamp(P.pop('off', Lo(0))['l'][0]); roll = P.pop('roll', Lo(0))['l'][0]
    if lead is None: return loose(u, P, grip)
    d = V(lead['l']).normalized(); P['aims'] = {**P.get('aims', {}), bone: wdir(d, roll), **{k[2:]: wdir(V(P.pop(k)['l'])) for k in [k for k in P if k.startswith('d:')]}}
    M = _rig(u).fk({k: v for k, v in P.items() if k != 'aims'}, 'hand_R'); fist = M @ V(grip)
    P[bone] = {**P.get(bone, {}), 'l': tuple(M.to_3x3().inverted() @ (d * s))}
    if gap is not None:
        to = fist + d * gap['l'][0]
        if free: to = to.lerp(V(free['l']), off)
        P = grab(u, P, '_L', to, lgrip if lgrip is not None else grip, lelbow)
    return loose(u, P, grip)

def poles(u, n, keys, bone, grip, cloth=(), after=None, lelbow=None, **kw):
    """play() for such a weapon; keys as there. cloth: follow()'s specs."""
    def last(f, P):
        if after: P = after(f, P) or P
        return led(u, P, bone, grip, lelbow=lelbow)
    steady(u, lambda: kit.play(u, n, [(k[0], k[1], {**(k[2] if len(k) > 2 else {}), 'grip': grip, **kw}) for k in keys], (), last))
    if cloth: follow(u, cloth, n)

def round_(u, n, at, bone=None, grip=None, cloth=(), lelbow=None):
    """loop() for such a weapon."""
    loop(u, n, lambda f: led(u, at(f), bone, grip, lelbow=lelbow) if bone else at(f))
    if cloth: follow(u, cloth, n, loop=True)

def put(u, f, bone, loc, rot):
    """place(), on the frame it is meant for."""
    import bpy
    bpy.context.scene.frame_set(f); place(u, f, bone, loc, rot)
