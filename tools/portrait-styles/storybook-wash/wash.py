"""Transparent watercolour: paper with tooth, washes whose pigment runs to the rim, pools at the foot of the wash, settles in the grain and blooms.
Washes multiply (glaze) over each other; a wash can carry several pigments that run together (drops)."""
from pen import *
rng=np.random.default_rng(7)
PAPER=np.array([.985,.963,.912],'f4')
def _n(a): return (a-a.mean())/a.std()
_g=lambda s:_n(nd.gaussian_filter(rng.standard_normal((H,W)).astype('f4'),s,mode='wrap'))
TOOTH=np.clip(_n(_g(1.1)+.9*_g(2.6)+.25*_g(6)),-2.2,2.2); FINE=_n(_g(.9)+.5*_g(2.))
N40x,N40y,N10x,N10y=[noise(rng,s) for s in(38,38,9,9)]
FLOW=noise(rng,150,oct=3); FLOW2=noise(rng,60,oct=3); PATCH=noise(rng,26,oct=2); CAUL=noise(rng,24,oct=4); YY,XX=np.mgrid[:H,:W].astype('f4')
class Sheet:
    def __init__(s): s.rgb=np.ones((H,W,3),'f4')*PAPER*(1+.007*TOOTH[...,None])
def mask(*shapes,raw=False):
    M=blank()
    for p in shapes: fill(M,p,raw=raw)
    return small(M)
def wash(S,m,T,d=.6,rim=.7,gran=.07,var=.25,amp=1.,fine=None,soft=0,blobs=(),drops=(),blooms=(),keep=None,pool=.35,fade=None,dry=0,thin=None,seed=0,rimw=1.5):
    """Lay one wash.  m: mask 0..1.  T: what one full coat leaves of white.  d: density.  rim: hard dark edge where the water dried.  pool: pigment gathered at the lower edge.
    blobs (x,y,radius,+/-density): more or less of the same colour.  drops (T,x,y,radius,density): another pigment dropped in wet, runs into the first.
    blooms (x,y,r): back-runs.  keep: paper left white.  fade (x0,y0,x1,y1): full strength at the first point, washed out with clean water at the second.
    thin: map 0..1, the colour let down with water.  dry: 0..1 dry brush, the paper's tooth shows.  amp, fine: how far the edge wanders.  soft: blur of the edge (wet in wet)."""
    seed=seed or int(rng.integers(1,99)); ys,xs=np.where(m>.004)
    if not len(ys): return
    p=30+int(4*soft); y0,y1,x0,x1=max(0,ys.min()-p),min(H,ys.max()+p),max(0,xs.min()-p),min(W,xs.max()+p); b=np.s_[y0:y1,x0:x1]; X,Y=XX[b],YY[b]
    r=lambda a,k:a.take(np.arange(y0,y1)-seed*k,0,mode='wrap').take(np.arange(x0,x1)-(seed*97+k),1,mode='wrap')
    fine=amp if fine is None else fine
    if amp or fine: m=cv2.remap(m,X+2.*amp*r(N40x,137)+.8*fine*r(N10x,137),Y+2.*amp*r(N40y,137)+.8*fine*r(N10y,137),cv2.INTER_LINEAR)
    else: m=m[b].copy()
    if keep is not None: m=m*(1-keep[b])
    if soft: m=cv2.GaussianBlur(m,(0,0),soft)
    D=np.full(m.shape,d,'f4'); f1,f2,pa=r(FLOW2,31),r(FLOW2,57),r(PATCH,11)
    for x,y,R_,a in blobs: D+=a*np.exp(-(((X-x+.35*R_*f1)**2+(Y-y+.35*R_*f2)**2)/(R_*R_)))
    D=np.maximum(D,0); ab=[]; tot=0
    for Tk,x,y,R_,a in drops:
        q=np.hypot(X-x+.5*R_*f1+.12*R_*pa,Y-y+.5*R_*f2)/R_; g=a*np.clip(1.25-q,0,1)**1.2; ab.append((Tk,g)); tot=tot+g
    if ab: D=D*np.clip(1-.55*tot,.25,1)
    M=1+var*r(FLOW,53)+var*.5*r(FLOW2,71)
    if rim:
        dist=cv2.distanceTransform((m>.5).astype(np.uint8),cv2.DIST_L2,5); k=np.clip(.6+.9*r(FLOW2,19),0,1.7); e=np.exp(-dist/rimw)+.22*np.exp(-dist/8)
        M+=rim*e*k*np.exp(-soft/2.)
    if pool:
        up=np.zeros_like(m); up[:-16]=m[16:]; M+=pool*np.clip(1-cv2.GaussianBlur(up,(0,0),8),0,1)*np.clip(.8+.7*r(FLOW2,41),0,1.6)
    for x,y,R_ in blooms:
        q=np.hypot(X-x,Y-y)/R_*(1+.20*r(CAUL,3)+.10*f1); M*=1-.50*np.clip((1-q)*7,0,1)*(.45+.55*np.clip(q,0,1)); M+=.55*np.exp(-np.abs(q-1.02)*R_/1.7)*(q>1)*np.clip(.8+pa,0,1.4)
    M*=np.clip(1-gran*r(TOOTH,0 if gran<.0 else 1)*(1+.5*pa),.3,2.)
    if fade: ax,ay,bx,by=fade; dx,dy=bx-ax,by-ay; t=((X-ax)*dx+(Y-ay)*dy)/(dx*dx+dy*dy)+.07*f1; t=np.clip(1-t,0,1); m=m*t*t*(3-2*t)
    if dry: m=m*np.clip((r(FINE,1)+.7*pa+2.6-3.6*dry)*.9,0,1)
    if thin is not None: M=M*thin[b]
    M=np.maximum(M,0)*m; A=(D*M)[...,None]*np.log(np.array(T,'f4'))
    for Tk,g in ab: A=A+(g*M)[...,None]*np.log(np.array(Tk,'f4'))
    S.rgb[b]*=np.exp(A)
