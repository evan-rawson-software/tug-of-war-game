"""The mannequin: her body, clothes, fist and the maul as simple solids melted together (distance fields, solids.c), set out in canvas px.
x right, y down, z towards us. It only says where the planes lie, where they turn and what shades what; the paint is put on in body.py.
python3 sculpt.py [scale]  -> tmp/clay.png, a grey look at it"""
import numpy as np, cv2, ctypes, os, sys, subprocess
from paintlib import curve, resample, W, H
here = os.path.dirname(os.path.abspath(__file__)); EYE = (512., 600., 3400.); FIRE = (210., 1700., 860.); SKY = np.array([-.34, -.80, .50]); SKY /= np.linalg.norm(SKY)
v = lambda *a: np.array(a, float); un = lambda a: np.asarray(a, float) / np.linalg.norm(a)
GR, PR, MK = [], [], []
LIFT = 20; _up = [0]                                                           # the trunk is set out LIFT px lower than it stands: everything made while _up is set moves up by it
def basis(ax, up=(0, 0, 1)):
    """rows: ax, the part of up across it, the third"""
    a = un(ax); u = np.asarray(up, float); u = u - a * (u @ a); u = un(u); return np.array([a, u, np.cross(a, u)])
class G:
    def __init__(s, name, mat, shadow=1, visible=1): s.name, s.mat, s.sh, s.vis, s.i = name, mat, shadow, visible, len(GR); s.p = []; s.ax = []; GR.append(s)
    def add(s, t, op, k, M=np.eye(3), o=(0, 0, 0), a=(0, 0, 0), b=(0, 0, 0), q=(0,), c=(0, 0, 0), r=1e5, ref=0, sc=1., ax=(0, 1, 0)):
        q = list(q) + [0] * (4 - len(q)); s.ax.append(un(ax)); o, c = [np.asarray(z, float) - (0, _up[0], 0) for z in (o, c)]; s.p.append([t, op, k, sc, *np.ravel(M), *o, *a, *b, *q, *c, r, ref, len(s.ax) - 1]); return s
    def cone(s, a, b, ra, rb, k=20, sq=None, op=0):
        """limb from a to b; sq=(direction, factor) flattens it that way"""
        a, b = v(*a), v(*b); M = np.eye(3); sc = 1.; c = (a + b) / 2; r = np.linalg.norm(b - a) / 2 + max(ra, rb)
        if sq: d = un(sq[0]); M = np.eye(3) + np.outer(d, d) * (1 / sq[1] - 1); sc = min(1, sq[1]); r *= max(1, sq[1])
        return s.add(0, op, k, M, a, (0, 0, 0), M @ (b - a), (ra, rb), c, r, sc=sc, ax=b - a)
    def ell(s, c, r, ax=(1, 0, 0), up=(0, 0, 1), k=20, op=0): return s.add(1, op, k, basis(ax, up), c, q=r, c=c, r=max(r), ax=ax)
    def box(s, c, h, ax=(1, 0, 0), up=(0, 0, 1), rd=6, k=8, op=0, bev=0): return s.add(5 if bev else 2, op, k, basis(ax, up), c, q=(*h, bev or rd), c=c, r=np.linalg.norm(h), ax=ax)
    def disc(s, c, r, h, ax, rd=5, k=4, op=0): B = basis(ax, (.13, .21, .97)); return s.add(4, op, k, B[[1, 2, 0]], c, q=(r, h, 0, rd), c=c, r=np.hypot(r, h), ax=np.cross(ax, (0, 0, 1)))
    def ring(s, c, R, r, ax, k=4, op=0): B = basis(ax, (.13, .21, .97)); return s.add(8, op, k, B[[1, 2, 0]], c, q=(R, r), c=c, r=R + r)
    def cut(s, p, n, k=3):
        """throw away what lies on the side of p that n points to"""
        return s.add(3, 2, k, basis(n, (.13, .21, .97)), p)
    def ref(s, g, grow, k=0, op=0): t = s.add(6, op, k, q=(grow,), c=g.bc, r=g.br + grow, ref=g.i); s.src = g; return t
    def mask(s, path, k=3, op=2, grow=0):
        c = curve(path, True, 1.) - (0, _up[0], 0); w, h = (W + 400) // 2, (H + 400) // 2; b = np.zeros((h, w), 'u1'); cv2.fillPoly(b, [np.round((c[:, :2] + 200) / 2 * 16).astype('i4')], 255, cv2.LINE_AA, 4); m = (b > 127).astype('u1')
        d = (cv2.distanceTransform(1 - m, cv2.DIST_L2, 5) - cv2.distanceTransform(m, cv2.DIST_L2, 5)) * 2; d = cv2.GaussianBlur(d, (0, 0), 1.6); MK.append(d.astype('f4')); return s.add(7, op, k, q=(grow,), ref=len(MK) - 1)
    def relief(s, *st):
        """folds, creases, dents: (open path, width, height) drawn on the picture plane, raised or sunk into what the group is so far"""
        w, h = (W + 400) // 2, (H + 400) // 2; m = np.zeros((h, w), 'f4')
        for path, wd, ht in st:
            c = resample(curve(path, False, 1.) - (0, _up[0], 0), 2.); b = np.full((h, w), 255, 'u1'); cv2.polylines(b, [np.round((c[:, :2] + 200) / 2 * 16).astype('i4')], False, 0, 1, cv2.LINE_8, 4); d = cv2.distanceTransform(b, cv2.DIST_L2, 5) * 2
            wm = np.zeros((h, w), 'f4'); ys, xs = np.where(d < wd * 1.6); i = np.argmin((xs[:, None] * 2 - 200 - c[None, ::4, 0]) ** 2 + (ys[:, None] * 2 - 200 - c[None, ::4, 1]) ** 2, 1); u = i / max(1, len(c[::4]) - 1); wm[ys, xs] = c[::4, 2][i] * np.minimum(1, np.minimum(u, 1 - u) / .25 + .05)
            m += ht * wm * np.exp(-(d / (wd * .5)) ** 2 * 1.2)
        MK.append(cv2.GaussianBlur(m, (0, 0), 2.4)); return s.add(7, 3, 0, ref=len(MK) - 1)
    @property
    def bs(s):
        u = [(np.array(p[26:29]), p[29]) for p in s.p if p[1] == 0]; lo = np.min([c - r for c, r in u], 0); hi = np.max([c + r for c, r in u], 0); c = (lo + hi) / 2; return c, max(np.linalg.norm(c - a) + r for a, r in u) + 4
    bc = property(lambda s: s.bs[0]); br = property(lambda s: s.bs[1])
