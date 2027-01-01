"""tower_ink.py: the lane's two great towers in Ink Legend (docs/tower.md): a proud, crooked hexagon with a wide foot, one keel to the gate and one to the back.
Seven levels, each in six states of repair (meshes d0 whole, d1 to d4 its life down to 80, 60, 40 and 20 %, d5 fallen). No faction: its side's colour on roofs, hoardings and banners.

  python tower_ink.py 0 1 2 3 4 5 6           into assets/ink/towers (tower_<n>.glb, meta/, sun/): about a minute a level
  INK_QUICK=1 INK_OUT=/tmp/x python tower_ink.py 3 [3.2 ...]      a fast look: each state a file of its own for sheet.sh (3.2: only state 2)
  python tower_ink.py bits                    what the game moves by itself (bits.glb): crystal, shard, ring, stud, stones, flame, and the crown each element grows

What grows   0 a rough watchtower of field stone and planks under a cloth roof   1 dressed stone, a gatehouse, buttresses, battlements, a blade of a hat, bronze
  2 taller, four turrets on the corners, a lantern and a spire, gold   3 four towers up the corners   4 a second storey with its own battlement, arches, more banners
  5 gold leaf on every point, flags   6 white stone, a crown of golden blades, long banners down the corners
What breaks  d1 holes in the roof, a bent corner hat, cracks, lost battlements   d2 the corners broken off, the wall breached   d3 the spire leans, a corner tower is down, the gate smashed
  d4 the roof burnt to its rafters, the walls torn open   d5 a stump in its own stones
The lane's camera sees the front left of the enemy's tower and the back right of yours, 60 degrees off the gate and off the back and 50 down: here at +x -y and at -x +y (HERO), on
the corners 1 and 4, so every big break is made on both.
Drawn at the keep's scale, where every stroke of ink_build.py has its natural size, and written K times as large: 1 m in the file is 0.8 in the lane. Front -Y, z = 0 the ground."""
import glob, os, sys, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ink_build import *
import ink
K = 3.
GEM = [q / K for q in (7.3, 8.15, 9.75, 10., 10.75, 11.1, 11.9)]             # where the crystal floats
WALL = [1.16, 1.36, 1.48, 1.52, 1.56, 1.60, 1.66]                              # the wall's top
CRY = [q / 2.4 for q in (.8, .92, 1., 1.12, 1.25, 1.38, 1.6)]                  # the crystal's size (battle_tower.gd GEM_SIZE): radius .34, half as tall again
FOOT = 2.3 / K
OWN = [('#b8925f', '#7c5940', '#2c1d22'), ('#ccb48d', '#8e7663', '#33272e'), ('#dccaa6', '#9f8b85', '#3a2f3e'), ('#e7d9ba', '#aa9b9f', '#3e3448'),
       ('#f0e5cc', '#b2a6b3', '#413852'), ('#f7efdc', '#b8adc0', '#433a58'), ('#fdf9f2', '#c5c1da', '#4a4472')]      # the wall, level by level
RAW = [('#8a6a49', '#59402f', '#22161b'), ('#a08a6c', '#69574b', '#2a2027'), ('#ae9c80', '#756661', '#2f2632'), ('#b7a88f', '#7d6f73', '#332a3b'),
       ('#bfb29c', '#847884', '#362e43'), ('#c4b9a8', '#897f90', '#383048'), ('#c9c6d6', '#8d89a8', '#3b365a')]      # the same stone where it has broken
HERO = (pi / 3, pi / 3 + pi); EYE = polar(HERO[0]); SIDE = V((.5, .866, 0))        # where the camera stands, and what is sideways to it
az = lambda i: 2 * pi * i / 6
TAG = ['', 0]

def tag(name):
    """The parts made from here on carry this name: what breaks them asks for it."""
    for o in F.new[TAG[1]:]:
        if 'tag' not in o: o['tag'] = TAG[0]
    TAG[:] = [name, len(F.new)]
def parts(*tags): tag(TAG[0]); return [o for o in F.groups.get(F.g, []) if not tags or o['tag'].startswith(tags)]
def drop(o): F.groups[F.g].remove(o); F.new.remove(o); TAG[1] = min(TAG[1], len(F.new)); bpy.data.objects.remove(o, do_unlink=True)

# ------------------------------------------------------------------ what it is built of
class Plan:
    def __init__(s, lv, d):
        s.lv, s.d, s.H, s.G = lv, d, WALL[lv], GEM[lv]; s.P = s.H + .17; s.tip = s.G - .34 * 1.55 * CRY[lv] - .055; s.T = []
    def ax(s, z):
        """The tower's bend: its belly one way, its shoulders the other, its point back again."""
        t = z / s.G; return SIDE * ((.085 + .02 * t) * S(t * 6.2 - .1)) - EYE * (.02 * S(t * 4))
    def q(s, z, r, lean=1.): o = s.ax(z) * lean; return (z, r, o.x, o.y)
def corbel(tw, a, z0, z1, r0, r1, w, pal):
    """A long pointed bracket under a gallery."""
    d = polar(a); s = d.cross(UP); c = V((tw[0], tw[1], 0)); rs = []
    for z, r, k in ((z0, r0, .05), (mix(z0, z1, .55), mix(r0, r1, .30), .75), (z1, r1, 1.)): q = c + UP * z; rs.append([q + d * (r0 - .06) - s * w * k, q + d * r, q + d * (r0 - .06) + s * w * k])
    return T(loft(rs, (True, True), 0), pal, .8)
def lip(c, z, r, h, pal='metal', ink=.8, n=6):
    x, y = c; return T(loft([[V((x, y, zz)) + polar(az(i) * 6 / n) * rr for rr, zz in ((r - .03, z - h), (r + .012, z - h * .6), (r + .016, z + h * .6), (r - .03, z + h))] for i in range(n)], closed=True, smooth=0), pal, ink)
def band(tw, z, h, off, pal, ink=.8):
    return T(loft([[tw.p(i % 6, 0, zz, 0) + polar(az(i)) * o for o, zz in ((-.03, z - h), (off, z - h * .7), (off, z + h * .7), (-.03, z + h))] for i in range(6)], closed=True, smooth=0), pal, ink)
def battle(c, z, r, n, w, h, dp, pal, cap=None, turn=0.):
    """Pointed merlons round a parapet, a taller one on each corner."""
    for i in range(n):
        a = 2 * pi * (i + turn) / n; k = 1 if n == 6 or i % 2 == 0 else .84; rr = r if n == 6 or i % 2 == 0 else r * .87; d = polar(a); M = frame(V((c[0], c[1], z)) + d * (rr - dp), UP, d); merlon(M, w * k, h * k, dp, pal, .8)
        if cap: T(loft([[M @ V((x * w * k, y, zz * h * k)) for x, zz in ((-1.05, .56), (0, 1.12), (1.05, .56), (0, .90))] for y in (-dp * 1.25, dp * 1.25)], (True, True), 0), cap, .5)
def valance(c, z, r, h, n, seed=0, gone=()):
    """Dagged cloth hung round a gallery: the side's colour from every side."""
    rg = random.Random(seed)
    for i in range(6):
        if i in gone: continue
        a, b = V((c[0], c[1], z)) + polar(az(i)) * r, V((c[0], c[1], z)) + polar(az(i + 1)) * r; o = ((a + b) / 2 - V((c[0], c[1], z))).normalized(); m = 2 * n; vs = []; fs = []; fr = []
        for j in range(m + 1): p = a.lerp(b, j / m); L = h * ((.42 if j not in (0, m) else .62) if j % 2 == 0 else rg.uniform(.9, 1.12)); vs += [p + o * .012, p + o * (.030 + .02 * (j % 2)) - UP * L]; fr += [0., .55 if j % 2 else .3]
        for j in range(m): fs.append((2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2))
        raw(vs, fs, 'team', .9, fr, o)
        rib([(a + o * .016 - UP * .035, o), (b + o * .016 - UP * .035, o)], .008, 'metal', ends=(1, 1))
def horns(tw, z0, z1, w, L, up, pal='metal', ink=.7, faces=range(6), k=4):
    """An arris of a roof as one stroke, from up near its point down and out past the eave, where it curls up."""
    for i in faces:
        a = az(i); d = polar(a); P = [tw.v(i, mix(z1, z0, j / k)) + d * .006 for j in range(k + 1)]; e = P[-1]; P += [e + d * L * .6 + UP * up * .12, e + d * L + UP * up]
        leaf(P, [w * .35] + [w * mix(.5, 1., j / k) for j in range(1, k + 1)] + [w * .8, 0], .55, d + UP * .6, 0, pal, ink)
