"""tower_kinds.py: the towers that are somebody's own (docs/tower.md): a commander's, and a team's keep. Each is a script towers/<kind>.py; this file holds what they share:
the footing, how they are hurt, how they fall, and the files. The usual tower is tower_ink.py, whose strokes and scale these use: read its header first.

  python tower_kinds.py magra 0 1 2 3 4 5 6            into assets/ink/towers (magra_<n>.glb, meta/, sun/); about half a minute a level
  INK_QUICK=1 INK_OUT=/tmp/x python tower_kinds.py magra 3 [3.2 ...]      a fast look, a file for each state (sheet.sh ... single yaw=120 pitch=45: as the battle sees yours)

A script towers/<kind>.py (keep2, keep3 and keep4 share keep.py: p.n is the number) has  PAL(lv) -> the palette, GEM(lv) -> where the crystal floats, and build(p), which draws the whole tower and tells p what can break:
  tag('wall') ...           names what follows, as in tower_ink.py. Names that start with one of its SOLID can be bitten into, those in THIN come off with what they are on
  p.walls  [(tw, z0, z1, tags)]            a Tw that gets cracks from 80 % and breaches from 60 %
  p.roofs  [(tw, z, a, b, tags)]           holes in roofs from 80 %: at height z, a wide and b high at 60 %
  p.hats   [dict(tags, at, gone, fall)]    a top that tilts about `at` (soft: how much of the usual), and is gone from stage `gone` on; fall(): what of it lies at the foot then, drawn upright round the origin
  p.bites  [(stage, at, r, tags)]          a corner broken off from that stage on, growing worse
  p.loose  tags of which every stage loses some        p.cloth  tags of cloth that tears
  p.lean = (tags, z[, (x, y)[, [which crystals go along]]])        what leans at 40 %, about the height z      p.gate = dict(at, w, h, tags) or None: what is smashed at 40 %
  p.top = dict(strip, z, r, tip)      what is burnt away at 20 %, and the rafters left: from the height z, r wide, to tip
  p.relic(p)                what of it still tells whose it was lies in the ruins
  p.T  the two torches      p.gems  the crystals ([p.gem] unless it says otherwise)      p.shift  where the middle of a round tower stands"""
import glob, importlib, sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tower_ink import *
import tower_ink as TI
import ink
SEEN = HERO[1]            # yours is seen from here: 60 degrees off its back, on the side of -x
FACE = polar(SEEN + 1.02)   # and a face looks this way: half at the camera, half at the enemy
SELF = polar(SEEN)

class P:
    def __init__(s, kind, mod, lv, d):
        s.n = int(kind[-1]) if kind[-1].isdigit() else 1
        s.kind, s.mod, s.lv, s.d = kind, mod, lv, d; s.G = mod.GEM(lv); s.T = []; s.walls = []; s.roofs = []; s.hats = []; s.bites = []; s.loose = ('merlon',); s.cloth = ('valance', 'banner'); s.lean = None; s.gate = None; s.top = None; s.relic = None
        s.k = lv / 6; s.gem = V((0, 0, s.G)); s.gems = None; s.stump = .56 + .022 * lv; s.foot = FOOT; s.leaned = None; s.cry = CRY[lv]
    def pick(s, *q): return q[min(s.lv, len(q) - 1)]
def footing(p, r=None, steps=(('fur', 1.4), ('ownD', 1.1)), n=6):
    """The broken slate every tower stands on, two steps."""
    tag('foot'); r = r or FOOT; rg = random.Random(50 + p.lv); az_ = lambda i: 2 * pi * i / n
    for (z0, z1, r0, r1), (pal, k) in zip(((0, .055, r, r - .012), (.05, .115, r - .07, r - .10)), steps):
        T(loft([[polar(az_(i)) * rr + UP * z for i in range(n)] for z, rr in ((z0 - (.03 if z0 == 0 else 0), r0), (z1 - .014, r0), (z1, r1))], (True, True), 0), pal, k)
    for i in range(n):
        for u in (.3, .7): a, b = polar(az_(i)) * (r - .012), polar(az_(i + 1)) * (r - .012); m = a.lerp(b, u + rg.uniform(-.1, .1)); rib([(m + UP * .057, UP), (m * .90 + UP * .057, UP)], .008, 'joint')
