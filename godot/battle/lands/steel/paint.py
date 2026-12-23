# Paints every texture of the "Grim Steel" battlefield, from scratch (numpy, PIL). Run: python3 paint.py [name ...]
# Ground and prop textures share one packing: R,G = slope of the surface (-dh/du, -dh/dv, 0.5 is flat), B = height / shade, A = a number per piece.
import os, sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter as gf, map_coordinates
R=np.random.default_rng(5)
def fbm(n,lo,hi,beta=1.0,ax=1.0,ay=1.0,seed=None):
    r=np.random.default_rng(seed) if seed is not None else R
    f=np.fft.fft2(r.standard_normal((n,n))); k=np.fft.fftfreq(n)*n
    q=np.hypot(k[None,:]*ax,k[:,None]*ay); a=np.where((q>=lo)&(q<=hi),1/np.maximum(q,1e-6)**(1+beta*.5),0)
    x=np.fft.ifft2(f*a).real; return x/x.std()
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def u8(x): return (np.clip(x,0,1)*255+.5).astype(np.uint8)
def grad(h,k):
    return -(np.roll(h,-1,1)-np.roll(h,1,1))*.5*k, -(np.roll(h,-1,0)-np.roll(h,1,0))*.5*k
def save(name,h,shade,a,k):
    gx,gy=grad(h,k); Image.fromarray(np.dstack([u8(gx*.5+.5),u8(gy*.5+.5),u8(shade),u8(a)]),'RGBA').save(name+'.png'); print(name,abs(gx).mean())

def cobble():
    n=2048; U=12.8; px=n/U
    y,x=np.mgrid[0:n,0:n]/px
    wx=gf(fbm(n,1,14,1.2,seed=1),2)*.05; wy=gf(fbm(n,1,14,1.2,seed=2),2)*.05
    X=(x+wx)%U; Y=(y+wy)%U              # courses run across the road: one course = a strip along v (z)
    rows=18; r=np.random.default_rng(3)
    we=r.uniform(.8,1.2,rows); ce=np.concatenate([[0],np.cumsum(we)/we.sum()*U])
    row=np.clip(np.searchsorted(ce,X,side='right')-1,0,rows-1)
    d_edge=np.full((n,n),9.); ident=np.zeros((n,n)); tx=np.zeros((n,n)); ty=np.zeros((n,n)); loc=np.zeros((n,n,2))
    for i in range(rows):
        m=row==i; k=r.integers(11,15); w=r.uniform(.65,1.35,k); c=np.concatenate([[0],np.cumsum(w)/w.sum()*U]); off=r.uniform(0,U)
        yy=(Y[m]+off)%U; j=np.clip(np.searchsorted(c,yy,side='right')-1,0,k-1)
        ids=r.uniform(0,1,k); t1=r.normal(0,1,k); t2=r.normal(0,1,k); g=r.uniform(.0,.05,k)
        hx=(ce[i+1]-ce[i])/2; hy=(c[j+1]-c[j])/2
        lx=X[m]-(ce[i]+ce[i+1])/2; ly=yy-(c[j+1]+c[j])/2
        rad=.13+ids[j]*.08
        qx=abs(lx)-(hx-.018-g[j]*.7)+rad; qy=abs(ly)-(hy-.018-g[j]*.7)+rad
        d_edge[m]=-(np.hypot(np.maximum(qx,0),np.maximum(qy,0))+np.minimum(np.maximum(qx,qy),0)-rad)
        ident[m]=ids[j]; tx[m]=t1[j]*lx; ty[m]=t2[j]*ly
    d_edge+=gf(fbm(n,20,120,1.,seed=4),1)*.012
    top=ss(-.01,.13,d_edge)
    worn=fbm(n,6,60,1.4,seed=6)*.045+fbm(n,60,500,.8,seed=7)*.018
    h=top*(.8+.07*(tx+ty)+worn+.10*ss(.1,.4,d_edge))+(1-top)*(fbm(n,30,300,1,seed=8)*.03+.06)
    chip=ss(1.5,2.1,fbm(n,8,40,1.,seed=9)); h-=chip*top*.10
    h=gf(h,1.0)
    save('cobble',h,np.clip(h,0,1),ident,px*.11)

