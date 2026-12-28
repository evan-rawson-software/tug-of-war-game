"""War Poster: Magra as a five-ink screen print. Every form is a hard flat shape placed by hand; no outlines, no 3D render used.
Run:  python3 magra_poster.py [folder]   ->  final.png (bust, clear background) and back.png (rays, war tent, camp), 1024 x 1280, about 4 s.
Needs vec.py beside it (paths only). All coordinates are canvas pixels.
How it prints: put() writes an ink number per pixel at 3x; prints() then separates the inks, shifts each by SHIFT px and lays them down with uneven ink.
A second commander: new shape lists for face(), eyes(), nose(), mouth(), ears, hair() and clothes() (the hand work), new spines and beads for the plaits.
Reusable as is: put/mask/halftone, eye(), rope()/plait(), bead(), tassel(), tuft() (fur), hoop(), prints(), and sheet() with another emblem than the tent."""
import sys; import numpy as np, cv2
from vec import P, L, xf, ell, along, resample, warp, arclen, rgb
W, H, S = 1024, 1280, 3
# the five inks, in printing order (paper first)
B, O, M, R, D = range(5); NONE = 9
INK = ['#EFE0BE', '#E09A2F', '#7F9438', '#C5341F', '#2A1830']
SHIFT = [(0, 0), (1.6, -1.2), (-1.8, 1.0), (1.4, 1.8), (0, 0)]                # misregistration of each ink, px
A = np.full((H * S, W * S), NONE, 'u1')                                       # which ink shows at each point

def mask(*paths):
    m = np.zeros(A.shape, 'u1')
    for p in paths:
        if isinstance(p, str): p = P(p)
        cv2.fillPoly(m, [np.round(np.asarray(p) * S * 16).astype('i4')], 1, cv2.LINE_8, 4)
    return m
def put(ink, *paths, clip=None):
    """lay flat shapes of one ink (paths or path strings), optionally only inside a mask"""
    for p in paths:
        if isinstance(p, str): p = P(p)
        q = np.asarray(p) * S; x0, y0 = np.maximum(np.floor(q.min(0)).astype(int) - 1, 0); x1, y1 = np.minimum(np.ceil(q.max(0)).astype(int) + 2, (W * S, H * S))
        if x1 <= x0 or y1 <= y0: continue
        b = np.zeros((y1 - y0, x1 - x0), 'u1'); cv2.fillPoly(b, [np.round((q - (x0, y0)) * 16).astype('i4')], 1, cv2.LINE_8, 4)
        if clip is not None: b &= clip[y0:y1, x0:x1]
        A[y0:y1, x0:x1][b > 0] = ink
def halftone(ink, clip, f, pitch=9, ang=30, only=None):
    """dots of an ink inside a mask; f(X, Y) = how much of the area they cover, 0..1"""
    ys, xs = np.nonzero(clip[::S, ::S]); 
    if len(xs) == 0: return
    a = np.radians(ang); X, Y = np.meshgrid((np.arange(W * S) + .5) / S, (np.arange(H * S) + .5) / S); u = (X * np.cos(a) + Y * np.sin(a)) / pitch; v = (-X * np.sin(a) + Y * np.cos(a)) / pitch
    d = np.hypot(u - np.round(u), v - np.round(v)); m = (clip > 0) & (d < np.sqrt(np.clip(f(X, Y), 0, 1) / np.pi))
    if only is not None: m &= np.isin(A, only)
    A[m] = ink

def grow(m, r): return cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * round(r * S) + 1,) * 2))
def shift(m, dx, dy): return cv2.warpAffine(m, np.float32([[1, 0, dx * S], [0, 1, dy * S]]), m.shape[::-1], flags=cv2.INTER_NEAREST)

