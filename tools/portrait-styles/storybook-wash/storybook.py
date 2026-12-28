"""STORYBOOK WASH: Magra as a fairy-tale book illustration, a dip-pen drawing in sepia with transparent watercolour.
Run:  OMP_NUM_THREADS=1 python3 storybook.py      (about 20 s, one core; no Blender, no 3D render used)
Out:  final.png (1024x1280, bust on clear ground, washes on an opaque paper-tinted body), back.png (paper with a loose tinted wash)
Files: shapes.py  the face drawing, every shape and line placed by hand; wash.py  the watercolour and the pens; pen.py  curves, strokes, plait maker.
A second commander needs: a new shapes.py (face, eyes, mouth, brows, shadow shapes, lines with their pressure), in this file new outlines for hair, clothes and jewels
(CROWN..RING below), the list of washes (which colour, where the light is left, where the shade runs in) and the order in which the forms cover each other.
wash.py and pen.py stay as they are; plaits, beads, fur, trims and swept hair can be taken over with new numbers."""
from wash import *; from wash import _n; from shapes import *; from PIL import Image
R=np.random.default_rng(11)
# pigments: what one full coat leaves of white
SAGE=(.66,.75,.585); MOSS=(.56,.62,.53); TEAL=(.52,.64,.64); VIOLET=(.60,.56,.75); ROSE=(.86,.53,.48); OCHRE=(.90,.70,.36); BRICK=(.82,.18,.13); GOLD=(.86,.58,.20); RUST=(.62,.34,.20)
UMBER=(.70,.55,.41); SEPIA=(.46,.36,.33); PLUM=(.42,.35,.44); INDIGO=(.36,.36,.50); BLUE=(.26,.60,.76); BONE=(.92,.84,.67); TAN=(.84,.64,.43); DARK=(.28,.15,.14); GREY=(.68,.63,.64)
def circle(x,y,r,n=14,sq=1.,j=0): a=np.linspace(0,2*np.pi,n,endpoint=False); return [(x+r*np.cos(t)*(1+j*R.normal()),y+r*sq*np.sin(t)*(1+j*R.normal())) for t in a]
def lock(x,y,a,L,w,b=.3):
    """a tuft: root at x,y, heading a (radians), length L, width w, bend b"""
    t=np.linspace(0,1,14); h=a+b*t; X=x+np.r_[0,np.cumsum(np.cos(h))[:-1]]*L/14; Y=y+np.r_[0,np.cumsum(np.sin(h))[:-1]]*L/14; C=np.c_[X,Y]; N,_=normals(C); wd=w*np.interp(t,[0,.12,.4,1],[.1,.7,1,0])/2
    return np.vstack([C+N*wd[:,None],(C-N*wd[:,None])[::-1]]),C
def flow(x,y):
    c=np.array([545,560.]) ; d=np.array([x,y])-c; d/=np.hypot(*d)+1e-6; v=d*np.array([.75,.35])+np.array([0,.75]); return np.arctan2(v[1],v[0])
def ribbon(C,w,t0=0,t1=1):
    C=C[int(max(0,t0)*(len(C)-1)):int(min(1,t1)*(len(C)-1))+1]; C=even(C,2.); N,_=normals(C); t=np.linspace(0,1,len(C)); wd=w*np.sin(np.pi*np.clip(t*.96+.02,0,1))**.6/2; return np.vstack([C+N*wd[:,None],(C-N*wd[:,None])[::-1]])
raw=lambda L:mask(*L,raw=True)
# ------------------------------------------------ plaits
def side(pts,w,n,ph=0,s0=1,loose=1.): C=even(curve(pts),1.); return C,plait(C,w,n,R,s0=s0,ph=ph,loose=loose)
CROWN=side([(306,372),(252,316),(228,254),(258,186),(314,124),(398,78),(486,64),(574,64),(648,100),(696,152),(728,206),(742,246),(748,276)],lambda t:np.interp(t,[0,.12,.3,.5,.7,.9,1],[18,37,45,40,45,34,20]),15)
PR=side([(338,410),(282,520),(244,640),(240,760),(232,880),(262,990),(282,1090),(280,1150)],lambda t:np.interp(t,[0,.12,.4,.7,1],[36,53,45,50,32]),12)
PL=side([(716,400),(766,474),(806,580),(808,700),(822,800),(800,900),(780,1000),(778,1100),(764,1180)],lambda t:np.interp(t,[0,.12,.45,.7,1],[26,46,51,44,32]),13)
PR2=side([(290,430),(186,566),(130,670),(118,770),(98,870),(106,955)],lambda t:np.interp(t,[0,.2,.6,1],[22,31,26,22]),12,loose=1.3)
PL2=side([(756,420),(846,540),(888,640),(902,750),(918,850),(906,950),(908,975)],lambda t:np.interp(t,[0,.2,.6,1],[20,28,31,22]),13,loose=1.3)
def bead(C,t,hw,h,sk):
    """a worn drum bead across the plait: outline, and q(u,v) that places marks on it. sk: how far it sits askew"""
    i=int(t*(len(C)-1)); p=C[i]; N,T=normals(C); n,tt=N[i],T[i]; c,s=np.cos(sk),np.sin(sk); n,tt=n*c+tt*s,tt*c-n*s; q=lambda u,v:tuple(p+n*u*hw+tt*(v+.20*(1-u*u))*h)
    o=[(-1,-.62),(-.5,-.74),(0,-.80),(.5,-.72),(.98,-.60),(1.09,-.25),(1.08,.3),(.98,.70),(.5,.80),(0,.86),(-.5,.78),(-1,.68),(-1.08,.28),(-1.1,-.25)]
    return [q(u+R.normal()*.025,v+R.normal()*.05) for u,v in o],q
BEADS=[('PR2',PR2,.31,33,21,BLUE,'zig'),('PR2',PR2,.62,29,25,GOLD,'ring'),('PR2',PR2,.93,25,24,GOLD,'ring'),('PL2',PL2,.40,32,21,BONE,'dot'),('PL2',PL2,.65,33,23,BRICK,'ring'),('PL2',PL2,.96,25,24,GOLD,'ring'),
 ('PR',PR,.19,56,34,GOLD,'ring'),('PR',PR,.42,54,28,BRICK,'zig'),('PR',PR,.68,56,29,BLUE,'dot'),('PR',PR,.96,38,31,GOLD,'ring'),('PL',PL,.25,54,31,BLUE,'zig'),('PL',PL,.48,56,32,GOLD,'ring'),('PL',PL,.69,52,30,BONE,'dot'),('PL',PL,.97,40,30,GOLD,'ring'),
 ('CROWN',CROWN,.16,47,25,GOLD,'ring'),('CROWN',CROWN,.41,48,24,BLUE,'dot'),('CROWN',CROWN,.70,47,22,BRICK,'zig'),('CROWN',CROWN,.90,40,22,GOLD,'ring')]
BEADS=[(*b,*bead(b[1][0],b[2],b[3],b[4],R.normal()*.09)) for b in BEADS]
def tail(C,w,L):
    e=C[-1]; T=(C[-1]-C[-12]); T/=np.hypot(*T); a=np.arctan2(T[1],T[0]); return [lock(e[0]+k*w*.16*-T[1],e[1]+k*w*.16*T[0],a+k*.05+R.normal()*.05,L*(1-.05*abs(k))+R.normal()*9,w*.40,-.05*k+R.normal()*.1) for k in range(-3,4)]
