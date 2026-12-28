# Run by oil.py: hairline, eyes and lids, folds of age, brows, teeth, tusks, thick lights.
# ---- laid by hand (picture pixels): eyes, brows, accents. For another face: move these points.
def rough_(seed): return np.random.default_rng(seed)
def mixc(a, b, t): return hexc(a) + (hexc(b) - hexc(a)) * t if isinstance(a, str) else np.asarray(a) + (np.asarray(b) - np.asarray(a)) * t
_c2, _s2 = field(10, 3); HAIRDIR = .5 * np.arctan2(_s2, _c2)[::Q, ::Q]
def hairline(n=230):
    """Lose the edge between forehead and hair: melt the seam, then thin glazed strokes that start in the flesh and end in the hair."""
    global C
    r_ = rough_(21); up_ = (yy < 345) & (xx > 385) & (xx < 722); hm = G((is_('hair') & (yy < 400)).astype('f4'), 6); sm = G((skin & (yy < 400)).astype('f4'), 6); w_ = np.clip(4.4 * hm * sm, 0, 1) * G(up_.astype('f4'), 8)
    w2 = up(w_.astype('f4'), cv2.INTER_LINEAR)[..., None]; C += (G(C, 13) - C) * w2 * .85; Ht[:] = Ht * (1 - .8 * w2[..., 0])
    ys, xs = np.nonzero((w_ > .75)); o_ = r_.permutation(len(ys))
    now = cv2.resize(C, (W, H), interpolation=cv2.INTER_AREA)
    for q in o_[:n]:
        x, y = xs[q], ys[q]; a = HAIRDIR[int(max(y - 14, 0)), int(x)]; u = np.array([np.cos(a), np.sin(a)]); u = -u if u[1] > 0 else u; s0 = r_.uniform(4, 24); L_ = r_.uniform(26, 60); p0 = np.array([x, y]) - u * s0; p1 = p0 + u * L_; bow = np.array([-u[1], u[0]]) * r_.normal(0, 2.)
        kind_ = r_.random(); base = now[int(np.clip(p0[1], 0, H - 1)), int(np.clip(p0[0], 0, W - 1))]
        if kind_ < .34: hand([p0, (p0 + p1) / 2 + bow, p1], r_.uniform(3, 6), base * .92, op=.32, tip=(.3, .95), dry=.35, relief=.1, rag=.8)                                       # flesh carried up between the locks
        elif kind_ < .86: hand([p0 + u * 6, (p0 + p1) / 2 + bow, p1], r_.uniform(1.2, 3.), base * .3 + hexc('#2c2214') * .7, op=r_.uniform(.3, .6), tip=(.97, .6), dry=.35, relief=.2, rag=.8)      # hair coming down over it
        else: hand([p0 + u * 8, (p0 + p1) / 2 + bow, p1 + u * 10], r_.uniform(.8, 1.4), ['#a08a62', '#8a7450', '#bfae88'][r_.integers(3)], op=.55, tip=(.97, .7), dry=.4, relief=.8)
hairline()
def eye_(top, bot, pu, r, glint):
    """The ball and the iris; the lids are flesh, laid over it as paint."""
    T_ = np.array(top, float); B_ = np.array(bot, float); poly = np.vstack([spl(top, 24), spl(bot, 24)[::-1]]); m = np.zeros((H * Q, W * Q), 'u1'); cv2.fillPoly(m, [(poly * Q).astype('i4')], 1, cv2.LINE_8)
    global KM; old = KM.copy(); KM[m > 0] = 99; k = dict(cid=99, ck=0.); cx, cy = pu
    hand([(top[0][0] - 3, cy + 2), (top[-1][0] + 4, cy)], 20, '#97875c', '#6a5d3a', tip=(0, 0), relief=.1, **k)
    hand([(cx + r * 1.9, cy - 8), (cx + r * 2.3, cy + 6)], 5, '#cdbb8c', relief=.2, **k); hand([(top[0][0] + 3, cy + 6), (cx - r * 1.9, cy + 5)], 4, '#b49c6e', relief=.2, **k)
    a = np.linspace(0, 2 * np.pi, 9); ring = lambda R, w, c, c2=None, **q: hand([(cx + R * np.cos(t), cy + R * np.sin(t)) for t in a], w, c, c2, tip=(0, 0), dry=0, rag=0, round=0, **{**k, 'relief': .1, **q})
    ring(r * 1.05, r * 1.12, '#a35c14'); ring(r * 1.95, 1.5, '#2b1707', op=.8)
    arc = lambda R, t0, t1, w, c, **q: hand([(cx + R * np.cos(t), cy + R * np.sin(t)) for t in np.linspace(t0, t1, 6)], w, c, **{**k, 'tip': (.8, .8), 'relief': .4, **q})
    arc(r * 1.45, .35, 2.9, r * .42, '#d98a1e'); arc(r * 1.5, .75, 2.5, r * .28, '#f6bb48', relief=.8); arc(r * 1.55, 1.1, 2.1, r * .14, '#ffdf8e', relief=.8); arc(r * 1.4, 3.3, 6.0, r * .5, '#5a300c', op=.75)
    ring(r * .5, r * .52, '#0c0806', op=1, relief=.1); hand([(p[0], p[1] + 3) for p in top], 4.2, '#1a120a', op=.62, tip=(.5, .5), relief=.1, **k); KM = old
    hand([(glint[0] - 1.6, glint[1] + .6), (glint[0] + 1.6, glint[1] - .6)], 3.3, '#fffaf0', tip=(0, 0), dry=0, rag=0, round=1, relief=1.5, var=0); hand([(cx - r * 1.1, cy + r * .9), (cx - r * .7, cy + r * 1.15)], 1.1, '#ffeab8', op=.8, tip=(0, 0), dry=0)