def goldcap(tw, z1, z0, za, seed, pal='snow', n=1, off=.012): capsnow(tw, z1, z0, za, seed, n, off=off) if pal == 'snow' else None
def turret(c, z0, z1, r, h, bend, wall, k=1, spike=.15, eave=1.42, ink=1.3, snow=True, win=True, face=0., seed=0, name='ct'):
    """The head of a corner tower: a flared gallery and a long bent hat. Returns the hat."""
    x, y = c; g = Tw([(z1 - .13, r, x, y), (z1 - .02, r * 1.30, x, y), (z1 + .06, r * 1.32, x, y)]); g.skin(wall, 1.); lip((x, y), z1 + .0, r * 1.32, .020)
    tag(name + 'hat'); R = r * eave * 1.18; b = V(bend); q = roof([(z1 + .055, R, x, y), (z1 + .055 + h * .17, R * .64, x, y), (z1 + .055 + h * .48, R * .32, x + b.x * .25, y + b.y * .25), (z1 + .055 + h, 0, x + b.x, y + b.y)], ink=ink, lip=.03, under=.05); q.top = z1 + .055 + h
    edges(q, z1 + .06, z1 + .055 + h * .62, .013, k=3); tw_tiles(q, 0, [(.5, z1 + h * .36, z1 + h * .14)]); tw_tiles(q, 3, [(.45, z1 + h * .38, z1 + h * .16)])
    if spike: finial(q.v(0, q.top - .004), spike, .013, 0)
    return q
def shieldon(M, k, w=.5):
    q = M @ Matrix.Diagonal((w * .62, w * .5, w * .43, 1)); shield(q, k)
    leaf([q @ V((0, -.16, .36)), q @ V((0, -.17, .02)), q @ V((0, -.16, -.40))], [0, .080 * w * 1.3, 0], .3, M.to_3x3() @ V((0, -1, 0)), 0, 'mark', .5)
def roundshield(p, n, r):
    """A round wooden shield in the side's colour, hung on the planks."""
    M = frame(p, UP, n); rg = ring((0, 0, 0), r, r, 8, X=(1, 0, 0), Y=(0, 0, 1), phase=.3); T(loft([[M @ (q * k + V((0, y, 0))) for q in rg] for k, y in ((1., .02), (1., -.014), (.55, -.034))], (True, True), 0), 'field', .8)
    T(loft([[M @ (q * k + V((0, y, 0))) for q in ring((0, 0, 0), r, r, 5, X=(1, 0, 0), Y=(0, 0, 1))] for k, y in ((.34, -.03), (.28, -.06), (.05, -.072))], (True, True), 0), 'iron', .5)
def quoins(tw, zs, w, pal, seed):
    """Big stones that stand proud on the arrises, no two alike."""
    rg = random.Random(seed)
    for i in range(6):
        for z in zs:
            if rg.random() < .30: continue
            z = z + rg.uniform(-.04, .04); h = rg.uniform(.055, .085); a, b = rg.uniform(.10, .26), rg.uniform(.10, .26); r = tw.at(z)[0]; o = .016
            rs = [[tw.p(i, a, zz, -.03), tw.p(i, a, zz, o), tw.v(i, zz) + polar(az(i)) * o * 1.2, tw.p((i - 1) % 6, 1 - b, zz, o), tw.p((i - 1) % 6, 1 - b, zz, -.03)] for zz in (z - h, z + h)]; T(loft(rs, (True, True), 0), pal, .6)
def chunk(c, s, seed, pal='own', ink=.9, flat=.7):
    """A broken block: six crooked sides."""
    rg = random.Random(seed); R = Euler((rg.uniform(-.7, .7), rg.uniform(-.7, .7), rg.uniform(0, 6.3))).to_matrix(); c = V(c); j = lambda: rg.uniform(.72, 1.12)
    return T(loft([[c + R @ V((x * s * .62 * j(), y * s * .45 * j(), z * s * flat * .5 * j())) for x, y in ((-1, -1), (1, -1), (1.1, .1), (.8, 1), (-1, .9))] for z in (-1, 1)], (True, True), 0), pal, ink)
def plank(a, b, w, t=.35, pal='wood', ink=.7, nrm=None):
    a, b = V(a), V(b); n = nrm or V((0, 0, 1)); return leaf([a, a.lerp(b, .55), b], [w, w * .95, w * .7], t, n, 0, pal, ink)

