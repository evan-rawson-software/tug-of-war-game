# Run by gouache.py.
# ---- laid by hand (picture pixels): eyes, brows, mouth, war paint, tent. For another commander: move these.
def line(p):
    p = np.asarray(p, float)
    if len(p) == 2: return p[0] + (p[1] - p[0]) * np.linspace(0, 1, KP)[:, None]
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); o_ = []
    for t in np.linspace(0, len(p) - 1, KP): i = min(int(t), len(p) - 2); u = t - i; a, b_, c, e = q[i:i + 4]; o_.append(.5 * (2 * b_ + (c - a) * u + (2 * a - 5 * b_ + 4 * c - e) * u * u + (3 * b_ - a - 3 * c + e) * u ** 3))
    return np.array(o_)
def h(p, w, c, c2=None, **q): put(line(p)[None], w, hexc(c)[None], None if c2 is None else hexc(c2)[None], **{**dict(dry=.16, rag=.18, var=.035, side=0 if c2 is None else .8), **q})
OB = {v: k for k, v in names.items()}
def group(*kinds_):
    """Clip number for a set of materials or objects: strokes with cid=GRP, ck=0 stay inside them."""
    global IDM; m = np.isin(km, [KN.index(x) for x in kinds_ if x in KN]) | np.isin(ids, [OB[x] for x in kinds_ if x in OB]); IDM = np.where(cv2.resize(m.astype('u1'), (W * Q, H * Q), interpolation=cv2.INTER_NEAREST) > 0, GRP, IDM0).astype('i4')
GRP = 9000; IDM0 = IDM.copy(); KG = dict(cid=GRP, ck=0.); R_ = np.random.default_rng(8)
def curve(p, n):
    p = np.asarray(p, float); q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); o_ = []
    for t in np.linspace(0, len(p) - 1, n): i = min(int(t), len(p) - 2); u = t - i; a, b_, c, e = q[i:i + 4]; o_.append(.5 * (2 * b_ + (c - a) * u + (2 * a - 5 * b_ + 4 * c - e) * u * u + (3 * b_ - a - 3 * c + e) * u ** 3))
    return np.array(o_)
def hair_():
    """Hair combed back from the brow and under the crown plait, in long loaded strokes."""
    global IDM
    group('skin', 'crowncore'); m = np.isin(ids, [OB['hair'], OB['crowncore'], OB['head']]); IDM = np.where(cv2.resize(m.astype('u1'), (W * Q, H * Q), interpolation=cv2.INTER_NEAREST) > 0, GRP, IDM0).astype('i4'); N = 100
    LINE_ = curve([(356, 412), (380, 372), (412, 316), (452, 268), (504, 240), (560, 230), (616, 226), (664, 242), (702, 268), (726, 292), (740, 320)], N); BACK_ = curve([(262, 330), (286, 262), (330, 190), (392, 128), (460, 96), (530, 78), (606, 82), (680, 112), (734, 160), (768, 226), (780, 290)], N)
    def comb(t, a, b_, sh=.085): t = float(np.clip(t, 0, 1)); p, q = LINE_[int(t * (N - 1))], BACK_[int(np.clip(t - sh * np.sin(np.pi * t) ** .5, 0, 1) * (N - 1))]; k = np.linspace(a, b_, 5)[:, None]; return p + (q - p) * k + np.array([14., -10.]) * 4 * k * (1 - k)
    lit_ = lambda t: float(np.interp(t, [0, .12, .35, .6, .8, 1], [.45, .85, 1., .8, .4, .15])); pal = ['#1c1630', '#2a2230', '#40322f', '#5a4940', '#7d6c60', '#b0a193']
    for t in np.linspace(0, 1, 34): h(comb(t, .06, 1.35), 15, '#1c1630' if t > .72 else '#1d1726', dry=.05, **KG)
    h(LINE_[[4, 16, 28, 40, 50]] + [-3, -7], 9, '#2a2230', tip=(.3, 0), dry=.1, **KG); h(LINE_[[48, 60, 72, 84, 96]] + [0, -8], 9, '#1c1630', tip=(0, .3), dry=.1, **KG)
    for i, t in enumerate(np.linspace(.03, .98, 17) + R_.normal(0, .009, 17)):       # broad locks: a middle tone, the light on it, and a dark parting
        v = lit_(t) * (1.05 if i % 2 else .72); a = (.02, .10, -.03)[i % 3]; c = 1 if v < .3 else 2 if v < .62 else 3
        h(comb(t, a, 1.1), R_.uniform(10, 15), pal[c], pal[c - 1], side=.7, tip=(.35, .1), dry=.12, rag=.2, **KG); h(comb(t - .012, a + R_.uniform(.02, .2), R_.uniform(.6, 1.)), R_.uniform(3.5, 7), pal[c + 1], tip=(.45, .5), dry=.25, rag=.3, **KG); h(comb(t + .026, R_.uniform(.0, .35), 1.05), R_.uniform(1.4, 2.8), '#120e20', tip=(.5, .3), dry=.1, **KG)
    for t, a, b_ in ((.14, .1, .9), (.26, .15, .8), (.37, .1, .95), (.49, .15, .8), (.60, .1, .8)): h(comb(t, a, b_), 3.2, '#c0b3a4' if t < .5 else '#93857c', tip=(.7, .6), dry=.3, **KG)
    for t in (.78, .87, .95): h(comb(t, .1, .8), 5, '#4b4668', tip=(.6, .5), dry=.3, **KG)
    IDM = IDM0
