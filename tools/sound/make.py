# The first fourteen sounds. Each maker takes a random source and returns one take; every take differs a little.
from syn import *
def sword(r):
    # a blade caught on armour: swish, bite of contact, two pieces of steel ringing together, a body behind it
    s=.8; y=np.zeros(n_(s)); w=r.u(.035,.05); add(y,swish(r,w+.05,900,r.j(4200,.2),.8,.8),0,.10); at=w
    f=r.u(1350,2300)
    add(y,click(r,1.4,2500,15000),at,.95)
    add(y,metal(r,.72,f,18,r.u(.5,.85),1.12,14000),at,.72)
    add(y,metal(r,.6,f*r.u(.42,.62),9,r.u(.3,.5),.85,7000),at+.0006,.26)
    if r.random()<.5: add(y,metal(r,.25,f*r.u(1.1,1.4),10,.12,1.,12000),at+r.u(.018,.04),.3)        # the blades chatter
    add(y,burst(r,.12,2200,12000,.001,.07),at,.34); add(y,flesh(r),at,.17); add(y,thump(r,.12,190,95,.02,.09),at,.13)
    return air(sat(y,1.3),.10)
def bite(r,p=dict(f0=100.,nz=.9,rough=.6,k=1.15,hiss=.9,v=.6,d=.18,dec=.16,bend=.35,snap=.8,rip=.35)):
    # teeth and claws: a short throaty snarl, the jaws shutting, cloth and hide tearing
    s=.62; t=T(s); y=np.zeros(len(t)); d=p['d']*r.u(.85,1.15); f0=p['f0']*r.u(.87,1.15)
    q=f0*(1+p['bend']*np.sin(np.pi*np.clip(t/d,0,1)))*slow(r,s,70,.12); ph=np.cumsum(q)/SR
    amp=np.exp(-(ph%1)*3.5)*(1+p['rough']*np.sin(np.pi*ph+r.u(0,3)))*slow(r,s,90,p['rough']*.8)     # the throat flutters, never evenly
    g=amp*((1-p['nz'])*(np.exp(-(ph%1)*9)-.11)*4+p['nz']*r.standard_normal(len(t)))
    k=p['k']*r.u(.92,1.08); v=np.zeros(len(t))
    for c,w,a in [(520*k,200,1.),(1150*k,320,.8),(2300*k,600,.5),(3600*k,1400,p['hiss'])]: v+=a*bp(g,c-w/2,c+w/2,1)
    v*=curve(s,[(0,0),(.035,.7),(d*.8,1),(d,.7),(d+p['dec'],0),(s,0)]); v/=np.abs(v).max(); add(y,sat(v,2.2),0,p['v'])
    a=r.u(.05,.065); add(y,wood(r,.08,r.u(700,1000),.03,8,.9),a,p['snap']); add(y,wood(r,.08,r.u(1200,1700),.02,8,.9),a+r.u(.008,.016),p['snap']*.7); add(y,click(r,1.2,2000,9000),a,.35)
    rip=noise(r,.17,lambda q,f: hump(f,1500+2600*q/.17,.9)*np.clip(1-q/.17,0,1)**1.3)*slow(r,.17,170,.7)
    add(y,rip/np.abs(rip).max(),a+.006,p['rip']); add(y,flesh(r,.14,.85),a,.6); add(y,thump(r,.12,170,85,.02,.08),a,.35)
    return air(y,.08)
def spear(r):
    # a long shaft driven home: a quick rush of air, the point going in, the wood knocking
    s=.5; y=np.zeros(n_(s)); a=r.u(.045,.06)
    add(y,swish(r,a+.05,500,r.j(1900,.2),.72,1.),0,.34)
    add(y,click(r,1.,1500,9000),a,.35); add(y,flesh(r,.15,.9),a,.85); add(y,thump(r,.2,r.j(125,.1),72,.03,.12,320,1.3),a,.6)
    add(y,wood(r,.25,r.u(300,390),.10,8,.6),a+.003,.55); add(y,wood(r,.2,r.u(620,760),.06,7,.7),a+r.u(.03,.05),.22)
    add(y,metal(r,.18,r.u(2600,3500),7,.09,.9),a,.13); add(y,grit(r,.2,6,0,.13,900,2600,'wood',.02),a+.02,.16)
    return air(y,.09)
