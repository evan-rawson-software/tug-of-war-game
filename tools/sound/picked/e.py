# Chains, traps, bones, seeds and wings. Each clip with the helpers it needs. Helpers of the same name differ from file to file.
from crisp import *
from scipy.signal import fftconvolve as fftconv
Z=lambda s: np.zeros(n_(s))
# ---------- materials ----------
def bone(r,f,d=.05,g=1.):                                # a dry bone knocked: a hollow bar, its overtones gone almost at once
    F=f*np.array([1,r.u(1.25,1.4),r.u(1.6,1.9),r.u(2.5,2.9),r.u(3.7,4.3),r.u(5,5.8),r.u(7,8.5)]); return g*strike(r,d*1.5+.02,F,np.array([1,.6,.7,.6,.35,.25,.18])*r.u(.7,1.2,7),d*np.array([1,.6,.75,.55,.4,.3,.22]),.8,900,11000,.4)
def plank(r,f,d=.06,g=1.):                               # a board or a shaft struck
    F=f*np.r_[1,r.u(1.4,1.7),r.u(2.1,2.5),r.u(2.9,3.5),r.u(4,5),r.u(5.5,7),r.u(8,10)]; return g*strike(r,d*1.5+.02,F,(F/f)**-.55*r.u(.6,1.1,7),d*(F/f)**-.6,.9,900,11000,.5)
def iron(r,f,d=.09,g=1.,n=12,top=9.,hard=.45):           # iron plate or bar: uneven doubled tones, short
    F=f*np.r_[1,np.exp(r.u(np.log(1.25),np.log(top),n-1))]; F=np.r_[F,F*r.u(1.002,1.008,n)]; A=(F/f)**-.25*r.u(.35,1,2*n); D=d*r.u(.5,1.15,2*n)/(1+(F/6500)**1.4); return g*strike(r,min(d*1.3+.02,.5),F,A,D,.9,1500,15000,hard)
def snaps(r,sec,groups,lo=900,hi=6500,ring=.004,wide=1.3): return nz(cracks(r,sec,groups,lo,hi,ring,wide))
def crunch(r,sec,k,t0,t1,lo=1200,hi=7000,g0=1.,g1=.2):   # gravel or dry earth giving under a load: a bunch of tiny grains
    y=Z(sec+.05)
    for _ in range(k):
        u=r.random(); a=t0+(t1-t0)*u; f=np.exp(r.u(np.log(lo),np.log(hi))); t=T(.014); p=np.exp(-t/r.u(.0006,.0022))*(np.sin(2*np.pi*f*t+r.u(0,6))+.9*r.standard_normal(len(t))); add(y,p,a,(g0+(g1-g0)*u)*min(1,.15+r.pareto(2.2)*.4))
    return nz(bp(y,lo*.6,hi*1.5,1))
def splat(r,d=.05,lo=500,hi=3800):                       # wet meat slapped down
    y=Z(d*2+.03); add(y,burst(r,d*1.6,lo,hi,.0008,d),0,1.); add(y,bubbles(r,d*2,14,700,2600,0,d*1.2,1.4,.5),.001,.55); add(y,spray(r,d*1.5,2500,8000,.0008,d*.8,160),0,.35); return nz(y)
def leather(r,d=.03,g=1.):                               # a skin of leather snapping tight
    y=Z(.1); add(y,burst(r,.07,420,2600,.0007,d),0,1.); add(y,burst(r,.03,2500,9000,.0003,d*.35),0,.8); add(y,strike(r,.05,np.array([520,830,1290,1900])*r.u(.9,1.1),[1,.8,.6,.4],[.03,.025,.02,.014],1.,700,6000,.2),0,.4); return y*g
def air_(r,sec,pts,env,w=.6,tilt=.2): return rush(r,sec,pts,w,env,tilt)
J=lambda r,a: a*r.u(.94,1.06)
def _ring(x,r,f):                                        # an edge dragged along a plate makes the plate sing
    t=T(.05); h=sum(np.sin(2*np.pi*f*m*t+r.u(0,6))*np.exp(-6.91*t/(.03/m**.5)) for m in(1,1.43,2.17,2.9,3.8,5.1)); return nz(x)+.8*nz(fftconv(x,h)[:len(x)])
def bite_(y,r,f=1150,g=1.): add(y,iron(r,f*r.u(.93,1.07),.07,1,10),.2,.75*g); add(y,splat(r,.03,600,3500),.2,.5*g); add(y,punch(r,190,80,.045),.2,.55*g)
def fall_(y,r,g=1.): add(y,punch(r,165,60,.07),.7,1.05*g); add(y,burst(r,.06,600,3300,.0006,.04),.7,1.3*g); add(y,crunch(r,.1,50,0,.08,1200,6000),.7,.6*g)
def chain2(r):
    y=Z(.91); add(y,air_(r,.19,[(0,700),(.09,1900),(.19,2600)],[(0,.5),(.03,1),(.07,.25),(.1,1),(.14,.25),(.18,1),(.19,0)],.7),0,.5); add(y,plank(r,r.u(400,470),.06),.2,.9); add(y,iron(r,1500,.04),.2,.5); add(y,punch(r,190,80,.045),.2,.5); add(y,snaps(r,.05,[(0,7,.004,1.)],1000,5000),.2,.5)
    L=.4; q=scrape(r,L,1500,2600,r.u(52,60),7000,.35)*curve(L,[(0,.35),(.3,1),(L,.5)]); add(y,nz(_ring(q,r,1700)),.28,.42); fall_(y,r); add(y,plank(r,310,.05),.7,.5); return master(y,'move')
