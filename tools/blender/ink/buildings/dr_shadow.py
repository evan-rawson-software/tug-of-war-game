"""Kobold Burrow, Ink Legend: everything that was ever missed, in one heap. The Kobold's own stuffed sack, as big as a house, squats on a mound of earth and rubble full of round doors with old coins for lids; its hood is pulled over the
front one like a porch, the stuffed tip flops over the third mound, and out of nearly every hole something looks back (Bronze, spawner of four Kobolds)."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_dragonkin_ink import *
from race_orcbeasts_ink import hoop
from ink_build import *
U = InkBuilding('dr_shadow', ground='dirt'); U.use('base')
for o in F.new: keep(o, 9)
U.palette(skin=('#6e4a86', '#452c5c', '#1e112b'), dirt=('#a8836e', '#6e5152', '#33232e'), stone=('#d9b88e', '#977160', '#442f39'), own=('#ffeb8c', '#ffdf6c', '#f0c552'), ownD=('#7e5b52', '#4f3740', '#241722'), clothD=('#4a2c62', '#2f1a44', '#190c28'), cloth=('#a888a8', '#735a80', '#3a2a4a'), wood=('#a9744c', '#6c4634', '#2d1b1f'), hide=('#dcbf98', '#a98468', '#54383a'))
EYE, NIGHT = 'own', 'clothD'; SD = (-1, 1)
U.door = V((.575, -.83, 0)); U.guard = .66; U.door_r = .10
def curve(P, n=41): r = spline([V(p) for p in P], n); return lambda t: (lambda q: r[min(n - 2, int(q))].lerp(r[min(n - 2, int(q)) + 1], q - min(n - 2, int(q))))(clamp(t) * (n - 1))
# ------------------------------------------------------------------ the mound: three heaps grown together
def heap_(cx, cy, rx, ry, prof_, n=15, seed=1, p=3., pal='ownD', ink=1.4):
    rg = random.Random(seed); J = [rg.uniform(-1, 1) for _ in range(n)]; rs = []
    for z, k in prof_: rs.append([V((cx + q.x * (1 + .05 * J[i] * (z > 0)), cy + q.y * (1 + .05 * J[(i + 4) % n] * (z > 0)), max(0, z + (.035 * rg.uniform(-1, 1) if z else 0)))) for i, q in enumerate(ring((0, 0, 0), rx * k, ry * k, n, p, phase=.1))])
    return keep(T(loft(rs, (True, True), 0), pal, ink), 2.8)
M1 = heap_(-.49, .50, .92, .43, ((0, 1.03), (.17, 1.0), (.34, .90), (.50, .68), (.60, .40)), 17, 3)
M2 = heap_(.0, -.36, .43, .44, ((0, 1.03), (.18, 1.0), (.38, .90), (.54, .66), (.62, .30)), 13, 5, 2.6)
M3 = heap_(1.07, -.47, .385, .43, ((0, 1.05), (.18, 1.0), (.36, .88), (.50, .66), (.60, .34)), 13, 8, 2.6)
M4 = heap_(.52, -.28, .26, .24, ((0, 1.05), (.16, .95), (.28, .6), (.32, .3)), 9, 9, 2.4)
HEAPS = [M1, M2, M3, M4]; nm = D.near(HEAPS)
for i, (x, y, dx, dy, L, w, z) in enumerate(((-1.42, .10, -.4, -1, .24, .17, .0), (-.98, .02, .2, -1, .20, .16, .0), (-1.45, .90, -1, .5, .28, .17, .0), (.40, .92, .8, .6, .30, .20, .0), (.44, .30, 1, -.4, .32, .18, .05), (1.42, -.08, 1, .8, .26, .17, .0), (.66, -.06, 0, 1, .22, .18, .0), (-.55, .95, 0, 1, .20, .22, .0), (1.30, -.40, .6, -.4, .22, .16, .42), (1.28, -.72, .5, -.6, .18, .13, .34))):
    slab((x, y, z - .02), (-dx * .35, -dy * .35, 1), L, w, w * .8, (dx, dy, 0), 40 + i, 'stone', 1., .62)

# ------------------------------------------------------------------ round doors
def door(p, face, r, lid=None, eyes=1., look=0., rim='stone', roll=0.):
    """A hole at the mound's surface near p, looking toward `face`. lid: None, 'shut' or 'ajar' (rolled aside, + to the right). eyes: how wide open (0: nobody at home)."""
    f = V(face).normalized(); q, _ = nm(V(p) + f * .1); M = frame(q + f * .025, UP + f * .0, f); N = 11
    A = [2 * pi * i / N + .2 for i in range(N)]; W_ = [1 + .05 * S(i * 2.7 + r * 40) for i in range(N)]
    keep(T(loft([[M @ V((C(a) * r * k * w, y, S(a) * r * k * w)) for k, y in ((1.0, .10), (.98, -.045), (1.26, -.050), (1.34, .10))] for a, w in zip(A, W_)], closed=True, smooth=0), rim, 1.), 2.2)
    dec(M, [(C(a) * r * 1.02 * w, S(a) * r * 1.02 * w) for a, w in zip(A, W_)], NIGHT, .004)
    raw([M @ V((C(a) * r * k * w, -.007, S(a) * r * k * w + (0 if k > .9 else -r * .16))) for k in (1.02, .70) for a, w in zip(A, W_)], [(i, (i + 1) % N, N + (i + 1) % N, N + i) for i in range(N)], 'ink', 0., 0., f)
    if eyes and lid != 'shut':
        for s in SD:
            c = V((s * r * .34 + look * r * .12, 0, -r * .06 + s * r * .03)); R = r * .27; E8 = [2 * pi * (i + .5) / 8 for i in range(8)]
            dec(M, [(c.x + C(a) * R * 1.22, c.z + S(a) * R * 1.22) for a in E8], 'ink', .012); keep(dec(M, [(c.x + C(a) * R, c.z + S(a) * R * eyes) for a in E8], EYE, .016), 9); k = .55 * R * min(1, eyes); dec(M, [(c.x + look * R * .35 - R * .18, c.z), (c.x + look * R * .35, c.z - k), (c.x + look * R * .35 + R * .18, c.z), (c.x + look * R * .35, c.z + k)], 'ink', .020)
            if eyes < 1: leaf([M @ V((c.x - R * 1.3, -.020, c.z + R * (.62 - s * .25))), M @ V((c.x + R * 1.3, -.020, c.z + R * (.62 + s * .25)))], [R * .30, R * .30], .3, f, 0, 'ownD', .4)
    n1 = len(F.new)
    if lid == 'shut': coin(M @ V((0, -.035, 0)), f + UP * .04, r * 1.02, UP + (M.to_3x3() @ XX) * .25, ink=1.)
    elif lid: s = 1 if lid == 'ajar' else -1; coin(M @ V((s * r * 1.12, -.085, -r * .04)), f + (M.to_3x3() @ XX) * s * .55 + UP * .1, r * 1.04, UP + (M.to_3x3() @ XX) * .4 * s, ink=1.)
    if lid: keep(F.new[n1:], 1.2)
    return M
