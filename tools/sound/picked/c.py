# Spells of storm. Each clip with the helpers it needs. Helpers of the same name differ from file to file.
from crisp import *
# ---------- small parts ----------
def Z(s): return np.zeros(n_(s))
def strike(r,sec,F,A,D,ms=1.,lo=800,hi=16000,mix=.5):   # like crisp.strike, but each pitch keeps its level from take to take
    t=T(sec); y=np.zeros(len(t))
    for f,a,d in zip(F,A,D):
        if f<15000: y+=a*r.u(.88,1.12)*np.exp(-6.91*t/d)*np.sin(2*np.pi*f*t)
    c=n_(.00025); y[:c]*=np.linspace(0,1,c); y=nz(y); add(y,click(r,ms,lo,hi),0,mix); return nz(y)
def far(r,sec,D,lo,hi,hits=(1.,)):                      # a crack that has run through a sheet of ice or a long wire: the highs arrive first
    x=Z(sec+.1); add(x,click(r,.5,lo,hi),0,1.); m=1<<16; f=np.fft.rfftfreq(m,1/SR); S=np.fft.rfft(x,m); y=Z(sec)
    for k,g in enumerate(hits):
        q=D*(1+k); ph=4*np.pi*q*np.sqrt(f)-2*np.pi*f*D/np.sqrt(hi*.9); y+=g*np.fft.irfft(S*np.exp(-1j*ph),m)[:len(y)]
    return nz(y)
def arc(r,sec,rate,lo,hi,fade=.7):                      # current jumping a gap: hard ticks, uneven
    y=Z(sec+.04); a=0.
    while a<sec: add(y,burst(r,.016,lo,hi,.0002,r.u(.003,.010)),a,r.u(.35,1.)*(1-a/sec)**fade); a+=r.exponential(1/rate)*.6+.4/rate
    return nz(y)
def bang(r,d=.05,lo=500,hi=9000): x=nz(burst(r,d*1.6,lo,hi,.0003,d)+.8*burst(r,d*1.6,lo,hi*.35,.0004,d*.7)); return sat(x,2.)
# ---------- zap (a wizard tower's spell) ----------
def zap1(r):    # a bright zap diving down, hard front
    s=.28; t=T(.2); y=Z(s); f=r.j(340,.05)+r.j(2300,.06)*np.exp(-t/.022); m=np.sin(2*np.pi*np.cumsum(f*1.51)/SR)*3*np.exp(-t/.04); x=np.sin(2*np.pi*np.cumsum(f)/SR+m)*np.exp(-6.91*t/.15)*np.clip(t/.0006,0,1)*slow(r,.2,180,.3)
    add(y,lp(x,8000,1),0,.55); add(y,bang(r,.03,800,6000),0,.7); add(y,punch(r,190,75,.07),0,.6); return master(y,'shot',pres=0.)
def zap5(r):    # a taut steel cable struck: the shot twangs away down it
    y=Z(.34); add(y,far(r,.3,r.j(1.3,.08),450,9000,(1.,.6,.4)),0,1.); add(y,strike(r,.25,r.j(700,.06)*np.array([1,1.9,3.3,5.1]),[.8,.8,.7,.5],[.2,.14,.1,.06],1.,500,12000,.5),0,1.2); add(y,punch(r,200,80,.06),0,.5); return master(y,'shot',pres=0.,air_=-3,snap=.1)
# ---------- thunder ----------
def thunder1(r): # a zap from above with a short boom under it
    s=.6; t=T(.24); y=Z(s); f=300+r.j(3800,.05)*np.exp(-t/.035); x=np.sin(2*np.pi*np.cumsum(f)/SR+3*np.sin(2*np.pi*np.cumsum(f*1.5)/SR)*np.exp(-t/.08))*np.exp(-6.91*t/.2)*np.clip(t/.0006,0,1)*slow(r,.24,200,.4)
    add(y,lp(x,8000,1),0,.45); add(y,bang(r,.07,500,6500),0,1.); add(y,arc(r,.2,110,1000,8000),0,.5); add(y,punch(r,170,48,.13),0,.75); add(y,burst(r,.35,350,2200,.002,.26)*slow(r,.35,30,.5),.01,.4); return master(y,'move',hold=.2,fall=.3)
