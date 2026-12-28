"""Bold Cartoon: Magra as a polished animated-series drawing. Every shape is a hand-placed smooth curve; no 3D render used.
Run:  python3 magra_bold.py [out.png]   ->  final.png, 1024 x 1280 with a clear background, about 12 s. Needs vec.py beside it.
Drawing order is at the bottom of the file. Each form = coloured outline (edge), soft gradient, one crisp shade shape (form minus itself shifted), one highlight.
A second commander: new curves for head(), face(), eyes(), brows(), nose(), mouth(), tusks(), ears, clothes() (the hand work), a palette, new spines and bead lists for plaits.
Reusable as is: eye(), teeth(), plait(), bead(), tassel(), ring(), lock()/row() (fur), hair() with another hairline, disc() with another sign."""
import sys; from vec import *
C = Canvas(); paint = C.paint
SK = dict(hi='#E2E468', lit='#B9CE48', base='#93B53C', shade='#417A48', deep='#235440', line='#10291F')
HR = dict(hi='#9A6E70', lit='#5D3A43', base='#422834', shade='#291722', deep='#1D0F19', line='#130910')
BR = dict(hi='#FFF0A6', lit='#FFCB48', base='#EFA326', shade='#B9621D', deep='#7E3A18', line='#401A12')
BL = dict(hi='#BFF1F2', lit='#4FB9CE', base='#2388AE', shade='#1A5A87', deep='#154468', line='#0C2338')
RD = dict(hi='#FFB08A', lit='#EE573E', base='#CF332B', shade='#8F1D2E', deep='#6A142B', line='#380A1B')
BN = dict(hi='#FFFFFF', lit='#FFF4D6', base='#F1DDB2', shade='#C09A70', deep='#94704F', line='#40241F')
RIM = '#7FD3CE'
_edge = edge
def edge(p, w, heavy=(.6, .8), lo=.45): return _edge(p, w * 1.3, heavy, lo * .55)             # brush outline: fat on the shadow side, hair-thin towards the light


HEAD = P("430,235 480,190 560,165 640,180 690,225 722,290 744,332 742,376 752,408 774,450 778,500 784,560 786,622 772,676 742,706 724,732! 700,742 660,758 600,766 540,758 500,748! 478,750 448,742 402,718 360,672 330,606 312,530 314,450 338,380 365,320 395,270")
SHADOW = P("604,170! 640,214 652,262 640,300 616,340 606,384! 622,430 640,452 700,452! 710,470 712,520 724,560 736,600 720,644 694,672 684,700 660,726 610,740 552,734 520,722 494,716 470,712 420,688 380,648 352,596! 330,640 420,800 640,820 820,760 820,170!")
def head():
    g = fill(HEAD)
    paint(edge(HEAD, 15, (.6, .8)), SK['line'])
    paint(g, lin((380, 260), (720, 720), '#C6D551', '#A2C143', '#84AB3B'))
    paint(fill(ell(410, 500, 90, 74)).blur(28) & g, '#E3A03F', .5); paint(fill(ell(560, 250, 90, 50)).blur(30) & g, SK['hi'], .45)
    # the one big shadow: far temple, far eye socket, far cheek, under the chin and jowl
    paint(fill(SHADOW) & g, lin((500, 300), (760, 740), '#4A834A', SK['shade'], '#2C6247'))
    rim = P("745,336 740,378 752,410 773,452 776,500 782,560 784,620 770,674 738,704", False); paint(stroke(rim, 12, 'both', .5) & g, RIM, .85)
    return g
def dab(s, g, a=lin((0, 160), (0, 740), '#EE4C3C', '#D22D2E')):
    m = fill(P(s)) & g; paint(m, a); paint(m - m.shift(-3, -7), '#A61F30')

def face(g):
    # forehead: three bold folds, each a line with a lit roll under it
    for q, w in (("408,310 456,276 520,266 580,288! 610,284 640,268 676,262", 14), ("446,264 496,234 540,228 574,238! 606,240 640,230 676,236", 12), ("500,218 530,206 562,204", 9)):
        for part in P_split(q): m = stroke(part, w, 'both', .8); paint(m.shift(1, 9) & g - m, SK['hi'], .75); paint(m & g, SK['line'])
    dab("551,170! 581,168! 590,220 606,286 614,318 602,336 588,324 576,286 561,226", g)
    # near eye socket
    paint(fill(P("404,398 440,356 500,346 560,364 594,388! 584,430 566,440 440,450")) & g, SK['shade'])
    # laugh fold: the cheek apple throws a crisp shadow on the muzzle, the line runs on down the jowl
    paint(fill(P("548,500! 500,482 440,478 404,500 388,540 396,592 420,640 456,690! 440,640 426,596 424,560 440,532 480,536 520,548! 560,540! 566,520!")) & g, SK['shade'])
    paint(stroke(P("540,494 492,476 436,474 398,500 383,545 392,598 416,646 452,690", False), 17, 'both', .62), SK['line'])
    paint(stroke(P("350,560 354,606 376,650 408,684", False), 12, 'both', .8), SK['deep'])                  # jowl
    paint(fill(P("484,756! 504,734 514,712 511,680! 526,704 530,730 522,762!")) & g, SK['shade'])            # the jowls hang over the jaw on both sides of the chin
    paint(stroke(P("488,753 505,734 514,712 511,680", False), 15, 'out', .7), SK['line']); paint(stroke(P("728,738 712,722 704,704 706,682", False), 12, 'out', .7), SK['line'])
    paint(stroke(P("706,470 734,474 752,498 758,540 752,580", False), 10), SK['line'])                       # far laugh fold
    paint(fill(P("338,500 360,470 404,452 440,462 398,474 372,500 362,548 346,540")) & g, SK['hi'], .8)      # light on the cheek apple
    eyes(g)
    dab("352,462 384,442 420,436 444,440 446,454 420,456 388,462 362,476", g); dab("340,508 364,490 388,482 402,486 396,500 374,508 352,524", g)
    dab("728,424 748,420 768,426! 772,440! 750,436 730,438", g); dab("734,450 756,448 776,456! 779,470! 758,464 738,464", g)
    nose(g); mouth(g); chin(g); brows(g)