def off(p, dx, dy): return [(a + dx, b + dy) for a, b in p]
# eyes: ball, then the lids: a heavy hooded upper lid, its soft dark edge, the wet rim below
hand([(510, 446), (520, 446), (530, 446)], 5, '#a5964e', op=.95, tip=(.4, .4), relief=.2)
LT1, LT2 = [(495, 419), (508, 409.5), (525, 404.5), (542, 404.5), (557, 412)], [(495, 419), (507, 425), (525, 427.5), (543, 422.5), (557, 412)]
RT1, RT2 = [(639, 407), (651, 398), (669, 393.5), (685, 394.5), (697, 403)], [(639, 407), (652, 413.5), (671, 417), (687, 412), (697, 403)]
eye_(LT1, LT2, (528, 411), 8.2, (534.5, 407.5)); eye_(RT1, RT2, (670.5, 400.5), 8.0, (677, 397))
def soft_(p, w, col, amt, blur=None, taper=True):
    """Paint worked into the wet flesh: a line with no edge. A dark one is a glaze (it multiplies), a light one is body colour."""
    P = spl(p, 40) * Q; blur = (w * .8 if blur is None else blur) * Q; m_ = int(blur * 3 + w * Q + 4); x0, y0 = np.maximum(P.min(0).astype(int) - m_, 0); x1, y1 = np.minimum(P.max(0).astype(int) + m_, [W * Q, H * Q]); a = np.zeros((y1 - y0, x1 - x0), 'f4')
    for k_ in range(39): u = (k_ + .5) / 39; f = (np.sin(np.pi * np.clip(u * .92 + .06, 0, 1)) ** .6) if taper else 1; b = np.zeros_like(a); cv2.line(b, tuple(int(v) for v in P[k_] - (x0, y0)), tuple(int(v) for v in P[k_ + 1] - (x0, y0)), float(f), max(1, int(w * Q * (.4 + .6 * f))), cv2.LINE_AA); a = np.maximum(a, b)
    a = (G(a, blur) * amt)[..., None]; c = hexc(col); s_ = C[y0:y1, x0:x1]; s_ += ((s_ * c * 1.6 if c.mean() < .4 else c) - s_) * a * (KM[y0:y1, x0:x1] == KINDS.index('skin'))[..., None]
def lids(T_, B_, lt, md, dk):
    soft_(off(T_, 0, -8), 9, md, .55); soft_(off(T_[1:4], 1, -9), 4.5, lt, .75); hand(off(T_[1:4], 3, -9.5), 2.6, lt, op=.55, tip=(.8, .8), dry=.5, rag=1., relief=.8)              # the hood of the upper lid
    soft_(off(T_, 0, -17), 4, dk, .8); soft_(off(T_, 1, -16), 1.6, dk, .7)                                                                                                   # the crease it hangs from
    soft_(off(T_, 0, -.5), 2.4, '#4a3216', .95, 1.); hand(off(T_, 0, .3), 1.5, '#22170c', op=.7, tip=(.7, .5), dry=.25, rag=.8, relief=.05)
    soft_(off(B_, 0, 1.4), 1.8, '#94502f', .6, 1.); soft_(off(B_[1:-1], 0, 4.5), 2.6, lt, .6)
