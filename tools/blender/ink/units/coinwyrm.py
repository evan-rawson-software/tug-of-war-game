"""Coinwyrm, Ink Legend: a rope of coins that bites. What crawls out of Veyra's nest and gets longer with every purse spent: no legs, no wings, a dark cord of a body and lapped along both its sides old cash coins
as big as shields, a square hole in each; most painted in the side's colour, others tarnished black and green in the hollow, silver at the rim, with a few old coppers left between them (it never spends one); the great ones by its neck
lie on thorned silver stars. It slept in the ground on its hoard, and Earth is still on it: stone and moss on brow and fans, jade in the cracks, coins turned to stone. Banners stand down its back, two fans behind its narrow head,
long whiskers, horns swept back, and under the chin the coin it will not let go of. Its tail is where the cord was knotted: a knot, one last coin, three streamers.
Bones: body | s0 .. s9 along the cord (each hangs from body: the clips lay them on a line, serpent.py) | c1 .. c8 _R _L a coin each | head jaw tip fin_R fin_L wh_R wh_L | purse (the coin under the chin) | tass tass2 | lid (over both eyes, inside the skull until it dies) | blaze (light in the ring, nothing at rest)."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_orcs_ink import *
from race_dragonkin_ink import *
from serpent import Rope
import kits
SIDES = ((-1, '_R'), (1, '_L'))
# ------------------------------------------------------------------ the line it lies on at rest, and what sits where on it
REST = [(0, -.52, 2.32), (0, -.24, 2.54), (.08, .06, 2.36), (.17, .10, 1.90), (.14, .28, 1.46), (-.04, .58, 1.34), (-.20, .82, 1.66), (-.18, .92, 2.08), (-.08, 1.06, 2.40)]
ROPE = Rope(REST); LEN = ROPE.L; NB = 10; SB = [.04 + (LEN - .10) * i / (NB - 1) for i in range(NB)]           # the cord's bones
SN = lambda i: {1: 'neck', 2: 'chest'}.get(i, 's%d' % i)        # the cord's bones; two of them have the names by which the game hangs a collar, a badge and a trait on a unit
CR = lambda t: mix(.325, .130, t ** .85)                         # a coin's radius, t: share of the body
CS = []; s_ = .34
while s_ < LEN - .14: r = CR(s_ / LEN); CS.append((s_, r)); s_ += r * 1.22
NC = 8                                                        # so many pairs have bones of their own
core = lambda s: mix(.165, .055, sm(.35 * LEN, LEN, s)) * (.86 + .14 * sm(0, .4, s))
BC = V((0, .10, 1.95)); HC = V((0, -.68, 2.335)); HM = Matrix.Translation(HC) @ Matrix.Rotation(.22, 4, 'X') @ Matrix.Scale(1.42, 4); HP = lambda x, y, z: HM @ V((x, y, z)); HN = lambda *n: (HM.to_3x3() @ V(n)).normalized()
def flank(s, q, r): return ROPE.at(q) @ Matrix.Translation((s * (core(q) * .80 + .050 + .13 * r), 0, .030 * r / .3))      # where a coin's middle is; q: along the body
def bones(B):
    P = {'root': (None, (0, 0, 0)), 'body': ('root', BC)}
    for i, s in enumerate(SB): P[SN(i)] = ('body', ROPE.at(s).to_translation())
    for i, (q, r) in enumerate(CS[:NC]):
        for s, sd in SIDES: P['c%d%s' % (i + 1, sd)] = ('body', flank(s, q, r).to_translation())
    P.update({'head': ('body', ROPE.at(0).to_translation()), 'jaw': ('head', HP(0, .015, -.055)), 'tip': ('head', HP(0, -.47, -.125)), 'lid': ('head', HP(0, -.12, .02)), 'purse': ('body', ROPE.at(.06) @ V((0, 0, -.19))),
              'tass': ('body', ROPE.at(LEN).to_translation()), 'tass2': ('tass', ROPE.at(LEN + .30).to_translation()), 'blaze': ('body', BC)})
    for s, sd in SIDES: P['fin' + sd] = ('body', ROPE.at(.13) @ V((s * .20, 0, .06))); P['wh' + sd] = ('head', HP(s * .064, -.35, .0))
    return {k: (p, tuple(h)) for k, (p, h) in P.items()}
U = InkUnit('coinwyrm', bones, old='gargoyle'); H = U.H
U.rope = dict(rest=ROPE, SB=SB, CS=CS, NC=NC, LEN=LEN, flank=flank)          # for the moves
U.palette(skin=('#7b9287', '#4a5d5a', '#1b2226'), skinD=('#39424a', '#232731', '#111218'), hide=('#f0ddae', '#b8976f', '#574038'), bone=('#f6ead0', '#c3a582', '#5d4440'), own=('#6f9a86', '#3a6157', '#1a2a2e'), brass=('#c98450', '#7c412c', '#361b1e'), iron=('#4a5966', '#2e3a48', '#171c28'), stone=('#c39a68', '#84634c', '#3b2a28'), leaf=('#93ae3e', '#56762f', '#23371f'), flesh=('#7fdca0', '#1f8f63', '#0e3b36'), ownD=('#f6e7c0', '#c9ad7c', '#6d5440'))
HIDE, DARK, BEL, GREEN, TARN, COP = 'skin', 'skinD', 'hide', 'own', 'iron', 'brass'
def sw(s):
    """The cord's bones at s."""
    if s <= SB[0]: return {SN(0): 1.}
    if s >= SB[-1]: return {SN(NB - 1): 1.}
    i = max(k for k in range(NB - 1) if SB[k] <= s); t = sm(SB[i], SB[i + 1], s); return {SN(i): 1 - t, SN(i + 1): t}
