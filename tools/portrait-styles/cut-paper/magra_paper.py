"""Cut Paper portrait of Magra. Run: python3 magra_paper.py [S]   (S=2 final, S=1 quick look). Writes final.png (bust, clear) and back.png
(which carries the shadow the bust throws, so keep the two aligned). About a minute at S=2; needs gcc for the light routine in paper.py.
A new commander needs: a new face() and hair(), a new list of plait/bead paths, costume sheets; shapes.py, paper.py and the helpers stay."""
import sys, os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from shapes import *; from paper import *
from PIL import Image
S=int(sys.argv[1]) if len(sys.argv)>1 else 1
T=Table(S); R=np.random.default_rng(11); P=T.sheet
SK=dict(deep='#2F5B3A',dark='#4A8040',mid='#6CA344',light='#98C552',hi='#C6DD74',lip='#437541'); RED='#DB3F2A'; MAW='#4A1220'
HR=['#332A28','#463A36','#5F514A','#978B82','#D9D3CA']; FUR=['#56321F','#7B4826','#A2662F','#C98D47','#E5B873','#F7E3B8']
GOLD='#E3A327'; BLUE='#2B8FB8'; BONE='#F7ECD0'; BEADRED='#D24A32'

def backdrop():
    P([(-20,-20,1),(1050,-20,1),(1050,1300,1),(-20,1300,1)],'#F6DDB4',z=0,edge=0)
    c=(520,430)
    for r,col,z in((560,'#F7D09B',3),(455,'#F5BB82',7),(350,'#F09E6C',11)): P(ellipse(*c,r,r),col,z=z)
    torn(curve([(-30,640,1),(90,560),(200,600),(300,540),(420,590),(620,560),(760,600),(880,530),(1050,590,1),(1050,1300,1),(-30,1300,1)]),'#C97B72',z=15)
    tents=((70,640,64,'#A65463'),(182,632,46,'#B9646A'),(955,622,72,'#A65463'),(845,640,44,'#B9646A'))
    for x,y,w,col in tents:
        for a in(-1,1): P(ribbon([(x-a*w*.12,y-w*1.72),(x+a*w*.3,y-w*1.1)],[4,4]),'#6B3344',z=17)
        P([(x,y-w*1.5,1),(x+w,y+40,1),(x-w,y+40,1)],col,z=19); P([(x,y-w*.75,1),(x+w*.28,y+40,1),(x-w*.28,y+40,1)],'#6B3344',z=20)
    torn(curve([(-30,700,1),(60,650),(180,690),(330,640),(700,640),(860,690),(960,640),(1050,680,1),(1050,1300,1),(-30,1300,1)]),'#9A4F61',z=24)
    torn(curve([(-30,800,1),(120,740),(900,740),(1050,790,1),(1050,1300,1),(-30,1300,1)]),'#6E3A54',z=29)

def torn(poly,col,lift=3,rough=2.2,rim=2.6,core='#F7D9C4',**k):
    """a sheet torn by hand: ragged outline with the pale core showing round it"""
    q=np.array([p[:2] for p in poly]); d=np.r_[0,np.cumsum(np.hypot(*np.diff(np.r_[q,q[:1]],axis=0).T))]; n=int(d[-1]/2.2); s=np.linspace(0,d[-1],n,endpoint=False); q=np.stack([np.interp(s,d,np.r_[q[:,j],q[:1,j]]) for j in(0,1)],1)
    t=np.roll(q,-2,0)-np.roll(q,2,0); t/=np.hypot(*t.T)[:,None]+1e-6; m=np.stack([t[:,1],-t[:,0]],1); area=np.sum(q[:,0]*np.roll(q[:,1],-1)-q[:,1]*np.roll(q[:,0],-1)); m*=np.sign(area)
    def nz(a,w): v=np.convolve(np.tile(R.normal(0,1,n),3),np.ones(w)/w**.5,'same')[n:2*n]; return v*a
    base=nz(rough*.55,5)+nz(rough*.35,1); P(q+m*(base+rim+nz(rim*.3,4))[:,None],core,lift=lift,edge=0,**k); k.pop('z',None); P(q+m*base[:,None],col,lift=1,edge=0,**k)