# ------------------------------------------------------------------ the whole tower
def build(p):
    lv, d, H, P, G = p.lv, p.d, p.H, p.P, p.G; ST = 'own'; rough = lv == 0; q = p.q; tag('foot')
    rg = random.Random(50 + lv)
    # ---- the footing: broken slate, two steps
    for z0, z1, r0, r1, pal, k in ((0, .055, FOOT, FOOT - .012, 'fur', 1.4), (.05, .115, FOOT - .07, FOOT - .10, 'ownD', 1.1)):
        T(loft([[polar(az(i)) * r + UP * z for i in range(6)] for z, r in ((z0 - (.03 if z0 == 0 else 0), r0), (z1 - .014, r0), (z1, r1))], (True, True), 0), pal, k)
    for i in range(6):
        for u in (.3, .7): a, b = polar(az(i)) * (FOOT - .012), polar(az(i + 1)) * (FOOT - .012); m = a.lerp(b, u + rg.uniform(-.1, .1)); rib([(m + UP * .057, UP), (m * .90 + UP * .057, UP)], .008, 'joint')
    # ---- the shaft
    tag('wall')
    prof = [(.0, .600), (.09, .500), (.22, .405), (.44, .345), (.74, .310), (1., .315)] if not rough else [(.0, .55), (.10, .465), (.28, .395), (.56, .355), (1., .350)]
    MT = p.MT = Tw([q(.09 + t * (H - .09), r) for t, r in prof])
    if rough:
        zs = H * .52; MT.skin(ST, 1.5, z1=zs); band(MT, zs, .030, .022, 'wood', .9)
        t = p.UT = Tw([q(z, MT.at(z)[0] - .012) for z in (zs - .02, mix(zs, H, .5), H + .02)]); t.skin('wood', 1.3); tag('bit')
        for i in range(6):
            for u in (.2, .4, .6, .8): rib([(t.p(i, u, zs + .04, .005), t.nrm(i, H)), (t.p(i, u + rg.uniform(-.02, .02), H - .02, .005), t.nrm(i, H))], .008, 'ink', ends=(1, .5))
            T(tube([t.v(i, zs) + polar(az(i)) * .004, t.v(i, H) + polar(az(i)) * .004], [.034, .030], 5, 2, smooth=0), 'leather', .8)      # corner posts, and a brace across every side
            a, b = (t.p(i, .06, zs + .05, .016), t.p(i, .94, H - .10, .016)) if i % 2 else (t.p(i, .94, zs + .05, .016), t.p(i, .06, H - .10, .016)); plank(a, b, .026, .5, 'leather', .7, t.nrm(i, H * .8))
        quoins(MT, (.24, .42, .58), .1, 'ownD', 4)
    else:
        MT.skin(ST, 1.5); tag('bit')
        if lv < 3: quoins(MT, [.30 + .19 * k for k in range(int((H - .45) / .19))], .1, 'ownD' if lv == 1 else ST, 4 + lv)
    tag('bit')
    for i in range(6):       # a few joints a side
        for k in range(2): z = mix(.22, H * (.86 if not rough else .46), (k + rg.uniform(.2, .8)) / 2); u = rg.uniform(.05, .35); stones(MT, i, [(z, u, u + rg.uniform(.35, .55))], i * 7 + k + lv, .012)
    # ---- the gallery on its long brackets, dagged cloth round it, the battlements
    tag('gallery'); o = p.ax(H); GR = p.GR = .500 if not rough else .49
    g = p.GT = Tw([(H - .15, .315, o.x, o.y), (H - .01, GR - .02, o.x, o.y), (H + .02, GR, o.x, o.y), (P, GR + .012, o.x, o.y)])
    g.skin(ST if not rough else 'wood', 1.3)
    if not rough: lip((o.x, o.y), H + .005, GR + .008, .024); lip((o.x, o.y), P - .008, GR + .012, .016, 'metal' if lv > 1 else ST, .6)
    else: lip((o.x, o.y), H + .01, GR + .008, .024, 'leather'); lip((o.x, o.y), P, GR + .006, .022, 'leather')
    tag('bit')
    for i in range(12):
        if i % 2 == 0 and lv >= 2: continue
        a = pi * i / 6; corbel((o.x, o.y), a, H - .34 if i % 2 == 0 else H - .28, H - .005, .325 if i % 2 == 0 else .28, GR * (1 if i % 2 == 0 else .866) - .015, .036, ST if not rough else 'leather')
    if rough:
        for i in range(6):
            for u in (.27, .73): roundshield(g.p(i, u, mix(H, P, .46), .022), g.nrm(i, P), .070)
    else: tag('valance'); valance((o.x, o.y), H + .035, GR + .006, .20 + .012 * lv, 3, lv, gone=())
    c = (o.x, o.y)
    if not rough: tag('merlon'); battle(c, P - .01, GR + .008, 12, .066, .17 if lv < 4 else .19, .030, ST, 'metal' if lv >= 4 else None)
    # ---- the gate, on the front keel; an oriel hangs on the back one
    tag('gate'); hw, y0, hz, rz = (.150, -.700, .40, .56) if not rough else (.128, -.655, .36, .47)
    hallwalls(0, y0, -.30, hw, hz, rz, ST if not rough else 'wood', 1.2, z0=.05); tag('gatebit'); M = p.GM = frame((0, y0 - .001, .06), UP, (0, -1, 0)); dw, dh = (.098, .40) if not rough else (.082, .335)
    dec(M, lancet(dw + .030, dh + .045), 'ink' if rough else 'metal', .006); dec(M, lancet(dw, dh), 'ink', .012); tag('bars')
    if rough:
        dec(M, lancet(dw - .010, dh - .022), 'leather', .016)
        for x in (-.03, .03): dec(M, [(x - .005, 0), (x + .005, 0), (x + .005, dh * .72), (x - .005, dh * .72)], 'ink', .020)
        for z in (.07, .20): dec(M, [(-dw + .01, z), (dw - .01, z), (dw - .01, z + .022), (-dw + .01, z + .022)], 'iron', .022)
    else:
        for x in (-.052, 0, .052): dec(M, [(x - .008, 0), (x + .008, 0), (x + .008, dh * (.92 if x == 0 else .66)), (x - .008, dh * (.92 if x == 0 else .66))], 'metal', .018)
        for z in (.09, .19): dec(M, [(-dw + .01, z), (dw - .01, z), (dw - .01, z + .013), (-dw + .01, z + .013)], 'metal', .020)
    tag('gatehat'); gr = hroof(0, y0, -.26, hz - .03, rz + (.17 if not rough else .08), hw + .055, ov=.02, prow=(.09, 0), rise=(.10, .0), nt=4, pal='field' if not rough else 'wood', ink=1.2)
    tiles(gr(1), [(.35, .5), (.62, .4)]); tiles(gr(-1), [(.3, .42), (.6, .55)])
    if not rough: crest(gr, 4 if lv < 4 else 5, .11 + .012 * lv, .024)
    tag('gatebit'); box((0, y0 - .035, .03), (.30, .10, .05), 'ownD', .7)
    for s in (-1, 1):        # its torches
        b = V((s * .273, -.77, .806)); a = V((s * (hw + .01), y0 + .05, .60)) if False else V((s * hw, y0 + .03, b.z - .32)); tag('torch'); T(tube([a, V((s * .25, -.765, b.z - .30)), b - UP * .15], [.012, .013, .012], 5, 5), 'iron', .6); T(loft([ring(b + UP * z, r, None, 6) for z, r in ((-.19, .012), (-.10, .022), (-.04, .040), (-.005, .044))], (True, True), 0), 'iron' if lv < 2 else 'metal', .7)
        p.T.append(b)
        if lv >= 4: tag('gatebit'); T(loft([[V((s * hw + x, y0 + y, z)) for x, y in ((-w, -w), (w, -w), (w, w), (-w, w))] for z, w in ((.05, .036), (.45, .028), (.46, .038), (.50, .038), (.70, .001))], (True, True), 0), 'metal', .7)
    if lv >= 2:
        z = .92; r = .125; b = p.MT.v(3, z) + V((0, .055, 0)); tag('oriel'); t = Tw([(z - .42, .012, b.x, b.y - .05), (z - .06, r * .92, b.x, b.y), (z, r, b.x, b.y), (z + .23, r * .98, b.x, b.y)]); t.skin(ST, 1.1); lip((b.x, b.y), z - .01, r, .018)
        for i in (2, 3): window(t.M(i, .5, z + .05), .026, .13, False)
        turh = roof([(z + .215, r * 1.55, b.x, b.y), (z + .30, r * .95, b.x, b.y - .01), (z + .56 + .02 * lv, 0, b.x, b.y - .035)], ink=1.1, lip=.03, under=.05); edges(turh, z + .22, z + .42, .012, k=2); finial(turh.v(0, z + .555 + .02 * lv), .10, .011, 0)
    else:
        tag('gatebit')
        for k in range(3): box((-.10 + .19 * (k % 2), .565 + .02 * k, .10 + (.0 if k < 2 else .15)), (.17, .16, .15), 'wood', .8, .3 * k - .2, (.96, .96))
    # ---- windows and joints of light
    tag('slit')
    W = lambda i, u, z, w=.046, h=.23: window(MT.M(i, u, z), w, h, False, None if lv < 2 else 'metal')
    if rough:
        for i in (0, 3): dec(MT.M(i, .5, .40), lancet(.045, .15), 'ink', .008); dec(MT.M(i, .5, .405), lancet(.026, .115), 'glow', .012, .9)
        for i in (0, 2, 3, 5): dec(p.UT.M(i, .5, .86), [(-.045, 0), (.045, 0), (.045, .085), (-.045, .085)], 'ink', .024); dec(p.UT.M(i, .5, .865), [(-.030, .008), (.030, .008), (.030, .065), (-.030, .065)], 'glow', .028, .9)
    elif lv == 1:
        for i in (0, 1, 3, 4): W(i, .5, .34)
        for i in (2, 5): W(i, .5, .62); W(i, .5, .98, .040, .18)
    else:
        for i in (0, 1, 3, 4): W(i, .5, .34)
        for i in (2, 5): W(i, .5, .40); W(i, .5, .94)
    # ---- the corners: buttresses, then turrets, then whole towers
    CI = (1, 2, 4, 5); p.CT = {}
    if lv in (1, 2):
        for i in CI:
            tag('butt%d' % i); a = az(i); d_ = polar(a); s = d_.cross(UP); rs = []; top = H - .32 if lv == 1 else H - .36
            for t, L, w in ((0, .20, .080), (.12, .135, .066), (.55, .085, .056), (.72, .070, .050), (.74, .100, .064), (.80, .095, .060), (1., .012, .012)): z = .10 + (top - .10) * t; b = MT.v(i, z); rs.append([b - s * w - d_ * .06, b - s * w + d_ * L * .72, b + d_ * L, b + s * w + d_ * L * .72, b + s * w - d_ * .06])
            T(loft(rs, (True, True), 0), ST, 1.1)
            if lv == 2: z = .10 + (top - .10) * .72; b = MT.v(i, z); leaf([b + d_ * .105 - UP * .03, b + d_ * .125 + UP * .03, b + d_ * .10 + UP * .12], [.034, .030, 0], .5, d_, 0, 'metal', .6)
    if lv == 2:
        for n, i in enumerate(CI):
            tag('ct%d' % i); a = az(i); c_ = o + polar(a) * (GR - .045); dz = (.10, .20, .13, .17)[n]; z1 = P + dz; r = .108
            t = Tw([(H - .36, .012, c_.x - polar(a).x * .12, c_.y - polar(a).y * .12), (H - .06, r, c_.x, c_.y), (z1, r * .97, c_.x, c_.y)]); t.skin(ST, 1.1); p.CT[i] = t; lip((c_.x, c_.y), H - .05, r, .016)
            for f in (i - 1, i % 6): dec(t.M(f % 6, .5, H + .09), lancet(.020, .11), 'glow', .007, .9)
            t.hat = turret((c_.x, c_.y), H, z1, r, .60 + .05 * (n % 2), polar(a) * .05 + SIDE * .02, ST, eave=1.5, name='ct%d' % i); t.z1 = z1
    if lv >= 3:
        k = lv - 3
        for n, i in enumerate(CI):
            tag('ct%d' % i); a = az(i); e = polar(a); z1 = H + ((.02, .24, .12, .18), (.02, .42, .16, .34), (.05, .46, .20, .38), (.09, .54, .26, .46))[k][n]; r0 = .215; r = .118
            A = lambda z, rr: (lambda b: (z, rr, b.x, b.y))(p.ax(z) * .8 + e * mix(.530, .425, sm(0, .75, z / H)) + e.cross(UP) * (.020 * S(z * 3.1 + n)))
            t = Tw([A(.05, r0), A(.15, .175), A(.34, .138), A(.80, .120), A(z1 - .1, r), A(z1, r)]); t.skin(ST, 1.3); p.CT[i] = t; t.z1 = z1
            tag('ctb%d' % i); band(t, .52, .020, .014, 'metal' if lv >= 5 else ST, .7); band(t, 1.05, .018, .014, 'metal' if lv >= 4 else ST, .7)
            for f, zz in (((i - 1, .40), (i, .40), (i + 2, 1.0)) if lv < 6 else ((i - 1, .34), (i, .34), (i + 2, 1.0))): window(t.M(f % 6, .5, zz), .032, .20, False)
            for f in range(6): z = rg.uniform(.60, .95); stones(t, f, [(z, .1, .8)] + ([(rg.uniform(.18, .30), .3, .95)] if f % 2 else []), f + 20 * n, .010)
            tag('ct%d' % i); x = A(z1, r); t.hat = turret(x[2:], H, z1, r, .56 + .05 * k + .08 * (n % 2), e * .055 + SIDE * .025, ST, eave=1.42, spike=.13 if lv < 5 else .17, name='ct%d' % i)
            if lv >= 5: capsnow(t.hat, t.hat.top - .004, z1 + .36, z1 + .27, n + 3, 1, off=.012); pennant(t.hat.v(0, t.hat.top) + UP * .13, .40 + .04 * (n % 2), .072, WIND if n % 2 == 0 else SIDE, .06, .04, 9)
            tag('banner%d' % i)
            for f in ((i - 1) % 6, i % 6) if i in (1, 4) or lv >= 6 else (): hang(t, f, .5, z1 - .15, .052, (.42, .50, .56, .86)[k], .02, .018, (2, 6), ink=.8)
        if lv >= 4:          # arches that carry the second storey
            for n, i in enumerate(CI):
                tag('fly%d' % i); a = p.CT[i].v(i, p.CT[i].z1 - .02); b = o + polar(az(i)) * .22 + UP * (P + .50); a = a - polar(az(i)) * .10; leaf([a, a.lerp(b, .35) + UP * .15, a.lerp(b, .7) + UP * .15, b], [.040, .032, .030, .034], .8, polar(az(i)).cross(UP), 6, ST, .9)
    # ---- the hero corners and the faces beside them: banners, the side's shield
    if lv:
        for i, u in ((0, .40), (1, .60), (3, .40), (4, .60)): tag('bannerm%d' % i); hang(MT, i, u, H - .20, .085, (.50, .58, .60, .62, .64, .66)[lv - 1], .05, .028, (4, 6))
        if lv >= 2:
            for i in (2, 5): tag('bannerm%d' % i); hang(MT, i, .5, H - .20, .085, .44 if lv < 4 else .56, .05, .028, (3, 6))
        if lv >= 3: tag('shield'); shieldon(frame(V((0, y0 - .045, rz + .14)), UP + V((0, .18, 0)), (0, -1, 0)), 1 if lv < 5 else 2, .42)
        if lv >= 5:
            for i in (1, 4): tag('shield%d' % i); t = p.CT[i]; e = polar(az(i)); z = t.z1 - .27; shieldon(frame(t.v(i, z) + e * .045, UP + e * .10, e), 2, .50)
    # ---- the roofs
    co = 'field'
    if rough:
        tag('post'); u = p.ax(P)
        for i in range(6): a = V((c[0], c[1], P)) + polar(az(i)) * .39; T(tube([a, a + UP * .24], [.026, .024], 5, 2), 'leather', .7)
        T(tube([V((c[0], c[1], P)), V((c[0], c[1], P + .5))], [.035, .03], 5, 2), 'leather', .6)
        tag('roof'); z = P + .19; e = p.ax(p.tip); R1 = p.R1 = roof([(z, .575, c[0], c[1]), (z + .16, .375, c[0], c[1]), (z + .38, .18, mix(c[0], e.x, .3), mix(c[1], e.y, .3)), (p.tip, .012, e.x, e.y)], ink=1.5, lip=.03, under=.07)
        tag('roofbit')
        for i in range(6): tw_tiles(R1, i, [(.33, z + .30, z + .06), (.68, z + .24, z + .04)], .009)
        for i in (0, 3, 5): M = R1.surf(i); a, b = .45, z + .15; raw([M(a + x, b + y)[0] + M(a, b)[1] * .012 for x, y in ((-.14, -.05), (.12, -.07), (.15, .05), (-.10, .07))], [(0, 1, 2, 3)], 'lining', .5, 0., M(a, b)[1])      # a patch
        valance(c, z + .005, .567, .10, 4, 3); horns(R1, z, p.tip - .1, .016, .06, .05, 'leather')
    elif lv == 1:
        tag('roof'); z = P + .01; e = p.ax(p.tip); R1 = p.R1 = roof([(z, .435, *c), (z + .19, .290, *c), (z + .52, .140, mix(c[0], e.x, .4), mix(c[1], e.y, .4)), (p.tip, .014, e.x, e.y)], ink=1.6, lip=.03, under=.05)
        tag('roofbit'); horns(R1, z, z + .72, .019, .035, .06)
        for i in range(6): tw_tiles(R1, i, [(.35, z + .36, z + .14), (.68, z + .28, z + .06)], .009)
        for i in (0, 3): dormer(R1, i, .5, z + .10, .055, .17)
    else:
        tag('roof'); z = P + .01; R0 = p.R0 = roof([(z, .435, *c), (z + .12, .325, *c), (z + .29, .245, *c)], ink=1.4, lip=.03, under=.05); tag('roofbit'); horns(R0, z, z + .27, .016, .03, .05, k=2)
        for i in range(6): tw_tiles(R0, i, [(.35, z + .20, z + .05), (.68, z + .24, z + .09)], .009)
        # the lantern: all light between black, then its hat or a second battlement
        two = lv >= 4; zD = p.zD = P + (.50 if not two else .56 + .02 * (lv - 4)); r = .225 if not two else .235; A = lambda zz, rr: p.q(zz, rr)
        tag('drum'); D = p.DT = Tw([A(P + .16, r + .012), A(zD, r - .012)]); D.skin(ST, 1.2); tag('drumbit')
        for i in range(6): window(D.M(i, .5, P + .285), .058, .20 if not two else .235, False)
        for i in range(6): leaf([D.v(i, P + .24) + polar(az(i)) * .03, D.v(i, mix(P + .24, zD, .7)) + polar(az(i)) * .045, D.v(i, zD - .01) + polar(az(i)) * .06], [.022, .020, .026], .8, polar(az(i)), 0, ST if lv < 5 else 'metal', .7)
        e = p.ax(zD); c2 = (e.x, e.y)
        if two:
            tag('drum'); Tw([(zD - .05, .235, *c2), (zD + .02, .315, *c2), (zD + .095, .32, *c2)]).skin(ST, 1.1); lip(c2, zD + .025, .32, .020); tag('merlon2'); battle(c2, zD + .09, .318, 12, .042, .12, .022, ST, 'metal'); zE = zD + .10; Rh = .295
            tag('drumbit'); valance(c2, zD + .03, .323, .10, 2, 9)
        else: tag('drum'); lip(c2, zD - .005, .245, .020); zE = zD; Rh = .375
        tag('hat'); L = p.tip - zE; e = p.ax(p.tip); m = p.ax(zE + L * .45); R1 = p.R1 = roof([(zE, Rh, *c2), (zE + L * .16, Rh * .66, *c2), (zE + L * .46, Rh * .34, m.x, m.y), (p.tip, .016, e.x, e.y)], ink=1.6, lip=.03, under=.06); p.zE = zE
        tag('hatbit'); horns(R1, zE, zE + L * .72, .017, .05 if not two else .02, .09 if not two else .05)
        for i in range(6): tw_tiles(R1, i, [(.38, zE + L * .34, zE + L * .10), (.68, zE + L * .24, zE + L * .05)], .009)
        if lv >= 5: capsnow(R1, p.tip - .01, zE + L * .50, zE + L * .36, 5, 1, off=.014)
        if lv >= 6:          # the crown
            tag('crown'); n = 12
            for i in range(n): a = 2 * pi * i / n; d_ = polar(a); big = i % 2 == 0; b = V((*c2, zD + .10)) + d_ * (.335 if big else .30); h = .66 if big else .42; leaf([b - UP * .03, b + d_ * .075 + UP * h * .36, b + d_ * .085 + UP * h * .66, b + d_ * .005 + UP * h], [.034, .060 if big else .044, .040 if big else .03, 0], .30, d_, 5, 'metal', .9)
            lip(c2, zD + .10, .345, .030)
    # ---- the claw that holds nothing: the crystal floats in it
    tag('claw'); s = CRY[lv]; e = V((p.ax(p.tip).x, p.ax(p.tip).y, 0)); mt = 'leather' if rough else 'metal'; g0 = p.tip - .03; gc = p.gem = V((e.x, e.y, G)); r = .34 * s
    T(loft([ring(e + UP * (g0 + z), rr, None, 6) for z, rr in ((-.05, .024 + .012 * s), (.0, .040 + .05 * s), (.028, .040 + .055 * s), (.05, .02))], (True, True), 0), mt, .8)
    n = 4 if lv < 4 else 6
    for i in range(n):
        d_ = polar(HERO[0] + 2 * pi * (i + .5) / n); b = e + UP * g0; top = G + r * (.10 + .07 * lv); leaf([b + d_ * .03, b + d_ * r * .85 + UP * .03, e + d_ * r * 1.42 + UP * mix(g0, top, .55), e + d_ * r * 1.22 + UP * top], [.020, .020 + .018 * s, .018 + .014 * s, 0], .7, d_ - UP * .2, 6, mt, .8)
    if rough: tag('claw'); f = V((c[0], c[1], P)) + polar(2.2) * .50; flagpole(f, .62, .34, .075, SIDE, .013, False)
    # ---- what lies about while it is young
    if lv < 3:
        tag('foot')
        for i, a in enumerate((.95, 2.2, 3.4, 4.6, 5.6)[:5 - lv]): b = polar(a) * .665 + UP * .10; hook_ = [leaf([b + polar(a + .5 * j) * .02, b + polar(a + .6 * j) * .05 + UP * .07, b + polar(a + .5 * j) * .10 + UP * (.11 - .01 * j * j)], [.016, .020, 0], .4, polar(a), 0, 'leaf', .5) for j in (-2, -1, 0, 1, 2)]
    tag('')