def gouache(S,m,c,a=1.): S.rgb[:]=S.rgb*(1-(m*a)[...,None])+np.array(c,'f4')*(m*a)[...,None]
class Pen:
    """Dip pen: a stroke carries a pressure (thick and thin); light pressure only catches the tooth of the paper, so the line breaks."""
    def __init__(s,seed=3): s.M=blank(); s.rng=np.random.default_rng(seed)
    def line(s,p,w=3,pr=(.4,1,.4),raw=False,wob=.6,twice=0,lift=0):
        """w: width at full pressure.  pr: pressure along the line.  twice: the line is searched for again beside itself.  lift: chance that the nib leaves the paper once."""
        C=even(np.asarray(p,float) if raw else curve(p),2.)
        if len(C)<4: return
        for k in range(1+twice):
            R=s.rng; n=len(C); t=np.linspace(0,1,n); a=R.uniform(0,6.3,5); L=t*n*2
            D=np.c_[np.sin(L/41+a[0])+.5*np.sin(L/15+a[1]),np.sin(L/37+a[2])+.5*np.sin(L/13+a[3])]*(wob*(1+1.6*k))*np.minimum(1,np.minimum(L,L[::-1]+.0)/16)[:,None]
            q=np.interp(t,np.linspace(0,1,len(pr)),pr)*(1+.28*np.sin(L/33+a[1])+.16*np.sin(L/12+a[2])+.06*np.sin(L/5+a[4])); q=q*(.45 if k else 1)
            if R.random()<lift: q=q-1.1*np.exp(-((t-R.uniform(.25,.75))*n*2/R.uniform(5,12))**2)
            q=np.clip(q,0,1.25); stroke(s.M,C+D,np.maximum(w*(.10+.90*q),.35)*(q>.02),np.clip(95+185*q,30,255))
    def erase(s,*shapes,raw=False):
        h=blank()
        for p in shapes: fill(h,p,raw=raw)
        s.M[h>127]=0
    def ink(s,S,col=(.20,.11,.09),a=.94):
        m=small(s.M); cov=np.clip((m*2.0-.46-.26*TOOTH-.18*PATCH)/.45,0,1)*np.minimum(1,m*1.7); cov=cov*a*(.90+.10*np.clip(PATCH,-1,1)); S.rgb[:]=S.rgb*(1-cov[...,None])+np.array(col,'f4')*cov[...,None]*(.55+.45*S.rgb); return cov
    def white(s,S,col=(.95,.93,.90),a=.85):
        """the same nib with body white: silver hairs over the dark"""
        m=small(s.M); cov=np.clip((m*1.8-.35-.25*TOOTH)/.5,0,1)*np.minimum(1,m*1.5)*a; S.rgb[:]=S.rgb*(1-cov[...,None])+np.array(col,'f4')*cov[...,None]