# ---- plaits and beads
LOBE=curve([(-.80,-.30),(-.66,-.82),(-.14,-1.02),(.42,-.80),(.80,-.22),(.98,.40,1),(.45,.36),(-.12,.24),(-.62,.06)],step=.04)
LOB2=curve([(-.56,-.34),(-.44,-.74),(-.08,-.86),(.36,-.64),(.66,-.14),(.82,.24,1),(.34,.12),(-.14,-.02)],step=.04)
LOB3=curve([(-.34,-.46),(-.26,-.66),(-.02,-.74),(.30,-.54),(.56,-.10,1),(.18,-.30)],step=.04)
def plait(path,w,lift=5,step=.60,cols=None,s0=0,s1=None,seed=0):
    """interlocking lobes, laid from the end back to the start so that each tucks under the one above"""
    L=curve(path,False); l=length(L); s1=l if s1 is None else s1; w=np.atleast_1d(w); z0=None; r=np.random.default_rng(seed); k=int((s1-s0)/(np.mean(w)/2*step)); 
    ss=np.linspace(s0,s1,k+1); p,t=along(L,ss); ww=np.interp(ss/l,np.linspace(0,1,len(w)),w)/2
    zz=[]; 
    for q in p: 
        i,j=int(np.clip(q[1],0,H-1)*S),int(np.clip(q[0],0,W-1)*S); zz.append(T.Z[i,j])
    zz=np.convolve(np.pad(zz,6,'edge'),np.ones(13)/13,'valid')
    P(ribbon(L[::6],w*.80,(1,1),smooth=False,n=90),HR[1],z=float(np.median(zz))+lift-1,edge=0)      # a backing strip keeps the hollows shallow
    for i in range(k,-1,-1):
        sd=1 if i%2 else -1; h=ww[i]; g=lambda q,sc=1:place(q,p[i],t[i],h*sc*1.05,h*sc*sd)
        c=cols or (HR[1],HR[2],'#6E5F56'); z=zz[i]+lift+(i%2)*2
        P(g(LOBE),c[1] if i%2 else c[0],z=z,dome=4,r=9); P(g(LOB2),c[2] if i%2 else c[1],z=z+4.8,dome=2,r=6)
        P(g(LOB3),HR[3] if i%2 else '#857870',z=z+7)
        if i%3!=1: P(g(ribbon([(-.46,-.42),(-.16,-.72),(.30,-.60),(.62,-.10)],[.03,.17,.15,.02])),HR[4],z=z+8.6)      # a strip of silver
def bead(path,at,w,h,col,kind='card',lift=5,bands=3):
    """striped barrel across a plait at height y (or at x for flat stretches)"""
    L=curve(path,False); i=np.argmin(np.hypot(*(L-np.array(at)).T)); d=np.r_[0,np.cumsum(np.hypot(*np.diff(L,axis=0).T))]; p,t=along(L,d[i]); p,t=p[0],t[0]; w,h=w/2,h/2
    barrel=lambda g:np.concatenate([curve([(-(h+g)*.80,-(w+g)*.90),(0,-(w+g)),((h+g)*.80,-(w+g)*.90)],False,1.5)]+[curve([((h+g)*.80,-(w+g)*.90),((h+g)*1.12,-(w+g)*.62),((h+g)*1.28,0),((h+g)*1.12,(w+g)*.62),((h+g)*.80,(w+g)*.90)],False,1.5)]+[curve([((h+g)*.80,(w+g)*.90),(0,w+g),(-(h+g)*.80,(w+g)*.90)],False,1.5)]+[curve([(-(h+g)*.80,(w+g)*.90),(-(h+g)*.62,0),(-(h+g)*.80,-(w+g)*.90)],False,1.5)])
    dk={GOLD:'#B06F17',BLUE:'#1C617F',BONE:'#D9BE8E',BEADRED:'#97291F'}[col]; hi={GOLD:'#F7CC62',BLUE:'#6FC3DA',BONE:'#FFFBEC',BEADRED:'#F0805A'}[col]
    P(place(barrel(3.5),p,t),dk,lift=lift); P(place(barrel(0),p,t),col,lift=3.5,dome=6,r=10,kind=kind)
    for u in (-.50,.02,.54) if bands==3 else (-.4,.4):
        b=[(u*h+.30*h*(1-v*v)*(u+.62)/1.1+.04*h,v*w*.93) for v in np.linspace(-1,1,9)]; P(place(ribbon(b,[2,h*.26,h*.26,2]),p,t),hi,lift=1.8,kind=kind)
def tassel(path,w,l,seed=0):
    L=curve(path,False); p,t=along(L,length(L)); r=np.random.default_rng(seed)
    for k,(c,f) in enumerate(((HR[0],1.0),(HR[1],.82),(HR[2],.6))):
        for u in np.linspace(-1,1,5-k): P(place(curve([(-4,u*w*.36-w*.17,1),(l*f*.5,u*w*.55-w*.2),(l*f*r.uniform(.85,1.1),u*w*.62,1),(l*f*.5,u*w*.55+w*.2),(-4,u*w*.36+w*.17,1)],step=2),p[0],t[0]),c,lift=2)