def yard():
    n=1024; U=10.4; px=n/U; y,x=(np.mgrid[0:n,0:n]+.5)/px-U/2
    x=x+gf(fbm(n,2,12,1.2,seed=11),2)*.04; y=y+gf(fbm(n,2,12,1.2,seed=12),2)*.04
    rr=np.hypot(x,y); an=np.arctan2(y,x)%(2*np.pi); r=np.random.default_rng(13)
    e=np.array([0,.9,1.6,2.35,3.0,3.75,4.35,5.05]); i=np.clip(np.searchsorted(e,rr,side='right')-1,0,6)
    d=np.zeros((n,n)); ident=np.zeros((n,n))
    for q in range(7):
        m=i==q; mid=(e[q]+e[q+1])/2; k=max(5,int(2*np.pi*mid/(1.0+.25*(q%2)))); w=r.uniform(.75,1.25,k); c=np.concatenate([[0],np.cumsum(w)/w.sum()*2*np.pi])
        a=(an[m]+q*1.3)%(2*np.pi); j=np.clip(np.searchsorted(c,a,side='right')-1,0,k-1); ids=r.uniform(0,1,k)
        qx=abs(rr[m]-mid)-(e[q+1]-e[q])/2+.04+.1; qy=abs(a-(c[j]+c[j+1])/2)*rr[m]-(c[j+1]-c[j])/2*rr[m]+.04+.1
        d[m]=-(np.hypot(np.maximum(qx,0),np.maximum(qy,0))+np.minimum(np.maximum(qx,qy),0)-.1); ident[m]=ids[j]
    top=ss(-.01,.11,d)*ss(5.1,5.0,rr)
    h=gf(top*(.8+fbm(n,6,60,1.4,seed=14)*.05+(ident-.5)*.12)+(1-top)*(.06+fbm(n,30,300,1,seed=15)*.03),.7)
    save('yard',h,np.clip(h,0,1),ident,px*.11)

def mud():
    n=1024; U=9.6; px=n/U; r=np.random.default_rng(21)
    h=fbm(n,2,60,1.6,seed=22)*.10+fbm(n,20,300,1.2,seed=23)*.022+fbm(n,3,60,1.3,ax=2.2,ay=.35,seed=24)*.06
    yy,xx=np.mgrid[-26:27,-26:27]/15.
    for i in range(170):          # hoof and boot prints pressed in, the mud pushed up behind them
        a=r.normal(0,.45)+(np.pi if r.random()<.4 else 0); ca,sa=np.cos(a),np.sin(a); u=xx*ca+yy*sa; w=-xx*sa+yy*ca
        if r.random()<.5: q=np.hypot(u*.85,w*1.25); s=-.10*np.exp(-(q/.62)**4)*ss(-.95,-.2,u)+.05*np.exp(-((u+.85)/.3)**2-(w/.5)**2)+.05*np.exp(-(q/.28)**2)
        else: s=-.09*np.exp(-(np.hypot((u-.38)/.55,w/.36))**4)-.09*np.exp(-(np.hypot((u+.62)/.3,w/.30))**4)+.035*np.exp(-((u-1.05)/.22)**2-(w/.4)**2)
        s=gf(s,1.2); cx,cy=r.integers(0,n,2); ix=(np.arange(-26,27)+cx)%n; iy=(np.arange(-26,27)+cy)%n; h[np.ix_(iy,ix)]+=s*r.uniform(.4,.9)
    peb=np.maximum(0,fbm(n,40,90,.2,seed=25)-2.3); h+=np.minimum(peb,.5)*.16
    h=gf(h,.9)
    save('mud',h,.5+h*1.3,ss(-2,2,fbm(n,3,40,1.2,seed=26)),px*.16)

