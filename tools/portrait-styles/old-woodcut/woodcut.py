"""OLD WOODCUT: Magra as a relief print, black key block over two flat spot colours (moss, brick) on cream paper, a little off register.
Run:  OMP_NUM_THREADS=1 python3 woodcut.py        (about 15 s, one core; no Blender, no 3D render used)
Out:  final.png (1024x1280, bust on clear ground with a narrow rim of uncut paper), back.png (paper with the burst of carved rays)
How it works: every form is laid down black and then carved: knife() one tapering cut or line, comb() a row of them running round the form, shape() an outline that is
heavier away from the light, clearing() the pale line that frees black from black. press()/lay()/printed() are the ink, paper and wood grain.
A second commander needs: new face()/features() (outline, shadow masses, brows, eyes, nose, mouth, paint), new curves for hair, plaits, clothes and jewels, and a new STEPS order.
mantle(), braid(), bead(), brush(), the background burst and the printing part can be taken over with new numbers. pen.py holds curves, strokes and the plait maker."""
from pen import *; from pen import _q; from PIL import Image; import sys
R=np.random.default_rng(5); K=blank(); GREEN=blank(); RED=blank(); BODY=blank()   # key block, moss block, brick block, silhouette
def dense(p,closed=False): return np.asarray(p,float) if isinstance(p,np.ndarray) else curve(p,closed)
def ink(p,M=None): M=K if M is None else M; cv2.fillPoly(M,[_q(dense(p,True))],255,shift=SH)
def cut(p,M=None): M=K if M is None else M; cv2.fillPoly(M,[_q(dense(p,True))],0,shift=SH)
def prof(n,kind,w):
    t=np.linspace(0,1,n)
    if kind=='taper': return w*(1-t)**.75+.2
    if kind=='swell': return w*np.sin(np.pi*np.clip(t,0.01,.99))**.8+.2
    if kind=='late': return w*np.sin(np.pi*np.clip(t,0.01,.99)**1.6)**.9+.2
    if kind=='early': return w*np.sin(np.pi*np.clip(t,0.01,.99)**.55)**.9+.2
    return np.full(n,float(w))
def knife(p,w,kind='swell',white=False,M=None):
    """one cut of the knife (white) or one line left standing (black)"""
    C=even(dense(p),2.); stroke(K if M is None else M,C,prof(len(C),kind,w) if isinstance(kind,str) else w*np.interp(np.linspace(0,1,len(C)),np.linspace(0,1,len(kind)),kind),cut=white)
def comb(A,B,n,w,bend=0,jit=.18,white=False,kind='taper',back=6,u=(0,1),grow=None,slant=0):
    """a row of tapering cuts from curve A to curve B; bend bows them round the form; grow: width along the row"""
    A,B=dense(A),dense(B)
    for i in range(n):
        s=u[0]+(u[1]-u[0])*(i+.5+R.normal()*.08)/n; a=at(A,s); b=at(B,np.clip(s+slant,0,1)); b=a+(b-a)*(1+R.uniform(-jit,jit*.6)); d=b-a; L=np.hypot(*d)+1e-6; d/=L; nn=np.array([-d[1],d[0]])
        k=1 if grow is None else np.interp(s,np.linspace(0,1,len(grow)),grow); knife([a-d*back,a+(b-a)*.35+nn*bend*L*.8,a+(b-a)*.7+nn*bend*L*.8,b],w*k*R.uniform(.88,1.12),kind,white)
def shape(p,line=7,weight=(3,4),inside=0,colour=None):
    """black form with its middle cleared: outline thin to the light (top left), heavy away from it"""
    m=blank(); cv2.fillPoly(m,[_q(dense(p,True))],255,shift=SH); K[m>0]=255; BODY[m>0]=255
    r=int(line*SS); e=cv2.erode(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(r|1,r|1))); s=cv2.warpAffine(e,np.float32([[1,0,-weight[0]*SS],[0,1,-weight[1]*SS]]),(W*SS,H*SS),borderMode=cv2.BORDER_REPLICATE); K[(e&s)>0]=0
    for C in(GREEN,RED): C[m>0]=0
    if colour is not None: colour[cv2.erode(m,np.ones((5,5),np.uint8))>0]=255
def inside(p,f):
    """do f(), but let the knife work only inside shape p"""
    m=blank(); cv2.fillPoly(m,[_q(dense(p,True))],255,shift=SH); old=K.copy(); f(); K[m==0]=old[m==0]
def rim(p,w):
    """leave a black edge standing round a carved form"""
    m=blank(); cv2.fillPoly(m,[_q(dense(p,True))],255,shift=SH); k=int(w*SS)|1; K[(m>0)&(cv2.erode(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k)))==0)]=255
def solid(p):
    m=blank(); cv2.fillPoly(m,[_q(dense(p,True))],255,shift=SH); K[m>0]=255; BODY[m>0]=255; GREEN[m>0]=0; RED[m>0]=0