def talon(r,p=dict(wing=.62,wf=300.,ww=.09,sl=.5,sf=3600.,sw=.6,sd=.05,scr=.45,scf=1500.,body=.25)):
    # a flyer's pass: the wing beating down, then claws raking across
    s=.6; y=np.zeros(n_(s)); w=p['ww']*r.u(.9,1.1); a=0.
    for k in range(1):
        wing=noise(r,w,lambda t,f: np.sin(np.pi*np.clip(t/w,0,1))**1.4*(hump(f,p['wf']*(1+.6*t/w),1.)+.5*hump(f,p['wf']*3,1.))); add(y,wing/np.abs(wing).max(),a,p['wing']*(.75+.25*k)); add(y,thump(r,.1,120,70,.03,.08,200,.8),a+w*.35,.25); a+=min(.06,w*.7)
    for k in range(3):
        L=p['sd']*r.u(.85,1.2); add(y,swish(r,L,p['sf']*.42,p['sf']*r.u(.8,1.25),.4,p['sw'],.2),a+k*r.u(.016,.024),p['sl']*(1-.15*k))
    add(y,flesh(r,.13,1.1),a+.03,p['body']); scr=noise(r,.16,lambda t,f: np.clip(t/.01,0,1)*np.exp(-t/.045)*(hump(f,p['scf'],.9)+.5*hump(f,p['scf']*2.3,.7)))*slow(r,.16,140,.6); add(y,scr/np.abs(scr).max(),a+.02,p['scr'])
    return air(y,.09)
def bow(r):
    # string let go: the limbs' dull knock, a short buzz of the string, the arrow leaving
    s=.5; y=np.zeros(n_(s)); t=T(.22); f=r.u(118,150)
    add(y,wood(r,.16,r.u(210,280),.09,8,.6),0,.75); add(y,thump(r,.16,r.j(135,.1),92,.03,.10,320,1.4),0,.42); add(y,burst(r,.12,110,480,.001,.07),0,.38); add(y,click(r,1.2,1200,8000),0,.42)
    st=sum((1/h**1.15)*np.sin(2*np.pi*f*h*np.sqrt(1+.0009*h*h)*t+r.u(0,6))*np.exp(-6.91*t/(.16/(1+.09*h))) for h in range(1,22)); st*=(1-.35*np.exp(-t/.01)); add(y,st/np.abs(st).max(),.001,.42)
    add(y,burst(r,.03,1800,6500,.001,.018),.002,.35)
    fly=noise(r,.24,lambda q,f: np.clip(q/.02,0,1)*np.exp(-q/.06)*(hump(f,3000-1500*q/.24,.7)+.3*hump(f,6000,.6)))*slow(r,.24,60,.25); add(y,fly/np.abs(fly).max(),.012,.30)
    return air(y,.08)
def arrowhit(r):
    # an arrow stopping dead: a dry knock, then the shaft shivering
    s=.35; y=np.zeros(n_(s)); f=r.u(430,640); t=T(.2)
    add(y,wood(r,.14,f,.05,9,.75),0,.9); add(y,thump(r,.1,200,130,.02,.05,500,1.6),0,.30); add(y,burst(r,.09,180,900,.001,.045),0,.42); add(y,click(r,.8,1800,10000),0,.42); add(y,burst(r,.05,900,4500,.001,.025),0,.3)
    q=r.u(38,55); sh=np.sin(2*np.pi*f*.62*t)*.6+np.sin(2*np.pi*f*1.31*t+1)*.4; sh*=np.abs(np.sin(np.pi*q*t))**1.5*np.exp(-6.91*t/.17); add(y,sh,.006,.20)
    add(y,grit(r,.1,4,0,.07,1200,3000,'wood',.015),.01,.10)
    return air(y,.07)
def heavy(r):
    # a maul or hammer landing: air, great weight, a crack, armour jumping
    s=.8; y=np.zeros(n_(s)); a=r.u(.05,.065)
    add(y,swish(r,a+.06,220,r.j(700,.15),.75,1.1),0,.30)
    add(y,thump(r,.42,r.j(128,.1),46,.035,.34,190,.7),a,1.); add(y,flesh(r,.2,.7),a,.8); add(y,burst(r,.22,180,900,.002,.16),a,.45)
    add(y,click(r,2.2,900,7000),a,.55); add(y,wood(r,.2,r.u(230,300),.09,9,.8),a+.002,.4); add(y,metal(r,.25,r.u(520,760),9,.11,.5,3200),a+.004,.13)
    dust=noise(r,.4,lambda t,f: np.clip(t/.03,0,1)*np.exp(-t/.11)*hump(f,700,1.5))*slow(r,.4,70,.55); add(y,dust/np.abs(dust).max(),a+.02,.42); add(y,grit(r,.36,9,.0,.30,300,1100,'stone',.018),a+.05,.22)
    return air(sat(y,1.7),.12,.45,3500)
