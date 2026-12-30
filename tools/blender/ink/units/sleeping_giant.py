"""The Sleeping Giant, Ink Legend: a hill that turns out to be somebody. An old giant of flesh and blood, no people's soldier: he lay down so long ago that turf, toadstools and a little tree grew on him.
A small bald head far out in front of a mountain of shoulders and belly, short legs, arms down to his knees, bare feet; all he wears is a patched sheet as big as a ship's sail, thrown over the left shoulder and
pinned there with a cart's wheel, a hawser for a belt and a chapel's bell on it. The sheet is his side's colour (grey while he sleeps: godot/ink/ink.gd NEUTRAL). He is of no element: his E_ groups are only blades of grass.
His own moves: moves/sleeping_giant.py."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_orcs_ink import *
SDS = ((-1, '_R'), (1, '_L'))
SH, ELB, HND = {s: V((s * .90, .08, 2.46)) for s in (-1, 1)}, {s: V((s * 1.20, .12, 1.72)) for s in (-1, 1)}, {s: V((s * 1.27, -.10, 1.02)) for s in (-1, 1)}
HIP, KNEE, ANK = {s: V((s * .38, .02, 1.22)) for s in (-1, 1)}, {s: V((s * .48, -.06, .70)) for s in (-1, 1)}, {s: V((s * .50, .06, .20)) for s in (-1, 1)}
FY = {-1: -.26, 1: .26}
HC = V((0, -.66, 2.76)); HK = 1.95; HM = place(HC, HK, (.12, 0, 0)); h = lambda x, y, z: HM @ V((x, y, z))
WH = V((.50, -.545, 2.44))          # the wheel that pins the sheet
NEW = {'hips': (0, .02, 1.34), 'spine': (0, .02, 1.62), 'chest': (0, .06, 2.06), 'head': (0, -.30, 2.60), 'jaw': h(0, .02, -.045), 'cape': (.50, .52, 2.50), 'tabard': (0, -.60, 1.36), 'tabardB': (0, .52, 1.36),
       **{b + sd: q[s] for s, sd in SDS for b, q in (('arm', SH), ('fore', ELB), ('hand', HND), ('thigh', HIP), ('shin', KNEE), ('foot', ANK))}}
MORE = {'lids': ('head', h(0, -.10, .02)), 'beard': ('jaw', h(0, -.10, -.16)), 'cape2': ('cape', (.42, .80, 1.90)), 'cape3': ('cape2', (.36, .92, 1.30)), 'tree': ('chest', (-.62, .02, 2.72)), 'bell': ('hips', (-.74, -.56, 1.36)),
        **{'fing' + sd: ('hand' + sd, HND[s] + V((s * .02, -.05, -.28))) for s, sd in SDS}, **{'thumb' + sd: ('hand' + sd, HND[s] + V((-s * .10, -.14, -.06))) for s, sd in SDS}}
DROP = ('hair', 'cleaver')
def bones(B): return {**{k: (p, tuple(NEW.get(k, q))) for k, (p, q) in B.items() if k not in DROP}, **{k: (p, tuple(q)) for k, (p, q) in MORE.items()}}
U = InkUnit('sleeping_giant', bones, old='grunt', tier=0); U.element = 'Light'
U.palette(skin=('#bd937a', '#7d5a50', '#36242e'), skinD=('#946f60', '#5f4542', '#2a1d26'), flesh=('#cf9a80', '#935a50', '#432630'), hair=('#a58d5e', '#6d5a42', '#32272a'), leaf=('#8aa04c', '#556f38', '#26382a'), dirt=('#80654e', '#513d36', '#291f24'), cloth=('#8d8474', '#5e5650', '#2c272c'),
          hide=('#b58d5c', '#7a5839', '#35241f'), wood=('#a1764a', '#694730', '#2e1f1e'), own=('#e6d9b8', '#a89879', '#54484a'), ownD=('#6f6257', '#483d3a', '#231c20'))
A = lambda o: on(HM, o)
rg = random.Random(7)

# ------------------------------------------------------------------ the body: one great pear, bare on his right
def tor(z, y, rx, yf, yb, p=2.2): return kr((0, y, z), rx, yf, yb, 0, 24, 0, p)
SEC = [(1.16, .02, .68, .60, .50), (1.30, .02, .78, .74, .56), (1.50, .01, .865, .87, .62), (1.72, .0, .89, .90, .67), (1.94, .01, .89, .83, .72), (2.16, .03, .91, .71, .76), (2.36, .06, .92, .60, .76), (2.54, .08, .80, .50, .68), (2.68, .07, .56, .42, .52), (2.76, .03, .34, .34, .36)]
def sec(z):
    z = clamp(z, SEC[0][0], SEC[-1][0]); i = max(k for k in range(len(SEC) - 1) if SEC[k][0] <= z); a, b = SEC[i], SEC[i + 1]; t = (z - a[0]) / (b[0] - a[0]); return [mix(p, q, t) for p, q in zip(a[1:], b[1:])]
def onb(a, z, off=0., p=2.2):          # a point of the body's skin: a = 0 in front, + to his left
    y, rx, yf, yb = sec(z); s_, c_ = S(a), C(a); k = (abs(s_) ** p + abs(c_) ** p) ** (-1 / p); return V((s_ * k * (rx + off), y - c_ * k * ((yf if c_ > 0 else yb) + off), z))
U.use('base', 'chest'); torso = keep(T(loft([tor(*q) for q in SEC], smooth=60), 'skin', 1.5), 1.6)
def tw(c):
    a, b = sm(1.34, 1.66, c.z), sm(1.74, 2.16, c.z); return {'hips': 1 - a, 'spine': a * (1 - b), 'chest': b}
U.soft(torso, tw); skf = ray([torso], lift=.004); F.bone = 'chest'
for P, w in (([(-.06, 0, 2.18), (-.32, 0, 2.06), (-.60, 0, 2.10), (-.78, 0, 2.24)], .026), ([(-.42, 0, 2.62), (-.30, 0, 2.54), (-.12, 0, 2.52)], .020), ([(-.66, 0, 1.98), (-.70, 0, 1.90), (-.66, 0, 1.80)], .016)): U.soft(line(skf, P, [0, w, w, 0][:len(P)], 9), tw)          # his breast, a collar bone, a fold of fat
for i in range(9): x = -.16 - .055 * (i % 5); z = 2.42 - .07 * (i // 3) - .02 * (i % 2); U.soft(line(skf, [(x, 0, z), (x - .015, 0, z - .05), (x + .01, 0, z - .11)], [0, .011, 0], 0, 'hair', 0), tw)
# the sheet: from the wheel on his left shoulder down across him to the right hip, and round the back
def zt(a): x = S(a); return clamp(mix(1.80, 2.86, sm(-1.05, .62, x)), 1.6, 2.72)          # its upper edge
def sheet_(u, v):
    a = u * 2 * pi; z = mix(zt(a), 1.30, v); q = onb(a, z); d = V((q.x - .5, 0, q.z - 2.5)); ph = math.atan2(d.x, -d.z); f = abs(S(ph * 5.5)) * 2 - 1; o = .045 + .042 * f * sm(.10, .5, d.length) * (1 - .5 * v) + .03 * (v < .01); return onb(a, z, o)
shirt = keep(sheet(sheet_, 40, 9, .02, 'field', 'lining', 1.6, 48, closed=True, ref=(0, .05, 1.9)), 1.6); U.soft(shirt, tw)
front, back, side = ray([shirt, torso], lift=.006), ray([shirt, torso], (0, -1, 0), .006), {s: ray([shirt, torso], (-s, 0, 0), .006) for s in (-1, 1)}
def patch(f, c, w, hh, pal, turn, nrm, sd, n=4):
    """A square of other cloth sewn on with stitches a hand long. c: its middle (x or y, z) seen along f."""
    r = random.Random(sd); X = V((1, 0, 0)) if abs(nrm[1]) > .5 else V((0, 1, 0)); X2 = X * C(turn) + UP * S(turn); Z2 = UP * C(turn) - X * S(turn); k = [[r.uniform(-.05, .05) for _ in range(4)] for _ in range(2)]; c = V(c); N = V(nrm)
    def fn(u, v): a, b = u * 2 - 1, v * 2 - 1; return f(c + X2 * w * (a + k[0][0] * b) + Z2 * hh * (b + k[1][0] * a * a)) + N * .022
    U.soft(sheet(fn, n, n, .016, pal, pal, .8, 60, ref=c - N), tw)
    for i in range(10):
        q = i / 10 * 4; e = int(q); t = (q - e) * 2 - 1 + .25; a, b = ((t, -1), (1, t), (-t, 1), (-1, -t))[e]; p = c + X2 * w * a + Z2 * hh * b; d = X2 * (a if abs(a) == 1 else 0) * .5 + Z2 * (b if abs(b) == 1 else 0) * .5
        U.soft(detail(leaf([f(p - d * .11) + N * .030, f(p + d * .09) + N * .022], [.013, .011], .5, N, 0, 'own', 0)), tw)
for i, (ph, L) in enumerate(((-1.02, .95), (-.72, 1.05), (-.38, .80), (.02, .62))): d = V((S(ph), 0, -C(ph))); U.soft(line(front, [WH + d * .30, WH + d * (.30 + L * .5) + V((0, 0, -.03)), WH + d * (.30 + L)], [.008, .026, 0], 8, 'ink', 0), tw)          # the folds run to the wheel
patch(front, (.20, 0, 1.74), .22, .20, 'cloth', .20, (0, -1, 0), 3); patch(side[1], (0, .16, 1.70), .22, .20, 'hide', -.2, (1, 0, 0), 4); patch(back, (-.24, 0, 1.72), .24, .22, 'cloth', .22, (0, 1, 0), 5)

# ------------------------------------------------------------------ the skirt of it, torn at the hem
jag = [rg.uniform(0, 1) for _ in range(33)]
def skirt(u, v):
    a = u * 2 * pi; i = int(round(u * 32)) % 32; L = .60 + .10 * jag[i] - .05 * (i % 2); t = v; f = abs(S(a * 4 + .4)) * 2 - 1; r = mix(.80, 1.02, t ** .8) + .045 * f * (t + .1); c = 1.34 - L * t
    return V((S(a) * r * 1.03, .02 - C(a) * r * (1.02 if C(a) > 0 else .76), c))
sk_ = keep(sheet(skirt, 32, 5, .02, 'team', 'lining', 1.7, 50, closed=True, ref=(0, 0, 1.1)), 1.6)
def skw(c):
    t = sm(1.32, .86, c.z); l = sm(-.22, .22, c.x); fr = sm(.25, -.35, c.y); m = t * (1 - .55 * min(1, abs(c.x) / .55)); k = t - m; return {'hips': 1 - t, 'tabard': m * fr, 'tabardB': m * (1 - fr), 'thigh_L': k * l, 'thigh_R': k * (1 - l)}
U.soft(sk_, skw)

# ------------------------------------------------------------------ the rope and the wheel
U.use('base', 'hips')
def rope(z0, tilt, r, ph):
    pts = [V((S(a) * .835, .02 - C(a) * (.805 if C(a) > 0 else .620), z0 + tilt * S(a))) for a in [2 * pi * i / 28 for i in range(28)]]; rs = []
    for i, p in enumerate(pts):
        d = (pts[(i + 1) % 28] - pts[i - 1]).normalized(); o_ = V((p.x, p.y, 0)).normalized(); q = r * (1 + .16 * (i % 2)); rs.append(ring(p + o_ * .02, q, q, 7, 2, o_, d.cross(o_)))
    return T(loft(rs, closed=True, smooth=35), 'hide', 1.1)
keep(rope(1.34, .03, .062, 0)); rope(1.445, -.035, .056, 0)
def wheel(M, k=1.): on(M @ Matrix.Diagonal((k, k, k, 1)), [keep(T(loft([ring((C(a) * .235, 0, S(a) * .235), .036, .040, 6, 4, (C(a), 0, S(a)), (0, 1, 0)) for a in [2 * pi * i / 16 for i in range(16)]], closed=True, smooth=30), 'wood', 1.1)),
    T(loft([ring((0, y, 0), r, r, 10, 2, XX, UP) for y, r in ((.03, .055), (-.05, .070), (-.075, .045))], smooth=25), 'iron', .8), *[leaf([(C(a) * .04, 0, S(a) * .04), (C(a) * .22, 0, S(a) * .22)], [.018, .024], .9, (0, -1, 0), 0, 'wood', .7) for a in [2 * pi * i / 6 for i in range(6)]]])
kn_ = V((.16, -.88, 1.38)); T(ball(.125, kn_, (1.1, .8, .95), 9, 6, 40), 'hide', 1.); T(ball(.085, kn_ + V((-.14, .02, .03)), (1, .8, .9), 8, 5, 40), 'hide', .9)          # the hawser's knot, as big as a man's head, and its ends
for dx, L in ((.02, .46), (.12, .34)): U.soft(T(tube([kn_, kn_ + V((dx * .8, -.05, -L * .5)), kn_ + V((dx, -.03, -L))], [.052, .054, .060], 7, 5), 'hide', .9), lambda c: {'hips': 1 - .8 * sm(1.3, .95, c.z), 'tabard': .8 * sm(1.3, .95, c.z)})
U.use('base', 'chest'); wheel(frame(WH + V((0, -.03, 0)), (.10, .30, 1), (.28, -1, .30)) @ Matrix.Rotation(.2, 4, 'Y'), 1.15)
U.use('base', 'bell'); b0 = onb(-.86, 1.34, .16); T(tube([b0 + V((.02, .02, .08)), b0, b0 - V((0, 0, .16))], [.03, .032, .028], 6, 4), 'hide', .7)         # a chapel's bell hangs from it
keep(T(loft([ring(b0 + V((-.01, -.01, z)), r, r, 12) for z, r in ((-.14, .04), (-.16, .085), (-.24, .115), (-.34, .135), (-.40, .185), (-.43, .185), (-.42, .14))], smooth=40), 'brass', 1.)); T(ball(.045, b0 + V((-.01, -.01, -.45)), (1, 1, 1), 7, 5, 0), 'iron', .6)

# ------------------------------------------------------------------ legs and feet
for s, sd in SDS:
    hp, kn, an = HIP[s], KNEE[s], ANK[s]; D = V((S(FY[s]), -C(FY[s]), 0)); X = V((C(FY[s]), S(FY[s]), 0))
    U.use('base', 'thigh' + sd); o = keep(T(loft([kr(c, rx, yf, yb, kl, 14, FY[s]) for c, rx, yf, yb, kl in ((hp + V((0, 0, .10)), .33, .33, .36, 0), (hp.lerp(kn, .4), .335, .33, .34, .0), (kn + V((0, 0, .12)), .285, .29, .28, .01), (kn, .265, .285, .26, .02), (kn.lerp(an, .30), .245, .23, .285, .0), (kn.lerp(an, .62), .205, .19, .235, .0), (an + V((0, 0, .06)), .165, .16, .175, 0), (an - V((0, 0, .05)), .17, .17, .17, 0))], smooth=60), 'skin', 1.4))
    U.soft(o, lambda c, sd=sd, kn=kn, an=an: (lambda a, b: {'thigh' + sd: a, 'shin' + sd: (1 - a) * b, 'foot' + sd: (1 - a) * (1 - b)})(sm(kn.z - .10, kn.z + .12, c.z), sm(an.z - .02, an.z + .12, c.z)))
    kf = ray([o], -D, .004); U.use('base', 'shin' + sd)
    for q in (-1, 1): line(kf, [kn + X * q * .15 + V((0, 0, .07)), kn + X * q * .10 - V((0, 0, .06)), kn + X * q * .02 - V((0, 0, .09))], [0, .016, 0], 5, nrm=D)
    U.use('base', 'foot' + sd); b = V((an.x, an.y, 0)); rs = []
    for d, w, hh in ((-.21, .09, .10), (-.19, .15, .20), (-.06, .175, .33), (.08, .19, .32), (.24, .225, .235), (.38, .245, .165), (.46, .235, .12)):
        c = b + D * d; rs.append([c + X * w * x + V((0, 0, hh * z)) for x, z in ((-.80, 0), (-1, .22), (-.88, .62), (-.45, .95), (.0, 1.), (.45, .95), (.88, .62), (1, .22), (.80, 0))])
    keep(T(loft(rs, smooth=48), 'skin', 1.4, back=('flesh', lambda p: p.normal.z < -.8)))
    for i in range(5):          # five toes, the great one inside
        t = i / 4; r = (.098, .068, .064, .058, .054)[i]; x = -s * (.168 - (.0, .165, .275, .37, .45)[i]); p = b + X * x + D * (.455 - .11 * t * t) + V((0, 0, r * .95)); e = D + X * (x * .5)
        keep(T(tube([p - D * .10, p + e * .06 + V((0, 0, .012)), p + e * (.16 - .05 * t) - V((0, 0, .008))], [r * .9, r, r * .72], 8, 5, smooth=60), 'flesh' if i == 0 else 'skin', .9)); detail(leaf([p + e * (.10 - .04 * t) + V((0, 0, r * .85)), p + e * (.185 - .055 * t) + V((0, 0, r * .28))], [r * .55, r * .45], .3, D + V((0, 0, .8)), 0, 'own', .4))
    detail(T(tube([kn.lerp(an, .72) + X * q * .20 * C(a) + D * .19 * S(a) + V((0, 0, .03 * S(a * 2))) for q, a in ((1, 2 * pi * i / 8) for i in range(9))], [.022] * 9, 5, 10), 'hide', .5)) if s < 0 else None         # a mooring line left on one leg

# ------------------------------------------------------------------ arms: one bare, one under the sheet; hands like doors
for s, sd in SDS:
    sh, el, hn = SH[s], ELB[s], HND[s]; ou = V((s * .8, -.5, 0)).normalized(); La = (el - sh).length; za = (el - sh).normalized(); zf = (hn - el).normalized()
    U.use('base', 'arm' + sd); FA = frame(sh, za, ou); FF = frame(el, zf, ou); r3 = lambda M, z, r, r2=None: [M @ q for q in kr((0, 0, z), r, r2 or r, r2 or r, 0, 14)]
    mid = frame(el, (za + zf).normalized(), ou)
    HK_ = 1.18
    o = keep(T(loft([r3(FA, -.30, .16), r3(FA, -.20, .31, .34), r3(FA, -.02, .37, .41), r3(FA, .16, .35, .38), r3(FA, La * .50, .285, .30), r3(FA, La * .76, .25), r3(mid, 0, .24), r3(FF, .15, .275), r3(FF, .31, .270), r3(FF, .50, .205), r3(FF, .66, .165), r3(FF, .76, .16)] if s < 0 else
        [r3(FA, La * .45, .24), r3(FA, La * .78, .24), r3(mid, 0, .24), r3(FF, .15, .275), r3(FF, .31, .270), r3(FF, .50, .205), r3(FF, .66, .165), r3(FF, .76, .16)], smooth=60), 'skin', 1.5), 1.6)
    def aw(c, el=el, hn=hn, sd=sd): a = sm(el.z + .13, el.z - .11, c.z); b = sm(hn.z + .10, hn.z - .02, c.z); return {'arm' + sd: 1 - a, 'fore' + sd: a * (1 - b), 'hand' + sd: a * b}
    U.soft(o, aw); af = ray([o], -ou, .004); U.use('base', 'fore' + sd)
    for q, t in ((-.05, .22), (.04, .30), (-.02, .42)): p = el.lerp(hn, t) + V((0, q, 0)); line(af, [p + V((0, 0, .04)), p + V((0, .01, -.02)), p + V((0, -.01, -.07))], [0, .013, 0], 4, nrm=ou, pal='hair')
    # the sheet lies over his left shoulder and arm down to the elbow
    U.use('base', 'arm' + sd); jg = [rg.uniform(0, 1) for _ in range(17)]
    if s > 0:
        keep(T(loft([r3(FA, z, r, r2) for z, r, r2 in ((-.30, .10, .10), (-.26, .24, .25), (-.12, .36, .40), (.06, .385, .42), (.26, .35, .37), (.38, .33, .34))], smooth=60), 'field', 1.6), 1.6)
        def slv(u, v, FA=FA, jg=jg): a = 2 * pi * u; i = int(round(u * 16)) % 16; f = abs(S(a * 2.5)) * 2 - 1; t = v * (.44 + .13 * jg[i] - .05 * (i % 2)); r = .325 + .13 * v + .03 * f * v; return FA @ V((S(a) * r, -C(a) * r, .30 + t))
        keep(sheet(slv, 16, 4, .018, 'team', 'lining', 1.5, 50, closed=True, ref=FA @ V((0, 0, .5))), 1.6)
    else:          # and a length of hawser is wound round the right wrist
        for k in range(3): z = .40 + .085 * k; r = .245 - .022 * k; rs = [ring(FF @ V((C(a) * r, S(a) * r, z + .035 * S(a + k))), .040, .040, 6, 2, (FF.to_3x3() @ V((C(a), S(a), 0))), zf) for a in [2 * pi * q / 14 for q in range(14)]]; F.bone = 'fore' + sd; T(loft(rs, closed=True, smooth=40), 'hide', .8)
    nh = {g: len(F.groups[g]) for g in F.groups}['base']
    # the hand hangs with its back outward; four fingers on one bone, the thumb on its own
    U.use('base', 'hand' + sd); W_ = V((-s, 0, 0)); fw = V((0, -1, 0)); dn = V((0, -.10, -1)).normalized()
    c = hn; rs = []
    for z, w, t, y in ((.10, .125, .115, .0), (.0, .155, .115, -.01), (-.10, .205, .125, -.03), (-.22, .225, .115, -.05), (-.30, .205, .095, -.06)): rs.append([V((c.x + S(a) * t, c.y + y - C(a) * w, c.z + z)) for a in [2 * pi * i / 12 for i in range(12)]])
    keep(T(loft(rs, smooth=60), 'skin', 1.3))
    for i in range(3): leaf([c + V((s * .10, -.05 + (i - 1) * .10, -.16)), c + V((s * .108, -.055 + (i - 1) * .11, -.25))], [0, .013], .5, (s, 0, 0), 0, 'ink', 0)
    U.use('base', 'fing' + sd)
    for i in range(4):
        y = -.225 + .112 * i; L = (.27, .31, .29, .23)[i]; r = (.060, .063, .060, .053)[i]; p = c + V((s * .005, y, -.27)); sp = V((0, (i - 1.5) * .05, 0))
        keep(T(tube([p + V((0, 0, .05)), p + V((s * .012, 0, -L * .40)) + sp * .5, p + V((-s * .015, -.005, -L * .75)) + sp, p + V((-s * .055, -.008, -L)) + sp], [r * 1.02, r, r * .92, r * .60], 8, 6, smooth=60), 'skin', .9), 1.6)
        detail(leaf([p + V((s * r * .95, 0, -L * .33)), p + V((s * r * 1.02, 0, -L * .40))], [r * .5, r * .3], .3, (s, 0, 0), 0, 'flesh', 0)); detail(leaf([p + V((-s * .055 + s * r * .55, -.008, -L + .075)) + sp, p + V((-s * .06 + s * r * .30, -.008, -L - .012)) + sp], [r * .45, r * .36], .3, (s, 0, -.3), 0, 'own', .4))
    U.use('base', 'thumb' + sd); p = c + V((-s * .06, -.14, -.05)); keep(T(tube([p, p + V((-s * .035, -.11, -.09)), p + V((-s * .055, -.15, -.21)), p + V((-s * .060, -.145, -.29))], [.080, .078, .070, .042], 8, 6, smooth=60), 'skin', .9), 1.6)
    for o in F.groups['base'][nh:]: warp(o, lambda v: hn + (v - hn) * HK_)

# ------------------------------------------------------------------ the head: all nose, brow and beard
U.use('base', 'chest'); T(loft([kr((0, .0, 2.50), .46, .42, .40, 0, 14), kr((0, -.16, 2.66), .36, .34, .36, 0, 14), kr((0, -.36, 2.72), .28, .26, .30, 0, 14), kr((0, -.50, 2.74), .22, .20, .24, 0, 14)], smooth=55), 'skinD', 1.1)
U.use('base', 'head')
head = A(keep(T(loft([kr((0, .02, -.115), .095, .080, .09, 0, 18), kr((0, .0, -.070), .130, .122, .115, 0, 18), kr((0, -.004, -.020), .132, .126, .130, 0, 18), kr((0, 0, .035), .122, .112, .134, 0, 18), kr((0, .012, .085), .100, .086, .120, 0, 18), kr((0, .030, .122), .06, .05, .08, 0, 18), kr((0, .035, .134), .015, .012, .02, 0, 18)], smooth=60), 'skin', 1.3)))
for s, sd in SDS:
    U.use('base', 'head')
    A(leaf([(s * .018, -.128, .000), (s * .058, -.130, .004), (s * .110, -.098, .012)], [.016, .034, .008], .30, (s * .3, -1, 0), 0, 'ink', 0))         # sockets
    A(leaf([(s * .028, -.1385, -.002), (s * .058, -.142, .000), (s * .090, -.120, .004)], [.005, .0165, .003], .4, (s * .3, -1, 0), 0, 'own', 0)); A(T(ball(.0110, (s * .052, -.148, -.001), (1, .6, 1), 7, 5, 0), 'ink', 0))       # small dark eyes
    A(leaf([(s * .030, -.140, -.024), (s * .062, -.142, -.036), (s * .102, -.112, -.024)], [.003, .015, .003], .8, (s * .3, -1, .1), 0, 'flesh', .5, 40))         # bags under them
    A(leaf([(s * .046, -.124, -.056), (s * .098, -.108, -.048), (s * .130, -.040, -.012)], [.024, .036, .006], .6, (s * .6, -1, .15), 0, 'skin', .7, 50))        # cheeks
    A(leaf([(-s * .004, -.150, .026), (s * .052, -.166, .040), (s * .110, -.128, .054), (s * .142, -.050, .050)], [.026, .036, .030, 0], .9, (s * .3, -1, .35), 6, 'skin', 1., 40))          # the shelf of his brow
    for q, (x0, z0, x1, z1, w) in enumerate(((.018, .046, .104, .088, .022), (.070, .058, .158, .092, .020), (.104, .056, .178, .062, .015))): A(leaf([(s * x0, -.160 + .1 * x0, z0), (s * (x0 * .4 + x1 * .6), -.196 + .3 * x1, z1 * .95), (s * x1, -.165 + .45 * x1, z1 - .016 * q)], [w * .8, w, 0], .55, (s * .3, -1, .3), 5, 'hair', .8, 45))        # with thatch on it
    e = [V((s * x, y, z)) for x, y, z in ((.112, .020, -.050), (.165, .045, -.005), (.200, .062, .035), (.215, .062, .080))]          # ears, one with a bite out
    A(leaf(e if s < 0 else e[:3], [.038, .058, .040, .006] if s < 0 else [.038, .056, .030], .32, (s * .35, -1, .1), 6, 'skin', 1., 50)); A(leaf([e[0] + V((s * .012, -.018, .012)), e[1] + V((s * .004, -.020, .004)), e[2] + V((-s * .004, -.016, -.006))], [.008, .026, 0], .3, (s * .35, -1, .1), 0, 'flesh', 0))
    U.use('base', 'lids'); A(leaf([(s * .016, -.146, .003), (s * .058, -.156, .003), (s * .108, -.120, .010)], [.014, .034, .010], .42, (s * .3, -1, 0), 0, 'skin', .7, 50)); A(leaf([(s * .022, -.152, -.018), (s * .058, -.166, -.026), (s * .100, -.130, -.016)], [.002, .008, .002], .7, (s * .3, -1, 0), 0, 'ink', 0))        # shut
U.use('base', 'head'); A(keep(T(loft([[V(q) for q in ((-w, y + .02, z), (-w * .8, y - d * .7, z + .008), (0, y - d, z + .012), (w * .8, y - d * .7, z + .008), (w, y + .02, z), (0, .0, z))] for w, d, y, z in ((.022, .030, -.125, .036), (.028, .052, -.125, .006), (.044, .086, -.125, -.026), (.058, .104, -.122, -.054), (.050, .088, -.120, -.078), (.022, .046, -.115, -.088))], smooth=55), 'flesh', 1.1), 2))         # the nose
for s in (-1, 1): detail(A(leaf([(s * .020, -.190, -.082), (s * .038, -.160, -.080)], [.011, .006], .5, (0, -.6, -1), 0, 'ink', 0)))
A(leaf([(.018, -.222, -.040), (.030, -.224, -.034)], [.012, .010], 1., (0, -1, .2), 0, 'flesh', .4))          # a wart
A(T(loft([kr((0, -.02, -.085), .112, .118, .05, 0, 12), kr((0, -.02, -.128), .104, .112, .05, 0, 12)]), 'ink', 0))         # the mouth's dark
U.use('base', 'jaw'); A(keep(T(loft([kr((0, -.03, -.106), .128, .134, .08, 0, 16, 0, 2.4), kr((0, -.035, -.130), .138, .146, .09, 0, 16, 0, 2.4), kr((0, -.030, -.175), .122, .132, .09, 0, 16, 0, 2.4), kr((0, -.02, -.215), .075, .085, .06, 0, 16, 0, 2.4)], smooth=45), 'skin', 1.2, back=('flesh', lambda p: p.normal.z > .8)), 1.6))         # a jaw like a drawer
for x, w, L in ((-.072, .017, .034), (-.030, .015, .024), (.048, .018, .038), (.084, .013, .022)): A(leaf([(x, -.150 + abs(x) * .35, -.112), (x, -.152 + abs(x) * .35, -.112 + L)], [w, w * .8], .7, (x * 3, -1, 0), 0, 'own', .5))         # four teeth left

# ------------------------------------------------------------------ hair and beard: brushwood round a bald head, gone green at the ends
def bw(c):
    z = (IH @ c).z; a = sm(-.18, -.30, z); return {'jaw': 1 - a, 'beard': a}
IH = HM.inverted(); rb = random.Random(4)
for i in range(13):          # the beard: along the jaw from ear to ear, short and wide, all ways at once
    a = (i / 12 * 2 - 1) * 1.75; d = V((S(a), -C(a), 0)); L = .150 + .085 * C(a * .9) + rb.uniform(-.02, .03); b = V((d.x * .118, -.030 + d.y * .125, -.170 - .015 * C(a))); t = V((d.x * .55 + rb.uniform(-.25, .25), d.y * .45, -1)).normalized()
    U.use('base', 'beard'); o = A(keep(leaf([b, b + d * .035 + t * L * .45, b + d * .045 + t * L], [.034, .046, 0], .55, d + V((0, 0, .2)), 5, 'hair', 1., 45), 1.5)); U.soft(o, bw)
    if i % 3 == 1: U.soft(A(leaf([b + d * .042 + t * L * .40, b + d * .056 + t * L * .8, b + d * .050 + t * L * 1.15], [.016, .024, 0], .5, d + V((0, 0, .2)), 0, 'leaf', .6)), bw)
U.use('base', 'head')
for i in range(15):          # the hair: a ring of it, from temple to temple
    a = 1.15 + i / 14 * (2 * pi - 2.3); d = V((S(a), -C(a), 0)); b = V((d.x * .118, .012 + d.y * .122, .020 + .020 * C(a) + rb.uniform(-.01, .01))); L = rb.uniform(.11, .16); t = (d * 1.1 + V((rb.uniform(-.3, .3), .15, rb.uniform(-.9, -.35)))).normalized()
    A(keep(leaf([b, b + t * L * .5 + V((0, 0, .012)), b + t * L], [.030, .038, 0], .5, d.cross(t).cross(t) if abs(d.dot(t)) < .98 else UP, 5, 'hair', .9, 45), 1.4))
hf = ray([head], (0, 0, -1), .004); jh = [rb.uniform(.8, 1.15) for _ in range(12)]
def pate(u, v): a = u * 2 * pi; r = v * .088 * jh[int(round(u * 12)) % 12]; return hf(HM @ V((S(a) * r, .035 - C(a) * r * 1.05, .3))) + V((0, 0, .045 * (1 - v ** 3)))
keep(sheet(pate, 12, 3, .02, 'leaf', 'dirt', 1., 45, closed=True, ref=HC), 1.4)
for i in range(11): a = i * 2.4; r = .010 + .0085 * i; p = hf(HM @ V((S(a) * r, .035 - C(a) * r, .3))) + V((0, 0, .02)); L = (.10, .15, .12)[i % 3]; leaf([p, p + V((S(a) * .05, .02 - C(a) * .04, L * .6)), p + V((S(a) * .12, .07 - C(a) * .08, L))], [.026, .024, 0], .4, (C(a), S(a), 0), 0, 'leaf', .6)          # grass where hair was
def daisy(p, n, k=1., pal='own'):
    n = V(n).normalized(); X = n.orthogonal().normalized(); Y = n.cross(X); p = V(p)
    return [leaf([p + n * .008, p + (X * C(a) + Y * S(a)) * .034 * k + n * .016 * k, p + (X * C(a) + Y * S(a)) * .058 * k + n * .004], [.010 * k, .019 * k, 0], .3, n, 0, pal, .35) for a in [2 * pi * i / 6 for i in range(6)]] + [T(ball(.016 * k, p + n * .014 * k, (1, 1, 1), 6, 4, 0), 'brass', .3)]

# ------------------------------------------------------------------ the sheet's long end, down his back to the heels
CPW = [(.50, .10, 2.70), (.52, .56, 2.56), (.46, .84, 2.05), (.36, .98, 1.40), (.30, 1.08, .74), (.26, 1.14, .34)]
U.use('base', 'cape'); jc = [rg.uniform(0, 1) for _ in range(19)]; PC = spline([V(q) for q in CPW], 41)
def cpf(u, v):
    a = u * 2 - 1; i = int(round(u * 18)); t = v * (1 - (.10 * jc[i] + .05 * (i % 2)) * sm(.6, 1, v)) * 40; k = min(39, int(t)); c = PC[k].lerp(PC[k + 1], t - k); d = (PC[min(40, k + 1)] - PC[max(0, k - 1)]).normalized(); out = V((0, -d.z, d.y)).normalized() if d.length else V((0, 1, 0))
    f = abs(S(a * 5.2 + .3 * v)) * 2 - 1; w = mix(.30, .64, sm(0, .8, v)); return c + V((a * w, 0, 0)) + out * (.075 * f * (.3 + v) - .20 * a * a * (1 - .4 * v)) + V((0, 0, -.10 * a * a * (1 - v)))
cpo = keep(sheet(cpf, 18, 10, .02, 'team', 'lining', 1.7, 50, ref=(.4, 0, 1.4)), 1.6)
def cpw(c):
    t = sm(.35, .62, c.y); a, b = sm(2.25, 1.80, c.z), sm(1.55, 1.05, c.z); return {'chest': 1 - t, 'cape': t * (1 - a), 'cape2': t * a * (1 - b), 'cape3': t * a * b}
U.soft(cpo, cpw); cpr = ray([cpo], (0, -1, 0), .012)
for x0, z0, x1, z1, w in ((.36, 2.42, .10, 1.10, .030), (.52, 2.46, .42, .80, .034), (.66, 2.40, .78, 1.30, .028), (.16, 1.55, -.10, .62, .024), (.62, 1.20, .60, .52, .024)): U.soft(line(cpr, [(x0, 0, z0), (mix(x0, x1, .35), 0, mix(z0, z1, .5)), (x1, 0, z1)], [.004, w, 0], 10, 'ink', 0, (0, 1, 0)), cpw)          # folds
def cpatch(x, z, w, hh, pal, turn, sd):          # it has been mended with whatever was at hand
    q = random.Random(sd); k = [q.uniform(-.12, .12) for _ in range(4)]; X = V((C(turn), 0, S(turn))); Z = V((-S(turn), 0, C(turn)))
    fn = lambda u, v: cpr(V((x, 0, z)) + X * w * (u * 2 - 1) * (1 + k[0] * v) + Z * hh * (v * 2 - 1) * (1 + k[1] * u)) + V((0, .040, 0)); U.soft(sheet(fn, 5, 5, .016, pal, pal, .8, 60, ref=(x, 0, z)), cpw)
    for i in range(12):
        t = (i % 3 + .5) / 3; a, b = ((t, 0), (1, t), (1 - t, 1), (0, 1 - t))[i // 3]; p = V((x, 0, z)) + X * w * (a * 2 - 1) + Z * hh * (b * 2 - 1); d = (Z if i // 3 % 2 == 0 else X) * .085; U.soft(detail(leaf([cpr(p - d) + V((0, .060, 0)), cpr(p + d) + V((0, .060, 0))], [.014, .012], .5, (0, 1, 0), 0, 'own', 0)), cpw)
cpatch(.60, 1.86, .19, .20, 'cloth', .18, 11); cpatch(.14, .98, .20, .17, 'hide', -.22, 12); cpatch(.62, .74, .15, .15, 'cloth', -.10, 13)

# ------------------------------------------------------------------ what grew on him: turf over both shoulders and down the back, with the earth still on it
U.use('base', 'chest'); shw = lambda c: tw(c)
def turf(fn, nu, nv, seed, blades, thick=.05):
    r = random.Random(seed); o = keep(sheet(fn, nu, nv, thick, 'leaf', 'dirt', 1.4, 42), 1.6); out = [o]
    for u, v, L in blades:
        p = V(fn(u, v)); a = V(fn(min(1, u + .04), v)) - V(fn(max(0, u - .04), v)); b = V(fn(u, min(1, v + .04))) - V(fn(u, max(0, v - .04))); n = a.cross(b).normalized(); n = n if n.dot(p - V((0, 0, 2.0))) > 0 else -n
        for k in range(3): d = n + V((r.uniform(-.6, .6), r.uniform(-.6, .4), r.uniform(0, .5))); out.append(leaf([p - n * .03, p + d.normalized() * L * .6, p + d.normalized() * L + V((0, 0, -.02))], [.024, .020, 0], .4, n.orthogonal(), 0, 'leaf', .5))
    return out
all_ = [o for o in F.groups['base'] if o['bone'] in ('chest', 'arm_L', 'arm_R') and o.name not in ()]; sk = ray([o for o in F.groups['base'] if o['bone'] == 'chest' or o['bone'][:3] == 'arm'], (0, 0, -1), .03)
jt = [rg.uniform(-1, 1) for _ in range(40)]
def mantle(u, v):          # u: from the neck out over the bare right shoulder; v: from the breast over the top to the back
    a = v * 2 - 1; j = jt[int(u * 7) + 8 * (abs(a) > .9 and a > 0)]; x = -mix(.30, 1.14 - .16 * a * a, u); y = mix(-.44, .62, v) * (1 - .30 * u * u) + .05 * j * (abs(a) > .9); edge = max(abs(a), abs(u * 2 - 1)) ** 6; p = sk((x, y, 3.0)); p.z = max(p.z, 2.30 + .10 * j); return p + V((0, 0, .050 * (1 - edge) + .03 * jt[(int(u * 7) * 5 + int(v * 8) * 3) % 40] * (1 - edge)))
for o in turf(mantle, 7, 8, 21, ((.2, .3, .16), (.45, .5, .22), (.7, .25, .17), (.75, .7, .20), (.3, .85, .18), (.55, .12, .15))): U.soft(o, lambda c: (lambda t: {'chest': 1 - t, 'arm_R': t})(.85 * sm(.56, 1.0, -c.x)))
def tuft(p, n, seed, L=.16):
    r = random.Random(seed); return [leaf([V(p) - V(n) * .02, V(p) + d * L * .6, V(p) + d * L], [.026, .022, 0], .4, V(n).orthogonal(), 0, 'leaf', .5) for d in [(V(n) + V((r.uniform(-.6, .6), r.uniform(-.6, .6), r.uniform(-.3, .3)))).normalized() for _ in range(4)]]
bk2 = ray([shirt, torso], (0, -1, 0), .085); jb = [rg.uniform(0, 1) for _ in range(20)]
def backsod(u, v): a = u * 2 - 1; L = .56 + .24 * jb[int(round(u * 8))] - .10 * abs(a); z = 2.56 - L * v; return bk2((-.34 + a * mix(.46, .38, v), 0, z)) + V((0, .03 * jb[(int(u * 8) + int(v * 5) * 3) % 20], 0))
for o in turf(backsod, 8, 5, 31, ((.2, .3, .13), (.5, .2, .15), (.75, .45, .13))): U.soft(o, tw)
for x, z, L in ((-.62, 2.02, .32), (-.38, 1.92, .42), (-.10, 2.00, .34)): U.soft(leaf([bk2((x, 0, z + .10)), bk2((x + .03, 0, z - L * .4)) + V((0, .03, 0)), bk2((x - .04, 0, z - L)) + V((0, .02, 0))], [.030, .022, 0], .8, (0, 1, 0), 6, 'dirt', .7), tw)          # roots
bf = ray([shirt, torso], (0, 1, 0), .03)
def bellysod(u, v): a = u * 2 * pi; r = v * (.20 + .06 * jb[int(round(u * 10)) % 10]); return bf((-.36 + S(a) * r * 1.2, 0, 1.70 + C(a) * r)) + V((0, -.04 * (1 - v ** 4), 0))
for o in turf(bellysod, 10, 3, 37, ((.1, .4, .12), (.4, .5, .14), (.8, .3, .12)), .03): U.soft(o, tw)
for p, k in (((-.42, 1.74), 1.5), ((-.26, 1.62), 1.2), ((-.34, 1.84), 1.0)): [U.soft(o, tw) for o in daisy(bf((p[0], 0, p[1])) + V((0, -.04, 0)), (-.3, -1, .15), k)]
F.bone = 'arm_R'
for x, y, k in ((-.86, -.22, 1.7), (-1.0, .10, 1.4), (-.78, .34, 1.4)): daisy(sk((x, y, 3.)) + V((0, 0, .06)), (x * .4, -.3, 1), k)
F.bone = 'chest'
for i, (x, y, r, hh) in enumerate(((-.42, -.20, .10, .17), (-.55, -.32, .072, .11), (-.32, -.06, .062, .10))): p = sk((x, y, 3.)) + V((0, 0, .03)); T(tube([p - V((0, 0, .04)), p + V((-.01, -.02, hh))], [r * .38, r * .28], 6, 3), 'own', .5); T(loft([ring(p + V((-.01, -.02, hh + z)), q, q, 10) for z, q in ((-.012, r * .5), (-.02, r), (.02, r * .92), (.055, r * .55), (.068, r * .1))], smooth=45), 'dirt', .8)          # toadstools

# ------------------------------------------------------------------ and the little tree
U.use('base', 'tree'); t0 = V((-.64, .02, 2.74)); tp = [t0 - V((0, 0, .10)), t0 + V((-.02, -.03, .16)), t0 + V((.02, -.06, .34)), t0 + V((-.04, -.12, .54))]
keep(T(tube(tp, [.060, .046, .036, .020], 7, 8, smooth=40), 'wood', .9), 2)
for a, b, r in ((.55, V((.17, -.05, .16)), .024), (.75, V((-.16, -.06, .15)), .022)): p = tp[1].lerp(tp[2], a); T(tube([p, p + b * .5, p + b], [r, r * .8, r * .5], 5, 4), 'wood', .6)
for r_ in (.30, -1.1, 2.4): leaf([t0 + V((0, 0, -.02)), t0 + V((C(r_) * .12, S(r_) * .12, -.05)), t0 + V((C(r_) * .24, S(r_) * .24, -.12))], [.040, .030, 0], .8, (0, 0, 1), 4, 'wood', .6)
def crown(c, r, seed):          # leaves in one clump: a faceted ball with points all round
    q = random.Random(seed); o = keep(T(ball(r, c, (1.05, 1.05, .80), 9, 6, 28), 'leaf', 1.2), 1.6); warp(o, lambda v: V(c) + (v - V(c)) * q.uniform(.86, 1.12)); V_ = V(c)
    for i in range(9): a = i * 2.4; z = 1 - 2 * (i + .5) / 9; d = V((math.sqrt(1 - z * z) * C(a), math.sqrt(1 - z * z) * S(a), z * .8)); leaf([V_ + d * r * .75, V_ + d * r * 1.12, V_ + d * r * 1.42 - V((0, 0, .03))], [.045, .050, 0], .35, d.orthogonal(), 0, 'leaf', .6)
crown(tp[3] + V((.0, -.01, .08)), .195, 1); crown(tp[2] + V((.20, -.06, .10)), .150, 2); crown(tp[2] + V((-.19, -.07, .08)), .140, 3)

# ------------------------------------------------------------------ he has no element and no maker's finish: a few blades of grass stand in for them
for e in ELEMENTS:
    for lv in range(3): U.use(f'E_{e}_{lv}', 'chest'); p = sk((-.44 - .05 * lv, .30, 3.)); leaf([p, p + V((.02, .01, .10)), p + V((.05, .02, .15))], [.020, .016, 0], .4, (0, -1, 0), 0, 'leaf', .5)
U.use('W_0', 'chest'); p = sk((-.70, .30, 3.)); leaf([p, p + V((-.03, .01, .12))], [.02, 0], .4, (0, -1, 0), 0, 'leaf', .5)
U.finish(actions=[(n, None, n in ('idle', 'walk', 'sleep')) for n in ('idle', 'walk', 'attack', 'die', 'sleep', 'flinch', 'wake')], light=9500)