def chin(g):
    paint(fill(P("540,676! 600,694 652,688 700,662! 690,690 650,708 600,712 562,700")), SK['shade'])
    paint(stroke(P("538,674 600,694 654,688 704,658", False), 12, 'both', .8), SK['line'])
    for s in ("586,712 599,706 610,712 612,733 608,752 595,754 587,737", "628,711 640,705 651,709 655,729 651,748 637,752 629,734", "669,703 679,695 690,697 696,712 692,729 681,736 672,720"): dab(s, g)
def P_split(q): return [P(k.strip(), False) for k in q.replace('!', '|').split('|') if len(k.split()) > 1]

def eye(c, r, white, lid, lidline, under, bag, g, iris_c, squash, flick):
    w = fill(white)
    paint(edge(white, 9, (0, 1), .6), SK['line'])
    paint(w, lin((0, c[1] - 40), (0, c[1] + 34), '#CDB78A', '#FFF6DC', '#FFFBEC'))
    ir = ell(*iris_c, r * squash, r); I = fill(ir) & w
    paint(I, '#5E220E'); paint(fill(ell(*iris_c, (r - 5) * squash, r - 5)) & w, rad(iris_c[0] - r * .3, iris_c[1] + r * .5, r * 1.6, '#FFE86A', '#FBB324', '#D26A12'))
    paint(fill(ell(*iris_c, r * .46 * squash, r * .5)) & w, '#1C0912')
    ld = fill(lid)
    paint(ld.shift(3, 11) & w, '#54281F', .62)       # the lid's shadow on the ball
    paint(fill(ell(iris_c[0] - r * .34, iris_c[1] - r * .26, r * .26)), '#FFFFFF')
    paint(fill(ell(iris_c[0] + r * .42, iris_c[1] + r * .44, r * .11)), '#FFF1B0')
    paint(ld, lin((c[0] - 60, c[1] - 55), (c[0] + 40, c[1] - 8), SK['hi'], SK['lit'], SK['base'])); paint(ld - ld.shift(-5, -9), SK['shade'])
    paint(edge(lid, 7, (.3, -1), .3), SK['line'])
    paint(stroke(P(lidline, False), 19, 'both', .5), SK['line'])
    paint(fill(P(flick)), SK['line']); paint(stroke(P(under, False), 8), SK['line'])
def eyes(g):
    # bags under the eyes: a puffed roll, lit on top, with a heavy crescent under it
    for roll, ln, lit in (("440,446! 500,462 572,442! 566,470 536,488 498,492 462,480", "436,452 460,482 500,496 540,490 572,464", 1), ("632,440! 664,450 716,424! 714,448 690,464 662,466 642,458", "630,444 644,460 666,470 692,466 716,446", 0)):
        m = fill(P(roll)); paint(m, SK['lit'] if lit else SK['base']); paint(m - m.shift(-3, -10), SK['shade'] if lit else SK['deep']); paint(stroke(P(ln, False), 11, 'both', .75), SK['line'])
    # near eye: narrowed, amused, the lid hanging heavy on the outer corner
    eye((502, 406), 33, P("440,414! 458,392 498,378 540,390 568,428! 540,446 503,453 464,442"),
        P("424,420! 436,374 494,348 548,364 578,430! 544,402 503,393 464,401"), "424,424 462,401 503,392 546,403 580,436",
        "450,436 488,454 530,453 564,434", (), g, (505, 414), 1, "456,400 440,410 408,416! 430,426 452,422")
    for q, w in (("414,426 390,428 366,418", 10), ("418,438 398,450 386,466", 9)): paint(stroke(P(q, False), w, 'out', .8), SK['deep'])   # crow's feet
    # far eye: open under the cocked brow
    eye((664, 394), 32, P("622,416! 634,378 666,360 698,372 712,404! 692,430 660,437 636,430"),
        P("614,420! 622,366 662,338 706,352 724,406! 700,380 668,371 638,386"), "610,426 636,386 668,371 700,380 726,410",
        "630,432 660,443 692,434 712,412", (), g, (664, 401), .95, "704,384 718,398 738,396! 726,410 712,406")
def brows(g):
    nb = P("582,386 570,360 524,336 468,322 420,322 380,340 342,374! 382,358 368,378! 406,356 396,374! 434,352 476,350 520,364 560,392")
    fb = P("610,376 606,342 626,304 660,277 698,275 728,298 742,336! 722,318 720,338! 696,308 668,310 642,338 630,376")
    for b, tufts in ((nb, ("350,367 400,336 460,329 504,336! 456,340 410,348", "412,354 464,339 524,350 554,370! 518,360 462,349", "474,330 522,338 564,364! 520,347")),
                     (fb, ("613,360 622,320 652,292 682,286! 652,304 631,332", "640,330 662,302 692,298 708,310! 684,308 660,316", "684,283 710,290 730,316! 706,301"))):
        m = fill(b); paint(m.shift(4, 14) & g - m, SK['deep'], .85)
        paint(edge(b, 11, (.3, 1)), HR['line']); paint(m, lin((0, 280), (0, 390), HR['lit'], HR['base'])); paint(m - m.shift(-4, -10), HR['shade'])
        for i, q in enumerate(tufts): paint(fill(P(q)) & m, SV['lit'] if i < 2 else SV['base'])
    paint(stroke(P("594,398 584,370 590,344", False), 11), SK['line'])     # frown fold