door((-.05, -.80, .27), (0, -1, .06), .205, None, 1.); coin((.235, -.905, .195), (-.45, -1, .16), .185, (.5, 0, 1), ink=1.); keep(F.new[-2:], 2)
raw([V((S(a) * .425, -.775, max(.02, C(a) * .72))) for a in [mix(-1.62, 1.62, i / 12) for i in range(13)]], [tuple(range(13))], 'ink', 0., 0., (0, -1, 0))
door((-1.12, .06, .25), (-.12, -1, .12), .155, 'shut')
door((-.24, .07, .25), (.1, -1, .1), .11, None, .8)
door((-1.42, .52, .27), (-1, .0, .12), .16, None, 1., .6)
door((-.95, .94, .26), (-.1, 1, .12), .165, None, 1., -.5); door((-.12, .94, .27), (.1, 1, .12), .165, 'other', .7); door((.42, .55, .24), (1, .1, .12), .14, None, .75)
door((1.05, -.92, .30), (.05, -1, .14), .170, None, 1., -.7); door((1.45, -.48, .28), (1, .05, .14), .150, 'ajar', .8); door((1.05, -.03, .27), (0, 1, .12), .155, 'shut')

# ------------------------------------------------------------------ the sack
SC_ = V((-.48, .50, .66)); LUMP = [((-1.30, .30, .66), .22, .07), ((.30, .22, .70), .24, .075), ((-.72, .02, .88), .22, .055), ((-.12, .04, .60), .20, .045), ((-.95, .95, .80), .24, .06), ((.05, .92, .86), .22, .06), ((-.20, .30, 1.08), .20, .05)]
SK = [((-.47, .50, .34), .60, .34, .34), ((-.47, .50, .42), .80, .45, .45), ((-.46, .50, .57), .885, .49, .48), ((-.47, .50, .75), .83, .465, .45), ((-.51, .50, .91), .64, .39, .38), ((-.57, .49, 1.02), .40, .28, .27), ((-.61, .48, 1.13), .21, .17, .165)]
def lumpy(p):
    for c, r, h in LUMP: d = (p - V(c)).length; p = p + (p - SC_).normalized() * h * max(0, 1 - d / (r * 1.7))
    return p