def lerp(a, b, t): return np.asarray(a, float) * (1 - t) + np.asarray(b, float) * t

# ------------------------------------------------------------------------------------------------ the maul's line
FIST = v(672, 672, 168); DU = un(v(.355, -.935, -.56)); DN = un(v(.935, .355, 0)); DF = np.cross(DU, DN); DF *= np.sign(DF[2])      # up the haft, across it, towards us
hp = lambda t, n=0, f=0: FIST + DU * t + DN * n + DF * f
GT = -20                                                                       # where on the haft she holds it
rd_ = lambda t, deg, r: hp(GT + t, r * np.cos(np.radians(deg)), r * np.sin(np.radians(deg)))      # a place round the haft: deg 0 = right, 90 = towards us, 180 = left
def build(at=None):
    GR.clear(); PR.clear(); MK.clear()
    # ------------------------------------------------ head: only there to throw its shade
    h = G('head', 'none', 1, 0); h.ell((520, 330, 20), (150, 190, 150), k=30); h.ell((500, 450, 40), (110, 82, 100), k=40)
    # ------------------------------------------------ trunk under the clothes: ribs lean one way, hips the other
    _up[0] = LIFT; j = G('body', 'none', 0, 0); j.ell((514, 905, -42), (240, 224, 134), (1, -.07, 0), (0, .10, 1), 40); j.cone((508, 960, -30), (488, 1130, -30), 206, 186, 60, sq=((0, 0, 1), .74)); j.ell((476, 1296, -34), (252, 150, 148), (1, .10, 0), (0, 0, 1), 90)
    j.ell((388, 900, 84), (94, 82, 80), (1, -.05, .1), (0, .05, 1), 26); j.ell((610, 888, 92), (104, 84, 86), (1, -.05, -.1), (0, .05, 1), 26); j.ell((498, 852, 92), (90, 50, 46), (1, 0, 0), k=44)
    j.ax = [un((.06, 1, 0))] * 6
    t = G('torso', 'skin'); t.cone((238, 780, -48), (815, 744, -44), 60, 64, 50); t.ell((516, 850, -42), (225, 190, 116), (1, -.07, 0), k=50)
    t.cone((584, 420, -40), (540, 690, -38), 80, 89, 40); t.cone((540, 575, -92), (232, 748, -52), 62, 42, 60); t.cone((624, 560, -92), (838, 706, -48), 68, 50, 60)
    t.cone((652, 440, -8), (524, 708, 58), 26, 14, 26); t.cone((462, 486, -14), (486, 712, 56), 22, 13, 26);
    for q in (((526, 726, 62), (610, 712, 70), (715, 698, 48), (820, 692, 10)), ((482, 730, 62), (400, 734, 68), (312, 736, 40), (222, 744, 2))):
        for a, b in zip(q, q[1:]): t.cone(a, b, 12, 11, 24)
    t.ell((400, 820, 50), (130, 86, 56), k=50); t.ell((620, 806, 54), (134, 86, 58), k=50); t.ell((506, 790, 40), (120, 70, 50), k=50)
    # ------------------------------------------------ near arm (carries the maul)
    S, E = v(836, 754, -8), v(910, 1064, 40); K = hp(GT - 62, 122, -84); ua, fa = E - S, K - E
    u = G('arm', 'skin'); u.cone(S, E + v(6, 10, -30), 56, 34, 20)
    u.cone((790, 730, 46), (892, 892, 62), 50, 18, 12); u.cone((864, 746, 6), (930, 910, 22), 86, 24, 12); u.cone((880, 750, -56), (928, 896, -20), 56, 22, 18)
    u.ell(lerp(S, E, .54) + (-6, 0, 48), (104, 52, 50), ua, k=14); u.ell(lerp(S, E, .60) + (40, 0, -8), (134, 46, 52), ua + v(6, 0, 0), k=26); u.ell(lerp(S, E, .86) + (28, 0, -18), (66, 28, 28), ua, k=18)
    _up[0] = 0; E = E - (0, LIFT, 0); fa = K - E
    f = G('forearm', 'skin'); f.cone(E, K, 36, 29, 20, sq=(DN, .92)); f.ell(lerp(E, K, .34) + (24, -14, 14), (118, 44, 46), fa + v(0, -20, 0), k=18); f.ell(lerp(E, K, .32) + (-22, 16, 8), (126, 44, 46), fa, k=18); f.cone(E + v(0, 4, -8), E + v(12, 28, -12), 32, 20, 36)
    b = G('bracer', 'leather'); b.ref(f, 8); b.cut(lerp(E, K, .40), -fa, 6); b.cut(lerp(E, K, .92), fa, 6)
    for i, q in enumerate((.52, .80)):
        s = G(f'bstrap{i}', 'strap'); s.ref(f, 14); n = un(fa + v(-20, -30, 0)); s.cut(lerp(E, K, q) - n * 12, -n, 4); s.cut(lerp(E, K, q) + n * 12, n, 4)
    # ------------------------------------------------ the hand on the haft: palm behind right, fingers round the front, tips to the left, thumb round the other way and over them
    g = G('fist', 'skin'); q1, q2 = rd_(48, -20, 88), rd_(-46, -20, 84); w0 = hp(GT - 50, 112, -78)
    g.box((q1 + q2) / 2 * .56 + w0 * .44 + DF * 2, (np.linalg.norm((q1 + q2) / 2 - w0) / 2 + 16, 62, 26), (q1 + q2) / 2 - w0, DN - DF * .1, 26, 26); g.cone(lerp(w0, q1, .1), K, 34, 30, 30, sq=(DN, .86))
    g.ell(rd_(44, -20, 82), (27, 25, 25), DU, k=16); g.ell(rd_(2, -18, 88), (27, 26, 26), DU, k=16); g.ell(rd_(-40, -20, 82), (24, 23, 23), DU, k=16); g.ell(rd_(-74, -24, 74), (20, 19, 19), DU, k=16)
    g.cone(w0 + DU * 20 - DN * 12, rd_(66, -60, 62), 34, 26, 26)
    FG = ((22, (46, 53, 54, 48)), (24, (4, 9, 13, 13)), (22.5, (-38, -34, -27, -23)), (19, (-73, -72, -62, -55)))
    for i, (r, tt) in enumerate(FG):
        dg = (0, 2, 1, -3)[i]; L = (0, 5, 1, -9)[i]
        A, B, C, D = rd_(tt[0], -17, 84 + L * .4), rd_(tt[1], 50 + dg, 70 + L), rd_(tt[2], 101 + dg, 56 + L * .5), rd_(tt[3], 142 + dg, 49 + L * .3)
        fg = G(f'finger{i}', 'skin')
        for a, b_, w in ((A, B, 1.), (B, C, .97), (C, D, .88)):
            d = b_ - a; m_ = lerp(a, b_, .5); n = m_ - hp(GT); n = n - DU * (n @ DU); fg.box(m_, (np.linalg.norm(d) / 2 + r * .62, r * w * .96, r * w * .92), d, n, 14, 7)
        rr = lambda p: un((p - hp(GT)) - DU * ((p - hp(GT)) @ DU)); fg.ell(B + rr(B) * 5, (19, r * .98, 17), np.cross(rr(B), DU), rr(B), k=8); fg.ell(C + rr(C) * 3, (14, r * .9, 14), np.cross(rr(C), DU), rr(C), k=7); fg.ell(D, (18, r * .82, 17), D - C, k=8)
        nn = rr(D); nd = un(D - C); nl = G(f'nail{i}', 'nail'); nl.ell(D + nn * (r * .40) + nd * 3, (14, r * .58, 8), nd - nn * .10, nn, k=0)
    T1, T2, T3, T4 = rd_(84, 215, 62), rd_(80, 168, 58), rd_(58, 128, 80), rd_(20, 96, 92)
    th = G('thumb', 'skin'); th.cone(T1, T2, 26, 24, 14); th.cone(T2, T3, 24, 23.5, 12); d = T4 - T3; n = DF - DU * .2; th.box(lerp(T3, T4, .55), (np.linalg.norm(d) / 2 + 13, 23, 18.5), d, n, 15, 10); th.ell(T3 + DF * 3, (20, 24, 20), d, k=10); th.ell(T4 - un(d) * 4, (25, 21, 17), d, n, k=8)
    # ------------------------------------------------ far arm, hand on the hip
    _up[0] = LIFT; S, E, K = v(210, 782, -24), v(96, 1036, -130), v(236, 1126, 84); ua, fa = E - S, K - E
    a = G('arm2', 'skin'); a.cone(S, E, 58, 40, 20); a.cone((198, 760, 20), (142, 916, -46), 66, 24, 14); a.cone((170, 764, -30), (92, 908, -84), 70, 24, 14)
    a.ell(lerp(S, E, .60) + (20, 0, 28), (110, 52, 50), ua, k=14); a.ell(lerp(S, E, .60) + (-32, 0, -24), (118, 48, 52), ua, k=14); a.ell(E + v(-10, 16, -8), (34, 30, 30), k=24)
    f2 = G('forearm2', 'skin'); f2.cone(E, K, 42, 31, 20); f2.ell(lerp(E, K, .32) + (0, -20, 8), (118, 42, 46), fa, k=18); f2.ell(lerp(E, K, .32) + (0, 18, 8), (118, 38, 42), fa, k=18)
    b2 = G('bracer2', 'leather'); b2.ref(f2, 8); b2.cut(lerp(E, K, .40), -fa, 6); b2.cut(lerp(E, K, .90), fa, 6)
    s2 = G('bstrap2', 'strap'); s2.ref(f2, 14); s2.cut(lerp(E, K, .60), -fa, 4); s2.cut(lerp(E, K, .72), fa, 4)
    q = G('fist2', 'skin'); MC = (v(326, 1122, 146), v(330, 1160, 156), v(322, 1198, 152), v(302, 1230, 138))
    for i, m in enumerate(MC): q.cone(K + v(6, -14 + i * 9, 0), m - v(4, 0, 6), 24, (19, 20, 19, 17)[i], 26)
    q.cone(K, v(290, 1170, 112), 30, 40, 22)
    for i, (m, dr, r) in enumerate(zip(MC, ((1, .13, 0), (1, .22, 0), (1, .33, -.02), (.97, .46, -.06)), (20.5, 21.5, 20.5, 17.5))):
        q.ell(m, (24, r, 18), un(dr), k=18); dr = un(dr); l = (.90, 1.02, .95, .78)[i]; p1 = m + dr * 60 * l + v(0, 0, 13); d2 = un(dr + v(-.04, .18, -.30)); p2 = p1 + d2 * 36 * l; d3 = un(dr + v(-.08, .30, -.75)); p3 = p2 + d3 * 22 * l
        z = G(f'knuckle{i}', 'skin'); up = v(-.1, -.3, 1)
        for a_, b_, w in ((m, p1, 1.), (p1, p2, .97), (p2, p3, .88)): z.box((a_ + b_) / 2, (np.linalg.norm(b_ - a_) / 2 + r * .6, r * w * .98, r * w * .92), b_ - a_, up, 14, 7)
        z.ell(p1 + v(0, -2, 5), (17, r, 16), dr, up, k=8)
    # ------------------------------------------------ leather
    b0 = G('jerkin', 'leather'); b0.ref(t, 10); b0.ref(j, 0, 16); b0.mask("300,690! 346,752 420,798 505,812 588,796 654,746 702,664! 800,660! 856,740 840,850 840,950 820,1090 860,1340 100,1340 150,1090 180,960 206,860 220,790 250,700!", 6)
    fl = G('flap', 'leather'); fl.ref(j, 10, 16); fl.ref(t, 22, 16); fl.mask("230,770! 346,752 420,798 505,812 560,806! 604,850 612,930 584,1010 552,1090 548,1160 570,1340! 100,1340 150,1090 180,960 206,860!", 4)
    fold = (("258,1010 320,1062 400,1078,.6", 26, 9), ("262,1046,.6 330,1096 440,1106,.5", 22, -8), ("276,1096 360,1126 470,1122,.5", 26, 9), ("300,1140 400,1150 520,1140,.6", 20, -7), ("744,1000 670,1066 600,1096,.6", 26, 8), ("716,1050 650,1098 580,1120,.5", 20, -7),
            ("236,850 300,868 350,900,.4", 24, 7), ("240,890 300,902 340,930,.4", 20, -6), ("430,960,.6 380,1010 350,1064,.5", 30, 6), ("520,990,.6 500,1050 470,1090,.6", 28, 5), ("498,830,.6 502,880 520,930,.4", 40, -9))
    b0.relief(*fold); fl.relief(*fold)
    sp = G('strap', 'strap'); sp.ref(j, 14, 16); sp.ref(t, 27, 16); sp.mask("262,752! 316,716! 420,800 530,868 650,926 860,980! 860,1056! 640,998 500,934 380,858", 4)
    p = G('pad', 'leather'); p.ref(t, 18, 0); p.ell((676, 616, 0), (44, 40, 56), (1, .2, 0), k=26); p.ell((786, 632, -4), (84, 44, 62), (1, .45, 0), k=30); p.mask("646,556! 700,520 800,530 890,640 868,744! 800,716 720,700 664,690! 640,630", 5)
    bt = G('belt', 'belt'); bt.ref(j, 24); bn = un(v(-.10, 1, 0)); bt.cut((480, 1190, 0), -bn, 6); bt.cut((480, 1262, 0), bn, 6)
    bk = G('buckle', 'iron'); bx = v(1, .10, .0); bk.box((560, 1234, 146), (56, 12, 41), bx, (0, 0, 1), 0, 0, bev=5); bk.box((560, 1234, 150), (33, 40, 21), bx, (0, 0, 1), 0, 2, op=1, bev=4); bk.box((558, 1235, 156), (62, 7, 7), bx, (0, 0, 1), 3, 0)
    wd = G('wedge', 'iron'); wx = v(1, .10, -.5); wn = v(.45, .1, 1); wd.box((690, 1186, 108), (31, 18, 62), wx, wn, 0, 0, bev=5)
    for sg in (1, -1): wd.cut(v(690, 1126, 108) + un(wx) * 28 * sg, un(un(wx) * sg + v(0, .16, 0)), 2)
    wc = G('wedgecap', 'iron'); wc.box((690, 1130, 108), (35, 23, 12), wx, wn, 0, 0, bev=6); wc.ax = [un((1, .05, 0))]; wd.ax = [un((-.05, 1, 0))] * 9
    # ------------------------------------------------ iron on the shoulder: three plates like shingles, each rim proud of the next plate
    A = un(v(-.36, -.92, .16)); ax = un((.92, -.36, 0))
    for i, (d, r, lo) in enumerate(((0, (124, 116, 118), 30), (50, (122, 112, 114), 22), (98, (112, 101, 104), 18))):
        c = v(204, 800, -14) - A * d; z = G(f'plate{i}', 'iron'); z.ell(c, r, A, k=0); z.ell(c, [q - 12 for q in r], A, k=2, op=1); z.cut(c + A * lo, -A, 4); z.ax = [ax] * 9
        e = G(f'rim{i}', 'iron'); e.ell(c, [q + 7 for q in r], A, k=0); e.ell(c, [q - 10 for q in r], A, k=2, op=1); e.cut(c + A * (lo - 3), -A, 5); e.cut(c + A * (lo + 13), A, 5); e.ax = [ax] * 9
    tg = G('tongue', 'strap'); pl = GR[[g.name for g in GR].index('plate0')]; tg.ref(pl, 5); tg.ref(t, 24, 20); tg.mask("318,716! 276,696 226,724 196,762! 222,796! 262,766 300,764!", 4)
    as_ = G('armstrap', 'strap'); S, E = v(210, 782, -24), v(96, 1036, -130); ua = un(E - S); as_.ref(GR[[g.name for g in GR].index('arm2')], 7); as_.cut(lerp(S, E, .50), -ua, 4); as_.cut(lerp(S, E, .62), ua, 4)
    # ------------------------------------------------ the maul
    _up[0] = 0
    w = G('haft', 'wood'); w.cone(hp(-300), hp(500), 29, 27, 4)
    for i in range(6):
        l = G(f'wrap{i}', 'wrap'); l.disc(hp(-136 - i * 30), 34, 18, DU + DN * .30, 6)
    cp = G('cap', 'iron'); cp.disc(hp(-346), 36, 22, DU, 6)
    Hd = hp(520) + v(-38, 0, 0); a_ = np.radians(-31); l_ = v(np.cos(a_), 0, np.sin(a_)); l_ = un(l_ - DU * (l_ @ DU)); X, Y, Z = 100, 176, 98
    m = G('maul', 'maul'); B = basis(DU, l_); B[2] *= np.sign(B[2][2]); m.add(5, 0, 0, B, Hd, q=(X, Y, Z, 20), c=Hd, r=250, ax=l_); m.B, m.o = B, Hd
    mp = lambda a, b, c: Hd + np.array([a * X, b * Y, c * Z]) @ B
    for p, n in ((mp(1, -.99, .98), (.9, -1, .9)), (mp(1, .985, 1.03), (1, 1, 1.1)), (mp(-1, 1.0, .97), (-1, .8, .8)), (mp(-1.02, -1.0, 1.0), (-.7, -1, 1.1)), (mp(-1, .98, -.98), (-1, 1, -1)), (mp(1, .98, -1), (1, 1, -1))): m.cut(p - un(np.array(n) @ B) * 27, np.array(n) @ B, 2)      # knocked-off corners
    for p, h, ax, up in ((mp(1.05, .22, 1.10), (46, 40, 30), (.35, 1, -.1), (1, -.35, .9)), (mp(1.02, .47, 1.12), (30, 34, 26), (-.5, 1, .1), (1, .5, 1))): m.box(p, h, np.array(ax) @ B, np.array(up) @ B, 2, 2, op=1)      # chips out of the long edges
    co = G('collar', 'iron'); co.disc(Hd - DU * (X + 4), 48, 20, DU, 5)
    if at is None: return GR
    def stick(name, mat, x, y, h, turn=0, rd=3, bev=0, lift=0, hole=None):
        """a small thing set flat on whatever lies at that place in the picture"""
        P_, N = at(x, y); z = G(name, mat); a = np.radians(turn); e = v(np.cos(a), np.sin(a), 0); z.box(P_ + N * lift, h, e - N * (e @ N), N, rd, 0, bev=bev)
        if hole: z.box(P_ + N * lift, (hole[0], 40, hole[1]), e - N * (e @ N), N, 2, 1, op=1)
        return z
    stick('bk1', 'iron', 847, 950, (14, 6, 18), 30, 3, hole=(7, 9)); stick('bk3', 'iron', 176, 1066, (15, 6, 19), 25, 3, hole=(7, 10))
    stick('bk4', 'iron', 408, 784, (27, 7, 38), 36, 5, hole=(14, 24)); stick('bk5', 'iron', 408, 784, (30, 5, 5), 36, 3, lift=6)
    for i, (x, y) in enumerate(((572, 1068), (562, 1132))): stick(f'clasp{i}', 'iron', x, y, (34, 9, 12), 8 - 4 * i, 0, bev=5)
    for i, (x, y) in enumerate(((219, 748), )): P_, N = at(x, y); z = G(f'rivet{i}', 'iron'); z.ell(P_ + N * 2, (10, 10, 7), (1, 0, 0) - N * N[0], N, k=0)
    return GR