def eye_(e, cx, cy, r, L_, T_, R_, low, lit):
    k = dict(cid=e, ck=0.)
    h([(L_[0], cy - 4), (R_[0], cy - 6)], 26, '#f3e8cc', **k); h([(L_[0] + 3, cy + 8), (cx - r, cy + 14)], 9, '#fffaf0', **k); h([(cx + r + 2, cy - 14), (cx + r + 8, cy + 10)], 7, '#d8c4c0', **k)
    arc = lambda R, t0, t1: [(cx + R * np.cos(t), cy + R * np.sin(t)) for t in np.linspace(t0, t1, 7)]
    h(arc(r * .55, -.4, 5.9), r * .56, '#a8461e', dry=0, rag=0, **k); h(arc(r * .74, .35, 3.0), r * .34, '#f09a1c', dry=0, **k); h(arc(r * .76, .75, 2.5), r * .24, '#ffd247', dry=0, **k); h(arc(r * .78, 1.3, 2.1), r * .13, '#fff2a0', dry=0, **k)
    h(arc(r * .97, -.5, 5.8), r * .10, '#4a1a3c', dry=0, rag=0, **k); h([(cx, cy - r * .44), (cx, cy + r * .46)], r * .40, '#160d2a', dry=0, rag=0, round=.5, **k)
    h([(p[0], p[1] + 5) for p in (L_, T_, R_)], 5, '#4a3a78', op=.55, tip=(.4, .4), **k)
    # the hood of the lid: a dark crease, one broad plane, a light on it, and only a soft edge where it meets the eye
    U = lambda dy, dx=0: [(L_[0] + dx, L_[1] + dy * .8), (T_[0], T_[1] + dy), (R_[0] + dx * .5, R_[1] + dy * .85)]
    h(U(-24), 6, '#2f6470', tip=(.6, .6)); h(U(-10), 12, lit[1], lit[0], side=.6, tip=(.45, .4)); h(U(-15), 5.5, lit[2], tip=(.65, .65)); h(U(-1), 2.9, '#2a3350', dry=.05, rag=.15, tip=(.7, .35))
    # wet rim, bag, the crease under the bag
    h(low, 2.2, '#96505a', dry=.1, tip=(.8, .8)); o_ = lambda dy, sx=1.: [(cx + (p[0] - cx) * sx, p[1] + dy) for p in low]; h(o_(7), 4.6, lit[2], tip=(.7, .7)); h(o_(15, 1.12), 4.4, lit[3], tip=(.7, .7)); h(o_(24, 1.12), 6, lit[1], tip=(.7, .6)); h(o_(33, 1.02), 4, lit[3], tip=(.8, .75))
    h([(cx + r * .20, cy - r * .30), (cx + r * .56, cy - r * .22)], r * .20, '#fffef8', dry=0, rag=0, var=0); h([(cx - r * .55, cy + r * .5), (cx - r * .3, cy + r * .62)], r * .09, '#fff7c8', dry=0, var=0)
