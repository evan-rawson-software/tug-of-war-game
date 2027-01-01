# Water, steam, earth and rebuilding. Each clip with the helpers it needs. Helpers of the same name differ from file to file.
from crisp import *
from scipy.signal import fftconvolve as _conv
def Z(s): return np.zeros(n_(s))
def W(r,k,p): return max(0,k+r.u(-p,p))                 # a moment, give or take
# ---------- blocks ----------
def specks(r,sec,count,env,lo,hi,d=.004,rise=0.,heavy=2.2):   # many tiny separate events (foam, grains, pebbles): env = [(time, how thick)], each a short ring of its own pitch
    n=n_(sec); t=np.arange(n)/SR; e=np.interp(t,[p[0] for p in env],[p[1] for p in env]); c=np.cumsum(e); c=c/c[-1]; y=np.zeros(n)
    for k in range(12):
        f=np.exp(np.log(lo)+(k+r.random())/12*np.log(hi/lo)); at=np.searchsorted(c,r.random(max(1,count//12))); im=np.zeros(n); np.add.at(im,np.minimum(at,n-1),r.choice([-1,1],len(at))*np.minimum(4,.3+r.pareto(heavy,len(at))))
        q=d*(2500/f)**.5*r.u(.7,1.3); u=T(min(.15,q*1.3)); im=im*(.25+.75*e/e.max()); w=np.exp(-6.91*u/q)*(np.sin(2*np.pi*f*u*(1+rise*u/q))+.35*r.standard_normal(len(u))*np.exp(-u/.0008)); y+=_conv(im,w)[:n]*(lo/f)**.25
    return nz(y)
def slap(r,f=900,d=.035,low=.5,top=10000):              # a wet flat blow: the sheet of water, the pocket of air under it, a short weight
    y=Z(.22); add(y,click(r,1.6,900,top),0,.7); add(y,burst(r,.12,f*.8,top*.8,.0006,d)*slow(r,.12,320,.5),0,1.); t=T(.06); q=f*r.u(.55,.68)
    add(y,np.sin(2*np.pi*np.cumsum(q*(1+.5*t/.05))/SR)*np.exp(-6.91*t/.045)*np.clip(t/.0006,0,1),0,.35); add(y,burst(r,.05,f*.5,f*2.2,.0006,.022),0,.45); add(y,punch(r,190,80,.05,.1),0,low); return nz(y)
def drops(r,sec,count,start,end,lo=900,hi=4200,fall=1.3):     # single drops landing: a tick and the small bubble it leaves
    y=Z(sec)
    for _ in range(count):
        a=start+(end-start)*r.random()**fall; g=r.u(.25,1)*(1-.6*(a-start)/(end-start)); f=np.exp(r.u(np.log(lo),np.log(hi))); t=T(.02)
        add(y,click(r,.7,1800,12000),a,.6*g); add(y,np.sin(2*np.pi*f*t*(1+.5*t/.03))*np.exp(-6.91*t/.011)*np.clip(t/.0005,0,1),a+.002,.45*g)
    return nz(y)
def chips(r,sec,count,start,end,lo=900,hi=5500,ring=.016): return grit(r,sec,count,start,end,lo,hi,'stone',ring,1.5)
def clod(r,f=700,d=.03):                                # damp earth hitting earth: a dull crumbling pat, no ring
    y=Z(.1); add(y,burst(r,.08,f*.6,f*3.2,.0006,d)*slow(r,.08,400,.7),0,1.); add(y,specks(r,.07,90,[(0,1),(.05,.1),(.07,0)],1200,6000,.002),.001,.6); return nz(y)
def dirt(r,sec,env,count=900): return nz(specks(r,sec,count,env,900,6500,.0022,0,2.)+.5*specks(r,sec,count//3,env,500,1600,.005))
def plate(r,f,d=.12,sec=.3,mix=.6):                     # a sheet of gold or bronze struck and held
    F=f*np.array([1,1.59,2.14,2.65,2.92,3.6,4.31,5.5,6.7,8.1])*r.u(.94,1.06,10); return strike(r,sec,np.r_[F,F*1.012],r.u(.5,1.1,20)*np.r_[1/np.arange(1,11)**.3,.6/np.arange(1,11)**.3],np.r_[d*(F/f)**-.45,d*.9*(F/f)**-.45],1.,900,15000,mix)
def tick(r,f=2600,d=.014):                              # one tooth of a small brass wheel
    F=f*np.array([.62,1,1.72,2.61,3.4,4.3])*r.u(.93,1.07,6); return strike(r,.05,F,r.u(.5,1,6)*[.6,1,.8,.6,.4,.3],d*np.array([.9,1,.8,.6,.5,.4]),.6,1100,14000,.8)
def snapwood(r,f=420,d=.05,low=.3):                     # a beam or root giving way
    y=Z(.2); add(y,wood(r,.14,f,d,9,.95),0,.8); add(y,click(r,1.3,1200,12000),0,.7); add(y,nz(cracks(r,.07,[(0,14,.010,1.),(.022,7,.008,.6)],900,5200,.005)),0,.8); add(y,punch(r,170,75,.05,.2),0,low); return nz(y)
def jet(r,sec,env,lo=2200,hi=9500,ring=(),q=14):        # steam through a slot: hard hiss, coloured by the metal it leaves
    x=r.standard_normal(n_(sec)); y=nz(bp(x,lo,hi,1))
    for f,g in ring: y+=g*nz(bp(x,f*(1-.5/q),f*(1+.5/q),1))
    return nz(y*np.interp(T(sec),[p[0] for p in env],[p[1] for p in env])*slow(r,sec,170,.28))
def splash4(r):                                         # something heavy goes in: the slap, then the hole in the water shutting
    y=Z(.5); add(y,slap(r,1300,.016,.35),0,.85); a=W(r,.052,.005); t=T(.11); f=r.u(650,730)
    add(y,np.sin(2*np.pi*np.cumsum(f*(1+1.3*(t/.1)**1.4))/SR)*np.exp(-6.91*t/.11)*np.clip(t/.0012,0,1),a,.85); add(y,click(r,1.,1500,9000),a,.45); add(y,bubbles(r,.3,12,900,2600,0,.14),a+.02,.35); add(y,drops(r,.45,9,.13,.32,1800,5200,1.3),0,.3); add(y,spray(r,.3,2600,10000,.001,.16),0,.5); return master(y,'cast',mud=-7.,pres=4.5,hold=.12,fall=.35)
def steam3(r):                                          # red-hot iron into the trough
    y=Z(.65); add(y,slap(r,800,.03,.5),0,1.5); add(y,plate(r,1350,.05,.12,.3),0,.3); L=.55; add(y,specks(r,L,260,[(0,.1),(.07,1),(.2,.5),(L,0)],1500,8000,.003,0,1.5),.002,1.); add(y,jet(r,L,[(0,.1),(.07,1),(.2,.3),(L,0)],2800,10000),.002,.42); add(y,bubbles(r,L,90,450,1300,.01,.36,1.3),.002,.75); return master(y,'cast',hold=.1,fall=.5)
def burrow3(r):                                         # something runs at you just under the turf, then it is out
    y=Z(.85); a=0; b=W(r,.34,.015); k=0
    while a<b-.02: g=.22+.4*a/b; add(y,clod(r,r.u(700,1100),.018),a,g); add(y,nz(cracks(r,.03,[(0,4,.004,1.)],1300,4500,.003)),a,.5*g); a+=.05-.022*a/b+r.u(-.006,.006)
    add(y,clod(r,560,.06),b,1.1); add(y,punch(r,180,65,.08,.4),b,.8); add(y,click(r,2.,700,9000),b,.7); add(y,dirt(r,.38,[(0,1),(.08,.5),(.38,0)],800),b,.6); add(y,chips(r,.35,9,.06,.28,900,3500),b,.4); return master(y,'move')
def burrow5(r):                                         # roots tear, one, two, three, and the turf drops back
    y=Z(.8); a=0
    for k,g in enumerate((.7,.6,.8,1.)): add(y,snapwood(r,r.u(520,900)*(1-.1*k),.022,.15),a,g); add(y,dirt(r,.08,[(0,1),(.08,0)],130),a+.004,.3*g); a+=r.u(.045,.075)
    a+=.06; add(y,clod(r,480,.05),a,.95); add(y,punch(r,150,62,.07,.3),a,.7); add(y,dirt(r,.3,[(0,1),(.3,0)],450),a+.005,.45); return master(y,'move')
# ---------- rebuild ----------
def rebuild1(r):                                        # a ratchet quickens, two plates close, it locks
    y=Z(.95); a=0; k=0
    while a<.42: add(y,tick(r,r.u(1900,2500),.009),a,.4+.3*a); add(y,wood(r,.05,1150,.012,7,.9),a,.3); add(y,tick(r,1400,.008),a+.011,.25); a+=.062-.085*a+r.u(-.002,.002)
    add(y,plate(r,820,.10,.25),W(r,.45,.006),.75); add(y,plate(r,1040,.07,.25),W(r,.545,.006),.75); b=W(r,.68,.006); add(y,plate(r,640,.17,.27,.8),b,1.); add(y,tick(r,1900,.03),b+.016,.5); add(y,punch(r,190,90,.05),b,.5); return master(y,'move')
def rebuild2(r):                                        # five plates slap home, each a step higher
    y=Z(.9); a=0; f=r.u(560,620)
    for k,q in enumerate((1,1.14,1.33,1.52,1.78)): add(y,plate(r,f*q,.085+.05*(k==4),.25,.9),a,.7+.08*k); add(y,punch(r,220,110,.03,.5),a,.35); add(y,click(r,1.,1500,13000),a,.3); a+=(.155,.13,.11,.10,.1)[k]+r.u(-.006,.006)
    return master(y,'move')