def nose(g):
    n = P("590,384 606,376 622,392 634,420 658,446 682,468 688,496 672,516 650,523 632,533 606,532 588,524 562,520 543,502 544,476 562,458 580,440 586,412")
    m = fill(n)
    paint((m.shift(20, 20) & g) - m, SK['deep'])                                       # cast shadow, down to the right
    paint(m, lin((560, 390), (680, 520), '#CDD955', '#A9C545', '#8FB23C'))
    paint(fill(ell(610, 482, 56, 38)).blur(16) & m, '#E08F3A', .5)
    sh = m & (fill(P("622,384! 634,420 650,450 664,474 662,494 640,508 612,508 590,500 566,504 541,492! 540,540 720,540 720,430!")))
    paint(sh, SK['shade'])
    paint(fill(P("598,392 606,392 612,418 628,442 616,448 602,434 595,412")), SK['hi'], .95)
    paint(fill(ell(618, 468, 22, 12, 24)), '#F4F7B4')
    paint(fill(P("568,513 578,499 597,502 606,517 588,524")), SK['line']); paint(fill(P("642,519 652,507 668,501 673,509 660,519")), SK['line'])
    paint(stroke(P("578,460 556,460 541,482 543,506 562,521 588,524 606,534 632,535 652,524 674,517 688,497 683,470 660,448", False), 15, 'both', .45), SK['line'])
    paint(stroke(P("606,512 602,494 590,482", False), 8), SK['line'])
    paint(stroke(P("590,440 585,412 590,390", False), 9), SK['line'])
UP = "420,512! 470,538 530,557 600,563 664,552 712,528 746,494!"
LO = "746,494 750,542 722,592 668,634 600,650 528,640 466,600 430,556 420,512"
def mouth(g):
    up, lo = P(UP, False), P(LO, False); op = np.vstack([up, lo[1:-1]]); m = fill(op)
    paint((m.grow(17).shift(3, 3) - m.grow(9)), SK['line']); paint(m.grow(12), SK['base']); paint(m.grow(12) - m.grow(12).shift(-5, -6), SK['shade'])
    paint(edge(op, 9, (0, 1), .8), '#260713')
    paint(m, lin((0, 510), (0, 650), '#33081C', '#5E142A'))
    teeth(m, up, lo); tusks(g, m)
def teeth(m, up, lo):
    U = resample(up, 1); Lo = resample(lo, 1)[::-1]
    def row(path, cuts, hs, sgn):
        for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
            pa, da = along(path, a); pb, db = along(path, b); h = hs[i]; e = np.array([3.0, 0]); n = np.array([0, sgn])
            ta = pa + n * h; tb = pb + n * h
            q = P([tuple(pa + e * .3 - n * 14) + (1,), tuple((pa + ta) / 2 + e * .1), tuple(ta + e * 1.2 - n * 5), tuple(ta * .72 + tb * .28 + n * 2), tuple(ta * .28 + tb * .72 + n * 2), tuple(tb - e * 1.2 - n * 5), tuple((pb + tb) / 2 - e * .1), tuple(pb - e * .3 - n * 14) + (1,)], True)
            f = fill(q) & m; paint(edge(q, 6, (.4, sgn), .7) & m, BN['line']); paint(f, lin((520, 0), (740, 0), '#FFF8E4', '#FBEBC4', '#D9BC8E')); paint(f - f.shift(-5, 0), BN['shade'], .75)
    row(Lo, [.17, .27, .385, .50, .615, .72, .82], [20, 24, 27, 27, 24, 19], -1)
    row(U, [.02, .11, .205, .33, .47, .61, .735, .835, .92], [18, 26, 35, 43, 44, 38, 30, 21], 1)
    paint(fill(np.vstack([up, up[::-1] + (0, 15)])) & m, '#33081C', .62)               # shadow of the upper lip
def tusk(o, tipshade, hi, ridges):
    m = fill(o); paint(edge(o, 13, (.8, .5), .55), BN['line']); paint(m, lin((450, 480), (520, 640), '#FFFAE6', '#FBECC6', '#DDB278'))
    paint(m & tipshade, BN['shade']); paint(fill(hi), '#FFFFFF')
    for r in ridges: paint(stroke(P(r, False), 6, 'out') & m, BN['deep'], .85)
    return m
