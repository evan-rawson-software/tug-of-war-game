# Blessings and bark. Each clip with the helpers it needs. Helpers of the same name differ from file to file.
from crisp import *
from crisp import _conv
Z=lambda s: np.zeros(n_(s))
# ---------- small blocks ----------
def strike(r,sec,F,A,D,ms=1.,lo=800,hi=16000,mix=.5):   # crisp's strike, but every take excites the tones alike: the contact's random holes are evened out
    e=click(r,ms,lo,hi)[:n_(.006)]; F=np.asarray(F,float); te=np.arange(len(e)); got=np.abs(np.exp(-2j*np.pi*np.outer(F,te)/SR)@e); z=1j*F; want=np.abs(z/(z+lo))*np.abs(hi/(z+hi)); k=F<20000
    g=(want/want[k].max())/(got/got[k].max()+.03); t=T(sec); h=np.zeros(len(t))
    A,D=np.asarray(A,float),np.asarray(D,float)
    for f,a,d in zip(F[k],A[k]*np.clip(g[k],.2,5)**.85,D[k]): h+=a*np.exp(-6.91*t/d)*np.sin(2*np.pi*f*t)
    y=nz(_conv(h,e)[:len(t)]); add(y,e,0,mix); return nz(y)
def ring(r,f,q,d,sec=None,roll=.5,mix=.5,ms=.9,lo=1200,top=5500,twin=.004,hi=16000):
    # something that rings when struck: uneven tones, each a close pair, the high ones gone first
    F=f*q*r.u(.988,1.012,len(q)); A=q**-roll*r.u(.7,1.1,len(q)); D=d*r.u(.8,1.15,len(q))/(1+(F/top)**1.2); sec=sec or min(1.2,d*1.1+.03)
    return strike(r,sec,np.r_[F,F*(1+twin*r.u(.5,1.3,len(q)))],np.r_[A,A*.55],np.r_[D,D*.9],ms,lo,hi,mix)
def knock(r,f,d=.05,tick=.45,lo=900,n=8):               # a stick on wood
    y=Z(.14); add(y,wood(r,.13,f,d,n,.85),0,.8); add(y,click(r,1.,lo,9000),0,tick); return nz(y)
def bless2(r):
    # four small hand bells, one after another, climbing
    y=Z(.85); f=r.u(930,985)
    for k,m in enumerate((1,1.2599,1.4983,2.)): a=(0,.07,.125,.21)[k]*r.u(.94,1.06); add(y,ring(r,f*m*.5,np.array([1,2.0,2.43,3.06,4.2,5.35,7.1]),.5,.6,.45,.75,.8,700,4200,.005),a,.6+.13*k); add(y,knock(r,r.u(900,1400),.018),a,.3)
    return master(y,'move',pres=3)
def bless5(r):
    # a small harp, strummed upward in one stroke
    y=Z(.9); f=r.u(385,400)
    for k,m in enumerate((1,1.25,1.5,2,2.5,3,4)): a=.021*k*r.u(.9,1.1); add(y,string(r,.75,f*m,.8,6000,.2),a,.95*.72**k); add(y,click(r,.7,1500,8000),a,.35*.84**k)
    return master(y,'move',mud=-3,pres=2,hold=.25,fall=.6)
def bark4(r):
    # hollow canes knock together, rising
    y=Z(.5); f=r.u(560,610)
    for k,m in enumerate((1,1.19,1.41,1.68,2.0)):
        a=(0,.052,.088,.14,.172)[k]*r.u(.93,1.07); F=f*m*np.array([1,2.72,4.9,7.6])*r.u(.98,1.02,4); add(y,strike(r,.13,F,[1,.5,.35,.2],[.055,.03,.02,.014],1.2,500,10000,.7),a,.7+.09*k); add(y,burst(r,.03,1500,7000,.0005,.018),a,.5); add(y,knock(r,f*m*r.u(1.5,1.7),.02),a,.3)
    return master(y,'move',pres=4)