def fire(r,p=dict(att=.11,mid=520.,md=.19,ld=.26,hi=.30,hd=.2,sl1=.38,sl2=.2,wh=.5,cr=.3,rate=85.,clo=900.,chi=7000.,cd=.4)):
    # a gout of flame: a soft whump as it catches, a rolling roar, sparks popping
    s=1.05; y=np.zeros(n_(s)); fl=slow(r,s,14,p['sl1'])*slow(r,s,40,p['sl2'])
    rr=noise(r,s,lambda t,f: np.clip(t/p['att'],0,1)**1.2*(np.exp(-t/p['md'])*hump(f,p['mid'],1.5)+.9*np.exp(-t/p['ld'])*hump(f,170,1.1)+p['hi']*np.exp(-t/p['hd'])*hump(f,2600,1.3))); add(y,rr/np.abs(rr).max()*fl,0,1.)
    add(y,thump(r,.3,105,52,.05,.24,160,.8),.4*p['att'],p['wh'])
    add(y,crackle(r,s,p['rate'],lambda t: min(1,t/.12)*np.exp(-t/p['cd']),p['clo'],p['chi']),0,p['cr'])
    return air(sat(y,1.3),.10,.4,3200)
def fall(r):
    # a fighter going down: knees, then the body, straps and mail settling, a puff of dirt
    s=.75; y=np.zeros(n_(s)); a=r.u(.10,.14)
    add(y,thump(r,.12,120,78,.02,.08,300,.9),0,.36); add(y,flesh(r,.1,.6),0,.28)
    add(y,thump(r,.26,r.j(108,.1),50,.028,.2,230,.9),a,.95); add(y,flesh(r,.18,.6),a,.6)
    for k in range(r.integers(5,9)): add(y,metal(r,.14,r.u(1500,4200),6,r.u(.04,.09),.8,9000),a+r.u(-.01,.22)**1.,r.u(.05,.15))
    dirt=noise(r,.3,lambda t,f: np.clip(t/.012,0,1)*np.exp(-t/.07)*(hump(f,1300,1.3)+.4*hump(f,3800,1.)))*slow(r,.3,90,.5); add(y,dirt/np.abs(dirt).max(),a+.004,.34)
    return air(y,.09)
def bolt(r):
    # the tower's crystal letting go: a glassy strike, a pulse of air, a shimmer falling away
    s=.8; y=np.zeros(n_(s)); f=r.u(880,1000); t=T(.55)
    F=f*np.array([1,1.5,2.02,2.74,3.76,5.1]); g=modes(r,.6,F,[1,.6,.55,.35,.22,.12],[.5,.42,.34,.26,.18,.12],hard=.2); add(y,g/np.abs(g).max(),.03,.30)
    add(y,swish(r,.42,480,r.j(1700,.12),.12,1.),0,.8); add(y,swish(r,.5,190,r.j(620,.12),.16,1.1),0,1.); add(y,thump(r,.22,120,72,.05,.16,200,1.2),.008,.30)
    sh=np.sin(2*np.pi*np.cumsum(f*2.0*np.exp(-t/.5))/SR)*np.exp(-t/.10)*(1+.5*np.sin(2*np.pi*31*t))*np.clip(t/.03,0,1); add(y,sh,.01,.10)
    return air(y,.16,.55,6000)
def ui_click(r):
    # a small wooden catch: down and seated
    y=np.zeros(n_(.2)); f=r.u(620,700)
    add(y,wood(r,.09,f,.035,8,.75),0,.6); add(y,click(r,.6,2500,11000),0,.22); g=r.u(.026,.032); add(y,wood(r,.12,f*.62,.05,8,.6),g,.9); add(y,click(r,.8,1500,7000),g,.18); add(y,thump(r,.07,190,120,.012,.05,400),g,.35)
    return air(y,.05,.2)
def ui_coin(r,p=dict(n=12.,lo=2300.,hi=3600.,dec=.12,ck=.5,bu=.35,gap=.03,pouch=.24,sp=1.47)):
    # a few coins dropped into a purse: each touch wakes a different edge of a different coin
    s=.85; y=np.zeros(n_(s)); at=0.; size=[r.u(p['lo'],p['hi']) for _ in range(4)]
    for k in range(int(p['n']*r.u(.88,1.12))):
        f=size[r.integers(4)]; F=f*np.array([1,p['sp'],p['sp']*1.42,p['sp']*1.74,p['sp']*2.2,p['sp']*2.8])*r.u(.99,1.01); A=np.array([.55,.9,1,.8,.55,.35])*r.u(.15,1,6); D=p['dec']*np.array([1,1.05,.9,.75,.6,.4])*r.u(.4,1.5)
        q=modes(r,.28,np.r_[F,F*r.u(1.003,1.009,6)],np.r_[A,A*r.u(.3,.9,6)],np.r_[D,D],hard=2.); q/=np.abs(q).max(); g=r.u(.3,1.)*max(.2,1-.045*k)
        add(y,q,at,g); add(y,click(r,.5,3000,16000),at,p['ck']*g); add(y,burst(r,.03,2500,9000,.0005,.018),at,p['bu']*g); at+=p['gap']*r.u(.3,1.7)*(1+.06*k)
    pouch=noise(r,.3,lambda t,f: np.sin(np.pi*np.clip(t/.3,0,1))*(hump(f,900,1.2)+.4*hump(f,2600,.9)))*slow(r,.3,70,.5); add(y,pouch/np.abs(pouch).max(),.02,p['pouch']); add(y,thump(r,.12,170,110,.02,.08,350,.9),.10,.24)
    return air(y,.07,.25,7000)
