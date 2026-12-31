"""Kobold, Ink Legend: a sack with a snout. The dragons' little thief and servant, waist high to the knight and bent double under more than it can carry: a lizard's head as big as its chest, round eyes made for the dark,
a stolen hood three sizes too large with the tip stuffed full, a cloak that drags, a tail to balance it all. The sack is his side's colour, patched, and never closes over the coins. In the right fist the milk tooth of a dragon
lashed to a stick, with a copper peen behind it: its pick; on the left the biggest coin it ever got away with. Shadow, Bronze, melee, four at a time.
Bones of its own: sack, sack2 (its mouth), cowl (the hood, it can fall back), hood, hood2, hood3 (its stuffed tip), cape, cape2, tail to tail3, pick, shield (the coin), loot, loot2, loot3 (coins that are only seen when the sack bursts: scale .01). Moves: moves/kobold.py."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_dragonkin_ink import *
from race_orcbeasts_ink import hoop, strap
import kits
SDS = ((-1, '_R'), (1, '_L')); m2 = lambda s, p: V((s * p[0], p[1], p[2])); lp = V.lerp
SH, ELB, HND = (.165, -.09, .715), (.275, .045, .580), (.270, -.215, .535)
HIP, KNEE, HOCK, ANK = (.105, .10, .490), (.185, -.075, .345), (.165, .135, .200), (.170, .035, .075)
B_ = {'root': (None, (0, 0, 0)), 'hips': ('root', (0, .10, .500)), 'spine': ('hips', (0, .055, .580)), 'chest': ('spine', (0, -.02, .660)), 'head': ('chest', (0, -.17, .800)), 'jaw': ('head', (0, -.30, .835)),
      **{k: v for s, sd in SDS for k, v in (('arm' + sd, ('chest', m2(s, SH))), ('fore' + sd, ('arm' + sd, m2(s, ELB))), ('hand' + sd, ('fore' + sd, m2(s, HND))), ('thigh' + sd, ('hips', m2(s, HIP))), ('shin' + sd, ('thigh' + sd, m2(s, KNEE))), ('foot' + sd, ('shin' + sd, m2(s, ANK))))},
      'pick': ('hand_R', m2(-1, HND)), 'shield': ('hand_L', m2(1, HND)), 'sack': ('chest', (0, .10, .740)), 'sack2': ('sack', (-.03, .30, 1.080)), 'cowl': ('head', (0, -.135, .860)), 'hood': ('cowl', (.01, -.09, 1.130)), 'hood2': ('hood', (.07, .03, 1.285)), 'hood3': ('hood2', (.22, .12, 1.260)),
      'cape': ('chest', (0, .13, .680)), 'cape2': ('cape', (0, .36, .350)), 'tail': ('hips', (0, .20, .460)), 'tail2': ('tail', (0, .46, .330)), 'tail3': ('tail2', (.03, .72, .270)),
      'loot': ('root', (0, .33, .95)), 'loot2': ('root', (.10, .33, .90)), 'loot3': ('root', (-.10, .33, .90))}
U = InkUnit('kobold', lambda B: dict(B_), old='shade_imp'); H = {k: V(v) for k, v in U.H.items()}
U.palette(skin=('#6c4c50', '#452e39', '#1e111b'), skinD=('#4b343b', '#302029', '#150b13'), hide=('#dcbf98', '#a98468', '#54383a'), own=('#ffeb8c', '#ffdf6c', '#f0c552'))
HIDE, DARK, BEL, EYE = 'skin', 'skinD', 'hide', 'own'; sweep = D.sweep

# ------------------------------------------------------------------ trunk: a pear bent forward, pale plates below
U.use('base', 'chest')
body = keep(sweep([(0, .16, .430), (0, .115, .480), (0, .055, .560), (0, -.02, .650), (0, -.10, .730), (0, -.17, .790)], [(.08, .08, .06), (.128, .115, .105), (.136, .130, .110), (.150, .125, .115), (.128, .105, .095), (.09, .08, .07)], HIDE, (0, -1, -.7), .08, 12, 1.2, 50), 1.2)
bw = lambda c: (lambda t: {'hips': 1 - sm(.0, .5, t), 'spine': sm(.0, .5, t) * (1 - sm(.5, 1., t)), 'chest': sm(.5, 1., t)})(clamp((c.z - .47) / .20 - (c.y - .05) * .8)); U.soft(body, bw)
nb = D.near([body])
for i, (y, z, w) in enumerate(((-.21, .72, .080), (-.16, .635, .098), (-.09, .555, .104), (-.01, .480, .092))): p, n = nb((0, y, z)); U.soft(scale_(p + UP * .035, n, .125, w, BEL, (0, .35, -1), .8, .012), bw)

# ------------------------------------------------------------------ legs: it stands on its toes, ready to be gone
for s, sd in SDS:
    hp, kn, hk, an = [m2(s, q) for q in (HIP, KNEE, HOCK, ANK)]
    U.use('base', 'thigh' + sd); keep(sweep([hp + V((-s * .02, .01, .055)), hp + V((s * .015, 0, -.01)), lp(hp, kn, .55) + V((s * .010, 0, 0)), kn + V((0, -.012, .0)), kn + V((0, -.005, -.035))], [(.055, .06, .06), (.084, .092, .100), (.078, .082, .088), (.052, .058, .046), (.03, .035, .03)], HIDE, (s * .25, -1, .3), .2, 9, 1.1, 46), 1.2)
    U.use('base', 'shin' + sd); keep(sweep([kn + UP * .025, kn - UP * .012, lp(kn, hk, .40), hk + V((0, -.005, .012)), hk + V((0, .012, -.03)), lp(hk, an, .60), an + V((0, 0, -.01))], [(.030, .034, .03), (.050, .052, .050), (.048, .044, .064), (.034, .034, .046), (.034, .034, .038), (.030, .032, .032), (.036, .04, .036)], HIDE, (s * .2, -1, -.4), .22, 8, 1., 46), 1.2)
    U.use('base', 'foot' + sd); b = V((an.x, an.y, 0)); yw = s * .22; f = V((S(yw), -C(yw), 0)); X = V((C(yw), S(yw), 0))
    sweep([an + UP * .022, an - UP * .02 + f * .01, b + f * .055 + UP * .034], [(.036, .038, .04), (.050, .05, .05), (.058, .032, .034)], DARK, (0, -1, .6), .1, 8, .9)
    for x in (-1, 0, 1):
        d = (f + X * x * .42).normalized(); q = b + X * x * .034 + f * .03 + UP * .036; L = .125 - .018 * abs(x)
        keep(sweep([q, q + d * L * .55 + UP * .006, q + d * L - UP * .012], [.028, .032, .022], DARK, (0, 0, 1), .2, 6, .8, 40), 1.2); e = q + d * L * .86 - UP * .004; leaf([e, e + d * .035 + UP * .010, V((e.x, e.y, .005)) + d * .088], [.020, .019, 0], .9, d.cross(UP).cross(d), 0, 'bone', .6, 0)

# ------------------------------------------------------------------ tail
U.use('base', 'tail'); tl = keep(sweep([(0, .13, .490), (0, .28, .395), (0, .46, .325), (.03, .64, .275), (.08, .80, .285), (.14, .92, .350), (.17, .975, .430)], [.088, .074, .058, .044, .031, .017, 0], HIDE, (0, 0, 1), .15, 8, 1.3, 50, 11), 1.6); U.chain(tl, 'tail', 'tail2', 'tail3')
nt = D.near([tl])
for y, x, h in ((.40, .0, .085), (.54, .01, .075), (.67, .04, .062), (.80, .08, .05)): p, n = nt((x, y, .6)); U.chain(leaf([p - UP * .012 - YY * .035, p + UP * h * .6 + YY * .02, p + UP * h + YY * .065], [.040, .028, 0], .55, XX, 0, DARK, .8, 0), 'tail', 'tail2', 'tail3')

# ------------------------------------------------------------------ head: a gecko's eyes on a little crocodile's snout
HC = V((0, -.325, .955)); HM = Matrix.Translation(HC) @ Matrix.Rotation(.10, 4, 'X') @ Matrix.Scale(1.25, 4); HP = lambda x, y, z: HM @ V((x, y, z)); HN = lambda *n: HM.to_3x3() @ V(n); SKL = [(0, 1), (.60, .88), (1, .15), (.86, -.60), (.40, -1), (0, -1)]
U.use('base', 'chest'); nk = sweep([(0, -.08, .735), (0, -.17, .800), HP(0, .02, -.035)], [(.10, .09, .09), (.086, .08, .08), (.09, .08, .08)], HIDE, (0, -1, 0), .05, 9, .9, 50); U.soft(nk, lambda c: (lambda t: {'chest': 1 - t, 'head': t})(sm(-.10, -.24, c.y)))
U.use('base', 'head')
sk = keep(spar([(HP(0, .125, -.01), .085, .085, .07), (HP(0, .04, .01), .150, .125, .095), (HP(0, -.075, .012), .152, .110, .088), (HP(0, -.165, -.004), .112, .070, .062), (HP(0, -.255, -.014), .090, .054, .046), (HP(0, -.325, -.004), .088, .062, .044), (HP(0, -.380, -.012), .052, .042, .030)], HIDE, HN(0, 0, 1), SKL, 1.3, 30), 1.4)
fr = D.near([sk])
for s in (-1, 1):
    c = HP(s * .118, -.088, .068); o = HN(s * .80, -.48, .42).normalized(); EM = frame(c, HN(0, 0, 1), o)          # local -y looks out of the eye
    disc = lambda R_, y0, y1, n, e=1.: [[V((C(2 * pi * i / n) * r * R_, -y, S(2 * pi * i / n) * r * R_ * e)) for i in range(n)] for r, y in ((1.05, y0), (1., mix(y0, y1, .45)), (.70, y1), (.0, y1 + .004))]
    keep(on(EM, T(loft(disc(.092, -.04, .018, 10), smooth=20), 'ink', .9)), 3); keep(on(EM, T(loft(disc(.074, .0, .040, 10), smooth=60), EYE, 0)), 4)
    keep(on(EM, leaf([(0, -.041, .046), (0, -.050, 0), (0, -.041, -.046)], [0, .017, 0], .4, (0, -1, 0), 0, 'ink', 0)), 3)
    keep(leaf([HP(s * .050, -.170, .105), HP(s * .098, -.118, .160), HP(s * .165, -.035, .152), HP(s * .200, .030, .100)], [.010, .026, .028, 0], .8, HN(s * .4, -.25, .9), 0, DARK, .9, 30), 1.6)          # a lid like a tile
    leaf([HP(s * .034, -.362, .038), HP(s * .060, -.335, .048)], [.014, .004], .6, HN(s * .6, -.5, .8), 0, 'ink', 0)
    leaf([HP(s * .038, -.382, -.034), HP(s * .087, -.310, -.030), HP(s * .097, -.235, -.038), HP(s * .125, -.150, -.050), HP(s * .165, -.045, -.018), HP(s * .172, -.010, .018)], [.010, .015, .015, .017, .014, 0], .3, HN(s, -.3, -.1), 0, 'ink', 0)          # a mouth that runs up into its cheek
    for y, x, L, w in ((-.345, .066, .062, .016), (-.265, .092, .042, .014), (-.190, .106, .050, .014)): leaf([HP(s * x, y, -.030), HP(s * (x + .006), y - .004, -.030 - L * .6), HP(s * (x - .002), y + .006, -.030 - L)], [w, w * .8, 0], .8, HN(s, -.3, 0), 0, 'bone', .5, 0)
    q = [HP(s * .062, -.045, .095), HP(s * .082, -.045, .185), HP(s * .094, .010, .270)] if s > 0 else [HP(s * .062, -.045, .095), HP(s * .082, -.045, .170), HP(s * .090, -.030, .212)]
    keep(sweep(q, [.046, .038, 0] if s > 0 else [.046, .040, .028], 'bone', HN(0, 0, 1), .25, 7, 1.1, 30, 4), 2)          # two stubs of horns, one knocked off
for y, w in ((-.19, .032),): p, n = fr(HP(0, y, .3)); scale_(p, n, .085, w, DARK, HN(0, -1, 0), .6, .014)
U.use('base', 'jaw'); T(loft([[HP(x * w, y, z + u * .012) for x, u in ((-1, 0), (0, 1), (1, 0), (0, -1))] for y, w, z in ((.05, .10, -.066), (-.18, .080, -.056), (-.33, .062, -.044))], smooth=60), 'ink', 0)
spar([(HP(0, .06, -.080), .110, .03, .060), (HP(0, -.06, -.076), .122, .03, .062), (HP(0, -.18, -.066), .090, .024, .046), (HP(0, -.295, -.054), .072, .020, .036), (HP(0, -.355, -.048), .038, .016, .022)], BEL, HN(0, 0, 1), BOXY, 1.1, 26)
leaf([HP(-.058, -.312, -.050), HP(-.068, -.318, -.010), HP(-.064, -.310, .030)], [.015, .011, 0], .8, HN(-1, -.4, 0), 0, 'bone', .5, 0)          # one tooth that grew the wrong way

# ------------------------------------------------------------------ the hood: far too big; the tip is stuffed with what would not go into the sack
HQ = [V((.0, .115, .070)), V((.01, .205, .160)), V((.045, .275, .270)), V((.125, .345, .300)), V((.205, .395, .215)), V((.250, .420, .090))]
U.use('base', 'cowl')
def hood(u, v):
    a = mix(-2.55, 2.55, u); e = 1 - v; c = C(a); y = mix(-.020, .215, v) + .070 * abs(S(a)) * e - .070 * (1 - c) * e * .5; r = .205 * (1 - .50 * v ** 2.4) + .034 * e ** 3; k = 1 + .05 * math.cos(a * 5) * (.3 + .7 * e)
    return HM @ V((S(a) * r * k, y, .012 + .070 * v ** 1.5 + c * r * k * (.90 if c > 0 else 1.05)))
hd = keep(sheet(hood, 14, 4, .012, 'team', 'ink', 1.6, 45, ref=HP(0, .05, 0)), 1.5); hd['freev'] = [q * .15 for q in hd['freev']]
U.use('base', 'hood'); tp = keep(sweep([HM @ q for q in HQ], [(.150, .125, .150), (.128, .112, .120), (.090, .084, .084), (.092, .088, .088), (.066, .062, .062), (.030, .028, .028)], 'field', (0, 0, 1), .06, 9, 1.4, 45, 11), 1.6); U.chain(tp, 'hood', 'hood2', 'hood3')
U.use('base', 'hood3'); e = HM @ HQ[-1]; coin(e + V((.004, .012, -.040)), (1, -.5, .2), .058, ink=.7)

# the collar of it, over the shoulders
U.use('base', 'chest')
def col(u, v):
    a = mix(-pi, pi, u); r = mix(.120, .240, v); z = mix(.875, .665, v ** 1.2) - .045 * abs(S(a)) ** 2 * v + .035 * v * (int(round(u * 14)) % 2); return V((S(a) * r * 1.0, -.095 - C(a) * r * .86, z - .02 * C(a) * v))
cl = keep(sheet(col, 14, 3, .010, 'team', 'ink', 1.3, 45, ref=(0, -.09, .6)), 1.4); U.soft(cl, lambda c: (lambda w: {'chest': 1 - w, ('arm_L' if c.x > 0 else 'arm_R'): w})(.5 * sm(.12, .22, abs(c.x))))
# a short cloak that drags behind, torn up the middle where the tail comes out
U.use('base', 'cape'); CP = spline([V((0, .03, .745)), V((0, .200, .585)), V((0, .315, .430)), V((0, .430, .230)), V((0, .640, .022))], 25)
for s in (-1, 1):
    def cloak(u, v, s=s): c = CP[int(round(v * 24))]; x = mix(.012 + .055 * sm(.15, .55, v), .155 + .135 * v ** .7, u); f = math.cos(u * 2.6 * pi) * .028 * v; e = .11 * v ** 5 * (1 - u) + (.055 * v ** 5 if int(round(u * 5)) % 2 else 0); return V((s * x, c.y - .16 * u * u * (1 - v * .75) + f, max(.018, c.z + e - .04 * u * v * (1 - v))))
    cp = keep(sheet(cloak, 5, 6, .011, 'team', 'lining', 1.5, 45, ref=(0, -.4, .3)), 1.5); U.chain(cp, 'cape', 'cape2')

# ------------------------------------------------------------------ the sack
U.use('base', 'sack'); LUMP = [(V((-.27, .26, .86)), .10, .045), (V((.26, .42, .98)), .11, .05), (V((-.10, .60, .84)), .12, .05), (V((.18, .20, 1.10)), .10, .025), (V((-.18, .50, 1.08)), .10, .045), (V((.10, .55, .68)), .11, .03)]
SK = [((0, .30, .575), .10, .10, .10), ((0, .30, .610), .205, .185, .170), ((0, .305, .710), .285, .240, .260), ((0, .315, .840), .312, .255, .295), ((-.005, .32, .965), .292, .235, .280), ((-.02, .325, 1.080), .225, .180, .215), ((-.04, .335, 1.160), .130, .11, .125), ((-.05, .345, 1.200), .088, .08, .085)]
def lumpy(p):
    for c, r, h in LUMP: d = (p - c).length; p = p + (p - V((0, .31, .85))).normalized() * h * max(0, 1 - d / (r * 1.7))
    return p
SZ = lambda q: V((0, .13, .70)) + (q - V((0, .13, .70))) * .87
rings = [[SZ(lumpy(q)) for q in kr(c, rx, yf, yb, 0, 14, .2, 2.15)] for c, rx, yf, yb in SK]; sa = keep(T(loft(rings, smooth=34), 'field', 1.7), 1.6); ns = D.near([sa])
with D.At(Matrix.Translation(SZ(V((-.052, .346, 1.205)))) @ Matrix.Scale(.87, 4)): hoop((0, 0, 0), XX * .088, YY * .084, .022, .022, 9, 'leather', .9)
RP = [ns(V((S(a) * .6, .31 - C(a) * .6, .86 - .17 * C(a - .5)))) for a in [2 * pi * i / 14 for i in range(14)]]          # the rope that holds it together
def rope(P, w=.017): keep(T(loft([[p + n * .004 + UP * w, p + n * .030, p + n * .004 - UP * w] for p, n in P], closed=True, smooth=30), 'leather', .8), 2)
rope(RP)
U.use('base', 'sack2')
with_ = len(F.new)
def mouth(u, v): a = 2 * pi * u; r = mix(.080, .165, v ** .8) * (1 + .16 * math.cos(a * 4 + .6) * v); return V((-.055 - .055 * v + S(a) * r, .350 + .03 * v - C(a) * r * .95, 1.205 + .115 * v + .025 * math.cos(a * 4 + .6) * v))
mo = keep(sheet(mouth, 12, 2, .012, 'field', 'ink', 1.4, 40, closed=True, ref=(-.08, .37, 1.4)), 1.6)
T(move(ball(.10, (0, 0, 0), (1, .95, .5), 8, 4), (-.10, .375, 1.275)), 'ink', 0)
coin((-.075, .335, 1.345), (.35, -.75, .55), .105, (.2, .3, 1), ink=.9); coin((-.165, .400, 1.325), (-.8, .1, .6), .090, (0, .4, 1), ink=.8); coin((-.055, .445, 1.315), (.45, .8, .4), .088, (.3, 0, 1), ink=.8)
for o in F.new[with_:]: warp(o, SZ)
# patches, sewn on with big stitches
U.use('base', 'sack')
def patch(c, d, w, h, roll, pal):
    p0, n = ns(V(c)); X_ = n.cross(V(d)).normalized(); Y_ = X_.cross(n).normalized(); X_, Y_ = X_ * C(roll) + Y_ * S(roll), Y_ * C(roll) - X_ * S(roll)
    def g(u, v): q, m = ns(p0 + X_ * (u - .5) * w * (1 + .12 * v) + Y_ * (v - .5) * h * (1 - .10 * u) + n * .02); return q + m * .018
    keep(sheet(g, 4, 4, .010, pal, pal, .9, 40, ref=(0, .31, .85)), 2.)
    for u, v, a in ((.25, 0, 1), (.7, 0, 1), (.2, 1, 1), (.75, 1, 1), (0, .3, 0), (0, .75, 0), (1, .35, 0), (1, .8, 0)): q, m = ns(g(u, v)); t = Y_ if a else X_; leaf([q - t * .026 + m * .016, q + m * .022, q + t * .026 + m * .016], [.004, .009, .004], .6, m, 0, 'mark', 0, 0)
patch((-.6, .38, 1.02), UP, .22, .20, .25, 'cloth'); patch((.6, .34, 1.00), UP, .22, .20, -.35, 'cloth')
# the strap across its breast
U.use('base', 'chest'); strap([(-.10, .12, .80), (-.165, .0, .80), (-.12, -.15, .745), (.0, -.205, .665), (.115, -.13, .585), (.145, .03, .56), (.10, .17, .60)], .021, 'leather', (0, -1, .4), .4, .8, 11)

# ------------------------------------------------------------------ arms and hands
for s, sd in SDS:
    sh, el, hn = [m2(s, q) for q in (SH, ELB, HND)]; d = (hn - el).normalized()
    U.use('base', 'arm' + sd); sweep([sh + V((-s * .03, 0, .02)), sh + V((s * .012, 0, 0)), lp(sh, el, .5), el], [.044, .060, .048, .036], HIDE, (s * .8, -.6, .1), .2, 8, 1., 48)
    U.use('base', 'fore' + sd); sweep([el - d * .025, el + d * .02, lp(el, hn, .38), lp(el, hn, .80), hn], [.030, .045, .050, .038, .034], HIDE, (s * .8, -.5, .1), .2, 8, 1., 48)
    leaf([el - d * .02, el + V((s * .03, .055, .0)), el + V((s * .04, .10, .045))], [.030, .024, 0], .7, (s, .1, 0), 0, DARK, .7, 0)
    for t in (.52, .70): p = lp(el, hn, t); limb(p, p + d * .030, [(0, .042), (.5, .052), (1, .042)], 'cloth', 8, .5, .1, smooth=20)
def hand(M, side, bar):
    """Three thick fingers round a bar on local z."""
    with D.At(M):
        sweep([(.085, .0, 0), (.045, .006 * side, 0), (.012, .034 * side, .0)], [(.030, .032, .032), (.036, .048, .048), (.026, .046, .046)], DARK, (0, 0, 1), .1, 7, .8, 40)
        for z in (-.036, 0, .036):
            A = [(1.35 - 4.3 * q / 4) * side + (0 if side > 0 else 0) for q in range(5)]; P = [V((C(a) * (bar + .018), S(a) * (bar + .018), z)) for a in A]; sweep(P, [.020, .0215, .021, .019, .013], DARK, lambda c, z=z: c - V((0, 0, z)), .2, 5, .6, 40)
            e, k = P[-1], (P[-1] - P[-2]).normalized(); leaf([e - k * .008, e + k * .022, e + k * .048 - V((e.x, e.y, 0)) * .25], [.013, .012, 0], .9, (0, 0, 1), 0, 'bone', .4, 0)
U.use('base', 'hand_R'); GR = m2(-1, HND); hand(grip_frame(GR, UP, m2(-1, ELB)), -1, .024)
U.use('base', 'hand_L'); GL = m2(1, HND); hand(grip_frame(GL, UP, m2(1, ELB)), 1, .020)

# ------------------------------------------------------------------ the pick (local z up the haft, the fist at 0, the tooth looks ahead)
U.use('base', 'pick'); PM = Matrix.Translation(GR) @ Matrix.Diagonal((1.08, 1.16, 1.18, 1)); W = lambda o: on(PM, o)
W(T(tube([(0, .012, -.17), (0, -.006, .05), (0, .010, .27), (0, 0, .475)], [.021, .023, .021, .026], 6, 5, smooth=25), 'wood', 1.))
W(keep(leaf([(0, .055, .385), (0, -.05, .425), (0, -.18, .405), (0, -.30, .320), (0, -.375, .200)], [.050, .066, .056, .036, 0], .62, (1, 0, 0), 9, 'bone', 1.3, 40), 2.5))          # the tooth
W(keep(leaf([(0, .02, .400), (0, .095, .415), (0, .165, .400), (0, .200, .375)], [.036, .040, .050, .046], .75, (1, 0, 0), 0, 'metal', 1., 20), 2))          # the peen
for z in (.355, .455): W(T(loft([ring((0, 0, z + e_), r, r, 7) for e_, r in ((-.020, .024), (-.014, .038), (.014, .038), (.020, .024))], smooth=20), 'metal' if z > .4 else 'leather', .6))
for a, b in (((0, .045, .455), (0, -.055, .355)), ((0, -.055, .475), (0, .045, .360))): W(leaf([V(a) + XX * .0, V((.047, 0, .41)), V(b)], [.010, .013, .010], .6, (1, 0, 0), 0, 'leather', .4, 0)); W(leaf([V(a), V((-.047, 0, .41)), V(b)], [.010, .013, .010], .6, (-1, 0, 0), 0, 'leather', .4, 0))

# ------------------------------------------------------------------ the coin on its left arm (faces out and ahead)
U.use('base', 'shield'); CN = V((.55, -1, .12)).normalized(); CC = GL + CN * .055; CR = .175; SM = frame(CC, UP, CN); G = lambda o: on(SM, o); NS = 14
rr = lambda r, y, sq=0.: [V((C(a) * r * mix(1, 1 / max(abs(C(a)), abs(S(a))), sq), y, S(a) * r * mix(1, 1 / max(abs(C(a)), abs(S(a))), sq))) for a in [2 * pi * (i + .5) / NS for i in range(NS)]]
co = keep(G(T(loft([rr(CR * .95, .016), rr(CR, .004), rr(CR, -.022), rr(CR * .93, -.034), rr(CR * .80, -.030), rr(CR * .76, -.016), rr(CR * .40, -.018), rr(CR * .30, .012)], (True, False), 25), 'metal', 1.5)), 2)
q_ = CR * .30; G(T(plate([(-q_, -q_), (-q_, q_), (q_, q_), (q_, -q_)], .012, smooth=0), 'ink', 0)); G(leaf([(CR * .55, -.035, CR * .78), (CR * .60, -.040, CR * .60), (CR * .42, -.024, CR * .44)], [.022, .012, 0], .5, (0, -1, 0), 0, 'ink', 0))          # and it has been bitten, to be sure

# ------------------------------------------------------------------ what rolls out in the end
for i, (b_, r) in enumerate((('loot', .14), ('loot2', .115), ('loot3', .125))): U.use('base', b_); coin(H[b_], (0, 0, 1), r, YY, ink=.8)

# ------------------------------------------------------------------ its own element: the sack leaks. Some of what it stole was not a thing, but a piece of night
def leak(pts, w, pal='dark', nrm=(1, 0, 0)): keep(leaf([SZ(V(p)) for p in pts], w, .4, nrm, 7, pal, .8), 2)
U.use('E_Shadow_0', 'sack2')
leak([(-.10, .40, 1.28), (-.20, .52, 1.36), (-.18, .64, 1.48), (-.08, .66, 1.56)], [.040, .038, .024, 0], 'el', (1, .3, .2))
U.use('E_Shadow_1', 'sack2'); leak([(-.14, .34, 1.28), (-.27, .30, 1.36), (-.32, .22, 1.48), (-.26, .14, 1.54)], [.036, .034, .020, 0], 'el', (.3, 1, .2)); leak([(-.02, .40, 1.28), (.10, .50, 1.38), (.16, .50, 1.52), (.10, .42, 1.62)], [.040, .038, .024, 0], 'el', (.4, 1, .2))
U.use('E_Shadow_2', 'sack2')
for x, y in ((-.150, .285), (-.075, .270)): leaf([SZ(V(q)) for q in ((x - .030, y, 1.300), (x, y - .010, 1.312), (x + .028, y, 1.296))], [.002, .017, .002], .6, (0, -1, .5), 0, 'glow', 0)

# ------------------------------------------------------------------ worn
U.use('W_0', 'sack'); p, n = ns(V((-.55, .62, .92))); d = (n + V((0, .1, .5))).normalized(); T(tube([p - d * .02, p + d * .24], [.010, .010], 5, 2), 'wood', .6)
for a in (0, 1): leaf([p + d * .15, p + d * .19, p + d * .27], [.003, .030, .024], .12, Matrix.Rotation(a * pi / 2, 3, d) @ d.orthogonal().normalized(), 0, 'fur', .5)
U.use('W_0', 'tail2'); p = V((.0, .52, .308)); limb(p, p + V((.01, .07, -.014)), [(0, .050), (.5, .060), (1, .048)], 'mark', 8, .5, .1, smooth=20)
U.use('W_0', 'head'); leaf([HP(-.050, -.24, .054), HP(-.098, -.22, .010), HP(-.092, -.25, -.022)], [0, .009, 0], .4, HN(-1, -.2, .3), 0, BEL, 0)

U.kit(crest={'at': HP(0, .045, .075), 'k': (1.2, 1.1, 1.15), 'bone': 'cowl'}, shoulders=[{'at': m2(s, SH) + V((s * .05, .02, .05)), 's': s, 'bone': 'arm' + sd, 'k': .62} for s, sd in SDS],
      weapon={'M': PM @ Matrix.Translation((0, -.05, .44)) @ Matrix.Rotation(1.75, 4, 'X') @ Matrix.Diagonal((.9, 1.1, .30, 1)), 'bone': 'pick', 'blade': False}, sign={'at': (0, 0, .83), 'k': .88, 'rot': (0, 0, pi), 'bone': 'sack', 'on': [sa]}, back={'at': (0, .30, .98), 'k': .72, 'bone': 'sack'}, feet={'k': .78})
U.finish(light=4000, actions=[(n, None, n in ('idle', 'walk')) for n in ('idle', 'walk', 'attack', 'die')])