# ---------- face: light falls from the upper right
HEAD = P("424,252! 500,190! 640,184! 708,246! 744,326! 732,376! 766,446! 760,516! 776,566 768,650 708,728! 612,762 512,750 392,690 330,596 312,480! 338,380!")
CORE = "400,240! 470,240! 424,322! 398,372! 444,414! 396,448! 374,486 370,550 398,628 470,694 560,732 660,740! 612,800! 512,790! 440,726 376,658 344,580 340,488! 364,392!"
def face():
    put(D, "490,160! 660,160! 660,210! 490,210!", grow_path(HEAD, 8) + (-8, 16), grow_path(HEAD, 7)); h = mask(HEAD); put(M, HEAD)
    # core shadow: temple, hollow of the cheek, jaw. A strip of reflected light stays along the edge
    put(D, CORE, clip=h)
    # sunlit planes
    put(O, "600,170! 660,170! 760,240! 712,290! 700,276! 650,258! 616,252!", clip=h)
    # forehead folds
    put(D, "468,264! 530,244 596,260! 640,264 694,252! 642,278 594,274! 532,258!", "504,222! 550,210 600,222! 656,224! 602,234 550,222!")
    put(R, "552,170! 588,170! 604,250! 624,326! 600,350! 580,300! 566,240!")                                      # war paint: stripe
    put(D, "526,494! 474,470 408,482 384,524 396,580! 422,628! 412,564 420,522 470,490 520,502!")                 # laughter fold
    eyes(h); nose(h); mouth(h)
    put(R, "340,462! 414,436! 444,446! 438,466! 412,460! 348,484!", "342,502! 404,480! 402,504! 352,524!", "720,418! 764,428! 766,448! 722,438!", "726,452! 770,464! 768,484! 730,470!", clip=h)
def tuft(x, y, ln, w, ang, ink, lit=.42):
    """one big blade of fur: dark, with a single sunlit facet of width `lit` down its right side"""
    a = np.radians(ang); d = np.array([np.sin(a), np.cos(a)]); m = np.array([d[1], -d[0]]); T = lambda q: np.array([x, y]) + q[:, :1] * w * m + q[:, 1:] * ln * d
    put(D, T(L("1.14,-.1 1.1,.5 .74,.86 .1,1.07 -.56,.8 -1.06,.5 -1.1,-.1")))
    k = 1 - lit * 2; put(ink, T(P([(.86, -.04, 1), (1.0, .28), (.94, .56, 1), (.72, .47, 1), (.60, .74), (.08, 1.0, 1), (k * .75, .62), (k, .3)])))
def eye(shape, x, y, r):
    """almond, iris cut by the lid, the lid's shadow along the top, one catchlight on the side of the sun"""
    c = mask(shape); put(B, shape); put(D, ell(x, y, r), clip=c); put(O, ell(x, y, r - 5), clip=c); put(D, ell(x, y, r * .48), clip=c)
    A[(c & (1 - shift(c, 0, 7))) > 0] = D; put(B, ell(x + r * .36, y - r * .22, r * .26))
def eyes(h):
    # one recipe for both: brow, lit lid with the sun on its right half, lash line, squinting lower lid, bag
    # near eye
    put(D, "412,424! 444,384 498,364 554,374! 594,400! 602,440! 560,460 510,468 460,458!")
    put(M, "436,404! 466,382 506,372 548,384 578,414! 540,396 500,391 462,400!"); put(O, "506,372! 548,384 578,414! 548,399 512,391!")
    eye("440,424! 474,402 516,395 556,408 578,436! 548,446 504,449 466,441!", 512, 418, 30)
    put(M, "452,452! 500,464 552,460 588,446! 566,468 520,480 478,472!"); put(D, "442,456! 474,480 520,490 568,476! 590,456! 580,480 524,502 474,492!")
    put(D, "360,378! 392,336! 446,314 512,322 566,350! 596,386! 590,398! 546,372 492,352 430,352! 386,370!")
    # far eye, open under the cocked brow
    put(D, "604,428! 624,376! 668,350! 716,364! 740,414! 708,442 664,454 626,444!")
    put(M, "624,398! 640,370 670,356 704,370 722,402! 700,384 670,376 644,384!"); put(O, "664,356! 690,360 712,378 724,404! 704,386 672,376!")
    eye("618,422! 640,396 674,384 706,396 722,418! 698,432 662,437 634,432!", 668, 406, 28)
    put(M, "630,442! 664,450 706,440! 690,456 660,462 640,456!"); put(D, "628,448! 660,468 694,462 718,440! 708,464 664,480 636,466!")
    put(D, "600,384! 606,330! 646,284! 708,272! 760,308 780,342! 742,324! 700,304! 660,318! 634,348! 622,388!", clip=h)
