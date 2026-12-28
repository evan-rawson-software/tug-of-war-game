"""Small shape library: smooth closed curves, tapered ribbons, plait lobes, fringes. All coordinates are canvas pixels (1024 x 1280).
A point is (x, y) or (x, y, 1) for a sharp corner."""
import numpy as np, cv2

def curve(pts, closed=True, step=2.0):
    """smooth curve through the points (Hermite; corners stay sharp) -> (n,2) array"""
    P=np.array([p[:2] for p in pts],float); K=np.array([len(p)>2 and p[2]==1 for p in pts]); n=len(P); out=[]
    segs=range(n if closed else n-1)
    def tan(i,seg_dir,first):
        if K[i] or (not closed and i in(0,n-1)): return None
        a,b=P[(i-1)%n],P[(i+1)%n]; la,lb=np.hypot(*(P[i]-a))+1e-6,np.hypot(*(b-P[i]))+1e-6
        d=(P[i]-a)/la*lb+(b-P[i])/lb*la      # nearer neighbour weighs more
        return d/(np.hypot(*d)+1e-6)
    for i in segs:
        j=(i+1)%n; d=P[j]-P[i]; L=np.hypot(*d)+1e-6; u=d/L; ti=tan(i,u,1); tj=tan(j,u,0)
        if ti is None and tj is None: ti=tj=u
        elif ti is None: ti=2*u*np.dot(u,tj)-tj; ti=ti*.7+u*.3
        elif tj is None: tj=2*u*np.dot(u,ti)-ti; tj=tj*.7+u*.3
        m=max(2,int(L/step)); t=np.linspace(0,1,m,endpoint=False)[:,None]; t2,t3=t*t,t*t*t
        out.append((2*t3-3*t2+1)*P[i]+(t3-2*t2+t)*ti*L+(-2*t3+3*t2)*P[j]+(t3-t2)*tj*L)
    if not closed: out.append(P[-1:])
    return np.concatenate(out)

def along(line, s):
    """points and unit tangents at arc lengths s of an open polyline"""
    d=np.hypot(*np.diff(line,axis=0).T); c=np.r_[0,np.cumsum(d)]; s=np.atleast_1d(s).astype(float)
    p=np.stack([np.interp(s,c,line[:,k]) for k in(0,1)],1); q=[np.stack([np.interp(np.clip(s+e,0,c[-1]),c,line[:,k]) for k in(0,1)],1) for e in(-4,4)]
    t=q[1]-q[0]; return p,t/(np.hypot(t[:,0],t[:,1])[:,None]+1e-9)
def length(line): return np.hypot(*np.diff(line,axis=0).T).sum()

def ribbon(pts, w, ends=(0,0), smooth=True, n=60):
    """tapered band along a line. w: width, or list of widths spread evenly along it. ends: 0 pointed/as given, 1 round"""
    L=curve(pts,False) if smooth else np.array(pts,float); l=length(L); s=np.linspace(0,l,n); p,t=along(L,s)
    w=np.atleast_1d(w).astype(float); ww=np.interp(s/l,np.linspace(0,1,len(w)),w)/2
    if len(w)>2:   # smooth the width profile
        k=np.ones(9)/9; ww=np.convolve(np.pad(ww,4,'edge'),k,'valid'); ww[0]=w[0]/2; ww[-1]=w[-1]/2
    m=np.stack([-t[:,1],t[:,0]],1); a,b=p+m*ww[:,None],p-m*ww[:,None]; caps=[[],[]]
    for e,(q,tt,r) in enumerate(((p[-1],t[-1],ww[-1]),(p[0],-t[0],ww[0]))):
        if ends[1-e] and r>.3:
            th=np.linspace(np.pi/2,-np.pi/2,14)[1:-1]; nn=np.array([-tt[1],tt[0]]); caps[e]=[q+r*(np.cos(x)*tt+np.sin(x)*nn) for x in th]
    out=[a]+([np.array(caps[0])] if len(caps[0]) else [])+[b[::-1]]+([np.array(caps[1])] if len(caps[1]) else [])
    return np.concatenate(out)

def ellipse(cx,cy,rx,ry,rot=0,n=72):
    t=np.linspace(0,2*np.pi,n,endpoint=False); a=np.radians(rot); x,y=rx*np.cos(t),ry*np.sin(t)
    return np.stack([cx+x*np.cos(a)-y*np.sin(a),cy+x*np.sin(a)+y*np.cos(a)],1)

def place(shape,p,t,sx=1,sy=1):
    """local (u along, v across) -> canvas, at point p with tangent t"""
    s=np.asarray(shape,float); return p+s[:,:1]*sx*t+s[:,1:2]*sy*np.array([-t[1],t[0]])

def roundrect(cx,cy,w,h,r,rot=0):
    r=min(r,w/2,h/2); o=[]
    for sx,sy,a0 in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
        for a in np.radians(np.linspace(a0,a0+90,8)): o.append((sx*(w/2-r)+r*np.cos(a),sy*(h/2-r)+r*np.sin(a)))
    o=np.array(o); a=np.radians(rot); c,s=np.cos(a),np.sin(a); return np.stack([cx+o[:,0]*c-o[:,1]*s,cy+o[:,0]*s+o[:,1]*c],1)

def fringe(path, depth, width, rng, dirs=None, wild=.25, back=12, curl=.25, bare=False):
    """scissor-cut fringe: a strip along path whose tips point along dirs(p) (default: the path's right-hand normal)"""
    L=curve(path,False); l=length(L); s=[0.]
    while s[-1]<l: s.append(s[-1]+width*rng.uniform(.75,1.3))
    s=np.array(s)*l/s[-1]; p,t=along(L,s); nrm=np.stack([-t[:,1],t[:,0]],1)
    d=nrm if dirs is None else np.array([dirs(q) for q in p]); d=d/np.hypot(*d.T)[:,None]
    out=[]; 
    for i in range(len(s)-1):
        a,b=p[i],p[i+1]; m=(a+b)/2; dd=d[i]+d[i+1]; dd/=np.hypot(*dd); side=np.array([-dd[1],dd[0]])
        k=depth*rng.uniform(1-wild,1+wild); c=rng.uniform(-1,1)*curl*width; tip=m+dd*k+side*c
        na=a+d[i]*depth*.16; nb=b+d[i+1]*depth*.16
        out.append(curve([(*na,1),tuple(a+(tip-a)*.55+(a-m)*.22+side*c*-.2),(*tip,1),tuple(b+(tip-b)*.55+(b-m)*.22+side*c*-.2),(*nb,1)],False,3))
    if bare: return np.concatenate(out)
    bk=p-d*back; return np.concatenate(out+[bk[::-1]])