PL1=[(300,452),(276,520),(258,600),(238,680),(226,750),(230,850),(250,960),(272,1060),(284,1130),(290,1196)]
PL2=[(262,470),(205,540),(163,620),(128,700),(110,770),(105,860),(102,950),(99,990)]
PR1=[(724,400),(770,480),(796,570),(806,660),(812,750),(806,850),(798,930),(792,1040),(780,1130),(768,1200),(764,1216)]
PR2=[(772,410),(830,500),(872,600),(898,690),(918,770),(928,860),(926,950),(928,1000)]

def body():
    # neck and tunic
    P(curve([(395,600,1),(700,600,1),(660,760),(650,900,1),(420,900,1),(415,760)]),SK['deep'],z=20)
    P(curve([(410,690,1),(470,720),(520,790),(548,896,1),(430,896,1),(424,780)]),SK['dark'],lift=3)
    P(curve([(640,730,1),(652,800),(646,896,1),(600,896,1),(604,800)]),SK['dark'],lift=3)
    P(curve([(330,900,1),(760,900,1),(840,1300,1),(300,1300,1)]),'#A32A33',z=16)
    for k in range(5): y=1130+k*34; P(ribbon([(380,y+26),(560,y-12),(760,y+30)],5),'#C94A3C',lift=1.5)
    # hides, crossing over the tunic
    hide=curve([(700,930,1),(640,980),(585,1085),(640,1170),(740,1300,1),(1050,1300,1),(1050,960,1)]); P(hide,'#5B3324',z=24,dome=2)
    hem=lambda y:[(610,y+26),(720,y+10),(840,y),(950,y+4),(1060,y+16)]      # a woven band of cut tents with running stitches
    P(np.r_[curve(hem(1172),False),curve(hem(1266),False)[::-1]],'#8C4A2A',lift=2.5,clip=hide)
    for y in(1163,1275):
        L=curve(hem(y),False)
        for q in np.arange(8,length(L)-20,27): p,_=along(L,[q,q+8,q+16]); P(ribbon(p,[5,6,5],(1,1)),'#F0C27A',lift=2,clip=hide)
    for i,x in enumerate(range(761,1060,75)):
        y=1258+np.interp(x,[610,720,840,950,1060],[26,10,0,4,16]); c,d=(('#E9B65E','#C98A3A'),('#F3DDB4','#D3AE78'))[i%2]
        for k in(-1,1): P(ribbon([(x+k*11,y-88),(x-k*8,y-58)],[5,5]),'#3E2118',lift=1.5)
        P([(x,y-76,1),(x+34,y,1),(x-34,y,1)],c,lift=3); P([(x,y-76,1),(x+34,y,1),(x+12,y,1)],d,lift=1); P([(x,y-42,1),(x+12,y,1),(x-12,y,1)],'#6A2420',lift=1.5)
    P(curve([(330,900,1),(440,950),(540,1070),(520,1130),(420,1300,1),(-30,1300,1),(-30,1000,1)]),'#B9702F',z=28,kind='kraft')
    for x,y in [(30+i*34,1250-i*.0-10*np.sin(i*.35)) for i in range(12)]: P(ellipse(x,y-20,6,6),'#F0C27A',lift=1); P([(x-15,y+40,1),(x,y-2,1),(x+15,y+40,1)],'#7A3F1C',lift=2)
    band=[(600,1010),(560,1075),(505,1170),(432,1296)]; P(ribbon(band,[30,34,34]),'#D99A4B',lift=3)
    band2=[(545,1060),(610,1125),(680,1215),(738,1300)]; P(ribbon(band2,[34,36,36]),'#D99A4B',lift=3)
    for q,line in((.42,band2),(.70,band2),(.50,band),(.78,band)):
        L=curve(line,False); p,t=along(L,length(L)*q); n=np.array([-t[0][1],t[0][0]]); P(ribbon([p[0]-n*24,p[0]+n*24],[13,9,13],(1,1)),BONE,lift=5,dome=2,r=4)

def fur_row(pts,depth,width,tone,z,dirs,back,clip=None):
    P(fringe(pts,depth,width,R,dirs,wild=.13,back=back,curl=.22),FUR[tone],z=z,dome=4,r=10,clip=clip)
