"""Small drawing kit used by storybook.py / woodcut.py: smooth curves through hand-placed points, brush/pen/gouge strokes of varying width,
filled shapes, plait maker. Everything is drawn SS times larger and scaled down. Needs numpy, scipy, opencv only."""
import numpy as np, cv2
from scipy import ndimage as nd
W,H,SS=1024,1280,3
SH=4  # sub-pixel bits for cv2

def curve(pts,closed=False,step=1.5):
    """Smooth curve through points (centripetal Catmull-Rom). A point written (x,y,1) is a hard corner."""
    P=[tuple(p) for p in pts]; cor=[i for i,p in enumerate(P) if len(p)>2 and p[2]]; X=np.array([p[:2] for p in P],float)
    if closed:
        if cor:
            r=cor[0]; X=np.roll(X,-r,0); cor=[c-r for c in cor]; X=np.vstack([X,X[:1]]); cor=cor+[len(X)-1]; closed=False
        else:
            return _cr(np.vstack([X[-1:],X,X[:2]]),step)
    cuts=sorted(set([0]+cor+[len(X)-1])); out=[]
    for a,b in zip(cuts[:-1],cuts[1:]):
        Q=X[a:b+1]
        if len(Q)==2: n=max(2,int(np.hypot(*(Q[1]-Q[0]))/step)); s=np.linspace(0,1,n+1)[:,None]; out.append((Q[0]*(1-s)+Q[1]*s)[:-1]); continue
        E0=2*Q[0]-Q[1]; E1=2*Q[-1]-Q[-2]
        # reflect the neighbour's bend so that the ends stay round
        out.append(_cr(np.vstack([E0,Q,E1]),step)[:-1])
    out.append(X[cuts[-1]:cuts[-1]+1]); return np.vstack(out)
def _cr(P,step):
    out=[]
    for i in range(1,len(P)-2):
        p0,p1,p2,p3=P[i-1:i+3]; d=lambda a,b:max(np.hypot(*(b-a))**.5,1e-3)
        t0=0;t1=t0+d(p0,p1);t2=t1+d(p1,p2);t3=t2+d(p2,p3); n=max(2,int(np.hypot(*(p2-p1))/step)); t=np.linspace(t1,t2,n,endpoint=False)[:,None]
        A1=(t1-t)/(t1-t0)*p0+(t-t0)/(t1-t0)*p1; A2=(t2-t)/(t2-t1)*p1+(t-t1)/(t2-t1)*p2; A3=(t3-t)/(t3-t2)*p2+(t-t2)/(t3-t2)*p3
        B1=(t2-t)/(t2-t0)*A1+(t-t0)/(t2-t0)*A2; B2=(t3-t)/(t3-t1)*A2+(t-t1)/(t3-t1)*A3; out.append((t2-t)/(t2-t1)*B1+(t-t1)/(t2-t1)*B2)
    out.append(P[-2:-1]); return np.vstack(out)
def even(C,step=2.):
    """same curve with even spacing"""
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(C,axis=0).T))]; n=max(2,int(s[-1]/step)+1); q=np.linspace(0,s[-1],n)
    return np.c_[np.interp(q,s,C[:,0]),np.interp(q,s,C[:,1])]
def normals(C):
    t=np.gradient(C,axis=0); t/=np.maximum(np.hypot(*t.T),1e-6)[:,None]; return np.c_[-t[:,1],t[:,0]],t
def at(C,t):
    i=np.clip(np.asarray(t)*(len(C)-1),0,len(C)-1); j=np.arange(len(C)); return np.stack([np.interp(i,j,C[:,0]),np.interp(i,j,C[:,1])],-1)
def blank(): return np.zeros((H*SS,W*SS),np.uint8)
def _q(P): return np.round((np.asarray(P)*SS+SS/2-.5)*(1<<SH)).astype(np.int32)
def fill(M,pts,v=255,raw=False,closed=True):
    C=pts if raw else curve(pts,closed); cv2.fillPoly(M,[_q(C)],int(v),shift=SH); return M