TAILS={k:tail(P[0],w,L) for k,P,w,L in(('PR',PR,54,92),('PL',PL,54,82),('PR2',PR2,36,64),('PL2',PL2,36,64))}
# ------------------------------------------------ hair swept from the brow to the crown plait
CAPH=[(334,404,1),(318,336),(262,300),(262,220),(320,140),(420,100),(540,90),(650,120),(700,190),(722,262),(736,330),(742,400),(752,440,1),(730,410),(716,372),(728,330),(716,286),(704,248),(676,214),(620,196),(552,204),(500,224),(448,248),(396,290),(364,336),(346,380)]
SWEEP=[[(346,392),(314,350),(276,312),(250,290)],[(366,352),(330,312),(292,272),(262,240)],[(392,316),(352,276),(316,232),(286,196)],[(424,280),(380,240),(350,196),(326,160)],[(458,254),(414,214),(390,168),(372,128)],
 [(496,236),(452,196),(430,150),(420,110)],[(526,222),(488,180),(462,140),(448,104)],[(556,214),(530,172),(508,134),(490,102)],[(594,208),(578,164),(560,130),(544,102)],[(630,206),(626,168),(614,136),(602,108)],[(664,220),(670,190),(672,166),(670,140)],[(692,242),(700,220),(702,200),(700,180)],[(710,276),(720,258),(722,240),(722,224)]]
STR=[]; g_=lambda c:np.c_[np.interp(np.linspace(0,1,60),np.linspace(0,1,len(c)),c[:,0]),np.interp(np.linspace(0,1,60),np.linspace(0,1,len(c)),c[:,1])]
for i in range(len(SWEEP)-1):
    a,b=g_(curve(SWEEP[i])),g_(curve(SWEEP[i+1]))
    for u in np.arange(0,1,.17)+R.uniform(-.05,.05,6): u2=u+R.normal()*.16; t=np.linspace(0,1,60)[:,None]; C=a*(1-u)+b*u; C=C*(1-t)+(a*(1-u2)+b*u2)*t; d=(C[0]-C[4])/np.hypot(*(C[0]-C[4])); STR.append(np.vstack([C[0]+d*R.uniform(2,22),C]))
# ------------------------------------------------ fur, hides, tunic, necklace
MB_L=[(-30,770,1),(40,742),(120,716),(210,680),(300,630),(350,600),(404,700),(414,770),(432,850),(420,950),(384,1022),(300,1052),(180,1066),(70,1076),(-30,1084,1)]
MB_R=[(650,770),(692,690),(756,590),(810,640),(890,700),(970,738),(1054,772,1),(1054,1070,1),(950,1068),(850,1076),(740,1040),(672,970),(650,880)]
def fringe(poly,a,b,n,L,w,j=.25):
    C=curve(poly,True); out=[]
    for t in np.linspace(a,b,n): p=at(C,t+R.normal()*.004); out.append(lock(p[0],p[1]-L*.25,flow(*p)+R.normal()*j,L*(1+.28*R.normal()),w*(1+.2*R.normal()),R.normal()*.3))
    return out
FR=fringe(MB_L,.02,.98,58,70,29)+fringe(MB_R,.02,.98,58,70,29)
INNER=[lock(410+R.normal()*6-.02*(y-720),y,1.2+R.normal()*.2,60*R.uniform(.8,1.3),19,.3) for y in np.linspace(720,880,13)]+[lock(660+R.normal()*6,y,1.95+R.normal()*.2,60*R.uniform(.8,1.3),19,-.3) for y in np.linspace(730,880,12)]
HIDE1=[(-30,1050,1),(220,1030),(420,1000),(470,1060),(506,1096,1),(464,1184),(404,1310,1),(-30,1310,1)]
HIDE2=[(600,1000),(700,1000),(1054,1010,1),(1054,1310,1),(748,1310,1),(652,1180),(582,1090,1)]
TUNIC=[(396,880,1),(540,930),(694,880,1),(686,1040),(596,1080),(756,1310,1),(390,1310,1),(500,1080),(400,1030)]
TRIM1=[(506,1094,1),(464,1184),(404,1310,1),(362,1310,1),(424,1172),(466,1078,1)]; TRIM2=[(584,1090,1),(652,1180),(748,1310,1),(792,1310,1),(690,1164),(622,1070,1)]
PATCHES=[[(330,1106,1),(352,1096),(404,1112,1),(398,1150),(384,1176,1),(340,1166),(318,1158,1)],[(860,1096,1),(920,1086),(948,1096,1),(944,1140),(930,1166,1),(880,1160),(850,1150,1)]]
TOG=[lock(x,y,a,L,17,0)[0] for x,y,a,L in((562,1102,-.55,62),(612,1168,-.60,64),(664,1238,-.62,64))]
CORD=[(412,884),(480,904),(540,910),(604,904),(660,882),(664,908),(604,930),(540,937),(480,930),(412,911)]
fang=lambda x,y,a,L,w,b=0: lock(x,y,a,L,w,b)[0]
FANGS=[fang(430,906,1.98,104,34,.12),fang(464,920,1.86,118,36,-.1),fang(500,926,1.75,84,30,.1),fang(588,928,1.40,82,30,-.1),fang(622,922,1.28,112,37,.12),fang(652,904,1.22,96,32,-.1)]
DISC=circle(549,1025,81,j=.008); TENT=[(528,2,1),(550,46),(577,92,1),(528,99),(480,94,1),(505,46)]; RING=circle(236,458,35,sq=1.1)
BACK_L=[(296,430),(346,430),(346,520),(330,570),(290,560),(262,490)]; BACK_R=[(708,362),(744,358),(778,398),(800,470),(796,560),(752,560),(736,460)]
# ------------------------------------------------ who covers whom (back to front)
RG={}
def reg(k,m): RG[k]=m
reg('neck',mask(NECK)); reg('tunic',mask(TUNIC)); reg('hide1',mask(HIDE1)); reg('hide2',mask(HIDE2)); reg('trim1',mask(TRIM1)); reg('trim2',mask(TRIM2)); reg('tog',raw(TOG))
reg('mantle',np.maximum(mask(MB_L,MB_R),raw([f[0] for f in FR+INNER]))); reg('cord',mask(CORD)); reg('fangs',raw(FANGS)); reg('disc',mask(DISC)); reg('back',mask(BACK_L,BACK_R))
def pl(k,P): reg(k,raw([l[0] for l in P[1]+TAILS.get(k,[])])); [reg('b_%s%d'%(k,i),mask(b[7])) for i,b in enumerate(BEADS) if b[0]==k]
pl('PR2',PR2); pl('PL2',PL2); reg('cap2',mask([(700,250),(724,250),(744,310),(752,380),(756,440),(738,424),(708,380)])); pl('PR',PR); pl('PL',PL); reg('ear_r',mask(EAR_R))
RG['face']=mask(FACE); RG['cap']=np.clip(np.maximum(mask(CAPH)*(XX<728),raw([ribbon(C,R.uniform(5,11),0,.6) for C in STR])),0,1); pl('CROWN',CROWN); reg('ear_l',mask(EAR_L)); reg('tent',mask(TENT)); reg('ring',np.clip(mask(RING)-mask(circle(236,458,27,sq=1.12)),0,1))
reg('tuskr',mask(TUSK_R))     # the gold tusk pokes out past the cheek, in front of all
names=list(RG); VIS={}; cover=np.zeros((H,W),'f4')
for k in names[::-1]: VIS[k]=RG[k]*(1-cover); cover=np.maximum(cover,RG[k])
# the bust fades out: each garment ends in dry brush strokes of its own length
BR=_n(sum(k*_n(nd.gaussian_filter(R.standard_normal((H,W)).astype('f4'),s,mode='wrap')) for k,s in((.45,(70,1.5)),(1.,(90,5.)))))
def bristle(ang,t): a=np.deg2rad(ang); sn,cs=np.float32(np.sin(a)),np.float32(np.cos(a)); return np.clip((cv2.remap(BR,1.4*(XX*sn+YY*cs)+300,YY*sn-XX*cs+300,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)-t)*2.5,0,1)     # streaks a drying brush leaves, along angle ang
def ends(knots,lean,seed,wmin=44,wmax=110):
    r=np.random.default_rng(seed); X=XX+lean*(YY-1150)+5*FLOW2; X=X.astype('f4'); E=np.interp(X,[k[0] for k in knots],[k[1] for k in knots]); w=r.uniform(wmin,wmax,40); e=np.cumsum(w)-300; c=np.searchsorted(e,X.ravel()).reshape(X.shape).clip(1,39); hw=w[c]/2; u=(X-(e[c]-hw))/hw
    E=E+r.normal(size=41)[c]*24-30*np.abs(u)**3+5*N10x; B=cv2.remap(BR,X,YY,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP); return np.clip((E-YY+13*B)*.6,0,1).astype('f4'),(.10+.90*np.clip((E-18-YY)/120,0,1)).astype('f4')
