"""Her body, clothes, fist and the maul: the paint. sculpt.py says where the planes lie; here every form gets a small palette of flat values
(cool ones from the sky above, warm ones from the fire below left) and hard, brushed edges between them."""
from paintlib import *
import sculpt, hashlib, os
S = dict(cool=['#1c1e2b', '#2d3041', '#434858', '#5a606e', '#727c8b', '#94a1b1'], warm=['#6f5a5e', '#a98676', '#dfa676', '#ffd59a'])
L = dict(cool=['#120f18', '#1c1722', '#2a222e', '#3a313d', '#504a5a', '#6e6b80'], warm=['#43282b', '#6f3f2e', '#a8653a', '#e8a65e'])
T_ = dict(cool=['#120d13', '#1e161c', '#30232a', '#46333a', '#5f4c52', '#80727c'], warm=['#54302a', '#87492e', '#c27c42', '#f6be74'])
I = dict(cool=['#161823', '#262a39', '#3a4153', '#566073', '#7f8da3', '#b9c8d8'], warm=['#5d434a', '#a0684c', '#e29c56', '#ffdf9e'])
WD = dict(cool=['#1a1217', '#2a1c20', '#40292a', '#5a3b34', '#745047', '#937064'], warm=['#6a3c2a', '#9c5c34', '#cf8a48', '#f8c67c'])
WR = dict(cool=['#120f16', '#1d1720', '#2b222b', '#3d3138', '#54464c', '#726670'], warm=['#54302a', '#8a4d32', '#c07a44', '#f0b46c'])
NL = dict(cool=['#2b2c38', '#454856', '#626776', '#7d8492', '#99a2b0', '#b9c3ce'], warm=['#8a6a60', '#c09a80', '#e8bd92', '#ffe0b0'])
PAL = dict(skin=S, leather=L, strap=T_, belt=T_, iron=I, maul=I, wood=WD, wrap=WR, nail=NL)
FIRE = dict(skin=1., leather=.40, strap=.50, belt=.40, iron=.95, maul=1.1, wood=1., wrap=1.35, nail=1.)      # how readily a thing takes the fire
def fields(sc=SS):
    """the mannequin at full size, kept in tmp/ as long as sculpt.py and solids.c stay the same"""
    k = hashlib.md5((open(sculpt.here + '/sculpt.py').read() + open(sculpt.here + '/solids.c').read() + str(sc)).encode()).hexdigest()[:10]; p = f'{sculpt.here}/tmp/f_{k}_{sc}.npy'
    if os.path.exists(p): sculpt.build(lambda x, y: (np.array([x, y, 0.]), np.array([0, 0, 1.]))); return np.load(p)
    o = sculpt.render(sc, 4); os.makedirs(sculpt.here + '/tmp', exist_ok=True); [os.remove(f'{sculpt.here}/tmp/{f}') for f in os.listdir(sculpt.here + '/tmp') if f.startswith('f_') and (f.endswith(f'_{sc}.npy'))]; np.save(p, o); return o
def inside(a, ids, s):
    """blur that does not run over from one form into the next"""
    o = np.zeros_like(a)
    for k in np.unique(ids):
        if k < 0: continue
        m = ids == k; y, x = np.where(m); p = int(s * 3) + 2; q = np.s_[max(y.min() - p, 0):y.max() + p, max(x.min() - p, 0):x.max() + p]; w = m[q].astype('f4'); b = cv2.GaussianBlur(a[q] * (w if a.ndim == 2 else w[..., None]), (0, 0), s); d = cv2.GaussianBlur(w, (0, 0), s) + 1e-6
        o[q] = np.where(m[q] if a.ndim == 2 else m[q][..., None], b / (d if a.ndim == 2 else d[..., None]), o[q])
    return o