def tusks(g, m):
    a = P("470,622 455,588 447,554 449,522 460,490! 484,512 504,544 518,582 524,618 500,644")
    fill_a = fill(a); paint(fill_a.shift(16, 8) & m - fill_a, '#26050F', .75)
    tusk(a, fill(P("460,490 484,512 504,544 518,582 524,618 500,644 498,606 488,564 474,528")), P("457,540 460,520 466,526 465,548 472,576 464,578"), ["464,604 478,608 492,604", "458,584 469,587 479,584"])
    b = P("688,622 684,584 692,546 708,516 730,488! 744,520 748,556 740,594 726,618 706,634")
    fb = fill(b); paint(fb.shift(-9, 4) & m - fb, '#26050F', .6)
    tusk(b, fill(P("730,488 744,520 748,556 740,594 726,618 706,634 716,598 728,554 731,516")), P("699,564 706,544 711,546 705,566 703,590 697,586"), ["690,600 703,606 712,604"])
    # gold cap
    c = P("701,534! 710,512 730,482! 743,508 748,536! 732,545 714,543"); cm = fill(c)
    paint(edge(c, 10, (.8, .5), .6), BR['line']); paint(cm, lin((700, 500), (752, 520), BR['lit'], BR['base'], BR['shade'])); paint(cm - cm.shift(-11, -3), BR['shade'])
    paint(fill(P("712,522 727,498 728,506 720,526")), BR['hi'])
    r = P("695,532 724,541 752,533 754,547 724,557 693,547"); rm = fill(r); paint(edge(r, 9, (.5, .8), .6), BR['line']); paint(rm, lin((694, 0), (754, 0), BR['base'], BR['hi'], BR['base'], BR['shade']))
    # the lip that holds them
    la = P("446,600! 462,624 484,635 508,634 532,618! 544,638 530,660 498,670 464,654"); lb = P("672,622! 690,629 714,624 732,606 746,576! 758,602 744,634 714,653 686,650")
    for q, c in ((la, (SK['hi'], SK['lit'], SK['base'])), (lb, (SK['base'], SK['base'], SK['shade']))): lm = fill(q); paint(lm, lin((0, 612), (0, 660), *c)); paint(lm - lm.shift(-4, -11), SK['shade'])
    paint(stroke(P("445,597 462,624 484,636 508,635 534,616", False), 11), SK['line']); paint(stroke(P("671,621 690,630 714,625 732,607 746,574", False), 10), SK['line'])
    paint(stroke(P("456,652 490,674 524,668 546,644", False), 8), SK['line'])
SV = dict(hi='#F1EBE2', lit='#C2BAB8', base='#958B91', shade='#5F5463', deep='#463A4A', line=HR['line'])
FU = dict(hi='#F4D3A0', lit='#CE9A66', base='#9A6442', shade='#653A34', deep='#40232A', line='#25121A')
HD = dict(hi='#B9683A', lit='#93492D', base='#743727', shade='#522425', deep='#3B1A20', line='#260F17')

# ---------- plaits and beads
LOBE = P([(.1, -.45), (.62, -.5), (1.0, -.05), (1.03, .5), (.72, 1.08), (.12, 1.55), (-.62, 1.95, 1), (-.62, 1.5), (-.3, .95), (-.02, .45), (.02, 0)])
SHINE = P([(.52, -.02), (.74, .0), (.86, .28), (.8, .6), (.56, .9), (.62, .55), (.6, .25)])
def plait(sp, t0, t1, n, w, silver=1, side=1, skip=(), lw=8):
    """three-strand plait along a spine: every third lobe is the same strand, so one strand runs through it in silver. Lobes on the lit side carry the light."""
    d = (t1 - t0) / n; lob = [fill(warp(LOBE * ((side if i % 2 else -side), 1), sp, t0 + i * d, t0 + (i + 1) * d, w)) for i in range(n)]
    allm = None
    for m in lob: allm = m if allm is None else allm | m
    paint(allm.grow(lw * .45) | allm.shift(5, 7), HR['line'])
    for i, m in enumerate(lob):
        t = t0 + i * d; k = side if i % 2 else -side; sv = silver is not None and i % 3 == silver; c = SV if sv else HR; W_ = lambda s: warp(s * (k, 1), sp, t, t + d, w)
        lit = W_(SHINE).mean(0)[0] < along(sp, t + d * .6)[0][0] + 4
        paint(m.grow(3).shift(4, 11) & allm, HR['line'], .7); paint(m.grow(lw * .4) & allm.grow(lw * .5), c['line'])
        q = W_(np.array([[.6, 0], [-.3, 1.6]])); cc = (c['lit'], c['base'], c['shade']) if lit else (c['base'], c['shade'], c['deep']); paint(m, lin(q[0], q[1], *cc))
        paint(m - m.shift(-9, -11), c['shade'] if sv else c['deep'])
        paint(stroke(W_(P([(.36, -.3), (.44, .3), (.16, .95), (-.28, 1.5)], False)), 8) & m, c['shade'] if sv else c['deep'])
        paint(fill(W_(SHINE * ((1.05, 1.1) if lit else (.9, .8)) + ((0, 0) if lit else (.05, .1)))) & m, c['hi'] if lit else c['base' if sv else 'lit'], .95 if lit else .9)
    return allm
def local(sp, t, dy=0):
    p, d = along(sp, t); a = np.degrees(np.arctan2(d[1], d[0])) - 90; return lambda q: xf(q, p + d * dy, rot=a)
def bead(sp, t, w, h, c, coil=0):
    """a fat glossy bead across a plait (coil = number of brass rings instead)"""
    f = local(sp, t); n = max(coil, 1); r = h / n / 2 * (1.06 if coil else 1); k = w * .13; a = np.linspace(0, 2 * np.pi, 80, endpoint=False); pw = lambda v, e: np.sign(v) * np.abs(v) ** e
    for i in range(n):
        y = (i - (n - 1) / 2) * h / n; ww = w * (1 if not coil or i % 2 else 1.05); bend = lambda x: k * (1 - (x / ww) ** 2) - k * .4
        x = ww * pw(np.cos(a), .75 if coil else .62); q = f(np.c_[x, y + r * pw(np.sin(a), .8 if coil else .72) + bend(x)]); m = fill(q)
        paint(m.shift(3, 9) & C.alpha(), HR['line'], .5); paint(edge(q, 10, (.5, .9), .6), c['line'])
        p0, p1 = f(np.array([[-ww, y], [ww, y]])); paint(m, lin(p0, p1, c['base'], c['lit'], c['base'], c['shade'])); paint(m - m.shift(-5, -r * .5), c['shade'])
        g = np.linspace(-.72, .0, 14) * ww; paint(stroke(f(np.c_[g, y - r * .36 + bend(g)]), r * .5, 'both', .4) & m, c['hi'])
        if not coil: paint(fill(f(ell(ww * .16, y - r * .36 + k * .6, r * .13))) & m, c['hi'])
        paint((m - m.shift(-4, 0)) & fill(f(np.array([[ww * .6, y - r * 2], [ww * 1.3, y - r * 2], [ww * 1.3, y + r * .8], [ww * .6, y + r * .8]]))), RIM, .8)