def mantle():
    for side in(-1,1):
        X=lambda x:x if side<0 else 1076-x      # the right side mirrors the left, with its own cut
        def dirs(q): x=q[0] if side<0 else 1076-q[0]; d=np.array([x-560,q[1]-520.]); d/=np.hypot(*d); d=d*[.75,1]+[0,.35]; return d*[-side,1] if side>0 else d
        # the shoulder line itself: everything above it is trimmed off, in small tufts
        top=[(-60,752),(30,722),(120,700),(220,672),(300,640),(360,600),(470,560)]; e=[(X(x),y) for x,y in top]
        trim=np.r_[fringe(e if side<0 else e[::-1],30,30,R,lambda q:np.array([side*1.,-.42]),wild=.25,curl=.1,bare=True),np.array([(X(470),1300),(X(-60),1300)] if side<0 else [(X(-60),1300),(X(470),1300)])]
        n=9; tones=[0,1,2,1,3,2,4,3,4] if side<0 else [0,1,0,2,1,3,2,4,3]
        for k in range(n):
            u=k/(n-1); rx=640-u*430; ry=395-u*215; cy=742-u*62; pts=[]
            for a in np.radians(np.linspace(180,92,18)):
                x,y=540+rx*np.cos(a),cy+ry*np.sin(a)**1.15
                if x>432: break
                pts.append((X(x),y))
            if len(pts)>2: fur_row(pts[::-1] if side<0 else pts,82-u*14,33-u*4,tones[k],34+k*4.5,dirs,60,trim)
        for j,(t,w) in enumerate(((2,34),(3,30))):   # short tufts along the shoulder line
            e=[(X(x),y-6+j*20) for x,y in top[:5]]; fur_row(e[::-1] if side<0 else e,50,w,t-(side>0),66+j*4,lambda q:np.array([side*.55,1.]),12,trim)
        for j,(dx,tone,dep) in enumerate(((22,1,58),(0,3,56),(-22,4,52),(-44,5,50))):      # the front edge: a lapel of pale tips turned to the middle
            e=[(388,650),(410,740),(422,840),(418,930),(400,1010),(372,1076)]
            e=[(X(x+dx),y+j*4) for x,y in e]; fur_row(e if side>0 else e[::-1],dep,29,tone,72+j*4.5,lambda q:np.array([-side*.75,1.]),16)
            if j==3:
                for m,(d2,t2) in enumerate(((-30,3),(-20,4),(-6,5))): e=[(X(x+dx+d2+26),y+8+j*4) for x,y in [(396,640),(388,650+0),(406,740),(418,840),(412,930),(394,1010),(368,1070)][1:]]; fur_row(e if side>0 else e[::-1],46-m*4,27,t2,86+m*3,lambda q:np.array([side*.7,1.]),12)

def necklace():
    P(curve([(415,868,1),(540,896),(655,866,1),(660,900,1),(545,930),(408,902,1)]),'#8A4B26',z=52)
    P(ribbon([(404,890),(470,938),(545,952),(620,936),(670,886)],7),'#5B3324',lift=2)
    for x,y,a,l in((424,906,14,74),(470,934,8,84),(622,934,-8,84),(664,902,-14,74)):
        r=np.radians(a); q=lambda u,v,*k:(x+u*np.cos(r)-v*np.sin(r),y+u*np.sin(r)+v*np.cos(r),*k)
        P(curve([q(-15,-14),q(0,-20),q(15,-14),q(16,8),q(10,l*.55),q(1,l,1),q(-11,l*.55),q(-16,8)]),BONE,lift=4,dome=4,r=8); P(ribbon([q(-15,2),q(0,6),q(15,2)],6),BEADRED,lift=1.5)
    c=(548,1024); P(ellipse(*c,85,85),'#8E5A14',lift=9); P(ellipse(*c,80,80),GOLD,lift=3,kind='foil',dome=3,r=8); P(ellipse(*c,63,63),'#9A5E16',lift=2.5); P(ellipse(*c,58,58),'#D8932A',lift=-3,kind='foil')
    for a,b in(((590,1062),(538,972)),((506,1062),(558,972)),((494,1058),(602,1058)),((548,1058),(548,1022))): P(ribbon([a,b],[11,11],(1,1)),'#FBDD84',lift=4,dome=2,r=4)