_lib = None
def _march(sc, threads):
    p, g = [], []
    for q in GR: c, r = q.bs; g.append([len(p), len(p) + len(q.p), q.sh, q.vis, *c, r]); p += q.p
    mk = np.array(MK, 'f4'); w, h = int(W * sc), int(H * sc); o = np.zeros((h, w, 9), 'f4'); fp = ctypes.POINTER(ctypes.c_float)
    keep = [np.ascontiguousarray(a, 'f4') for a in (p, g, mk, EYE, FIRE, SKY, o)]; P = [k.ctypes.data_as(fp) for k in keep]
    _lib.render(P[0], P[1], len(g), P[2], mk.shape[2], mk.shape[1], w, h, ctypes.c_float(sc), P[3], P[4], P[5], P[6], threads); return keep[6]
def places(o, sc):
    """px + depth -> the point in space"""
    y, x = np.mgrid[0:o.shape[0], 0:o.shape[1]]; f = (EYE[2] - o[..., 4]) / EYE[2]; return np.dstack([EYE[0] + ((x + .5) / sc - EYE[0]) * f, EYE[1] + ((y + .5) / sc - EYE[1]) * f, o[..., 4]])
def render(sc=1., threads=3):
    """-> h x w x 9: form number (-1 = none), normal, depth, openness, fire shadow, sky shadow, solid number"""
    global _lib
    if _lib is None:
        so, c = here + '/solids.so', here + '/solids.c'
        if not os.path.exists(so) or os.path.getmtime(so) < os.path.getmtime(c): subprocess.check_call(['gcc', '-O3', '-march=native', '-ffast-math', '-fopenmp', '-shared', '-fPIC', c, '-o', so, '-lm'])
        _lib = ctypes.CDLL(so)
    build(); q = _march(.25, threads); pl = places(q, .25); build(lambda x, y: (pl[int(y * .25), int(x * .25)].astype(float), q[int(y * .25), int(x * .25), 1:4].astype(float))); return _march(sc, threads)