def ramp(v, cols, at, w):
    """flat values with brushed borders: cols[i+1] takes over at at[i], over a width w[i]"""
    o = np.tile(rgb(cols[0]), (*v.shape, 1)).astype('f4')
    for c, a, s in zip(cols[1:], at, w): o += (rgb(c) - o) * smooth((v - a) / s + .5)[..., None]
    return o
def paint(c):
    o = fields(); h, w = o.shape[:2]; ids = o[..., 0].astype(int); N = o[..., 1:4]; Y, X = np.mgrid[0:h, 0:w].astype('f4') / SS; P = sculpt.places(o, SS).astype('f4'); mats = np.array([g.mat for g in sculpt.GR] + ['none']); names = [g.name for g in sculpt.GR]; M = {m: mats[ids] == m for m in PAL}; far = M['maul'] | (ids == names.index('collar'))
    Ns = inside(N, ids, 2.2); big = inside(N, ids, 7.) * M['skin'][..., None] + inside(N, ids, 12.) * (M['leather'] | M['belt'])[..., None]; q = M['skin'] | M['leather'] | M['belt']; Nf = np.where(q[..., None], big, Ns); Nf /= np.linalg.norm(Nf, axis=-1, keepdims=True) + 1e-6; Ns = np.where(M['skin'][..., None], inside(N, ids, 4.5), Ns); Ns /= np.linalg.norm(Ns, axis=-1, keepdims=True) + 1e-6
    # direction of the brush: along the limb or plate the paint sits on
    th = np.zeros((h, w), 'f4')
    for g in sculpt.GR:
        m = ids == g.i
        if not m.any(): continue
        src = g; 
        while hasattr(src, 'src') and src.p[0][0] == 6: src = src.src
        ax = np.array(src.ax)[np.clip(o[..., 8][m].astype(int), 0, len(src.ax) - 1)]; th[m] = np.arctan2(ax[:, 1], ax[:, 0]); mm = ax[len(ax) // 2]; c.ang[g.i + 1] = float(np.degrees(np.arctan2(mm[1], mm[0])))
    c.ang[names.index('torso') + 1] = 4.
    n = np.zeros((h, w), 'f4')                                                              # bristle marks that break the borders, along the forms
    for a in range(0, 180, 30): d = np.abs((np.degrees(th) - a + 90) % 180 - 90); n += streak(0, 0, w, h, a, 1.6) * np.clip(1 - d / 30, 0, 1)
    neck = ids == names.index('torso')
    # ---- the sky: cool, from above; dies away down the figure
    F = np.array([110., 1800., 430.], 'f4') - P; F[..., 2] += np.where(M['leather'] | M['belt'] | M['strap'], 330, 0); F /= np.linalg.norm(F, axis=-1, keepdims=True); sky = (Ns @ sculpt.SKY.astype('f4')); ss = o[..., 7]; sf = o[..., 6]; ao = o[..., 5]
    fist = np.isin(ids, [i for i, a in enumerate(names) if a in ('fist', 'thumb', *[f'{k}{i}' for k in ('finger', 'nail') for i in range(4)])]); sf = np.where(far, 1, np.where(fist, .45 + .55 * sf, sf)); ld = M['leather'] | M['belt'] | M['strap']; sf = np.where(ld, .5 + .5 * sf, sf); ss = inside(ss, ids, 2.); sf = np.where(ld, inside(sf, ids, 9.), inside(sf, ids, 3.))
    k = np.clip(sky, 0, 1) * (.35 + .65 * ss) * .78 + .22 * np.clip(Ns[..., 2], 0, 1) * ao; k *= .55 + .45 * smooth(ao * 1.5); k *= 1 - .45 * smooth((Y - 620) / 500); k = np.where(M['iron'], k * .86, k); k = np.where(neck, k * .86, k); k *= 1 - .14 * smooth((X - 800) / 220) * (~far)
    # ---- the fire: warm, from low on the left; one sweep that fades upwards
    f = np.clip((Nf * F).sum(-1) * 1.12 - .08, 0, 1) * sf * (.5 + .5 * smooth(ao * 1.6)); D = np.hypot((X - 180) / 900, (Y - 1330) / 860); A = np.clip(1.0 - .74 * D, .22, 1); A = np.where(fist, .92, A); lt = M['leather'] | M['belt'] | M['strap']; A = np.where(lt, np.clip(1.62 - 1.55 * np.hypot((X - 300) / 760, (Y - 1330) / 640), .15, 1.6), A); A = np.where(far, .82 - .30 * smooth((X - 780) / 220), A); f *= A;
    # the maul is lit by hand, plane by plane: cool top, middle front, underside in the fire
    g = sculpt.GR[names.index('maul')]; q = M['maul']; R3 = (N @ g.B.T.astype('f4')); u = ((P - g.o.astype('f4')) @ g.B.T.astype('f4')); top, end, fr = R3[..., 0], -R3[..., 1], R3[..., 2]; along = u[..., 1] / 176; up = u[..., 0] / 100
    k = np.where(q, np.clip(.50 * np.clip(fr, 0, 1) + .50 * np.clip(top, 0, 1) + .30 * np.clip(end, 0, 1) - .10 * smooth(along * .8 + .1) + .05 * up, 0, 1), k); f = np.where(q, np.clip(-top, 0, 1) ** 1.2 * (.66 - .22 * along) + np.clip(end, 0, 1) * (.36 - .50 * up) + np.clip(fr, 0, 1) * .16 * smooth(-along * .8 - up * .8), f)
    cd = u[..., 1] ** 2 + (u[..., 2] - 20) ** 2 * .5; f = np.where(q & (top < -.5), f * (1 - .75 * smooth((9000 - cd) / 5000)), f)
    out = np.zeros((h, w, 3), 'f4'); fk = np.zeros((h, w), 'f4')
    for m in PAL:
        q = M[m]; 
        if not q.any(): continue
        y0, x0 = np.argwhere(q).min(0); y1, x1 = np.argwhere(q).max(0) + 1; b = np.s_[y0:y1, x0:x1]; rough = dict(skin=.008, iron=.014, maul=.018, nail=.01).get(m, .014)
        kk = k[b] + n[b] * rough; ff = f[b] * FIRE[m] + n[b] * rough * 1.1; col = ramp(kk, PAL[m]['cool'], (.10, .24, .40, .58, .78), (.08, .09, .09, .09, .10) if m != 'skin' else (.08, .10, .11, .12, .15))
        W_ = PAL[m]['warm']; wc = ramp(ff, W_, (.30, .50, .74), (.10, .10, .10)); col += (wc - col) * smooth((ff - .19) / .10 + .5)[..., None]; out[b] = np.where(q[b][..., None], col, out[b]); fk[b] = np.where(q[b], ff, fk[b])
    # ---- edges: what bulges sharply catches light, what folds in goes dark
    nx, ny = Ns[..., 0], Ns[..., 1]; same = lambda d, a: np.roll(ids, d, a) == ids; e = 3
    dv = np.where(same(e, 1) & same(-e, 1), np.roll(nx, -e, 1) - np.roll(nx, e, 1), 0) + np.where(same(e, 0) & same(-e, 0), np.roll(ny, -e, 0) - np.roll(ny, e, 0), 0); dv = inside(dv.astype('f4'), ids, 1.2)
    ridge = smooth((dv - .30) / .55) * ~M['skin'] + smooth((dv - .55) / .8) * M['skin'] * .5; fold = smooth((-dv - .22) / .5)
    for m in PAL:
        q = M[m]
        if q.any(): hi = np.where((fk > .16)[..., None], rgb(PAL[m]['warm'][3]), rgb(PAL[m]['cool'][5]) * .92); a = (ridge * (.25 + .75 * np.clip(np.maximum(fk * 1.6, k * 1.5), 0, 1)) * (.75 - .22 * (M['leather'] | M['strap'])) * np.clip(.72 + .45 * n, 0, 1))[..., None]; out += np.where(q[..., None], (hi - out) * a, 0)
    out *= 1 - .55 * fold[..., None]
    nb, lab, st, _ = cv2.connectedComponentsWithStats((ids < 0).astype('u1'))      # pinholes of ground between two forms are closed with dark
    for i in range(1, nb):
        if st[i, cv2.CC_STAT_AREA] < 1200: ids[lab == i] = names.index('jerkin'); out[lab == i] = rgb(L['cool'][1])
    fg = ids >= 0; c.c[fg] = out[fg]; c.id[fg] = ids[fg] + 1; c.k = max(c.k, len(names) + 1); c.names = names; c.f = f; c.sky = k; return o
def offset(path, d):
    """the same line, d px to its left"""
    p = resample(curve(path, False, 1.), 3.); t = np.gradient(p[:, :2], axis=0); t /= np.hypot(*t.T)[:, None] + 1e-9; q = p.copy(); q[:, 0] += t[:, 1] * d; q[:, 1] -= t[:, 0] * d; return q
def stitches(c, path, d, K, light, step=17, w=3.2):
    """saddle stitch beside an edge: a dark bed, short thick threads that take the light"""
    p = resample(offset(path, d), 1.); n = len(p)
    for i in range(int(step * .5), n - int(step * .7), step):
        q = p[i:i + int(step * .62)][::3]; q = np.c_[q[:, :2], np.ones(len(q))]; warm = smooth((q[0, 1] - 800) / 260); c.stroke(q + (0, 1.6, 0), w + 2.2, '#0d0a10', .75, K, dry=0, taper=(.1, .1), var=0); c.stroke(q, w, mix(light, '#c98450', warm * .8), .9, K, dry=0, taper=(.15, .15), var=0)
def of(c, *a): return Mask(0, 0, np.isin(c.id, [c.names.index(x) + 1 for x in a]).astype('f4'))
NECKLINE = "346,752 420,798 505,812 588,796 654,746"; LAP = "566,812 604,850 612,930 584,1010 552,1090 548,1160 556,1240"; STRAP_U = "322,722 420,800 530,868 650,926 760,960"; STRAP_L = "268,762 380,858 500,934 640,998 740,1030"
def leather(c):
    T.set(move=(0, -sculpt.LIFT))
    """the jerkin: weight of the chest, pull of the strap, the waist that folds on the side she leans to"""
    K = of(c, 'jerkin', 'flap'); C, F = L['cool'], L['warm']; sh = lambda p, col, a, ang=0, rag=.7: c.shape(p, col, a, K, ang=ang, rag=rag)
    # upper planes of the chest under the sky, undersides in the fire, a dark fold beneath
    sh("276,806,12 330,826,18 420,880,16 430,904,20 350,910,24 276,884,16", C[4], .6, 30); sh("470,850,16 520,836,16 580,846,18 566,880,22 510,886,22", C[4], .35, 20)
    sh("272,908,10 300,926,16 370,944,18 440,938,18 492,914,14 482,948,8 440,978,6 380,988,6 316,968,6 280,940,6", F[1], .75, 10); sh("300,946,12 360,966,14 420,962,14 452,950,10 430,974,5 380,982,5 326,968,5", F[2], .5, 8)
    sh("524,920,10 570,944,14 640,960,14 720,960,14 716,1000,6 640,1004,6 570,982,6 532,950,6", F[0], .7, 10); sh("500,850,16 512,880,14 512,950,14 500,975,8 490,940,14 492,880,14", C[0], .55, 85)
    c.shape("268,930,8 300,966,4 372,992,4 446,980,5 492,946,8 470,996,16 380,1022,18 296,1000,16", C[1], .75, K, ang=8, rag=.9); c.shape("520,958,8 570,992,4 650,1012,4 720,1008,8 700,1040,16 600,1030,16", C[1], .75, K, ang=8, rag=.9)
    # folds that run from the lap into the waist
    for p, w in (("286,1064,.4 330,1092,1 420,1098,.6 470,1086,.2", 9), ("292,1108,.4 360,1132,1 450,1126,.4", 8), ("534,1052,.4 480,1046,1 410,1068,.3", 7), ("530,1068,.4 486,1078,1 436,1104,.3", 7), ("536,1130,.4 500,1132,1 462,1146,.3", 6), ("676,1066,.4 630,1092,1 580,1096,.3", 8)):
        c.stroke(p, w, C[0], .8, K, dry=.35, taper=(.25, .5)); q = curve(p, False, 1.); q[:, 1] += w * .8; c.stroke(q[::4], w * .7, F[1], .7, K, dry=.6, taper=(.3, .5))
    # bound edge of the neck, the lap with its stitches
    c.stroke(offset(NECKLINE, -7), 13, C[3], .9, K, dry=.2, taper=(.05, .05)); c.stroke(offset(NECKLINE, -2), 3, C[5], .7, K, dry=.4, taper=(.2, .2)); c.stroke(offset(NECKLINE, -15), 4, C[0], .8, K, dry=.2, taper=(.05, .05))
    J = of(c, 'jerkin'); FL = of(c, 'flap'); c.stroke(offset(LAP, 9), 24, C[0], .85, J, dry=.3, taper=(.05, .05)); c.stroke(offset(LAP, -3), 6, F[1], .85, FL, dry=.35, taper=(.3, .1)); c.stroke(offset(LAP, -30), 3, C[0], .5, FL, dry=.3, taper=(.3, .1)); stitches(c, '612,930 584,1010 552,1090 548,1160 556,1240', -17, FL, C[5])
    G_ = of(c, 'strap'); stitches(c, STRAP_U, -10, G_, T_['cool'][5]); stitches(c, STRAP_L, 10, G_, T_['cool'][5]); c.stroke(offset(STRAP_U, -2), 3.5, T_['cool'][5], .7, G_, dry=.4); c.stroke(offset(STRAP_L, 2), 3.5, T_['warm'][1], .8, G_, dry=.4)
    c.stroke(offset(STRAP_L, -8), 18, C[0], .55, K, dry=.3, taper=(.05, .3))
    # the pad: pressed down by the haft, thick at the edge
    P = of(c, 'pad'); c.shape("742,572,8 800,574,6 856,610,6 880,656,8 840,650,16 790,616,18 752,606,14", C[4], .75, P, ang=25, rag=.8); c.stroke("752,566,.5 800,568,1 852,602,1 884,652,.5", 4, C[5], .85, P, dry=.4); c.stroke("660,560,.4 680,532,1 704,522,.6", 4, C[5], .7, P, dry=.4)
    c.stroke("766,540 748,592 736,640", 26, C[0], .8, P, dry=.2); 
    for p in ("756,590,.4 790,606,1 816,634,.4", "750,612,.4 776,632,1 792,660,.4"): c.stroke(p, 7, C[0], .7, P, dry=.3, taper=(.2, .6))
    stitches(c, "746,582 800,584 846,614 874,656", -6, P, C[5])
def by_hand(c):
    """what the light does on throat and collar bones, and wear: drawn, not calculated"""
    of = lambda *a: Mask(0, 0, np.isin(c.id, [c.names.index(x) + 1 for x in a]).astype('f4')); K = of('torso'); W_ = S['warm']
    c.shape("404,500,6 470,540,6 560,540,6 660,470,6 668,540,10 610,580,14 540,592,14 470,586,12 424,560,10", "#2a2b44", .78, K, ang=5, rag=.5)      # the jaw's own shade
    T.set(move=(0, -sculpt.LIFT * .7))
    c.shape("452,566,14 500,580,20 566,564,14 560,612,7 536,664,4 514,694,3 492,694,3 480,664,4 462,612,6", mix(W_[0], S['cool'][3], .45), .62, K, ang=85, rag=.8)
    c.shape("470,618,20 512,622,24 546,616,20 532,660,6 512,690,3 494,690,3 482,656,5", W_[1], .42, K, ang=85, rag=.8); c.shape("484,652,14 512,656,16 522,662,9 508,686,3 497,686,3", W_[2], .30, K, ang=85, rag=.8)
    leather(c); T.off()
def touches(c):
    """after the big strokes: wear on the block, grain, a few crisp accents"""
    g = sculpt.GR[c.names.index('maul')]; of = lambda *a: Mask(0, 0, np.isin(c.id, [c.names.index(x) + 1 for x in a]).astype('f4')); K = of('maul'); I_ = I['cool']; W_ = I['warm']; ED = sculpt.EYE
    def pr(a, b, d=1.): p = g.o + np.array([a * 100, b * 176, d * 98]) @ g.B; f = ED[2] / (ED[2] - p[2]); return ED[0] + (p[0] - ED[0]) * f, ED[1] + (p[1] - ED[1]) * f      # a, b in -1..1: up the block, along it
    fr = lambda *q: np.array([[*pr(a, b), s] for a, b, s in q]); ang = np.degrees(np.arctan2(pr(0, 1)[1] - pr(0, -1)[1], pr(0, 1)[0] - pr(0, -1)[0]))
    # the front plane turns away to the right; a cool sweep along its top
    c.shape(fr((.95, .30, 40), (.95, 1.1, 20), (-.95, 1.1, 20), (-.95, .55, 40), (0, .35, 46)), I_[1], .42, K, ang=ang, rag=.5); c.shape(fr((.86, -.82, 5), (.86, .10, 8), (.62, .02, 12), (.55, -.5, 14), (.66, -.84, 8)), I_[4], .55, K, ang=ang, rag=1.2)
    # two worn dents, struck flat: the upper lip throws shade, the lower one catches light
    for a, b, h, w, t in ((.22, -.40, .30, .24, .10), (-.22, .50, .26, .20, -.12)):
        q = lambda r0, r1, k=1., n=12: fr(*[(a + h * k * np.sin(x) * (1 + .22 * np.sin(2 * x + t * 9)) + t * np.cos(x), b + w * k * np.cos(x) * (1 + .20 * np.cos(3 * x + t * 40)), 1.) for x in np.linspace(r0, r1, n)])
        m = q(0, 5.8); m[:, 2] = np.where(np.arange(12) < 6, 2, 9); c.shape(m, I_[2], .34, K, ang=ang, rag=1.)
    for z in (((.70, .74), (.40, .82)), ((-.62, -.72), (-.40, -.62))):
        p = np.array([[*pr(*u), 1] for u in z]); p = np.vstack([p[0], (p[0] + p[1]) / 2 + (1.5, -1, 0), p[1]]); c.stroke(p, 3, I_[0], .7, K, dry=.3); c.stroke(p + (1, 2.6, 0), 2.2, I_[4], .7, K, dry=.5)
    # corners of the block that catch light
    for a, b, w, col, al in (((.86, -.86), (.86, .06), 5, '#cfdae6', .8), ((-.84, -.80), (-.86, .10), 5, W_[2], .7), ((.80, -.90), (-.76, -.90), 4, '#e6c39c', .5)): c.stroke(np.array([[*pr(*a), 1], [*pr(a[0] * .5 + b[0] * .5 + .01, a[1] * .5 + b[1] * .5), .8], [*pr(*b), .5]]), w, col, al, K, dry=.5, taper=(.1, .6))
    for p, w, col, al in (((( .92, -.86), (.94, -.30), (.93, .08)), 4, '#d8e2ec', .85), (((.92, .50), (.93, .72), (.91, .90)), 3.4, '#aebccb', .7), (((-.90, -.78), (-.915, -.2), (-.91, .30)), 4, W_[3], .85), (((-.91, .30), (-.915, .6), (-.90, .86)), 3.4, W_[2], .7), (((.74, .955), (0, .965), (-.74, .955)), 3, '#8fa0b4', .6)):
        c.stroke(np.array([[*pr(*z), k] for z, k in zip(p, (.6, 1, .4))]), w, col, al, K, dry=.4, taper=(.15, .5))
    # wood: long grain, warm on the fire's side
    hp = lambda t, n: (lambda p: ((lambda f: (ED[0] + (p[0] - ED[0]) * f, ED[1] + (p[1] - ED[1]) * f))(ED[2] / (ED[2] - p[2]))))(sculpt.hp(t, n, 27)); K = of('haft')
    for t0, t1, o, w, col, al in ((400, 190, -19, 7, WD['warm'][2], .8), (396, 260, -22, 3.5, WD['warm'][3], .8), (390, 170, -4, 3, WD['cool'][1], .7), (400, 280, 8, 3, WD['cool'][1], .7), (330, 190, 3, 6, WD['cool'][4], .5), (404, 330, -10, 3, WD['cool'][1], .7)): c.stroke(np.array([[*hp(t, o + np.sin(t * .03) * 1.5), 1] for t in np.linspace(t0, t1, 5)]), w, col, al, K, dry=.6, taper=(.1, .4))
    T.set(move=(0, -sculpt.LIFT))
    # iron plates: scars of work, a lit edge
    P0 = of('plate0', 'plate1', 'plate2')
    for p, w in (("118,756 140,728 168,706", 3.5), ("186,744 200,728", 3)):
        c.stroke(p, w, I_[1], .8, P0, dry=.35, taper=(.3, .5)); q = curve(p, False, 1.); q[:, 1] += w * .9; c.stroke(q[::4], w * .7, I_[5], .7, P0, dry=.45, taper=(.3, .5))
    c.stroke("106,790,.4 124,796,1 140,794,.4", 4, I_[0], .7, P0, dry=.4)
    # collar bones: a fine lit edge, a soft shade under it
    K = of('torso'); C = S['cool']; W_ = S['warm']
    for p in ("490,726,.5 462,735,1 420,744,1 372,744,.8 318,736,.4", "526,722,.5 552,718,1 584,712,1 622,702,.5"):
        q = curve(p, False, 1.); f = lambda dy: np.c_[q[::4, 0], q[::4, 1] + dy, q[::4, 2]]; c.stroke(f(9), 13, C[2], .55, K, dry=.4, taper=(.3, .5)); c.stroke(f(3), 5, mix(W_[0], W_[1], .6), .4, K, dry=.5, taper=(.3, .5)); c.stroke(f(-2.5), 3.6, C[5], .6, K, dry=.6, taper=(.3, .6))
    c.shape("490,706,9 508,700,9 524,704,9 516,726,6 508,731,5 498,726,6", C[1], .22, K, ang=80, rag=.8)
    c.stroke("468,560,.4 474,630,1 488,704,.5", 5, C[4], .5, K, dry=.6, taper=(.4, .4)); c.stroke("584,560,.4 556,630,1 528,700,.5", 5, C[3], .5, K, dry=.6, taper=(.4, .4))
    T.off()
    # the back of the hand: one plane that turns away into the wrist
    K = of('fist'); c.shape("756,690,6 792,700,4 816,720,3 818,790,3 800,828,6 776,836,8 764,800,10 770,756,8 760,724,6", mix(C[2], C[1], .35), .92, K, ang=70, rag=.6); c.shape("780,706,6 800,712,5 808,740,8 800,780,12 788,770,12 784,736,8", C[3], .6, K, ang=80, rag=.9)
    c.stroke("766,770,.4 776,800,1 780,826,.4", 5, C[3], .45, K, dry=.6)
    # the thumb nail, set square on the end joint
    K = of('thumb'); N_ = NL['cool']; e = np.array([.64, .77]); g_ = np.array([.77, -.64]); o = np.array([687., 624.]); nail = lambda k, s: np.array([[*(o + e * 13 * k * np.sign(np.cos(t)) * abs(np.cos(t)) ** .75 + g_ * 9 * k * np.sign(np.sin(t)) * abs(np.sin(t)) ** .8), s] for t in np.linspace(0, 2 * np.pi, 20, endpoint=False)])
    c.shape(nail(1.18, 2), C[2], .7, K, rag=0); c.shape(nail(1., .8), N_[2], 1, K, rag=0); c.shape(nail(.72, 4) - (2, 3, 0), N_[4], .9, K, rag=0); c.stroke(np.array([[*(o + e * 11 + g_ * u), 1] for u in (-6, 0, 6)]), 3, NL['warm'][3], .9, K, dry=0)
    # the hand on the hip: one calm plane over the knuckles
    T.set(move=(0, -sculpt.LIFT)); K = of('fist2'); q = c.c[int(1112 * SS), int(280 * SS)].copy(); c.shape("282,1140,6 312,1142,4 324,1156,3 316,1168,5 292,1170,6 278,1156,6", q, .9, K, ang=15, rag=.6); q = c.c[int(1202 * SS), int(262 * SS)].copy(); c.shape("262,1234,5 288,1232,5 292,1250,5 270,1256,5", q, .85, K, ang=30, rag=.6)
    T.off()
    # the big arm: deltoid, biceps, triceps as three clear planes
    K = of('arm'); A = S['cool']
    c.shape("842,652,8 884,648,8 916,664,10 926,700,12 906,732,10 868,738,10 838,712,10 830,676,8", A[4], .55, K, ang=-30, rag=.8); c.shape("858,656,8 886,656,8 902,674,10 890,700,12 862,700,12 848,676,8", A[5], .40, K, ang=-30, rag=1.)
    c.shape("812,728,8 838,752,5 872,778,4 902,806,4 920,836,8 934,800,14 946,740,14 958,800,8 962,860,8 940,900,14 912,862,8 880,820,10 838,786,12 812,760,12", A[1], .62, K, ang=60, rag=.8)
    c.shape("836,792,10 866,812,6 892,844,6 910,884,10 900,900,14 876,876,14 846,836,14", A[3], .60, K, ang=55, rag=.8); c.stroke("912,850,.4 934,900,1 948,968,.8 950,1010,.3", 9, A[0], .6, K, dry=.4, taper=(.2, .5)); c.stroke("936,872,.4 958,930,1 964,1000,.4", 8, A[3], .5, K, dry=.5, taper=(.3, .5))
    # the bracer takes a little sky, the strap turns away round her side
    K = of('bracer'); c.shape("772,866,8 812,846,6 862,866,8 898,892,8 890,912,12 850,898,14 806,884,14 776,890,12", L['cool'][4], .6, K, ang=25, rag=.9); K = of('strap'); c.shape("690,900,20 720,908,14 770,920,6 750,1010,6 706,1000,14 680,984,20", L['cool'][0], .75, K, ang=70, rag=.6)
    K = of('flap'); F = L["warm"]; c.shape("284,890,14 330,900,20 400,896,24 470,888,16 484,912,10 446,952,8 384,962,7 324,948,7 290,922,8", F[1], .5, K, ang=6, rag=.9); c.shape("304,926,12 360,944,14 420,940,14 456,924,12 436,950,6 384,959,5 326,946,6", F[2], .42, K, ang=6, rag=.8)
    # thin rims of sky where shoulder and plate turn from the light
    for name, dx, dy, y0, y1, col, a in (('arm', -3, 3, 600, 900, '#aebccc', .55), ('plate0', 2.5, 3, 600, 760, '#cbd8e6', .6), ('pad', -2, 3, 480, 700, '#8d8aa0', .55)):
        K = of(name); R_ = K - K.shift(dx, dy); Y = np.arange(H * SS, dtype='f4')[:, None] / SS; R_.a = R_.a * smooth((Y - y0) / 30) * smooth((y1 - Y) / 140); c.lay(R_.blur(.6), col, a, K)