# ------------------------------------------------------------------ breaking it
def volume(me): bm = bmesh.new(); bm.from_mesh(me); v = abs(bm.calc_volume(signed=True)); bm.free(); return v
def leaks(me):
    n = {}
    for q in me.polygons:
        for e in q.edge_keys: n[e] = n.get(e, 0) + 1
    return sum(1 for v in n.values() if v != 2)
def cutter(rings, pal, ink=.8):
    g = F.g; F.g = 'cut'; o = T(loft(rings, (True, True), 0), pal, ink); F.groups.pop('cut'); F.new.remove(o); F.g = g; return o
def brick(M, r, h, dp, seed, step=.075):
    """The outline of a breach in a wall: stairs of broken courses, extruded through the wall (space M: x along, z up, -y out)."""
    rg = random.Random(seed); n = max(3, int(round(2 * h / step))); L, R = [], []; st = 2 * h / n
    for j in range(n): z0 = -h + j * st; w = r * max(.30, math.sqrt(max(0, 1 - ((z0 + st / 2) / h) ** 2))); a, b = w * rg.uniform(.72, 1.15), w * rg.uniform(.72, 1.15); L += [(-a, z0), (-a, z0 + st)]; R += [(b, z0), (b, z0 + st)]
    P = R + L[::-1]; P = [(x + .12 * z, z + .10 * x) for x, z in P]; return [[M @ V((x, y, z)) for x, z in P] for y in (-.30, dp)]