HEAD=curve([(440,250),(500,205),(570,180),(640,198),(690,255),(716,320),(718,372),(722,420),(742,470),(748,560),(738,640),(700,706),(640,742),(560,742),(480,716),(400,650),(348,570),(328,480),(334,390),(380,310)])
def face():
    P(HEAD,SK['dark'],z=62,dome=9,r=26)
    # jaw: a broad band that carries the lower lip and the chin
    jaw=curve([(338,500),(380,560),(440,600),(500,640),(600,662),(690,634),(738,560),(746,590),(734,646),(698,702),(640,736),(560,737),(484,711),(406,646),(356,574)])
    P(jaw,SK['mid'],z=72,dome=7,r=16)
    P(curve([(534,694),(556,664),(620,658),(684,644),(710,662),(696,702),(646,730),(584,732),(546,718)]),SK['light'],lift=3,dome=6,r=16)
    # mouth
    mouth=curve([(436,528,1),(500,548),(600,556),(690,536),(748,488,1),(750,540),(722,598),(668,634),(596,645),(520,628),(468,588)])
    P(mouth,MAW,z=70,edge=.6)
    P(curve([(530,618),(580,596),(640,592),(690,602),(660,640),(560,640)]),'#C4483F',clip=mouth,lift=2,dome=5)
    up=curve([(470,541),(530,552),(600,556),(680,541),(738,500)],False); lo=curve([(486,592),(530,618),(596,632),(664,622),(716,588)],False)
    def teeth(line,sizes,sgn,s0):
        s=s0
        for w,h in sizes:
            p,t=along(line,s+w/2); n=np.array([-t[0][1],t[0][0]])*sgn; q=p[0]+n*h*.36
            P(roundrect(q[0],q[1],w-3,h,8,np.degrees(np.arctan2(t[0][1],t[0][0]))+R.uniform(-3,3)),BONE,z=78+R.uniform(0,2),dome=3,r=6); s+=w
    teeth(lo,[(30,26),(32,30),(33,32),(34,31),(32,30),(30,26),(24,22)],-1,20)
    teeth(up,[(36,34),(38,38),(40,42),(42,43),(40,42),(36,38),(30,32),(22,26)],1,16)
    # muzzle and cheeks
    muzzle=curve([(556,470),(520,500),(470,522),(434,526,1),(500,552),(602,562),(690,542),(752,486,1),(736,470),(700,482),(676,462)])
    P(muzzle,SK['dark'],z=98,dome=2,r=14)
    P(curve([(434,527,1),(500,543),(560,549),(600,548),(622,556),(644,546),(690,532),(752,482,1),(748,502),(692,549),(640,560),(622,566),(602,564),(556,563),(498,556)]),SK['lip'],z=107,dome=4,r=6)
    P(curve([(556,470),(520,500),(470,520),(436,526,1),(500,542),(562,548),(602,546),(613,534),(612,508),(600,480)]),SK['light'],z=102,dome=7,r=12)
    P(curve([(660,476),(642,506),(633,532),(644,544),(690,531),(752,480,1),(738,466),(700,482)]),SK['light'],z=102,dome=7,r=12)
    for w in([(572,522),(578,535),(577,549)],[(676,512),(678,526),(685,538)]): T.slit(ribbon(w,[0,5,0]),SK['deep'],4)
    P(curve([(696,436),(722,424),(744,456),(752,492),(734,500),(712,486)]),SK['light'],lift=4,dome=6,r=10)
    cheek=curve([(372,448),(420,430),(480,440),(540,452),(560,476),(528,504),(478,520),(436,534),(420,572),(392,590),(358,552),(346,500)])
    P(cheek,SK['light'],z=126,dome=9,r=22)
    # sockets and eyes
    for sock,wh,ir,r,lid,lash,low in(
      (curve([(452,412),(484,378),(530,372),(576,394),(584,424),(548,446),(500,448),(466,436)]), curve([(464,417,1),(490,392),(522,385),(552,396),(572,421,1),(546,435),(514,440),(484,432)]),(515,409),24,
       curve([(446,418),(470,376),(522,356),(570,376),(590,418,1),(562,406),(526,396.5),(492,400),(462,421,1)]),
       curve([(458,421,1),(492,397),(526,394),(562,403),(586,423,1),(560,409),(526,400),(494,404)]),
       curve([(456,426,1),(486,438),(516,445),(548,440),(582,424,1),(574,454),(546,472),(510,476),(474,462)])),
      (curve([(618,398),(640,366),(684,358),(714,380),(716,410),(690,428),(650,432),(626,420)]), curve([(620,407,1),(642,381),(670,374),(696,382),(710,400,1),(696,416),(668,424),(640,419)]),(660,397),22,
       curve([(612,410,1),(628,364),(672,344),(710,362),(721,398,1),(698,384.5),(670,384),(642,392),(620,412,1)]),
       curve([(616,412,1),(642,389),(670,381),(698,381.5),(718,400,1),(698,388),(670,388),(644,395)]),
       curve([(618,416,1),(642,424),(668,429),(698,421),(718,403,1),(718,434),(696,452),(664,456),(630,440)]))):
        x,y=ir; big=lambda q:(np.asarray(q)-(x+4,y+4))*(1.13,1.17)+(x+4,y+4)
        sock,wh,lid,lash,low=map(big,(sock,wh,lid,lash,low)); r*=1.12
        P(sock,'#24402B',z=104); P(wh,'#FFF6DF',lift=2,clip=wh)
        P(ellipse(x,y,r,r),'#8A4A10',lift=2,clip=wh); P(ellipse(x,y,r-3.5,r-3.5),'#F5A81C',lift=1.5,clip=wh); P(ellipse(x,y+3,r-8,r-9),'#FFCB3D',lift=1,clip=wh)
        P(ellipse(x,y,r*.43,r*.47),'#1B1016',lift=1,clip=wh); P(ellipse(x-r*.36,y-r*.10,r*.27,r*.27),'#FFFFFF',lift=1.5,edge=0); P(ellipse(x+r*.36,y+r*.36,r*.12,r*.12),'#FFF1C0',lift=1,edge=0)
        P(lid,SK['light'],z=120,dome=5,r=9); P(lash,'#22301F',z=121,edge=.2)
        P(low+(0,9),SK['deep'],z=112); P(low,SK['mid'],z=115,dome=7,r=9); c=low.mean(0); inner=(low-c)*(.84,.52)+c-(0,4); P(inner,SK['light'],lift=2.5,dome=5,r=7)      # the bag, in two sheets
    for w in([(446,474),(474,499),(514,508),(552,497)],[(690,478),(712,470),(724,450)]): T.slit(ribbon(w,[0,8,0]),SK['deep'],5)
    # tusks: rooted in the lower jaw, standing in front of lip and cheek, their feet tucked behind the lower lip
    P(curve([(480,626),(464,592),(466,545),(478,500),(496,458,1),(520,498),(540,548),(544,600),(530,630)]),'#B98F55',z=134)
    P(curve([(484,624),(471,590),(473,545),(484,503),(497,470,1),(514,504),(528,552),(531,600),(520,628)]),BONE,lift=2.5,dome=8,r=9)
    P(ribbon([(488,600),(482,555),(494,496)],[4,9,3]),'#FFFFFA',lift=1.2)
    P(curve([(702,612),(706,575),(716,530),(735,462,1),(754,505),(757,560),(738,604)]),'#B98F55',z=134)
    P(curve([(706,608),(712,575),(722,530),(735,474,1),(747,508),(747,560),(730,602)]),BONE,lift=2.5,dome=6,r=8)
    P(curve([(715,532),(721,508),(736,462,1),(752,502),(759,526),(738,537)]),GOLD,lift=4,dome=4,r=8,kind='foil'); P(ribbon([(713,529),(737,538),(761,523)],[8,10,8],(1,1)),'#F7CC62',lift=2,kind='foil')
    # lower lip
    P(curve([(438,540,1),(474,582),(524,616),(598,632),(668,621),(716,588),(744,540,1),(742,582),(712,622),(664,650),(596,660),(516,646),(462,606)]),SK['lip'],z=146,dome=4,r=8)
    # forehead, brow ridge, nose
    fore=curve([(400,330),(440,268),(500,215),(570,186),(636,202),(684,258),(710,318),(660,322),(604,338),(520,326)])
    P(fore,SK['mid'],z=108,dome=6,r=20)
    for w in ([(462,262),(520,238),(572,236)],[(606,232),(640,234),(668,246)],[(436,300),(505,274),(576,274)],[(612,270),(655,268),(692,284)]): T.slit(ribbon(w,[0,8,0]),SK['deep'],5)
    brow=curve([(384,398,1),(392,346),(440,312),(510,306),(566,322),(598,330),(636,308),(684,296),(722,322),(728,366,1),(700,344),(664,342),(636,362),(622,388),(600,396),(574,392),(540,368),(488,356),(430,368)])
    P(brow,SK['light'],z=122,dome=7,r=12)
    nose=curve([(584,350),(612,348),(630,384),(646,418),(686,440),(712,472),(700,504),(656,518),(604,522),(552,518),(524,492),(538,458),(572,434),(582,400)])
    P(nose,SK['mid'],z=118,dome=5,r=12)
    P(curve([(560,494),(600,486),(660,484),(700,480),(698,506),(664,520),(642,520),(628,524),(612,522),(580,522)]),SK['dark'],lift=2)
    P(curve([(604,496),(654,494),(648,512),(638,522),(626,525),(614,522),(608,512)]),SK['mid'],lift=3,dome=3,r=6)      # the bridge between the nostrils
    for q in(curve([(562,512),(568,498),(586,491),(606,496),(611,508),(596,512),(580,518)]),curve([(698,502),(690,488),(672,487),(650,494),(646,507),(662,510),(680,512)])): P(q,'#173022',lift=1.5,edge=.5)
    P(curve([(524,492),(534,460),(566,446),(590,462),(588,486),(572,496),(566,514),(546,515)]),SK['light'],z=132,dome=6,r=10)
    P(curve([(676,440),(704,452),(717,478),(710,500),(695,506),(688,492),(674,484)]),SK['light'],z=130,dome=5,r=9)
    P(curve([(588,360),(614,360),(624,396),(640,424),(674,446),(690,470),(676,492),(632,503),(592,494),(572,470),(582,438),(592,404)]),SK['light'],z=137,dome=11,r=16)
    P(curve([(596,380),(610,380),(617,408),(630,432),(658,446),(668,460),(648,473),(614,468),(600,448),(602,414)]),SK['hi'],lift=1.6,dome=2)
    P(ellipse(642,455,11,7,20),'#EDF3B4',lift=1.2)
    for w in([(588,356),(602,361),(616,355)],): T.slit(ribbon(w,[0,6,0]),SK['deep'],4)
    for w in([(568,338),(578,354),(578,376)],[(618,336),(615,352),(622,368)]): T.slit(ribbon(w,[0,9,0]),SK['deep'],5)
    # crow's feet, smile creases
    for w in([(470,398),(500,384),(530,382),(560,390)],[(636,382),(668,370),(702,376)]): T.slit(ribbon(w,[0,5,0]),SK['deep'],4)
    for w in([(398,412),(424,408),(452,414)],[(392,436),(420,424),(450,424)],[(372,560),(384,576),(384,604)],[(352,540),(362,566),(362,590)],[(404,470),(424,462),(448,464)],[(700,508),(716,520),(722,536)],[(360,596),(384,632),(414,660)]): T.slit(ribbon(w,[0,7,0]),SK['deep'],5)
    # eyebrows, cut from hair card
    def ebrow(line,ws,n,flip):
        L=curve(line,False); l=length(L)
        for k in range(n):
            u=(k+.5)/n; p,t=along(L,l*u); w=np.interp(u,np.linspace(0,1,len(ws)),ws); q=curve([(-.9,.1),(-.3,-.55),(.6,-.5),(1.5,-.62,1),(.7,.5),(-.3,.55)],step=.05)
            P(place(q,p[0],t[0]*flip,l/n*.8,w/2*flip),[HR[1],HR[2],HR[1],HR[3]][k%4],z=134+k*.8,dome=3,r=6)
    ebrow([(570,362),(530,338),(480,326),(430,332),(398,356)],[30,34,30,22,12],7,1)
    ebrow([(630,346),(656,320),(690,312),(720,336)],[28,30,24,12],5,1)
    # war paint
    torn(ribbon([(558,186),(566,230),(578,276),(592,316)],[30,34,26,16]),RED,z=130,dome=1,)
    torn(ribbon([(388,506),(434,488),(482,470)],[20,30,12],(1,1)),RED,lift=3); torn(ribbon([(398,546),(430,530),(458,518)],[18,24,8],(1,1)),RED,lift=3)
    torn(ribbon([(704,440),(724,446),(738,458)],[8,15,8],(1,1)),RED,lift=3); torn(ribbon([(700,462),(712,470),(722,482)],[6,12,6],(1,1)),RED,lift=3)
    for x0,x1,y0 in((598,592,666),(632,630,668),(662,666,660)): torn(ribbon([(x0,y0),(x0-1,y0+26),(x1,y0+54)],[14,20,10],(1,1)),RED,lift=3)