def torch(p, b, wall, metal='iron'):
    """An iron torch: its fire at b, held out from the point `wall`."""
    b, a = V(b), V(wall); tag('torch'); o = a.lerp(b, .9); T(tube([a, V((o.x, o.y, b.z - .30)), b - UP * .15], [.012, .013, .012], 5, 5), 'iron', .6); T(loft([ring(b + UP * z, r, None, 6) for z, r in ((-.19, .012), (-.10, .022), (-.04, .040), (-.005, .044))], (True, True), 0), metal, .7); p.T.append(b)
def claw(p, tip, pal='metal', n=None, spread=1.):
    """What holds the crystal: a foot at tip and horns round where it floats."""
    tag('claw'); s = p.cry; n = n or (4 if p.lv < 4 else 6); G = p.gem.z; e = V((p.gem.x, p.gem.y, 0)); g0 = tip; r = .34 * s * spread
    T(loft([ring(e + UP * (g0 + z), rr, None, 6) for z, rr in ((-.05, .024 + .012 * s), (.0, .040 + .05 * s), (.028, .040 + .055 * s), (.05, .02))], (True, True), 0), pal, .8)
    for i in range(n): d_ = polar(HERO[0] + 2 * pi * (i + .5) / n); b = e + UP * g0; top = G + r * (.10 + .07 * p.lv); leaf([b + d_ * .03, b + d_ * r * .85 + UP * .03, e + d_ * r * 1.42 + UP * mix(g0, top, .55), e + d_ * r * 1.22 + UP * top], [.020, .020 + .018 * s, .018 + .014 * s, 0], .7, d_ - UP * .2, 6, pal, .8)
def under(p): return p.G - .34 * 1.55 * p.cry - .055 - .03        # where the claw's foot is
def at_angle(tw, a):
    """The face of a Tw that looks to polar(a), and where along it."""
    t = ((a - pi / 2 - tw.ph) / (2 * pi / tw.n)) % tw.n; return int(t), t - int(t)
class group:
    """with group(M): what is drawn inside is set in place by M."""
    def __init__(s, M): s.M = M
    def __enter__(s): s.n = len(F.new); return s
    def __exit__(s, *a):
        for o in F.new[s.n:]: o.data.transform(s.M); o.data.update()
def facing(at, d=FACE, k=1., tip=0.): M = frame(V(at), UP + V((d.x, d.y, 0)) * tip, d); return M @ Matrix.Diagonal((*(k if hasattr(k, '__len__') else (k, k, k)), 1))
def growth(lv, base, k=1.):
    """Where what an element grows round the top goes (bits.glb, made for the usual tower's spire): its foot `base` below the crystal, k times as large."""
    lv = max(5, lv); usual = WALL[lv] + .17 + .56 + .02 * (lv - 4) + .10 - TI.GEM[lv]; return (0, (-base - k * usual) * K, 0, k)
def solid(rings, pal, ink=1., smooth=0): return T(loft(rings, (True, True), smooth), pal, ink)