sa = keep(T(loft([[lumpy(q) for q in kr(c, rx, yf, yb, 0, 18, .15, 2.2)] for c, rx, yf, yb in SK], smooth=30), 'skin', 1.7), 3.5); ns = D.near([sa])
def rope(pts, w=.030, pal='leather'):
    P = [ns(p) for p in pts]; return keep(T(loft([[p + n * .004 + UP * w, p + n * w * 1.5, p + n * .004 - UP * w] for p, n in P], closed=True, smooth=30), pal, .9), 2)
rope([V((-.50 + S(a) * 1.2, .5 - C(a) * .8, .83 - .10 * C(a - .6))) for a in [2 * pi * i / 18 for i in range(18)]])
NK = Matrix.Translation((-.62, .478, 1.165)) @ Matrix.Rotation(.20, 4, 'X') @ Matrix.Rotation(-.22, 4, 'Y')
with D.At(NK):
    hoop((0, 0, 0), XX * .225, YY * .180, .045, .040, 11, 'leather', 1.)
    for s in SD: leaf([(s * .03, -.21, .0), (s * .10, -.27, -.05), (s * .13, -.27, -.19 - .05 * s)], [.022, .026, .012], .6, (0, -1, .1), 0, 'leather', .7)
def mouth(u, v): a = 2 * pi * u; w = 1 + .13 * C(a * 5 + .6) * v; r = mix(.20, .375, v ** .8) * w; return NK @ V((S(a) * r, -C(a) * r * .86, .01 + .20 * v + .035 * C(a * 5 + .6) * v))
keep(sheet(mouth, 15, 2, .018, 'skin', 'ink', 1.5, 40, closed=True, ref=tuple(NK @ V((0, 0, .5)))), 3)
with D.At(NK): T(loft([ring((0, 0, z), r, r * .86, 9) for z, r in ((.06, .20), (.13, .27))], smooth=0), 'ink', 0)
for a, z0, z1 in ((-.5, 1.10, .84), (.25, 1.10, .93), (.9, 1.09, .80), (1.9, 1.10, .88), (2.8, 1.10, .84), (3.7, 1.10, .90), (4.7, 1.10, .84)):       # folds that run down from the rope
    rib([(p + n * .010, n) for p, n in [ns(V((-.60 + S(a) * k, .49 - C(a) * k * .75, z - .09))) for z, k in [(mix(z0, z1, t / 5), mix(.45, 1., t / 5)) for t in range(6)]]], .016, 'ink', ends=(1, 0))

