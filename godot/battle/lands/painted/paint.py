# Paints this look's textures (numpy + PIL): python3 paint.py [stone earth grass brush leaves yard]. Everything tiles but leaves and yard.
import sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.spatial import cKDTree
from scipy import ndimage as nd
H=os.path.dirname(os.path.abspath(__file__)); R=np.random.default_rng(5)
def hexc(s): return np.array([int(s[i:i+2],16) for i in (1,3,5)],float)/255
def save(a,n): Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)).save(f'{H}/{n}'); print(n,a.shape)
def noise(h,w,f,oct=3,seed=0):          # tiling smooth noise 0..1, f: waves across the width
    r=np.random.default_rng(seed); out=np.zeros((h,w)); amp=1
    fy=np.fft.fftfreq(h)*h; fx=np.fft.fftfreq(w)*w; k=np.hypot(fy[:,None]*(w/h),fx[None])
    for o in range(oct):
        ff=f*2**o; s=np.fft.ifft2(np.fft.fft2(r.normal(size=(h,w)))*np.exp(-((k-ff)/(ff*.45))**2)).real
        out+=amp*s/s.std(); amp*=.5
    out=out/out.std(); return np.clip(.5+out*.2,0,1)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
# ---- bristly dabs, laid over a picture as a painter would: big ones first, each along the form ----
def dab(L,W,ang,rng):
    n=int(np.hypot(L,W)/2)+2; y,x=np.mgrid[-n:n+1,-n:n+1].astype(float); c,s=np.cos(ang),np.sin(ang)
    u=(x*c+y*s)/(L/2); v=(-x*s+y*c)/(W/2)
    v=v+.18*np.sin(u*2+rng.random()*6)
    br=np.interp(v,np.linspace(-1.3,1.3,14),rng.random(14))          # bristles run along the dab
    end=ss(1.0,.62,np.abs(u)+(.25*br)*(u>0)); side=ss(1.0,.72,np.abs(v))
    return np.clip(end*side*(.62+.5*br),0,1)
def repaint(img,layers,ang,seed=1,jit=.03,keep=.0):
    h,w=img.shape[:2]; rng=np.random.default_rng(seed); out=nd.gaussian_filter(img,(6,6,0),mode='wrap')
    for L,W,cover,alpha in layers:
        bank=[[dab(L*(.8+.4*rng.random()),W*(.8+.4*rng.random()),a/24*np.pi,rng) for _ in range(4)] for a in range(24)]
        src=nd.gaussian_filter(img,(W*.28,W*.28,0),mode='wrap')
        n=int(h*w*cover/(L*W)); ys=rng.integers(0,h,n); xs=rng.integers(0,w,n)
        a=ang[ys,xs]+rng.normal(0,.22,n); ai=np.round((a%np.pi)/np.pi*24).astype(int)%24
        cs=src[ys,xs]*(1+rng.normal(0,jit,(n,1)))+rng.normal(0,jit*.35,(n,3))
        for i in range(n):
            m=bank[ai[i]][rng.integers(4)]; k=m.shape[0]//2
            iy=np.arange(ys[i]-k,ys[i]+k+1)%h; ix=np.arange(xs[i]-k,xs[i]+k+1)%w; g=np.ix_(iy,ix)
            mm=(m*alpha)[...,None]; out[g]=out[g]*(1-mm)+cs[i]*mm
    return out*(1-keep)+img*keep
def grad_ang(v,s):                      # along the contours
    g=nd.gaussian_filter(v,s,mode='wrap'); gy=nd.sobel(g,0,mode='wrap'); gx=nd.sobel(g,1,mode='wrap'); return np.arctan2(gy,gx)+np.pi/2