BOT={'tunic':ends([(400,1250),(560,1238),(740,1252)],-.12,1,36,70),'hide1':ends([(-20,1178),(120,1214),(300,1232),(470,1246)],.18,2),'hide2':ends([(600,1246),(780,1236),(900,1218),(1040,1172)],-.22,3)}
for k,o,q in(('trim1','hide1',ends([(360,1254),(500,1254)],.3,4)),('trim2','hide2',ends([(600,1258),(800,1254)],-.5,5))): BOT[k]=(np.maximum(BOT[o][0],q[0]),np.maximum(BOT[o][1],q[1]))
BOT['tog']=BOT['trim2']; THIN={k:v[1] for k,v in BOT.items()}
for k in BOT: VIS[k]=VIS[k]*BOT[k][0]
ALL=np.maximum.reduce(list(VIS.values())); S=Sheet()
def W_(k,T,d=.6,m=None,**a): v=VIS[k]; wash(S,v if m is None else m*v,T,d,thin=THIN.get(k),**a)
def soft(m,s): return cv2.GaussianBlur(m,(0,0),s)
def cast(front,dx,dy,s=1.5): return np.clip((np.roll(soft(front,s),(dy,dx),(0,1))-.5)*2.5+.5,0,1)     # hard shadow thrown by the form in front
def strokes_(L,w0,w1,a,b,j=.12): return raw([ribbon(C,R.uniform(w0,w1),a+R.uniform(-j,j),b+R.uniform(-j,j)) for C in L])
# ------------------------------------------------ WASHES: skin
lit=mask(*LIGHTS); lit=np.clip(cv2.remap(lit,XX+2*N10x,YY+2*N10y,cv2.INTER_LINEAR)*1.6-.3+.18*TOOTH*(lit>.02),0,1)*(lit>.05)
F=[(OCHRE,480,300,110,.42),(ROSE,440,474,92,.95),(ROSE,628,492,74,1.0),(VIOLET,392,360,84,.75),(OCHRE,500,690,100,.55),(VIOLET,440,640,60,.45),(ROSE,352,540,50,.5),(VIOLET,640,300,40,.4),(VIOLET,700,640,90,.80),(TEAL,366,650,70,.4),(ROSE,724,462,40,.55),(OCHRE,660,286,80,.45),(VIOLET,590,430,50,.30),(TEAL,610,745,80,.45),(ROSE,560,640,60,.35),(TEAL,560,250,60,.25)]
def under(k,**a): W_(k,(.91,.905,.81),.8,amp=.6,rim=.2,**a)
for k in('neck','ear_r','ear_l','face'): under(k)
W_('face',SAGE,.57,keep=lit*.9,drops=F,blooms=[(470,290,34),(430,560,46),(560,712,36),(668,640,30),(352,470,26),(660,300,26)],amp=.5,fine=.8,rim=.8,var=.35)
W_('ear_l',SAGE,.66,drops=[(ROSE,284,396,70,.8),(OCHRE,170,350,70,.7),(VIOLET,320,440,60,.7)],keep=mask([(170,336),(222,330),(250,338),(200,342)],[(286,330),(320,342),(300,340)]),blooms=[(210,372,24)],rim=.9)
W_('ear_r',SAGE,.70,drops=[(ROSE,780,340,36,.7),(VIOLET,744,410,50,.9)],rim=.9)
W_('neck',SAGE,.66,drops=[(OCHRE,560,850,80,.6),(VIOLET,440,800,80,.7),(ROSE,500,900,50,.5)],blooms=[(590,850,34)],rim=.6)
# second coat: shadow shapes, hard edged on the side where the form turns
GL=[(.60,.60,.70),(.60,.62,.62),(.54,.61,.55),(.58,.66,.54),(.56,.58,.64),(.66,.55,.52),(.58,.56,.66),MOSS,(.52,.58,.60),(.60,.54,.56)]     # each shadow its own grey: violet, moss, rose
for i,(s,f) in enumerate(SHADE1): c=np.mean([p[:2] for p in s],0); W_('face',GL[i],[.46,.54,.50,.42,.50,.54,.46,.52,.50,.50][i],m=mask(s),fade=f,amp=.8,fine=1.2,rim=.85,var=.4,pool=.5,drops=[([VIOLET,ROSE,TEAL][i%3],*(c+R.normal(size=2)*22),56,.55)])
W_('ear_l',MOSS,.8,m=mask(EAR_IN),fade=(320,420,150,340),drops=[(ROSE,270,372,44,.7),(PLUM,316,412,34,.8)],rim=.9); W_('ear_l',MOSS,.6,m=mask([(140,376),(196,392),(240,410),(280,436),(300,476),(272,456),(196,410)]))
W_('ear_r',MOSS,.8,m=mask([(728,400),(752,362),(786,332),(770,372),(752,420),(738,446)]),drops=[(PLUM,740,416,30,.8)])
nk=mask([(396,690),(470,752),(560,786),(650,780),(676,740),(672,860),(640,866),(620,836),(560,842),(520,820),(470,812),(430,800)]); W_('neck',MOSS,.85,m=nk,amp=1.4,drops=[(VIOLET,540,800,70,.8),(PLUM,650,800,44,.7)]); W_('neck',VIOLET,.8,m=cast(RG['face'],4,22,3),amp=1.2,rim=.5)
# third coat: accents
for s,f in SHADE2: W_('face',(.58,.51,.60),.50,m=mask(s),fade=f,amp=.6,fine=1.,rim=.7,var=.3)
W_('face',PLUM,.65,m=cast(RG['cap']*(YY<420),5,9,2)*(YY<430),amp=1.4,rim=.6,fade=(440,240,560,400)); W_('face',ROSE,.45,m=mask(LID_L,LID_R),amp=.4,drops=[(VIOLET,560,404,30,.6),(VIOLET,640,386,30,.6)])
W_('face',(.80,.50,.48),.62,m=mask(LIP),amp=.5,drops=[(VIOLET,480,600,40,.5),(ROSE,600,630,40,.4)])
W_('face',(.70,.42,.40),.5,m=mask([(462,452),(490,468),(530,472),(572,454),(556,470),(524,480),(486,476)],[(630,440),(664,452),(700,434),(686,452),(656,456)]),amp=.5,rim=.5)
for x,y in((408,560),(530,700),(476,300),(454,650),(556,250),(690,560),(380,470),(640,262)):  # age spots
    for _ in range(5): W_('face',(.62,.50,.38),.34,m=mask(circle(x+R.normal()*13,y+R.normal()*9,R.uniform(1.6,4),8)),amp=.3)
# war paint: brushed on dry
for p,d,an in((STRIPE,1.,-72),(DAB1,1.,16),(DAB2,.95,26),(DAB3,.9,-30),(DAB4,.9,-28),*[(c,1.,86) for c in CHIN]):
    m=mask(p)*(1-.85*bristle(an,1.25)); gouache(S,VIS['face']*np.clip(cv2.remap(mask(p),XX+1.5*N10x,YY+1.5*N10y,cv2.INTER_LINEAR),0,1),(.93,.80,.66),.60); W_('face',(.78,.18,.13),d,m=m,seed=17,amp=.7,rim=.6,pool=.6,var=.4)
