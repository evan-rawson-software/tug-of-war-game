# Shots and things thrown. Each clip with the helpers it needs. Helpers of the same name differ from file to file.
from crisp import *
from alt import cord
def bands(x):
    X=np.abs(np.fft.rfft(x,max(len(x),4096)))**2; f=np.fft.rfftfreq(max(len(x),4096),1/SR)
    b=lambda a,c: X[(f>=a)&(f<c)].sum()
    t=b(40,16000)+1e-20; return dict(sub=b(40,150)/t,mud=b(150,600)/t,mid=b(600,2000)/t,pres=b(2000,6000)/t,air=b(6000,16000)/t)
_master=master
def master(y,cls,lo_=.40,hi_=.70,**k):                  # every take the same balance: lifts or lowers what lies over 1.8 kHz, thins 150 to 600 Hz if it is too much
    x=_master(y,cls,**k)
    for _ in range(4):
        b=bands(x); h=b['pres']+b['air']
        if b['mud']>.18: x=peak(x,300,-3,.7)
        if h<lo_: x=shelf(x,1900,min(4,10*np.log10(lo_*(1-h)/(h*(1-lo_)))+.3))
        elif h>hi_: x=shelf(x,1900,max(-4,10*np.log10(hi_*(1-h)/(h*(1-hi_)))-.3))
    return nz(x)
# ---------- blocks: noise cut into bands whose levels move at once (no smear in front of a hit) ----------
_BF=np.geomspace(180,14500,18)
def _bands(r,n,F=_BF,w=.36):
    m=1
    while m<n+6000: m*=2
    f=np.maximum(np.fft.rfftfreq(m,1/SR),1); X=np.fft.rfft(r.standard_normal(m)); B=np.array([np.fft.irfft(X*np.exp(-(np.log2(f/c)/w)**2),m)[3000:3000+n] for c in F]); return B/np.sqrt((B**2).mean(1,keepdims=True))
def gust(r,sec,c,w,e,rough=.35,hz=150,tilt=-.25):           # air or a flame: c = pitch over time, e = level over time
    n=n_(sec); t=T(sec); C=np.exp(np.interp(t,[p[0] for p in c],[np.log(p[1]) for p in c])); E=np.interp(t,[p[0] for p in e],[p[1] for p in e])
    return nz((_bands(r,n)*np.exp(-(np.log2(_BF[:,None]/C[None])/w)**2)*(_BF[:,None]/1000)**tilt).sum(0)*E**1.4*slow(r,sec,hz,rough))
def blastn(r,sec,P,a=.0003):                            # a burst: each region (pitch, level, seconds to die) fades at its own pace
    n=n_(sec); t=T(sec); B=_bands(r,n,np.array([p[0] for p in P]),.6); return nz(sum(b*p[1]*np.exp(-6.91*t/p[2]) for b,p in zip(B,P))*np.clip(t/a,0,1))
def plank(r,f,ring=.05,n=8,ms=.9,sec=None,mix=.2,up=.45,lo=700):
    F=f*np.array([1,1.58,2.24,2.92,3.75,4.6,6.1,7.7,9.6,12.])[:n]*r.u(.97,1.03,n); q=F/F[0]; return strike(r,sec or ring*1.7+.02,F,q**-up*r.u(.6,1,n),ring*q**-.6*r.u(.8,1.2,n),ms,lo,12000,mix)
def iron(r,f,ring=.06,n=14,top=10500,ms=.6,mix=.4,sec=None,up=.15):
    F=np.r_[f,np.exp(r.u(np.log(f*1.25),np.log(top),n-1))]; q=F/f; D=ring*r.u(.5,1.2,n)/(1+(F/5500)**1.4); return strike(r,sec or ring*1.6+.02,np.r_[F,F*r.u(1.002,1.006,n)],np.r_[q**-up*r.u(.4,1,n),.5*q**-up*r.u(.4,1,n)],np.r_[D,D*.85],ms,1000,15000,mix)
def slap(r,k=1.,b=1.):                                  # leather, rope or a hand: flat, no pitch
    return blastn(r,.11,[(420*k,.5,.07),(950*k,1.1,.07),(2100*k,1.*b,.055),(4600*k,.65*b,.04),(9000,.45*b,.024)])
def flap(r,x,rate,duty=.5,depth=.9,ph0=0.):             # something turning in the air: x gets through once a turn. rate = points over time
    t=np.arange(len(x))/SR; p=np.cumsum(np.interp(t,[q[0] for q in rate],[q[1] for q in rate]))/SR+ph0; g=np.clip(1-np.abs((p%1)-.5)/duty*1.,0,1)**1.3; return x*(1-depth+depth*g)
# ---------- bow: 17 a round, so light and short ----------
def bow1(r):
    y=np.zeros(n_(.26)); add(y,slap(r,1.1),0,.75); add(y,plank(r,r.j(720,.08),.035,6),0,.5); add(y,cord(r,.07,r.j(190,.07),.06,1.6),0,.3)
    add(y,gust(r,.2,[(0,4300),(.2,1700)],.7,[(0,1),(.03,.6),(.09,.22),(.2,0)]),.001,.5); return master(y,'shot',pres=0)