# ------------------------------------------------------------------ hurting it
def hurt(p):
    lv, d = p.lv, p.d; rg = random.Random(7 + lv); fires, smokes = [], []; gems = [V(g) for g in p.gems or [p.gem]]
    if d == 0: return fires, smokes, gems
    for k, o in enumerate(parts(*p.loose)):
        if (k * 7) % 10 < d * 2.3: drop(o)
    for n, (tw, z0, z1, tags) in enumerate(p.walls):
        for k, a in enumerate(HERO):
            for j, s in enumerate((-.42, .42)):
                f, u = at_angle(tw, a + s); cracks(tw, f, clamp(u, .2, .8), z1, mix(z0, z1, .45), lv * 5 + k + j + n * 7, .022 + .003 * d); cracks(tw, f, clamp(1 - u, .2, .8), mix(z0, z1, .55), z0, lv * 5 + k + 20 + j + n * 7, .018 + .003 * d)
    for q in p.cloth:
        zs = [v.co.z for o in parts(q) for v in o.data.vertices]
        if d >= 2 and zs:
            for o in parts(q): z = [v.co.z for v in o.data.vertices]; h = max(z) - min(z); m = max(z) - h * (0, 0, .62, .42, .25)[d]; tear(o, m, lv + d, h * .16)
    burnt = [t for q in (p.top if isinstance(p.top, list) else [p.top]) for t in q['strip']]
    for n, (tw, z, a, b, tags) in enumerate(p.roofs):
        for k, w in enumerate(HERO):
            for j, (s, q) in enumerate(((-.30, 1.), (.34, .78))):
                if d == 4 and tags[0] in burnt: break
                if d == 1 and j: continue
                f, u = at_angle(tw, w + s); c = (0, .72, 1., 1.15, 1.25)[d] * q; hathole(tw, f, clamp(u, .32, .68), z - j * b * .5, a * c, b * c, lv * 10 + k * 2 + j + n * 11, tags)
    fallen = []
    for q in p.hats:
        if d >= q['gone']: remove(*q['tags']); fallen.append(q)
        else: tilt(q['tags'], q['at'], (.20 + .16 * d) * q.get('soft', 1.), q.get('axis') or EYE * (1 if V(q['at']).dot(SIDE) < 0 else -1) + V(q['at']).normalized() * .3, (0, 0, -.015 * d))
    for n, (s0, at, r, tags) in enumerate(p.bites):
        if d < s0: continue
        k = (1., 1.35, 1.6)[min(2, d - s0)]; at = V(at); o = V((at.x, at.y, 0)); o = o.normalized() if o.length > .05 else EYE
        bite(crag(at + o * r * .2, r * k, r * k * 1.15, lv * 3 + n * 5 + 9, r * .42, 9, (.2 * o.y, -.2 * o.x)), 'stone', tags); bite(crag(at - o * r * .25 * k - UP * r * .15, r * k * .72, r * k * .85, lv * 3 + n * 5 + 40, r * .42, 7), 'ink', tags, .6)
        if d >= 2 and n < 3: smokes.append(at + UP * .05)
    if d >= 2:
        for n, (tw, z0, z1, tags) in enumerate(p.walls):
            for k, a in enumerate(HERO):
                for j, s in enumerate((-.40, .40)):
                    slim = tw.at((z0 + z1) / 2)[0] < .25
                    if j and d == 2 or slim and (j or k == 0): continue        # a slim one would be cut in two
                    f, u = at_angle(tw, a + s); q = min(1., (z1 - z0) / .9) * (tw.at((z0 + z1) / 2)[0] / .34); breach(tw, f, clamp(u, .3, .7), mix(z0, z1, .62 if j == 0 else .40), (0, 0, .075, .095, .12)[d] * q, (0, 0, .13, .18, .23)[d] * q, 31 + lv + k * 3 + j + n * 9, .16, tags)
                smokes.append(V((*p_mid(tw, z1), z1)) + polar(a) * .34)
    if d >= 3 and p.gate:
        g = p.gate; M = frame(V(g['at']) + UP * g['h'] * .5, UP, (0, -1, 0)); bite(brick(M, g['w'], g['h'] * .55, .16, 50 + lv, .09), 'ink', g['tags'], .8); smokes.append(V(g['at']) + UP * .5); tag('char')
        for x, r_ in ((-.17, .5), (.15, -.7)): lay(lambda: T(loft([[V((x_ * w, y, z)) for x_, z in ((-1, -.012), (1, -.012), (1, .012), (-1, .012))] for y, w in ((-.15, .045), (.0, .055), (.13, .030))], (True, True), 0), 'leather', .8), (g['at'][0] + x, g['at'][1] - .14, .03), (.10, .12, r_))
    if d == 3:
        if p.lean:
            tags, z = p.lean[:2]; piv = V((*(p.lean[2] if len(p.lean) > 2 else (0, 0)), z)); ang = .30; M = tilt(tags, piv, ang, EYE, (0, 0, -.03)); gems = [M @ g if len(p.lean) < 4 or k in p.lean[3] else g for k, g in enumerate(gems)]; p.leaned = [round(EYE.x, 4), round(EYE.z, 4), round(-EYE.y, 4), ang] if len(p.lean) < 4 else None
            for o in parts('char', *p.cloth):
                if len(p.lean) > 3 and (sum((v.co for v in o.data.vertices), V()) / len(o.data.vertices) - piv).xy.length > .34: continue
                if min(v.co.z for v in o.data.vertices) > z + (.06 if o['tag'] == 'char' else -.12): o.data.transform(M); o.data.update()
        for n, (tw, z0, z1, tags) in enumerate(p.walls[:2]):
            for k, a in enumerate(HERO): f, u = at_angle(tw, a - .4); fires.append((tw.p(f, u, mix(z0, z1, .6), 0.), .6)); fires.append((V((*p_mid(tw, z1), z1 + .04)) + polar(a + .35) * tw.at(z1)[0], .8))
    if d == 4:
        for q in p.top if isinstance(p.top, list) else [p.top]:
            for o in parts(*p.cloth):
                c = [v.co for v in o.data.vertices]
                if max(v.z for v in c) > q['z'] and (not isinstance(p.top, list) or (c[0].xy - V((*q.get('mid', (0, 0)), 0)).xy).length < q['r'] * 2.6): drop(o)
        for q in p.top if isinstance(p.top, list) else [p.top]: rafters(p, q, fires, smokes)
        if p.gems is None or isinstance(p.top, list): gems = [V((*q['mid'], q['tip'] + .09 + .34 * 1.55 * p.cry * p.mod_gem_k() * .9 + .06)) for q in (p.top if isinstance(p.top, list) else [p.top])]
        remove('slit', 'torch'); p.T = []
        for tw, z0, z1, tags in p.walls:
            for k, a in enumerate(HERO): f, u = at_angle(tw, a); fires.append((tw.p(f, u, mix(z0, z1, .55), 0.), .8))
    tidy_()
    if d == 4 and not isinstance(p.top, list):
        lean = lambda v: v + SIDE * .055 * max(0, v.z - .30) if v.z > .30 else v
        for o in parts():
            if o['tag'] != 'foot': warp(o, lean)
        fires = [(lean(a), s) for a, s in fires]; smokes = [lean(a) for a in smokes]; gems = [lean(g) for g in gems]
    r = min(1.17, p.foot / FOOT); rubble((0, 9, 16, 26, 38)[d], rg, .74 * r, (0, .88, .94, .99, 1.03)[d] * r, (0, .12, .145, .165, .18)[d])
    for k, q in enumerate(fallen[:3]):
        if q.get('fall'): a = q['a'] if 'a' in q else HERO[k % 2 - 1] + (.30 if d < 4 else -.42); tag('rubble'); lay(q['fall'], polar(a) * .86 * r + UP * .13, (1.70, .25, a + .9 + k * .3))
    return fires, smokes, gems