lids(LT1, LT2, '#bfa95f', '#8a7e3e', '#5a5224'); lids(RT1, RT2, '#ecd595', '#b8a35a', '#6e5f2c')
# age: bags, crow's feet, smile folds, frown: shade worked into the flesh, and the light on the roll beside it
def fold(p, w, lt, dx, dy, a=.8, dk='#5a4c22'):
    soft_(p, w * 2.4, dk, a * .55); soft_(p, w, dk, a); soft_(off(p, dx, dy), w * 1.5, lt, a * .62); hand(off(p, dx * 1.1, dy * 1.1), w * .8, lt, op=.4 * a, tip=(.9, .9), dry=.55, rag=1.2, relief=.8)
LTL, LTR = '#ab9a52', '#ecd595'
for p, w, d_ in (([(497, 432), (512, 441), (532, 443), (554, 434)], 2.4, -5), ([(490, 442), (508, 456), (532, 460), (552, 452), (563, 438)], 3.8, -7), ([(502, 466), (524, 473), (546, 466)], 2., -5)): fold(p, w, LTL, 0, d_)
for p, w, d_ in (([(642, 420), (660, 430), (680, 429), (696, 419)], 2.2, -5), ([(640, 434), (658, 446), (680, 445), (702, 432)], 3.4, -7), ([(652, 457), (672, 460), (690, 453)], 1.8, -5)): fold(p, w, LTR, 0, d_)
for p, w in (([(488, 411), (470, 402), (447, 399)], 2.4), ([(486, 420), (466, 420), (440, 426)], 2.6), ([(489, 429), (470, 437), (449, 450)], 2.4)): fold(p, w, '#9a8a48', 1, 5.5, a=.75)
for p, w in (([(700, 398), (709, 392), (717, 388)], 1.6), ([(701, 405), (711, 406), (720, 410)], 1.8), ([(700, 413), (709, 419), (717, 427)], 1.6)): fold(p, w, LTR, 0, 3.8, a=.8)
fold([(684, 468), (697, 488), (703, 512), (700, 534)], 3.4, LTR, 7, 0, a=.85); fold([(568, 470), (550, 498), (543, 530)], 4., '#8f8444', -8, 0, a=.8)
fold([(589, 330), (593, 346), (596, 364)], 2.6, '#d9c481', -6, 0); fold([(619, 324), (617, 344), (621, 360)], 2.6, LTR, 6, 0)
for x_ in (590, 612, 634, 654): soft_([(x_, 522 - abs(x_ - 610) * .10), (x_ + 1, 537 - abs(x_ - 610) * .12)], 2, '#5a4c22', .5)
# brows: heavy, greying, short thick strokes that follow the ridge and hang over the socket
def brow(line, half, n, seed, lift):
    r_ = rough_(seed); P = spl(line, 60); soft_(off([tuple(P[q]) for q in (2, 20, 40, 57)], 0, 7), half * 1.3, '#4a4020', .75)
    for q in (1.05, .8, .6): hand(P[[2, 20, 38, 56]] + r_.normal(0, 1.5, (4, 2)), half * q, '#2a2114', op=.6, tip=(.25, .8), relief=.1, rag=1.8, dry=.4)
    tone_ = [['#241b10', '#33281a', '#2b2115'], ['#4d4029', '#5c4d34', '#443822'], ['#8c7a56', '#7a6a4a', '#a18f68'], ['#d6c49a', '#c0ad82']]
    for i in range(n):
        lay_ = 0 if i < n * .34 else 1 if i < n * .58 else 2 if i < n * .88 else 3
        t = r_.beta(1.05, 1.1); j = int(t * 57); d_ = P[j + 2] - P[j]; d_ /= np.linalg.norm(d_); nn = np.array([d_[1], -d_[0]]); nn *= -np.sign(nn[1]); th = half * (1 - .45 * t ** 2)
        v_ = r_.uniform(-1, .8); a = P[j] + nn * v_ * th * .85; L_ = r_.uniform(13, 27) * (1.15 - .3 * t); turn = lift * (1 - t) ** 1.3 * (.9 if v_ > -.4 else .2) - .6 * t ** 2 * (1 if v_ < .2 else .2) + r_.normal(0, .20)
        u = d_ * np.cos(turn) + nn * np.sin(turn); b = a + u * L_; c = tone_[lay_][r_.integers(len(tone_[lay_]))]
        hand([a, (a + b) / 2 + nn * r_.uniform(0, 2.5), b], r_.uniform(1.8, 3.4) * (1.1, .9, .62, .5)[lay_], c, op=(.8, .7, .7, .8)[lay_], tip=(.45, .92), dry=.5, rag=1.2, relief=[.2, .4, .8, 1.2][lay_])