# patches, sewn on with great stitches
def patch(nf, c, d, w, h, roll, pal, ref):
    p0, n = nf(V(c)); X_ = n.cross(V(d)).normalized(); Y_ = X_.cross(n).normalized(); X_, Y_ = X_ * C(roll) + Y_ * S(roll), Y_ * C(roll) - X_ * S(roll)
    def g(u, v): q, m = nf(p0 + X_ * (u - .5) * w * (1 + .12 * v) + Y_ * (v - .5) * h * (1 - .10 * u) + n * .02); return q + m * .022
    keep(sheet(g, 3, 3, .012, pal, pal, 1., 40, ref=ref), 2.)
    for u, v, a in ((.25, 0, 1), (.7, 0, 1), (.2, 1, 1), (.75, 1, 1), (0, .3, 0), (0, .75, 0), (1, .35, 0), (1, .8, 0)): q, m = nf(g(u, v)); t = Y_ if a else X_; detail(leaf([q - t * .045 + m * .022, q + m * .034, q + t * .045 + m * .022], [.007, .014, .007], .6, m, 0, 'mark', 0, 0))
patch(ns, (-1.02, -.2, .78), UP, .30, .26, .25, 'cloth', tuple(SC_)); n1 = len(F.new); patch(ns, (.25, 1.2, .74), UP, .30, .26, -.3, 'cloth', tuple(SC_)); detail(F.new[n1:]); patch(ns, (.20, .35, 1.0), UP, .24, .22, .5, 'hide', tuple(SC_))

# ------------------------------------------------------------------ what it could not close over
def helmet(M):
    with D.At(M):
        T(loft([kr((0, 0, z), rx, yf, yb, k, 10) for z, rx, yf, yb, k in ((-.09, .118, .13, .12, .01), (.0, .125, .14, .13, .015), (.08, .105, .115, .11, .015), (.14, .055, .06, .06, .01), (.165, .008, .008, .008, 0))], smooth=30), 'iron', 1.1)
        leaf([(-.085, -.128, -.005), (0, -.160, -.012), (.085, -.128, -.005)], [.012, .017, .012], .4, (0, -1, 0), 0, 'ink', 0); leaf([(0, -.155, -.02), (0, -.140, -.10)], [.012, .012], .4, (0, -1, 0), 0, 'ink', 0)
        keep(leaf([(0, -.11, .11), (0, .01, .20), (0, .14, .14)], [.020, .030, .015], .5, XX, 0, 'metal', .8), 1.5)
def leg_(a, b, r=.030):       # a chair's leg, turned
    a, b = V(a), V(b); T(loft([ring(a.lerp(b, t), r * k, None, 6, 2, (b - a).orthogonal().normalized(), (b - a).cross((b - a).orthogonal()).normalized()) for t, k in ((0, .8), (.30, .7), (.36, 1.3), (.42, .7), (.55, 1.), (.72, 1.5), (.80, .8), (.84, 1.4), (1., 1.3))], smooth=25), 'wood', .9)
def wheel(M, r):
    with D.At(M):
        keep(T(loft([[V((C(a) * r * k, y, S(a) * r * k)) for k, y in ((1, -.022), (1, .022), (.80, .022), (.80, -.022))] for a in [2 * pi * i / 12 for i in range(12)]], closed=True, smooth=0), 'wood', 1.), 4)
        for i in range(3 if r < .3 else 4): a = pi * i / 3 + .3; T(tube([(C(a) * r * .85, 0, S(a) * r * .85), (-C(a) * r * .85, 0, -S(a) * r * .85)], [.017, .017], 4, 2), 'wood', .6)
        T(ball(r * .20, (0, 0, 0), (1, 1.2, 1), 7, 4, 0), 'metal', .7)
def lamp(M):
    with D.At(M):
        T(loft([ring((0, 0, z), r, r, 6) for z, r in ((-.10, .060), (-.075, .075), (-.065, .055))], smooth=0), 'metal', .8); T(loft([ring((0, 0, z), r, r, 6) for z, r in ((-.07, .050), (.0, .062), (.06, .046))], smooth=0), 'glow', .8); T(loft([ring((0, 0, z), r, r, 6) for z, r in ((.055, .055), (.065, .080), (.12, .02), (.15, .012))], smooth=0), 'metal', .8)
        for i in range(3): a = 2 * pi * i / 3 + .4; T(tube([(C(a) * .064, S(a) * .064, -.07), (C(a) * .070, S(a) * .070, .0), (C(a) * .058, S(a) * .058, .06)], [.007] * 3, 3, 3), 'metal', .3)