def nose(h):
    # a solid wedge: sunlit top plane, green side, two nostrils inside it, and the shadow it throws on the lip
    put(D, "546,508! 580,526 610,536 640,540 676,530 706,506! 712,516 690,546 640,560 590,550 556,532!", clip=h)
    n = "592,392! 640,384! 672,436 704,470 712,496 698,514 668,520 640,532 606,528 580,520 554,514 540,494 546,472 570,456 588,436!"; put(M, n)
    put(D, "580,380! 604,392! 610,432! 598,462! 586,446!", "590,460! 562,452 538,470 532,494 548,516! 549,496 560,474 578,466!")                  # shadow side of the bridge, crease of the wing
    put(O, "616,388! 640,386! 668,430 700,464 704,488! 676,498! 646,488 626,462!"); put(B, ell(672, 464, 16, 10, 38))
    put(D, "566,506! 576,492 594,490 610,504! 606,514! 588,508!", "654,512! 664,500 684,498! 698,494! 690,508 672,512!")                               # nostrils
UP = P("416,494! 440,522 480,540 536,557 600,564 664,555 712,530 740,506 752,480!", False); LO = P("752,480! 750,540 718,588 666,622 600,634 530,624 466,590 430,546 416,494!", False)
def mouth(h):
    op = np.vstack([UP, LO[1:-1]]); m = mask(op); put(D, grow_path(op, 5)); put(D, op)
    def row(path, cuts, hs, gap=2.4):
        for a, b, t in zip(cuts, cuts[1:], hs):                                                          # upper teeth, rounded at the corners
            pa, pb = along(path, a)[0], along(path, b)[0]; g = np.array([gap, 0]); n = np.array([0, 1])
            put(B, P([tuple(pa + g - 5 * n) + (1,), tuple(pb - g - 5 * n) + (1,), tuple(pb - g * 1.3 + n * (t - 14)) , tuple(pb - g * 4 + n * (t - 2)), tuple((pa + pb) / 2 + n * (t + 1)), tuple(pa + g * 4 + n * (t - 2)), tuple(pa + g * 1.3 + n * (t - 14))]), clip=m)
    row(UP, [.03, .12, .215, .335, .46, .60, .725, .825, .91], [20, 28, 40, 50, 53, 48, 38, 26])
    # lower lip, chin
    put(O, "600,646! 660,636 706,608! 714,620! 664,652 602,662!"); put(D, "530,664! 600,690 660,682 712,640! 704,684 656,708 604,712 552,698!")
    put(O, "652,722! 706,694! 738,640! 756,592! 800,592! 800,760! 652,790!", clip=h)
    put(R, "586,706! 608,706! 612,752! 590,752!", "630,704! 652,700! 658,746! 636,750!", "672,694! 690,684! 698,724! 680,736!")
    put(D, ell(437, 514, 10, 20), ell(582, 452, 12, 12), clip=grow(mask(HEAD), 0))
    # tusks
    near = "468,622! 446,578 441,530 452,480! 486,510 512,560 520,610! 498,644!"; put(D, grow_path(near, 6)); put(B, near); put(O, "468,622! 446,578 441,530 452,480! 461,532 476,582 498,644!")
    far = "696,622! 688,582 700,540 734,484! 752,512 754,548 742,592 722,622! 708,634!"; put(D, grow_path(far, 6)); put(B, far); put(O, "696,622! 688,582 700,540 734,484! 718,534 708,580 708,634!")
    put(O, "700,540! 712,512 734,482! 750,508 754,540! 728,549!"); put(B, "728,514! 736,494! 747,512 748,534! 732,540!"); put(D, "692,534! 728,549! 762,536! 762,545! 728,559! 692,544!")
    # the lip that holds them
    put(M, "444,598! 478,628 512,630 538,610! 548,636 528,662 490,670 456,648!", "690,632! 704,634 726,624 750,588! 766,592 756,630 726,654 686,650!")
    put(D, "438,588! 478,618 512,620 540,600! 538,614 512,633 478,631 446,606!", "674,618! 698,626 722,614 750,574! 754,590 728,626 700,638 678,628!", "456,652! 490,672 530,662 550,636! 546,668 512,686 482,680!")