brow([(597, 362), (570, 347), (532, 341), (488, 346), (444, 366)], 15, 200, 3, .95); brow([(617, 356), (632, 330), (660, 312), (692, 310), (722, 334)], 14, 175, 4, .95)
# teeth: ivory, one stroke down each and one light on it; darker into the corners
KM_ = KM.copy(); tm = np.zeros((H, W), 'u1'); cv2.fillPoly(tm, [np.array([(541, 552), (600, 560), (684, 530), (686, 566), (676, 604), (640, 626), (590, 640), (541, 624)], 'i4')], 1)
inner = is_('teeth') & (tm > 0); z_ = lambda l, r_, t, b: ((l + r_) / 2, t, b, (r_ - l) / 2)
KM[up(inner.astype('u1'), cv2.INTER_NEAREST) > 0] = 98; k = dict(cid=98, ck=0.)
for y_ in (556, 574, 592, 610, 628): hand([(536, y_), (690, y_ - 6)], 14, '#3a2816', dry=0, rag=0, relief=0, tip=(0, 0), op=1, **k)
for l, r_, t, b, sl, v_ in ((541, 553.5, 556, 588, 0, .32), (556, 585, 556, 594, -1, .86), (587, 611, 560, 596.5, 0, 1.), (613, 639, 558, 594, 1.5, .97), (641, 660, 550, 583, 2, .74), (662, 679, 540, 570, 2.5, .45),
                         (542, 558, 592, 622, 1, .28), (561, 587, 602, 634, 0, .66), (589, 613, 606, 638, 0, .82), (615, 639, 602, 634, -1, .78), (640, 658.5, 592, 624, -1, .56), (660, 673, 575, 606, -1, .34)):
    x_, w_ = (l + r_) / 2, (r_ - l) / 2; up_ = t < 572; c_ = mixc('#6b5430', '#eccb84', v_); s_ = mixc('#3f2f19', '#a5854a', v_); a, b_ = ((x_ + sl, t - 6), (x_, b - 1)) if up_ else ((x_ + sl, b + 6), (x_, t + 1))
    hand([a, b_], w_ * 1.0, c_, '#%02x%02x%02x' % tuple(int(q * 255) for q in s_), side=.35, op=.96, dry=.06, rag=.3, round=.6, relief=.35, tip=(0, 0), var=.045, **k)
    if v_ > .4: hand([(a[0] + w_ * .22, a[1] + (9 if up_ else -9)), (b_[0] + w_ * .2, b_[1] + (-5 if up_ else 5))], w_ * .6, mixc('#d2b67a', '#fce8b2', v_), mixc('#c2a468', '#e9d3a0', v_), side=.5, op=.85, dry=.25, rag=.9, round=.2, tip=(.1, .1), relief=.7, **k)
hand([(541, 556), (600, 565), (650, 556), (684, 536)], 4.5, '#3a2614', op=.55, tip=(.3, .3), relief=0, dry=0, **k); KM = KM_
# tusks: long strokes from root to tip
k = dict(cid=KINDS.index('teeth'), ck=0.)
for p, w, c, o_ in (([(520, 632), (520, 590), (512, 535), (503, 488)], 19, '#b58f50', 1), ([(507, 624), (505, 580), (502, 530)], 8, '#74532b', .6), ([(530, 622), (530, 588), (521, 545), (507, 500)], 7, '#e4c480', .7), ([(533, 600), (528, 565), (517, 526)], 2.4, '#f3e0b2', .7), ([(522, 632), (518, 610)], 14, '#6e5430', .55),
                    ([(696, 616), (712, 584), (724, 548), (727, 522)], 17, '#d2aa62', 1), ([(694, 606), (704, 576), (712, 540)], 7, '#94703a', .55), ([(708, 606), (724, 574), (733, 536)], 6, '#f2d694', .75), ([(724, 578), (732, 552), (735, 530)], 2.4, '#fbeac0', .8), ([(692, 616), (702, 598)], 12, '#7a5c34', .5)): hand(p, w, c, op=o_, tip=(.05, .8) if w > 10 else (.8, .9), dry=.12 if w > 10 else .45, rag=.9, relief=.5, **k)