CROWN=[(262,352),(240,300),(246,236),(282,160),(344,96),(424,56),(515,42),(604,58),(668,102),(706,164),(722,230),(722,290)]
def hair_back():
    P(curve([(300,420),(236,330),(244,220),(300,130),(400,70),(520,50),(630,80),(700,160),(728,260),(722,340),(760,420),(700,460),(420,470)]),HR[0],z=50)
def hair():
    hl=curve([(352,404),(368,356),(400,322),(436,282),(478,236),(530,200),(585,186),(634,200),(672,236),(700,284),(714,336)],False)
    ol=curve([(270,372),(282,300),(300,230),(340,160),(400,110),(470,84),(540,80),(610,92),(660,130),(692,190),(712,262)],False)
    n=19; a,_=along(hl,np.linspace(0,length(hl),n)); b,_=along(ol,np.linspace(0,length(ol),n))
    P(np.concatenate([hl+(0,4),ol[::-1]]),HR[0],z=126)
    order=sorted(range(n),key=lambda i:-abs(i-11))
    for i in order:
        d=b[i]-a[i]; L=np.hypot(*d); t=d/L; w=26 if i<12 else 19
        for k,(c,sc,l0,l1) in enumerate(((HR[1+(i%2)],1,-10,1.0),(HR[2] if i%2==0 else HR[3],.5,2,.9),(HR[3] if i%3==0 else HR[4],.21,10,.72))):
            q=curve([(l0,0),(l0+8,-w*.5*sc),(L*.4,-w*.62*sc),(L*l1,-w*.42*sc),(L*l1,w*.42*sc),(L*.4,w*.62*sc),(l0+8,w*.5*sc)],step=3)
            if k: q=ribbon([(l0,0),(L*.4,0),(L*l1,0)],[2,w*1.3*sc,w*.5*sc])
            P(place(q,a[i],t),c,z=132+k*3+(i%2)*2,dome=5-k,r=9)
