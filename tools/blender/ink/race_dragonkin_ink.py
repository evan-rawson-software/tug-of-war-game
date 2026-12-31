"""race_dragonkin_ink.py: what the Ink Legend dragonkin share, units and buildings: the dragon's head, old coins, lapping scales, roofs of golden scales."""
from race_orcs_ink import *
from race_orcbeasts_ink import spar, claw, fur, WEDGE, BOXY
import race_demons_ink as D

def dragon_head(HM, opened, HIDE='skin', DARK='skinD', BEL='hide', jaw=lambda: None, scarred=True, beard=True):
    """A dragon's head: a wedge of a skull, a brow that runs out into thorns, a frill, long horns swept back, a mouth full of fangs with fire on the tongue. HM: the middle of the skull, the snout toward -y, about .72 long;
    it is drawn at Kaelith's size (HM's own scale only spreads it, 1.16 there): for a bigger one, set all its parts with a matrix (D.At). opened: how far the jaw hangs (radians); jaw(): called before the jaw's parts, to change
    the bone. scarred: the left eye shut, the left horn broken and capped in gold. Returns the jaw's matrix."""
    HP = lambda x, y, z: HM @ V((x, y, z)); HN = lambda *n: HM.to_3x3() @ V(n)
    SKULL = [(0, 1), (.55, .92), (1, .25), (.84, -.55), (.42, -1), (0, -1)]
    spar([(HP(0, .17, -.02), .09, .09, .10), (HP(0, .06, .015), .150, .115, .125), (HP(0, -.07, .02), .160, .118, .105), (HP(0, -.17, .010), .118, .092, .085), (HP(0, -.32, -.015), .088, .072, .055), (HP(0, -.45, -.030), .086, .068, .046), (HP(0, -.545, -.055), .050, .044, .028)], HIDE, HN(0, 0, 1), SKULL, 1.2, 24)
    keep(leaf([HP(0, .05, .125), HP(0, -.14, .100), HP(0, -.34, .056), HP(0, -.47, .044), HP(0, -.555, .115)], [.050, .040, .026, .028, 0], .9, HN(0, 0, 1), 0, DARK, .8, 25), 1.5)         # the ridge of the snout, a thorn on its end
    for s in (-1, 1):
        blind = s > 0 and scarred
        leaf([HP(s * .075, -.225, .028), HP(s * .122, -.150, .050), HP(s * .168, -.015, .084)], [.014, .058, .006], .35, HN(s * .9, -.5, .3), 0, 'ink', 0)
        if not blind: leaf([HP(s * .098, -.222, .030), HP(s * .138, -.148, .052), HP(s * .176, -.055, .078)], [.004, .034, .002], .7, HN(s * .9, -.5, .3), 0, 'glow', 0)
        else:
            leaf([HP(s * .100, -.205, .032), HP(s * .138, -.140, .044), HP(s * .168, -.065, .066)], [.004, .017, .002], .6, HN(s * .9, -.5, .3), 0, HIDE, .4, 0)       # shut long ago
            for a, w in ((0, .012), (.035, .008)): leaf([HP(s * (.075 + a * .3), -.215 + a * 1.6, .125), HP(s * .150, -.175 + a * 1.6, .040), HP(s * (.142), -.200 + a * 1.6, -.045)], [0, w, 0], .6, HN(s * .9, -.6, .3), 0, BEL, .3)
        keep(leaf([HP(s * .040, -.290, .066), HP(s * .100, -.195, .112), HP(s * .165, -.060, .136), HP(s * .235, .11, .165)], [.018, .042, .042, 0], .65, HN(s * .55, -.4, .8), 0, DARK, .9), 1.5)        # the brow, running out into a thorn
        leaf([HP(s * .040, -.550, -.074), HP(s * .080, -.44, -.066), HP(s * .090, -.30, -.066), HP(s * .140, -.12, -.066), HP(s * .165, -.01, -.030)], [.010, .020, .022, .022, 0], .3, HN(s, -.1, -.1), 0, 'ink', 0)
        leaf([HP(s * .036, -.548, -.020), HP(s * .070, -.490, -.006)], [.015, .003], .5, HN(s * .8, -.6, .4), 0, 'ink', 0)
        for y, L, w, x in ((-.505, .125, .020, .064), (-.415, .060, .014, .084), (-.330, .085, .016, .086), (-.245, .050, .013, .100), (-.165, .060, .013, .122)): claw(HP(s * x, y, -.062), HN(s * .10, .10, -1), L, w, HN(s, -.3, 0), HN(0, 1, 0), 'bone', .25, .4, 0)
        for y, z, L, w, up_ in ((.03, -.10, .24, .046, -.10), (.05, -.03, .30, .056, .06), (.07, .045, .24, .046, .22)): leaf([HP(s * .125, y - .02, z), HP(s * (.125 + L * .48), y + L * .42, z + up_ * .4), HP(s * (.125 + L * .74), y + L * .95, z + up_)], [w, w * .92, 0], .30, HN(s * .55, -1, .3), 0, DARK, .8)       # the frill behind the cheek
    # horns: the right one whole, in one long sweep; the left one broken off and capped
    D.horn([HP(-.095, .035, .085), HP(-.175, .16, .175), HP(-.250, .35, .195), HP(-.275, .54, .245), HP(-.235, .73, .370)], .062, 'bone', 6, 18, HN(0, 0, 1), 1.3, None, 7); keep(F.new[-1], 2)
    if not scarred: D.horn([HP(.095, .035, .085), HP(.175, .16, .175), HP(.250, .35, .195), HP(.275, .54, .245), HP(.235, .73, .370)], .062, 'bone', 6, 18, HN(0, 0, 1), 1.3, None, 7); keep(F.new[-1], 2)
    else:
        q = [HP(.095, .035, .085), HP(.150, .115, .145), HP(.205, .215, .180)]; keep(D.sweep(q, [.060, .055, .048], 'bone', HN(0, 0, 1), .3, 7, 1.2, 28), 2)
        d = (q[2] - q[1]).normalized(); D.sweep([q[2] - d * .050, q[2] - d * .040, q[2] + d * .030, q[2] + d * .045, q[2] + d * .075], [.056, .082, .078, .058, .012], 'metal', HN(0, 0, 1), .15, 8, 1.1, 25)
    for s in (-1, 1): D.sweep([HP(s * .125, .06, .02), HP(s * .205, .17, .035), HP(s * .235, .30, .100)], [.030, .024, 0], 'bone', HN(0, 0, 1), .3, 6, .8, 28, 5)
    T(loft([[HP(x * w, y, z + u * .016) for x, u in ((-1, 0), (0, 1), (1, 0), (0, -1))] for y, w, z in ((.05, .11, -.075), (-.20, .085, -.072), (-.50, .045, -.076))], smooth=60), 'ink', 0)
    jaw(); JM = HM @ Matrix.Translation((0, -.02, -.065)) @ Matrix.Rotation(opened, 4, 'X'); JP = lambda x, y, z: JM @ V((x, y, z)); JN = lambda *n: JM.to_3x3() @ V(n)
    spar([(JP(0, .12, -.005), .115, .03, .07), (JP(0, -.02, -.010), .118, .030, .080), (JP(0, -.18, -.008), .085, .026, .062), (JP(0, -.36, -.002), .066, .026, .046), (JP(0, -.455, .008), .034, .018, .026)], HIDE, JN(0, 0, 1), BOXY, 1.1, 24)
    leaf([JP(0, .06, .026), JP(0, -.18, .024), JP(0, -.40, .030)], [.085, .062, .022], .20, JN(0, 0, 1), 0, 'glow', 0)            # fire on his tongue
    for s in (-1, 1):
        for y, L, w, x in ((-.415, .095, .017, .040), (-.325, .050, .013, .058), (-.24, .060, .013, .068)): claw(JP(s * x, y, .012), JN(s * .12, 0, 1), L, w, JN(s, -.3, 0), JN(0, 1, 0), 'bone', .25, .4, 0)
    for x, y, L, w in () if not beard else ((0, -.41, .23, .036), (-.055, -.29, .20, .034), (.055, -.29, .20, .034), (-.085, -.13, .17, .034), (.085, -.13, .17, .034)): leaf([JP(x * .8, y - .02, -.025), JP(x * 1.25, y + L * .25, -.035 - L * .48), JP(x * 1.2, y + L * .85, -.030 - L * .85)], [w * .9, w, 0], .55, JN(1, 0, 0) if not x else JN(x * 9, -.3, 0), 4, DARK, .8)          # an old king's beard, of thorns
    return JM