def leaf(x,y,a,L,w,b=.2):
    t=np.linspace(0,1,16); h=a+b*t; X=x+np.r_[0,np.cumsum(np.cos(h))[:-1]]*L/16; Y=y+np.r_[0,np.cumsum(np.sin(h))[:-1]]*L/16; C=np.c_[X,Y]; N,_=normals(C); d=w*np.interp(t,[0,.3,.65,1],[.8,1,.62,0])/2; return np.vstack([C+N*d[:,None],(C-N*d[:,None])[::-1]]),C
def clearing(shapes,w):
    """cut a pale line round a group of forms, so that black stands free of black"""
    m=blank(); [cv2.fillPoly(m,[_q(dense(p,True))],255,shift=SH) for p in shapes]; k=int(2*w*SS)|1; K[cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k)))>0]=0
# ================================================= FUR: shingled tufts, lower ones first
def flow(x,y): d=np.array([x-545.,y-560]); d/=np.hypot(*d)+1e-6; v=d*np.array([.8,.3])+np.array([0,.8]); return np.arctan2(v[1],v[0])
def tuft(x,y,a,L,w,b,light):
    for da,dl in((.16,.78),(-.15,.86),(0,1)): solid(leaf(x,y,a+da,L*dl,w*.8,b)[0])   # three points to a tuft
    for da,dl,k in((.16,.70,.62),(-.15,.78,.72),(0,.92,1.)):
        o,C=leaf(x,y,a+da,L*dl,w,b); N,_=normals(C); up=1 if N[6,1]<0 else -1; lit=light*k
        if lit<.16: continue
        knife(C[2:15]+N[2:15]*up*w*.05,w*.21*min(lit,1.15),'early',True)
        if lit>.62: knife(C[4:12]+N[4:12]*up*w*.27,w*.13*lit,'early',True)
# ================================================= drawing, back to front
def mantle():
    ML=[(-20,800,1),(60,752),(150,728),(250,690),(350,620),(420,700),(452,800),(452,900),(440,1000),(380,1060),(200,1090),(-20,1080,1)]; MR=[(616,800),(660,700),(760,610),(820,670),(920,722),(1044,800,1),(1044,1070,1),(860,1080),(720,1050),(650,1000),(622,900)]
    solid(ML); solid(MR)
    tx=[-40,60,150,250,350,420,455,456,612,613,660,760,820,920,1064]; ty=[800,750,725,688,615,700,800,3000,3000,800,700,606,668,720,808]
    for x in np.arange(-30,1060,24):                                    # spiky silhouette along the shoulders
        y=np.interp(x,tx,ty)
        if y<1300 and not 300<x<800: a=(np.pi*.99 if x<545 else .01)+(-.35 if x<545 else .35); o,_=leaf(x,y+16,a+R.normal()*.12,R.uniform(60,84),24,.5 if x>545 else -.5); solid(o)
    for j,Y0 in enumerate(np.arange(1050,590,-52)):
        for X in np.arange(-30,1060,50)+(25 if j%2 else 0):
            x,y=X+R.normal()*7,Y0+R.normal()*8
            if y<np.interp(x,tx,ty)-2: continue
            near=min([abs(x-c) for c in np.interp(y,[600,1100],[[255,285],[800,775]][0]) .reshape(-1)] if 0 else [abs(x-np.interp(y,[600,1100],q)) for q in((262,300),(822,800),(135,112),(905,935))])
            light=np.interp(x,[0,330,440,620,760,1040],[1.15,1.0,.35,.22,.78,.90])*np.interp(y,[640,1060],[1.12,.74])*np.interp(near,[20,60],[.5,1])
            tuft(x,y,flow(x,y)+R.normal()*.08,R.uniform(118,150),R.uniform(40,48),(-.28 if x<545 else .28)+R.normal()*.1,light)