def face():
    HD = dict(cid=OB['head'], ck=0.)
    # cheeks, forehead
    h([(400, 478), (470, 446)], 12, '#efc072'); h([(432, 474), (484, 458)], 8, '#f7a86a'); h([(398, 470), (424, 454)], 6, '#f3e79c')
    for q, w, c in (([(462, 300), (506, 279), (554, 282)], 5, '#5ea35e'), ([(470, 288), (508, 269), (546, 270)], 4, '#e6e28e'), ([(600, 276), (640, 262), (682, 268)], 5, '#4f9a68'), ([(602, 266), (636, 253), (668, 257)], 3.6, '#cfdc74'), ([(486, 268), (520, 254), (556, 256)], 4, '#6fae62'), ([(586, 256), (616, 247), (652, 250)], 3.6, '#5ea35e')): h(q, w, c, tip=(.85, .85), dry=.25, **HD)
    # crow's feet: wedges of shade with a light between
    for a, b_ in (((464, 408), (418, 390)), ((462, 420), (408, 420)), ((466, 432), (420, 450))): m = ((a[0] + b_[0]) / 2, (a[1] + b_[1]) / 2 + 3); h([a, m, b_], 4.6, '#4b9080', tip=(.15, .92), **HD); h([(a[0] - 4, a[1] + 7), (m[0], m[1] + 7), (b_[0] + 6, b_[1] + 6)], 3, '#f3e79c', tip=(.5, .8), **HD)
    for a, b_ in (((712, 390), (728, 382)), ((711, 400), (730, 402))): h([a, b_], 3, '#24506a', tip=(.1, .85), **HD)
    # nose: bridge, ball, two wings, the plane under it, its shadow, and the lip as one plane that turns
    h([(606, 380), (610, 428)], 5, '#fff6b4', tip=(.6, .3)); h([(622, 372), (634, 430)], 6, '#9fc458', tip=(.6, .3))
    h([(546, 520), (600, 530), (668, 514)], 17, '#5da06c', tip=(.35, .4), **HD); h([(552, 540), (604, 548), (668, 533)], 9, '#a5cc58', '#6fae62', side=.5, tip=(.4, .5), **HD); h([(552, 546), (596, 552)], 4, '#dfe58c', tip=(.6, .7), **HD); h([(664, 512), (694, 500)], 10, '#3a7f7a', tip=(.3, .4), **HD)
    h([(568, 506), (612, 517), (664, 503)], 9.5, '#275064', dry=.05, tip=(.45, .5), **HD)
    h([(603, 527), (601, 541)], 3.6, '#3f8a74', tip=(.2, .5), **HD); h([(617, 526), (618, 541)], 3.6, '#c3d566', tip=(.3, .5), **HD)
    h([(566, 466), (558, 484), (568, 502)], 4.5, '#275064', tip=(.7, .5), **HD); h([(580, 472), (572, 486), (582, 499)], 10.5, '#d98f58', tip=(.35, .3), **HD); h([(574, 474), (570, 486)], 5, '#fbc07a', tip=(.4, .5), **HD)
    h([(670, 466), (681, 482), (670, 495)], 10, '#5a7a62', tip=(.35, .3), **HD); h([(682, 466), (692, 484), (682, 499)], 3.2, '#1f4458', tip=(.6, .6), **HD)
    h([(598, 474), (626, 482), (662, 472)], 15, '#ee9a5a', tip=(.3, .3), **HD); h([(602, 494), (630, 499), (656, 490)], 6.5, '#a85a4c', tip=(.4, .4), **HD); h([(598, 459), (636, 455)], 9.5, '#fdbd78', tip=(.3, .3), **HD); h([(608, 447), (630, 445)], 6.5, '#fff0b8', tip=(.2, .3), **HD); h([(654, 462), (664, 478)], 6, '#a8685a', tip=(.4, .4), **HD)
    h([(583, 503), (602, 507)], 5.4, '#2a1638', tip=(.45, .35), dry=.05, **HD); h([(634, 507), (656, 500)], 5.4, '#2a1638', tip=(.35, .45), dry=.05, **HD)
    h([(696, 484), (708, 506), (706, 530)], 5, '#1f4458', tip=(.6, .7), **HD); h([(552, 492), (542, 512)], 5, '#2f6470', tip=(.5, .6), **HD)
    # war paint
    for p, w, c in (([(558, 236), (568, 262), (580, 292)], 13, '#e8402c'), ([(574, 276), (586, 304), (594, 332)], 10.5, '#cf2b34'), ([(554, 240), (563, 270)], 5, '#fb7a4c'),
                    ([(394, 514), (440, 501), (494, 476)], 9, '#e8402c'), ([(402, 545), (438, 533), (470, 509)], 8.5, '#cf2b34'), ([(398, 508), (424, 501), (452, 489)], 4, '#fb7a4c'), ([(440, 507), (480, 489)], 4, '#c02838'),
                    ([(688, 451), (712, 460), (740, 484)], 7, '#b32848'), ([(686, 476), (708, 488)], 6.5, '#8a2050'),
                    ([(586, 654), (584, 684), (590, 716)], 8.5, '#e8402c'), ([(619, 652), (618, 690), (623, 721)], 8.5, '#e23a2e'), ([(652, 646), (654, 680), (651, 711)], 8, '#cf2b34'), ([(582, 656), (580, 688)], 4, '#fb7a4c'), ([(615, 655), (614, 690)], 4, '#fb7a4c')):
        for v_ in (0, 1): h(np.asarray(p, float) + rng.normal(0, 1.6, (len(p), 2)) * v_, w * (1 - .28 * v_), c, cid=OB['head'], ck=0., dry=.5, rag=.5, var=.07, tip=(.12, .22), relief=.6)
    # mouth: lips, then one or two marks to a tooth
    h([(541, 606), (600, 612), (668, 590)], 9, '#2a1440', cid=OB['teeth'], ck=0.)
    for p, w, c in (([(560, 562), (560, 588)], 17, '#e9d8c4'), ([(552, 562), (552, 580)], 9, '#fff6dc'), ([(612, 562), (614, 590)], 19, '#f7e8cc'), ([(606, 566), (606, 584)], 9, '#fffaea'), ([(655, 552), (657, 577)], 15, '#cdbccb'), ([(683, 540), (680, 562)], 10, '#a698bd'),
                    ([(573, 604), (573, 628)], 18, '#d9c9c6'), ([(622, 610), (620, 632)], 18, '#fbefcf'), ([(657, 598), (652, 618)], 14, '#c4b4c6')): h(p, w, c, cid=OB['teeth'], ck=0., dry=0, rag=.05)
    for p in ([(589.5, 560), (591, 590)], [(637, 556), (639, 580)], [(596, 606), (596, 632)], [(641, 604), (640, 624)]): h(p, 1.5, '#4a3468', dry=0, cid=OB['teeth'], ck=0.)
    h([(541, 552), (600, 558), (650, 548), (696, 528)], 3.6, '#8a4a58', '#5e3054', tip=(.6, .7)); h([(542, 636), (590, 643), (645, 636), (692, 610)], 5, '#b8705a', '#7e4458', tip=(.6, .7)); h([(566, 639), (615, 641)], 2.2, '#eec08a', tip=(.6, .7))
    # tusk lights
    h([(502, 505), (500, 590)], 5, '#fffdf0', tip=(.8, .4)); h([(520, 560), (524, 622)], 6, '#bdb2c0', tip=(.6, .3), cid=OB['tusks'], ck=0.); h([(738, 545), (716, 602)], 4, '#ead9d0', tip=(.5, .7))
    eye_(OB['eye-1'], 524, 413, 21.5, (474, 414), (519, 399), (562, 404), [(484, 426), (512, 438), (554, 430)], ('#8dba55', '#a9cc5c', '#f3e79c', '#4b9080')); eye_(OB['eye1'], 677, 402, 20, (637, 404), (675, 388), (710, 396), [(642, 414), (668, 426), (704, 417)], ('#4b9080', '#7fb558', '#cfdc74', '#2f6470'))
    # brows: heavy, going grey; her right one low, her left one cocked
    for ln, hw, s_ in ((curve([(598, 356), (560, 334), (512, 324), (460, 330), (408, 356)], 60), 11.5, 3), (curve([(612, 344), (632, 302), (662, 279), (700, 280), (728, 312)], 60), 10.5, 4)):
        r_ = np.random.default_rng(s_); h(ln[[1, 15, 30, 45, 58]], hw, '#1f1830', tip=(.12, .55), dry=.1); pal = ['#2a2230', '#40322f', '#5d4c43', '#8a7b70', '#c4b8a8']
        for k in range(26):
            q = (k * 7 % 26) / 26; j_ = int(3 + q * 50); d_ = ln[j_ + 3] - ln[j_]; d_ /= np.hypot(*d_); nn = np.array([d_[1], -d_[0]]); nn *= -np.sign(nn[1]); th = .75 * (1 - q) ** 1.5 + .12 - .5 * q ** 3; u = d_ * np.cos(th) + nn * np.sin(th); a = ln[j_] + nn * hw * r_.uniform(-.75, .35); L_ = r_.uniform(17, 27)
            h([a, a + u * L_], (5, 4.4, 3.8, 3, 2.2)[k // 6], pal[k // 6], tip=(.1, .6), dry=.2, rag=.3)
def gear_():
    # the tent on the brow plait, a plane to a stroke
    for p, w, c in (([(531, 14), (500, 90)], 10, '#fff2b0'), ([(531, 12), (519, 90)], 9, '#fbd75c'), ([(532, 12), (545, 90)], 10, '#f0b12e'), ([(533, 14), (566, 90)], 9, '#c87a2c'), ([(533, 48), (532, 92)], 8, '#4a1d40'), ([(488, 90), (580, 88)], 4, '#fbd75c')): h(p, w, c, tip=(.8, 0) if w > 4 and p[0][1] < 60 else (0, 0), dry=.05)
    h([(520, -4), (536, 22)], 3, '#8f4a4c'); h([(542, -4), (526, 22)], 3, '#c87a2c')
    for p in ([(515, 1062), (556, 972)], [(592, 1062), (546, 972)], [(504, 1058), (604, 1058)]): h(p, 6.5, '#5e2840', dry=.1)
    # the far ear, the hide's edge and the painted tents on it
    h([(738, 384), (775, 352), (822, 302)], 17, '#3f7f78', tip=(.2, .97), rag=.1); h([(742, 362), (780, 336), (822, 302)], 7, '#8fe0c4', tip=(.4, .95)); h([(752, 384), (780, 356)], 7, '#2f6470', tip=(.3, .8))
    h([(552, 1058), (551, 1024)], 5, '#5e2840', tip=(0, .6))
def hides():
    """The lower right: the hem of the wrapped hide, its painted band of tents, and the big tufts of the pelt beside it."""
    global IDM
    group('hide1', 'hide2', 'cord', 'fur', 'tunic')
    # the hide in the shade of the plait: broad planes, the light one where it turns to us
    group('hide1', 'hide2', 'cord')
    for p, w, c in (([(1040, 1100), (836, 1120)], 44, '#4a2350'), ([(1040, 1170), (836, 1190)], 40, '#6a2f48'), ([(1040, 1250), (836, 1268)], 50, '#7e3b4c'), ([(1010, 1186), (940, 1194)], 20, '#8e4344'), ([(1036, 1262), (960, 1272)], 24, '#94483f'), ([(1030, 1228), (985, 1232)], 12, '#a9563c')): h(p, w, c, tip=(.0, .0), dry=.28, **KG)
    group('hide1', 'hide2', 'cord', 'fur')
    for x_, y_, s_ in ((884, 1246, 1.), (980, 1240, 1.05)):       # two more tents, painted large on the plain hide
        A_ = (x_ + 2, y_ - 62 * s_); h([A_, (x_ - 26 * s_, y_ + 26)], 21 * s_, '#d9a57c', tip=(.94, 0), dry=.12, **KG); h([A_, (x_ + 26 * s_, y_ + 26)], 21 * s_, '#a8675c', tip=(.94, 0), dry=.12, **KG); h([(x_, y_ - 18), (x_ - 2, y_ + 28)], 9 * s_, '#4a2350', tip=(.9, 0), dry=.05, **KG); h([(x_ - 1, y_ - 58 * s_), (x_ - 40 * s_, y_ + 24)], 3.4, '#f3d0a0', tip=(.4, .1), **KG); h([(x_ - 7, y_ - 74 * s_), (x_ + 8, y_ - 54 * s_)], 2.6, '#d9a57c', **KG); h([(x_ + 11, y_ - 74 * s_), (x_ - 4, y_ - 54 * s_)], 2.6, '#a8675c', **KG)
    group('hide1', 'hide2', 'cord'); h([(836, 1283), (1040, 1278)], 6, '#8e1f42', dry=.1, **KG)
    # the pelt: big leaf-shaped tufts in shade, a plane to a stroke, lapping like tiles
    group('fur', 'hide1', 'hide2')
    for i, (a, b_, w) in enumerate((((852, 1010), (846, 1140), 34), ((934, 1030), (916, 1152), 36), ((1016, 1020), (1050, 1140), 36), ((886, 985), (888, 1118), 36), ((978, 976), (1002, 1104), 42), ((868, 880), (862, 1010), 34), ((1024, 900), (1050, 1030), 38), ((960, 884), (966, 1006), 34), ((1000, 806), (1026, 930), 38), ((968, 720), (994, 850), 34), ((1030, 716), (1060, 840), 36))):
        a, b_ = np.array(a, float), np.array(b_, float); q = np.array([a, a + (b_ - a) * .45 + [6, 0], b_]); c = (('#6f4260', '#a0664c', '#d6a06c'), ('#7e4c5c', '#b57850', '#e8b87c'), ('#5a3a5e', '#8c5560', '#b9855e'))[(i * 5 // 3) % 3]
        h(q + [7, 10], w * 1.04, '#3a2450', tip=(.45, .94), dry=.05, **KG); h(q, w, c[0], tip=(.45, .94), dry=.05, **KG); h(q - [w * .30, 2], w * .56, c[1], tip=(.45, .94), dry=.12, **KG); h([q[0] + [-w * .42, 16], q[1] - [w * .44, 0]], w * .2, c[2], tip=(.4, .5), dry=.22, **KG)
    e = np.array([(566, 1066), (626, 1138), (686, 1210), (758, 1300)], float); nn = np.array([.78, -.63])
    group('hide1', 'hide2', 'cord', 'tunic'); h(e - nn * 14, 13, '#4c1848', dry=.05, **KG); h(e + nn * 44, 36, '#c87848', **KG); h(e + nn * 66, 27, '#8e1f42', dry=.1, **KG); h(e + nn * 40, 3.2, '#f3dcae', dry=.2, **KG); h(e + nn * 92, 3.2, '#f3dcae', dry=.2, **KG); h(e + nn * 8, 10, '#e5b074', dry=.1, **KG); h(e + nn * 2, 3.6, '#ffe0a8', dry=.25, **KG)
    for q in (.08, .38, .68, .97):
        x_, y_ = curve(e + nn * 66, 50)[int(q * 49)]; h([(x_ + 2, y_ - 31), (x_ - 18, y_ + 22)], 12, '#fff2cc', tip=(.92, 0), dry=.05, **KG); h([(x_ + 2, y_ - 31), (x_ + 18, y_ + 22)], 12, '#e0b88c', tip=(.92, 0), dry=.05, **KG); h([(x_ + 1, y_ - 6), (x_, y_ + 20)], 5, '#4c1848', tip=(.85, 0), dry=.05, **KG)
    # stitches over the hem again
    for q in (.16, .44, .72): x_, y_ = curve(e, 50)[int(q * 49)]; h([(x_ - 20, y_ + 16), (x_ + 24, y_ - 18)], 9.5, '#4c1848', dry=0, **KG); h([(x_ - 21, y_ + 12), (x_ + 23, y_ - 22)], 8, '#ead9b4', dry=.05, **KG); h([(x_ - 18, y_ + 6), (x_ + 18, y_ - 22)], 3, '#fffdf0', **KG)
    IDM = IDM0
def ring_():
    h([(270, 424), (326, 412)], 13, '#4b9080', '#2f6470', tip=(.3, .2)); h([(262, 408), (316, 400)], 5, '#8dba55', tip=(.5, .4))
    a = lambda t0, t1, R=25: [(228 + R * np.cos(t), 468 + R * 1.08 * np.sin(t)) for t in np.linspace(t0, t1, 7)]
    h(a(-1.3, 4.4), 4.6, '#c87a2c', dry=0); h(a(1.2, 4.2), 3.6, '#f0b12e', dry=.1); h(a(2.3, 3.8, 26), 1.9, '#fff0a0', tip=(.5, .5))
    h([(204, 226), (262, 240), (320, 272)], 12, '#fbd75c'); h([(212, 254), (264, 266), (314, 296)], 11, '#f0b12e'); h([(208, 240), (262, 254), (318, 285)], 2.4, '#8f4a4c', tip=(.3, .5)); h([(214, 220), (264, 233), (300, 250)], 4, '#fff6c4', tip=(.3, .5)); h([(288, 288), (318, 304)], 4, '#c87a2c', tip=(.3, .5))
hair_(); hides(); ring_(); face(); gear_()
