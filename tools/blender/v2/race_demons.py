# Shared demon parts and animation helpers for the Warband (v2) demon units: fallen_lancer, storm_tyrant, rimefiend,
# shade_imp, gargoyle, greater_demon. Demon language: digitigrade hoofed or clawed legs, a forward-leaning prowl, big
# curling horns, spined backs, barbed tails, clawed hands, crimson / ember / obsidian skin split by glowing cracks.
#
# Animation helpers:
#   sampler(keys)          keys [(frame, pose[, ease])] -> pose at any frame (ease of the segment that starts there)
#   bake_action(u, pf, n, springs, loop)   keys every frame from a pose function, with spring-driven follow-through
#                          on cloth, tails, wing tips and halos: they trail their parents and overshoot when they stop.
import math
from mathutils import Vector
from kit import R, Lo, Sc, merge
from races import horn, claws, curve, bez, flat, frame

V = Vector


# ====================================================================== animation
def _ease(kind, t):
    t = max(0.0, min(1.0, t))
    if kind == 'lin': return t
    if kind == 'in': return t * t
    if kind == 'in3': return t * t * t
    if kind == 'out': return 1 - (1 - t) ** 2
    if kind == 'hold': return 0.0
    return t * t * (3 - 2 * t)


def _get(p, b, k, dflt):
    return p.get(b, {}).get(k, dflt)


def lerp_pose(a, b, t):
    out = {}
    bones = (set(a) | set(b)) - {'aims'}
    for bn in bones:
        d = {}
        for k, z in (('r', (0, 0, 0)), ('l', (0, 0, 0)), ('s', (1, 1, 1))):
            x, y = _get(a, bn, k, z), _get(b, bn, k, z)
            if x == z and y == z: continue
            d[k] = tuple(xa + (ya - xa) * t for xa, ya in zip(x, y))
        if d: out[bn] = d
    aa, ab = a.get('aims', {}), b.get('aims', {})
    if aa or ab:
        am = {}
        for bn in set(aa) | set(ab):
            if bn in aa and bn in ab: am[bn] = tuple(x + (y - x) * t for x, y in zip(aa[bn], ab[bn]))
            else: am[bn] = aa.get(bn) if t < 0.5 and bn in aa else ab.get(bn, aa.get(bn))
        out['aims'] = am
    return out


def sampler(keys):
    """keys: [(frame, pose)] or [(frame, pose, ease)]; ease ('smooth', 'lin', 'in', 'in3', 'out', 'hold') shapes the
    segment that starts at that key. Returns pf(frame) -> pose."""
    ks = [(k[0], k[1], k[2] if len(k) > 2 else 'smooth') for k in keys]

    def pf(f):
        if f <= ks[0][0]: return ks[0][1]
        for (f0, p0, e), (f1, p1, _) in zip(ks, ks[1:]):
            if f0 <= f <= f1: return lerp_pose(p0, p1, _ease(e, (f - f0) / max(1e-6, f1 - f0)))
        return ks[-1][1]
    return pf


def _anc(u, b):
    out = []; p = u.BONES[b][0]
    while p: out.append(p); p = u.BONES[p][0]
    return out


def bake_action(u, pf, n, springs=None, loop=False, step=1):
    """Key frames 0..n from pf(f). springs: {bone: dict(w=freq rad/frame, z=damping, g=gain, kv=(kx, ky, kz))}.
    A spring bone's own rotation is replaced by a damped spring that chases (sum of parent rotations + its own keyed
    rotation) in world terms, so it lags 2 to 4 frames and overshoots. kv adds a drag from the body's travel: the hips
    and root translation velocity (x, y, z) times kv goes onto (rx, ry, rz). Spring bones are simulated in skeleton
    order so chains (tail, tail2, tail3) whip."""
    springs = springs or {}
    order = [b for b in u.BONES if b in springs]
    anc = {b: _anc(u, b) for b in order}

    def P(f):
        if loop: f = f % n
        return pf(max(0, f))

    start = -2 * n if loop else 0
    state = {b: None for b in order}
    res = {}
    prev = None
    for f in range(start, n + 1):
        p = P(f)
        loc = [sum(_get(p, b, 'l', (0, 0, 0))[i] for b in ('root', 'hips')) for i in range(3)]
        vel = [0, 0, 0] if prev is None else [loc[i] - prev[i] for i in range(3)]
        prev = loc
        simv = {}
        for b in order:
            sp = springs[b]; w = sp.get('w', 0.55); z = sp.get('z', 0.45); g = sp.get('g', 1.0); kv = sp.get('kv', (0, 0, 0))
            A = [sum((simv.get(a) or _get(p, a, 'r', (0, 0, 0)))[i] for a in anc[b]) for i in range(3)]
            own = _get(p, b, 'r', (0, 0, 0))
            G = [A[i] + own[i] - kv[i] * vel[1 if i == 0 else 0 if i == 2 else 2] for i in range(3)]
            if state[b] is None: state[b] = [list(G), [0.0, 0.0, 0.0]]
            th, vv = state[b]
            for _ in range(4):
                dt = 0.25
                for i in range(3):
                    a_ = -w * w * (th[i] - G[i]) - 2 * z * w * vv[i]
                    vv[i] += a_ * dt; th[i] += vv[i] * dt
            loc_r = tuple(own[i] + g * (th[i] - A[i] - own[i]) for i in range(3))
            simv[b] = loc_r
        if f >= 0: res[f] = (p, simv)
    for f in range(0, n + 1, step):
        p, simv = res[f]
        q = {k: (dict(v) if k != 'aims' else dict(v)) for k, v in p.items()}
        for b, r in simv.items():
            d = dict(q.get(b, {})); d['r'] = r; q[b] = d
        u.key(f, q)
    if (n % step) and n not in range(0, n + 1, step):
        p, simv = res[n]
        q = dict(p)
        for b, r in simv.items():
            d = dict(q.get(b, {})); d['r'] = r; q[b] = d
        u.key(n, q)