helmet(NK @ Matrix.Translation((-.24, -.22, .24)) @ Matrix.Rotation(.45, 4, 'Z') @ Matrix.Rotation(-.5, 4, 'Y'))
leg_(NK @ V((.16, .10, .06)), NK @ V((.36, .15, .46))); leg_(NK @ V((-.05, .22, .06)), NK @ V((-.15, .38, .38)), .026)
wheel(NK @ Matrix.Translation((.22, -.17, .24)) @ Matrix.Rotation(-.6, 4, 'Z') @ Matrix.Rotation(-.5, 4, 'X'), .17)
for c, n, r in (((.02, -.30, .25), (.1, -.8, .6), .10), ((-.32, .06, .25), (-.8, .1, .6), .10), ((.30, .10, .26), (.8, .3, .5), .09), ((.05, .27, .25), (.1, .9, .5), .10)): coin(NK @ V(c), NK.to_3x3() @ V(n), r, (.3, .2, 1), ink=.8)
# spilt: down its flank and at its foot
rg = random.Random(6)
def disc(c, n, r): M = frame(c, V((rg.uniform(-1, 1), rg.uniform(-1, 1), .3)), n); on(M, T(loft([ring((0, y, 0), r, r, 8, 2, XX, UP) for y in (.014, -.014)], (True, True), 0), 'metal', .7)); on(M, dec(Matrix(), [(-.26 * r, 0), (0, -.26 * r), (.26 * r, 0), (0, .26 * r)], 'ink', .018))
n1 = len(F.new)
for x, y, z, r in ((-.90, .10, .98, .07), (-.80, .05, .80, .075), (-1.02, .0, .62, .07)): p, n = ns(V((x, y - .1, z))); disc(p + n * .018, n + V((0, 0, .2)), r)
for x, y, r in ((-.83, .055, .065), (-.72, .045, .055), (-.92, .040, .05), (.30, -.94, .055), (.78, -.95, .05), (-.36, -.93, .045)): disc(V((x, y, .022)), (rg.uniform(-.2, .2), -.2, 1), r)
detail(F.new[n1:])

# ------------------------------------------------------------------ the hood over the front door, its tip stuffed with what the sack would not take
HS = [(-1.00, .395, .66, -.06), (-.86, .425, .74, -.01), (-.60, .435, .84, 0), (-.34, .42, .92, 0), (-.10, .36, .96, 0)]            # y, half width, height, how far the brow hangs out
def hood(u, v):
    k = v * (len(HS) - 1); i = min(int(k), len(HS) - 2); q = [mix(a, b, k - i) for a, b in zip(HS[i], HS[i + 1])]; a = (u * 2 - 1) * 1.62; s = S(a); c = max(0, C(a)); j = int(round(u * 14)) % 2
    return V((.0 + s * abs(s) ** .0 * q[1] * (1 + .06 * (1 - c)), q[0] + q[3] * c ** 3, max(.035 + .07 * j * (v < .99), q[2] * c ** .80 + .05 * max(0, 1 - abs(s) * 3.5) + .02 * j * (.3 < c))))