# mouth, teeth, tusks
clear=lambda m,c=PAPER: gouache(S,m,c); mm=mask(MOUTH); clear(mm); th=mask(*TEETH,*LOWER)*mm
wash(S,mm*(1-th),(.24,.10,.12),1.,amp=.2,rim=.3,blobs=[(620,592,40,-.25)])
wash(S,th,BONE,.75,amp=.2,rim=.5,drops=[(OCHRE,500,570,60,.6),(OCHRE,690,570,40,.6)]); wash(S,mask(*TEETH)*mm*cast(1-mm,2,9,2),(.62,.54,.62),.8,amp=.3); wash(S,mask(*LOWER)*mm,(.70,.60,.58),.8,amp=.2)
for T_,bl,sh in((TUSK_L,[(OCHRE,500,600,46,1.0),(RUST,490,612,26,.7)],[(496,484),(512,506),(526,544),(536,586),(532,612),(508,618),(518,584),(512,540),(502,506)]),(TUSK_R,[(OCHRE,704,588,38,1.0),(RUST,700,600,20,.6)],[(752,500),(760,520),(752,550),(734,582),(712,604),(700,602),(724,572),(740,538)])):
    m=mask(T_); clear(m); wash(S,m,BONE,.62,amp=.2,rim=.6,drops=bl); wash(S,m*mask(sh),(.62,.58,.70),.75,amp=.7,rim=.6)
m=mask(CAP); clear(m); wash(S,m,GOLD,1.,amp=.2,keep=mask([(735,494),(742,484),(744,500),(738,512)])); wash(S,m*mask([(748,470),(760,496),(760,524),(744,530),(748,506)]),RUST,.8,amp=.4)
# eyes
for E_,(ix,iy,ir) in((EYE_L,IRIS_L),(EYE_R,IRIS_R)):
    e=mask(E_); clear(e,(.975,.950,.895)); d=np.hypot(XX-ix,YY-iy); I=np.clip(ir-d,0,1)*e
    wash(S,e*mask([(x,y-28) for x,y,*_ in E_]),(.62,.60,.70),.50,amp=.3,rim=.4); wash(S,e*np.clip((d-ir)/22,0,1),ROSE,.22,amp=0,rim=0)
    wash(S,I,(.97,.64,.10),1.05,amp=0,rim=0,var=.05,pool=0); wash(S,I*np.clip((d-ir*.70)/3,0,1),(.50,.22,.06),.95,amp=.2,rim=0,var=.2); wash(S,I*np.clip((iy-5-YY)/5,0,1),(.62,.32,.12),.85,amp=.3,rim=0)
# brows: overlapping tufts of grey, each a pale shape with its own shade
TU=[]
for B,n_,out in((BROW_L,34,-1),(BROW_R,30,1)):
    top=curve(B[:6]); bot=curve([B[0][:2]]+[p[:2] for p in B[:5:-1]]+[B[5][:2]])
    for i in list(R.permutation(n_)):
        v=.03+(.94 if out<0 else .82)*(i+R.uniform(0,.8))/n_; u=v if out==1 else 1-v; f_=R.uniform(.0,.45); p_=at(bot,u)*(1-f_)+at(top,u)*f_+[0,3]     # v runs from the nose outward
        w_=R.random()<.3; a_=-np.pi/2+out*(-.25+1.15*min(1,v*1.1)**.8)+R.normal()*(.34 if w_ else .2); TU.append(lock(p_[0],p_[1],a_,R.uniform(34,50)*(1+.5*(v>.7)+.3*w_-.15*(v<.1)),R.uniform(6,9) if w_ else R.uniform(9,15),out*R.uniform(.1,1.1)))
TU.sort(key=lambda t:-abs(t[1][0][0]-600)+R.normal()*14)     # from the tail towards the nose, roughly
W_('face',(.50,.44,.52),.8,m=mask(BROW_L,BROW_R),amp=.4,rim=.6)
for t,c in TU:
    m=raw([t]); gouache(S,m,(.95,.93,.88),.94); wash(S,m,(.72,.69,.72),R.uniform(.1,.55),amp=.2,rim=.7,blobs=[(*c[1],12,.6)])
# ------------------------------------------------ WASHES: hair
W_('back',INDIGO,1.5); W_('back',DARK,.6); W_('cap2',PLUM,1.1); W_('cap2',DARK,.8,amp=1.)
def silver(lo,hi): return [C for C in STR if lo<C[1][0]<hi]
SILV=strokes_(silver(404,452)[::2]+silver(560,586)[::2]+silver(676,690)[::2],7,15,0,.95)
W_('cap',(.62,.54,.54),.70,keep=SILV,drops=[(VIOLET,330,250,80,.7),(OCHRE,480,170,80,.4),(VIOLET,650,170,70,.6)],blooms=[(400,190,34),(610,150,26)],rim=.6)
nos=1-.75*SILV
W_('cap',SEPIA,.62,m=nos*strokes_(STR[::2],12,24,.0,.95),amp=.8,rim=.6); W_('cap',SEPIA,.55,m=nos*strokes_(STR[1::2],9,18,.30,1),amp=.8,rim=.6); W_('cap',PLUM,.55,m=nos*strokes_(STR[::3],7,14,0,.6),amp=.6); W_('cap',INDIGO,.55,m=nos*strokes_(STR[1::3],10,18,.45,1),amp=.8)
W_('cap',PLUM,1.0,m=cast(np.maximum.reduce([RG[n] for n in names if 'CROWN' in n]),2,15,2),amp=1.2)
W_('cap',DARK,.6,m=strokes_(silver(330,372),10,18,-.05,.4),amp=.6)
def braid(k,P):
    W_(k,(.72,.64,.60),.70,amp=.6,rim=.8,drops=[(VIOLET,*P[0][int(t*(len(P[0])-1))],60,.6) for t in(.1,.45,.8)]+[(OCHRE,*P[0][int(t*(len(P[0])-1))],50,.5) for t in(.28,.64)])
    out=[l[0] for l in P[1]]; mode=[]
    for i,(o,s) in enumerate(P[1]):
        later=raw(out[i+1:i+3]) if i+1<len(out) else np.zeros((H,W),'f4'); m=raw([o])*(1-later); s=curve(s); N,_=normals(s); wd=np.sqrt(abs(np.ptp(o[:,0])*np.ptp(o[:,1])))*.30
        md=R.choice(['full','loose','dark'],p=[.52,.28,.20]); mode.append(md); T1=[SEPIA,(.50,.42,.44),(.54,.42,.36)][int(R.integers(3))]
        # the light side of the lobe stays in the first pale wash; where it lies differs from lobe to lobe
        lt=ribbon(s+N*(R.uniform(-.75,-.1)*wd*np.interp(np.linspace(0,1,len(s)),[0,.4,1],[.9,1,.4]))[:,None],wd*R.uniform(.35,.8),R.uniform(-.1,.25),R.uniform(.6,.95))
        lt2=ribbon(s+N*(R.uniform(.2,.8)*wd*np.interp(np.linspace(0,1,len(s)),[0,.4,1],[.9,1,.4]))[:,None],wd*R.uniform(.10,.25),R.uniform(0,.3),R.uniform(.5,.9)); kp=raw([lt,lt2])
        if md=='loose': W_(k,T1,.55,m=m*raw([ribbon(s+N*wd*.35,wd*1.1,0,.9)]),amp=1.6,rim=.9,fade=(*s[-1],*s[0])); 
        else: W_(k,T1,.78 if md=='full' else 1.05,m=m,keep=kp*(1 if md=='full' else .6),amp=.7,rim=.8,var=.4)
        if md!='loose': W_(k,PLUM if i%2 else INDIGO,.62,m=m*raw([ribbon(s+N*(R.uniform(.1,.7)*wd),wd*R.uniform(.35,.7),R.uniform(.0,.3),1.)]),amp=.8,rim=.6)
        if i+1<len(out): W_(k,(.42,.32,.38),.95,m=m*cast(later,int(-np.sign(s[-1][0]-s[0][0])*4),-7,1.5),amp=.8,rim=.4)
    return mode
