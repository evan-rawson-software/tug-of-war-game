# The taunts, from the fourth set: five yells without a word. Each clip with the helpers it needs. Helpers of the same name differ from file to file.
from crisp import *
from scipy.signal import fftconvolve
Z=lambda s: np.zeros(n_(s))
JAW=(640,1120,2050,3050,4300); THROAT=(560,1020,2150,3150,4500); SNARL=(700,1380,2300,3250,4600); GAPE=(760,1180,2150,3200,4500)
def pulses(r,L,f0,amp,pat,shim,jit):                    # when the throat opens, and how hard
    xs,ys=zip(*f0); ap,ag=zip(*amp); w=slow(r,L+.1,7,.008); P=[]; t=.0005; i=0
    while t<L:
        q=t/L; f=np.exp(np.interp(q,xs,np.log(ys)))*w[int(t*SR)]; P.append((t,np.interp(q,ap,ag)*pat[i%len(pat)]*(1+shim*np.clip(r.normal(),-2,2)),f)); t+=1/f*(1+jit*np.clip(r.normal(),-2,2)); i+=1
    return P
def mouth(r,L,P,F,A,B,k,org,spit,ed):                   # each pulse: six damped tones with steep fronts, and a spit of air over the teeth
    y=Z(L+.15); F=[f*k for f in F]+[7000*k**.3]; nz_=bp(r.standard_normal(n_(L+.3)),3800,9500,2); nz_/=np.abs(nz_).max(); tt0=T(.05)
    for t,g,_ in P:
        o=int(t*SR); tt=tt0+1/SR-(t-o/SR)
        for j,(f,a,bw) in enumerate(zip(F,A,B)):
            b=(.0010,.0006,.0004,.0003,.00025,.0002)[j]; f*=1+.012*r.normal(); z=np.exp(-np.pi*bw*tt)*np.sin(2*np.pi*f*tt+org*r.normal())*np.where(tt<b,.5-.5*np.cos(np.pi*tt/b),1)
            add(y,z[:n_(min(.05,2.2/bw))],o/SR,g*a*(1+org*r.normal())*(-1)**j)
        e=nz_[o:o+n_(ed*5)]; add(y,e*np.exp(-T(ed*5)[:len(e)]/ed),o/SR,g*spit)
    return y
def breath(r,L,P,F,k,amp):                              # air through the same mouth, a little stronger as each pulse lets go
    n=n_(L+.15); x=r.standard_normal(n); t=T(.03); h=sum(a*np.exp(-np.pi*b*t)*np.sin(2*np.pi*f*k*t) for f,a,b in zip(F,(.8,1,.9,.8,.6),(160,180,220,260,320))); x=fftconvolve(x,h)[:n]
    g=Z(L+.15)
    for a,v,f in P: add(g,np.exp(-T(.012)/.005),a,v*.5)
    ap,ag=zip(*amp); return nz(x*(.45*np.interp(np.arange(n)/SR/L,ap,ag)+g))
def chest(L,P,R):                                       # the same pulses, rounded, knocking on a big ribcage: R is (Hz, width, level)
    y=Z(L+.15); s=np.hanning(n_(.0045)); s/=s.sum()
    for t,g,f in P: add(y,s,t,g*(90/f)**.5)
    tt=T(.09); h=sum(a*np.exp(-np.pi*b*tt)*np.sin(2*np.pi*c*tt) for c,b,a in R); return fftconvolve(y,h)[:len(y)]
RIBS=((98,42,1.),(158,55,.85),(245,75,.5))
def beast(r,L,f0,F,amp,pat=(1,),k=1.,A=(1,.85,.7,.6,.4,.1),B=(100,120,150,190,260,500),org=.1,spit=.25,ed=.0016,shim=.05,jit=.006,ribs=RIBS,body=.3,air=.1,drive=1.3,low=430,end=.03):
    # body: the share of the whole that the chest gets; air: the breath beside the voice
    L*=r.u(.95,1.05); v=r.u(.95,1.05); P=pulses(r,L,[(a,f*v) for a,f in f0],amp,pat,shim,jit); y=nz(mouth(r,L,P,F,A,B,k*r.u(.98,1.02),org,spit,ed))+air*breath(r,L,P,F,k,amp)
    y=hp(sat(nz(y),drive),low,3)
    if body: c=chest(L,P,[(f*r.u(.97,1.03),b,a) for f,b,a in ribs]); y=y/np.sqrt((y**2).sum())+c/np.sqrt((c**2).sum())*(body/(1-body))**.5
    t=np.arange(len(y))/SR; return y*np.clip((L+end-t)/end,0,1)**1.5   # the breath stops, no wash
def done(y,snap=.08,ring=1.5,hm=0): return master(peak(y,3000,ring,.8),'move2',mud=0,pres=0,air_=hm,snap=snap,wet=0)
PUSH=[(0,1.15),(.1,1),(.6,.9),(.88,.6),(1,.3)]; BITE=[(0,1.6),(.1,1.15),(.45,.8),(.8,.45),(1,.12)]; HIT=[(0,1.45),(.1,1.1),(.45,.85),(.8,.5),(1,.15)]
def _yl(r,L,f0,F,amp=HIT,**k):
    p=dict(pat=(1,.85),k=.95,A=(1,1.,.9,.85,.7,.3),B=(150,170,200,240,300,600),org=.35,spit=.5,ed=.0012,shim=.13,jit=.03,air=.4,drive=2.,body=.1,ribs=((170,80,1.),(270,110,.8)),low=420); p.update(k); return beast(r,L,f0,F,amp,**p)
def shield1(r): return done(_yl(r,.33,[(0,300),(.1,340),(.5,310),(1,205)],SNARL,BITE,k=.97,A=(1.25,1.05,.8,.65,.6,.4)),hm=3)          # hey, 5 half steps lower, no ey
def shield2(r): return done(_yl(r,.28,[(0,256),(.08,290),(.5,255),(1,160)],GAPE,BITE,k=.95,shim=.11),hm=3)            # ha, 5 lower, from the back of the throat
def shield3(r): return done(_yl(r,.35,[(0,252),(.1,288),(.55,258),(1,170)],SNARL,BITE,k=.86,body=.13,drive=2.6,air=.55),hm=3)   # hrah: hey 8 lower, and rougher
def shield4(r): return done(_yl(r,.27,[(0,224),(.08,246),(.5,206),(1,116)],THROAT,BITE,k=.86,A=(1.3,1.,1.1,.9,.7,.3),body=.19,drive=2.4),hm=3)     # huh: ha 8 lower, and it drops
def shield5(r): return done(_yl(r,.38,[(0,214),(.1,244),(.55,214),(1,128)],JAW,k=.82,body=.19,drive=3.,air=.6,org=.4),hm=3)   # an ogre in a helmet