def grow_path(p, r):
    p = P(p); c = p.mean(0); q = resample(np.vstack([p, p[:1]]), 2)[:-1]; d = np.gradient(q, axis=0); d /= np.hypot(*d.T)[:, None] + 1e-9; n = np.c_[d[:, 1], -d[:, 0]]; n *= np.sign(np.sum(n * (q - c))); return q + n * r

# ---------- ears
def ear_far():
    put(M, "690,340! 740,316! 828,292! 790,372! 742,412! 690,420!"); put(D, "690,360! 750,336! 806,312! 768,360! 730,400! 690,410!"); put(O, "828,292! 790,372! 742,412! 736,402! 776,364! 806,310!")
    hoop(752, 430, 25, 8)
def hoop(x, y, r, w): put(D, np.vstack([ell(x, y, r + 5), ell(x, y, r - w - 4)[::-1]])); a = np.radians(np.linspace(-180, 180, 73)); c = np.c_[np.cos(a), np.sin(a)]; put(O, np.vstack([c * r, c[::-1] * (r - w)]) + (x, y))
def ear_near():
    hoop(222, 458, 36, 12)
    put(D, "360,470! 330,492! 262,470! 206,440! 196,424! 178,414! 80,334! 200,370!")
    put(M, "366,344! 316,340! 88,338! 178,402! 200,404! 206,424! 262,452! 326,472! 372,470!"); put(D, "322,428! 306,396! 262,378! 176,364! 222,392! 268,414! 296,440!"); put(M, "296,440! 310,410! 344,406! 356,440! 340,460! 312,454!")
    put(O, "88,338! 296,340! 270,350! 140,350!")

# ---------- hair
LEAF = P([(-.30, -.42, 1), (.45, -.34), (1.0, .08), (.98, .62), (.50, 1.12), (-.42, 1.55, 1), (-.10, .9), (-.14, .2)])          # one strand of the rope, right-hand side
BODY = [P([(-.40, -.36, 1), (.36, -.24), (x, .16), (x - .05, .62), (.36, 1.08), (-.50, 1.54, 1), (-.22, .9), (-.26, .22)]) for x in (.70, .84)]       # its shaded body: what stays light is the shoulder, broad on the sunny side
def plait(sp, t, d, w, k, sun=1):
    """one strand of a plait: a fat dark leaf that locks over the one before, light along its shoulder"""
    W_ = lambda q: warp(q * (k, 1), sp, t, t + d, w); q = W_(LEAF)
    put(D, grow_path_(q, 5)); put(B, q); put(D, W_(BODY[0 if k == -sun else 1]))
def grow_path_(q, r): q = resample(np.vstack([q, q[:1]]), 2)[:-1]; d = np.gradient(q, axis=0); d /= np.hypot(*d.T)[:, None] + 1e-9; n = np.c_[d[:, 1], -d[:, 0]]; n *= np.sign(np.sum(n * (q - q.mean(0)))); return q + n * r
def local(sp, t): p, d = along(sp, t); a = np.degrees(np.arctan2(d[1], d[0])) - 90; return lambda q: xf(np.asarray(q, float), p, rot=a)
def bead(sp, t, w, h, ink, n=1, sun=1):
    """bead (or n brass rings): flat colour, dark on the side away from the sun, one strip of light"""
    f = local(sp, t); r = h / 2; k = w * .12; X = lambda a, b: np.linspace(a, b, 12) * w * sun; arc = lambda x, y: np.c_[x, y + k * (1 - (x / w) ** 2) - k * .5]
    band = lambda a, b, y0, y1: f(np.vstack([arc(X(a, b), y0), arc(X(b, a), y1)]))
    put(D, band(-1.12, 1.12, -r - 6, r + 8)); put(ink, band(-1, 1, -r, r)); put(D if ink != B else O, band(-1, -.7, -r, r))
    if ink != B: put(B, band(.36, .64, -r + (0 if n > 1 else h * .16), r - (0 if n > 1 else h * .3)))
    for i in range(1, n): put(D, band(-1, 1, -r + h * i / n - 2.2, -r + h * i / n + 2.2))