# ---------- crossbow: a machine ----------
def xb1(r):
    y=np.zeros(n_(.22)); add(y,iron(r,r.j(1450,.08),.05,13),0,.6); add(y,plank(r,r.j(520,.06),.045,8,.7),.001,.9); add(y,slap(r,1.3),.001,.5); add(y,iron(r,r.j(2100,.08),.025,9),r.u(.030,.035),.28)
    add(y,gust(r,.1,[(0,5200),(.1,2600)],.5,[(0,1),(.03,.5),(.1,0)]),.001,.3); return master(y,'shot')
# ---------- the tower's giant bow: weight, but nothing that tires ----------
def bo1(r):
    y=np.zeros(n_(.4)); add(y,plank(r,r.j(300,.06),.11,9,1.1,lo=300),0,.8); add(y,plank(r,r.j(860,.07),.05,8,.8),.001,.9); add(y,punch(r,165,75,.065,.5),0,.5); add(y,slap(r,.75,.9),0,.3); add(y,plank(r,r.j(560,.07),.04,8,.8),r.u(.046,.052),.42)
    add(y,gust(r,.3,[(0,2300),(.3,800)],.9,[(0,1),(.05,.6),(.12,.2),(.3,0)]),.001,.36); return master(y,'shot',pres=2.5)
def ha3(r):
    y=np.zeros(n_(.44)); add(y,plank(r,r.j(480,.06),.03,8),0,.7); add(y,slap(r,1.),0,.7); add(y,punch(r,180,90,.045,.3),0,.4); add(y,iron(r,r.j(1100,.06),.035,12),0,.5); a=.022; gap=.036; f=r.j(880,.05)   # the reel spins up, then the line is out
    for k in range(11): g=.42*(1 if k<5 else .8**(k-4)); add(y,iron(r,f*r.u(.95,1.05)*(1+.05*k),.022,10,6500,.6,up=.4),a,g*r.u(.8,1)); add(y,plank(r,f*.8*(1+.05*k),.014,7,.6),a+.005,.7*g); a+=gap*r.u(.93,1.07); gap=max(.021,gap*.88)
    return master(y,'shot')
# ---------- a bladed ring, spinning ----------
def ringy(r,f,d,sec,mix=.35):                           # a thin steel hoop: pairs of bending pitches
    F=f*np.array([1,2.83,5.42,8.77]); return strike(r,sec,np.r_[F,F*1.008,f*1.63],[1.,.5,.25,.14,.7,.35,.2,.1,.3],np.r_[d*np.array([1,.75,.45,.28]),d*np.array([.95,.7,.45,.28]),d*.5],.5,1500,15000,mix)
def gl1(r):
    y=np.zeros(n_(.44)); g=gust(r,.4,[(0,2700),(.4,1300)],.9,[(0,1),(.08,.7),(.18,.25),(.36,0)]); R=[(0,r.j(34,.05)),(.4,r.j(25,.05))]; add(y,flap(r,g,R,.42,.96,.5),0,.7); q=ringy(r,r.j(930,.05),.3,.36); add(y,flap(r,q,R,.5,.6,.5),0,.75); add(y,slap(r,1.5),0,.5); return master(y,'shot')
def gl3(r):
    y=np.zeros(n_(.44)); R=[(0,r.j(27,.05)),(.4,r.j(19,.05))]; g=gust(r,.4,[(0,1700),(.06,2300),(.4,900)],1.3,[(0,1),(.08,.7),(.16,.25),(.34,0)],.45,90); add(y,flap(r,g,R,.5,.85,.5),0,1.); add(y,crackle(r,.36,120,lambda t:np.exp(-t/.16),1800,9000),0,.5); add(y,slap(r,1.2,1.2),0,.5); add(y,punch(r,210,110,.04,.2),0,.25); add(y,ringy(r,r.j(1050,.05),.12,.16),0,.25); return master(y,'shot')
# ---------- a war hammer thrown, whirling ----------
def turns(r,times,sec=.42):                             # heavy turns through the air, one clear beat each
    y=np.zeros(n_(sec))
    for a,g,c in times: L=.085; add(y,gust(r,L,[(0,c*1.1),(.014,c*1.35),(L,c*.5)],1.2,[(0,0),(.006,1),(.03,.5),(L,0)]),a,g)
    return y
def hm1(r):
    y=np.zeros(n_(.42)); k=r.u(.95,1.05); add(y,turns(r,[(.0,.75,1100),(.088*k,1.,1350),(.168*k,.85,1500),(.242*k,.5,1400),(.31*k,.25,1200)]),0,1.); add(y,slap(r,.8),0,.6); add(y,punch(r,170,80,.05,.3),0,.45); return master(y,'move')
# ---------- a lance of sunlight ----------
def glass(r,f,d,sec,mix=.3):                            # a rod of glass: low clear note, its upper ones thin and quick
    F=f*np.array([1,2.32,4.25,6.63,9.4]); return strike(r,sec,np.r_[F,F*1.003],[1,.4,.22,.2,.12,.5,.2,.12,.1,.06],np.r_[[d,d*.55,d*.25,d*.16,d*.1]*2],.5,1500,16000,mix)
def ln1(r):
    y=np.zeros(n_(.5)); f=r.j(1240,.04); add(y,glass(r,f,.34,.45),0,.6); add(y,glass(r,f*1.335,.28,.4),.0015,.35); add(y,gust(r,.3,[(0,6400),(.3,3400)],.9,[(0,1),(.04,.5),(.12,.2),(.3,0)]),0,.5); add(y,slap(r,1.4,1.2),0,.55); add(y,punch(r,230,120,.045,.3),0,.35); return master(y,'move')