MODES={}
for k,P in(('PR2',PR2),('PL2',PL2),('PR',PR),('PL',PL),('CROWN',CROWN)):
    MODES[k]=braid(k,P)
    if k in TAILS: W_(k,SEPIA,.9,m=raw([l[0] for l in TAILS[k]]),amp=.4); W_(k,PLUM,.9,m=raw([l[0] for l in TAILS[k][::2]]),amp=.4)
# ------------------------------------------------ WASHES: beads, brass
bn=lambda i,b:'b_%s%d'%(b[0],i)
for i,b in enumerate(BEADS):
    n,c,q=bn(i,b),b[5],b[8]; u=R.uniform(-.75,-.35); hl=mask([q(u-.18,-.40),q(u+.05,-.46),q(u+.10,-.05),q(u+.02,.30),q(u-.12,.22)],[q(u+.24,-.44),q(u+.32,-.45),q(u+.33,-.1),q(u+.27,-.05)])
    chip=[] if c==GOLD else [circle(*q(R.uniform(-.8,.9),R.choice([-.55,.62])),R.uniform(3,6),7,j=.25) for _ in range(3)]; kp=np.clip(hl+(mask(*chip) if chip else 0),0,1)
    under_=(.93,.85,.68); W_(n,under_,.6,amp=.2,rim=0)
    W_(n,c,.95 if c==BONE else .88,amp=.5,keep=kp,rim=.9,var=.45,drops=[(RUST if c in(GOLD,BONE) else VIOLET,*q(.6,.3),b[3]*.6,.6),(OCHRE if c!=BLUE else TEAL,*q(-.1,0),b[3]*.5,.4)])
    W_(n,(.60,.55,.66) if c==BONE else (RUST if c==GOLD else (.46,.50,.70) if c==BLUE else (.52,.36,.44)),.66,m=mask([q(.30,-1),q(1.3,-.9),q(1.3,1),q(-.6,1.2),q(-1.2,.75),q(-.2,.5),q(.3,.1)]),amp=.9,rim=.8)
W_('tent',GOLD,.95,amp=.4,keep=mask([(526,16),(531,20),(512,62),(500,88),(494,86),(510,52)]),drops=[(RUST,560,86,40,.7)]); W_('tent',DARK,1.,m=mask([(528,38,1),(545,96,1),(512,97,1)]),amp=.3); W_('tent',RUST,.7,m=mask([(530,0),(582,96),(546,98),(534,50)]),amp=.6); W_('ring',GOLD,1.,amp=.2); W_('ring',RUST,.8,m=mask([(240,430),(280,440),(276,490),(236,500),(256,470)]))
# ------------------------------------------------ WASHES: fur
def tufts(n,L,w,boxes):
    out=[]
    for x0,y0,x1,y1 in boxes:
        for _ in range(int(n*min(1,(x1-x0)*(y1-y0)/9e4))): x,y=R.uniform(x0,x1),R.uniform(y0,y1); out.append(lock(x,y,flow(x,y)+.16*np.sin(x/37)+R.normal()*.13,L*R.uniform(.6,1.4),w*R.uniform(.6,1.3),R.normal()*.22+(.25 if x>545 else -.25)))
    return out
BX=[(-20,740,430,1040),(650,700,1044,1040),(290,630,410,760),(660,620,800,760)]; T1=tufts(76,160,34,BX); T2=tufts(56,116,14,BX); ftip=[f for f in FR if f[1][0][1]>900]
W_('mantle',(.86,.74,.58),.62,amp=1.,rim=.7,drops=[(VIOLET,120,980,120,.6),(OCHRE,60,820,110,.5),(VIOLET,900,990,130,.6),(OCHRE,960,820,110,.5),(ROSE,360,900,60,.3)],blooms=[(150,900,50),(880,900,46),(330,1000,34)])
W_('mantle',UMBER,.54,m=raw([t[0] for t in T1]),amp=.8,rim=.9,var=.45,drops=[(VIOLET,60,1000,120,.5),(VIOLET,960,1000,120,.5)]); W_('mantle',(.60,.48,.44),.60,m=raw([t[0] for t in T2]),amp=.6,rim=.7); W_('mantle',(.60,.50,.50),.6,m=raw([f[0] for f in ftip[::2]]),amp=.5)
plm=np.maximum.reduce([RG[k] for k in names if k[:2] in('PR','PL','b_')])
W_('mantle',PLUM,.80,m=cast(plm,13,12,3),amp=2.,rim=.5); W_('mantle',PLUM,1.0,m=raw([t[0] for t in tufts(60,120,26,[(330,690,430,960),(640,690,730,960)])]),amp=.8,rim=.6); W_('mantle',INDIGO,.7,m=mask([(372,700),(400,740),(426,800),(420,880),(396,840),(376,770)],[(700,690),(668,740),(652,800),(656,880),(680,830),(700,760)]),amp=2,soft=3)
# ------------------------------------------------ WASHES: hides, trims, tunic
W_('hide1',TAN,.85,drops=[(RUST,400,1080,80,.5),(VIOLET,160,1090,100,.5),(OCHRE,300,1190,90,.5)],blooms=[(180,1150,46),(260,1200,34)],amp=1.2); W_('hide1',UMBER,.65,m=mask([(300,1060),(440,1040),(470,1078),(424,1172),(396,1230),(390,1180),(410,1100),(340,1080)]),amp=1.6,rim=.8)
W_('hide2',(.70,.50,.36),.95,drops=[(BRICK,680,1060,80,.5),(VIOLET,880,1100,110,.6),(OCHRE,820,1190,80,.5)],blooms=[(880,1140,50),(980,1090,36)],amp=1.2); W_('hide2',(.60,.40,.32),.7,m=mask([(612,1010),(760,1006),(746,1060),(700,1090),(690,1150),(660,1120),(620,1070)]),amp=2.,rim=.8)
for p,k,c in((PATCHES[0],'hide1',(.62,.60,.62)),(PATCHES[1],'hide2',(.86,.62,.44))): W_(k,c,.75,m=mask(p),amp=.5,rim=.9)
W_('tunic',(.66,.17,.16),1.05,drops=[(PLUM,540,1120,70,.8),(RUST,590,1210,60,.5)],blooms=[(570,1206,34),(500,1236,24)],amp=.8,rim=.8,var=.4)
W_('tunic',PLUM,.9,m=mask([(390,870),(700,870),(690,1060),(590,1110),(500,1110),(396,1040)]),amp=1.); W_('tunic',(.60,.20,.24),.7,m=mask([(536,1110),(552,1110),(544,1200),(520,1290),(508,1290),(530,1190)],[(566,1120),(600,1170),(650,1270),(620,1280),(584,1190)]),amp=1.4,rim=.8)
W_('tunic',PLUM,.8,m=cast(np.maximum(RG['disc'],RG['trim2']),6,16,2),amp=1.2)
for k in('trim1','trim2'): W_(k,(.93,.84,.66),.95,amp=.5,rim=.8,drops=[(UMBER,470,1100,50,.6),(UMBER,620,1100,50,.6)])
# tents woven into the trims, all the way down
TENTS=[]
for (e0,e1,k) in(([(502,1104),(464,1184),(410,1300)],[(468,1086),(428,1172),(370,1300)],'trim1'),([(588,1090),(652,1178),(742,1300)],[(622,1074),(688,1164),(784,1300)],'trim2')):
    a,b=curve(e0),curve(e1); n_=8
    for i in range(n_): u0,u1=(i+.12)/n_,(i+.92)/n_; A_,B_,C_=at(a,u0),at(a,u1),at(b,(u0+u1)/2)*.86+at(a,(u0+u1)/2)*.14; TENTS.append((k,A_,B_,C_,i))
    for k_,A_,B_,C_,i in TENTS[-n_:]: W_(k,[BRICK,BLUE,(.60,.34,.22)][i%3],.9,m=mask([(*A_,1),(*C_,1),(*B_,1)]),amp=.4,rim=.8,dry=.18)