def tassel(sp, t, w, h):
    f = local(sp, t); q = f(P([(-w * .75, -6), (-w * 1.0, h * .4), (-w * .72, h * .95, 1), (-w * .4, h * .74), (-w * .12, h * 1.12, 1), (w * .2, h * .8), (w * .5, h * 1.0, 1), (w * .95, h * .4), (w * .75, -6)]))
    m = fill(q); paint(edge(q, 9), HR['line']); paint(m, lin(f(np.array([[0, 0]]))[0], f(np.array([[0, h]]))[0], HR['base'], HR['lit'])); paint(m - m.shift(-8, -4), HR['shade'])
    paint(stroke(f(P([(-w * .1, 8), (-w * .2, h * .7)], False)), 5), HR['shade']); paint(stroke(f(P([(w * .4, 8), (w * .42, h * .6)], False)), 5), HR['shade']); paint(stroke(f(P([(-w * .5, 10), (-w * .66, h * .5)], False)), 6), HR['hi'])

NEAR = P("300,405 280,500 258,590 238,690 232,760 242,860 252,940 268,1040 284,1130 292,1210", False)
NEAR2 = P("262,440 210,540 176,625 136,700 116,775 106,870 102,955 104,1010", False)
FAR = P("742,392 778,480 798,590 810,680 814,775 806,860 798,940 792,1030 780,1110 768,1180 758,1250", False)
FAR2 = P("772,400 832,520 878,625 906,700 920,775 926,870 926,978 924,1030", False)
CROWN = P("268,356 236,300 244,222 288,152 362,98 448,68 536,60 618,72 682,114 726,176 752,240 762,300", False)
def side_plaits():
    plait(NEAR2, .10, .90, 11, lambda t: 40 - 8 * t, 2); plait(FAR2, .10, .90, 11, lambda t: 40 - 8 * t, 0)
    bead(NEAR2, .335, 45, 52, BL); bead(NEAR2, .60, 40, 56, BR, 3); tassel(NEAR2, .93, 28, 56); bead(NEAR2, .885, 37, 56, BR, 3)
    bead(FAR2, .37, 46, 52, BN); bead(FAR2, .61, 42, 54, RD); tassel(FAR2, .93, 28, 56); bead(FAR2, .885, 38, 56, BR, 3)
    plait(NEAR, .06, .93, 13, lambda t: 62 - 12 * t, 1); plait(FAR, .04, .93, 13, lambda t: 62 - 12 * t, 2)
    bead(NEAR, .235, 64, 76, BR, 3); bead(NEAR, .435, 62, 62, RD); bead(NEAR, .665, 58, 58, BL); tassel(NEAR, .945, 38, 76); bead(NEAR, .90, 48, 66, BR, 3)
    bead(FAR, .235, 66, 72, BL); bead(FAR, .455, 60, 76, BR, 3); bead(FAR, .655, 60, 58, BN); tassel(FAR, .945, 38, 76); bead(FAR, .90, 48, 66, BR, 3)
def crown():
    plait(CROWN, .0, .955, 19, 47, 1)
    bead(CROWN, .175, 54, 70, BR, 3); bead(CROWN, .40, 54, 50, BL); bead(CROWN, .70, 52, 50, RD); bead(CROWN, .865, 46, 58, BR, 3)
    tent()
def tent():
    o = P("526,2! 536,10 578,88! 572,98 480,98 474,88!"); m = fill(o); paint(m.shift(4, 10), HR['line'], .5); paint(edge(o, 13, (.5, .9), .7), BR['line'])
    paint(m, lin((490, 20), (570, 100), BR['lit'], BR['base'], BR['shade'])); i = P("526,26! 560,86! 492,86!"); paint(fill(i), BR['shade']); paint(fill(i) - fill(i).shift(3, 5), BR['deep'])
    paint(m - m.shift(-6, -7), BR['shade']); paint(fill(P("526,40! 548,84! 534,84! 526,62! 518,84! 504,84!")), BR['hi']); paint(stroke(P("519,18 486,80", False), 7), BR['hi'])