# ------------------------------------------------------------------ gold
def coin(c, n, r, up=UP, pal='metal', ink=.8, hole=True):
    """An old coin: a thick rim, a sunk face, a square hole."""
    M = frame(c, up, n); on(M, T(loft([ring((0, y, 0), q, q, 12 if r > .09 else 9, 2, XX, UP) for y, q in (((r * .12, r * .9), (r * .06, r), (-r * .10, r), (-r * .16, r * .90), (-r * .16, r * .74), (-r * .09, r * .68)) if r > .09 else ((r * .15, r), (-r * .15, r), (-r * .15, r * .72), (-r * .06, r * .66)))], smooth=25), pal, ink))
    if hole: on(M, T(move(plate([(-.26 * r, 0), (0, .26 * r), (.26 * r, 0), (0, -.26 * r)], r * .10, smooth=0), (0, -r * .12, 0)), 'ink', 0))
    return M
def scale_(p, n, L, w, pal='skinD', d=(0, 0, -1), ink=.7, lift=.012):
    """One lapping scale on a surface at p (normal n), pointing along d: broad above, a point below."""
    n = V(n).normalized(); d = V(d); d = (d - n * d.dot(n)).normalized(); p = V(p); return leaf([p - n * .006, p + d * L * .55 + n * lift, p + d * L + n * lift * 1.2], [w * .80, w, 0], .30, n, 0, pal, ink, 0)