def stroke(M,C,w,v=255):
    """C: dense points, w: widths (one per point, px). v may be one value or one per point (pressure)."""
    C=np.asarray(C); w=np.broadcast_to(np.asarray(w,float),(len(C),)); N,_=normals(C); a=_q(C+N*w[:,None]/2); b=_q(C-N*w[:,None]/2); c=_q(C); r=(w/2*SS*(1<<SH)).astype(int)
    v=np.broadcast_to(np.asarray(v),(len(C),)).astype(int)
    x0,y0=np.maximum((C.min(0)-w.max()-2)*SS,0).astype(int); x1,y1=np.minimum((C.max(0)+w.max()+2)*SS,[W*SS,H*SS]).astype(int)
    if x1<=x0 or y1<=y0: return M
    L=np.zeros((y1-y0,x1-x0),np.uint8); o=np.array([x0,y0])<<SH; a=a-o;b=b-o;c=c-o
    for i in range(len(C)-1):
        if w[i]+w[i+1]<.12: continue
        cv2.fillConvexPoly(L,np.array([a[i],a[i+1],b[i+1],b[i]]),int(v[i]),shift=SH)
        if w[i]>1.2 : cv2.circle(L,tuple(int(q) for q in c[i]),int(r[i]),int(v[i]),-1,shift=SH)
    M[y0:y1,x0:x1]=np.maximum(M[y0:y1,x0:x1],L); return M
def small(M): return cv2.resize(M,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)/255
def noise(rng,s,shape=(H,W),oct=1):
    """smooth noise, about -1..1, feature size s px; repeats at the borders, so it can be rolled without a seam"""
    out=0;amp=1
    for o in range(oct):
        h=max(3,round(shape[0]/s)); w=max(3,round(shape[1]/s)); a=np.pad(rng.standard_normal((h,w)).astype('f4'),3,mode='wrap')
        y,x=np.mgrid[:shape[0],:shape[1]].astype('f4'); out=out+amp*cv2.remap(a,x/shape[1]*w+3,y/shape[0]*h+3,cv2.INTER_CUBIC); amp*=.5; s=s/2
    return out/1.6
def plait(C,hw,n,rng,ph=0,s0=1,loose=1.):
    """Lobes of a hand-plaited three-strand braid along curve C, no two alike. hw: half width (number or f(t)). loose: how unevenly it is plaited.
    Returns [(outline, spine)] in painting order. outline: closed dense curve; spine: points from the outer head to the tucked tail."""
    C=even(np.asarray(C),1.); L=len(C); N,T=normals(C); f=np.vectorize(hw if callable(hw) else (lambda t:hw)); out=[]
    k=rng.uniform(1-.22*loose,1+.22*loose,n); st=np.r_[0,np.cumsum(k)]/k.sum()   # lobes of uneven length
    def P(u,v):
        i=np.clip(u,0,1)*(L-1); j=np.arange(L); g=lambda A:np.stack([np.interp(i,j,A[:,0]),np.interp(i,j,A[:,1])],-1); ov=(u-np.clip(u,0,1))*L
        return g(C)+g(N)*(v*f(np.clip(u,0,1)))[...,None]+g(T)*np.asarray(ov)[...,None]
    for k in range(n):
        s=s0*(1 if k%2 else -1); du=st[k+1]-st[k]; u0=st[k]+ph*du-du*.55; b=1+rng.normal()*.13*loose; j=lambda a:rng.normal(size=11)*a*loose
        U=(np.array([.0,.12,.55,1.15,1.75,2.15,2.35,1.9,1.35,.75,.3])+j(.05))*du+u0; V=(np.array([.30,.66,.96,1.0,.74,.30,-.18,-.22,-.12,.02,.12])*np.r_[1,b,b,b,b,1,1,1,1,1,1]+j(.035))*s
        out.append((curve(P(U,V),True),P(np.linspace(.15,2.2,12)*du+u0,np.interp(np.linspace(0,1,12),[0,.35,.7,1],[.42,.56,.38,-.12])*s*b)))
    return out