if __name__ == '__main__':
    import time; sc = float(sys.argv[1]) if len(sys.argv) > 1 else .5; t0 = time.time(); o = render(sc); os.makedirs(here + '/tmp', exist_ok=True); print('time', round(time.time() - t0, 1), 'prims', sum(len(q.p) for q in GR))
    n = o[..., 1:4]; sky = np.clip(n @ SKY, 0, 1) * o[..., 7]; y, x = np.mgrid[0:o.shape[0], 0:o.shape[1]] / sc; f = np.array(FIRE) - np.dstack([x, y, o[..., 4]]); f /= np.linalg.norm(f, axis=-1, keepdims=True); fr = np.clip((n * f).sum(-1), 0, 1) * o[..., 6]
    im = (np.array([.16, .15, .15]) * o[..., 5:6] + sky[..., None] * np.array([.62, .5, .42]) + fr[..., None] * np.array([.2, .45, .75])); im[o[..., 0] < 0] = (.1, .33, .72);
    q = here + '/tmp/headlayer.png'
    if os.path.exists(q): h_ = cv2.resize(cv2.imread(q, -1).astype('f4') / 255, im.shape[1::-1], interpolation=cv2.INTER_AREA); im = im * (1 - h_[..., 3:]) + h_[..., :3]
    cv2.imwrite(here + '/tmp/clay.png', np.clip(im, 0, 1) * 255)