def ui_place(r):
    # a building set down: stone settling on earth, timbers knocking, two hammer taps
    s=1.15; y=np.zeros(n_(s)); add(y,thump(r,.45,r.j(112,.06),47,.04,.34,210,.8),0,1.); add(y,burst(r,.25,150,800,.002,.18),0,.45); add(y,click(r,2.,800,6000),0,.3)
    add(y,grit(r,.45,22,.0,.38,260,1300,'stone',.02),.012,.5); gr=noise(r,.5,lambda t,f: np.clip(t/.03,0,1)*np.exp(-t/.15)*(hump(f,620,1.4)+.3*hump(f,2400,1.)))*slow(r,.5,80,.6); add(y,gr/np.abs(gr).max(),.01,.42); add(y,wood(r,.22,r.u(240,290),.11,9,.7),.03,.4); add(y,wood(r,.2,r.u(330,400),.09,9,.7),.085,.3)
    for k,a in enumerate([.36+r.u(0,.02),.52+r.u(0,.02)]): f=r.u(520,570); add(y,wood(r,.16,f,.07,9,.8),a,.55-.12*k); add(y,click(r,.9,1800,9000),a,.25); add(y,metal(r,.2,r.u(2300,2700),6,.10,.8,8000),a,.08)
    return air(sat(y,1.4),.12,.4,4000)
def horn(r,p=dict(f0=146.8,cut=520.,open=2600.,roll=.35,lip=620.,lipg=1.1,vib=.0035,scoop=.1,wet=.3,drive=1.5,br=.05,att=.12)):
    # a war horn over the field: two horns a hair apart, the breath first, brighter as it is blown harder
    s=1.55; t=T(s); f0=p['f0']
    def one(det,dl,mul,g):
        e=curve(s,[(0,0),(dl+.03,.12),(dl+p['att'],.8),(dl+.4,1),(1.0,.92),(1.18,.55),(1.42,0),(s,0)])*slow(r,s,9,.04)
        q=f0*mul*det*curve(s,[(0,1-p['scoop']),(dl+.05,1-p['scoop']*.6),(dl+.16,1),(1.05,1),(1.4,.975),(s,.97)])*(1+p['vib']*np.sin(2*np.pi*5.1*t+dl*9)*np.clip((t-.4)/.3,0,1)); ph=2*np.pi*np.cumsum(q)/SR; o=np.zeros(len(t))
        for h in range(1,32):
            fr=f0*mul*h; a=h**-p['roll']*np.exp(-fr/(p['cut']+p['open']*e**1.4))*(1+p['lipg']*hump(fr,p['lip'],.6)+.5*hump(fr,p['lip']*2.2,.5))
            o+=a*np.sin(h*ph)                                              # the lips' pulse: every overtone in step
        br=bp(r.standard_normal(len(t)),350,2400,1); return g*e*(o/6+p['br']*br*(1+2*np.exp(-t/.08)))
    y=one(1,0,1.,1.)+one(1.0045,.03,1.,.7)+one(.998,.06,1.5,.42)
    return air(sat(y/np.abs(y).max(),p['drive']),p['wet'],1.1,2600,.03)
ALL={'sword':(sword,6),'bite':(bite,6),'spear':(spear,5),'talon':(talon,5),'bow':(bow,5),'arrowhit':(arrowhit,5),'heavy':(heavy,5),'fire':(fire,5),'fall':(fall,5),'bolt':(bolt,4),'ui_click':(ui_click,3),'ui_coin':(ui_coin,3),'ui_place':(ui_place,3),'horn':(horn,1)}
TUNED={}
try:
    import json,os
    TUNED=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'tuned.json')))
except OSError: pass
def take(name,v): return fin(ALL[name][0](Rng([v+1,sum(map(ord,name))]),**({'p':TUNED[name]} if name in TUNED else {})))
if __name__=='__main__':
    import sys,soundfile as sf
    out=sys.argv[1]
    for n in sys.argv[2:] or ALL:
        for v in range(ALL[n][1]): sf.write(f'{out}/{n}_{v}.wav',take(n,v),SR,subtype='PCM_16')