def rag(M, a, b, dp, seed, n=5):
    """The outline of a hole in planks and tiles: some boards broken off higher, some lower, pointed where they split."""
    rg = random.Random(seed); T_, B_ = [], []; w = 2 * a / n
    for i in range(n):
        k = math.sqrt(1 - ((i + .5) / n * 2 - 1) ** 2 * .8); t, u = b * k * rg.uniform(.72, 1.12), -b * k * rg.uniform(.72, 1.12); x = -a + i * w; T_ += [(x + .002, t), (x + w * rg.uniform(.3, .7), t + rg.uniform(.15, .30) * b), (x + w - .002, t - .10 * b * rg.random())]; B_ += [(x + .002, u), (x + w * rg.uniform(.3, .7), u - rg.uniform(.10, .25) * b), (x + w - .002, u + .10 * b * rg.random())]
    P = [(x + .10 * z, z) for x, z in B_ + T_[::-1]]; return [[M @ V((x, y, z)) for x, z in P] for y in (-.25, dp)]
def crag(c, r, h, seed, step=.085, n=9, tilt=(0, 0)):
    """A solid bite with a stepped, crooked surface: what is left under it are broken courses."""
    rg = random.Random(seed); R = Euler((tilt[0], tilt[1], 0)).to_matrix(); c = V(c); m = max(3, int(round(2 * h / step))); st = 2 * h / m; rs = []; f = [rg.uniform(.85, 1.12) for _ in range(n)]
    for j in range(m):
        z = -h + j * st; w = r * max(.35, math.sqrt(max(0, 1 - ((z + st / 2) / h) ** 2))); g = [w * q * rg.uniform(.86, 1.12) for q in f]
        for zz in (z, z + st): rs.append([c + R @ V((g[i] * C(2 * pi * i / n), g[i] * S(2 * pi * i / n), zz)) for i in range(n)])
    return rs
def inside(tree, q):
    n = 0; p = V(q); d = V((.317, .211, .925))
    for _ in range(40):
        h = tree.ray_cast(p, d)
        if h[0] is None: break
        n += 1; p = h[0] + d * 1e-5
    return n % 2 == 1
SOLID = ('wall', 'gallery', 'gate', 'gatehat', 'ct', 'roof', 'hat', 'drum', 'oriel', 'butt', 'foot', 'fly', 'crown')
THIN = ('roofbit', 'hatbit', 'drumbit', 'bit', 'slit', 'crack', 'merlon', 'valance', 'gatebit', 'bars', 'banner', 'ctb', 'shield')
def park(*but):
    """Blender's cutting slows down with every object in the scene: only what is being cut stands in it."""
    C_ = bpy.context.scene.collection
    for o in list(C_.objects):
        if o not in but: C_.objects.unlink(o)
    for o in but:
        if o.name not in C_.objects: C_.objects.link(o)