LIGHT=np.array([-.62,-.62,.62])
def shade(hgt,k):
    gy=(np.roll(hgt,-1,0)-np.roll(hgt,1,0))*.5*k; gx=(np.roll(hgt,-1,1)-np.roll(hgt,1,1))*.5*k
    n=np.stack([-gx,-gy,np.ones_like(hgt)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True); return n@(LIGHT/np.linalg.norm(LIGHT))

SHADOW=hexc('#5b4a63'); INK=hexc('#352a36')
TONES=[hexc(c) for c in ('#b3a28a','#a89a8c','#b9a684','#a39684','#ab9d92','#b0a07c','#9d9488')]
def stones(h,w,P,sm,ids=None,crack=.35,seed=3):
    """bulging stones round the points P (tiling): colour, body (0 in the seams .. 1), nearest index"""
    rng=np.random.default_rng(seed); n=len(P)
    T=np.concatenate([P+[dy*h,dx*w] for dy in(-1,0,1) for dx in(-1,0,1)]); tree=cKDTree(T)
    y,x=np.mgrid[0:h,0:w].astype(float)
    wy=(noise(h,w,w/150,2,11)-.5)*34; wx=(noise(h,w,w/150,2,12)-.5)*34
    wy+=(noise(h,w,w/34,1,13)-.5)*7; wx+=(noise(h,w,w/34,1,14)-.5)*7
    q=np.stack([y+wy,x+wx],-1).reshape(-1,2); _,ix=tree.query(q,k=9)
    a=T[ix[:,0]]; acc=0
    for j in range(1,9):
        b=T[ix[:,j]]; ab=b-a; L=np.linalg.norm(ab,axis=1)+1e-6
        d=((a+b)/2-q)*ab; acc=acc+np.exp(-(d.sum(1)/L)/sm)
    d=(-sm*np.log(acc)).reshape(h,w); at=np.stack([y,x],-1)
    return d,[((ix[:,j]%n).reshape(h,w),T[ix[:,j]].reshape(h,w,2)-at) for j in (0,1)]        # this stone and the one across the nearest seam: index, way to its middle
def paint_stones(d,near,h,w,seed,gap=5.0,strokes=True,crackn=.5):
    rng=np.random.default_rng(seed); n=near.max()+1
    body=ss(gap,gap+3,d); dome=1-np.exp(-np.maximum(d-gap,0)/15.0)
    lump=noise(h,w,w/95,2,seed+1); chip=noise(h,w,w/26,2,seed+2)
    hg=dome*24+lump*8*ss(8,40,d)+chip*1.0*ss(6,20,d)
    tilt=(rng.normal(0,.05,(n,2)))[near]; lit=shade(hg,1.0)+tilt[...,0]
    base=np.array([TONES[rng.integers(len(TONES))]*(1+rng.normal(0,.045)) for _ in range(n)])[near]
    t=np.clip((lit-.30)/.55,0,1)[...,None]
    c=base*(.80+.24*t)*(1-ss(.52,.0,t))+ (base*.42+SHADOW*.42)*ss(.52,.0,t)
    c=c*(1+.10*(lump-.5)[...,None])+(hexc('#8c8a5c')-c)*(ss(.62,.8,noise(h,w,w/210,2,seed+5))*.30)[...,None]
    if strokes: c=repaint(c,[(54,22,2.2,.75),(30,11,2.2,.7),(16,6,1.4,.6)],grad_ang(hg,5),seed+3,.035)
    # cracks: an ink line with a lit lower lip
    im=Image.new('L',(w,h)); dr=ImageDraw.Draw(im)
    for i in range(int(n*crackn)):
        k=rng.integers(n); ys,xs=np.where(near[::8,::8]==k)
        if len(ys)==0: continue
        j=rng.integers(len(ys)); p=np.array([xs[j]*8.,ys[j]*8.]); a=rng.random()*6.28; pts=[tuple(p)]
        for _ in range(rng.integers(4,9)): a+=rng.normal(0,.55); p=p+np.array([np.cos(a),np.sin(a)])*rng.uniform(7,15); pts.append(tuple(p))
        dr.line(pts,fill=255,width=3,joint='curve')
    cr=nd.gaussian_filter(np.asarray(im,float)/255,.8,mode='wrap')*ss(gap,gap+6,d)
    c=c*(1-.55*cr[...,None])+INK*(.30*cr)[...,None]; c+=(np.roll(cr,(2,2),(0,1))*(1-cr)*.10)[...,None]
    # the bright painted rim on the lit side, the soft dark one on the other
    gy=nd.sobel(nd.gaussian_filter(d,3,mode='wrap'),0,mode='wrap'); gx=nd.sobel(nd.gaussian_filter(d,3,mode='wrap'),1,mode='wrap'); L=np.hypot(gx,gy)+1e-6
    face=(gx+gy)/L/1.414                                                  # +1: this rim looks to the upper left
    wob=noise(h,w,w/60,2,seed+7); wd=2.0+3.6*wob
    rim=np.exp(-((d-gap-5.5)/wd)**2)*ss(.12,.75,face)*ss(.25,.55,wob+.12)
    c=c+(hexc('#f3e4c4')-c)*(rim*.72)[...,None]
    low=np.exp(-((d-gap-3)/6.5)**2)*ss(.0,.8,-face); c=c+(SHADOW*.78-c)*(low*.55)[...,None]
    c=INK*(1-body)[...,None]+c*body[...,None]
    return c,body,hg
def relax(P,h,w,it):
    for _ in range(it):
        g=np.stack(np.mgrid[0:h:6,0:w:6],-1).reshape(-1,2).astype(float); T=np.concatenate([P+[a*h,b*w] for a in(-1,0,1) for b in(-1,0,1)]); _,ix=cKDTree(T).query(g)
        P=np.array([g[ix%len(P)==i].mean(0) if (ix==i+4*len(P)).sum()<8 else g[ix==i+4*len(P)].mean(0) for i in range(len(P))]); P%=[h,w]
    return P
def do_stone():                         # 20.48 x 10.24 units, 100 px a unit
    h,w=1024,2048; P=np.stack([R.random(62)*h,R.random(62)*w],1)
    S=np.array([1.35,1.0]); P=relax(P*S,h*1.35,w,5)/S                     # a little longer along the road
    d,two=stones(h,w,P,5.5); near=two[0][0]
    c,body,hg=paint_stones(d,near,h,w,21)
    save(np.dstack([c,np.clip((d-3)/48,0,1)]),'stone.png')                # a: how far in from the seam
    luck=R.random(len(P))
    for (i,off),f in zip(two,('stone_id.png','stone_id2.png')):            # where the stone's middle is (x, z: 0.5 is here, 4.8 units across), its luck
        save(np.dstack([np.clip(off[...,1]/480+.5,0,1),np.clip(off[...,0]/480+.5,0,1),luck[i]])[::2,::2],f)
def do_yard():                          # the ring of set stones under a tower: 11 units across
    n=1100; y,x=np.mgrid[0:n,0:n].astype(float); r=np.hypot(x-n/2,y-n/2)/100; a=np.arctan2(y-n/2,x-n/2)
    a=a+(noise(n,n,9,2,3)-.5)*.10; r=r+(noise(n,n,11,2,4)-.5)*.16
    rings=[2.0,2.75,3.5,4.25,4.95]; cnt=[13,17,21,25]; d=np.full((n,n),-9.); near=np.zeros((n,n),int); k=0
    for i in range(4):
        off=R.random(); m=(r>=rings[i])&(r<rings[i+1]); u=(a/(2*np.pi)+.5)*cnt[i]+off; f=u%1; id=np.floor(u).astype(int)%cnt[i]
        wd=2*np.pi*(rings[i]+rings[i+1])/2/cnt[i]
        q=np.stack([r-rings[i],rings[i+1]-r,f*wd,(1-f)*wd],-1)*100; dd=-6*np.log(np.exp(-q/6).sum(-1)); d[m]=dd[m]; near[m]=(id+k)[m]; k+=cnt[i]
    d[r<2.0]=60; near[r<2.0]=k
    c,body,_=paint_stones(d,near,n,n,33,gap=3.5,crackn=.3)
    keep=np.append(R.random(k)<np.concatenate([[1.0]*cnt[0],[.97]*cnt[1],[.86]*cnt[2],[.5]*cnt[3]]),True)[near]
    save(np.dstack([c,np.clip((d-1)/14,0,1)*keep]),'yard.png')
def do_earth():                         # 10.24 units
    n=1024; big=noise(n,n,3,3,41); mid=noise(n,n,9,3,42); y,x=np.mgrid[0:n,0:n]/n
    warp=(noise(n,n,2,2,43)-.5)*.10; rut=np.zeros((n,n))
    for c0,wd in((.18,.030),(.40,.036),(.66,.030),(.86,.036)):
        dd=np.abs((y+warp-c0+.5)%1-.5); rut+=np.exp(-(dd/wd)**2)*(.5+.5*noise(n,n,3,2,int(c0*100)))
    hg=big*30+mid*11-rut*9; lit=np.clip((shade(hg,.9)-.45)/.35,0,1)
    a,b,c=hexc('#8f7460'),hexc('#b1967a'),hexc('#c9af8c'); t=np.clip(lit*.75+(big-.5)*.6+.12,0,1)[...,None]
    col=a*(1-ss(0,.5,t))+b*ss(0,.5,t); col=col+(c-col)*ss(.55,1,t)
    col=repaint(col,[(90,26,2.4,.8),(52,14,2.2,.7),(28,7,1.0,.55)],(noise(n,n,2,2,44)-.5)*1.1,7,.028)
    im=Image.new('RGBA',(n,n)); dr=ImageDraw.Draw(im); rng=np.random.default_rng(8)
    for _ in range(46):                                                   # a few half-buried pebbles
        px,py=rng.integers(20,n-20,2); s=rng.uniform(4,12); q=s*rng.uniform(.6,.9)
        dr.ellipse([px-s+2,py-q+3,px+s+3,py+q+4],fill=(92,70,74,190)); dr.ellipse([px-s,py-q,px+s,py+q],fill=(158,138,116,255)); dr.ellipse([px-s*.75,py-q*.8,px+s*.35,py+q*.2],fill=(205,186,152,255))
    im=np.asarray(im.filter(ImageFilter.GaussianBlur(.9)),float)/255; col=col*(1-im[...,3:]*.8)+im[...,:3]*im[...,3:]*.8
    save(np.dstack([col,np.clip(.5+(hg-hg.mean())/40,0,1)]),'earth.png')  # a: height, for the blend with stone and grass
def do_grass():                         # 12 units: r blades light to dark, g broad dabs, b tips
    n=1024; S=2; rng=np.random.default_rng(9); im=Image.new('RGB',(n*S,n*S),(92,120,0)); dr=ImageDraw.Draw(im); N=n*S
    sway=noise(n,n,3,2,51); tone=noise(n,n,5,3,52)
    P=rng.random((3400,2))*N; P=P[np.argsort(P[:,1])]
    P=np.concatenate([P,P[P[:,1]<160*1.0]+[0,N]])
    for px,py in P:
        gy,gx=int(py/S)%n,int(px/S)%n; v=tone[gy,gx]; lean=(sway[gy,gx]-.5)*1.5+rng.normal(0,.1); L=rng.uniform(40,80)*S*.62; k=rng.integers(3,6)
        for j in rng.permutation(k):
            f=(j-(k-1)/2)/k; a=lean+f*1.5; l=L*(1-.5*abs(f))*rng.uniform(.8,1.1); wd=rng.uniform(6.5,10.5)*S*.62
            bx=px+f*wd*3.2; tx=bx+np.sin(a)*l; ty=py-np.cos(a)*l; mx=bx+np.sin(a*.5)*l*.55; my=py-np.cos(a*.5)*l*.55
            c=np.clip(.30+.40*(v-.3)+rng.normal(0,.045)+.05*(1-abs(f)),0,1); g=int(255*(.35+.3*rng.random()))
            for ox in ((0,N) if px<150 else (0,-N) if px>N-150 else (0,)):
                dr.polygon([(bx-wd/2+ox,py),(mx-wd*.55+ox,my),(tx+ox,ty),(mx+wd*.5+ox,my),(bx+wd/2+ox,py)],fill=(int(c*255*.80),g,20))
                dr.polygon([(mx-wd*.30+ox,my),(tx+ox,ty),(mx+wd*.42+ox,my)],fill=(int(min(1,c*1.22+.04)*255),g,200))
    a=np.asarray(im.resize((n,n),Image.LANCZOS),float)/255
    a[...,1]=noise(n,n,4,3,53); ang=np.full((n,n),np.pi/2)+(sway-.5)*1.4
    a=repaint(a,[(26,9,.9,.45)],ang,4,.03,keep=.45); save(a,'grass.png')
def do_brush():                         # 6 units or so: r strokes along x, g round dabs, b fine bristle
    n=1024; f=[]
    for k,(fr,ly,an) in enumerate((((7,3),[(120,30,2.5,.85),(70,16,2.5,.8),(36,8,1.,.6)],0.0),((8,3),[(56,34,2.5,.85),(36,20,2.5,.8)],None),((22,2),[(60,7,3,.8)],0.0))):
        s=noise(n,n,*fr,seed=60+k); s=np.clip(.5+(s-.5)*1.5,0,1); a=grad_ang(s,8) if an is None else np.full((n,n),an)+(noise(n,n,3,2,70+k)-.5)*.9
        o=repaint(np.dstack([s]*3),ly,a,80+k,.16)[...,0]; lo,hi=np.percentile(o,[1,99]); f.append(np.clip((o-lo)/(hi-lo),0,1))
    save(np.dstack(f),'brush.png')
def leaf(dr,x,y,a,L,W,v,S):             # one fat leaf: body, lit half, rib
    t=np.linspace(0,1,9); c,s=np.cos(a),np.sin(a); prof=np.sin(np.pi*t**.9)**.62*W
    up=[(x+c*L*u-s*p,y+s*L*u+c*p) for u,p in zip(t,prof)]; dn=[(x+c*L*u+s*p,y+s*L*u-c*p) for u,p in zip(t,prof)]
    mid=[(x+c*L*u,y+s*L*u) for u in t]; lit=up if (-s*-.7+c*-.7)>0 else dn; g=lambda q:int(np.clip(q,0,1)*255)
    o=1.12; out=[(x+(p[0]-x)*o,y+(p[1]-y)*o) for p in up+dn[::-1]]
    dr.polygon(out,fill=(g(v*.55),)*3+(255,)); dr.polygon(up+dn[::-1],fill=(g(v),)*3+(255,)); dr.polygon(lit+mid[::-1],fill=(g(v*1.22+.03),)*3+(255,)); dr.line(mid,fill=(g(v*.75),)*3+(255,),width=max(1,int(S*1.4)))
def do_leaves():                        # 2 x 2 sprays, 512 px each: round, round, pointed, fern/ivy
    n=512; S=2; N=n*S; out=np.zeros((n*2,n*2,4)); rng=np.random.default_rng(12)
    for q in range(4):
        im=Image.new('RGBA',(N,N),(60,60,60,0)); dr=ImageDraw.Draw(im); r0=[.33,.33,.34,.33][q]
        for ring,(rad,cnt,v0) in enumerate([(r0,10,.40),(r0*.62,7,.60),(r0*.22,4,.80)]):
            o=rng.random()*6.28
            for i in range(cnt):
                a=o+i/cnt*6.283+rng.normal(0,.16); rr=rad*rng.uniform(.75,1.0)*N*.82; L=N*rng.uniform(.25,.31)*(1.15 if q==2 else 1); W=L*(.44 if q<2 else .27 if q==2 else .36)
                x=N/2+np.cos(a)*rr*.86; y=N/2+np.sin(a)*rr*.86
                v=v0*(1-.20*np.sin(a))*(1-.10*np.cos(a))+rng.normal(0,.05); leaf(dr,x,y,a+rng.normal(0,.4),L,W,v,S)
        a=np.asarray(im.resize((n,n),Image.LANCZOS),float)/255; al=a[...,3]; m=al>.4
        ix=nd.distance_transform_edt(~m,return_distances=False,return_indices=True); a[...,:3]=a[...,:3][ix[0],ix[1]]
        out[(q//2)*n:(q//2+1)*n,(q%2)*n:(q%2+1)*n]=a
    save(out,'leaves.png')
for k in (sys.argv[1:] or ['stone','earth','grass','brush','leaves','yard']): globals()['do_'+k]()
