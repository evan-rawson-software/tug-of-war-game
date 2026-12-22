# the painted sky: cool on the blue side, burning on the red side, light breaking through in the middle
import numpy as np,sys
from PIL import Image
from scipy.ndimage import gaussian_filter,zoom
W,H=int(sys.argv[2]),int(sys.argv[3]); rng=np.random.default_rng(11)
def fbm(w,h,sx,sy,o=6,seed=0):
    r=np.random.default_rng(seed); out=np.zeros((h,w));a=1;t=0
    for i in range(o):
        gx,gy=int(sx*2**i)+3,int(sy*2**i)+3; g=r.random((gy,gx)); z=zoom(g,(h/(gy-2),w/(gx-2)),order=3,mode='nearest')[:h,:w]; out+=a*z;t+=a;a*=.52
    return out/t
h=lambda s:np.array([int(s[i:i+2],16) for i in(0,2,4)])/255.
y=np.linspace(0,1,H)[:,None]; x=np.linspace(0,1,W)[None,:]; X=np.repeat(x,H,0);Y=np.repeat(y,W,1)
def ramp(t,st):
    out=np.zeros(t.shape+(3,))
    for k in range(3): out[...,k]=np.interp(t,[s[0] for s in st],[h(s[1])[k] for s in st])
    return out
L=ramp(Y,[(0,'0d1a3c'),(.35,'20407a'),(.58,'5f8dbd'),(.75,'ffe0a0')]); R=ramp(Y,[(0,'2a0d1c'),(.35,'7a2420'),(.58,'d9602c'),(.75,'ffd68a')])
m=1/(1+np.exp(-(X-.5+.10*(fbm(W,H,3,2,4,2)-.5))*9)); sky=L*(1-m)[...,None]+R*m[...,None]
g=np.exp(-(((X-.5)/.20)**2+((Y-.63)/.30)**2)); sky+=g[...,None]*h('ffc466')*.42
# clouds: heaps of puffs, lit from the low sun in the middle, cool or burning by side
wn=fbm(W,H,26,14,4,9)-.5; wn2=fbm(W,H,26,14,4,10)-.5
def cloud(cx,cy,w,hh,seed,tone=1.):
    global sky
    r=np.random.default_rng(seed); Z=np.full((H,W),-1e9); cx*=W;cy*=H;w*=W;hh*=H
    for i in range(int(90+w/W*260)):
        u=r.normal(0,.42); u=np.clip(u,-1,1); env=(1-u*u)**.8; v=r.random()**1.4*env
        rad=hh*(.16+.26*r.random())*(.45+.75*env)*(1-.45*v); px=cx+u*w/2; py=cy-v*hh*.85
        x0,x1=int(max(0,px-rad*1.4)),int(min(W,px+rad*1.4)); y0,y1=int(max(0,py-rad*1.4)),int(min(H,py+rad*1.4))
        if x1<=x0 or y1<=y0: continue
        yy,xx=np.mgrid[y0:y1,x0:x1]; dx=xx-px+wn[y0:y1,x0:x1]*rad*.55; dy=(yy-py+wn2[y0:y1,x0:x1]*rad*.55)*1.12; q=rad*rad-dx*dx-dy*dy
        Z[y0:y1,x0:x1]=np.maximum(Z[y0:y1,x0:x1],np.where(q>0,np.sqrt(np.maximum(q,0))+r.random()*rad*.5,-1e9))
    M=(Z>-1e8).astype(float); bs=max(1,H/900); Zf=np.where(M>0,Z,0); Zf=.75*gaussian_filter(Zf,bs*6.5)+.25*gaussian_filter(Zf,bs*2.6)
    gy,gx=np.gradient(Zf); nl=np.sqrt(gx*gx+gy*gy+1); nx,ny,nz=-gx/nl,-gy/nl,1/nl
    lx,ly=(.5*W-X*W),(.72*H-Y*H); ll=np.sqrt(lx*lx+ly*ly)+1; dif=np.clip((nx*lx/ll+ny*ly/ll)*.85+nz*.12,0,1); top=np.clip(-ny*.8+nz*.2,0,1)
    near=np.exp(-((X-.5)/.26)**2)[...,None]; side=ramp(X,[(0,'16264f'),(.42,'3b3d62'),(.58,'5e2f40'),(1,'3a0f1b')]); lit=ramp(X,[(0,'9cc4f2'),(.36,'ffe9bd'),(.64,'ffcf86'),(1,'ff7a42')]); amb=ramp(X,[(0,'4d74b8'),(.5,'a98a92'),(1,'9c3a34')])
    dif=gaussian_filter(np.clip(dif*1.75,0,1.25),bs*1.5); col=side*.80+amb*top[...,None]*.55+lit*(dif**1.3)[...,None]*(1.0+.35*near)
    al=gaussian_filter(M,bs*4.5)**1.25*np.clip((cy+hh*.12-Y*H)/(hh*.35)+.35,0,1); sky=sky*(1-al[...,None]*tone)+np.clip(col,0,1.1)*al[...,None]*tone
for c in [(.10,.60,.34,.20,21,.75),(.90,.60,.36,.22,22,.8),(.33,.50,.20,.10,23,.6),(.68,.49,.22,.11,24,.6),(.04,.40,.34,.26,25,.95),(.97,.38,.36,.28,26,.95),(.27,.27,.30,.17,27,.9),(.76,.25,.32,.18,28,.92),(.12,.12,.44,.20,29,1),(.90,.11,.42,.20,30,1)]: cloud(*c)
# rays from the sun
ang=np.arctan2((Y-.70)*H,(X-.5)*W); ry=np.interp(ang,np.linspace(-np.pi,0,400),gaussian_filter(np.random.default_rng(4).random(400),2.2)); ry=np.clip((ry-.47)*9,0,1)
rad=np.sqrt(((X-.5)*W/H)**2+(Y-.70)**2); sky+=(ry*np.exp(-rad/.42)*np.clip((.7-Y)*6,0,1))[...,None]*h('ffdf9c')*.20
sky*= (1-.55*np.clip(Y*-1.6+.55,0,1))[...,None]
Image.fromarray((np.clip(sky,0,1)*255).astype('uint8')).save(sys.argv[1])