def p_mid(tw, z): return tw.at(z)[1:3]
def tear(o, z, seed, h):
    for v in o.data.vertices:
        k = z + h * abs(S(v.co.x * 61 + v.co.y * 47 + seed))
        if v.co.z < k: v.co.z = k + (v.co.z - k) * .04
    o.data.update()
def rafters(p, q, fires, smokes):
    """What the fire has left of a top: charred beams, rags of the cloth still on them."""
    remove(*q['strip']); z, r, tip = q['z'], q['r'], q['tip']; m = q.get('mid', (0, 0)); bite([ring((*m, zz), r * 2., None, 8) for zz in (z + .06, z + 4)], 'ink', q.get('cut', ('wall', 'ct')), .8); u = V((*q.get('mid', (0, 0)), 0)); q.setdefault('mid', (0, 0)); top = u + UP * tip + SIDE * .05 * min(1, r / .4); k = r / .44; n = 9 if r > .3 else 6
    char(u + UP * (z - .1), top + UP * .09, .050 * mix(.6, 1, min(1, k)), .026 * mix(.7, 1, min(1, k)))
    for i in range(n): a = 2 * pi * i / n + .15; f = (1., .52, .82, .42, 1., .60, .9, .48, .74)[i]; b = u + UP * z + polar(a) * r; char(b, b.lerp(top, f) + UP * .10 * k * S(f * pi), .030 * mix(.7, 1, min(1, k)), .018)
    at = lambda a, f: (u + UP * z + polar(a) * r).lerp(top, f) + UP * .10 * k * S(f * pi)
    for a, f0, f1 in ((-.25, .36, .40), (2.9, .36, .42), (3.95, .60, .62), (.80, .30, .36)): char(at(a, f0), at(a + .9, f1), .020, .014)
    tag('rag')
    for a, w in ((.50, .26), (3.45, .28), (5.2, .22))[:3 if r > .3 else 2]:
        g = lambda t, f: at(a + t, f) + UP * .012 + polar(a + t) * .012; vs = [g(-w, .02), g(w, .02), g(w * .9, .26), g(w * .35, .20), g(.05, .52), g(-w * .4, .30), g(-w * .8, .42)]
        raw(vs + [sum(vs, V()) / 7 - polar(a) * .01], [(7, i, (i + 1) % 7) for i in range(7)], 'team', 1., .2, polar(a) + UP)
    fires.append((u + UP * (z + .06), 1.5 * min(1, k + .2))); fires.append((u + polar(HERO[1] - .9) * r * .9 + UP * (z + .02), .9 * min(1, k + .2))); smokes.append(top.copy())