def bite(rings, pal, tags=SOLID, ink=.8):
    """Takes the cutter's shape out of every solid part whose name starts with one of tags, and what is drawn on them there goes with it."""
    co = cutter(rings, pal, ink); bm = bmesh.new(); bm.from_mesh(co.data); tree = BVHTree.FromBMesh(bm); bm.free(); lo = V([min(v.co[k] for v in co.data.vertices) for k in range(3)]); hi = V([max(v.co[k] for v in co.data.vertices) for k in range(3)]); hole = volume(co.data); bpy.context.view_layer.update()
    for o in parts():
        t = o['tag']; vs = [v.co for v in o.data.vertices]
        if t in ('claw', 'post', 'torch', 'rubble', 'char', 'keep') or not vs or any(min(v[k] for v in vs) > hi[k] or max(v[k] for v in vs) < lo[k] for k in range(3)): continue
        size = (V([max(v[k] for v in vs) for k in range(3)]) - V([min(v[k] for v in vs) for k in range(3)])).length
        if size < .30 or t.startswith(THIN) or leaks(o.data):
            if not t.startswith(tags) and not t.startswith(THIN): continue
            k = sum(inside(tree, v) for v in vs[::max(1, len(vs) // 24)]) / len(vs[::max(1, len(vs) // 24)])
            if k > .34 or inside(tree, sum(vs, V()) / len(vs)): drop(o)
            continue
        if not t.startswith(tags): continue
        was = o.data.copy(); full = volume(was)
        for k, solver in enumerate(('EXACT', 'MANIFOLD', 'EXACT', 'FLOAT')):
            if k == 0: park(o, co)
            if k: o.data = was.copy(); co.data.transform(Matrix.Translation((.0013 * k, -.0009 * k, .0017 * k)))
            md = o.modifiers.new('cut', 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.object = co; md.solver = solver; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='cut'); left = volume(o.data)
            if full - hole - 1e-3 < left < full + 1e-3 and (left > 1e-6 or full < hole): break
        else: print('  a bad cut:', t, round(full, 4), round(hole, 4), round(left, 4)); o.data = was
        o['cut'] = 1
        for q in ('freev',):
            if q in o: del o[q]
        if len(o.data.polygons) < 4: drop(o)
        else: sharpen(o, 28)
    bpy.data.objects.remove(co, do_unlink=True)
def islands(o):
    up = list(range(len(o.data.vertices)))
    def root(i):
        while up[i] != i: up[i] = up[up[i]]; i = up[i]
        return i
    for e in o.data.edges: up[root(e.vertices[0])] = root(e.vertices[1])
    out = {}
    for i in up: out.setdefault(root(i), set()).add(i)
    return list(out.values())
def tidy():
    """Nothing hangs in the air: neither what a bite cut loose, nor what was fixed to a wall that is gone."""
    for o in parts():
        if not o.get('cut'): continue
        L = islands(o)
        if len(L) < 2: continue
        co = [v.co for v in o.data.vertices]; lo = min(c.z for c in co); box = lambda q: (V([max(co[i][k] for i in q) for k in range(3)]) - V([min(co[i][k] for i in q) for k in range(3)])).length; best = max(L, key=box); gone = set()
        for q in L:
            if q is not best and not (min(co[i].z for i in q) < lo + .03 and box(q) > .15): gone |= q
        if gone:
            bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in gone], context='VERTS'); bm.to_mesh(o.data); bm.free()
    vs, fs = [], []
    for o in parts(*SOLID):
        if len(o.data.vertices) > 60 or o['tag'].startswith(('wall', 'gallery', 'ct', 'gate', 'foot', 'drum', 'butt')): b = len(vs); vs += [v.co.copy() for v in o.data.vertices]; fs += [[b + i for i in q.vertices] for q in o.data.polygons]
    tree = BVHTree.FromPolygons(vs, fs)
    for o in parts(*THIN):
        if o['tag'].startswith(('valance', 'banner', 'gatebit', 'shield')): continue
        c = [v.co for v in o.data.vertices]; m = sum(c, V()) / len(c)
        if min(tree.find_nearest(v)[3] for v in c[::2]) > .02 or tree.find_nearest(m)[3] > .09: drop(o)
def remove(*tags):
    if not tags: return
    for o in parts(*tags): drop(o)
def tilt(tags, pivot, ang, axis, shift=(0, 0, 0)):
    M = Matrix.Translation(V(pivot) + V(shift)) @ Matrix.Rotation(ang, 4, V(axis)) @ Matrix.Translation(-V(pivot))
    for o in parts(*tags): o.data.transform(M); o.data.update()
    return M
def ragged(tags, z, seed, h=.10):
    """A cloth torn off at about z: its lower points go up to a jagged line."""
    rg = random.Random(seed)
    for o in parts(*tags):
        for v in o.data.vertices:
            k = z + h * (rg.random() if False else abs(S(v.co.x * 61 + v.co.y * 47)))
            if v.co.z < k: v.co.z = k + (v.co.z - k) * .04
        o.data.update()
def rubble(n, rg, r0, r1, big, spread=.62, pal=('own', 'own', 'stone', 'ownD')):
    tag('rubble')
    for i in range(n):
        a = HERO[i % 2] + rg.gauss(.25, spread) if i % 5 else rg.uniform(-pi, pi)
        if abs((a + pi) % (2 * pi) - pi) < .30: a += .6
        s = rg.uniform(.45, 1.) * big; r = rg.uniform(r0, r1); chunk(polar(a) * r + UP * (s * .22 + (.055 if r < FOOT - .03 else 0)), s, rg.randrange(9999), pal[i % len(pal)], .9)
def char(a, b, w=.026, w2=.012): tag('char'); return T(tube([a, V(a).lerp(V(b), .5) + V((.006, -.004, .0)), b], [w, w * .9, w2], 5, 3, smooth=0), 'leather', .9)
def lay(fn, at, rot):
    """Something drawn upright, then thrown down."""
    n = len(F.new); fn()
    for o in F.new[n:]: o.data.transform(Matrix.Translation(V(at)) @ Euler(rot).to_matrix().to_4x4()); o.data.update()
def hathole(tw, i, u, z, a, b, seed, tags, dp=.10, raft=True):
    """A hole in a roof: black, two charred rafters across it."""
    M = tw.M(i, u, z); bite(rag(M, a, b, dp, seed), 'ink', tags, .7); tag('char')
    if raft:
        for k in (-.42, .35): p0, p1 = M @ V((k * a, .018, b * .98)), M @ V((k * a * 1.25, .012, -b * .98)); T(tube([p0, p1], [.012, .014], 4, 2, smooth=0), 'leather', .6)
def breach(tw, i, u, z, r, h, seed, dp=.16, tags=('wall', 'ct', 'butt', 'drum')):
    """A hole through a wall: a stepped rim of raw stone, black inside."""
    M = tw.M(i, u, z); bite(brick(M, r * 1.28, h * 1.24, .035, seed), 'stone', tags, .9); bite(brick(M, r, h, dp, seed + 5), 'ink', tags, .7)
    rg = random.Random(seed)
    tag('rubble')
    for k in range(3): x = rg.uniform(-.8, .8) * r; chunk(M @ V((x, -.012, -h * 1.05)), rg.uniform(.05, .08), seed * 9 + k, 'own', .7)
def cracks(tw, i, u, z0, z1, seed, w=.018):
    rg = random.Random(seed); tag('crack'); n = max(3, int((z0 - z1) / .10)); P = []
    for k in range(n + 1): u = clamp(u + rg.uniform(-.13, .13) + (.05 if k % 2 else -.05), .04, .96); P.append((u, mix(z0, z1, k / n)))
    crack(tw, i, P, w)
    for k in range(1, n, 2): s = rg.choice((-1, 1)); crack(tw, i, [P[k], (clamp(P[k][0] + s * .14, .02, .98), P[k][1] - .05), (clamp(P[k][0] + s * .20, .02, .98), P[k][1] - .13)], w * .7)

def hurt(p):
    lv, d, H, P, G = p.lv, p.d, p.H, p.P, p.G; rg = random.Random(7 + lv); fires, smokes = [], []; gem = p.gem.copy(); MT, GT, R1 = p.MT, p.GT, p.R1; two = lv >= 2; ctw = lv >= 3; c = p.ax(P)
    p.lean = None
    if d == 0: return fires, smokes, gem
    near = lambda o, w: min(abs((math.atan2(m.x, -m.y) - a + pi) % (2 * pi) - pi) for a in HERO) < w if (m := sum((v.co for v in o.data.vertices), V()) / len(o.data.vertices)) else False
    hero = ((0, 1), (3, 4))        # the corners the camera sees, and the face before each
    # what is loose goes first
    for k, o in enumerate(parts('merlon')):
        if o['tag'] == 'merlon' and near(o, (0, .42, .8, 1.15, 1.5)[d]) or o['tag'] == 'merlon2' and (k * 7) % 10 < d * 2.6: drop(o)
    for k, (i, j) in enumerate(hero):
        for f, u in ((i, .30), (j, .70)):
            cracks(MT, f, u, H - .16, .50, lv * 5 + k + f, .022 + .003 * d); cracks(MT, f, 1 - u, .62, .14, lv * 5 + k + 20 + f, .018 + .003 * d)
        if ctw:
            cracks(p.CT[j], (i, j)[k], .4, p.CT[j].z1 - .62, .62 if d == 1 else .34, lv * 7 + k, .013 + .002 * d)
    if d == 2: ragged(('bannerm', 'banner1', 'banner4'), H - .46, lv, .14)
    if d >= 3: ragged(('banner',), H - .38, lv + 2, .14)
    if d >= 2: ragged(('valance',), H - .04, lv + 4, .08); remove('shield1', 'shield4')
    if d == 4: remove('banner', 'shield')
    # ---- the roofs
    if d < 4:
        for k, (i, j) in enumerate(hero):
            if two:
                L = p.tip - p.zE; w = 1.2 if lv < 4 else 1.
                for f, u, q in ((i, .5, 1.), (j, .45, .8)): hathole(R1, f, u, p.zE + L * (.26 if f == i else .20), (0, .085, .110, .125)[d] * w * q, (0, .16, .20, .23)[d] * q, lv * 10 + k * 2 + f, ('hat',))
                for f, u in ((i, .40), (j, .60)): hathole(p.R0, f, u, P + .125, (0, .075, .115, .15)[d], (0, .075, .095, .11)[d], lv * 10 + k + f + 3, ('roof',)) if f == i or d > 1 else None
            else:
                zr = P + (.28 if lv else .38)
                for f, u, q in ((i, .42, 1.), (j, .55, .8)): hathole(R1, f, u, zr if f == i else zr - .06, (0, .115, .15, .17)[d] * q, (0, .16, .20, .24)[d] * q, lv * 10 + k * 2 + f, ('roof',))
                if d > 1:        # and its eave torn off at the corner, so that one sees in under it
                    hathole(R1, (i + 5) % 6, .5, zr - .04, .10, .13, lv * 10 + k + 5, ('roof',)); q = R1.v(j, R1.q[0][0]); e = polar(az(j)); w = (.17, .23)[d - 2]
                    bite(crag(q - e * .02 + UP * .03, w, w * 1.05, lv + 60 + k, .06, 7), 'ink', ('roof',), .8)
                    for o in parts('rubble', 'char'): pass
    # ---- the corners
    if two:
        for k, (_, i) in enumerate(hero):
            t = p.CT[i]; e = polar(az(i)); hc = V((t.at(t.z1)[1], t.at(t.z1)[2], t.z1 + .06))
            if d == 1:
                hathole(t.hat, i % 6, .5, t.z1 + .055 + .17, .065, .11, lv + i, ('ct%dhat' % i,), .07, False); tilt(('ct%dhat' % i,), hc, .46, EYE * (-1 if k else 1) + e * .2, (0, 0, -.02))
            else:
                remove('ct%dhat' % i, 'fly%d' % i, 'ctb%d' % i if d > 3 else 'nothing'); zc = t.z1 - (0, 0, .02, .46, .80)[d] * (1 if ctw else .35)
                x, y = t.at(max(zc, .1))[1:]; bite(crag((x, y, zc + .36), .30, .34, lv * 3 + i, tilt=(.30 * e.y, -.30 * e.x)), 'stone', ('ct%d' % i,)); x, y = t.at(zc - .1)[1:]
                bite([ring((x, y, z), t.at(z)[0] * .66, None, 6, phase=.5) for z in (zc - .16, zc + .5)], 'ink', ('ct%d' % i,), .6)
                if ctw and d >= 3: breach(t, (i - 1) % 6, .5, .62 if d == 3 else .42, .055, .12, lv + i + 60, .10, ('ct%d' % i,))
        for k, i in enumerate((2, 5)):
            t = p.CT[i]; hc = V((t.at(t.z1)[1], t.at(t.z1)[2], t.z1 + .06)); e = polar(az(i))
            if d == 2: tilt(('ct%dhat' % i,), hc, .22, EYE * (1 if k else -1), (0, 0, -.015)); hathole(t.hat, i % 6, .5, t.z1 + .2, .05, .08, lv + i, ('ct%dhat' % i,), .07, False)
            elif d >= 3:
                zc = t.z1 - (0 if d == 3 else .30 if ctw else .1); x, y = t.at(zc)[1:]
                if d == 3: tilt(('ct%dhat' % i,), hc, .42, EYE * (1 if k else -1), (0, 0, -.05)); hathole(t.hat, i % 6, .5, t.z1 + .2, .065, .10, lv + i, ('ct%dhat' % i,), .07, False)
                else: remove('ct%dhat' % i, 'fly%d' % i, 'ctb%d' % i); bite(crag((x, y, zc + .36), .30, .34, lv * 3 + i, tilt=(.25, .2)), 'stone', ('ct%d' % i,)); bite([ring((x, y, z), .08, None, 6) for z in (zc - .14, zc + .5)], 'ink', ('ct%d' % i,), .6)
    # ---- the gallery and the wall
    if d >= 2:
        if d == 4: remove('valance')
        for k, (i, j) in enumerate(hero):
            r = (0, 0, .15, .23, .30)[d]; q = GT.v(j, P); b = V((q.x, q.y, 0)).normalized()
            bite(crag(q + UP * .02 + b * .03, r, r * (.95 if d == 2 else 1.15), lv * 3 + k + 9, .075), 'stone', ('gallery', 'bit', 'merlon', 'valance', 'banner') + (('wall',) if d > 2 else ()))
            for f, u in ((i, .42), (j, .58)): breach(MT, f, u, .76 if f == i else .60, (0, 0, .075, .100, .12)[d], (0, 0, .13, .18, .24)[d], 31 + lv + k * 3 + f, .16, ('wall', 'butt')) if f == i or d > 2 else None
            smokes.append(V((c.x, c.y, 0)) + polar(HERO[k]) * .40 + UP * (P + .18))
        if lv == 0:
            tag('char')
            for i in (0, 1, 3, 4):
                for u in (.3, .7): a = GT.p(i, u, H + .02, .0); plank(a, a + GT.nrm(i, P) * .07 - UP * .17, .024, .4, 'wood', .7, GT.nrm(i, P))
    if d >= 3:
        remove('bars'); y0 = -.70 if lv else -.655; bite(brick(frame((.02, y0 - .02, .24), UP, (0, -1, 0)), .125, .23, .16, 50 + lv, .09), 'ink', ('gate',), .8); hathole_ = hroofhole(p, lv); tag('char')
        for s, x, r_ in ((-1, -.17, .5), (1, .15, -.7)): lay(lambda: T(loft([[V((x_ * w, y, z)) for x_, z in ((-1, -.012), (1, -.012), (1, .012), (-1, .012))] for y, w in ((-.15, .045), (.0, .055), (.13, .030))], (True, True), 0), 'leather', .8), (x, -.86, .03), (.10, .12, r_))
        smokes.append(V((0, -.72, .55)))
    # ---- 40 %: the spire leans, sideways as the camera sees it
    if d == 3:
        zt = P + (.02 if lv < 2 else .16); piv = V((*p.ax(zt).xy, zt)); ang = .27; M = tilt(('hat', 'drum', 'merlon2', 'crown', 'claw') + (('roof', 'post') if not two else ()) , piv, ang, EYE, (0, 0, -.03)); gem = M @ gem; p.lean = [round(EYE.x, 4), round(EYE.z, 4), round(-EYE.y, 4), ang]
        for o in parts('char'):      # the rafters in its holes go with it
            if two and min(v.co.z for v in o.data.vertices) > zt + .12 or not two and min(v.co.z for v in o.data.vertices) > P + .05: o.data.transform(M); o.data.update()
        for k in (0, 1): fires.append((V((c.x, c.y, 0)) + polar(HERO[k] + .35) * .38 + UP * (P + .09), .8)); fires.append((MT.p((0, 3)[k], .42, .70, .0), .6))
    # ---- 20 %: rafters, torn walls, all of it leaning
    if d == 4:
        remove('roof', 'hat', 'drum', 'post', 'crown', 'claw', 'merlon2', 'fly'); zt = P + (.50 if lv < 2 else .62 + .035 * lv); u = V((c.x, c.y, 0)); top = u + UP * zt + SIDE * .05
        char(u + UP * (P - .1), top + UP * .09, .050, .026)
        for i in range(9):
            a = az(i) * 6 / 9 + .15; f = (1., .52, .82, .42, 1., .60, .9, .48, .74)[i]; b = u + UP * (P + .01) + polar(a) * .44; char(b, b.lerp(top, f) + UP * .10 * S(f * pi), .030, .018)
        for i, f0, f1 in ((0, .36, .40), (3, .36, .42), (4, .60, .62), (1, .30, .36)): a, b = az(i) + .15 - .4, az(i) + .15 + .5; q = lambda a, f: (u + UP * (P + .01) + polar(a) * .44).lerp(top, f) + UP * .10 * S(f * pi); char(q(a, f0), q(b, f1), .020, .014)
        tag('rag')
        for a, w in ((.50, .26), (3.45, .28), (5.2, .22)):      # rags of the roof still on them
            q = lambda t, f: (u + UP * (P + .015) + polar(a + t) * .455).lerp(top, f) + UP * (.10 * S(f * pi) + .012); vs = [q(-w, .02), q(w, .02), q(w * .9, .26), q(w * .35, .20), q(.05, .52), q(-w * .4, .30), q(-w * .8, .42)]
            raw(vs + [sum(vs, V()) / 7 - polar(a) * .01], [(7, i, (i + 1) % 7) for i in range(7)], 'team', 1., .2, polar(a) + UP)
        for k, (i, j) in enumerate(hero):
            q = MT.v(j, H - .10); b = V((q.x, q.y, 0)).normalized(); bite(crag(q + b * .16 + UP * .12, .30, .46, 70 + lv + k, .085), 'stone', ('wall', 'gallery', 'bit', 'merlon', 'valance', 'banner', 'slit')); q2 = q - b * .10
            bite(crag(q2 + b * .10 + UP * .02, .17, .30, 75 + lv + k, .085, 7), 'ink', ('wall', 'gallery'), .6)
            fires.append((q - b * .06 - UP * .02, 1.25)); fires.append((V((c.x, c.y, 0)) + polar(HERO[k] - .9) * .40 + UP * (P + .02), .9)); fires.append((MT.p(i, .5, .62), .8))
        for k, i in enumerate((2, 5)): q = GT.p(i, .5, P); bite(crag(q + UP * .10, .20, .24, 90 + lv + k), 'stone', ('gallery', 'wall', 'merlon', 'bit'))
        fires.append((u + UP * (P + .06), 1.5)); remove('slit', 'torch', 'drumbit'); p.T = []; gem = top + UP * (.09 + .34 * 1.55 * CRY[lv] * .9 + .06); smokes.append(top.copy())
    tidy()
    if d == 4:
        lean = lambda v: v + SIDE * .055 * max(0, v.z - .30) if v.z > .30 else v
        for o in parts():
            if o['tag'] != 'foot': warp(o, lean)
        fires = [(lean(a), s) for a, s in fires]; smokes = [lean(a) for a in smokes]; gem = lean(gem)
    rubble((0, 9, 16, 26, 38)[d], rg, .74, (0, .88, .94, .99, 1.03)[d], (0, .12, .145, .165, .18)[d])
    if d >= 2 and two:         # the hats that fell off lie at the foot
        for k, (_, i) in enumerate(hero):
            a = HERO[k] + (.30 if d < 4 else -.42); tag('rubble')
            def fallen(): t = roof([(0, .21, 0, 0), (.12, .13, 0, 0), (.30, .06, .01, 0), (.52, 0, .03, .02)], ink=1.1, lip=.03, under=.05); edges(t, .005, .32, .013, k=2)
            lay(fallen, polar(a) * .86 + UP * .13, (1.70, .25, a + .9 + k * .3))
    if d >= 3:
        tag('rubble')
        for k in range(5): a = HERO[k % 2] + rg.uniform(-.7, .7); b = polar(a) * rg.uniform(.74, .92) + UP * .06; e = polar(a + rg.uniform(-1.2, 1.2)); T(tube([b - e * .16, b + e * .17 + UP * rg.uniform(.02, .16)], [.022, .016], 4, 2, smooth=0), 'leather', .8)
    return fires, smokes, gem
def hroofhole(p, lv):
    """The gate's own roof, stove in on both sides."""
    for s in (-1, 1):
        q = V((s * .10, -.52, .56 if lv else .46)); M = frame(q, V((-s * .55, 0, .83)), V((s * .83, 0, .55))); bite(rag(M, .095, .11, .05, 80 + lv + s), 'ink', ('gatehat',), .7)

def ruin(p):
    """d5: a stump, the gate's arch, and a heap of its own stones."""
    lv, H = p.lv, p.H; rg = random.Random(90 + lv); cut = .56 + .022 * lv; MT = p.MT
    for o in parts():
        if not o['tag'].startswith(('foot', 'wall', 'gate', 'ct', 'butt')) or o['tag'].endswith('hat') and o['tag'] != 'gatehat' or o['tag'].startswith(('ctb', 'gatebit')): drop(o)
        elif not o['tag'].startswith(('wall', 'ct', 'butt', 'gate')) and min(v.co.z for v in o.data.vertices) > cut: drop(o)
        elif min(v.co.z for v in o.data.vertices) > cut + .12: drop(o)
    keepers = ('wall', 'ct', 'butt', 'gate', 'gatehat')
    slab_ = lambda z, r: [ring((0, 0, zz), r, None, 8) for zz in (z, z + 3)]
    bite(slab_(cut + .42, 1.3), 'stone', keepers)
    for i in range(6): a = az(i) + .35; bite(crag(polar(a) * .40 + UP * (cut + .50 + .13 * S(i * 2.4)), .33, .50, 100 + i + lv, .085), 'stone', keepers)
    bite(crag((0, 0, cut + .42), .30, .62, 120 + lv, .085), 'ink', keepers, .6)
    bite(crag((.02, -.62, .64), .17, .24, 130 + lv, .08), 'stone', ('gate', 'gatehat'))
    tidy()
    tag('rubble'); n = 40 + 3 * lv
    for i in range(n):
        a = rg.uniform(-pi, pi); r = .98 * math.sqrt(rg.random()); s = rg.uniform(.11, .235); z = max(.03, (cut - .06) * (1 - r / .92)) + rg.uniform(-.03, .06); chunk(polar(a) * r + UP * z, s, 500 + i, ('own', 'own', 'stone', 'ownD')[i % 4], .9)
    for i in range(8): a = rg.uniform(-pi, pi); b = polar(a) * rg.uniform(.15, .60) + UP * .32; e = polar(a + rg.uniform(-.9, .9)) * rg.uniform(.10, .34) + UP * rg.uniform(.16, .42); char(b, b + e, .030, .016)
    k0 = .80 + .05 * lv
    for i, (a, r, z, s, rx) in enumerate(((HERO[0] + .10, .60, .24, 1.0, 1.15), (HERO[1] + .10, .58, .24, 1.0, 1.15), (HERO[0] + 1.5, .72, .16, .62, 1.6), (HERO[1] + 1.4, .72, .16, .62, 1.6))):
        s *= k0; tag('roof')
        def fallen(): t = roof([(0, .33 * s, 0, 0), (.15 * s, .22 * s, 0, 0), (.38 * s, .10 * s, .01, 0), (.68 * s, 0, .05 * s, .02)], ink=1.3, lip=.03, under=.05); hathole(t, 5 if i % 2 else 0, .5, .16 * s, .07 * s, .10 * s, 140 + i, ('roof',), .06, False) if s > .6 and False else None; tag('rubble'); horns(t, 0, .45 * s, .016, .02, .03) if lv else None; tag('roof')
        lay(fallen, polar(a) * r + UP * z, (rx, .22, a + .55 + i * .5))
    tag('rag'); a = HERO[0] - .55
    for a in (HERO[0] - .62, HERO[1] - .62): b = polar(a) * .66 + UP * .30; e = polar(a); s = e.cross(UP); T(tube([b - e * .1 - UP * .15, b + UP * .30 + e * .05], [.014, .011], 5, 2), 'leather', .6); raw([b + UP * .28 + e * .05, b + UP * .10 + e * .02, b + UP * .06 + s * .13 + e * .05, b + UP * .15 + s * .10 + e * .05, b + UP * .17 + s * .22 + e * .06, b + UP * .27 + s * .16 + e * .06], [(0, 1, 2, 3), (0, 3, 4, 5)], 'team', .9, [0, 0, .5, .4, .7, .5], e)
    p.T = []
    return [(polar(HERO[0] - .6) * .42 + UP * cut * .72, 1.1), (polar(HERO[1] - .6) * .42 + UP * cut * .72, 1.1), (UP * cut * .85, 1.3)], [UP * cut, polar(HERO[0]) * .46 + UP * .34, polar(HERO[1]) * .46 + UP * .34], UP * .33

# ------------------------------------------------------------------ the files
OUTD = os.path.join(ink.OUT, 'towers')
def pal_of(lv): return {'own': list(OWN[lv]), 'ownD': [RAW[lv][0] if lv else '#94704c', RAW[lv][1], RAW[lv][2]], 'stone': list(RAW[lv]), 'wood': ['#a8703f', '#6b4128', '#2a1920'], 'flesh': ['#ff9a34', '#e0501c', '#7a1a14']}
def shadows(objs, path):
    """What the sun sees of a state, as InkBuilding._sun draws it; laid a little deeper, for a tower's picture is three times as coarse as a building's."""
    U = InkBuilding.__new__(InkBuilding); g = dict(F.groups); F.groups.clear(); F.groups['base'] = objs; im, box = U._sun(); F.groups.clear(); F.groups.update(g)
    im = np.where(im > 0, np.maximum(1, im.astype(int) - int(math.ceil(.11 / (1.2 * box[3]) * 254))), 0).astype(np.uint8); U._png(path, im); return box
def make(lv, only=None):
    F_ = Forge(20 + lv); meta = {'level': lv, 'wall': round(WALL[lv] * K, 2), 'gem': round(GEM[lv] * K, 3), 'tier': 0 if lv < 2 else 2, 'palette': pal_of(lv), 'states': []}; t0 = time.time()
    for d in range(6):
        if only is not None and d != only: continue
        F.g = 'd%d' % d; F.new.clear(); TAG[:] = ['', 0]; p = Plan(lv, d); build(p); fires, smokes, gem = ruin(p) if d == 5 else hurt(p); tag(''); park()
        G = lambda q, *s: [round(q.x * K, 3), round(q.z * K, 3), round(-q.y * K, 3)] + [round(x, 2) for x in s]; n = F.tris([F.g])
        meta['states'].append({'torches': [G(q) for q in p.T], 'fires': [G(q, s) for q, s in fires], 'smokes': [G(q) for q in smokes], 'gem': G(gem), 'tris': n}); meta['states'][-1].update({'lean': p.lean} if getattr(p, 'lean', None) else {}); print('INK TOWER', lv, 'state', d, 'tris', n, 'parts', len(F.groups[F.g]), '%.0f s' % (time.time() - t0), flush=True)
    park(*[o for os_ in F.groups.values() for o in os_]); F.bake(1 if ink.QUICK else 14, .001 if ink.QUICK else .3, {g: [g] for g in F.groups}); os.makedirs(os.path.join(OUTD, 'meta'), exist_ok=True); os.makedirs(os.path.join(OUTD, 'sun'), exist_ok=True); out = []
    for g in list(F.groups):
        objs = F.groups[g]
        if not ink.QUICK:
            for o in objs: o.data.transform(Matrix.Diagonal((K, K, K, 1))); o.data.update()
            meta['states'][int(g[1])]['sun'] = shadows(objs, os.path.join(OUTD, 'sun', 'tower_%d_%s.png' % (lv, g)))
        out.append((g, join(objs, g)))
    if ink.QUICK:
        for g, o in out:
            o.name = o.data.name = 'base'; o.data.transform(Matrix.Translation((0, 0, -.165))); f = os.path.join(OUTD, 't%d%s.glb' % (lv, g)); export([o], f, False); pack(f); o.name = 'x'
            json.dump({'id': 'x', 'shape': '#', 'top': GEM[lv], 'tier': meta['tier'], 'element': 'Light', 'palette': meta['palette'], 'sun': [0, .95, 0, 4.7]}, open(os.path.join(OUTD, 'meta', 't%d%s.json' % (lv, g)), 'w'))
        return
    f = os.path.join(OUTD, 'tower_%d.glb' % lv); export([o for _, o in out], f, False); pack(f, suns=sorted(glob.glob(os.path.join(OUTD, 'sun', 'tower_%d' % lv + '_d?.png')))); import_file(f); json.dump(meta, open(os.path.join(OUTD, 'meta', 'tower_%d.json' % lv), 'w'), indent=1); print('INK TOWER', lv, 'bytes', os.path.getsize(f), '%.0f s' % (time.time() - t0))
def join(objs, name):
    for o in objs:
        for k in ('freev', 'free', 'tag', 'cut', 'bone'):
            if k in o: del o[k]
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in objs]; bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.name = o.data.name = name; o.data.validate(clean_customdata=False); return o