# ---------- hair combed back from the face
def hair():
    HL = P("318,398 334,352 362,310 402,274 446,244 490,214 530,194 566,186 606,190 650,208 698,236 732,276 752,318", False)      # hairline, left to right
    BK = P("250,350 240,268 262,196 306,140 372,96 450,70 536,60 610,72 676,112 718,176 744,236 762,290", False)          # under the crown plait
    def at(u, r, sw=.10):                                             # u: along the hairline, r: 0 hairline .. 1 plait; sw: how far the comb drags it to the back of the head
        a = along(HL, min(max(u, 0), 1))[0]; b = along(BK, min(max(u - sw, 0), 1))[0]; d = b - a; return a + d * r + np.array([d[1], -d[0]]) * (.22 * 4 * r * (1 - r) * (1 if u < .82 else -.4))
    tr = [0, .10, .235, .375, .51, .635, .765, .90, 1]; hl = []                                    # the brow edge swells a little between the troughs
    for a, b in zip(tr, tr[1:]):
        for k in np.linspace(0, 1, 16, endpoint=False): p, d = along(HL, a + (b - a) * k); hl.append(p + np.array([-d[1], d[0]]) * (11 * np.sin(np.pi * k) ** .6 - 2))
    o = np.vstack([hl, HL[-1:], BK[::-1]]); m = fill(o)
    paint(m.shift(6, 17) & fill(HEAD), SK['deep']); paint(_edge(o, 13, (.2, 1), .5), HR['line']); paint(m, lin((300, 120), (720, 330), HR['lit'], HR['base'], HR['base'], HR['shade']))
    def sweep(u0, u1, r0, r1, wd, col, al=1., pk=.45):
        """one long comb stroke from (u0, r0) at the brow to (u1, r1) at the plait, wd px wide, thin at both ends"""
        r = np.linspace(0, 1, 30); q = np.array([at(u0 + (u1 - u0) * k, r0 + (r1 - r0) * k) for k in r]); f = np.minimum(r / pk, (1 - r) / (1 - pk)); paint(ribbon(q, wd * np.sin(np.pi / 2 * np.clip(f, 0, 1)) ** .8 + .3) & m, col, al)
    for u, wd in ((.10, 30), (.235, 36), (.375, 36), (.51, 32), (.635, 32), (.765, 34), (.90, 26)): sweep(u, u, -.06, 1.1, wd, HR['deep'], 1, .7)          # troughs between the locks
    for u, wd in ((.165, 26), (.30, 30), (.44, 28), (.57, 24)): sweep(u, u - .005, .10, .86, wd, HR['lit']); sweep(u - .012, u - .016, .22, .70, wd * .42, HR['hi'])       # light rolls over each lock
    for u, wd in ((.70, 22), (.835, 18)): sweep(u, u, .14, .8, wd, HR['lit'], .8)
    for u, wd in ((.275, 24), (.468, 13), (.66, 17)): sweep(u, u - .01, -.02, 1.05, wd, SV['base'], 1, .5); sweep(u - .006, u - .016, .1, .8, wd * .5, SV['hi'])     # silver strands
    return m
# ---------- ears
def ring(x, y, r, w, rot=0):
    for c, ww in ((BR['line'], w + 9), (BR['base'], w)): paint(ribbon(np.vstack([ell(x, y, r, r * 1.06), ell(x, y, r, r * 1.06)[:1]]), np.full(73, ww)), c)
    a = np.radians(np.linspace(200, 290, 20)); paint(stroke(np.c_[x + r * np.cos(a), y + r * 1.06 * np.sin(a)], w * .55), BR['hi']); a = np.radians(np.linspace(10, 110, 20)); paint(stroke(np.c_[x + (r + 2) * np.cos(a), y + (r + 2) * 1.06 * np.sin(a)], w * .7), BR['shade'])
def ear_far():
    ring(756, 428, 24, 9)
    o = P("690,340 742,316 790,300 828,292! 812,334 786,376 752,408 700,420"); m = fill(o); paint(edge(o, 12, (.5, .9)), SK['line']); paint(m, lin((700, 340), (820, 300), SK['base'], SK['lit']))
    i = P("716,366 752,338 800,308! 784,344 756,378 720,398"); paint(fill(i), lin((710, 380), (800, 310), '#B0563F', '#C98A4A')); paint(fill(i) - fill(i).shift(4, 8), '#7F3A38'); paint((m - m.shift(-6, -5)) - fill(i), RIM, .9)
def ear_near(g):
    ring(222, 460, 30, 11)
    o = P("352,346! 316,340 262,340 180,341 88,338! 132,376 176,408 194,414 199,432! 214,430 250,452 282,470 300,492 324,498 342,482 350,452"); m = fill(o)
    paint((m.shift(3, 20) & C.alpha()) - fill(HEAD), '#10191A', .55)
    lo = P("88,338! 132,376 176,408 194,414 199,432! 214,430 250,452 282,470 300,492 324,498 342,482 350,456", False)
    paint(fill(o).grow(3) - fill(HEAD), SK['line']); paint(stroke(lo, 17, 'none'), SK['line']); paint(m, lin((100, 330), (330, 440), SK['hi'], SK['lit'], '#A6C446')); paint((m - m.shift(-3, -14)) & fill(L("0,300 338,300 338,600 0,600")), SK['shade'])
    i = P("336,392! 306,374 262,364 206,358 134,354! 190,386 240,410 284,434 304,452 316,440! 316,416"); im = fill(i); paint(im, lin((150, 360), (330, 440), '#D98E48', '#B9593E', '#84333A')); paint(im - im.shift(8, 15), '#5E2230'); paint(stroke(P("134,354 206,358 262,364 306,374 338,394", False), 11, 'both', .7), SK['line'])
    paint(stroke(P("284,434 304,454 318,462 334,458", False), 9, 'both'), SK['line'])                                      # crease over the lobe
    tr = P("372,398! 346,396 324,408 316,424 326,440 346,444 372,446!"); paint(fill(tr), lin((318, 400), (372, 440), SK['lit'], '#B2CA48'))
    paint(fill(ell(368, 396, 16, 56)).blur(9) & fill(L("322,300 460,300 460,520 330,500")), '#BFCC4C')                  # the ear melts into the cheek
    paint(stroke(P("350,394 326,405 315,424 326,441 348,446", False), 11, 'both', .7), SK['line'])    # tragus: a flap growing out of the cheek