# ------------------------------------------------------------------ roofs
def scale_roof(c, z0, prof, rows, n=8, pal='field', bend=(0., 0.), lap=.55, ph=0., ink=1.2, flare=.24, under=True):
    """A steep hat of golden scales: `rows` skirts, each lapping the next with n points, every other one turned by half a scale. prof(t) -> radius at height share t (0 the eave), up to c.z + H given as prof.H. bend: how far its point leans."""
    c = V(c); H = prof.H; at = lambda t: V((c.x + bend[0] * t ** 1.6, c.y + bend[1] * t ** 1.6, z0 + H * t)); out = []
    for i in range(rows):
        t0, t1 = i / rows, min(1., (i + 1.12) / rows); off = .5 * (i % 2) / n
        def fn(u, v, i=i, t0=t0, t1=t1, off=off):
            a = 2 * pi * (u + off) + ph; j = 1 - abs(((u * n) % 1) * 2 - 1); t = mix(t1, t0, v); r = max(prof(t), .004) * (1 + flare * v * v) ; p = at(t) + V((S(a) * r, -C(a) * r, 0)); return p + V((S(a) * .012 * j * v, -C(a) * .012 * j * v, -H / rows * lap * j * v + H / rows * .06 * v))
        o = sheet(fn, n * 2, 1 if i > rows - 2 else 2, .014, pal, 'ink', ink, 28, True, ref=at(t1) - V((0, 0, .3))); out.append(keep(o, 1.8))
    if under: T(loft([ring(at(0) + V((0, 0, z)), prof(0) * k, None, n) for z, k in ((-.02, .97), (.10, .6))], (True, True), 0), 'ink', 0)
    return at(1), out
class prof:
    """The hollow line of such a roof: radius r at the eave, height H."""
    def __init__(s, r, H, hollow=1.55): s.r, s.H, s.k = r, H, hollow
    def __call__(s, t): return s.r * (1 - t) ** s.k