def crown():
    plait(CROWN,[62,84,92,92,88,78,58],lift=6,seed=4)
    bead(CROWN,(404,64),96,40,BLUE,lift=3); bead(CROWN,(270,186),98,44,GOLD,'foil',lift=3); bead(CROWN,(630,72),88,36,BEADRED,lift=3); bead(CROWN,(714,196),72,38,GOLD,'foil',lift=3)
    # the little tent
    for a,b in(((528,0),(470,96)),((520,0),(580,96))): P(ribbon([(a[0]+(a[0]-b[0])*.06,-6),b],7,(1,1)),'#7A3F1C',lift=3)
    P([(524,4,1),(584,98,1),(466,98,1)],'#A8690F',lift=5); P([(524,14,1),(574,93,1),(476,93,1)],GOLD,lift=3,kind='foil',dome=3,r=8)
    P(curve([(525,40,1),(544,90,1),(508,90,1)]),'#4A1F1C',lift=1,edge=.6); P(curve([(525,38,1),(512,66),(498,92,1),(510,92,1),(520,70)]),'#F7CC62',lift=2,kind='foil')
    P(ribbon([(470,96),(525,101),(580,96)],[9,11,9],(1,1)),'#F7CC62',lift=3,kind='foil')

def ear_far():
    P(curve([(690,350),(740,322),(822,298,1),(796,350),(748,398),(700,420)]),SK['dark'],z=56,dome=5); P(curve([(712,366),(750,340),(796,316,1),(770,356),(730,388)]),'#C46A54',lift=3); P(ribbon([(716,382),(752,356),(784,330)],[4,9,3]),SK['mid'],lift=2)