def at_(o, s): return U.soft(o, lambda c, w=sw(s): w)                       # all of a part follows one place of the cord
def along(o, lo=-.2, hi=9): return U.soft(o, lambda c: sw(ROPE.near(c, lo, hi)))

# ------------------------------------------------------------------ the cord: dark skin, a pale keel of plates under its front half
U.use('base', 'body'); N_ = 26; ss = [mix(-.06, LEN + .02, i / N_) for i in range(N_ + 1)]
cord = along(keep(T(loft([[ROPE.at(s) @ V((S(a) * core(s) * .92, 0, -C(a) * core(s) * (1.05 if C(a) > 0 else 1.15) + .02)) for a in [2 * pi * j / 8 for j in range(8)]] for s in ss], smooth=60), DARK, 1.2), 1.5))
q = .04
while q < LEN * .62:
    L = mix(.21, .13, q / LEN)
    def fn(u, v, q=q, L=L): b = (u * 2 - 1) * .95; s = q + L * 1.45 * v * (1 - .25 * abs(b)); r = core(s) + .012 + .030 * v; return ROPE.at(s) @ V((S(b) * r * .95, 0, -C(b) * r * 1.12 + .02))
    at_(sheet(fn, 4, 1, .013, BEL, 'ink', .9, 24, ref=ROPE.at(q).to_translation()), q + L * .4); q += L

q = .04
while q < LEN - .10:          # and down its back, between the coins, plates in the side's colour
    L = mix(.22, .13, q / LEN)
    def fn(u, v, q=q, L=L): b = (u * 2 - 1) * mix(1.35, 1.0, sm(.3, 1.2, q)); s = q + L * 1.45 * v * (1 - .30 * abs(b)); r = core(s) + .010 + .034 * v; return ROPE.at(s) @ V((S(b) * r * .98, 0, C(b) * r * 1.02 + .02))
    at_(keep(sheet(fn, 2, 1, .013, 'field', 'ink', .9, 24, ref=ROPE.at(q).to_translation()), 1.5), q + L * .4); q += L