W_('tog',BONE,.7,amp=.2,drops=[(OCHRE,612,1160,60,.5)]); W_('tog',(.60,.56,.66),.7,m=raw([t+[2,8] for t in TOG]),amp=.3)
W_('hide1',PLUM,.7,m=cast(np.maximum(RG['mantle'],plm),6,20,2),amp=1.5,rim=.5); W_('hide2',PLUM,.7,m=cast(np.maximum(RG['mantle'],plm),6,20,2),amp=1.5,rim=.5)
W_('cord',TAN,1.); W_('cord',PLUM,.7,m=cast(RG['neck'],0,6,1)*0+mask([(412,898),(540,924),(664,896),(664,912),(540,940),(412,914)]),amp=.6)
W_('fangs',BONE,.70,amp=.4,rim=.8,drops=[(OCHRE,450,930,50,.8),(OCHRE,630,930,50,.8)]); W_('fangs',(.62,.56,.66),.8,m=raw([f+[8,1] for f in FANGS]),amp=.5)
W_('disc',GOLD,.82,amp=.6,drops=[(RUST,590,1070,60,.7),(OCHRE,520,1000,50,.4),(TEAL,500,1078,26,.6)],blooms=[(572,1000,24)],rim=.9,var=.45); W_('disc',RUST,.7,m=np.clip(mask(circle(549,1025,84))-mask(circle(542,1017,70)),0,1),amp=.8)
W_('disc',RUST,.8,m=np.clip(mask([(549,982,1),(600,1062,1),(500,1062,1)])-mask([(549,1010,1),(574,1052,1),(525,1052,1)]),0,1),amp=.5)
# ------------------------------------------------ PEN
P=Pen(); Q=Pen(5); L=P.line     # P: sepia, Q: body white for the silver hairs
def cut(k): c=cv2.resize(RG[k],(W*SS,H*SS))>.5; P.M[c]=0; Q.M[c]=0
def rub(o,raw=False): P.erase(o,raw=raw); Q.erase(o,raw=raw)
def around(p,w=3,pr=(.8,1,.5,1,.7,.9),**a): C=curve(p,True); C=np.roll(C,-int(R.integers(len(C))),0); L(np.vstack([C,C[:6]]),w,pr,raw=True,wob=.7,**a)
def hatch(a,b,n,p=1.,w=1.9,j=2.):
    a,b=curve(a),curve(b)
    for u in np.linspace(0,1,n): u=u+R.normal()*.2/n; f=R.uniform(.55,1.15); s=at(a,u)+R.normal(size=2)*.8; e=s+(at(b,min(1,u+.03))-s)*f+R.normal(size=2)*j; L([s,(s+e)/2+R.normal(size=2)*1.2,e],w*p,(.9,.7,.1),wob=.2)
def shade(p,ang,gap,w=1.9,bow=0.):
    """parallel pen strokes across a shape, each lifted near its edge"""
    m=mask([q_[:2] for q_ in p]); a=np.deg2rad(ang); d=np.array([np.cos(a),-np.sin(a)]); n=np.array([-d[1],d[0]]); c=np.mean([q_[:2] for q_ in p],0); s=-260.
    while s<260:
        s+=gap*R.uniform(.75,1.25); t=np.arange(-260,260,2.); X=c+n*s+d*t[:,None]+n*(bow*t**2/60)[:,None]; i=np.clip(X.astype(int),0,[W-1,H-1]); on=m[i[:,1],i[:,0]]>.5; e=np.flatnonzero(np.diff(np.r_[0,on.astype(int),0]))
        for a0,b0 in zip(e[::2],e[1::2]):
            a0,b0=int(a0+R.integers(-1,3)),int(b0+R.integers(-2,3))
            if b0-a0>4: L(X[max(0,a0):b0],w,[(.3,1,.8,.1),(.1,.8,1,.3)][int(R.random()<.3)],raw=True,wob=.4,lift=.15)