def lobes(C,w,n,ph=0,s0=1): return plait(even(curve(C),1.),w,n,ph=ph,s0=s0)
def braid(C,w,n,light=1.,m=5,s0=1,ph=0):
    LB=lobes(C,w,n,ph,s0)
    for j,(o,s) in enumerate(LB):
        clearing([o],2.7); solid(o); s=even(curve(s),2.); N,_=normals(s); wd=np.sqrt(abs(np.ptp(o[:,0])*np.ptp(o[:,1])))*.29; L=len(s)
        def carve():
            for i in range(m):
                v=(i+.5)/m*2-1; P=s+N*(v*wd*np.interp(np.linspace(0,1,L),[0,.35,1],[.85,1,.35]))[:,None]
                lit=light*np.clip(.86-.55*(N[L//2]*v)@np.array([.75,.66]),.2,1.15); a=int(L*(.13+.08*abs(v)+R.uniform(0,.05))); b=int(L*np.clip(.50+.32*lit*R.uniform(.9,1.08)-.12*abs(v),.36,.86))
                if b-a>6: knife(P[a:b],wd*2/m*.60*lit,'swell',True)
        inside(o,carve); rim(o,4.4)
def bead(C,t,hw,h,kind):
    C=even(curve(C),1.); i=int(t*(len(C)-1)); N,T=normals(C); p,n,tt=C[i],N[i],T[i]
    if n[0]+.2*n[1]<0: n=-n
    if tt[1]<0: tt=-tt
    q=lambda u,v:tuple(p+n*u*hw+tt*v*h)
    o=[q(-1,-.62),q(-.5,-.86),q(0,-.93),q(.5,-.86),q(1,-.62),q(1.12,0),q(1,.62),q(.5,.93),q(0,1.02),q(-.5,.93),q(-1,.62),q(-1.12,0)]
    shape(o,6,(3,3),colour={'red':RED,'blue':GREEN}.get(kind))
    def f():
        if kind=='brass':
            for v in(-.30,.34): knife([q(-1.08,v-.1),q(-.4,v+.12),q(0,v+.17),q(.5,v+.12),q(1.08,v-.1)],6,[.7,1,1.2])
            comb([q(1.02,-.75),q(1.08,0),q(1.0,.8)],[q(.50,-.62),q(.40,.1),q(.50,.8)],6,h*.24,0)
        elif kind=='bone': comb([q(1.02,-.75),q(1.08,0),q(1.0,.8)],[q(.5,-.62),q(.35,.1),q(.5,.8)],5,h*.26,0); knife([q(-.7,.05),q(-.3,.14),q(.1,.14)],4,'swell')
        else: cut([q(-.72,-.45),q(-.3,-.62),q(-.25,-.4),q(-.66,-.2)],RED if kind=='red' else GREEN); knife([q(-1.08,.36),q(0,.62),q(1.08,.36)],4,[.6,1,1]); comb([q(1.02,-.75),q(1.08,0),q(1.0,.8)],[q(.55,-.62),q(.45,.1),q(.55,.8)],5,h*.28,0)
    inside(o,f)
def brush(C,w,L,only=False):
    C=even(curve(C),1.); e=C[-1]; T=C[-1]-C[-12]; T/=np.hypot(*T); a=np.arctan2(T[1],T[0])
    O=[leaf(e[0]-T[1]*k*w*.13,e[1]+T[0]*k*w*.13,a+k*.085,L*(1.0-.03*abs(k)+.09*(k%2)),w*.40,-.05*k) for k in(-3,3,-2,2,-1,1,0)]
    if only: return [o for o,c in O]
    for i,(o,c) in enumerate(O): solid(o); knife(c[2:12],w*.11*[1.2,.4,1.1,.5,1,.7,.9][i],'early',True)
# ------------------------------------------------- face
G=GREEN
FACE=[(690,226),(714,288),(728,338),(714,380),(734,414),(762,454),(766,500),(757,548),(757,616),(742,692),(692,750),(624,774),(544,770),(446,744),(376,698),(336,622),(320,540),(318,446),(334,380),(360,322),(412,262),(474,222),(536,200),(620,198)]
def ears():
    EL=[(97,350,1),(170,322),(250,316),(330,340),(354,398),(334,466),(262,452),(186,414)]; shape(EL,8,(3,4),colour=G)
    ink([(172,362),(240,350),(306,364),(336,396),(326,438),(286,428),(232,402)])
    for a,w in(([(200,366),(250,362),(300,376),(322,398)],10),([(226,384),(262,382),(300,398),(318,418)],8),([(262,402),(290,408),(312,428)],5)): knife(a,w,'early',True)
    inside(EL,lambda:(comb([(120,368),(190,412),(262,450),(320,462)],[(170,380),(214,398),(276,428),(322,440)],11,7,0,.25,slant=.06)))
    ER=[(818,300,1),(770,308),(728,332),(712,360),(716,420),(762,392),(796,348)]; shape(ER,7,(3,4),colour=G); ink([(790,320),(750,334),(726,356),(722,394),(752,370)]); knife([(778,327),(746,346),(730,374)],7,'early',True)
def neck():
    solid([(410,680,1),(440,780),(444,900,1),(540,924),(632,900,1),(630,800),(664,690,1)])
    g=[(446,800,1),(462,790),(474,846),(500,880),(520,906,1),(456,896,1)]; 
    for a,b,w in(([(456,770),(466,830),(490,896)],0,16),([(480,790),(494,846),(516,902)],0,12),([(504,806),(520,858),(540,906)],0,9),([(530,824),(546,870),(562,908)],0,6),([(446,820),(450,860),(462,896)],0,10)): knife(a,w,'late',True); knife(a,w+6,'late',M=GREEN)
def face():
    clearing([FACE],4)
    shape(FACE,8,(3,4),colour=G)
    # --- shadow masses with carved teeth, light from the upper left; the cuts lie round the form, not across it
    def f():
        ink([(700,240),(730,336),(714,384),(740,414),(770,456),(772,500),(762,548),(764,616),(750,694),(698,756),(620,784),(540,776),(446,750),(440,740),(540,762),(616,762),(674,740),(716,690),(735,616),(738,556),(750,510),(750,470),(728,430),(704,396),(710,340)])
        comb([(742,520),(735,590),(724,668),(686,730),(636,758)],[(722,560),(704,622),(688,690),(646,740),(590,764)],13,13,-.12,.15,slant=.10)
        comb([(440,742),(376,698),(336,622),(318,540),(318,470)][::-1],[(520,752),(424,706),(372,640),(344,560),(336,492)][::-1],19,12,.13,.18,slant=.17,grow=[.5,.8,1,1.1,1])
        comb([(716,300),(730,338),(716,372)],[(692,300),(700,336),(696,366)],5,9)
    inside(FACE,f)
    for p,w in(([(346,560),(364,622),(408,676),(470,708)],8),([(374,574),(390,620),(430,662),(478,686)],7),([(402,612),(424,642),(462,664)],6)): knife(p,w,'early')      # jowl
def features():
    # paint is cut out of the moss block and printed from the brick block
    P=[[(546,206),(584,202),(592,244),(604,300),(598,322,1),(580,306),(564,262)],[(360,494),(406,472),(452,458),(484,450),(492,462),(458,476),(412,494),(370,512)],[(346,534),(374,520),(396,512),(404,524),(380,540),(352,554)],
       [(708,430),(730,436),(750,450),(748,463),(728,455),(708,446)],[(706,462),(722,464),(736,472),(734,484),(718,480),(706,474)],
       [(574,690),(594,686),(600,712),(596,748),(580,750),(574,720)],[(612,688),(632,684),(638,710),(634,746),(618,750),(612,720)],[(650,680),(668,673),(673,700),(667,734),(653,740),(649,708)]]
    for p in P: cut(p,GREEN); ink(p,RED)
    # forehead furrows
    for p,w in(([(436,304),(486,284),(536,282),(566,292)],8),([(476,262),(520,250),(556,254)],6),([(612,290),(650,276),(690,284)],7),([(608,250),(640,244),(664,252)],5)): knife(p,w,'late')
    # sockets
    ink([(452,398),(476,372),(516,358),(560,368),(592,398),(596,440),(586,462),(574,440),(560,408),(520,388),(480,404)]); ink([(608,404),(618,374),(650,354),(692,352),(720,372),(712,396),(692,380),(662,374),(636,384),(620,408)])
    comb([(596,440),(590,460),(576,452)],[(574,478),(566,484),(552,470)],4,9)
    # brows
    ink([(394,392,1),(424,350),(474,326),(530,326),(572,350),(600,396,1),(566,376),(520,362),(470,364),(428,376)]); ink([(604,384,1),(616,336),(654,304),(700,300),(732,326),(742,354,1),(708,336),(672,332),(640,346),(620,368)])
    for i in range(9): u=.06+i*.098; c=curve([(410,376),(438,354),(480,340),(526,342),(562,358),(588,382)]); p=at(c,u); knife([p+[-9,7],p+[0,-1],p+[13,-9]],6,'swell',True)
    for i in range(8): u=.08+i*.11; c=curve([(612,366),(626,338),(658,318),(698,316),(726,336)]); p=at(c,u); knife([p+[-7,9],p+[0,0],p+[11,-9]],5.5,'swell',True)
    # frown
    knife([(584,384),(574,352),(560,336)],9,'taper'); knife([(606,376),(610,346),(620,330)],8,'taper')
    for E_,(ix,iy,r),lid,low in(([(452,428,1),(482,409),(518,400),(554,407),(578,434,1),(548,441),(514,444),(480,440)],(516,418,24),[(438,436),(454,424),(482,405),(518,396),(556,403),(584,440)],[(462,434),(482,444),(514,449),(550,445),(576,436)]),
      ([(614,416,1),(636,397),(664,389),(694,395),(712,415,1),(692,428),(662,433),(634,429)],(661,409,22.5),[(606,424),(616,412),(636,393),(664,385),(696,391),(722,422)],[(620,418),(636,431),(662,438),(694,431),(712,414)])):
        m=blank(); cv2.fillPoly(m,[_q(curve(E_,True))],255,shift=SH); K[m>0]=0; GREEN[m>0]=0
        d=np.hypot(np.arange(W*SS)[None]/SS-ix,np.arange(H*SS)[:,None]/SS-iy); K[(d<r)&(d>r-5)&(m>0)]=255; K[(d<r*.52)&(m>0)]=255; K[(d<r)&(m>0)&(np.arange(H*SS)[:,None]/SS<iy-r*.42)]=255
        K[(np.hypot(np.arange(W*SS)[None]/SS-ix+8,np.arange(H*SS)[:,None]/SS-iy+7)<6.0)]=0
        knife(lid,13,[.5,1,1.1,1,.5]); knife(low,6,[.3,.8,1,.9,.4])
    # light on the heavy lids
    knife([(470,404),(502,383),(542,384),(568,402)],10,'swell',True); knife([(626,388),(656,371),(690,373),(708,388)],9,'swell',True)
    # pouches, crow's feet
    for p,w in(([(486,456),(512,466),(540,466),(562,456)],6),([(636,446),(662,452),(694,444)],6),([(438,418),(412,406),(380,404)],8),([(438,431),(408,430),(374,438)],8)): knife(p,w,'early' if w==8 else 'swell')
    # nose: a bold wedge, lit from the left, dark underneath
    knife([(608,378),(616,408),(640,446),(684,478),(706,500),(698,522)],9,[.5,.8,1,1.1,1.2])
    ink([(700,494),(706,508),(696,526),(668,532),(640,542),(612,530),(584,532),(556,520),(546,502),(560,512),(584,520),(596,508),(612,506),(622,522),(644,528),(652,514),(668,508),(676,518),(692,514)])
    knife([(588,470),(562,472),(546,488),(548,506)],8,[.3,.8,1.1,1]); comb([(690,486),(704,506),(698,520)],[(664,484),(672,498),(672,508)],5,8); comb([(622,424),(644,452),(676,476)],[(604,440),(626,466),(656,490)],5,8,0,.2)
    knife([(586,424),(580,446),(570,462)],5,'swell')
    # smile folds
    knife([(546,490),(512,484),(470,490),(434,508),(410,540),(404,580),(418,622)],15,[.2,.6,.9,1.1,1,.7,.05]); comb([(412,532),(404,560),(406,592)],[(394,560),(384,592),(394,626)],4,10,.1,.2)
    knife([(702,500),(728,492),(752,494)],8,'swell')
    # grin: clenched rows of square teeth
    MO=[(430,512,1),(470,542),(526,562),(592,567),(656,552),(708,524),(752,478,1),(748,540),(712,602),(654,640),(592,650),(526,640),(470,604),(440,560)]
    m=blank(); cv2.fillPoly(m,[_q(curve(MO,True))],255,shift=SH); K[m>0]=255; GREEN[m>0]=0; RED[m>0]=0
    U=[(474,554),(526,571),(592,576),(656,561),(706,536),(738,506)]; Mi=[(468,574),(526,602),(592,609),(656,594),(708,564),(740,526)]; Lo=[(484,604),(528,630),(592,640),(652,630),(704,596),(738,548)]
    cu,cm,cl=curve(U),curve(Mi),curve(Lo)
    def tooth(A,B,a,b,g=2.6):
        s=np.linspace(a,b,8); top=at(A,s); bot=at(B,s)[::-1]; q=np.vstack([top,bot]); c=q.mean(0); q=c+(q-c)*(1-2*g/np.maximum(np.ptp(q,axis=0),1)); cut([tuple(p) for p in q[::1]])
    e=[.06,.22,.39,.56,.72,.86,.96]; f=[.12,.29,.46,.62,.77,.90]
    for a,b in zip(e[:-1],e[1:]): tooth(cu,cm-[0,2],a,b)
    for a,b in zip(f[:-1],f[1:]): tooth(cm+[0,3],cl,a,b)
    knife([(420,516),(430,510),(470,541),(526,560),(592,565),(656,550),(708,522),(752,478),(762,468)],10,[.2,.9,1,.9,.8,.9,1,.9,.2]); 
    # lower lip and chin
    ink([(486,662),(552,676),(610,679),(664,668),(698,642),(678,674),(620,690),(552,687)])
    knife([(604,540),(612,552),(628,552),(636,538)],6,'swell')
    # tusks
    TL=[(484,462,1),(516,506),(540,556),(546,606),(530,644),(500,652),(474,636),(464,592),(470,530)]; TR=[(748,474,1),(757,512),(752,558),(738,604),(714,628),(690,618),(686,590),(704,550),(724,508)]
    shape(TL,7,(4,3)); shape(TR,7,(4,3))
    inside(TL,lambda:comb([(516,500),(542,556),(548,606),(532,646)],[(500,524),(512,574),(512,616),(504,638)],10,10,.05,.2)); inside(TR,lambda:comb([(757,520),(753,558),(738,604),(716,626)],[(738,524),(730,560),(714,596),(700,610)],7,9,.05,.2))
    ink([(716,520),(738,532),(759,524),(758,544),(734,552),(709,540)]); knife([(720,532),(736,541),(754,535)],6,[.6,1,.6],True)
    # dimples and cheek planes
def hair():
    CAP=[(334,392,1),(300,330),(250,290),(260,210),(330,130),(430,90),(540,84),(650,108),(710,180),(726,262),(722,330,1),(700,270),(672,226),(620,200),(540,204),(476,226),(414,268),(366,326),(346,372)]; solid(CAP)
    SW=[[(338,384),(300,340),(262,300)],[(362,332),(316,284),(280,226)],[(390,296),(346,234),(318,178)],[(426,260),(392,196),(374,146)],[(466,232),(442,168),(428,118)],[(508,214),(490,152),(474,106)],[(552,202),(542,144),(528,100)],[(596,200),(596,144),(584,102)],[(638,208),(648,156),(638,112)],[(672,228),(694,184),(690,144)],[(700,270),(720,232),(722,190)],[(720,320),(728,280),(732,240)]]
    c=[np.array([at(curve(s),u) for u in np.linspace(0,1,40)]) for s in SW]
    for i in range(len(c)-1):                                  # each lock: a sheaf of long cuts, longest in its middle, black kept between locks
        n=5; reach=R.uniform(.80,.95)
        for k in range(n):
            u=(k+.62)/(n+.25); P=c[i]*(1-u)+c[i+1]*u; lit=np.interp(i+u,[0,3,6,8,11],[.8,1.1,1.0,.72,.45]); gap=np.linalg.norm((c[i]-c[i+1])[14])/n; mid=1-abs(k-1.6)/3.2
            a=.10-.07*mid+R.uniform(0,.04); b=(reach-.26*(1-mid)-(.20 if k%2 else 0))*R.uniform(.93,1.03); knife(P[int(a*39):int(b*39)],gap*.68*lit*(.7+.4*mid),'swell' if k%2==0 else 'early',True)
            if k in(1,3): knife(P[int(.62*39):39][::-1],gap*.42*lit,'early',True)
    # spikes of hair on the brow
    for s in np.linspace(.03,.97,34): e=curve([(350,384),(372,330),(418,272),(478,230),(540,208),(620,204),(670,230),(700,276),(722,336)]); p=at(e,s); p=p+(p-[560,430])/np.hypot(*(p-[560,430]))*17; o,_=leaf(p[0],p[1],np.arctan2(430-p[1],540-p[0])+R.normal()*.18,R.uniform(34,66)*np.interp(s,[0,.16,.25,.7,1],[.5,.6,1,.8,.6]),15,R.normal()*.2); ink(o); cut(o,GREEN); cut(o,RED)
CRN=[(300,372),(244,316),(226,252),(256,176),(322,108),(408,66),(500,50),(590,54),(662,92),(712,150),(738,214),(748,276),(742,340)]
PLR=[(330,440),(272,530),(248,650),(238,770),(248,890),(268,1000),(284,1100),(292,1160)]; PLL=[(716,410),(778,500),(806,600),(818,710),(818,820),(806,920),(788,1020),(776,1110),(770,1170)]
PR2_=[(286,440),(180,580),(130,680),(108,780),(100,880),(100,950)]; PL2_=[(770,420),(858,560),(894,660),(914,760),(918,860),(914,960)]
W1=lambda a,b,c:(lambda t:np.interp(t,[0,.15,.7,1],[a,b,b,c]))
def dress():
    solid([(430,890,1),(650,890,1),(700,1000),(700,1300,1),(360,1300,1),(420,1000)])
    T=[(470,960),(620,960),(600,1100),(748,1300,1),(396,1300,1),(500,1100)]; ink(T,RED); cut([(520,1110,1),(580,1110,1),(722,1300,1),(424,1300,1)])
    comb([(520,1108),(552,1116),(584,1108)],[(500,1190),(556,1230),(612,1186)],9,16,0,.4); knife([(548,1130),(540,1210),(520,1300)],10,'late'); knife([(590,1150),(616,1220),(640,1300)],12,'late')
    shape([(-30,1060,1),(420,1020),(470,1060),(516,1108,1),(474,1180),(408,1310,1),(-30,1310,1)],9,(3,4)); solid([(584,1090,1),(640,1040),(1054,1040,1),(1054,1310,1),(752,1310,1),(664,1190)])
    [knife([(-30+k*40+9*np.sin(k*2.),1300),(6+k*40,1262+6*np.sin(k*1.7)),(64+k*40,1226+10*np.sin(k*2.3))],9,'early') for k in range(10)]; comb([(-20,1120),(120,1130),(300,1130),(440,1090),(500,1110)],[(-20,1180),(130,1200),(290,1210),(420,1180),(470,1160)],26,17,.04,.4); comb([(404,1306),(466,1186),(510,1112)],[(346,1296),(416,1180),(476,1116)],15,13,0,.3,back=0)
    HR=[(604,1100),(660,1050),(1054,1050,1),(1054,1310,1),(760,1310,1),(676,1190)]; ink(HR)
    def f():
        for k in np.arange(-6,26): x0=640+k*30; knife([(x0+30*np.sin(k)*.2,1100+8*np.sin(k*2.)),(x0-34,1180),(x0-54,1296+10*np.sin(k*1.3))],15*np.interp(k,[-6,6,26],[.9,.62,.8]),'late',True)
    inside(HR,f); knife([(588,1086),(668,1190),(754,1306)],6,[1,1,1],True)
    for x,y in((622,1140),(676,1206),(724,1268)): shape([(x-26,y+12),(x-20,y+22),(x+26,y-12),(x+20,y-22)],4,(2,2))
def necklace():
    for x,y,a,L in((444,900,2.0,124),(482,922,1.95,112),(612,922,1.19,112),(648,900,1.12,124)): o=[(x-19*np.sin(a),y-19*-np.cos(a),0),(x+.45*L*np.cos(a)-22*np.sin(a),y+.45*L*np.sin(a)+22*np.cos(a),0),(x+L*np.cos(a),y+L*np.sin(a),1),(x+.45*L*np.cos(a)+22*np.sin(a),y+.45*L*np.sin(a)-22*np.cos(a),0),(x+19*np.sin(a),y-19*np.cos(a),0)]; shape(o,6,(2,2)); knife([(x+.3*L*np.cos(a)+7,y+.3*L*np.sin(a)),(x+.75*L*np.cos(a)+3,y+.75*L*np.sin(a))],7,'swell')
    shape([(424,884),(484,904),(540,910),(600,904),(650,884),(656,912),(602,934),(540,942),(478,934),(418,912)],6,(3,3)); comb([(436,918),(480,936),(540,943),(600,937),(648,916)],[(436,902),(482,920),(540,926),(598,920),(646,902)],18,7,back=0)
    c=lambda r,x=549,y=1025:[(x+r*np.cos(t),y+r*np.sin(t)) for t in np.linspace(0,2*np.pi,24,endpoint=False)]
    shape(c(84),8,(3,3)); knife(np.array(c(66)+c(66)[:2]),6,[1,1]); 
    inside(c(68),lambda:comb([(549+66*np.cos(t),1025+66*np.sin(t)) for t in np.linspace(-.5,2.0,12)],[(549+40*np.cos(t),1025+40*np.sin(t)) for t in np.linspace(-.5,2.0,12)],15,10,.1,.3,back=0))
    ink([(549,972,1),(604,1066,1),(494,1066,1)]); cut([(549,992,1),(588,1057,1),(510,1057,1)]); ink([(549,1006,1),(566,1058,1),(532,1058,1)]); knife([(549,980),(560,962)],8,[1,1]); knife([(549,980),(538,962)],8,[1,1])
def halo(C,w,n,bw,L): clearing([o for o,_ in lobes(C,w,n)]+brush(C,bw,L,True),5)
def small_braids():
    halo(PR2_,W1(24,29,22),11,34,64); halo(PL2_,W1(24,29,22),12,34,64)
    braid(PR2_,W1(24,29,22),11,.8,4); braid(PL2_,W1(24,29,22),12,.5,4)
    brush(PR2_,34,64); brush(PL2_,34,64)
    for C,t,hw,h,k in((PR2_,.32,32,21,'blue'),(PR2_,.64,30,24,'brass'),(PR2_,.96,27,21,'brass'),(PL2_,.42,32,21,'bone'),(PL2_,.70,32,22,'red'),(PL2_,.97,27,21,'brass')): bead(C,t,hw,h,k)
def big_braids():
    halo(PLR,W1(38,52,36),10,56,96); halo(PLL,W1(36,52,36),11,56,100)
    braid(PLR,W1(38,52,36),10,1.05); braid(PLL,W1(36,52,36),11,.86); brush(PLR,56,96); brush(PLL,56,100)
    for C,t,hw,h,k in((PLR,.19,56,32,'brass'),(PLR,.43,56,27,'red'),(PLR,.68,55,27,'blue'),(PLR,.96,42,28,'brass'),(PLL,.24,58,29,'blue'),(PLL,.47,55,31,'brass'),(PLL,.69,56,28,'bone'),(PLL,.97,43,28,'brass')): bead(C,t,hw,h,k)
def crown():
    ink([(420,80),(520,60),(640,80),(660,130),(520,110),(420,120)])
    braid(CRN,lambda t:np.interp(t,[0,.12,.5,.9,1],[18,38,45,36,22]),13,1.0)
    for t,hw,h,k in((.155,50,27,'brass'),(.38,50,28,'blue'),(.66,50,27,'red'),(.86,44,25,'brass')): bead(CRN,t,hw,h,k)
def tent():
    shape([(528,-2,1),(554,46),(582,98,1),(528,104),(474,98,1),(502,46)],7,(4,3)); ink([(528,38,1),(545,98,1),(512,99,1)]); knife([(538,30),(552,60),(562,92)],9,'late'); knife([(546,38),(562,66),(572,92)],6,'late'); knife([(528,4),(518,-10)],7,[1,1]); knife([(528,4),(540,-10)],7,[1,1])
def ring():
    m=blank()
    for r,v in((36,255),(22,0)): cv2.circle(m,(236*SS,462*SS),r*SS,v,-1)
    K[m>0]=255; GREEN[m>0]=0; BODY[m>0]=255
    cv2.circle(K,(235*SS,461*SS),30*SS,0,3*SS)
# the order in which the forms cover each other
STEPS=[dress,mantle,neck,necklace,small_braids,big_braids,face,features,hair,crown,ears,ring,tent]
for f in STEPS: f()
# ================================================= printing
CREAM=np.array([.945,.900,.795],'f4'); INK=np.array([.085,.068,.060],'f4'); MOSS=np.array([.560,.665,.300],'f4'); BRICK=np.array([.760,.235,.160],'f4')
N1=noise(R,14); N2=noise(R,5); PAP=noise(R,2.2)*.5+noise(R,60)*.5
gy,gx=np.mgrid[:H,:W].astype('f4'); _g=R.standard_normal((H//46+8,W//2+8)).astype('f4'); GRAIN=cv2.remap(_g,(gx+9*np.sin(gy/210+gx/330)+5*noise(R,170))/2+2,gy/46+2,cv2.INTER_CUBIC); GRAIN+=.6*noise(R,3)
def press(M,dx=0,dy=0,round_=1.1,wob=.55):
    """paper pressed on the block: knife corners soften, the ink squashes out a little"""
    m=cv2.GaussianBlur(small(M),(0,0),round_); m=cv2.remap(m,gx-dx+wob*N1+wob*.5*N2,gy-dy+wob*np.roll(N1,99,0)+wob*.5*np.roll(N2,55,1),cv2.INTER_LINEAR); return np.clip((m-.5)*3.2+.5+.04,0,1)
def lay(img,m,c,solidity,grain):
    d=cv2.distanceTransform((m>.5).astype(np.uint8),cv2.DIST_L2,5); inner=np.clip((d-3)/5,0,1)      # solids starve in the middle, rims stay full
    dens=np.clip(solidity-inner*(grain*np.clip(GRAIN-.7,0,2)+.05*PAP),0,1); holes=np.clip((GRAIN+.9*N2-3.0)*2,0,1)*inner; a=(m*np.clip(dens-holes*.8,0,1))[...,None]; return img*(1-a)+(img*c*.18+c*.82)*a if c is not INK else img*(1-a)+c*a
def printed(img,k,g,r): 
    img=lay(img,g,MOSS,.96,.16); img=lay(img,r,BRICK,.96,.16); return lay(img,k,INK,.985,.10)
def paper(): return np.clip(CREAM*(1+.018*PAP[...,None]+.012*noise(R,200)[...,None]),0,1)
if __name__=='__main__':
    full=printed(paper(),press(K),press(GREEN,4,-3),press(RED,-3,3))
    d=cv2.distanceTransform((small(BODY)<.5).astype(np.uint8),cv2.DIST_L2,5); A=np.clip(7+1.6*N1+.8*N2-d,0,1)
    save=lambda a,p: Image.fromarray((np.clip(a,0,1)*255+.5).astype('u1')).save(p); save(np.dstack([full,A]),'final.png')
    # background block: a burst of carved rays that stop short of her outline, chatter left by the gouge between them
    body=small(BODY)>.5; K[:]=0; GREEN[:]=0; RED[:]=0; far=cv2.distanceTransform((~body).astype(np.uint8),cv2.DIST_L2,5); c=np.array([545.,470.]); n=76
    for i in range(n):
        a=2*np.pi*(i+.5)/n+R.normal()*.008; v=np.array([np.cos(a),np.sin(a)]); rr=np.arange(60,1300,3); P=c+v*rr[:,None]; ok=(P[:,0]>=0)&(P[:,0]<W)&(P[:,1]>=0)&(P[:,1]<H); rr=rr[ok]; P=P[ok].astype(int); f=far[P[:,1],P[:,0]]; hit=np.nonzero(f<26)[0]
        s=rr[hit[-1]]+[14,46][i%2]+R.uniform(0,14) if len(hit) else 300
        if s>rr[-1]-12: continue
        q=c+v*s; e=c+v*(rr[-1]+90); nn=np.array([-v[1],v[0]])*(np.hypot(*(e-c))*np.pi/n*[.60,.40][i%2]); m_=q*.5+e*.5; ink(np.array([q,m_+nn*.55+R.normal(size=2),e+nn,e-nn,m_-nn*.55+R.normal(size=2)]))
        b=c+v*(s+(rr[-1]-s)*R.uniform(.30,.5)); knife([b,e],np.hypot(*nn)*.34,'late',True)
    bk=printed(paper(),press(K),press(GREEN),press(RED)); save(bk,'back.png'); b=bk
    if len(sys.argv)>1: save(b*(1-A[...,None])+full*A[...,None],'_full.png')     # any argument: also write the two together as _full.png