PITCH = 58
def rope(sp, w, stops, first=0, sun=1, pitch=PITCH):
    """plait between the beads: stops = [(from, to), ...]. A whole number of strands goes into each stretch, so the rhythm never breaks at a bead"""
    ln = arclen(sp)[-1]; j = first
    for a, b in stops:
        n = max(2, round((b - a) * ln / pitch))
        for i in range(n): plait(sp, a + (b - a) * i / n, (b - a) / n, w, 1 if j % 2 else -1, sun); j += 1
def tassel(sp, t, w, h):
    f = local(sp, t); put(D, f([(-w * .8, -6), (-w * 1.05, h * .6), (-w * .7, h), (-w * .4, h * .8), (0, h * 1.14), (w * .3, h * .82), (w * .65, h * 1.02), (w * 1.0, h * .55), (w * .8, -6)]))
    put(B, f([(w * .2, 6), (w * .5, 6), (w * .78, h * .55), (w * .62, h * .86), (w * .4, h * .6)]))
NEAR = P("286,405 262,500 236,590 212,690 206,770 216,860 232,950 252,1040 270,1130 280,1210", False)
FAR = P("752,392 794,480 822,590 838,680 842,775 836,860 824,950 812,1040 796,1130 784,1190 776,1250", False)
CROWN = P("268,356 236,300 244,222 288,152 362,98 448,68 536,60 618,72 682,114 726,176 752,240 762,300", False)
def side_plaits():
    th = lambda a, b: (lambda t: a - b * t)
    for q, e in ((NEAR, .97), (FAR, .97)): c = resample(q, 6); c = c[:int(len(c) * e)]; put(D, *[ell(x - 6, y + 6, 74 - 14 * i / len(c), 60) for i, (x, y) in enumerate(c)])
    rope(NEAR, th(74, 14), ((.135, .20), (.285, .40), (.475, .865))); rope(FAR, th(74, 14), ((.02, .20), (.28, .415), (.505, .865)), 1)
    bead(NEAR, .235, 70, 76, O, 3); bead(NEAR, .435, 68, 56, R); tassel(NEAR, .945, 42, 80); bead(NEAR, .90, 54, 68, O, 3)
    bead(FAR, .235, 72, 60, B); bead(FAR, .455, 67, 74, O, 3); tassel(FAR, .945, 42, 80); bead(FAR, .90, 54, 68, O, 3)
def hair():
    HL = P("316,400! 340,346 370,300 412,262 460,232 504,204 540,186 572,178! 612,184 656,206 700,242 732,282 752,322!", False); BK = P("250,350 240,268 262,196 306,140 372,96 450,70 536,60 610,72 676,112 718,176 744,236 766,300", False)
    put(D, np.vstack([HL, BK[::-1]]))
    def at(u, r, sw=.11): a = along(HL, u)[0]; b = along(BK, max(u - sw, 0))[0]; d = b - a; return a + d * r + np.array([d[1], -d[0]]) * (.8 * r * (1 - r))
    for u, wd, r0, r1 in ((.15, 15, .05, .95), (.265, 19, .05, 1.), (.385, 17, .06, 1.), (.50, 15, .06, 1.), (.615, 14, .07, 1.), (.73, 15, .08, 1.), (.85, 12, .1, 1.)):          # combed back in seven long grey strokes, fat near the brow
        r = np.linspace(0, 1, 24); q = np.array([at(u, r0 + (r1 - r0) * k) for k in r]); t = np.gradient(q, axis=0); t /= np.hypot(*t.T)[:, None]; n = np.c_[-t[:, 1], t[:, 0]] * (wd * np.sin(np.pi * r ** .6) / 2)[:, None]; put(B, np.vstack([q + n, (q - n)[::-1]]))