def hairline(c,w=1.5,dy=0,**a): (Q.line if a.pop('silver',0) else L)(c,w,a.pop('pr',(.9,.7,.05)),raw=True,wob=.5)
def escape(p,ang,Ln,cu,w=1.6,sil=0): h=ang+np.linspace(0,1,30)**1.3*cu; c=np.c_[p[0]+np.cumsum(np.cos(h))*Ln/30,p[1]+np.cumsum(np.sin(h))*Ln/30]; hairline(c,w,silver=sil)
def plaitlines(k,Pq,w=3.4):
    cut(k); n=len(Pq[1]); C0=Pq[0]
    for i,(o,s) in enumerate(Pq[1]):
        rub(o,raw=True); md=MODES[k][i]; s=curve(s); N,_=normals(s); wd=np.sqrt(abs(np.ptp(o[:,0])*np.ptp(o[:,1])))*.30; j=int(len(o)*R.uniform(0,.1)); O_=np.roll(o,-j,0)
        if md=='loose': a,b=int(len(o)*.02),int(len(o)*R.uniform(.50,.62)); L(O_[a:b],w*.85,(.1,.9,.6,.9,.1),raw=True,lift=.6)
        else: L(np.vstack([O_,O_[:4]]),w,(.4,.9,1,.6,.8,.5,.3),raw=True,lift=.3)
        env=np.interp(np.linspace(0,1,len(s)),[0,.4,1],[.9,1,.30])
        for _ in range({'full':int(R.integers(5,9)),'dark':11,'loose':int(R.integers(1,4))}[md]):
            u=R.uniform(-.85,.85); a,b=sorted(R.uniform(0,1,2)); a=a*.5 if R.random()<.5 else 0; b=.45+.55*b; c=(s+N*(u*wd*env+R.normal()*1.5*np.sin(np.linspace(0,3,len(s))))[:,None])[int(a*len(s)):int(b*len(s))]
            if len(c)>8: L(c,R.uniform(1.1,2.7),[(.1,.8,.2),(.9,.5,.05),(.05,.5,.9)][int(R.integers(3))],raw=True,wob=.5)
        for _ in range(int(R.integers(0,4))):
            u=R.uniform(-.8,.8); a=R.uniform(0,.3); c=(s+N*(u*wd*env)[:,None])[int(a*len(s)):int((a+R.uniform(.35,.65))*len(s))]
            if len(c)>8: Q.line(c,R.uniform(1.2,2.3),(.2,.9,.1),raw=True,wob=.5)
        for _ in range(int(R.integers(0,4))): p_=o[int(len(o)*R.uniform(.12,.42))]; d=p_-s[len(s)//2]; t_=s[-1]-s[0]; escape(p_,np.arctan2(d[1]*.5+t_[1]*.7,d[0]*.8+t_[0]*.4)+R.normal()*.3,R.uniform(18,58),R.normal()*1.7,R.uniform(1.2,2.),R.random()<.35)
    for t,c in TAILS.get(k,[]): L(c,2.4,(1,.7,.1),raw=True); L(t[:14],2.2,(.9,.6,.1),raw=True); Q.line(c+[3,0],1.6,(.1,.8,.1),raw=True) if R.random()<.5 else 0
    for i,b in enumerate(BEADS):
        if b[0]!=k: continue
        o,q,c,pt=b[7],b[8],b[5],b[6]; rub(o); around(o,3.6); row=lambda v,w_=1.9,pr=(.8,.9,.3,.8,.7): L([q(u,v) for u in(-1.02,-.5,0,.5,1.02)],w_,pr,lift=.6)
        if pt=='ring': row(-.28,2.4); row(-.18,1.4,(.1,.7,.2,.5,.1)); row(.24,2.4); row(.36,1.4,(.1,.5,.2,.7,.4))
        if pt=='zig': row(-.42); row(.52); z=[q(u,.36 if j%2 else -.28) for j,u in enumerate(np.linspace(-.95,.95,11))]; [L([z[j],z[j+1]],2.1,(.9,.6),wob=.1) for j in range(10)]
        if pt=='dot': row(-.48,1.6); row(.56,1.6); [around(circle(*q(u,.04),b[4]*.13,8),2.,(1,.6)) for u in(-.72,-.30,.14,.56)]; [fill(P.M,circle(*q(u,.04),1.5,6)) for u in(-.72,-.30,.14,.56)]
        for _ in range(4): u,v=R.uniform(.2,.95),R.uniform(-.4,.3); L([q(u,v),q(u+.03,v+.25)],1.5,(.7,.1),wob=.1)      # wear and shade
        for u in np.linspace(.55,1.0,5): L([q(u,.72),q(u+.03,.35)],1.5,(.8,.1),wob=.1)
cut('neck'); [L(*l,lift=.3) for l in LN['neck']]; shade([(404,728),(468,744),(520,752),(560,780),(620,788),(668,770),(668,830),(600,822),(520,806),(410,790)],62,7,2.1,.05); shade([(406,780),(440,790),(436,900),(410,900)],62,8,1.8); shade([(634,800),(664,790),(660,900),(636,896)],62,8,1.8)
# tunic, hides
cut('tunic'); [L(p,2.6,(.9,.7,.05),lift=.4) for p in([(536,1112),(534,1180),(514,1262)],[(566,1116),(600,1170),(640,1250)],[(520,1120),(500,1190),(476,1250)])]; hatch([(512,1106),(550,1110),(590,1106)],[(504,1140),(548,1150),(604,1142)],22,.9)
cut('hide1'); cut('hide2')
for p in([(120,1096),(150,1156),(156,1216)],[(230,1090),(214,1130),(222,1180)],[(60,1090),(70,1120),(60,1150)],[(1000,1090),(950,1116),(920,1150)],[(824,1090),(840,1140),(824,1190)],[(720,1110),(760,1150),(780,1196)],[(960,1080),(940,1106),(946,1130)]): L(p,2.4,(.1,.8,.05),lift=.4)
def stitches(c,n,l=9,w=2.4,x=0):
    c=curve(c); N,T=normals(c)
    for i in range(n):
        j=int((i+.5)/n*(len(c)-1)); p,nn,tt=c[j]+R.normal(size=2)*.8,N[j],T[j]
        if x: L([p-nn*l*.6-tt*l*.5,p+nn*l*.6+tt*l*.5],w,(.9,.6),wob=.1); L([p+nn*l*.6-tt*l*.5,p-nn*l*.6+tt*l*.5],w,(.6,.9),wob=.1)
        else: L([p-tt*l*.55,p+tt*l*.55],w,(.7,1,.5),wob=.2)
for p in PATCHES: around(p,2.8,lift=.5); stitches([q_[:2] for q_ in p]+[p[0][:2]],17,8,2.2,x=1)
hatch([(330,1112),(322,1156)],[(352,1118),(346,1160)],9,.8); hatch([(928,1160),(944,1110)],[(908,1150),(922,1104)],9,.8)
for k,e0,e1,s_ in(('trim1',[(506,1096),(464,1186),(420,1276)],[(466,1080),(424,1172),(382,1262)],[(458,1080),(414,1174),(376,1256)]),('trim2',[(584,1092),(652,1182),(722,1276)],[(622,1072),(690,1166),(764,1268)],[(630,1068),(699,1162),(768,1254)])): cut(k); L(e0,4.,(.8,1,.7,.9,.05),twice=1); L(e1,3.,(.9,.6,1,.6,.05),lift=.5); stitches(s_,13,8,2.2)
for k,A_,B_,C_,i in TENTS:
    if A_[1]>1236: continue
    pr=.9 if A_[1]<1200 else .5; [L([a,b],2.1*pr,(.8,.7),wob=.3) for a,b in((A_,C_),(B_,C_))]; M0=(A_+B_)/2; L([C_+(C_-M0)*.16+(B_-A_)*.12,C_-(C_-M0)*.05],1.8*pr,(.6,.8),wob=.1); L([C_+(C_-M0)*.16-(B_-A_)*.12,C_-(C_-M0)*.05],1.8*pr,(.6,.8),wob=.1); L([M0,M0+(C_-M0)*.5],2.6*pr,(1,.3),wob=.1)
for t in TOG: rub(t,raw=True); L(np.vstack([t,t[:3]]),2.6,(.7,1,.6,1),raw=True); c=t[[6,20]].mean(0); L([c+[-7,-8],c+[6,9]],2.4,(.8,.8)); L([c+[-1,-11],c+[11,5]],2.4,(.8,.8))
# fur
cut('mantle')
for f,c in FR:
    if c[0][1]<900 and 300<c[0][0]<760: continue
    if c[0][1]<800: L(c[4:],R.uniform(1.4,2.8),(.1,.9,.1),raw=True); continue
    L(f[5:14],2.8,(.1,.8,.9),raw=True); L(f[14:23],2.,(.8,.6,.1),raw=True)
for f,c in INNER: L(f[4:14],2.4,(.1,.8,.9),raw=True); L(f[14:24],2.,(.9,.6,.1),raw=True)
for f,c in T1:
    if R.random()<.42: L(f[3:14],R.uniform(1.6,3.2),(.05,.8,.7),raw=True); L(f[14:22],1.8,(.8,.5,.05),raw=True)
for f,c in T1:
    N,_=normals(c)
    for u in R.uniform(-.38,.38,2): a0=int(R.integers(1,5)); L((c+N*(u*34*np.interp(np.linspace(0,1,14),[0,.4,1],[.6,1,0]))[:,None])[a0:a0+int(R.integers(5,9))],R.uniform(1.,1.9),(.05,.9,.1),raw=True,wob=.4)
for f,c in T2[::3]: L(c[2:],R.uniform(1.4,2.6),(.1,.85,.1),raw=True)
shade([(380,720),(404,740),(430,850),(424,900),(396,860),(376,790)],70,8,2.2,.05); shade([(696,700),(666,750),(650,860),(656,900),(684,850),(702,770)],110,8,2.2,.05)
cut('cord'); around(CORD,3.); [L([(x,892+.10*(135-abs(x-540))),(x+7,918+.10*(135-abs(x-540)))],1.9,(.7,.5),wob=.1) for x in range(422,660,11)]
for f in FANGS: rub(f,raw=True); L(np.vstack([f,f[:3]]),3.2,(.6,.8,.7,1,1,.7),raw=True); c=(f[:14]+f[:13:-1])/2; L([c[1]+[-9,5],c[2]+[0,7],c[1]+[10,4]],2.2,(.8,.6,.8)); L(c[4:9]+[3,0],1.6,(.1,.7,.1),raw=True)
rub(DISC); around(DISC,4.6); around(circle(548,1024,70,j=.006),2.4,(.3,.9,.4,1,.2),lift=.9)
for a in np.linspace(0,2*np.pi,30,endpoint=False): around(circle(548.5+75.5*np.cos(a),1024.5+75.5*np.sin(a),1.6,6),1.5,(.9,.5))
for p in([(551,974),(498,1064)],[(546,974),(602,1064)],[(488,1063),(612,1061)],[(549,1008),(530,1062)],[(549,1008),(568,1062)]): L(p,3.6,(.7,1,.7),wob=.9)
hatch([(604,1068),(620,1030),(612,990)],[(590,1056),(604,1026),(598,998)],16,.9); hatch([(500,1078),(548,1096),(590,1080)],[(508,1070),(548,1086),(582,1072)],16,.8); [L([(x,y),(x+a,y+b)],1.7,(.8,.1)) for x,y,a,b in((510,1000,14,-5),(580,990,9,8),(500,1040,8,4),(586,1040,10,-6),(520,980,8,-2))]
plaitlines('PR2',PR2,2.8); plaitlines('PL2',PL2,2.8); cut('cap2'); [L(p,2.4,(.9,.7,.1)) for p in([(728,300),(744,350),(748,400)],[(720,330),(732,372),(748,420)],[(736,300),(754,336),(757,366)])]
plaitlines('PR',PR); plaitlines('PL',PL)
cut('ear_r'); [L(*l) for l in LN['ear_r']]; hatch([(738,440),(730,404),(740,366)],[(754,424),(748,398),(756,366)],13,.9)
# face
cut('face'); [L(*l,twice=1) for l in LN['head']]; [shade(*h) for h in HATCH]; [L(*l,lift=.25) for l in LN['skin']]
L([(526,706),(531,710),(536,705)],2.2,(.4,1,.3)); L([(530,702),(522,692),(520,680)],1.5,(.8,.1)); L([(533,702),(537,690)],1.4,(.8,.1))
[L([(x,y),(x+dx,y+9),(x+dx*2.2,y+R.uniform(15,24))],1.5,(.8,.6,.05)) for x,y,dx in((560,780,-2),(580,785,1),(606,788,-1),(626,786,2),(646,781,3),(540,772,-3))]     # a few chin hairs
rub(MOUTH); rub(EYE_L); rub(EYE_R)
for t in TEETH+LOWER: around(t,2.2,(.6,.9,.4,.8))
rub(TUSK_L); [L(*l,wob=.3) for l in LN['mouth']]; rub([(494,474,1),(508,500),(524,540),(533,580),(532,600),(480,592),(475,546),(482,506)]); [L(*l,wob=.4) for l in LN['tusk_l']]; hatch([(530,570),(520,530),(506,500)],[(520,574),(512,538),(501,508)],11,.7)
rub(LID_L); rub(LID_R); [L(*l,wob=.3) for l in LN['eyes']]; [L(*l) for l in LN['skin'][9:12]]
for (ix,iy,ir),E_ in((IRIS_L,EYE_L),(IRIS_R,EYE_R)):
    h=blank(); fill(h,E_); K=blank(); fill(K,circle(ix,iy,ir*.44)); c=curve(circle(ix,iy,ir),True); stroke(K,c,2.4,255)
    for a in np.linspace(0,6.28,26): r0,r1=ir*.96,ir*R.uniform(.62,.82); stroke(K,even(np.array([[ix+r0*np.cos(a),iy+r0*np.sin(a)],[ix+r1*np.cos(a+.05),iy+r1*np.sin(a+.05)]]),1.),1.1,200)
    P.M=np.maximum(P.M,np.where(h>127,K,0).astype(np.uint8))
for t,c in TU:
    rub(t,raw=True); L(t[:14],R.uniform(2.,3.4),(.8,.9,.2),raw=True,wob=.3); L(t[14:],R.uniform(1.4,2.4),(.1,.7,.8),raw=True,wob=.3); L(c[1:R.integers(6,12)]+R.normal(size=2),1.5,(.9,.6,.05),raw=True,wob=.2)
cut('cap')
for C in STR: 
    a=R.choice([0,0,.3,.55]); b=a+R.uniform(.3,.7); C=C[int(a*60):int(min(1,b)*60)]
    if len(C)>8: (Q.line if R.random()<.18 else L)(C,R.uniform(1.4,3.),[(.1,.9,.2),(.9,.6,.05),(.05,.7,.9)][int(R.integers(3))],wob=.8,raw=False)
for C in STR[::3]: L(C[:18],R.uniform(1.4,2.4),(.05,.7,.9),raw=True)
for p,a,l,c in(((350,384),2.0,56,-.9),((360,352),1.9,44,-1.3),((398,304),1.7,34,1.4),((470,244),1.3,26,1.2),((560,206),1.4,20,-1.1),((704,262),1.6,40,-.8)): escape(p,a,l,c,2.)
plaitlines('CROWN',CROWN,3.6)
cut('ear_l'); [L(*l) for l in LN['ear_l']]; hatch([(310,470),(278,446),(236,420),(200,402)],[(316,452),(288,430),(246,408),(210,392)],24,.9); hatch([(322,430),(308,410),(290,384)],[(300,424),(284,402),(262,378)],14,.9); hatch([(268,352),(230,346),(190,346)],[(262,366),(222,358),(182,354)],14,.7,1.7); [L([(150+22*i,338-3*i),(156+22*i,330-3*i)],1.4,(.8,.1)) for i in range(4)]
cut('tent'); around([p[:2] if i not in(0,2,4) else p for i,p in enumerate(TENT)] ,1,(0,)); C=curve(TENT+[TENT[0]]); L(C,4.,(.8,1,.6,1,.7,.9),raw=True); L([(528,36),(511,97)],2.8); L([(528,36),(546,96)],2.8); L([(529,14),(518,-6)],3.4); L([(527,14),(539,-6)],3.4); stitches([(520,30),(494,88)],6,6,1.8); stitches([(537,30),(563,88)],6,6,1.8); hatch([(552,50),(576,92)],[(542,52),(560,94)],10,.9); L([(484,86),(528,91),(572,86)],1.8,(.7,.3,.8))
cut('ring'); around(RING,3.); around(circle(236,458,27,sq=1.12),2.4)
cut('tuskr'); [L(*l,wob=.4) for l in LN['tusk_r']]; hatch([(752,540),(738,572),(718,598)],[(744,536),(730,564),(710,590)],10,.7)
for (x,y,a,l,c) in((728,180,-.4,44,2.2),(222,280,2.6,40,-2.),(430,60,-2.0,40,2.4),(640,62,-.7,46,1.8),(262,150,-2.6,42,2.),(330,108,-2.2,30,1.4),(700,140,-.6,30,1.6),(566,42,-1.2,24,1.6),(230,236,3.0,28,-1.6),(756,300,-.2,24,1.6)): escape((x,y),a,l,c,1.9)
P.ink(S); Q.white(S)
for ix,iy,ir in(IRIS_L,IRIS_R): gouache(S,np.clip(ir*.27-np.hypot(XX-ix+ir*.36,YY-iy+ir*.34)+.5,0,1),(1,.99,.96)); gouache(S,np.clip(ir*.11-np.hypot(XX-ix-ir*.40,YY-iy-ir*.44)+.5,0,1),(1,.93,.75),.9)
# ------------------------------------------------ opaque paper body (its foot thins out), ground
save=lambda a,p: Image.fromarray((np.clip(a,0,1)*255+.5).astype('u1')).save(p)
solid=np.maximum(ALL,np.maximum(small(P.M),small(Q.M))); d=cv2.distanceTransform((solid<.4).astype(np.uint8),cv2.DIST_L2,5); low=np.clip((YY-1090)/60,0,1)
A=np.clip(1.9+.9*FLOW2+4*low-d,0,1); A=np.where(d==0,1,A); A=A*np.where(np.maximum.reduce([RG[k] for k in names if k[:2] in('PR','PL','b_')])>.05,1,1-np.clip((YY-1196+20*FLOW2)/72,0,1)**1.5); save(np.dstack([S.rgb,A]),'final.png')
B=Sheet(); BG=[(70,360),(120,190),(250,70),(430,22),(650,30),(850,80),(960,230),(985,470),(1000,700),(980,930),(900,1090),(740,1180),(520,1240),(290,1210),(110,1120),(30,930),(24,640)]
wash(B,mask(BG),(.90,.80,.64),.36,amp=9,fine=2.5,rim=.6,drops=[((.66,.70,.82),840,260,230,.55),((.66,.70,.82),150,420,170,.45),(ROSE,880,560,130,.18),(OCHRE,200,170,150,.25)],blooms=[(870,170,90),(120,280,70),(930,560,64),(180,120,50)],pool=.5)
wash(B,mask([(760,130),(880,170),(940,300),(950,470),(890,600),(850,520),(840,400),(800,300),(740,200)],[(180,240),(110,380),(100,520),(130,620),(180,560),(210,420),(230,300)]),(.62,.66,.80),.42,amp=7,fine=2,rim=.6,blooms=[(900,330,50)])
for _ in range(70):
    a=R.uniform(0,6.28); x,y=512+R.normal(470,40)*np.cos(a),600+R.normal(560,50)*np.sin(a); r=R.exponential(1.6)+.8; wash(B,mask(circle(x,y,r,9,j=.12,sq=R.uniform(.8,1.2))),[SEPIA,RUST,OCHRE,(.62,.66,.80)][int(R.integers(4))],.6,amp=.2)
save(B.rgb,'back.png')
