# Blades, hammers and arrows landing. Each clip with the helpers it needs. Helpers of the same name differ from file to file.
from crisp import *
# ---------- materials ----------
def table(seed,n,span):                                   # how one object rings: uneven steps from 1 up to `span`, the same object in every take
    q=Rng(seed); k=np.arange(n)+np.r_[0,q.uniform(-.42,.42,n-1)]; return np.exp(np.log(span)*k/(n-1)),q.uniform(.35,1.,n)
def body(r,seed,f,n=14,span=9.,ring=.08,sec=.3,fall=.35,damp=.8,ms=.9,lo=700,hi=15000,mix=.35,twin=False):
    q,a=table(seed,n,span); F=r.j(f,.05)*q*r.uniform(.985,1.015,n); A=a*q**-fall*r.uniform(.8,1.2,n); D=ring*q**-damp*r.uniform(.8,1.2,n)
    if twin: F=np.r_[F,F*r.uniform(1.004,1.011,n)]; A=np.r_[A,A*.6]; D=np.r_[D,D]
    t=T(sec); h=np.zeros(len(t))                            # the knock itself is one short push, so that every take rings alike; a little grain on top
    for p,a_,d in zip(F,A,D):
        if p<17000: h+=a_*np.exp(-6.91*t/d)*np.sin(2*np.pi*p*t)
    e=click(r,ms,lo,hi)[:n_(.006)]; w=max(4,n_(ms*.00016)); g=.22*e/np.abs(e).sum()**.5; g[:w]+=np.hanning(w+2)[1:-1]/(w/2)
    y=nz(np.convolve(h,g)[:len(t)]); add(y,e,0,mix); return nz(y)
def steel(r,seed,f,ring=.11,n=20,span=9.,sec=.34,**k): k={**dict(fall=.25,damp=.55,ms=.7,twin=True,mix=.3),**k}; return body(r,seed,f,n,span,ring*2.6,sec,**k)
def timber(r,seed,f,ring=.05,n=9,span=8.,sec=.2,**k): k={**dict(fall=.35,damp=.75,ms=1.1,mix=.3),**k}; return body(r,seed,f,n,span,ring*1.9,sec,**k)
def slap(r,lo=500,hi=3200,d=.04): return burst(r,d*2.2,lo,hi,.0006,d)
def brk(r,groups,lo=900,hi=5000,ring=.005,sec=.2,wide=.8): return nz(cracks(r,sec,groups,lo,hi,ring,wide))
def swing(r,sec,f0,f1,top=.85): return swish(r,sec,f0,f1,top,.7,.1)
def mix(sec,*L):                                          # (sound, when, how loud)
    y=np.zeros(n_(sec))
    for x,a,g in L: add(y,x,a,g)
    return y
# ---------- sword: a one-handed blade on armour ----------
def sword1(r):
    a=.022; y=mix(.4,(swing(r,.03,1800,5200),0,.12),(steel(r,1,1180,.10),a,.8),(steel(r,2,720,.05,10,6.,fall=.1),a,.5),(slap(r,700,3800,.03),a,.45),(punch(r,210,90,.05),a,.38)); return master(y,'hit',hold=.06,fall=.3)
# ---------- spear: a long shaft thrust home ----------
def spear1(r):
    # the point goes in, the shaft knocks twice in the hands
    a=.024; b=a+r.j(.042,.1); y=mix(.36,(swing(r,.032,700,2600),0,.22),(slap(r,700,4200,.035),a,.95),(timber(r,11,410,.065,10,9.),a,.8),(punch(r,165,72,.06),a,.5),(steel(r,12,2500,.03,7,3.),a,.25),(timber(r,11,560,.035,9,8.),b,.42)); return master(y,'hit')
def spear2(r):
    # a hole punched in sheet iron: a flat dead tunk, the rim squeals
    L=.05; q=scrape(r,L,1500,2700,700,6000,.35)*np.linspace(1,0,n_(L)); y=mix(.3,(steel(r,13,690,.07,14,7.,damp=.3,fall=.15,mix=.2),0,1.),(slap(r,1500,6000,.01),0,.5),(q,.006,.3),(punch(r,200,95,.04),0,.25)); return master(y,'hit')
# ---------- heavy: the heaviest hit, still short ----------
def heavy1(r):
    # a maul: weight, a crack, the armour under it folding
    y=mix(.4,(punch(r,190,58,.08,.3),0,.5),(slap(r,600,3600,.05),0,1.05),(steel(r,31,560,.08,18,8.,fall=.15),0,.7),(steel(r,311,930,.05,12,6.),.028,.4),(steel(r,312,780,.04,12,6.),.052,.28),(brk(r,[(0,14,.004,1.),(.025,8,.01,.5)],900,4200,.007),0,.6),(timber(r,32,430,.04),0,.35)); return master(sat(nz(y),1.5),'hit')
# ---------- arrowhit: tiny, quick ----------
def arrow1(r):
    # into a body
    y=mix(.16,(slap(r,600,2800,.03),0,1.),(punch(r,230,115,.035,.5),0,.6),(brk(r,[(0,6,.002,1.)],1500,4200,.003),0,.45)); return master(y,'hit',wet=.05)
# ---------- parry: turned aside, and the answer ----------
def parry1(r):
    # blade on blade, then a hard cut on plate
    b=r.j(.125,.06); y=mix(.42,(steel(r,111,1750,.09,14,6.,.2),0,.6),(slap(r,1200,5000,.012),0,.35),(steel(r,112,820,.07,18,9.),b,.9),(slap(r,700,3600,.028),b,.6),(punch(r,210,90,.05),b,.45)); return master(y,'hit',hold=b+.04,fall=.25)
def parry2(r):
    # steel slides down steel, then the point goes in
    L=r.j(.1,.05); b=L+.02; s=scrape(r,L,2200,4300,r.j(640,.1),8000,.3)*np.interp(np.arange(n_(L))/n_(L),[0,.02,.8,1],[.5,1,.8,0]); y=mix(.38,(steel(r,113,2300,.05,10,4.,.15),0,.4),(s,0,.6),(slap(r,550,2800,.035),b,1.),(timber(r,114,620,.03),b,.45),(punch(r,195,80,.055),b,.6)); return master(y,'hit')
def parry5(r):
    # two light flicks of thin blades: tik, tak
    b=r.j(.09,.06); y=np.zeros(n_(.32))
    for a,g,f in((0,.65,2350),(b,1.,1650)): add(y,steel(r,120,f,.04,9,4.5,.13,fall=.35),a,.75*g); add(y,timber(r,121,f*.48,.018),a,.55*g); add(y,slap(r,1500,6000,.008),a,.35*g); add(y,punch(r,230,130,.028),a,.25*g)
    return master(y,'hit')