def tidy_():
    """tower_ink.py's tidy(), for shapes that bend round what they are on: a thin part stays while a third of it still touches something solid."""
    for o in parts():
        if not o.data.polygons: drop(o)
    vs, fs = [], []
    for o in parts():
        if o.get('cut'):
            L = islands(o)
            if len(L) > 1:
                co = [v.co for v in o.data.vertices]; lo = min(c.z for c in co); size = lambda q: (V([max(co[i][k] for i in q) for k in range(3)]) - V([min(co[i][k] for i in q) for k in range(3)])).length; best = max(L, key=size); gone = {i for q in L if q is not best and not (min(co[i].z for i in q) < lo + .03 and size(q) > .15) for i in q}
                if gone: bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in gone], context='VERTS'); bm.to_mesh(o.data); bm.free()
        if o['tag'].startswith(SOLID) and not o['tag'].startswith(THIN): b = len(vs); vs += [v.co.copy() for v in o.data.vertices]; fs += [[b + i for i in q.vertices] for q in o.data.polygons]
    tree = BVHTree.FromPolygons(vs, fs)
    for o in parts(*THIN):
        if o['tag'].startswith(('valance', 'banner', 'gatebit', 'shield')): continue
        c = [v.co for v in o.data.vertices][::2]
        if sum(tree.find_nearest(v)[3] < .05 for v in c) < len(c) / 3: drop(o)

def ruin(p):
    """d5: a stump and a heap of its own stones, with what told whose tower it was thrown on it."""
    lv = p.lv; rg = random.Random(90 + lv); cut = p.stump; keepers = ('wall', 'ct', 'butt', 'gate', 'foot'); r0 = min(1.17, p.foot / FOOT)          # (the base begins 3.3 m behind a tower's middle)
    for o in parts():
        lo = min(v.co.z for v in o.data.vertices)
        if not o['tag'].startswith(keepers) or o['tag'].startswith('ctb') or 'hat' in o['tag'] or 'bit' in o['tag'] or lo > cut + (.12 if o['tag'].startswith(('wall', 'ct')) else 0): drop(o)
    kp = keepers[:4]; bite([ring((0, 0, zz), 1.8, None, 8) for zz in (cut + .42, cut + 4.4)], 'stone', kp)
    for i in range(6): a = az(i) + .35; bite(crag(polar(a) * .40 * r0 + UP * (cut + .50 + .13 * S(i * 2.4)), .33 * r0, .50, 100 + i + lv, .085), 'stone', kp)
    bite(crag((0, 0, cut + .42), .30, .62, 120 + lv, .085), 'ink', kp, .6)
    if p.gate: g = V(p.gate['at']); bite(crag(g + UP * .60 + V((.02, .08, 0)), .17, .24, 130 + lv, .08), 'stone', ('gate', 'gatehat'))
    tidy_(); tag('rubble')
    for i in range(int((38 + 3 * lv) * r0 ** 1.5)): a = rg.uniform(-pi, pi); r = .98 * math.sqrt(rg.random()); s = rg.uniform(.11, .225); z = max(.03, (cut - .06) * (1 - r / .92)) + rg.uniform(-.03, .06); chunk(polar(a) * r * r0 + UP * z, s, 500 + i, ('own', 'own', 'stone', 'ownD')[i % 4], .9)
    for i in range(8): a = rg.uniform(-pi, pi); b = polar(a) * rg.uniform(.15, .60) + UP * .32; e = polar(a + rg.uniform(-.9, .9)) * rg.uniform(.10, .34) + UP * rg.uniform(.16, .42); char(b, b + e, .030, .016)
    p.relic(p) if p.relic else None
    tag('rag')
    for a in (HERO[0] - .62, HERO[1] - .62): b = polar(a) * .66 * r0 + UP * .30; e = polar(a); s = e.cross(UP); T(tube([b - e * .1 - UP * .15, b + UP * .30 + e * .05], [.014, .011], 5, 2), 'leather', .6); raw([b + UP * .28 + e * .05, b + UP * .10 + e * .02, b + UP * .06 + s * .13 + e * .05, b + UP * .15 + s * .10 + e * .05, b + UP * .17 + s * .22 + e * .06, b + UP * .27 + s * .16 + e * .06], [(0, 1, 2, 3), (0, 3, 4, 5)], 'team', .9, [0, 0, .5, .4, .7, .5], e)
    p.T = []
    return [(polar(HERO[0] - .6) * .42 * r0 + UP * cut * .72, 1.1), (polar(HERO[1] - .6) * .42 * r0 + UP * cut * .72, 1.1), (UP * cut * .85, 1.3)], [UP * cut, polar(HERO[0]) * .46 * r0 + UP * .34, polar(HERO[1]) * .46 * r0 + UP * .34], [UP * .33] * len(p.gems or [0])