def crown():
    rope(CROWN, 52, ((.0, .15), (.205, .375), (.425, .68), (.72, .84), (.895, .97)), 0, 1, 54); bead(CROWN, .175, 51, 66, O, 3, -1); bead(CROWN, .40, 51, 48, M, 1, -1); bead(CROWN, .70, 50, 48, R); bead(CROWN, .865, 45, 58, O, 3, 1)
    put(D, L("526,-6 586,96 576,108 476,108 466,96")); put(O, L("526,6 576,98 476,98")); put(B, L("526,6 576,98 558,98 526,38")); put(D, L("526,42 552,90 500,90")); put(R, L("526,60 540,90 512,90"))
# ---------- body
def neck():
    put(D, L("400,640 720,640 690,930 430,930")); put(M, L("604,806 646,790 646,892 548,892"), L("500,828 520,892 484,892"))
def fur():
    """two calm rows of big blades. Ochre where the sun lands, red under it, the rest stays dark"""
    put(D, L("-10,760 60,730 200,690 320,640 450,700 460,1000 420,1160 -10,1160"), L("1034,760 960,735 830,690 710,640 640,700 640,960 640,1120 1034,1160"))
    for x, y, ln, w, a, k, l in ((58, 950, 240, 78, -12, R, .3), (352, 930, 240, 74, 2, R, .3), (966, 950, 240, 78, 12, R, .34), (706, 930, 230, 70, -2, R, .3),
                                 (-10, 742, 250, 84, -24, O, .34), (104, 728, 270, 86, -12, O, .36), (352, 742, 250, 84, 4, O, .36), (1036, 742, 250, 84, 22, O, .42), (930, 728, 270, 86, 12, O, .42), (694, 742, 250, 78, -4, O, .4)): tuft(x, y, ln, w, a, k, l)
def ruff():
    for x, y, ln, w, a, k, l in ((430, 706, 170, 58, 14, O, .3), (636, 706, 165, 52, -14, O, .34)): tuft(x, y, ln, w, a, k, l)
def clothes():
    put(R, L("0,1000 1024,1000 1024,1280 0,1280")); put(D, L("540,1100 566,1100 500,1280 420,1280"), L("600,1130 640,1180 600,1280 560,1280"))
    put(D, L("560,900 1024,960 1024,1280 790,1280 690,1180 600,1096 520,1060")); put(O, L("540,1066 600,1090 700,1174 806,1280 772,1280 676,1190 590,1112 536,1086"))
    put(D, L("0,900 520,900 560,1070 480,1190 412,1280 0,1280")); put(R, L("880,1130 936,1280 900,1280"), L("960,1110 1024,1230 1024,1262"), L("90,1130 150,1280 116,1280"), L("20,1150 40,1280 8,1280"))
    put(O, L("560,1070 480,1190 412,1280 384,1280 462,1180 530,1070"))
    for x, y in ((612, 1140), (684, 1206), (748, 1268)): put(D, xf(L("-30,-9 30,-9 30,9 -30,9"), (x - 2, y + 4), rot=-50)); put(B, xf(L("-26,-6 26,-6 26,6 -26,6"), (x, y), rot=-50))
def necklace():
    put(D, L("414,866 690,866 696,940 408,940")); put(O, L("424,872 550,888 680,872 684,888 550,906 420,888"))
    for x, y, a in ((436, 912, 14), (488, 936, 8), (612, 936, -8), (664, 910, -14)):
        f = lambda q: xf(P(q), (x, y), 1, a); put(D, f("-26,-24! 26,-24! 24,20 0,108! -28,30!")); put(B, f("-18,-14! 18,-14! 18,20 0,92! -18,20!")); put(O, f("-18,-14! -4,-14! -6,30! 0,92! -18,20!")); put(R, f("-22,-20! 22,-20! 22,-6! -22,-6!"))