# ---------- neck, clothes, fur
def neck():
    o = P("408,640 740,640 690,760 660,860 672,930 430,930 446,860 434,760"); m = fill(o); paint(m, lin((430, 0), (680, 0), SK['shade'], SK['deep'], SK['line']))
    paint(fill(P("380,640 780,640 760,800! 700,838 600,862 520,850 430,790!")) & m, SK['line'], .85)
    paint(stroke(P("486,860 500,884 524,900", False), 10), SK['line']); paint(stroke(P("640,858 622,880 596,896", False), 10), SK['line'])
def clothes():
    paint(fill(L("380,900 760,900 1000,1290 200,1290")), lin((400, 1000), (760, 1280), '#B02A36', '#8E1F33', '#6A1430'))
    for q in ("560,1090 520,1180 470,1290", "600,1110 612,1200 600,1290", "650,1160 690,1230 700,1290"): paint(stroke(P(q, False), 14, 'in'), '#5E1230')
    paint(fill(P("548,1100 590,1120 640,1190 600,1170 560,1180 510,1240 530,1160")), '#D2404A', .8)
    # hide, picture right then left, crossing under the disc
    r = P("560,900! 720,890 1040,960! 1040,1300! 800,1300! 700,1190 610,1104 520,1060 440,1010!"); l = P("400,880! 520,900 570,960 586,1040 540,1110 480,1196 410,1300! -20,1300! -20,900!")
    for q, d in ((r, 0), (l, 1)):
        m = fill(q); paint(m.shift(10, 14) & C.alpha(), '#3A0A20', .5); paint(edge(q, 13, (.2, .9)), HD['line']); paint(m, lin((0, 950), (0, 1280), HD['lit'], HD['base'], HD['shade']) if d else lin((560, 950), (960, 1280), HD['base'], HD['shade'], HD['deep']))
        paint(m - (m.shift(-14, -8) if d else m.shift(12, -12)), HD['hi'] if not d else HD['shade'], .75)
    for q, w in (("40,1190 120,1200 210,1250 250,1300", 12), ("330,1130 380,1190 400,1250", 10), ("860,1200 910,1230 940,1300", 12), ("60,1240 100,1256 130,1300", 9)): paint(stroke(P(q, False), w, 'both'), HD['deep'], .8)
    for x, y, a in ((548, 1104, -52), (620, 1150, -52), (690, 1216, -50), (752, 1276, -48)): 
        for q, c in ((ell(x, y, 27, 9, a), HD['line']), (ell(x, y, 23, 6, a), BN['lit'])): paint(fill(q), c)
        paint(fill(ell(x + 3, y + 3, 20, 3, a)), BN['shade'])
def necklace():
    c = P("424,868 500,884 590,886 676,868 684,900 600,922 500,920 420,900"); paint(edge(c, 11), HD['line']); m = fill(c); paint(m, lin((0, 866), (0, 922), HD['lit'], HD['base'])); paint(m - m.shift(0, -12), HD['shade'])
    paint(stroke(P("410,892 460,930 550,950 640,930 690,890", False), 15, 'none'), HD['line']); paint(stroke(P("410,892 460,930 550,950 640,930 690,890", False), 7, 'none'), BN['shade'])
    for x, y, a, s in ((436, 912, 14, .92), (486, 936, 8, 1.05), (614, 936, -8, 1.05), (664, 910, -14, .92)):
        f = lambda q: xf(P(q), (x, y), s, a); o = f("-20,-20 0,-28 20,-20 24,0 18,40 0,92! -18,44 -24,0"); m = fill(o); paint(m.shift(5, 8), HD['line'], .5); paint(edge(o, 11, (.8, .5)), BN['line']); paint(m, lin((0, y - 20), (0, y + 90), BN['base'], BN['lit'], BN['base'])); paint(m - m.shift(-9, -2), BN['shade'])
        paint(fill(f("-12,2 -6,-2 -4,30 -8,48 -13,28")), '#FFFFFF'); paint(fill(f("-22,-20 0,-30 22,-20 24,-6 0,2 -24,-6")), BR['base']); paint(edge(f("-22,-20 0,-30 22,-20 24,-6 0,2 -24,-6"), 6), BR['line'])
def disc():
    x, y, r = 549, 1022, 82; o = ell(x, y, r); m = fill(o); paint(m.shift(7, 12), '#3A0A20', .5); paint(edge(o, 14, (.5, .9), .7), BR['line']); paint(m, lin((490, 960), (610, 1090), BR['hi'], BR['lit'], BR['base'], BR['shade']))
    i = fill(ell(x, y, r - 15)); paint(i.grow(2), BR['deep']); paint(i, lin((490, 960), (610, 1090), BR['shade'], BR['base'], BR['lit'])); paint(i - i.shift(5, 8), BR['deep'], .55)
    for d, c, w in (((4, 6), BR['deep'], 13), ((0, 0), BR['line'], 17), ((0, 0), BR['hi'], 10)):
        for q in ("562,968 506,1056", "536,968 592,1056", "500,1054 598,1054"): paint(ribbon(resample(L(q) + d), np.full(len(resample(L(q))), w)), c)
    paint(fill(P("549,1010! 562,1048! 536,1048!")), BR['line']); a = np.radians(np.linspace(185, 265, 30)); paint(stroke(np.c_[x + 74 * np.cos(a), y + 74 * np.sin(a)], 8), '#FFFBE0')