# ------------------------------------------------------------------ the files
def make(kind, lv, only=None):
    mod = importlib.import_module('towers.' + kind.rstrip('0123456789')); n = int(kind[-1]) if kind[-1].isdigit() else 1; Forge(20 + lv); pal = mod.PAL(lv); gk = getattr(mod, 'GEM_K', lambda lv: 1.)(lv); P.mod_gem_k = lambda s: gk
    meta = {'level': lv, 'gem': 0, 'tier': mod.TIER(lv) if hasattr(mod, 'TIER') else (0 if lv < 2 else 2), 'palette': {k: list(v) for k, v in pal.items()}, 'gem_k': round(gk, 3), 'growth': [round(x, 3) for x in getattr(mod, 'GROWTH', lambda lv: (0, 0, 0, 1))(lv)], 'studs': list(mod.STUDS(n) if hasattr(mod, 'STUDS') else (2.10, .27)), 'states': []}; t0 = time.time()
    for d in range(6):
        if only is not None and d != only: continue
        F.g = 'd%d' % d; F.new.clear(); TAG[:] = ['', 0]; p = P(kind, mod, lv, d); mod.build(p); tag(''); meta['gem'] = round(max(g.z for g in p.gems or [p.gem]) * K, 3); fires, smokes, gems = ruin(p) if d == 5 else hurt(p); tag(''); park()
        G = lambda q, *s: [round(q.x * K, 3), round(q.z * K, 3), round(-q.y * K, 3)] + [round(x, 2) for x in s]; n = F.tris([F.g]); st = {'torches': [G(q) for q in p.T], 'fires': [G(q, s) for q, s in fires], 'smokes': [G(q) for q in smokes], 'gem': G(gems[0]), 'tris': n}
        if len(gems) > 1: st['gems'] = [G(g) for g in gems]
        if p.leaned: st['lean'] = p.leaned
        meta['states'].append(st); out = max(math.hypot(v.co.x, v.co.y) for o in F.groups[F.g] for v in o.data.vertices)
        print('INK TOWER', kind, lv, 'state', d, 'tris', n, 'parts', len(F.groups[F.g]), 'reach %.2f top %.2f gem %.2f' % (out, max(v.co.z for o in F.groups[F.g] for v in o.data.vertices), gems[0].z), '%.0f s' % (time.time() - t0), flush=True)
    write('%s_%d' % (kind, lv), meta, t0)
def write(name, meta, t0):
    park(*[o for os_ in F.groups.values() for o in os_]); F.bake(1 if ink.QUICK else 14, .001 if ink.QUICK else .3, {g: [g] for g in F.groups}); O = TI.OUTD; [os.makedirs(os.path.join(O, q), exist_ok=True) for q in ('meta', 'sun')]; out = []
    for g in list(F.groups):
        objs = F.groups[g]
        if not ink.QUICK:
            for o in objs: o.data.transform(Matrix.Diagonal((K, K, K, 1))); o.data.update()
            meta['states'][int(g[1])]['sun'] = shadows(objs, os.path.join(O, 'sun', '%s_%s.png' % (name, g)))
        out.append((g, join(objs, g)))
    if ink.QUICK:
        for g, o in out:
            o.name = o.data.name = 'base'; o.data.transform(Matrix.Translation((0, 0, -.165))); f = os.path.join(O, '%s%s.glb' % (name, g)); export([o], f, False); pack(f); o.name = 'x'
            json.dump({'id': 'x', 'shape': '#', 'top': 3.2, 'tier': meta['tier'], 'element': 'Light', 'palette': meta['palette'], 'sun': [0, .95, 0, 4.7]}, open(os.path.join(O, 'meta', '%s%s.json' % (name, g)), 'w'))
        return
    f = os.path.join(O, name + '.glb'); export([o for _, o in out], f, False); pack(f, suns=sorted(glob.glob(os.path.join(O, 'sun', name + '_d?.png')))); import_file(f); json.dump(meta, open(os.path.join(O, 'meta', name + '.json'), 'w'), indent=1); print('INK TOWER', name, 'bytes', os.path.getsize(f), '%.0f s' % (time.time() - t0))

if __name__ == '__main__':
    for a in sys.argv[2:]: make(sys.argv[1], int(a.split('.')[0]), int(a.split('.')[1]) if '.' in a else None)