def chain3(r):
    y=Z(.91); a=0.; gap=.028
    while a<.18: add(y,plank(r,r.u(1500,1900),.014),a,.3); add(y,click(r,.5,2500,12000),a,.18); a+=gap; gap*=.86; gap=max(gap,.01)
    bite_(y,r,1350,.9); a=.27; k=0
    while a<.655: add(y,iron(r,(880 if k%2 else 1060)*r.u(.97,1.03),.024,1,8,6,.8),a,.5+.012*k); add(y,plank(r,620,.016),a,.35); a+=J(r,.062); k+=1
    fall_(y,r,.9); add(y,iron(r,560,.09,1,12),.7,.75); return master(y,'move')
# ---------- snap ----------
def snap1(r):
    y=Z(.3); add(y,iron(r,r.u(880,1030),.17,1,14),0,1.); add(y,iron(r,r.u(1500,1750),.1),.001,.5); add(y,plank(r,460,.03),0,.5); add(y,punch(r,185,80,.045),0,.7); add(y,iron(r,r.u(1050,1250),.035),J(r,.055),.3); return master(y,'hit')
# ---------- pop ----------
def plip(r,f,d=.035,up=1.1,g=1.):                        # the hollow of a pop: a small space opening, its note shooting up
    t=T(d*1.7); q=f*(1+up*(1-np.exp(-t/(d*.28)))); ph=2*np.pi*np.cumsum(q)/SR; return g*nz((np.sin(ph)+.25*np.sin(2*ph))*np.exp(-6.91*t/d)*np.clip(t/.0007,0,1))
def pop4(r):
    y=Z(.38); add(y,plank(r,r.u(560,660),.03),0,1.); add(y,snaps(r,.04,[(0,9,.0015,1.),(.011,6,.002,.8)],1200,6500,.005),0,.9); add(y,plip(r,620,.028,.7),0,.45)
    a=.05
    for k in range(13): add(y,bone(r,r.u(1900,3800),.012),a,.42*.77**k*r.u(.6,1.)); a+=r.exponential(.009)+.005*(1+.1*k)
    return master(y,'hit')
# ---------- bones ----------
def bones1(r):
    y=Z(.7); a=0.; k=0
    while a<.4: g=(.95 if k%4==0 else .5)*r.u(.75,1.05)*(1-1.1*a); add(y,bone(r,np.exp(r.u(np.log(650),np.log(1700))),r.u(.03,.055)),a,g); a+=r.choice([.014,.022,.045,.07])*r.u(.8,1.2); k+=1
    add(y,crunch(r,.2,60,0,.18,900,5000),0,.25); add(y,punch(r,180,90,.035),0,.3); return master(y,'move')
def bones4(r):
    y=Z(.72); N=17; L=J(r,.46)
    for k in range(N): a=L*(k/N)**.5; add(y,bone(r,r.u(1000,2400),.022),a,(.16+.5*(k/N)**1.5)*r.u(.8,1.2))
    for m,g in((520,1.),(830,.8),(1420,.6)): add(y,bone(r,m*r.u(.95,1.05),.065),L+r.u(0,.0015),g)
    add(y,snaps(r,.02,[(0,8,.001,1.)],1000,6000),L,.7); add(y,punch(r,185,80,.05),L,.7); return master(y,'move')
def bones5(r):
    y=Z(.75); a=0.
    for k in range(4): add(y,snaps(r,.03,[(0,5,.0008,1.),(.008,3,.002,.6)],650,2600,.008,.8),a,[.9,.6,1.,.7][k]); add(y,plip(r,r.u(420,560),.018,.5),a,.5); add(y,click(r,.7,1800,9000),a,.4); a+=J(r,[.085,.06,.1,.085][k])
    for k in range(5): add(y,bone(r,2100*r.u(.96,1.04),.016),a,.62-.05*k); add(y,bone(r,980,.018),a,.4); a+=J(r,.032)
    return master(y,'move')
def dive5(r):
    L=.46; y=Z(.5); p=J(r,.24); add(y,air_(r,L,[(0,1700),(p-.04,2000),(p+.05,1000),(L,650)],[(0,.15),(p-.09,.28),(p-.02,.55),(p,1),(p+.05,.6),(p+.12,.2),(L,0)],.55,.1),0,1.)
    for k in range(4): add(y,bone(r,r.u(2300,3300),.014),p+.011*k,.6); 
    add(y,leather(r,.025),p,1.); return master(y,'move')
