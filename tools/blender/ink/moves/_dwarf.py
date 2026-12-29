"""Shared by the moves of the dwarves (firebrand, frostbreaker, runecaster, clansman ...): load it with exec(open(...).read(), globals()).
A long weapon is posed by what it is: 'at' where the right fist holds it, 'way' where it points, 'axle' the line it swings round (its own x axis: (1, 0, 0) for a blow
from above, (0, 0, 1) for one from the side), 'gap' how far along the shaft the left fist holds it, 'off' and 'free' how far that fist is off it, and where it is then.
Both fists close round the shaft, the shoulder plates ride on the arms, and a shoulder gives a hand's breadth when an arm is too short: dwarves' arms are."""
from mathutils import Vector as V, Matrix, Quaternion
from moves_kit import _rig, _mat
from race_orcs import secondary, hang
from race_dwarves_ink import rest_fist
from race_undead import place
U.old.setdefault('secondary', secondary)
WEAPON = None; SPAN = (.10, .60); PADS = .42; GIVE = .13; Z0 = V((0, 0, 0))

def pose(drop=.06, x=0., y=0., hips=(0, 0, 0), spine=(0, 0, 0), chest=(0, 0, 0), head=(0, 0, 0), at=(-.3, -.2, .7), way=(0, -1, 0), axle=(1, 0, 0), gap=.3, off=0., free=(.5, -.2, .6), **kw):
    return merge({'hips': {'l': (x, y, -drop), 'r': tuple(hips)}, 'spine': R(*spine), 'chest': R(*chest), 'head': R(*head), 'arm_R': R(), 'fore_R': R(), 'arm_L': R(), 'fore_L': R(),
                  '@at': Lo(*at), '@way': Lo(*V(way).normalized()), '@axle': Lo(*V(axle).normalized()), '@gap': Lo(gap, 0, 0), '@off': Lo(off, 0, 0), '@free': Lo(*free)}, kw)

def frame_of(u, P, bone): return _rig(u).fk({k: v for k, v in P.items() if k != 'aims'}, bone)
def lay(way, axle):
    z = V(way).normalized(); x = V(axle) - z * V(axle).dot(z); x = x.normalized() if x.length > 1e-3 else z.orthogonal().normalized(); return Matrix((x, z.cross(x), z)).transposed()

def reach_(u, P, sd, to, elbow):
    """grab(), and the shoulder slides toward a mark that is out of reach"""
    a_, f_, h_ = 'arm' + sd, 'fore' + sd, 'hand' + sd; H_ = u.H; L = (H_[f_] - H_[a_]).length + (H_[h_] - H_[f_]).length; P = {**P, a_: {k: v for k, v in P.get(a_, {}).items() if k != 'l'}}
    S = frame_of(u, P, a_); S = S.to_translation(); d = V(to) - S; miss = d.length - L * .985
    if miss > 0:
        m = min(miss, GIVE); w = frame_of(u, P, 'chest').to_3x3().normalized().inverted() @ (d.normalized() * m); P[a_] = {**P[a_], 'l': tuple(w)}
        if miss > GIVE + .03: u.__dict__.setdefault('_short', {}).setdefault(sd, []).append(round(miss - GIVE, 2))
    P = grab(u, P, sd, to, (0, 0, 0), elbow)
    if 'l' in P[a_]: P['pad' + sd] = {**P.get('pad' + sd, {}), 'l': P[a_]['l']}
    return P

def fists(u, P, sd, z, k=1.):
    """Turns a fist round a shaft that runs along z."""
    s = 1 if sd == '_L' else -1; F_ = frame_of(u, P, 'fore' + sd); h = frame_of(u, P, 'hand' + sd).to_translation(); e = F_.to_translation(); x = e - h; x = x - z * x.dot(z); x = x.normalized() if x.length > 1e-3 else z.orthogonal().normalized()
    M = Matrix((x, z.cross(x), z)).transposed() @ rest_fist((0, 0, 0), s).to_3x3().inverted(); own = F_.to_3x3().normalized(); q = (own.inverted() @ M).to_quaternion(); q0 = Quaternion()
    e = (q0 if k <= 0 else q if k >= 1 else q0.slerp(q, k)).to_euler('XYZ'); old = u._arms.get('hand' + sd)
    if old is not None: e.make_compatible(old)
    u._arms['hand' + sd] = e.copy(); P['hand' + sd] = {**P.get('hand' + sd, {}), 'r': tuple(e)}; return P