def disc():                                                               # the second place for dots: its shaded side
    x, y, r = 549, 1022, 84; put(D, ell(x - 3, y + 6, r + 8)); put(O, ell(x, y, r)); put(D, ell(x, y, r - 11)); put(O, ell(x, y, r - 16)); halftone(D, mask(ell(x, y, r - 16)), lambda X, Y: np.clip(((Y - y) * .6 - (X - x)) / 150 + .16, 0, .55), 8, 30, [O])
    a = np.radians(np.linspace(-80, 10, 40)); c = np.c_[np.cos(a), np.sin(a)]; put(B, np.vstack([c * r, c[::-1] * (r - 11)]) + (x, y))
    put(D, L("549,962 604,1064 494,1064")); put(O, L("549,990 562,1052 536,1052")); put(D, L("532,956 541,950 566,994 558,1000"), L("566,956 557,950 532,994 540,1000"))

# ---------- the sheet behind her
def sheet():
    A[:] = B; cx, cy = 526, 330; n = 28
    for i in range(0, n, 2):
        a = np.radians(i * 360 / n + 5); b = np.radians((i + 1) * 360 / n + 5); put(O, np.array([(cx, cy), (cx + 2000 * np.cos(a), cy + 2000 * np.sin(a)), (cx + 2000 * np.cos(b), cy + 2000 * np.sin(b))]))
    halftone(R, np.ones_like(A), lambda X, Y: np.clip((Y - 330) / 420, 0, .7), 13, 30)
    put(R, L("526,-190 1330,900 1330,1280 -280,1280 -280,900"))
    for x, y, r in ((14, 640, 74), (96, 676, 58), (1010, 640, 74), (946, 684, 52)): tent(x, y, r)
def tent(x, y, r):
    put(D, xf(L("0,-1.2 .14,-1.2 0,-.86 1,.8 -1,.8 0,-.86 -.14,-1.2"), (x, y), r)); put(O, xf(L("0,-.8 .9,.74 .2,.74"), (x, y), r)); put(B, xf(L("0,-.8 .9,.74 .62,.74"), (x, y), r)); put(D, L("%f,%f %f,%f %f,900 %f,900" % (x - r, y + r * .8 - 1, x + r, y + r * .8 - 1, x + r, x - r)))

# ---------- printing
def prints(lbl, grain=1., seed=1):
    """separate the inks, shift each a little, lay them over one another with slightly uneven ink"""
    R_ = np.random.RandomState(seed); solid = lbl != NONE; G = lambda s, a=1: cv2.GaussianBlur(R_.randn(H, W).astype('f4'), (0, 0), s)
    down = lambda m: cv2.resize(m.astype('f4'), (W, H), interpolation=cv2.INTER_AREA)
    alpha = down(solid); out = np.ones((H, W, 3), 'f4') * rgb(INK[B])
    for k in (O, M, R, D):
        m = (lbl == k).astype('u1')
        if k == D: m = cv2.dilate(m, np.ones((3, 3), 'u1'))
        c = down(m); T = np.float32([[1, 0, SHIFT[k][0]], [0, 1, SHIFT[k][1]]]); c = cv2.warpAffine(c, T, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        n = G(.8); n /= n.std(); w = G(28); w /= w.std(); hole = np.clip((n + w * .35 - 2.85) * 1.6, 0, 1) * .55 * grain          # pinholes, thicker in some patches
        t = 1 + (G(1.2) / .23 * .012 + w * .012) * grain
        a = (c * (1 - hole))[..., None]; out = out * (1 - a) + np.clip(rgb(INK[k]) * t[..., None], 0, 1) * a
    return np.dstack([np.clip(out, 0, 1), alpha])
def save(a, p): cv2.imwrite(p, cv2.cvtColor((a * 255 + .5).astype('u1'), cv2.COLOR_RGBA2BGRA if a.shape[2] == 4 else cv2.COLOR_RGB2BGR))

def bust():
    A[:] = NONE; clothes(); fur(); neck(); necklace(); ruff(); disc(); put(D, "660,150 760,200 772,300 760,372 730,400 690,300", L("300,200 480,200 440,420 300,420"), L("700,360 772,384 790,420 800,540 740,560")); put(D, L("270,560 350,540 380,720 270,720")); ear_far(); side_plaits(); face(); put(D, L("716,262 776,280 770,316 744,330 738,312")); ear_near(); hair(); crown()

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    bust(); save(prints(A), out + '/final.png')
    sheet(); save(prints(A, seed=2)[..., :3], out + '/back.png')