# picked-out locks and the last thick lights
r_ = np.random.default_rng(11); P2 = cv2.resize(ref, (W, H)).mean(2); c2h1, s2h1 = field(10, 3); an_ = .5 * np.arctan2(s2h1, c2h1)[::Q, ::Q]
hs = G((hair & is_('hair')).astype('f4'), 2) > .95; ys, xs = np.nonzero(hs & (P2 > .24) & (yy < 1000)); n_ = 0
for q in r_.permutation(len(ys))[:85]:
    x, y = xs[q], ys[q]; pts = [(x, y)]; pa = None
    for k in range(6):
        a = an_[int(y), int(x)]; u = np.array([np.cos(a), np.sin(a)]); u = -u if (pa is not None and u @ pa < 0) else u; pa = u; x, y = np.clip(x + u[0] * 9, 0, W - 1), np.clip(y + u[1] * 9, 0, H - 1)
        if not hs[int(y), int(x)]: break
        pts.append((x, y))
    if len(pts) > 3: hand(pts, r_.uniform(.8, 1.5), ['#c9b48a', '#a58d62', '#8a7a63', '#d8c69c'][r_.integers(4)], op=.8, tip=(.8, .95), dry=.5, relief=1.6)
def dab(p, w, c='#f6e3b4', under='#d9c184', op=.8):
    """A thick light: first a wider half tone worked into the wet flesh, then the loaded touch on top, broken at its end."""
    P = np.asarray(p, float); hand(P, w * 2.1, under, op=op * .42, dry=.45, rag=1.2, tip=(.6, .8), relief=1.2, var=.03)
    for k in range(3): o_ = rng.normal(0, w * .55, 2); q = P + o_; m = rng.uniform(0, .3); a, b = q[0] + (q[-1] - q[0]) * m, q[-1] + (q[0] - q[-1]) * rng.uniform(0, .3); hand([a, (a + b) / 2 + (q[len(q) // 2] - (q[0] + q[-1]) / 2), b], w * rng.uniform(.45, .8), c, under, side=.7, op=op * rng.uniform(.55, .9), dry=.4, rag=1., tip=(.5, .8), relief=2.4, var=.05)
SK = '#efdba6', '#c9b06c'
soft_([(630, 457), (645, 460), (655, 470)], 6, '#fbe2b4', .75, 5.); hand([(638, 456), (650, 461)], 4, '#fff0cc', op=.6, tip=(.5, .7), dry=.45, rag=1., relief=.5)
for p, w in (([(603, 372), (607, 392), (612, 412)], 3.4), ([(604, 541), (636, 537), (662, 528)], 3.), ([(604, 640), (640, 635), (664, 622)], 3.2), ([(606, 262), (634, 262)], 3.6),
             ([(760, 346), (796, 316)], 2.8), ([(676, 676), (692, 660)], 3.6), ([(650, 344), (672, 334), (694, 334)], 3.)): dab(p, w, *SK, op=.8)
for p, w in (([(530, 14), (512, 50), (498, 84)], 3.), ([(716, 518), (732, 520)], 2.4), ([(570, 954), (596, 966), (616, 990)], 3.2), ([(806, 743), (846, 749)], 2.4), ([(806, 763), (850, 769)], 2.4), ([(270, 549), (302, 563)], 2.4), ([(268, 567), (300, 581)], 2.), ([(300, 197), (338, 215)], 2.4), ([(770, 1153), (800, 1159)], 2.2), ([(286, 1113), (308, 1119)], 2.), ([(916, 957), (936, 961)], 1.8), ([(240, 432), (257, 444)], 1.6)): dab(p, w, '#fbe7a4', '#d2a04a', op=.85)
for p, w, c, u in (([(786, 556), (826, 560)], 3.2, '#c4e0d2', '#79b0ac'), ([(882, 601), (904, 607)], 3., '#fbf0d6', '#d8c69c'), ([(794, 922), (832, 930)], 3.2, '#ecdcb6', '#bfae86'), ([(244, 726), (268, 732)], 2.8, '#e89c78', '#b85c44'), ([(912, 756), (940, 762)], 2.8, '#eda47e', '#c05e44'), ([(425, 86), (433, 108)], 2.8, '#b4d2c4', '#6fa09c'), ([(620, 60), (629, 88)], 2.8, '#eeae8c', '#c2624a'), ([(252, 912), (278, 916)], 2.4, '#7fa69a', '#4c7a78')): dab(p, w, c, u)
# the tent on the brow plait: door and crossed poles
for p, w, c in (([(530, 44), (531, 84)], 15, '#d9b860'), ([(518, 48), (508, 86)], 7, '#f0dca0'), ([(545, 50), (554, 84)], 7, '#c79a48')): hand(p, w, c, op=.9, tip=(.2, 0), dry=.15, relief=1.6, rag=.5, cid=KINDS.index('brass'))
hand([(530, 40), (530, 90)], 9, '#1d130a', tip=(.92, 0), dry=0, relief=.2); hand([(524, 58), (519, 88)], 1.6, '#fff0b8', relief=2.); hand([(518, -4), (535, 20)], 2.6, '#8a6428'); hand([(541, -4), (525, 20)], 2.6, '#e8cc86')