def solved(u, P, elbows=((-.7, .6, -.5), (.7, .5, -.6)), weapon=None):
    """One frame: the arms, the fists, the weapon and the shoulder plates of a pose()."""
    P = dict(P); W = weapon or WEAPON; g = {k: V(P.pop('@' + k)['l']) for k in ('at', 'way', 'axle', 'gap', 'off', 'free') if '@' + k in P}
    if not hasattr(u, '_arms'): u._arms = {}
    if g:
        z = g['way'].normalized(); off = clamp(g['off'][0]); L = ((u.H['fore_L'] - u.H['arm_L']).length + (u.H['hand_L'] - u.H['fore_L']).length) * .98; S0 = frame_of(u, {**P, 'arm_L': {}}, 'arm_L').to_translation(); at = g['at']
        def near(h):          # where along the shaft the left arm reaches best, and what it is short of there
            S = S0 - h; m = S.dot(z); q = L * L - (S - z * m).length_squared; gap = clamp(clamp(g['gap'][0], m - math.sqrt(q), m + math.sqrt(q)) if q > 0 else m, *SPAN); d = S - z * gap; return gap, d.normalized() * max(0., d.length - L - GIVE)
        for _ in range(4):          # both fists stay on the shaft: the weapon comes to the arm that is too short
            gap, d = near(at); at = at + d * (1 - off)
        P = reach_(u, P, '_R', at, elbows[0]); h = frame_of(u, P, 'hand_R').to_translation(); gap = near(h)[0]
        P = reach_(u, P, '_L', (h + z * gap).lerp(g['free'], off), elbows[1]); P = fists(u, P, '_R', z); P = fists(u, P, '_L', z, 1 - smooth(.1, .7, off))
        P['aims'] = {**P.get('aims', {}), W: tuple(lay(z, g['axle']).to_euler('XYZ'))}
    for sd in ('_R', '_L'):
        e = P.get('arm' + sd, {}).get('r', (0, 0, 0)); q = Quaternion().slerp(_mat(e).to_quaternion(), PADS); P['pad' + sd] = {**P.get('pad' + sd, {}), 'r': tuple(a + b for a, b in zip(q.to_euler('XYZ'), P.get('pad' + sd, {}).get('r', (0, 0, 0))))}
    return P

def short(u, name):
    if getattr(u, '_short', None): print('SHORT', name, {k: (len(v), max(v)) for k, v in u._short.items()}); u._short = {}

def go(u, n, keys, cloth=(), after=None, last=None, **kw):
    """play() for these poses. after(f, P): a touch on each blended pose, before it is solved; last(f, P): after."""
    def fin(f, P):
        if after: P = after(f, P) or P
        P = solved(u, P, **kw); return (last(f, P) or P) if last else P
    kit.play(u, n, keys, cloth, fin); short(u, u.ao.animation_data.action.name)

def round_(u, n, at, cloth=(), **kw):
    """loop() for these poses."""
    kit.loop(u, n, lambda f: solved(u, at(f), **kw), cloth); short(u, u.ao.animation_data.action.name)

def toss(u, n, items, hop=5):
    """Parts that come off and fly (as in _undead.py): (bone, f0, f1, where it lies, how it lies (Euler), height of the bow, (axis, whole turns)[, height of the hop]), parents first."""
    import bpy
    from mathutils import Euler
    scn = bpy.context.scene; at = {}
    for it in items: scn.frame_set(it[1]); M = u.ao.pose.bones[it[0]].matrix; at[it[0]] = (M.to_translation(), M.to_3x3().normalized().to_quaternion())
    for f in range(min(it[1] for it in items) + 1, n + 1):
        scn.frame_set(f)
        for it in items:
            b, f0, f1, p1, r1, high, (ax, turns) = it[:7]; h = it[7] if len(it) > 7 else .06; p0, q0 = at[b]
            if f <= f0: continue
            t = clamp((f - f0) / (f1 - f0)); p = p0.lerp(V(p1), t); p.z += 4 * high * t * (1 - t); q1 = Euler(r1, 'XYZ').to_quaternion(); q = Quaternion(V(ax).normalized(), -TAU * turns * t) @ q0.slerp(q1, smooth(0, 1, t))
            k = bump(f, f1, f1 + hop); p.z += h * k; q = Quaternion((1, 0, 0), .25 * k * min(1, h / .06)) @ q; place(u, f, b, p, q.to_euler('XYZ'))

def feet_on(P, fr, fl):
    """The feet as channels of the pose itself ((dx, dy, dz[, pitch, yaw]) each), for clips that turn(): solved with the rest."""
    for k, q in (('@fr', fr), ('@fl', fl)): q = tuple(q) + (0,) * (5 - len(q)); P[k] = {'l': q[:3], 'r': (q[3], 0, q[4])}
    return P
def turned(u, P, a):
    """The whole pose turned round the spot by a (feet, hips, hands, weapon), and its feet planted: it can spin all the way round."""
    P = dict(P); R_ = Matrix.Rotation(a, 3, 'Z'); H_ = u.H; rt = lambda v: R_ @ V(v); h = P.get('hips', {}); r = h.get('r', (0, 0, 0)); c = H_['hips'].copy(); c.z = 0; hp = V(h.get('l', (0, 0, 0)))
    M = R_ @ _mat(r); P['hips'] = {**h, 'r': tuple(M.to_euler('XYZ')), 'l': tuple(rt(hp + c) - c)}; ft = {}
    for k in ('@at', '@way', '@axle', '@free'):
        if k in P: P[k] = Lo(*rt(P[k]['l']))
    for sd in ('_R', '_L'):
        q = P.pop('@f' + sd[1].lower()); w = H_['foot' + sd]; ft[sd] = (*(rt(w + V(q['l'])) - w), q['r'][0], q['r'][2] + a)
    return plant(u, P, ft['_R'], ft['_L'])
def held_back(u, n, least):
    """Cloaks stay out of the back: {bone: least turn about x}, after the springs."""
    import bpy
    scn = bpy.context.scene; pb = u.ao.pose.bones; rec = []
    for f in range(n + 1): scn.frame_set(f); rec.append({b: max(k, pb[b].rotation_euler.x) for b, k in least.items()})
    for f, q in enumerate(rec):
        for b, x in q.items(): scn.frame_set(f); pb[b].rotation_euler.x = x; pb[b].keyframe_insert('rotation_euler', frame=f)