def side_shadow():
    a = C.alpha(); th = lambda q, w0, w1: ribbon(resample(q, 4) + (28, 26), np.linspace(w0, w1, len(resample(q, 4))))
    m = None
    for q, w0, w1 in ((NEAR2, 76, 58), (NEAR, 122, 92), (FAR, 122, 92), (FAR2, 76, 58)): k = th(q, w0, w1) & a; m = k if m is None else m | k
    paint(m, '#1C0E18', .6)

LOCK = P([(-.62, -.12), (-.98, .16), (-.94, .5), (-.74, .84, 1), (-.6, .66), (-.3, .84), (.26, 1.1, 1), (.16, .84), (.3, .7), (.84, .94, 1), (.86, .52), (.98, .2), (.66, -.12)])
LOCK1 = P([(-.62, -.12), (-.98, .16), (-.94, .48), (-.5, .8), (.4, 1.1, 1), (.3, .82), (.46, .68), (.96, .76, 1), (.9, .42), (.94, .16), (.66, -.12)])
def lock(x, y, ln, w, ang, bend, tone, two=0, rim=0):
    """one lock of fur: root, length, half width, angle (0 = down, + = to the right), how far the tip swings, tone 0..1"""
    r = np.radians(ang); d = np.array([np.sin(r), np.cos(r)]); n = np.array([d[1], -d[0]]); p = np.array([x, y], float); k = (np.sign(bend) or 1, 1)
    sp = P([tuple(p), tuple(p + d * ln * .5 - n * bend * .12), tuple(p + d * ln + n * bend)], False); W_ = lambda q: warp(q * k, sp, 0, 1, w); q = W_(LOCK if two else LOCK1); m = fill(q); c = {i: mix(FU['deep'], v, tone) for i, v in FU.items()}
    paint(m.shift(7, 18) & C.alpha(), FU['line'], .55); paint(edge(q, 12, (.5, .9), .4), FU['line'])
    paint(m, lin(sp[0], sp[-1], c['shade'], c['base'], c['lit'], c['lit'])); paint(m - m.shift(-15, -6), c['shade'])
    if k[0] > 0: g = P([(-.74, .3), (-.6, .52), (-.1, .8), (.22, .9, 1), (-.02, .66), (-.42, .42), (-.6, .22)])
    else: g = P([(.72, .34), (.62, .56), (.1, .8), (-.2, .92, 1), (.0, .7), (.4, .5), (.56, .28)]) * (-1, 1)
    if tone > .6: paint(fill(W_(g)) & m, c['hi'], .9)
    for q in (("in", (-.1, .3), (-.2, .5), (-.02, .82)), ("in", (.5, .2), (.36, .45), (.3, .7))) if two else (("in", (.3, .2), (.2, .5), (.32, .8)),): paint(stroke(W_(P(q[1:], False)), 9, 'both') & m, c['shade'])
def row(line, n, ln, w, ang, bend, tone, seed, rim=0):
    """a row of locks along a line, drawn from the outside in; ang = (first, last)"""
    R = np.random.RandomState(seed); B = P(line, False)
    for i in range(n):
        f = (i + .5 + R.uniform(-.16, .16)) / n; k = (1., .8, .94, .74)[i % 4] * R.uniform(.95, 1.05); p, _ = along(B, f)
        lock(p[0], p[1] + R.uniform(-8, 8), ln * k, w * (.86 + .2 * R.rand()), ang[0] + (ang[1] - ang[0]) * f + R.uniform(-6, 6), (bend[0] + (bend[1] - bend[0]) * f) * k, tone, i % 3 == 1, rim if f < .4 else 0)
def fur():
    paint(fill(L("-60,790 60,740 200,680 340,640 450,700 450,1010 300,1060 -60,1040")), FU['deep']); paint(fill(L("1090,790 960,740 830,680 700,640 640,700 640,960 760,1040 1090,1040")), FU['deep'])
    row("-50,960 80,990 230,1000 360,980 440,920", 7, 200, 62, (-16, 4), (-50, 30), .55, 3); row("1080,960 950,994 810,1000 700,960 650,890", 7, 195, 62, (16, -4), (50, -30), .34, 4)
    row("-50,850 80,880 230,892 350,876 436,800", 7, 200, 62, (-22, 4), (-52, 32), .82, 5); row("1072,850 950,880 810,892 700,860 650,770", 7, 200, 62, (22, -4), (52, -32), .52, 6)
    row("-40,752 90,766 230,776 340,766 420,700", 6, 200, 64, (-32, 6), (-54, 32), 1.0, 7); row("1070,752 940,766 810,776 710,750 650,680", 6, 195, 64, (32, -6), (54, -32), .68, 8)
def ruff():
    for q in ((470, 724, 150, 40, 8, 30, .45), (424, 700, 190, 52, 8, 38, .7, 1), (366, 664, 200, 56, 2, 32, 1.0), (312, 640, 170, 50, -4, -28, .9),
              (640, 726, 146, 38, -8, -28, .35), (684, 700, 185, 50, -6, -36, .5, 1), (742, 664, 190, 54, -2, -28, .62), (792, 640, 160, 48, 4, 26, .5)): lock(*q)
    # the head and the plaits throw one big shadow over the fur
    a = C.alpha(); paint(fill(P("380,640! 800,640! 792,716 730,782 650,824 560,832 480,812 420,764 372,700")) & a, '#1C0E18', .72)
if __name__ == '__main__':
    clothes(); fur(); neck(); necklace(); ruff(); side_shadow(); disc(); paint(fill(P("660,150 760,200 772,300 760,372 730,400 690,300")), HR['deep']); ear_far(); side_plaits(); g = head(); ear_near(g); face(g); hair(); crown()
    save(C.out(), sys.argv[1] if len(sys.argv) > 1 else 'final.png')