hd = keep(sheet(hood, 14, 4, .022, 'field', 'ink', 1.6, 40, ref=(0, -.4, .2)), 9); hd['freev'] = [0.] * len(hd.data.vertices); nh = D.near([hd])
TQ = [(.0, -.12, .74), (.04, -.04, .97), (.20, -.06, 1.16), (.48, -.20, 1.24), (.74, -.40, 1.14), (.88, -.58, .98), (.91, -.66, .87)]
tp = keep(D.sweep([V(q) for q in TQ], [.34, .285, .225, .175, .135, .085, .045], 'field', (.4, -.4, 1), .10, 10, 1.6, 40, 15), 3.5); nt = D.near([tp])
rim = [hood(i / 14, 0) for i in range(15)]; rs = []
for i, p in enumerate(rim): o_ = V((p.x, 0, p.z - .30)).normalized(); rs.append([p + o_ * .030, p - YY * .030, p - o_ * .022, p + YY * .02])
keep(T(loft(rs, (True, True), 30), 'leather', 1.), 2)
q = curve(TQ); e = q(1.); d = (q(1.) - q(.95)).normalized(); hoop(e, d.orthogonal().normalized() * .055, d.cross(d.orthogonal()).normalized() * .055, .022, .018, 7, 'leather', .7); leaf([e, e + V((.0, -.01, -.07))], [.008, .008], 1, (0, -1, 0), 0, 'leather', .4); keep(coin(e + V((0, -.01, -.15)), (-.1, -1, .25), .10, ink=.9) and F.new[-2], 2)
patch(nh, (-.42, -.45, .72), YY, .24, .24, .2, 'cloth', (0, -.5, .1)); patch(nt, (.52, -.4, 1.5), (1, 0, -.3), .20, .16, .4, 'hide', tuple(q(.55)))
for t, w in ((.30, .9), (.46, .8)): c = q(t); P = [nt(c + V((x * .3, -.25, .22 - .3 * abs(x)))) for x in (-.6, 0, .6)]; leaf([p + n * .008 for p, n in P], [0, .014, 0], .25, (0, -1, 1), 0, 'ink', 0)

# ------------------------------------------------------------------ stolen stove pipes, a ladder of rope, a sign: a coin with a bite out of it
def pipe(P, r, hat=True):
    P = [V(p) for p in P]; keep(T(tube_(P, r), 'iron', 1.), 2)
    for a, b in zip(P, P[1:]): z = (b - a).normalized(); X = z.orthogonal().normalized(); hoop(a.lerp(b, .5), X * r, z.cross(X) * r, .018, .012, 7, 'metal', .6); detail(F.new[-1])
    if hat: T(loft([ring(P[-1] + UP * z, k * r, None, 7) for z, k in ((.05, 1.75), (.065, 1.75), (.13, .15))], smooth=0), 'iron', .9); [beam(P[-1] + V((C(a) * r * .9, S(a) * r * .9, -.01)), P[-1] + V((C(a) * r * .9, S(a) * r * .9, .06)), .008, 'iron', .3, 3) for a in (.5, 2.6, 4.7)]
def tube_(P, r):       # elbows, not bends
    rs = []
    for i, p in enumerate(P):
        a = (p - P[i - 1]).normalized() if i else (P[1] - P[0]).normalized(); b = (P[i + 1] - p).normalized() if i < len(P) - 1 else a; t = (a + b).normalized(); X = (V((0, 1, .01)) - t * V((0, 1, .01)).dot(t)).normalized(); rs.append(ring(p, r, None, 7, 2, t.cross(X), X))
    return loft(rs, smooth=20)
CH1 = [(1.20, -.24, .40), (1.20, -.24, .80), (1.34, -.24, .92), (1.32, -.24, 1.16)]; CH2 = [(.20, .76, .55), (.22, .78, 1.02), (.10, .78, 1.10), (.12, .78, 1.28)]
pipe(CH1, .075); pipe(CH2, .068, False)
f_ = ray([sa, M1], (0, 1, 0), .0); LX = -.56
for s in SD: P = [f_((LX + s * .085 + .015 * S(i * 2), 0, z)) - YY * .035 for i, z in enumerate((.98, .84, .68, .52, .36, .20, .05))]; keep(T(tube(P, [.013] * 7, 4, 7), 'leather', .6), 1.5)
for i, z in enumerate((.86, .72, .58, .44, .30, .16)): a, b = [f_((LX + s * .11, 0, z + .012 * s * (-1) ** i)) - YY * .042 for s in SD]; T(tube([a, b], [.018, .018], 3 if i % 2 else 4, 2), 'wood', .6)
SP = V((-.445, -.875, 0)); keep(T(tube([SP, SP + V((.02, 0, .50)), SP + V((-.01, 0, .98))], [.030, .026, .022], 5, 3), 'wood', .9), 1.5); beam(SP + V((.04, .0, .90)), SP + V((-.20, -.04, .94)), .018, 'wood', .7)
BM = frame(SP + V((-.095, -.045, .72)), (.08, 0, 1), (-.25, -1, .2)); BR_ = .125; ol = []
for i in range(16):
    a = 2 * pi * i / 16; r = BR_
    if i in (1, 2, 3): r *= (.78, .62, .78)[i - 1]
    ol.append((C(a) * r, S(a) * r))