def ear_near():
    P(ellipse(231,442,32,32),'#A8690F',z=66); 
    P(curve([(94,346,1),(180,338),(262,350),(330,368),(380,392),(388,436),(350,462),(296,446),(236,424),(176,396)]),SK['mid'],z=140,dome=8,r=14)
    P(curve([(136,356,1),(200,356),(270,370),(330,392),(346,420),(320,432),(268,418),(200,392)]),'#C46A54',lift=2.5)
    P(curve([(160,364,1),(230,372),(300,396),(330,418),(270,412),(210,390)]),'#8E3B3C',lift=2)
    P(curve([(300,388),(340,386),(372,404),(372,436),(344,446),(330,424),(312,408)]),SK['light'],lift=4,dome=5,r=9)

def ring():
    c=(231,444); a=ellipse(*c,33,33); b=ellipse(*c,21,21); p=np.concatenate([a,a[:1],b[:1],b[::-1]]); P(p,GOLD,lift=4,kind='foil',dome=3,r=5)

def build():
    backdrop(); back=T.snapshot(); T.A[:]=0
    hair_back(); ear_far()
    body(); mantle(); necklace()
    plait(PR2,[64,58,46,38],seed=1); bead(PR2,(882,622),66,42,BONE); bead(PR2,(918,768),70,44,BEADRED); bead(PR2,(926,952),50,46,GOLD,'foil'); tassel(PR2,40,54,1)
    plait(PR1,[92,100,98,88,70],seed=2); bead(PR1,(797,572),106,52,BLUE); bead(PR1,(812,756),96,54,GOLD,'foil'); bead(PR1,(798,934),100,50,BONE); bead(PR1,(774,1172),80,56,GOLD,'foil'); tassel(PR1,64,80,2)
    plait(PL2,[60,56,46,38],seed=3); bead(PL2,(166,612),60,44,BLUE); bead(PL2,(111,764),56,48,GOLD,'foil'); bead(PL2,(102,948),50,48,GOLD,'foil'); tassel(PL2,40,54,3)
    plait(PL1,[84,98,96,88,70],seed=5); bead(PL1,(264,574),100,54,GOLD,'foil'); bead(PL1,(228,734),104,48,BEADRED); bead(PL1,(244,926),98,48,BLUE); bead(PL1,(284,1132),78,56,GOLD,'foil'); tassel(PL1,62,74,4)
    face(); hair(); crown(); ear_near(); ring()
    return back

def output(d):
    back=build(); C,Z,A,G=T.snapshot(); occ=np.where(A>0,Z,back[1]); on=A>0
    im=T.light(C,occ,occ,G,on); bk=T.light(back[0],back[1],occ,back[3],np.ones_like(A))
    af=on.astype(np.float32); a=down(af,S); c=down(im*af[...,None],S)/np.maximum(a,1e-3)[...,None]
    Image.fromarray((np.dstack([np.clip(c,0,1),a])*255+.5).astype('u1'),'RGBA').save(d+'/final.png')
    Image.fromarray((np.clip(down(bk,S),0,1)*255+.5).astype('u1')).save(d+'/back.png')
if __name__=='__main__': output(os.path.dirname(os.path.abspath(__file__)))