def turf():
    n=1024; r=np.random.default_rng(31); S=Image.new('L',(n,n),46); T=Image.new('L',(n,n),110); D=ImageDraw.Draw(S); E=ImageDraw.Draw(T)
    flow=fbm(n,1,5,1.5,seed=32); dens=fbm(n,2,9,1.2,seed=33)
    for i in range(15000):
        x,y=r.uniform(0,n,2); f=flow[int(y),int(x)]
        if dens[int(y),int(x)]<r.uniform(-2.6,-.2): continue
        a=f*.9+r.normal(0,.55); L=r.uniform(16,46); c=r.normal(0,.5); v=int(np.clip(60+i/15000*110+r.normal(0,26),30,235)); t=int(r.uniform(20,235))
        pts=[]; px_,py=x,y
        for s in range(5): pts.append((px_,py)); px_+=np.cos(a+c*s/4)*L/4; py+=np.sin(a+c*s/4)*L/4
        for ox in (0,-n):
            for oy in (0,-n):
                q=[(p[0]+ox,p[1]+oy) for p in pts]; w=2 if r.random()<.7 else 3
                D.line(q,fill=v,width=w); E.line(q,fill=t,width=w)
    s=gf(np.asarray(S,float)/255,.7,mode='wrap'); s=s+.10*ss(-1,1,fbm(n,8,40,1,seed=34))-.05
    save('turf',s*.55+gf(s,6,mode='wrap')*.6,s*1.05,np.asarray(T,float)/255,9)

def noise():
    n=512; ch=[fbm(n,1,40,2.0,seed=41),fbm(n,3,60,1.8,seed=42),fbm(n,8,200,1.4,seed=43),fbm(n,1,6,1.5,seed=44)]
    Image.fromarray(np.dstack([u8(.5+c*.2) for c in ch]),'RGBA').save('noise.png')