on(BM, keep(T(plate(ol, .040, smooth=20), 'metal', 1.1), 2)); on(BM, dec(Matrix(), [(-.032, -.032), (.032, -.032), (.032, .032), (-.032, .032)], 'ink', .024))
for s in SD: beam(BM @ V((s * .05, 0, .10)), SP + V((-.095 + s * .05, -.03, .92)), .006, 'leather', .3, 3)
# a rib cage's end and a bone or two in the rubble, a lamp by the door
n1 = len(F.new); lamp(Matrix.Translation((.70, -.60, .46)) @ Matrix.Rotation(-.1, 4, 'Y')); wheel(frame((-1.41, .045, .17), (0, .35, 1), (.1, -1, .3)), .15); detail(F.new[-2:]); detail(F.new[n1 + 3:n1 + 6])
for x, y, rx, ry, h, sd in ((.20, .955, .14, .03, .05, 3), (1.44, -.80, .04, .10, .05, 5)): detail(drift(x, y, rx, ry, h, 0, 7, sd))
U.use('worn')
for c, n in (((-.9, -.2, .55), 0), ((.05, 0, 1.0), 0)): p, m = ns(V(c)); arrow(p, m, (0, 0, .3))
P = [ns(V(c)) for c in ((-.30, -.2, .80), (-.24, -.2, .70), (-.30, -.2, .62), (-.22, -.2, .52))]; rib([(p + n * .012, n) for p, n in P], .026, 'ink', ends=(0, 0))
U.use('base')
SM = (lambda p, n: frame(p + n * .03, YY + UP * .3, n))(*nh(V((.08, -.66, 1.2))))
U.kit(beacons={'M': NK @ Matrix.Translation((0, 0, .20)) @ Matrix.Diagonal((.70, .70, .60, 1))}, embers=[{'at': (.70, -.60, .60), 'k': .65}, {'at': V(CH1[-1]) + UP * .12, 'k': .8}, {'at': V(CH2[-1]), 'k': .9}], crowns=[{'at': (.99, -.40, .52), 'r': .18, 'k': .50}], spires={'at': NK @ V((0, 0, .10)), 'r': .30, 'k': .46},
      ridges=[{'pts': [q(t) + UP * r for t, r in ((.12, .24), (.36, .20), (.60, .15))], 'k': .46}, {'pts': [ns(V(c))[0] for c in ((-1.15, .4, 1.1), (.15, .45, 1.1))], 'k': .5}], horns=[{'at': (s * .38, -1.0, .36), 's': s, 'k': .6} for s in SD], sign={'M': SM @ Matrix.Diagonal((.56, .5, .56, 1)), 'on': [hd]}, arcs=[], no_feet=[(0, -.95)])
for g in ('base', 'blade_good', 'W_0'):
    for o in F.groups.get(g, []): warp(o, lambda v: U.home(v, .010 + .146 * sm(.42, .56, v.z)))
for g in F.groups:
    if g[0] == 'E':
        for o in F.groups[g]: keep(o, 9 if 'Storm' in g else 2.)
if os.environ.get('TRIS'):
    for a, i, q in sorted(((sum(len(p.vertices) - 2 for p in o.data.polygons), i, tuple(round(x, 2) for x in o.data.vertices[0].co)) for i, o in enumerate(F.groups['base'])), reverse=True)[:45]: print('INK T', a, i, q)
U.finish(light=1300)
