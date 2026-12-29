"""Shared by the moves of the undead (skeleton, wight, pauper, bone_colossus): load it with exec(...) in the moves file, after GRIP is set.
Weapons here are built pointing ahead, so their aims are written as (lean from upright, tilt, swing), and only turned into the kit's aims (fwd) on each finished frame: no detours between two poses."""
from mathutils import Vector as V, Matrix, Euler, Quaternion

def held(P):
    P = dict(P); P['aims'] = {b: fwd(*a) for b, a in P.get('aims', {}).items()}; return P

def second(u, P, shaft, grip):
    """The left hand on a weapon's shaft (bone, point), in a pose whose aims are finished. P['free'] = Lo(mark) and P['off'] = Lo(0..1, 0, 0) take it off to a mark of its own."""
    to = on(u, P, *shaft); k = clamp(P.pop('off', {'l': (0, 0, 0)})['l'][0]); free = P.pop('free', None)
    if free: to = to.lerp(V(free['l']), k)
    return grab(u, P, '_L', to, grip)

def strike(u, n, keys, cloth=None, after=None, shaft=None, lhold=(0, 0, 0), **kw):
    """play() with such aims. after(f, P) still sees them as written. cloth: a function of (u, n) that swings the soft parts. shaft: see second()."""
    def last(f, P):
        if after: P = after(f, P) or P
        P = held(P); return second(u, P, shaft, lhold) if shaft else P
    play(u, n, [(k[0], k[1], {**(k[2] if len(k) > 2 else {}), 'grip': GRIP, **kw}) for k in keys], (), last)
    if cloth: cloth(u, n)

def round_(u, n, at, cloth=None, shaft=None, lhold=(0, 0, 0)):
    """loop() with such aims"""
    loop(u, n, lambda f: second(u, held(at(f)), shaft, lhold) if shaft else held(at(f)))
    if cloth: cloth(u, n)

def toss(u, n, items, hop=5):
    """Parts that come off and fly: each leaves its place at frame f0, sails in a bow, lands at f1, hops once and lies still.
    items, parents first: (bone, f0, f1, where it lies, how it lies (Euler), height of the bow, turns in the air (axis, times 360 degrees)[, height of the hop])."""
    import bpy
    scn = bpy.context.scene; at = {}
    for it in items: scn.frame_set(it[1]); M = u.ao.pose.bones[it[0]].matrix; at[it[0]] = (M.to_translation(), M.to_3x3().normalized().to_quaternion())
    for f in range(min(it[1] for it in items) + 1, n + 1):
        scn.frame_set(f)
        for it in items:
            b, f0, f1, p1, r1, high, (ax, turns) = it[:7]; h = it[7] if len(it) > 7 else .06; p0, q0 = at[b]
            if f <= f0: continue
            t = clamp((f - f0) / (f1 - f0)); p = p0.lerp(V(p1), t); p.z += 4 * high * t * (1 - t); q1 = Euler(r1, 'XYZ').to_quaternion()
            q = Quaternion(V(ax).normalized(), TAU * turns * (1 - t)) @ q0.slerp(q1, smooth(0, 1, t)) if turns else q0.slerp(q1, t)
            if turns: q = Quaternion(V(ax).normalized(), -TAU * turns * t) @ q0.slerp(q1, smooth(0, 1, t))
            k = bump(f, f1, f1 + hop); p.z += h * k; q = Quaternion((1, 0, 0), .25 * k * min(1, h / .06)) @ q
            place(u, f, b, p, q.to_euler('XYZ'))

def frame_of(u, P, bone):
    return _rig(u).fk({k: v for k, v in P.items() if k != 'aims'}, bone)
from moves_kit import _rig
from race_undead import place, settle