def bits():
    """What the game draws by itself round every tower, each in its own space (y up in the game): battle_tower.gd ink_bits()."""
    Forge(3); g = lambda n: (setattr(F, 'g', n), F.new.clear())
    ph = .3; hexr = lambda z, r, n=6: [V((r * C(2 * pi * i / n + ph), r * S(2 * pi * i / n + ph), z)) for i in range(n)]
    g('crystal'); T(loft([hexr(-.34, .0001), hexr(-.06, .235), hexr(.10, .25), hexr(.34, .0001)], (False, False), 0), 'glow', 2.)
    g('shard'); T(loft([hexr(-.34, .0001, 4), hexr(.06, .24, 4), hexr(.34, .0001, 4)], (False, False), 0), 'glow', 1.6)
    g('ring'); n = 24
    T(loft([[V((C(2 * pi * i / n), S(2 * pi * i / n), 0)) * r + UP * z for r, z in ((.62 - .033 * k, 0), (.62, .025 * k), (.62 + .033 * k, 0), (.62, -.025 * k))] for i, k in ((j, 1.9 if j % 6 == 0 else 1.) for j in range(n))], closed=True, smooth=0), 'metal', 1.)
    g('stud'); T(loft([hexr(-.10, .15, 4), hexr(.0, .19, 4), hexr(.20, .0001, 4)], (True, False), 0), 'metal', 1.1)
    g('stone'); chunk((0, 0, 0), 1.75, 5, 'glow', 1.2, 1.0)
    g('flame')
    for a, r, L, w in ((.3, .0, .98, .17), (2.2, .09, .62, .11), (4.0, .09, .72, .12), (5.4, .08, .52, .09)): d_ = polar(a); flame(UP * -.45 + d_ * r, UP + d_ * .12, d_.cross(UP), L, w, d_, spl=7, ink=1.2)
    for lv in (5, 6):          # the element that has taken the tower grows round its spire: space the crystal's place, in the model's metres
        P = WALL[lv] + .17; z = P + .56 + .02 * (lv - 4) + .10 - GEM[lv]
        for e in ELEMENTS:
            g('E_%s_%d' % (e, lv)); n0 = len(F.new); (b_crown(e, .30) if lv == 5 else (b_crown(e, .36), b_spire(e, 2, .16)))
            for o in F.new[n0:]: o.data.transform(Matrix.Translation((0, 0, z)) if lv == 5 else Matrix.Translation((0, 0, z))); o.data.update()
    F.bake(1, .001, {q: [q] for q in F.groups}); os.makedirs(OUTD, exist_ok=True); out = []
    for q in list(F.groups):
        if q[0] == 'E':
            for o in F.groups[q]: o.data.transform(Matrix.Diagonal((K, K, K, 1))); o.data.update()
        print('BIT', q, F.tris([q])); out.append(join(F.groups[q], q))
    f = os.path.join(OUTD, 'bits.glb'); export(out, f, False); pack(f); import_file(f)

if __name__ == '__main__':
    for a in sys.argv[1:]:
        if a == 'bits': bits()
        else: make(int(a.split('.')[0]), int(a.split('.')[1]) if '.' in a else None)