# ====================================================================== shapes
def feather(u, mat, bone, root, dirv, L, W, up=(0, 1, 0), thick=0.024, rag=False):
    """A broad pointed feather from root along dirv, its flat face toward up. rag cuts a notch out of its trailing
    edge (worn, fallen-angel feathers)."""
    X, Y, Z = frame(dirv, up)
    out = [(0, 0), (0.15, 0.42), (0.5, 0.55), (0.82, 0.4), (1.0, 0.0), (0.8, -0.22), (0.5, -0.3), (0.15, -0.22)]
    if rag: out[5] = (0.72, -0.05)
    pts = [tuple(V(root) + X * (L * a) + Z * (W * b)) for a, b in out]
    return u.poly(mat, bone, pts, [list(range(len(pts)))], solid=thick, smooth=True)


def limb_crack(u, bone, a, b, ra, rb, face, mat='glow', k=4, jag=0.35, r=0.013, seed=0):
    """A glowing crack running down a limb's surface from a to b (radii ra, rb), on the side facing `face`: a zigzag
    of thin glow tubes just proud of the skin."""
    a, b = V(a), V(b); d = (b - a); f = V(face); f = (f - d.normalized() * d.normalized().dot(f)).normalized()
    s = d.normalized().cross(f)
    pts = []
    for i in range(k + 1):
        t = i / k
        rad = ra + (rb - ra) * t
        j = (jag * (1 if (i + seed) % 2 else -1)) if 0 < i < k else 0
        q = a + d * t + (f * math.cos(j) + s * math.sin(j)) * (rad * 1.0 + 0.004)
        pts.append(q)
    for p0, p1 in zip(pts, pts[1:]): u.limb(mat, bone, p0, p1, r, r * 0.85, n=4, smooth=False)
    # a forked branch off the middle
    m = pts[k // 2]
    u.limb(mat, bone, m, m + d * 0.18 + s * (ra * 0.5), r * 0.8, r * 0.4, n=4, smooth=False)


def spine_row(u, mat, bone, pts, h0, h1, r0, r1, back=(0, 1, 0.5)):
    """A row of back spines at pts, heights h0..h1 and radii r0..r1, raking back and up."""
    k = len(pts)
    bk = V(back).normalized()
    for i, p in enumerate(pts):
        t = i / max(1, k - 1)
        h = h0 + (h1 - h0) * t; r = r0 + (r1 - r0) * t
        u.spike(mat, bone, V(p), V(p) + bk * h, r, n=5)


def demon_face(u, bone, hc, r, skin, skinD, eye, ink, fang, jaw=None, snout=1.0, ears=True, brow=1.0):
    """A demon face facing -Y: a broad skull, an angry V brow, slanted burning eyes deep under it, a short snout with
    slit nostrils, cheekbones, a heavy fanged jaw (on its own bone if jaw is given), swept pointed ears."""
    hc = V(hc); jb = jaw or bone
    u.ball(skin, bone, r, hc, scale=(0.92, 1.0, 1.0), seg=12, rings=8)
    u.box(skin, bone, (0.95 * r, 0.7 * r * snout, 0.55 * r), hc + V((0, -0.72 * r, -0.28 * r)), taper=(0.7, 0.9), bevel=0.22 * r, seg=1)  # snout
    for sx in (-1, 1):
        u.box(skinD, bone, (0.75 * r * brow, 0.42 * r, 0.26 * r), hc + V((0.36 * r * sx, -0.78 * r, 0.2 * r)), rot=(0.25, 0, -0.38 * sx), bevel=0.1 * r, seg=1)  # V brow
        u.ball(skinD, bone, 0.32 * r, hc + V((0.55 * r * sx, -0.6 * r, -0.15 * r)), scale=(1, 0.8, 0.7), seg=7, rings=5)  # cheekbone
        u.box(ink, bone, (0.4 * r, 0.12 * r, 0.2 * r), hc + V((0.33 * r * sx, -0.86 * r, 0.0)), rot=(0, 0, -0.35 * sx), bevel=0.0)  # socket
        u.box(eye, bone, (0.34 * r, 0.12 * r, 0.13 * r), hc + V((0.33 * r * sx, -0.9 * r, 0.01 * r)), rot=(0, 0, -0.35 * sx), bevel=0.0)  # burning eye
        u.box(ink, bone, (0.07 * r, 0.1 * r, 0.12 * r), hc + V((0.13 * r * sx, -1.1 * r * snout, -0.3 * r)), rot=(0, 0, 0.3 * sx), bevel=0.0)  # nostril
        if ears:
            flat(u, skin, bone, hc + V((0.8 * r * sx, 0.05 * r, 0.05 * r)), (sx, 0.55, 0.35), (0, 0, 1),
                 [(0, -0.25 * r), (0.3 * r, 0.3 * r), (1.25 * r, 0.05 * r), (0.4 * r, -0.28 * r)], thick=0.03, bevel=0.006)
    # jaw: heavy, underslung, with fangs up and down
    u.box(skinD, jb, (1.05 * r, 0.85 * r, 0.42 * r), hc + V((0, -0.45 * r, -0.72 * r)), taper=(0.8, 0.95), bevel=0.16 * r, seg=1)
    u.box(ink, jb, (0.75 * r, 0.25 * r, 0.12 * r), hc + V((0, -0.84 * r, -0.55 * r)), bevel=0.0)  # maw
    for sx in (-1, 1):
        u.spike(fang, bone, hc + V((0.26 * r * sx, -0.9 * r, -0.42 * r)), hc + V((0.27 * r * sx, -0.95 * r, -0.72 * r)), 0.085 * r, n=4)   # upper fangs
        u.spike(fang, jb, hc + V((0.4 * r * sx, -0.82 * r, -0.65 * r)), hc + V((0.46 * r * sx, -0.9 * r, -0.32 * r)), 0.1 * r, n=4)   # tusks up
    return hc


def digi_joints(hip, s=1.0):
    """Rest joints of a digitigrade leg from the hip: knee forward, hock back, ankle under the hip."""
    hip = V(hip)
    knee = hip + V((0.01 * (1 if hip.x > 0 else -1), -0.15 * s, -0.4 * s))
    hock = V((hip.x * 1.02, 0.13 * s, 0.27 * s))
    ank = V((hip.x * 1.02, -0.02 * s, 0.085 * s))
    return knee, hock, ank


def digi_leg(u, th, sh, ft, hip, s, skin, skinD, hoof, armour=None, armourD=None, trim=None, fur=None, glow=None, talons=None):
    """A big digitigrade leg: a muscled thigh, the knee forward, a long shin back to a high hock, the cannon down to a
    cloven hoof (or a clawed foot with talons=paint). Optional layered armour (cuisse, knee cop with a spike, greave),
    a fetlock fur tuft and a glowing crack down the thigh."""
    hip = V(hip); sx = 1 if hip.x > 0 else -1
    knee, hock, ank = digi_joints(hip, s)
    u.ball(skin, th, 0.15 * s, hip + V((0, 0, -0.02 * s)), scale=(1.0, 1.05, 1.1), seg=10, rings=7)
    u.limb(skin, th, hip, knee, 0.145 * s, 0.1 * s, n=10)
    u.ball(skin, th, 0.12 * s, hip.lerp(knee, 0.45) + V((0, -0.04 * s, 0)), scale=(1.0, 1.1, 1.3), seg=9, rings=6)   # quad muscle
    u.ball(skinD, sh, 0.1 * s, knee, seg=9, rings=6)
    u.limb(skin, sh, knee, hock, 0.1 * s, 0.07 * s, n=9)
    u.ball(skin, sh, 0.08 * s, knee.lerp(hock, 0.35) + V((0, 0.03 * s, 0)), scale=(0.9, 1.2, 1.3), seg=8, rings=5)   # calf
    u.ball(skinD, sh, 0.07 * s, hock, seg=8, rings=5)
    u.limb(skinD, sh, hock, ank, 0.065 * s, 0.058 * s, n=8)
    u.spike(skinD, sh, hock + V((0, 0.02 * s, 0)), hock + V((0, 0.14 * s, 0.06 * s)), 0.035 * s, n=5)               # hock spur
    if talons:
        u.box(skinD, ft, (0.17 * s, 0.2 * s, 0.09 * s), ank + V((0, -0.06 * s, -0.04 * s)), taper=(0.8, 0.7), bevel=0.035 * s)
        for i in range(3):
            a = (i - 1) * 0.35
            b0 = ank + V((0.06 * s * (i - 1), -0.14 * s, -0.04 * s))
            u.spike(talons, ft, b0, b0 + V((0.05 * s * math.sin(a), -0.13 * s, -0.04 * s)), 0.035 * s, n=5)
        u.spike(talons, ft, ank + V((0, 0.05 * s, -0.04 * s)), ank + V((0, 0.14 * s, -0.07 * s)), 0.03 * s, n=4)
    else:
        for k in (-1, 1):  # cloven hoof
            u.box(hoof, ft, (0.09 * s, 0.21 * s, 0.12 * s), ank + V((0.048 * s * k, -0.055 * s, -0.035 * s)), taper=(0.8, 0.6), rot=(0, 0, 0.08 * k), bevel=0.025 * s)
        u.box(skinD, ft, (0.17 * s, 0.14 * s, 0.07 * s), ank + V((0, 0.0, 0.04 * s)), bevel=0.03 * s)
    if fur:
        u.ball(fur, ft, 0.09 * s, ank + V((0, 0.02 * s, 0.06 * s)), scale=(1.2, 1.3, 0.8), seg=8, rings=5)
        for k in range(3):
            p = hock.lerp(ank, 0.2 + 0.25 * k)
            u.spike(fur, sh, p + V((0, 0.03 * s, 0)), p + V((0.02 * sx * s, 0.13 * s, -0.08 * s)), 0.05 * s, n=5)
    if glow:
        limb_crack(u, th, hip + V((0, 0, -0.06 * s)), knee + V((0, 0, 0.06 * s)), 0.14 * s, 0.1 * s, (sx, -0.4, 0), mat=glow, k=4, seed=1 if sx > 0 else 0)
    if armour:
        ad = armourD or armour
        u.box(armour, th, (0.27 * s, 0.26 * s, 0.3 * s), hip.lerp(knee, 0.42) + V((0.02 * sx * s, -0.05 * s, 0)), rot=(-0.38, 0, 0), taper=(0.85, 0.9), bevel=0.06 * s, seg=2)   # cuisse
        u.box(ad, th, (0.29 * s, 0.27 * s, 0.07 * s), hip.lerp(knee, 0.18) + V((0.02 * sx * s, -0.06 * s, 0)), rot=(-0.38, 0, 0), bevel=0.025 * s)
        u.ball(ad, sh, 0.115 * s, knee + V((0, -0.035 * s, 0.01 * s)), scale=(1.05, 0.9, 1.0), seg=10, rings=6)             # knee cop
        u.spike(armour, sh, knee + V((0, -0.1 * s, 0.02 * s)), knee + V((0, -0.3 * s, 0.1 * s)), 0.055 * s, n=6)            # knee spike
        u.box(armour, sh, (0.17 * s, 0.13 * s, 0.3 * s), knee.lerp(hock, 0.48) + V((0, -0.045 * s, 0)), rot=(0.95, 0, 0), taper=(0.8, 0.9), bevel=0.035 * s)  # greave
        if trim:
            u.box(trim, sh, (0.19 * s, 0.14 * s, 0.035 * s), knee.lerp(hock, 0.2) + V((0, -0.06 * s, 0)), rot=(0.95, 0, 0), bevel=0.012 * s)
            u.box(trim, th, (0.3 * s, 0.28 * s, 0.03 * s), hip.lerp(knee, 0.62) + V((0.02 * sx * s, -0.05 * s, 0)), rot=(-0.38, 0, 0), bevel=0.01 * s)
        u.box(ad, sh, (0.12 * s, 0.1 * s, 0.17 * s), hock.lerp(ank, 0.45) + V((0, -0.035 * s, 0)), rot=(-0.1, 0, 0), bevel=0.025 * s)   # cannon plate
    return knee, hock, ank


def chain_tail(u, bones, pts, r0, mat, tipmat=None, spines=None, glow=None):
    """A tail over a chain of bones: pts are rest points; segment i goes on bones[i * len(bones) // segments]. A barbed
    spade at the end, optional back spines along the top and a glow line."""
    k = len(pts) - 1
    for i in range(k):
        b = bones[min(i * len(bones) // k, len(bones) - 1)]
        ra = r0 * (1 - 0.78 * i / k); rb = r0 * (1 - 0.78 * (i + 1) / k)
        u.limb(mat, b, pts[i], pts[i + 1], ra, rb, n=8)
        u.ball(mat, b, rb * 1.02, pts[i + 1], seg=8, rings=5)
        if spines and i < k - 1:
            m = V(pts[i]).lerp(V(pts[i + 1]), 0.5); d = (V(pts[i + 1]) - V(pts[i])).normalized()
            upv = (V((0, 0, 1)) - d * d.z).normalized()
            u.spike(spines, b, m + upv * ra * 0.7, m + upv * (ra * 0.7 + 0.09 * (1 - i / k) + 0.03) + d * 0.06, ra * 0.45, n=4)
    a, b_ = V(pts[-2]), V(pts[-1])
    d = (b_ - a).normalized(); upv = V((0, 0, 1)) - d * d.z
    flat(u, tipmat or mat, bones[-1], b_ - d * 0.03, d, upv,
         [(0, 0.0), (0.08, 0.13), (0.06, 0.04), (0.27, 0.0), (0.06, -0.04), (0.08, -0.13)], thick=0.035, bevel=0.008)
    if glow:
        for i in range(k - 1):
            b = bones[min(i * len(bones) // k, len(bones) - 1)]
            p0 = V(pts[i]); p1 = V(pts[i + 1]); d = (p1 - p0).normalized(); upv = (V((0, 0, 1)) - d * d.z).normalized()
            s = d.cross(upv)
            ra = r0 * (1 - 0.78 * i / k)
            u.limb(glow, b, p0 + s * ra * 0.95, p1 + s * ra * 0.75, 0.012, 0.01, n=4, smooth=False)
            u.limb(glow, b, p0 - s * ra * 0.95, p1 - s * ra * 0.75, 0.012, 0.01, n=4, smooth=False)


def bat_wing(u, sx, wb, wm, wt, J0, J1, J2, s, membrane, bonemat, claw, membrane2=None, glow=None, fingers=4):
    """A big leathery wing: an arm from the back (J0) to the elbow (J1) on wb, the forearm to the wrist (J2) on wm, and
    `fingers` long finger bones fanned from the wrist on wt, a hooked thumb claw, membranes between with scalloped
    edges, a little glow vein if glow is given. Spread out to the side and back (+Y), facing back."""
    J0, J1, J2 = V(J0), V(J1), V(J2)
    u.limb(bonemat, wb, J0, J1, 0.07 * s, 0.055 * s, n=8)
    u.ball(bonemat, wm, 0.06 * s, J1, seg=8, rings=5)
    u.limb(bonemat, wm, J1, J2, 0.055 * s, 0.04 * s, n=8)
    u.ball(bonemat, wt, 0.048 * s, J2, seg=8, rings=5)
    u.spike(claw, wt, J2 + V((0, -0.02 * s, 0.02 * s)), J2 + V((0.05 * sx * s, -0.1 * s, 0.2 * s)), 0.04 * s, n=5)   # thumb
    u.spike(claw, wm, J1 + V((0, 0, 0.03 * s)), J1 + V((-0.02 * sx * s, 0.03 * s, 0.22 * s)), 0.045 * s, n=5)          # elbow hook
    ang = [0.55, 0.05, -0.55, -1.05, -1.45][:fingers]
    lens = [1.05, 1.15, 0.95, 0.75, 0.6][:fingers]
    tips = []
    for a, L in zip(ang, lens):
        d = V((math.cos(a) * sx, 0.28, math.sin(a))).normalized()
        t = J2 + d * L * s
        mid = J2 + d * L * s * 0.5 + V((0, 0.04 * s, 0.03 * s))
        u.limb(bonemat, wt, J2, mid, 0.035 * s, 0.025 * s, n=6)
        u.limb(bonemat, wt, mid, t, 0.025 * s, 0.008 * s, n=5)
        u.ball(bonemat, wt, 0.026 * s, mid, seg=5, rings=4)
        tips.append(t)

    def bow(a, b, k=0.2):
        m = (a + b) / 2
        return m + (J2 - m) * k + V((0, 0.05 * s, 0))

    def fan(mat, bone, hub, rim):
        verts = [tuple(hub)] + [tuple(p) for p in rim]
        faces = [[0, i, i + 1] if sx > 0 else [0, i + 1, i] for i in range(1, len(rim))]
        u.poly(mat, bone, verts, faces, solid=0.024, smooth=True)
    rim = [J2 + (tips[0] - J2) * 0.12]
    for a, b in zip(tips, tips[1:]): rim += [a, bow(a, b)]
    rim.append(tips[-1])
    fan(membrane, wt, J2, rim)
    low = J0 + V((0.05 * sx * s, 0.08 * s, -0.62 * s))
    fan(membrane2 or membrane, wm, J1, [J2, tips[-1] + (J2 - tips[-1]) * 0.05, bow(tips[-1], low, 0.22)])
    fan(membrane2 or membrane, wb, J1, [bow(tips[-1], low, 0.22), low, J0 + V((0, 0.03 * s, -0.12 * s)), J0])
    if glow:   # an ember vein along the forearm
        u.limb(glow, wm, J1 + V((0, 0.045 * s, 0)), J2 + V((0, 0.035 * s, 0)), 0.014, 0.012, n=4, smooth=False)
    return tips


def feather_wing(u, sx, wb, wm, wt, J0, J1, J2, s, mat, matD, bonemat, glow=None, rag=True):
    """A great feathered wing (black, fallen): a bony arm J0 -> J1 -> J2, long primaries fanned off the wrist on wt,
    secondaries along the forearm on wm, tertials by the body on wb, with a row of shorter coverts over them."""
    J0, J1, J2 = V(J0), V(J1), V(J2)
    up = (0, 1, 0)
    u.limb(bonemat, wb, J0, J1, 0.075 * s, 0.06 * s, n=8)
    u.ball(bonemat, wm, 0.065 * s, J1, seg=8, rings=5)
    u.limb(bonemat, wm, J1, J2, 0.06 * s, 0.045 * s, n=8)
    u.ball(bonemat, wt, 0.05 * s, J2, seg=8, rings=5)
    u.limb(bonemat, wt, J2, J2 + V((0.3 * sx * s, 0.04 * s, 0.05 * s)), 0.045 * s, 0.02 * s, n=6)
    # primaries: off the wrist, fanned from out-and-up to down
    for i in range(7):
        a = 0.35 - i * 0.24
        d = V((math.cos(a) * sx, 0.12, math.sin(a)))
        root = J2 + V((0.04 * sx * s * i * 0.5, 0.02 * s, -0.02 * s * i))
        L = (0.95 - 0.06 * abs(i - 1.5)) * s
        feather(u, mat if i % 2 == 0 else matD, wt, root, d, L, 0.15 * s, up=up, rag=rag and i in (2, 5))
    # secondaries: along the forearm, hanging down and back
    for i in range(5):
        t = i / 4.0
        root = J1.lerp(J2, t) + V((0, 0.02 * s, -0.02 * s))
        d = V((0.28 * sx * (0.3 + t), 0.18, -1.0))
        feather(u, matD if i % 2 == 0 else mat, wm, root, d, (0.78 - 0.08 * t) * s, 0.15 * s, up=up, rag=rag and i == 3)
    # tertials by the body
    for i in range(3):
        t = i / 2.0
        root = J0.lerp(J1, 0.35 + 0.6 * t) + V((0, 0.03 * s, -0.03 * s))
        d = V((0.12 * sx, 0.25, -1.0))
        feather(u, mat, wb, root, d, (0.72 - 0.06 * i) * s, 0.14 * s, up=up)
    # coverts: shorter, overlapping, a second layer over the roots (offset back so they sit on top)
    for i in range(3):
        t = 0.1 + i * 0.4
        root = J1.lerp(J2, t) + V((0, 0.05 * s, 0.03 * s))
        feather(u, matD, wm, root, V((0.2 * sx, 0.2, -1.0)), 0.36 * s, 0.15 * s, up=up)
    for i in range(2):
        root = J2 + V((0.05 * sx * i * s, 0.05 * s, 0.0))
        a = 0.1 - i * 0.4
        feather(u, matD, wt, root, V((math.cos(a) * sx, 0.15, math.sin(a))), 0.42 * s, 0.12 * s, up=up)
    if glow:   # ember-lit edge along the wrist: a fallen light still smouldering
        u.limb(glow, wm, J1 + V((0, -0.03 * s, 0.05 * s)), J2 + V((0, -0.03 * s, 0.04 * s)), 0.016, 0.013, n=4, smooth=False)


def embers(u, bone, c, n=12, spread=0.4, mat='glow', size=0.045, seed=3):
    """Glowing ember chips around c on their own bone (kept at scale 0.01 except when a demon burns out)."""
    import random
    rnd = random.Random(seed)
    c = V(c)
    for i in range(n):
        p = c + V((rnd.uniform(-1, 1) * spread, rnd.uniform(-1, 1) * spread * 0.7, rnd.uniform(-0.6, 1) * spread))
        u.ball(mat, bone, size * rnd.uniform(0.7, 1.3), p, scale=(1, 1, 1.8), rot=(rnd.uniform(0, 3), rnd.uniform(0, 3), 0), seg=4, rings=2, smooth=False)


def lighten(u, box_seg=1, ball_cap=(10, 6), limb_cap=7, lathe_cap=12):
    """Keep a unit inside its triangle budget: boxes default to one bevel segment, plates to no bevel, balls, tubes
    and lathes are capped."""
    _box, _ball, _limb, _plate, _lathe = u.box, u.ball, u.limb, u.plate, u.lathe
    def plate(mat, bone, outline, loc, rot=(0, 0, 0), thick=0.03, bevel=0.0): return _plate(mat, bone, outline, loc, rot, thick, bevel)
    def lathe(mat, bone, profile, loc, rot=(0, 0, 0), n=12, smooth=True): return _lathe(mat, bone, profile, loc, rot, min(n, lathe_cap), smooth)
    u.plate, u.lathe = plate, lathe
    def box(*a, seg=None, **k): return _box(*a, seg=box_seg if seg is None else seg, **k)
    def ball(mat, bone, r, loc, scale=(1, 1, 1), rot=(0, 0, 0), seg=12, rings=8, smooth=True):
        return _ball(mat, bone, r, loc, scale=scale, rot=rot, seg=min(seg, ball_cap[0]), rings=min(rings, ball_cap[1]), smooth=smooth)
    def limb(mat, bone, a, b, r1, r2=None, n=10, bevel=0.0, smooth=True):
        return _limb(mat, bone, a, b, r1, r2, n=min(n, limb_cap), bevel=bevel, smooth=smooth)
    u.box, u.ball, u.limb = box, ball, limb


def pauldron(u, mat, matD, trim, bone, sh, sx, s=1.0, rivet=None, spikes=None, n=12):
    """A huge layered pauldron: three flared plate domes stepping down and out over the shoulder, trim bands between,
    rivets along the top band and curved spikes."""
    sh = V(sh)
    prof = [(0.0, 0.17), (0.13, 0.16), (0.23, 0.1), (0.29, 0.01), (0.31, -0.04)]
    for i in range(3):
        k = (1.0 + 0.05 * i) * s
        c = sh + V((0.07 * sx * s + 0.05 * i * sx * s, 0, 0.03 * s - 0.1 * i * s))
        u.lathe([mat, matD, mat][i], bone, [(r * k, z * k * (0.85 - 0.15 * i)) for r, z in prof], c, rot=(0, (0.35 + 0.12 * i) * sx, 0), n=n)
        if trim and i < 2:
            u.lathe(trim, bone, [(0.305 * k, -0.02 * k), (0.32 * k, -0.045 * k)], c, rot=(0, (0.35 + 0.12 * i) * sx, 0), n=n)
    if rivet:
        for i in range(3):
            a = -0.9 + i * 0.9
            u.ball(rivet, bone, 0.024 * s, sh + V((0.07 * sx * s + 0.24 * s * math.cos(a) * sx, 0.24 * s * math.sin(a), 0.06 * s - 0.08 * abs(math.cos(a)) * s)), seg=5, rings=3)
    if spikes:
        for i, (dx, dy, L) in enumerate(((0.02, 0.0, 0.3), (0.16, 0.06, 0.22), (0.1, -0.12, 0.2))):
            b0 = sh + V((0.07 * sx * s + dx * sx * s, dy * s, 0.15 * s - 0.04 * i * s))
            u.spike(spikes, bone, b0, b0 + V((0.12 * sx * s, 0.08 * s, L * s)), (0.05 - 0.008 * i) * s, n=5)


def surf(u, mat, bone, prof, a0, a1, n, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), solid=0.02, fold=0.0, folds=8, hem=0.0, closed=False, dag=0.0):
    """An open surface of revolution about Z (robes, sleeves, collars): profile [(r, z)] from angle a0 to a1
    (0 = +X, pi/2 = +Y back, -pi/2 = front). fold adds vertical folds growing toward the last ring; hem waves the last
    ring; dag drops every other point of the last ring (a ragged hem)."""
    verts, faces = [], []
    W = n if closed else n + 1
    m = len(prof)
    for i, (r, z) in enumerate(prof):
        k = i / max(1, m - 1)
        for j in range(W):
            a = a0 + (a1 - a0) * j / n
            rr = r * (1 + fold * k * k * math.sin(folds * a))
            zz = z + (hem * k ** 3 * math.sin(folds * a + 0.7) if hem else 0)
            if dag and i == m - 1: zz -= dag * (j % 2)
            verts.append((rr * math.cos(a), rr * math.sin(a), zz))
    for i in range(m - 1):
        for j in range(n):
            j2 = (j + 1) % W if closed else j + 1
            faces.append([i * W + j, i * W + j2, (i + 1) * W + j2, (i + 1) * W + j])
    return u.poly(mat, bone, verts, faces, loc=loc, rot=rot, scale=scale, solid=solid, smooth=True)


def bolt_pts(a, b, k=5, amp=0.05, seed=0):
    """A zigzag of k segments from a to b: lightning."""
    a, b = V(a), V(b); d = b - a
    s = d.cross(V((0, 1, 0)))
    if s.length < 1e-4: s = d.cross(V((1, 0, 0)))
    s.normalize()
    pts = [a]
    for i in range(1, k):
        pts.append(a + d * (i / k) + s * amp * (1 if (i + seed) % 2 else -1))
    pts.append(b)
    return pts


def flat_bat_wing(u, sx, wb, wm, wt, J0, J1, J2, tips, membrane, bonemat, claw, membrane2=None, glow=None, s=1.0):
    """A big leathery wing laid out flat, for flyers that beat their wings: an arm from the back (J0) to the elbow (J1)
    on wb, the forearm to the wrist (J2) on wm, finger bones from the wrist to `tips` (fanned out and back) on wt, a
    hooked thumb claw, scalloped membranes between them whose faces look up. Flap it with ry on wb."""
    J0, J1, J2 = V(J0), V(J1), V(J2); tips = [V(t) for t in tips]
    u.limb(bonemat, wb, J0, J1, 0.075 * s, 0.06 * s, n=8)
    u.ball(bonemat, wm, 0.068 * s, J1, seg=8, rings=5)
    u.limb(bonemat, wm, J1, J2, 0.06 * s, 0.045 * s, n=8)
    u.ball(bonemat, wt, 0.058 * s, J2, seg=8, rings=5)
    u.spike(claw, wt, J2 + V((0, -0.02, 0.03)), J2 + V((0.06 * sx * s, -0.16 * s, 0.2 * s)), 0.045 * s, n=5)   # thumb
    u.spike(claw, wm, J1 + V((0, 0.02, 0.04)), J1 + V((0.0, 0.06 * s, 0.24 * s)), 0.045 * s, n=5)              # elbow hook
    for k, t in enumerate(tips):
        mid = J2.lerp(t, 0.5) + V((0, 0, 0.03 * s))
        u.limb(bonemat, wt, J2, mid, (0.045 - 0.006 * k) * s, 0.032 * s, n=6)
        u.ball(bonemat, wt, 0.032 * s, mid, seg=5, rings=4)
        u.limb(bonemat, wt, mid, t, 0.03 * s, 0.01 * s, n=5)

    def bow(a, b, k=0.1):
        m = (a + b) / 2
        return m + (J2 - m) * k + V((0, 0, -0.04 * s))

    def fan(mat, bone, hub, rim):
        verts = [tuple(hub)] + [tuple(p) for p in rim]
        faces = []
        for i in range(1, len(rim)):
            a, b = V(rim[i - 1]) - V(hub), V(rim[i]) - V(hub)
            faces.append([0, i, i + 1] if a.cross(b).z > 0 else [0, i + 1, i])
        u.poly(mat, bone, verts, faces, solid=0.03, smooth=True)
    rim = [J2 + (tips[0] - J2) * 0.1 + V((0, -0.04 * s, 0))]
    for a, b in zip(tips, tips[1:]): rim += [a, bow(a, b)]
    rim.append(tips[-1])
    fan(membrane, wt, J2, rim)
    low = V((J0.x + 0.3 * sx * s, J0.y + 0.85 * s, J0.z - 0.12 * s))
    fan(membrane2 or membrane, wm, J1.lerp(J2, 0.5) + V((0, 0.2 * s, 0)), [J1, J2, tips[-1], bow(tips[-1], low, 0.25), low])
    fan(membrane2 or membrane, wb, J0.lerp(J1, 0.5) + V((0, 0.25 * s, 0)), [J0, J1, low, J0 + V((0.05 * sx, 0.45 * s, -0.08 * s))])
    if glow:
        u.limb(glow, wm, J1 + V((0, 0.0, 0.05 * s)), J2 + V((0, 0.0, 0.04 * s)), 0.016, 0.013, n=4, smooth=False)
    return tips
