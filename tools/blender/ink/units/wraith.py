"""Wraith, Ink Legend: a comet of rags with claws. One long S from the beak of a deep hood, over a hunched back, down into a tail of torn cloth that never touches the ground.
Nothing in the hood but black and a skull with two hard lights; nothing in the robe but ribs round a stolen soul (it flares when it harvests). Sleeves like broken wings, and
under them hands far too large, every talon capped with gold. Gold: a spiked slave's collar, a circlet on the hood, cuffs, broad gold hems, three layers of cloth."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from ink import *
from race_undead_ink import *
SD = ((-1, '_R'), (1, '_L'))
NEW = {'head': (0, -.15, 2.14), 'skull': (0, -.15, 2.14), 'jaw': (0, -.24, 2.20), 'hoodtip': (0, .14, 2.46), 'soul': (0, -.13, 1.88)}
U = InkUnit('wraith', NEW)      # the arms keep the old model's places: its script adds them after the table of bones
H_ = U.H; A = {s: H_['arm' + sd] for s, sd in SD}; E = {s: H_['fore' + sd] for s, sd in SD}; W_ = {s: H_['hand' + sd] for s, sd in SD}
U.palette(clothD=('#4f3d60', '#2e2140', '#120d1b'), cloth=('#2f2440', '#1a1328', '#0d0a14'))
DK = 'clothD'
def leafs(P, W, d, pal='metal', th=.5, ink=.8, spl=0): return leaf(P, W, th, d, spl, pal, ink)

# ------------------------------------------------------------------ the hood: rings strung on a line that runs from the brow back to a trailing point
U.use('base', 'head')
def hood(c, d, rx, up, dn, k, n=16): M = frame(c, d, (0, d[2], -d[1]) if abs(d[1]) > .1 else (0, -.3, 1)); return [M @ q for q in kr((0, 0, 0), rx, up, dn, k, n, 0, 2.1)]
HR = [((0, -.24, 2.235), (0, -1, -.1), .118, .130, .165, .030), ((0, -.385, 2.250), (0, -1, -.30), .128, .150, .180, .040), ((0, -.415, 2.255), (0, -1, -.38), .165, .200, .215, .070), ((0, -.36, 2.262), (0, -1, -.30), .196, .215, .240, .062), ((0, -.24, 2.285), (0, -1, -.15), .222, .222, .275, .045),
      ((0, -.10, 2.300), (0, -1, 0), .225, .222, .290, .036), ((0, .04, 2.315), (0, -1, .10), .185, .195, .250, .036), ((0, .16, 2.355), (0, -1, .10), .118, .140, .155, .034), ((0, .29, 2.400), (0, -1, -.05), .070, .090, .085, .026), ((0, .42, 2.385), (0, -1, -.55), .045, .055, .050, .016), ((0, .53, 2.285), (0, -.6, -1), .026, .030, .028, .008), ((0, .575, 2.13), (0, -.1, -1), .001, .001, .001, 0)]
hd = T(loft([hood(*r) for r in HR], smooth=24), DK, 1.5, back=('ink', lambda p: p.index < 32 or len(p.vertices) > 4)); keep(hd, 1.5)
U.soft(hd, lambda c: {'head': 1 - sm(.10, .30, c.y), 'hoodtip': sm(.10, .30, c.y)})
rs = []
for i, q in enumerate(hood((0, -.402, 2.256), (0, -1, -.36), .172, .208, .222, .072)):        # its gold hem, broadest at the brow
    o_ = (q - V((0, -.40, 2.25))).normalized(); g = 1 + .7 * max(0, o_.z) ** 3; rs.append([q + o_ * .010 * g, q + V((0, -.020 * g, -.006)), q - o_ * .012 * g + V((0, .004, 0)), q + V((0, .024 * g, .004))])
T(loft(rs, smooth=20, closed=True), 'metal', .8)
for i, (a, L) in enumerate(((0, .20), (-.52, .135), (.52, .135), (-.98, .095), (.98, .095))):       # the circlet's points stand on the brow and lean back
    b = V((S(a) * .185, -.385 + .05 * abs(S(a)), 2.255 + C(a) * .222 + .035 * (a == 0))); d = V((S(a) * .55, .25, C(a))).normalized(); keep(leafs([b - d * .03, b + d * L * .45 + V((0, -.012, 0)), b + d * L + V((0, .02, 0))], [.026, .022, 0], (S(a) * .5, -1, .3), 'metal', .5, .8), 2)
for s in (-1, 1):       # two folds down the hood
    leaf([(s * .150, -.30, 2.42), (s * .205, -.17, 2.385), (s * .195, .0, 2.35), (s * .12, .12, 2.38)], [0, .013, .016, 0], .5, (s, 0, .6), 6, 'cloth', 0)

# ------------------------------------------------------------------ the skull in it (it stays when the rest is gone)
SM_ = frame((0, -.255, 2.262), (0, .02, 1), (0, -1, 0)); cr, hp = skull(U, SM_, .98, bone='skull', jaw='jaw', eyes='skull', long=1.30, gape=.10, eye=1.5)

# ------------------------------------------------------------------ the body: ribs, a stolen soul, a slave's collar of gold
U.use('base', 'body'); C0 = V((0, -.045, 1.875)); ribs(C0, .178, .130, .36, 5, .0185, back=.03, drop=.28, taper=.42)
spine_([(0, .06, 1.68), (0, .09, 1.82), (0, .09, 1.95), (0, .03, 2.06), (0, -.06, 2.14)], .036, 5, spike=1.2)
U.use('base', 'soul'); sc = V((0, -.135, 1.86)); T(loft([[sc + V((x * k, y, z * k)) for x, z in ((-.048, -.02), (-.030, .055), (0, .115), (.034, .050), (.048, -.02), (.026, -.075), (0, -.105), (-.028, -.075))] for y, k in ((.05, .8), (.0, 1.), (-.028, .3))], smooth=0), 'glow', 0)
leaf([sc + V((-.008, -.030, -.07)), sc + V((.006, -.036, 0)), sc + V((0, -.028, .085))], [0, .024, 0], .4, (0, -1, 0), 0, 'glow', 0)
U.use('base', 'body')
rs = []
for i in range(18):
    a = 2 * pi * i / 18; d = V((S(a), -C(a), 0)); p = V((d.x * .172, -.055 + d.y * .150, 2.055 - .03 * C(a))); rs.append([p + d * .012 + V((0, 0, .034)), p + d * .036, p + d * .010 - V((0, 0, .034)), p - d * .014])
T(loft(rs, smooth=20, closed=True), 'metal', 1.)
for i in range(9):
    a = (i - 4) * .56; d = V((S(a), -C(a), 0)); L = (.155, .125, .11, .10, .12)[abs(i - 4)]; b = V((d.x * .195, -.055 + d.y * .175, 2.052 - .03 * C(a))); leafs([b - d * .02, b + d * L * .5 - V((0, 0, .012)), b + d * L - V((0, 0, .055 + .03 * (i == 4)))], [.024, .022, 0], (S(a) * .3, -C(a) * .3, 1), 'metal', .6, .7)
U.use('base', 'nchn')
def links(p, d, n, r=.034, pal='metal'):
    p, d = V(p), V(d).normalized()
    for i in range(n): c = p + d * (r * 1.6 * i); X = d.orthogonal().normalized(); X = X if i % 2 else d.cross(X); leaf([c - d * r, c, c + d * r], [r * .34, r * .70, r * .34], .5, X, 0, pal, .6)
links((0, -.235, 2.0), (.05, -.12, -1), 4)

# ------------------------------------------------------------------ the robe: a torn back and shoulders (it fades), three layers of rags below
U.use('base', 'torso')
def rob(u, v):          # the hunched back and flanks, open over the ribs
    a = mix(-2.35, 2.35, u); z = mix(2.075, 1.60, v); w = [.150, .235, .250, .205, .165][min(4, int(v * 4 + .01))]; b = [.150, .235, .245, .180, .150][min(4, int(v * 4 + .01))]; e = abs(a) / 2.35
    return V((S(a) * w * 1.02, .0 + C(a) * b * (1 if C(a) > 0 else .60) + .010 - .035 * e ** 3, z + .025 * S(a * 6)))
sheet(rob, 12, 4, .014, DK, 'ink', 1.2, 30, ref=(0, 0, 1.85))
T(loft([kr((0, .02, z), rx, y, y, 0, 12) for z, rx, y in ((1.60, .14, .12), (1.68, .150, .13), (1.76, .12, .10))], smooth=30), 'ink', 0)
def mant(u, v):         # a pointed mantle over the shoulders
    n = 11; x = u * n * 2; w = 1 if round(x) % 2 else -1; a = u * 2 * pi; fr = max(0, C(a)); r = mix(.135, .335, S(v * pi / 2)); L = .20 + (.13 if w > 0 else -.02); L *= 1 - .35 * fr - .30 * max(0, -C(a))
    return V((S(a) * r * 1.12, .01 - C(a) * r * (.80 if C(a) > 0 else .84), 2.105 - L * v ** 1.5 + .012 * w * v))
sheet(mant, 22, 3, .012, 'cloth', 'ink', 1.2, 24, True, ref=(0, 0, 2.0))
WS = V((0, .02, 1.70)); yc = lambda z: .02 + .34 * clamp((1.70 - z) / 1.45) ** 1.25
def robe(n, ln, r0, r1, amp, seed, pal, inner, gapf=0., ink=1.4, pw=.8):
    """A ring of long tongues from the waist: ln(a) their length by the way they face (0 = front)."""
    rg = random.Random(seed); LL = [ln(2 * pi * (j + .5) / n) * (1 - .16 * rg.random()) for j in range(n)]; nu = 2 * n
    def fn(u, v):
        x = u * nu; i = int(round(x)) % nu; w = 1 if i % 2 else -1; L = LL[i // 2] if w > 0 else .60 * (LL[(i // 2 - 1) % n] + LL[i // 2]) / 2; a = 2 * pi * u; t = L * v; z = 1.70 - t
        r = mix(r0, r1, min(1, t / .75) ** pw) - .12 * max(0, t - .75); r *= 1 + amp * w * (.3 + .7 * v); q = V((S(a) * r, yc(z) - C(a) * r * .92, z)); return q
    o = sheet(fn, nu, 7, .012, pal, inner, ink, 25, True, ref=None); U.soft(o, rw); return o, fn, LL
def rw(c):
    a = math.atan2(c.x, -(c.y - yc(c.z))); b = abs(a); sd = 'L' if a > 0 else 'R'; s1, s2, s3 = sm(1.34, 1.02, c.z), sm(.92, .62, c.z), sm(.62, .34, c.z)
    side = sm(.15, 1.35, b) * (1 - sm(1.75, 2.75, b)); back = sm(1.75, 2.75, b); front = 1 - sm(.15, 1.35, b); out = {'skirt': 1 - s1}
    for nm, k in (('rF', front), ('r' + sd, side)): out[nm + '1'] = out.get(nm + '1', 0) + k * s1 * (1 - s2); out[nm + '2'] = out.get(nm + '2', 0) + k * s1 * s2
    out['t1'] = back * s1 * (1 - s2); out['t2'] = back * s1 * s2 * (1 - s3); out['t3'] = back * s1 * s2 * s3; return out
U.use('base', 'skirt')
bk = lambda a: (1 - C(a)) / 2         # 0 in front, 1 behind
keep(robe(9, lambda a: .92 + .76 * bk(a) ** 1.7, .120, .235, .12, 2, DK, 'ink', ink=1.3)[0], 1.3)
o2, f2, L2 = robe(8, lambda a: .62 + .55 * bk(a) ** 1.3, .150, .315, .14, 5, 'team', 'lining', ink=1.5); keep(o2, 1.4)
for j in range(0, 16, 2):
    a = 2 * pi * j / 16; d = V((S(a), -C(a), 0)); P = [f2(j / 16, v) + d * .008 for v in (.22, .60, .96)]; o = leaf(P, [0, .013, .020], .4, d, 0, 'lining', 0); o['freev'] = [clamp((P[0].z - v.co.z) / (P[0].z - P[2].z)) for v in o.data.vertices]; U.soft(o, rw); detail(o)
robe(9, lambda a: .27 + .13 * bk(a), .165, .270, .11, 8, 'cloth', 'ink', ink=1.)
rs = []
for i in range(16): a = 2 * pi * i / 16; d = V((S(a), -C(a), 0)); p = V((d.x * .172, .02 + d.y * .160, 1.70 - .035 * max(0, C(a)) ** 2)); rs.append([p + V((0, 0, .026)), p + d * .022, p - V((0, 0, .026)), p - d * .02])
T(loft(rs, smooth=20, closed=True), 'metal', .8)
leafs([(0, -.150, 1.735), (0, -.175, 1.665), (0, -.165, 1.53)], [.020, .052, 0], (0, -1, 0), 'metal', .4, .9)
def tabf(u, v): a = u * 2 - 1; L = .74 * (1 - .30 * abs(a)); t = v * L; return V((a * (.105 + .055 * v), yc(1.66 - t) - mix(.165, .345, min(1, t / .62) ** .8) + .035 * a * a, 1.655 - t))
tb = sheet(tabf, 6, 7, .014, 'team', 'lining', 1.4, 35, ref=(0, .6, 1.2)); U.soft(tb, rw)

# ------------------------------------------------------------------ the cloak: torn, long, from the shoulders; it lags behind
U.use('base', 'cape')
def ct(u): a = mix(-1.42, 1.42, u); return V((S(a) * .350, .060 + C(a) * .285, 1.990 - .10 * abs(S(a)) ** 2))
n0 = len(F.new); ragsheet(ct, lambda u: V((S(mix(-1.2, 1.2, u)) * .55, 1, 0)), 1.28, 6, 8, .30, .34, 1.2, .055, 14, lens=[.66, .90, .80, 1.0, .86, .70], ink=1.6, pleat=.026)
U.chain(F.new[n0:], 'cape', 'cape2')

# ------------------------------------------------------------------ arms: gaunt sleeves that open into torn wings, gold cuffs, and the hands
for s, sd in SD:
    a, e, w = A[s], E[s], W_[s]; d = (w - e).normalized(); up = (V((0, 0, 1)) - d * d.z).normalized(); X = d.cross(up) * s
    U.use('base', 'arm' + sd); limb(a - V((s * .10, 0, 0)), e, [(0, .10), (.25, .118), (.55, .088), (1., .070)], DK, 10, 1.2, .25, (0, 0, 1), 30)
    for j, (dx, dy, L, wd) in enumerate(((.02, .02, .27, .036), (.095, .045, .205, .031), (.165, .035, .145, .026))): b = a + V((s * dx, dy, .075 - .03 * j)); keep(leafs([b, b + V((s * L * .30, L * .12, L * .45)), b + V((s * L * .50, L * .42, L))], [wd, wd * .85, 0], (s * .4, -1, 0), 'metal' if j != 1 else 'bone', .6, .9), 1.5)
    U.use('base', 'fore' + sd); T(ball(.075, e, 1, 7, 5, 30), DK, .8); limb(e.lerp(w, .3), w, [(0, .030), (.5, .024), (.9, .034), (1., .03)], 'bone', 7, .8, .3, up, 25)
    def slv(u, v, a0=a, e=e, w=w, d=d, up=up, X=X):
        n = 7; x = u * 2 * n; i = int(round(x)) % (2 * n); k = 1 if i % 2 else -1; q = 2 * pi * u; c = C(q); r = mix(.078, .150, v); lo = max(0, -c) ** 1.6; dn = lo * mix(.02, .60, v ** 1.15) * (1 + .16 * k); p = e.lerp(w, mix(-.30, .80 + .05 * k - .12 * lo, v))
        return p + X * S(q) * r * (1 - .35 * lo) + up * c * r * .95 + V((0, .10 * lo * v, -dn))
    o = keep(sheet(slv, 14, 4, .012, 'team', 'ink', 1.5, 28, True, ref=e.lerp(w, .4)), 2.2); U.soft(o, lambda c, e=e, w=w, sd=sd: (lambda k: {'fore' + sd: 1 - k, 'slv' + sd: k})(sm(.10, .36, e.lerp(w, clamp((c.x - e.x) / (w.x - e.x))).z - c.z)))
    def und(u, v, a0=a, e=e, w=w):       # a dark rag under the arm, back to the flank
        p = a0.lerp(w, mix(.05, .78, u)); n = 4; k = 1 if round(u * 2 * n) % 2 else -1; L = (.34 + .16 * S(u * pi)) * (1.18 if k > 0 else .66); return p + V((0, .055 + .10 * v, -.05 - L * v)) + V((0, .018 * k * v, 0))
    o = sheet(und, 8, 3, .011, 'cloth', 'ink', 1.1, 20, ref=a.lerp(w, .5) + V((0, -.5, -.3))); U.soft(o, lambda c, a=a, e=e, sd=sd: (lambda k: {'arm' + sd: 1 - k, 'fore' + sd: k})(sm(abs(a.x) + .12, abs(e.x) + .08, abs(c.x))))
    cu = e.lerp(w, .86); limb(cu - d * .035, cu + d * .045, [(0, .045), (.12, .062), (.5, .070), (.88, .064), (1., .046)], 'metal', 9, .9, .25, up, 18)
    U.use('base', 'chn' + sd); links(H_['chn' + sd] + V((0, 0, -.03)), (s * .1, .1, -1), 3, .032)
    U.use('base', 'hand' + sd); FD = V((0, -.80, -.60)); keep(claws(frame(w + FD * .02, FD, (s * .15, -.55, .82)), s, 2.0, 4, .235, .0150, .42, 1.05, 'bone', 'metal'), 1.5)
    for i in range(3): p = w + FD * (.10) + V((s * (i - 1) * .036, -.02, .036)); detail(leaf([p, p + FD * .05 + V((0, 0, .008)), p + FD * .10], [.006, .009, 0], .5, (0, -.55, .82), 0, 'ink', 0))

# ------------------------------------------------------------------ worn: an arrow through the hood, rents
U.use('W_0', 'head')
p, dd = V((.13, -.05, 2.47)), V((.65, .35, .75)).normalized(); T(tube([p - dd * .06, p + dd * .28], [.0095] * 2, 5, 2), 'leather', .6)
for q in (0, 1): n_ = Matrix.Rotation(q * pi / 2, 3, dd) @ dd.orthogonal().normalized(); leaf([p + dd * .18, p + dd * .23, p + dd * .31], [.004, .032, .024], .12, n_, 0, 'fur', .5)
for P, wd in (([(-.17, -.30, 2.40), (-.215, -.20, 2.36), (-.20, -.10, 2.40), (-.23, -.02, 2.32)], .015),): leaf([V(p) for p in P], [0, wd, wd * .8, 0], .8, (-1, 0, .5), 0, 'ink', 0)

# ------------------------------------------------------------------ element: shadow coils out of the tail and off the talons; the kits stand along the hood, the shoulders and the hands
for lv, K in ((0, ((-.10, .55, .30, .036), (.12, .62, .26, .032))), (1, ((-.20, .75, .40, .046), (.0, .42, .48, .052), (.20, .80, .38, .044)))):
    U.use('E_Shadow_%d' % lv, 't2')
    for x, z, L, wd in K: b = V((x, yc(z) + .10, z + .12)); s = 1 if x > 0 else -1; hook([b, b + V((s * .05, L * .45, -.02)), b + V((s * .02, L * .85, .12)), b + V((s * .16, L * 1.05, .30))], wd, (1, 0, .3), 8)
for s, sd in SD:
    U.use('E_Shadow_2', 'hand' + sd)
    for i in range(4): b = W_[s] + V((s * (-.075 + .05 * i), -.27, -.22)); hook([b, b + V((s * (i - 1.5) * .05, -.16, -.03)), b + V((s * (i - 1.5) * .08, -.27, -.17)), b + V((s * (i - 1.5) * .08, -.26, -.36))], .030, (1, 0, 0), 7)
U.kit(crest={'at': (0, -.115, 2.340), 'k': (1.35, 1.75, 1.62), 'rot': (.10, 0, 0)}, shoulders=[{'at': A[s] + V((s * .06, .03, .075)), 's': s, 'k': 1.15, 'bone': 'arm' + sd} for s, sd in SD],
      weapon=[{'M': frame(W_[s] + V((0, .06, .05)), (0, -.80, -.60), (s * .15, -.55, .82)) @ Matrix.Translation((0, -.03, 0)) @ Matrix.Diagonal((1.6, 1.4, .36, 1)), 'bone': 'hand' + sd, 'blade': False} for s, sd in SD],
      sign={'at': (0, -.4, 1.36), 'k': (.62, 1, .66), 'bone': 'skirt', 'on': [tb]}, back={'at': (0, .24, 2.00), 'k': 1.05, 'bone': 'torso'}, feet=None)
def die(u):         # the old unravelling, but the skull rolls clear of the ribs and comes to rest in sight, its lights on the viewer
    U.old['act_die'](u); pb = u.ao.pose.bones['skull']; off = V((0, -.100, .125)); u.scn.frame_set(28); M0 = pb.matrix.copy(); q0 = M0.to_quaternion(); c0 = M0 @ off; c1 = V((.50, -.42, .125))
    q1 = Euler((.25, .95, .55)).to_quaternion(); q0 = q0 if q0.dot(q1) > 0 else -q0
    for f in range(29, 49):
        u.scn.frame_set(f); t = min(1, (f - 28) / 9); r = sm(0, 1, (f - 28) / 16); c = c0.lerp(c1, .62 * t + .38 * r); c.z = mix(c0.z, c1.z, t * t) + (.13 * S(pi * (f - 37) / 6) if 37 < f < 43 else 0)
        q = q0.slerp(q1, r); R3 = (Matrix.Rotation(2 * pi * (1 - r), 3, 'X') @ q.to_matrix()); M = R3.to_4x4(); M.translation = c - R3 @ off; pb.matrix = M; bpy.context.view_layer.update()
        for k in ('location', 'rotation_euler', 'scale'): pb.keyframe_insert(k, frame=f)
A_ = U.old; U.finish([('idle', A_['act_idle'], True), ('walk', A_['act_walk'], True), ('attack', A_['act_attack'], False), ('ability', A_['act_ability'], False), ('die', die, False)])