def layers():                     # eight squares, 4 x 2, the layers of an array: 0 wood  1 bark  2 rock  3 cloth  4 metal  5 thatch  6 char  7 daub (plaster, hide)
    n=512
    g=fbm(n,2,200,1.2,ax=9,ay=.55,seed=51)   # grain along v... u across the plank, v along it
    g=fbm(n,2,240,1.1,ax=.55,ay=9,seed=51); y,x=np.mgrid[0:n,0:n]/n
    knots=ss(2.0,2.6,fbm(n,3,14,.8,seed=52)); crack=ss(1.6,2.1,fbm(n,3,160,.9,ax=.5,ay=14,seed=53))
    h=.55+g*.09-crack*.3-knots*.12; save('l0',gf(h,.5),h,.5+.18*fbm(n,2,20,1.2,seed=54),2.6)
    b=fbm(n,4,120,1.0,ax=.6,ay=3.2,seed=55); h=.5+np.sign(b)*np.minimum(abs(b)**.6,1.5)*.22; save('l1',gf(h,.9),h,.5+.2*fbm(n,3,30,1,seed=56),3.2)
    a=fbm(n,2,40,1.6,seed=57); c=fbm(n,20,250,.9,seed=58); vein=np.minimum(1,abs(fbm(n,2,30,1.3,seed=59))*5); h=.6+a*.10+c*.045-(1-vein)*.10
    save('l2',gf(h,.6),h,ss(-.4,1.6,fbm(n,3,50,1.2,seed=60)),3.4)
    w=(np.sin(x*2*np.pi*64)*np.sin(y*2*np.pi*64))*.05+fbm(n,1,8,1.2,ax=1,ay=.4,seed=61)*.05+fbm(n,30,250,.4,seed=62)*.05; h=.62+w-.12*ss(.6,2.2,fbm(n,2,24,1.4,seed=63))
    save('l3',gf(h,.5),h,ss(-1.5,1.8,fbm(n,2,60,1.2,seed=64)),2.0)
    sc=fbm(n,30,250,.3,ax=.3,ay=4,seed=65)*.03+fbm(n,30,250,.3,ax=3,ay=.4,seed=66)*.02; rust=ss(.2,1.3,fbm(n,3,80,1.2,seed=67)); h=.7+sc+fbm(n,2,20,1.2,seed=68)*.05-rust*.2+rust*fbm(n,40,250,.4,seed=69)*.05
    save('l4',gf(h,.5),h,rust,2.2)
    t=fbm(n,8,250,.5,ax=.5,ay=7,seed=70); h=.5+t*.14+.06*np.sin(y*2*np.pi*5)-.1*ss(1,2,fbm(n,3,14,1,seed=71)); save('l5',gf(h,.5),h,.5+.2*fbm(n,3,60,1,seed=72),3.4)
    r=np.random.default_rng(73); P=r.uniform(0,n,(260,2)); from scipy.spatial import cKDTree
    Q=np.concatenate([P+[i*n,j*n] for i in(-1,0,1) for j in(-1,0,1)]); k=cKDTree(Q*[1.0,.62]); yy,xx=np.mgrid[0:n,0:n]; dd,_=k.query(np.dstack([xx,yy])*[1.0,.62],k=2); e=dd[...,1]-dd[...,0]
    h=ss(0,7,e)*.55+.2+fbm(n,20,200,.8,seed=74)*.04; save('l6',gf(h,.8),h,ss(.9,1.9,fbm(n,2,30,1.2,seed=75)),3.4)
    h=.6+fbm(n,2,60,1.5,seed=76)*.08+fbm(n,60,250,.4,seed=77)*.02-.35*(1-np.minimum(1,abs(fbm(n,2,24,1.2,seed=78))*9)); save('l7',gf(h,.7),h,ss(0,1.6,fbm(n,2,30,1.3,seed=79)),2.6)
    W=Image.new('RGBA',(n*4,n*2))
    for i in range(8): W.paste(Image.open(f'l{i}.png'),(i%4*n,i//4*n)); os.remove(f'l{i}.png')
    W.save('layers.png')

def cards():                      # a pine bough and a bare twig spray, side by side: rgb = shade, tip light, 0; a = cut-out
    S=4; n=256*S; r=np.random.default_rng(81); I=Image.new('RGBA',(n*2,n),(70,60,0,0)); D=ImageDraw.Draw(I)
    def twig(x,y,a,L,w,depth):    # pine: stem from the left middle to the right, side shoots with needles
        m=max(3,int(L/(5*S)))
        for s in range(m):
            t=s/m; px,py=x+np.cos(a)*L*t,y+np.sin(a)*L*t
            for sd in(-1,1):
                for q in range(2):
                    b=a+sd*r.uniform(.5,1.05); l=S*r.uniform(9,17)*(1-.45*t); v=int(np.clip(r.normal(120+80*t,34),40,250))
                    D.line([(px,py),(px+np.cos(b)*l,py+np.sin(b)*l)],fill=(v,int(255*min(1,t+.1)),0,255),width=int(1.6*S))
            if depth and s%3==1:
                for sd in(-1,1): twig(px,py,a+sd*r.uniform(.55,.85),L*.52*(1-t*.75)+6*S,w*.6,depth-1)
        D.line([(x,y),(x+np.cos(a)*L,y+np.sin(a)*L)],fill=(46,20,0,255),width=max(S,int(w)))
    twig(3*S,n/2,0,n*.86,4*S,1)
    def bare(x,y,a,L,w,dp):
        px,py=x,y
        for s in range(5):
            a+=r.normal(0,.14); qx,qy=px+np.cos(a)*L/5,py+np.sin(a)*L/5; D.line([(px,py),(qx,qy)],fill=(int(r.uniform(90,150)),120,0,255),width=max(int(1.3*S),int(w*(1-s*.13)))); px,py=qx,qy
            if dp and s>0: bare(px,py,a+(1 if (s+dp)%2 else -1)*r.uniform(.4,.8),L*r.uniform(.42,.62),w*.55,dp-1)
    bare(n+3*S,n/2,0,n*.72,5*S,3); bare(n+3*S,n/2,-.35,n*.6,4*S,2); bare(n+3*S,n/2,.4,n*.6,4*S,2)
    a=np.asarray(I.resize((512,256),Image.LANCZOS)).copy(); Image.fromarray(a,'RGBA').save('cards.png')
for f in (sys.argv[1:] or ['cobble','yard','mud','turf','noise','layers','cards']): globals()[f]()