# ------------------------------------------------------------------ the coins
def cash(M, r, face, n=12, marks=False, rim='metal', ink=1., hole='ink', IN=.73):
    """An old cash coin in M's x-z plane, its face toward -y: broad rim, sunk face, a square frame round a square hole."""
    h = .10 * r + .010; R_ = lambda k, y, n=n: [V((S(2 * pi * (i + .5) / n) * k * r, y, C(2 * pi * (i + .5) / n) * k * r)) for i in range(n)]
    o = T(loft([R_(.90, h * .9), R_(1., h * .35), R_(1., -h * .55), R_(.93, -h), R_(IN + .035, -h), R_(IN, -h * .42)], smooth=30), rim, ink, back=(face, lambda p: len(p.vertices) == n and p.normal.y < 0)); parts = [o]
    sq = lambda k, y: [V((x * k * r, y, z * k * r)) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    parts.append(T(loft([sq(.38, -h * .30), sq(.35, -h * 1.05), sq(.215, -h * 1.05), sq(.205, -h * .50)], smooth=0), rim, ink * .5, back=(hole, lambda p: len(p.vertices) == 4 and p.normal.y < -.9 and max(abs(q_) for v in p.vertices for q_ in ()) if False else False)))
    parts.append(T(move(plate([(-.225 * r, -.225 * r), (.225 * r, -.225 * r), (.225 * r, .225 * r), (-.225 * r, .225 * r)], h * .2, smooth=0), (0, -h * 1.0, 0)), hole, 0)); keep(parts[-1], 4)
    if n > 9: parts.append(T(move(plate([(-.225 * r, -.225 * r), (.225 * r, -.225 * r), (.225 * r, .225 * r), (-.225 * r, .225 * r)], h * .2, smooth=0), (0, h * .90, 0)), 'ink', 0)); detail(parts[-1])
    if marks:       # four signs nobody reads any more
        for a in range(4): c = V((S(a * pi / 2) * .55 * r, -h * .50, C(a * pi / 2) * .55 * r)); d = V((C(a * pi / 2 + .5), 0, -S(a * pi / 2 + .5))); parts.append(detail(leaf([c - d * r * .11, c + d * r * .11], [r * .035, r * .05], .4, (0, -1, 0), 0, rim if face not in ('metal', COP) else 'ink', 0)))
    for p in parts: p.data.transform(M); p.data.update()
    return parts
COIN = lambda i: (('field', 'metal'), ('field', 'metal'), (GREEN, 'metal'), ('field', 'metal'), (GREEN, COP), ('field', 'metal'), (TARN, 'metal'))[i % 7]          # face, rim: silver gone black and green in the hollows, now and then an old copper
def starplate(M, r, k=1.48):
    """Four thorns behind a coin: silver on silver."""
    h = .10 * r + .010; P = []
    for i in range(8): a = pi / 4 * i + pi / 4; q = r * (k if i % 2 == 0 else .80); P.append((S(a) * q, C(a) * q))
    o = T(move(plate(P, h * .8, crown=0, smooth=0), (0, h * 1.1, 0)), 'metal', .9); o.data.transform(M); o.data.update(); return o
for i, (q, r) in enumerate(CS):
    for s, sd in SIDES:
        F0 = flank(s, q, r); nx = F0.to_3x3() @ V((s * .84, -.28, .52)); up = F0.to_3x3() @ V((0, -.0, 1)); M = frame(F0.to_translation(), up, nx)
        k = i + (1 if s > 0 else 0) * 0; own = i < NC; U.use('base', 'c%d%s' % (i + 1, sd) if own else 'body')
        face, rim = COIN(k)
        for o in cash(M, r, face, 14 if r > .2 else 12 if r > .17 else 10, i < 3, rim, IN=.80 if face == 'field' else .74) + ([starplate(M, r)] if i in (1, 3, 5) else []):
            keep(o, 1.5)
            if not own: at_(o, q)

# ------------------------------------------------------------------ banners down its back
q = .16; k = 0
while q < LEN - .20:
    t = q / LEN; Hh = mix(.56, .22, t ** .8); W_ = mix(.38, .20, t); F0 = ROPE.at(q); b = core(q) * .75; lean = .62
    def fn(u, v, F0=F0, Hh=Hh, W_=W_, b=b, k=k):       # u along the back, v out to its forked end
        y = u * W_ * (1 - .25 * v) + v * Hh * lean; fork = .22 * (1 - abs(u * 2 - 1)); return F0 @ V((.035 * S(v * 4 + k * 2) * v + .02 * S(u * 6), y, b + Hh * v * (1 - fork) - .10 * Hh * u * v))
    U.use('base', 'body'); at_(keep(sheet(fn, 2, 3, .012, 'team', 'team', 1.2, 40, ref=F0 @ V((-5, 0, 0))), 2.5), q)
    P = [F0 @ V((0, y, z)) for y, z in ((-.02, b - .04), (Hh * lean * .5 - .012, b + Hh * .52), (Hh * lean + .01, b + Hh * 1.10))]; at_(keep(leaf(P, [.024 + .02 * (1 - t), .017 + .010 * (1 - t), 0], .8, F0.to_3x3() @ XX, 0, 'metal' if k % 2 == 0 else 'bone', .8), 1.6), q)
    q += W_ * .98; k += 1

# ------------------------------------------------------------------ the head: narrow, long in the snout, hooked in front
SK = [(0, 1), (.62, .86), (1, .20), (.80, -.60), (.40, -1), (0, -1)]
U.use('base', 'head')
from race_orcbeasts_ink import spar
spar([(HP(0, .17, .0), .080, .085, .090), (HP(0, .06, .025), .122, .122, .105), (HP(0, -.06, .030), .126, .116, .095), (HP(0, -.16, .010), .086, .080, .070), (HP(0, -.28, -.012), .060, .058, .044), (HP(0, -.37, -.010), .070, .066, .042), (HP(0, -.455, -.040), .044, .050, .052), (HP(0, -.485, -.100), .010, .014, .026)], HIDE, HN(0, 0, 1), SK, 1.2, 24)
keep(leaf([HP(0, .16, .125), HP(0, .0, .150), HP(0, -.16, .092), HP(0, -.27, .048), HP(0, -.36, .062), HP(0, -.44, .115)], [.050, .066, .042, .034, .036, 0], .55, HN(0, 0, 1), 0, 'metal', .9, 25), 1.5)          # a mask of metal from the crown to a thorn on the nose
for s in (-1, 1):
    leaf([HP(s * .060, -.215, .022), HP(s * .106, -.125, .040), HP(s * .136, .010, .072)], [.014, .060, .005], .35, HN(s * .9, -.5, .3), 0, 'ink', 0)
    leaf([HP(s * .078, -.200, .022), HP(s * .120, -.125, .038), HP(s * .142, -.035, .060)], [.004, .038, .002], .7, HN(s * .9, -.5, .3), 0, 'glow', 0)
    leaf([HP(s * .108, -.150, .060), HP(s * .134, -.112, .030)], [.007, .007], .8, HN(s * .9, -.5, .3), 0, 'ink', 0)
    keep(leaf([HP(s * .032, -.255, .058), HP(s * .088, -.170, .104), HP(s * .140, -.040, .134), HP(s * .225, .10, .200)], [.014, .036, .040, 0], .65, HN(s * .55, -.4, .8), 0, 'metal', .9), 1.5)
    leaf([HP(s * .034, -.455, -.085), HP(s * .066, -.38, -.055), HP(s * .064, -.30, -.056), HP(s * .100, -.12, -.050), HP(s * .120, -.01, -.015)], [.008, .016, .018, .018, 0], .3, HN(s, -.1, -.1), 0, 'ink', 0)
    leaf([HP(s * .044, -.44, -.005), HP(s * .070, -.385, .015)], [.014, .004], .5, HN(s * .8, -.6, .4), 0, 'ink', 0)
    for y, L, w, x in ((-.425, .135, .024, .054), (-.325, .070, .017, .068), (-.22, .090, .018, .076)): claw(HP(s * x, y, -.045), HN(s * .10, .12, -1), L, w, HN(s, -.3, 0), HN(0, 1, 0), 'bone', .25, .4, 0)
    for y, z, L, w, up_ in ((.03, -.07, .22, .040, -.08), (.06, .01, .26, .044, .06)): leaf([HP(s * .095, y - .02, z), HP(s * (.095 + L * .45), y + L * .42, z + up_ * .4), HP(s * (.095 + L * .60), y + L * .95, z + up_)], [w, w * .92, 0], .30, HN(s * .55, -1, .3), 0, 'field', .8)      # cheek
    HO = [HP(s * .062, .050, .085), HP(s * .115, .20, .165), HP(s * .150, .40, .185), HP(s * .150, .60, .235), HP(s * .095, .76, .370)]
    D.horn(HO, .046, 'bone', 4, 14, HN(0, 0, 1), 1.2, None, 7); keep(F.new[-1], 2.2)
    d = (HO[2] - HO[1]).normalized(); D.sweep([HO[1] - d * .035, HO[1] - d * .02, HO[1] + d * .02, HO[1] + d * .035], [.036, .054, .054, .036], 'metal', HN(0, 0, 1), .1, 7, .7, 30)
    D.sweep([HP(s * .085, .05, .035), HP(s * .160, .15, .07), HP(s * .205, .24, .16)], [.026, .020, 0], 'bone', HN(0, 0, 1), .3, 6, .8, 28, 4)
T(loft([[HP(x * w, y, z + u * .012) for x, u in ((-1, 0), (0, 1), (1, 0), (0, -1))] for y, w, z in ((.05, .085, -.058), (-.20, .062, -.054), (-.42, .036, -.062))], smooth=60), 'ink', 0)
U.use('base', 'lid'); n0 = len(F.new)
for s in (-1, 1): leaf([HP(s * .086, -.210, .020), HP(s * .130, -.125, .040), HP(s * .152, -.025, .064)], [.012, .046, .008], .5, HN(s * .9, -.5, .3), 0, 'skinD', 0); leaf([HP(s * .092, -.205, .010), HP(s * .137, -.125, .028), HP(s * .157, -.030, .056)], [0, .008, 0], .8, HN(s * .9, -.5, .3), 0, 'ink', 0)
for o in F.new[n0:]: o.data.transform(Matrix.Translation(H['lid']) @ Matrix.Scale(1 / 6, 4) @ Matrix.Translation(-H['lid'])); o.data.update()
U.use('base', 'jaw'); OPEN = .22; JM = HM @ Matrix.Translation((0, .015, -.055)) @ Matrix.Rotation(OPEN, 4, 'X'); JP = lambda x, y, z: JM @ V((x, y, z)); JN = lambda *n: (JM.to_3x3() @ V(n)).normalized()
spar([(JP(0, .09, -.005), .085, .025, .060), (JP(0, -.03, -.010), .090, .026, .066), (JP(0, -.17, -.008), .064, .024, .048), (JP(0, -.30, -.002), .050, .022, .036), (JP(0, -.39, .010), .026, .016, .024)], HIDE, JN(0, 0, 1), BOXY, 1.1, 24)
leaf([JP(0, .04, .022), JP(0, -.20, .020), JP(0, -.34, .026)], [.060, .042, .014], .20, JN(0, 0, 1), 0, 'glow', 0)
for s in (-1, 1):
    for y, L, w, x in ((-.355, .085, .017, .032), (-.25, .045, .012, .046)): claw(JP(s * x, y, .012), JN(s * .12, 0, 1), L, w, JN(s, -.3, 0), JN(0, 1, 0), 'bone', .25, .4, 0)
for x, y, L, w in ((0, -.33, .26, .046), (-.045, -.20, .20, .038), (.045, -.20, .20, .038)): keep(leaf([JP(x * .8, y - .02, -.020), JP(x * 1.4, y + L * .15, -.030 - L * .48), JP(x * 1.6, y + L * .70, -.030 - L * .90)], [w * .9, w, 0], .5, JN(1, 0, 0) if not x else JN(x * 9, -.3, 0), 4, 'field', .8), 1.4)
for s, sd in SIDES:         # whiskers
    U.use('base', 'wh' + sd); w0 = H['wh' + sd]; keep(leaf([w0, w0 + V((s * .12, -.10, .02)), w0 + V((s * .28, -.02, -.10)), w0 + V((s * .40, .22, -.20)), w0 + V((s * .46, .50, -.16)), w0 + V((s * .44, .70, -.02))], [.016, .019, .018, .016, .013, 0], .8, (0, .3, 1), 14, 'ownD', .7, 50), 2)
U.use('base', 'tip'); t0 = H['tip']          # the coin it spits: only there while it is about to
[keep(o, 1.6) for a in (1, -1) for o in cash(frame(t0 + V((.004 * a, 0, 0)), HN(0, .2, 1), HN(a, 0, .1)), .185, 'glow', 10, ink=.9)]

# ------------------------------------------------------------------ two fans behind the head
for s, sd in SIDES:
    U.use('base', 'fin' + sd); b = H['fin' + sd]; F0 = ROPE.at(.13).to_3x3(); X_, Y_, Z_ = F0 @ V((s, 0, 0)), F0 @ V((0, 1, 0)), F0 @ V((0, 0, 1)); NR = 5
    def ray_(a): return Y_ * C(a) * .92 + X_ * .30 * C(a) + (Z_ * .93 - X_ * .28) * S(a)       # the way of a rib: a = 0 straight back, up from there
    A0, A1, RR = -.85, 1.45, .56
    def fan(u, v): a = mix(A0, A1, u); j = abs(((u * NR) % 1) * 2 - 1); r = mix(.05, RR * (1 - .16 * (1 - j)) * (.80 + .20 * S(u * pi)), v); return b + ray_(a) * r + X_ * .07 * v * v
    keep(sheet(fan, NR * 2, 2, .014, 'field', 'field', 1.4, 24, ref=b - X_ * 4), 3)
    rs = [fan(i / (NR * 2), 1) for i in range(NR * 2 + 1)]; keep(leaf(rs, [.016] * len(rs), .7, X_, 0, 'metal', .6, 0), 1.6)
    for i in range(NR + 1): P = [fan(i / NR, v) + X_ * .010 for v in (0, .5, 1)]; P[-1] = P[-1] + (P[-1] - P[0]) * .10; leaf(P, [.024, .017, 0], .7, X_, 0, 'bone', .6)

# ------------------------------------------------------------------ the coin under its chin
U.use('base', 'purse'); p0 = H['purse']; M = frame(p0 + V((.03, -.03, -.15)), (0, .15, 1), (1, -.35, .1)); [keep(o, 1.5) for o in cash(M, .20, 'metal', 14, True, ink=1.) + cash(frame(p0 + V((-.01, -.03, -.15)), (0, .15, 1), (-1, .35, -.1)), .20, 'metal', 10, ink=1.)]; T(tube([p0 + V((0, .06, .08)), p0 + V((0, 0, .0)), p0 + V((0, -.03, -.07))], [.022, .020, .018], 6, 3), 'ownD', .6)

# ------------------------------------------------------------------ the end of the cord: a knot, a last coin, streamers
U.use('base', 'tass'); E0 = ROPE.at(LEN); e = lambda x, y, z: E0 @ V((x, y, z)); T(ball(.075, e(0, .02, 0), (1, 1, 1), 7, 4, 40), 'leather', 1.); T(ball(.052, e(0, .10, .02), (1, 1, 1), 6, 4, 40), 'metal', .8)
[keep(o, 2) for o in cash(frame(e(0, .29, 0), E0.to_3x3() @ V((0, 1, .0)), E0.to_3x3() @ V((1, 0, .25))), .185, 'metal', 12, ink=1.)]
for s in (1,): [keep(o, 2) for o in cash(frame(e(-.01, .29, 0), E0.to_3x3() @ V((0, 1, .0)), E0.to_3x3() @ V((-1, 0, -.25))), .185, 'metal', 10, ink=1.)]
for j, (x, z, L) in enumerate(((.0, .10, .66), (.07, -.04, .54), (-.07, -.08, .58))):
    def fn(u, v, x=x, z=z, L=L, j=j): a = u * 2 - 1; t = v * (1 - .16 * (1 - abs(a))); return e(x * (1 + 2.0 * t) + .05 * S(t * 5 + j * 2), (.42 + L * t), z * (1 + 2.2 * t) + .06 * S(t * 6 + j) + a * mix(.045, .085, t)) + V((0, .30 * t * t, -.22 * t * t))
    o = keep(sheet(fn, 2, 5, .011, 'team', 'team', 1.2, 45, ref=e(5, .5, 0)), 2.5); U.soft(o, lambda c: (lambda t: {'tass': 1 - t, 'tass2': t})(sm(.34, .75, (E0.inverted() @ c).y)))

# ------------------------------------------------------------------ worn
U.use('W_0', 'body')
q, r = CS[3]; p = ROPE.at(q) @ V((.05, 0, core(q))); d = (ROPE.at(q).to_3x3() @ V((.5, .6, .7))).normalized(); at_(T(tube([p - d * .05, p + d * .34], [.012, .012], 5, 2), 'wood', .6), q)
for a_ in (0, 1): m = Matrix.Rotation(a_ * pi / 2, 3, d) @ d.orthogonal().normalized(); at_(leaf([p + d * .22, p + d * .28, p + d * .38], [.005, .036, .028], .12, m, 0, 'mark', .5), q)

# ------------------------------------------------------------------ the elements
U.use('base', 'blaze')          # light in the ring: rays round a square, like the hole of the greatest coin of all; a sixth of its size at rest, nothing in every clip but one
n0 = len(F.new); b0 = H['blaze']
for i in range(12): a = 2 * pi * i / 12; d = V((0, S(a), C(a))); L = 1. if i % 3 == 0 else .55 if i % 3 == 1 else .55; keep(leaf([b0 + d * .30, b0 + d * (.30 + L * .55), b0 + d * (.30 + L)], [.026, .080, 0], .3, XX, 0, 'glow', .7, 0), 4)
for i in range(4): a = 2 * pi * i / 4 + pi / 4; d, e_ = V((0, S(a), C(a))), V((0, C(a), -S(a))); keep(leaf([b0 + d * .20 - e_ * .20, b0 + d * .20 + e_ * .20], [.050, .050], .5, XX, 0, 'glow', .8, 0), 4)
U.use('E_Earth_0', 'blaze')     # (Earth's own: jade grows out of the corners)
for i in range(4): a = 2 * pi * i / 4 + pi / 4; d = V((0, S(a), C(a))); [keep(leaf([b0 + d * .26, b0 + d * (.26 + L * .6) + V((0, d.z, -d.y)) * o_ * .5, b0 + d * (.26 + L) + V((0, d.z, -d.y)) * o_], [.05, w, 0], .7, XX, 0, 'flesh', .8, 0), 4) for L, w, o_ in ((.62, .085, 0), (.36, .060, .16), (.36, .060, -.16))]
for o in F.new[n0:]: o.data.transform(Matrix.Translation(b0) @ Matrix.Scale(1 / 6, 4) @ Matrix.Translation(-b0)); o.data.update()
# its own, Earth: what it slept in still grows on it
slab = kits.slab
def cm(i, s): q, r = CS[i]; F0 = flank(s, q, r); return frame(F0.to_translation(), F0.to_3x3() @ V((0, 0, 1)), F0.to_3x3() @ V((s * .84, -.28, .52))), r
def stonecoin(i, s, grow):
    """A coin turned to stone: a crust over it, broken at the rim, moss on top; grow: (angle, length) of the stones on its edge."""
    M, r = cm(i, s); I = M.inverted(); n = 9; rg = random.Random(i * 7 + s); k = [1.10 + rg.uniform(-.07, .05) for _ in range(n)]; R_ = lambda q, y: [M @ V((S(2 * pi * j / n) * q * k[j] * r, y, C(2 * pi * j / n) * q * k[j] * r)) for j in range(n)]; h = .10 * r + .014
    keep(T(loft([R_(.96, h * 1.2), R_(1., -h * .6), R_(.86, -h * 1.5), R_(.66, -h * 1.35), R_(.60, -h * .75)], smooth=0), 'el', 1., back=('stone', lambda p: (lambda c: math.hypot(c.x, c.z))(I @ p.center) < .90 * r)), 1.6)
    T(move(plate([(-.26 * r, -.26 * r), (.26 * r, -.26 * r), (.26 * r, .26 * r), (-.26 * r, .26 * r)], .006, smooth=0), (0, 0, 0)), 'ink', 0); o = F.new[-1]; o.data.transform(M @ Matrix.Translation((0, -h * 1.40, 0))); o.data.update()
    T(move(plate([(-.24 * r, -.24 * r), (.24 * r, -.24 * r), (.24 * r, .24 * r), (-.24 * r, .24 * r)], .012, smooth=0), (0, 0, 0)), 'ink', 0); o = F.new[-1]; o.data.transform(M @ Matrix.Translation((0, h * 1.22, 0))); o.data.update(); keep(o, 4)
    for j, (a, L) in enumerate(grow): d = M.to_3x3() @ V((S(a), 0, C(a))); keep(slab(M @ V((S(a) * r * .80, 0, C(a) * r * .80)), d + UP * .3, L, L * .42, L * .30, M.to_3x3() @ V((0, -1, 0)), 300 + i * 5 + j + s, top=.5), 1.6)
def gem(b, d, L, w, nrm):       # jade
    b, d = V(b), V(d).normalized(); return keep(leaf([b, b + d * L * .62, b + d * L], [w * .75, w, 0], .75, nrm, 0, 'flesh', .8, 0), 1.5)
for i, s, gr in ((2, 1, ((-.5, .17), (.25, .23))), (2, -1, ((.5, .17), (-.25, .23))), (5, 1, ((.1, .19),)), (6, -1, ((-.1, .17),))): U.use('E_Earth_0', 'c%d%s' % (i + 1, '_R' if s < 0 else '_L')); stonecoin(i, s, gr)
for i, s, gr in ((4, 1, ((.2, .20),)), (4, -1, ((-.2, .20),))): U.use('E_Earth_1', 'c%d%s' % (i + 1, '_R' if s < 0 else '_L')); stonecoin(i, s, gr)
for s, sd in SIDES:         # a ledge of stone at the root of each fan, jade between
    b = H['fin' + sd]; F3 = ROPE.at(.13).to_3x3(); out_ = F3 @ V((s, 0, 0)); fd = lambda a: F3 @ V((s * (.3 * C(a) - .28 * S(a)), C(a) * .92, S(a) * .93))
    U.use('E_Earth_0', 'fin' + sd)
    for a, L, w, j in ((-.35, .15, .070, 0), (.62, .20, .080, 1)): keep(slab(b + fd(a) * .02 + out_ * .045, fd(a) + out_ * .25, L, w, w * .7, out_, 330 + j + s, top=.5), 1.6)
    for a, L in ((.10, .44), (1.10, .36)): gem(b + fd(a) * .03 + out_ * .07, fd(a) + out_ * .30, L, .048, out_)
    U.use('E_Earth_1', 'fin' + sd)
    for a, L in ((.42, .58), (-.55, .40)): gem(b + fd(a) * .10 + out_ * .06, fd(a) + out_ * .22, L, .056, out_)
U.use('E_Earth_0', 'head')          # a stone brow with two pieces of jade
for s in (-1, 1): keep(slab(HP(s * .085, -.03, .110), HN(s * .55, .55, 1), .150, .060, .050, HN(s, -.3, .2), 340 + s, top=.5), 1.6); gem(HP(s * .055, .05, .135), HN(s * .35, .8, 1), .27, .034, HN(s, -.2, .2))
U.use('E_Earth_0', 'body')          # beards of moss where it bends
for q, x, L, w in ((.50, -.03, .26, .055), (.62, .06, .34, .060), (.76, -.05, .24, .050), (1.28, .05, .22, .046), (1.42, -.04, .30, .050)):
    b = ROPE.at(q) @ V((x, 0, 0)); dn_ = (ROPE.at(q).to_3x3() @ V((x * 3, 0, -1))).normalized(); b = b + dn_ * core(q) * 1.0; at_(keep(leaf([b, b + (dn_ - UP * .6).normalized() * L * .45, b + dn_ * L * .35 - UP * L * .70], [w, w * .85, 0], .35, (1, -.3, 0), 0, 'leaf', .8, 0), 1.6), q)
for lv, grp in ((1, ((.44, .26), (.98, .22))), (2, ((.30, .50), (.72, .44)))):       # a ridge of jade and stone along the back
    for q, L in grp:
        for s in (-1, 1): U.use('E_Earth_%d' % lv, 'body'); f = ROPE.at(q); b = f @ V((s * core(q) * .5, 0, core(q) * .8)); at_(gem(b, f.to_3x3() @ V((s * .55, .55, 1)), L, L * .15, f.to_3x3() @ V((s, -.3, .3))), q)
EM = ROPE.at(CS[-1][0]); TM = frame(E0.to_translation(), E0.to_3x3() @ YY, XX) @ Matrix.Diagonal((1.3, 1.6, .55, 1))
U.kit(crest={'M': HM @ place((0, .02, .040), (1.0, 1.05, 1.1), (.05, 0, 0)), 'bone': 'head'}, shoulders=[{'M': Matrix.Translation(ROPE.at(CS[j][0] + .02) @ V((s * .10, 0, core(CS[j][0])))) @ Matrix.Scale(k, 4), 's': s, 'bone': SN(min(range(NB), key=lambda b: abs(SB[b] - CS[j][0]))), 'first': j < 5} for s in (-1, 1) for j, k in ((3, .9), (6, .8))],
      weapon={'M': TM, 'bone': 'tass', 'blade': False}, sign=None, rim=[{'bone': 'fin' + sd, 'points': [(H['fin' + sd] + (ROPE.at(.13).to_3x3() @ V((s * (.3 * C(a) - .28 * S(a)), C(a) * .92, S(a) * .93))) * .55, ROPE.at(.13).to_3x3() @ V((s * .5, C(a), S(a))), 1.3) for a in (-.5, .3, 1.1)]} for s, sd in SIDES],
      back={'M': place(ROPE.at(.42) @ V((0, 0, .10)), .72, (-.3, 0, 0)), 'bone': SN(1)}, feet=None)

if __name__ == '__main__' or True:
    U.finish()
