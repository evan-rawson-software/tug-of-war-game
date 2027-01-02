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
# ---------- the rest: siege, spells, abilities, towers, menus ----------
def launch(r):
    # a catapult letting go: the catch, the arm slamming its crossbeam, ropes creaking back
    s=.8; y=np.zeros(n_(s)); add(y,wood(r,.1,r.u(520,640),.04,8,.8),0,.35); add(y,click(r,1.,1500,8000),0,.2); a=r.u(.05,.065)
    add(y,swish(r,.2,260,r.j(900,.15),.35,1.1),0,.45); add(y,thump(r,.3,r.j(110,.1),66,.03,.18,380,1.8),a,.7); add(y,burst(r,.18,120,700,.0015,.11),a,.55); add(y,wood(r,.3,r.u(150,190),.17,10,.7),a,.95); add(y,wood(r,.2,r.u(290,350),.09,8,.7),a+.018,.45)
    t=T(.32); ph=np.cumsum(curve(.32,[(0,r.u(60,75)),(.16,r.u(95,115)),(.32,r.u(50,65))])*slow(r,.32,40,.12))/SR
    cr=bp((np.exp(-(ph%1)*6)+.15)*r.standard_normal(len(t)),600,2600,1)*np.sin(np.pi*t/.32)**1.5; add(y,cr/np.abs(cr).max(),a+.10,.16)
    return air(sat(y,1.3),.11,.4,3600)
def cartroll(r):
    # the siege cart under way: iron tyres grinding over stones, one dry axle that groans and then squeals each time the wheel comes round, boards knocking
    s=2.6; y=np.zeros(n_(s)); t=T(s); fade=np.clip(t/.25,0,1)*np.clip((s-t)/.45,0,1)
    d=noise(r,s,lambda t,f: hump(f,110,1.)+.40*hump(f,330,1.1)+.05*hump(f,1500,1.))*slow(r,s,7,.35)*slow(r,s,28,.25); add(y,d/np.abs(d).max()*fade,0,.80)
    for k in range(3):
        L=r.u(.42,.55); at=.18+.76*k+r.u(-.04,.04); f0=r.u(85,105); q=T(L); u=q/L     # wood on wood sticks and lets go, faster and faster: that is the groan
        ph=np.cumsum(curve(L,[(0,f0*.62),(L*.35,f0),(L*.7,f0*1.55),(L,f0*1.2)])*slow(r,L,26,.10))/SR; x=np.exp(-(ph%1)*7)-.14+.05*r.standard_normal(len(q))
        c=sum(a*bp(x,c*.88,c*1.13,1) for c,a in ((290,1.),(610,.9),(1180,.55),(2050,.22)))*np.sin(np.pi*u)**.8; add(y,c/np.abs(c).max(),at,.42*r.u(.8,1.))
        add(y,wood(r,.16,r.u(170,230),.07,8,.6),at+L*.9,.34); add(y,thump(r,.2,95,58,.03,.13,260,1.2),at+L*.9,.42)
    for k in range(9): add(y,wood(r,.09,r.u(260,520),.03,7,.5),r.u(.1,s-.5),r.u(.05,.14))
    add(y,grit(r,s-.3,34,.05,s-.5,300,1300,'stone',.012,1.),0,.10); return air(sat(y*1.0,1.2),.11,.4,3200)
def crash(r):
    # a boulder landing: the ground takes it, it splits, pieces and dust scatter
    s=1.6; y=np.zeros(n_(s)); add(y,thump(r,.7,r.j(100,.08),36,.05,.5,190,1.6),0,.9); add(y,burst(r,.6,60,420,.006,.45),0,.9); add(y,click(r,3.,400,2600),0,.16)
    for k in range(5): add(y,stone(r,.1,r.u(180,380),.03),r.u(0,.07),.3)
    add(y,grit(r,1.1,60,.03,.95,150,700,'stone',.012,1.2),.01,.16)
    d=noise(r,1.5,lambda t,f: np.clip(t/.10,0,1)*np.exp(-t/.36)*(hump(f,130,1.2)+.5*hump(f,420,1.5)+.10*hump(f,2200,1.)))*slow(r,1.5,9,.25)*slow(r,1.5,45,.2); add(y,d/np.abs(d).max(),.01,1.5)
    return air(sat(y,1.8),.14,.55,3000)
def cannon(r):
    # the dawn cannon: a deep boom with a bright edge, and a ringing barrel
    s=1.1; y=np.zeros(n_(s)); add(y,thump(r,.6,r.j(125,.06),38,.05,.45,260,1.9),0,.8); add(y,burst(r,.4,80,1600,.0015,.24),0,1.); add(y,click(r,3.,900,9000),0,.6)
    add(y,modes(r,.7,r.u(300,340)*np.array([1,1.51,2.4,3.3,4.6]),[1,.7,.5,.35,.2],[.5,.42,.3,.22,.15],hard=.5)/2.4,0.004,.10)
    d=noise(r,1.,lambda t,f: np.clip(t/.02,0,1)*np.exp(-t/.26)*(hump(f,140,1.2)+.7*hump(f,480,1.5)))*slow(r,1.,14,.35); add(y,d/np.abs(d).max(),.01,1.)
    add(y,modes(r,.6,[1320,1980,2645],[1,.7,.5],[.45,.4,.3],hard=.05)/2,.03,.05)
    return air(sat(y,2.),.2,.8,2800)
def gun(r):
    # a tower's gun (Evan, 2026-12-26: use "one of the old sounds from before"): the dawn cannon made smaller, half as fast again and cut short, so that four towers can fire at once
    x=lp(np.r_[cannon(r),np.zeros(100)],12000,4); x=np.interp(np.arange(0,len(x)-1,1.5),np.arange(len(x)),x)[:n_(.55)]; t=np.arange(len(x))/SR
    return x*np.exp(-np.maximum(0,t-.09)/.13)*np.clip((.55-t)/.08,0,1)
def crossbow(r):
    # a machine's bolt: a steel catch, the arms cracking forward, the bolt away
    s=.4; y=np.zeros(n_(s)); add(y,metal(r,.12,r.u(1700,2200),8,.06,.9,9000),0,.32); add(y,click(r,.8,2000,12000),0,.45); a=.014
    add(y,wood(r,.16,r.u(330,400),.06,9,.85),a,.85); add(y,burst(r,.08,250,1200,.001,.05),a,.5); add(y,metal(r,.2,r.u(620,760),7,.10,.7,4500),a,.22)
    f=noise(r,.2,lambda q,f: np.clip(q/.015,0,1)*np.exp(-q/.045)*hump(f,3400-2200*q/.2,.7)); add(y,f/np.abs(f).max(),a+.006,.30)
    return air(y,.08)
def rock(r):
    # a small stone fist: rock on armour, a few chips
    s=.4; y=np.zeros(n_(s)); add(y,swish(r,.08,300,900,.7,1.),0,.18); a=.035
    add(y,stone(r,.14,r.u(330,460),.05,10),a,.8); add(y,stone(r,.1,r.u(700,900),.03,9),a+.002,.4); add(y,thump(r,.16,r.j(150,.1),80,.02,.10,300,1.3),a,.6); add(y,flesh(r,.12,.8),a,.4); add(y,click(r,1.4,1200,8000),a,.3)
    add(y,grit(r,.2,7,0,.15,500,1900,'stone',.018),a+.015,.28)
    return air(sat(y,1.4),.09)
def frost(r):
    # ice forming and biting: a crisp crack, splinters, cold breath
    s=.8; y=np.zeros(n_(s))
    for k,a in enumerate([0,r.u(.018,.03),r.u(.04,.06),r.u(.08,.13),r.u(.15,.22)]): add(y,click(r,1.2,1800,14000),a,.75-.12*k); add(y,stone(r,.08,r.u(1100,2200),.016,12),a,.7-.12*k)
    F=np.exp(r.u(np.log(2800),np.log(9500),18)); 
    for f in F: add(y,modes(r,.3,[f,f*1.007],[1,.6],[r.u(.02,.09)]*2,hard=2.),r.random()**1.8*.34,.10*(3000/f)**.4)
    b=noise(r,.7,lambda t,f: np.clip(t/.04,0,1)*np.exp(-t/.16)*(hump(f,5200-2500*t,.9)+.5*hump(f,900,1.1))); add(y,b/np.abs(b).max(),0,.42); add(y,thump(r,.14,170,90,.03,.09,400,1.3),0,.35)
    return air(y,.18,.6,8000)
def storm(r):
    # lightning jumping: a hard snap, a ragged buzz that tears off
    s=.55; y=np.zeros(n_(s)); add(y,click(r,2.,1200,14000),0,.9); t=T(.34); z=np.zeros(len(t)); k=0
    while k<len(t):                                                       # the arc strikes again and again at uneven moments
        L=int(r.exponential(.0045)*SR)+30; m=min(len(t)-k,int(.004*SR)); z[k:k+m]+=r.standard_normal(m)*np.exp(-np.arange(m)/(.0011*SR))*r.u(.3,1.); k+=L
    z=bp(z,700,9000,1)*np.exp(-t/.085)*slow(r,.34,55,.5); add(y,z/np.abs(z).max(),.002,.75)
    add(y,burst(r,.12,180,900,.001,.07),0,.4); add(y,thump(r,.14,150,70,.03,.1,250,1.2),0,.35)
    return air(sat(y,1.5),.16,.6,5000)
def shadow(r):
    # a curse: breath drawn in, a dark swell, whispers falling away
    s=.95; y=np.zeros(n_(s)); t=T(.8); f=r.u(66,78)
    d=sum(np.sin(2*np.pi*np.cumsum(f*h*(1-.12*t/.8))/SR+r.u(0,6))*h**-1.1 for h in (1,1.498,2.02,2.53)); d=bp(d,60,900,1)*np.clip(t/.09,0,1)*np.exp(-t/.2)*slow(r,.8,18,.25); add(y,d/np.abs(d).max(),0,.30)
    w=noise(r,.85,lambda q,f: np.clip(q/.05,0,1)*np.exp(-q/.2)*(hump(f,760*np.exp(-q*1.3),.6)+.55*hump(f,1900*np.exp(-q*.9),.45)+.3*hump(f,3300,.5)))*slow(r,.85,24,.55); add(y,w/np.abs(w).max(),0,.9)
    add(y,thump(r,.25,105,55,.05,.2,180,1.2),.03,.5)
    return air(y,.3,.9,2600)
def light(r):
    # a small blessing or a holy strike: warm bells swelling in, a clean breath of air
    s=1.1; y=np.zeros(n_(s)); f=r.choice([587.3,659.3])*r.u(.996,1.004)
    for k,(m,g) in enumerate([(1,1.),(1.5,.7),(2,.55),(3,.28)]):
        q=modes(r,.9,[f*m,f*m*1.004,f*m*2.01],[1,.6,.25],[.75/(1+.3*k)]*3,hard=.12); q*=np.clip(T(.9)/.006,0,1); add(y,q/np.abs(q).max(),.012*k,.42*g)
    b=noise(r,.6,lambda t,f: np.clip(t/.06,0,1)*np.exp(-t/.13)*(hump(f,1500,1.2)+.5*hump(f,5500,.8))); add(y,b/np.abs(b).max(),0,.20); add(y,click(r,1.,2500,12000),0,.10)
    return air(y,.28,.9,5500)
def howl(r,p=dict(top=408.,n=.073,ro=.014,su=.5,fm=1.737,h1=.474,h2=0.,br=0.,rise=.518,vib=0.,wet=.177)):
    # a wolf calling the pack: up, held, sinking, mouth rounding at the end
    s=1.9; t=T(s); q=p['top']*r.u(.92,1.1); L=s*r.u(.78,.86); f0=curve(s,[(0,q*.62),(p['rise'],q),(L*.55,q*.97),(L,q*.68),(s,q*.6)],True)*(1+p['vib']*np.sin(2*np.pi*5.2*t+r.u(0,6))*np.clip(t/.5,0,1))
    o=np.interp(t,[0,p['rise'],L*.6,L,s],[.1,1,.8,.2,0]); m=p['fm']*r.u(.96,1.04)
    v=voice(r,s,f0,[((420+300*o)*m,190,1.),((820+420*o)*m,240,.7),(2500*m,400,p['h1']),(3600*m,800,p['h2'])],p['n'],p['ro'],np.interp(t,[0,.12,p['rise'],L*.6,L,s],[0,.5,1,.8,0,0]),p['su'])
    v=v+p['br']*nz(noise(r,s,lambda a,f: hump(f,1800*m,1.1)*np.clip(a/.2,0,1)*np.clip((L-a)/.5,0,1)))
    return air(v,p['wet'],.8,2600)
def quake(r):
    # the ground heaving: a deep blow, then a rolling rumble with stones shifting
    s=1.15; y=np.zeros(n_(s)); add(y,thump(r,.55,r.j(92,.08),36,.06,.45,130,1.),.02,1.)
    b=noise(r,1.1,lambda t,f: np.clip(t/.05,0,1)*np.exp(-t/.26)*(hump(f,95,1.1)+.55*hump(f,320,1.3)))*slow(r,1.1,17,.5); add(y,b/np.abs(b).max(),0,.9); add(y,burst(r,.2,150,800,.002,.12),.02,.5)
    add(y,grit(r,.75,26,.0,.62,220,1100,'stone',.024),.03,.45)
    return air(sat(y,1.7),.13,.5,2400)
def shield(r):
    # a fist on a shield: wood and iron together, a challenge
    s=.8; y=np.zeros(n_(s))
    for a,g in [(0,1.),(r.u(.15,.17),.8)]:
        add(y,wood(r,.25,r.u(190,230),.12,10,.8),a,.8*g); add(y,metal(r,.4,r.u(520,640),12,.32,.75,6000),a,.42*g); add(y,click(r,1.6,1200,9000),a,.35*g); add(y,thump(r,.18,150,85,.02,.12,320,1.2),a,.55*g)
    return air(sat(y,1.3),.14,.5,4200)
def bless(r):
    # light spreading over the ground: soft bells opening upward over a held, distant choir
    s=1.9; y=np.zeros(n_(s)); f=293.7; t=T(1.7); e=np.clip(t/.22,0,1)**1.3*np.exp(-t/.42); v=np.zeros(len(t))
    for m in (1,1.5,2):
        for k in range(5):                                                  # each voice wanders on its own
            p=f*m*(1+r.u(-.006,.006))*(1+.006*np.sin(2*np.pi*r.u(4.4,5.8)*t+r.u(0,6)))*slow(r,1.7,5,.003); ph=np.cumsum(p)/SR+r.random()
            v+=sum(np.sin(2*np.pi*h*ph)*h**-1.1*(hump(f*m*h,620,.55)+.7*hump(f*m*h,1150,.4)+.25*hump(f*m*h,2700,.4)) for h in range(1,10))/m**.5
    v=v*e; add(y,v/np.abs(v).max(),0,.55)
    for k,m in enumerate([2,2.5,3,4]): q=modes(r,1.2,f*m*np.array([1,1.004,2.76]),[1,.7,.18],[.9,.8,.3],hard=.15); add(y,q/np.abs(q).max(),.06*k,.20)
    sh=noise(r,1.2,lambda t,f: np.clip(t/.18,0,1)*np.exp(-t/.3)*hump(f,6000,.8))*slow(r,1.2,22,.4); add(y,sh/np.abs(sh).max(),0,.08); return air(y,.38,1.3,4200)
def charge(r):
    # a charge striking home: two hoofbeats of rush, then horse, lance and armour at once
    s=.95; y=np.zeros(n_(s)); a=r.u(.055,.07); add(y,swish(r,a+.09,280,1300,.7,1.2),0,.45); add(y,thump(r,.12,140,80,.02,.08,380,1.4),0,.4)
    add(y,thump(r,.45,r.j(125,.06),44,.04,.34,200,1.),a,1.); add(y,flesh(r,.2,.8),a,.65); add(y,wood(r,.3,r.u(260,330),.11,10,.8),a,.6); add(y,metal(r,.45,r.u(800,1100),13,.3,.85,8000),a+.003,.34); add(y,click(r,2.,1200,9000),a,.55)
    add(y,wood(r,.12,r.u(700,900),.04,9,.9),a+r.u(.03,.05),.4); add(y,grit(r,.3,7,0,.22,700,2600,'wood',.02),a+.03,.25)
    return air(sat(y,1.7),.14,.5,3800)
def chain(r):
    # a chain thrown and hauled in: it runs out whirring, the hook bites (.2 s), the links rattle back hand over hand, and it lands (.7 s)
    s=1.15; y=np.zeros(n_(s)); add(y,swish(r,.24,500,r.j(2300,.12),.8,.9),0,.5); at=.015
    while at<.19: f=r.u(2100,3600); add(y,metal(r,.07,f,7,.04,.8,11000),at,r.u(.12,.24)); add(y,click(r,.6,2500,11000),at,.10); at+=r.u(.012,.022)
    add(y,metal(r,.4,r.u(1050,1300),13,.2,.85,9000),.2,.62); add(y,click(r,1.6,1500,11000),.2,.6); add(y,flesh(r,.15,.9),.2,.45); add(y,thump(r,.16,150,80,.02,.1,360,1.3),.2,.5)
    at=.25; k=0
    while at<.68:                                                            # each link that comes in knocks on the last one: heavier and quicker towards the end
        f=r.u(1250,2300)*(1-.12*(k%2)); g=r.u(.3,.5)*(.75+.5*(at-.25)/.43); add(y,metal(r,.12,f,10,.06,.8,9000),at,g); add(y,wood(r,.05,f*.42,.025,6,.8),at,g*.5); add(y,click(r,.8,2000,10000),at,g*.4); at+=r.u(.026,.042); k+=1
    d=noise(r,.47,lambda t,f: np.clip(t/.05,0,1)*hump(f,700,1.2))*slow(r,.47,45,.5); add(y,d/np.abs(d).max(),.22,.16)          # whoever is on it scraping over the stones
    add(y,thump(r,.35,r.j(118,.07),48,.04,.24,220,1.1),.7,.85); add(y,flesh(r,.18,.85),.7,.5); add(y,metal(r,.22,r.u(1000,1500),9,.12,.8,8000),.71,.22); add(y,grit(r,.25,7,0,.18,800,2600,'stone',.02),.72,.22)
    return air(sat(y,1.5),.12,.5,4500)
def snap(r):
    # a snare: the spring lets go and two iron jaws bang shut, then the chain settles
    s=.62; y=np.zeros(n_(s)); a=r.u(.026,.034); add(y,swish(r,a+.05,900,3600,.75,.8),0,.28); add(y,click(r,1.,2500,11000),0,.3)
    add(y,metal(r,.3,r.u(880,1050),12,.13,.85,8500),a,.8); add(y,metal(r,.22,r.u(1500,1750),9,.08,.9,9000),a+.004,.45); add(y,click(r,2.,1400,10000),a,.8); add(y,wood(r,.1,r.u(420,500),.035,8,.8),a,.55); add(y,thump(r,.16,170,80,.018,.1,320,1.3),a,.7)
    add(y,metal(r,.16,r.u(1000,1200),9,.06,.8,7000),a+r.u(.055,.07),.22)
    at=a+.15
    for k in range(r.integers(3,5)): add(y,metal(r,.07,r.u(2100,3300),6,.03,.9,9000),at,.1*(1-.18*k)); at+=r.u(.03,.06)
    return air(sat(y,1.5),.08,.35,4500)
def blast(r):
    # something bursting into flame: a hard bang, a ball of fire rolling up, embers
    s=1.35; y=np.zeros(n_(s)); add(y,thump(r,.6,r.j(120,.08),36,.05,.48,180,1.),0,1.); add(y,burst(r,.3,140,1800,.002,.18),0,.8); add(y,click(r,3.,700,7000),0,.4)
    b=noise(r,1.3,lambda t,f: np.clip(t/.05,0,1)*np.exp(-t/.25)*(hump(f,240-90*t,1.3)+.6*hump(f,900*np.exp(-t),1.3)+.12*hump(f,3500,1.)))*slow(r,1.3,15,.4)*slow(r,1.3,42,.22); add(y,b/np.abs(b).max(),0,1.)
    add(y,crackle(r,1.2,70,lambda t: min(1,t/.1)*np.exp(-t/.4),700,6000),.05,.18)
    return air(sat(y,1.9),.18,.8,2600)
def pop(r):
    # a unit that splits: it swells with a squeak, pops like a cork, and two small ones hop out of it, the second a little higher
    s=.42; y=np.zeros(n_(s)); a=r.u(.082,.094); t=T(a); q=curve(a,[(0,r.u(170,200)),(a,r.u(400,470))],True); ph=2*np.pi*np.cumsum(q)/SR
    add(y,(np.sin(ph)+.45*np.sin(2*ph)+.2*np.sin(3*ph))*(t/a)**1.6*np.clip((a-t)/.004,0,1),0,.24)
    t=T(.14); f=r.u(330,390); k=np.sin(2*np.pi*np.cumsum(f+r.u(700,850)*(1-np.exp(-t/.016)))/SR)*ad(.14,.0012,.10); add(y,k,a,1.)          # the hollow of it, sliding up as a bubble's does
    add(y,burst(r,.05,700,5200,.0008,.022),a,.55); add(y,click(r,1.,1800,9000),a,.4); add(y,thump(r,.12,210,105,.02,.08,420,.8),a,.55)
    at=a+r.u(.085,.1); g=r.u(560,640)
    for m,l in [(1,.34),(1.26,.30)]:
        t=T(.09); add(y,np.sin(2*np.pi*np.cumsum(g*m*(1+.75*(1-np.exp(-t/.022))))/SR)*ad(.09,.003,.075),at,l); at+=r.u(.062,.075)
    return air(sat(y,1.3),.07,.25,5000)
def bones(r):
    # bones clattering together as something stands up
    s=.9; y=np.zeros(n_(s)); at=0.
    for k in range(r.integers(11,15)):
        f=np.exp(r.u(np.log(620),np.log(1900))); add(y,wood(r,.14,f,r.u(.035,.07),9,1.1),at,r.u(.35,1.)*(1-.035*k)); add(y,click(r,.6,2500,10000),at,.12); at+=r.u(.012,.075)
    d=noise(r,.6,lambda t,f: np.sin(np.pi*np.clip(t/.6,0,1))*hump(f,600,1.4))*slow(r,.6,50,.5); add(y,d/np.abs(d).max(),0,.22); add(y,thump(r,.2,110,65,.03,.15,260,1.2),.02,.35)
    return air(y,.15,.5,4000)
def muster(r):
    # a wave leaping out of its buildings: a few rushes of air one after another, then feet coming down all over the place, a little gear shaking
    s=1.5; y=np.zeros(n_(s)); at=0.
    for k in range(5): add(y,swish(r,r.u(.26,.34),r.u(260,420),r.j(1500+140*k,.15),.45,.95),at,.42-.03*k); at+=r.u(.055,.08)
    for k in range(15):
        a=.36+.62*r.random()**.85; g=r.u(.4,1.)
        add(y,thump(r,.16,r.j(150,.2),r.j(76,.15),.025,.11,420,1.3),a,.55*g); add(y,flesh(r,.1,.7),a,.16*g)
        if r.random()<.4: add(y,metal(r,.14,r.u(2200,3600),6,.07,.8,9000),a+.01,.035*g)
        elif r.random()<.5: add(y,wood(r,.12,r.u(380,700),.05,7,.7),a+.01,.10*g)
    add(y,grit(r,.8,26,0,.7,500,1900,'stone',.015),.4,.10)
    return air(sat(y,1.3),.13,.45,3600)
def land(r):
    # one of them landing on its feet
    s=.5; y=np.zeros(n_(s)); add(y,swish(r,.13,300,r.j(1200,.2),.7,.9),0,.22); a=.09
    add(y,thump(r,.24,r.j(165,.12),74,.03,.16,420,1.2),a,.9); add(y,flesh(r,.14,.8),a,.42); add(y,click(r,1.4,900,5000),a,.12); add(y,grit(r,.28,9,0,.2,520,1900,'stone',.015),a+.01,.2)
    return air(sat(y,1.3),.12,.4,3400)
def colossus(r):
    # the giant of bones: the ground groans open, bones heave themselves up and lock together, and it stands
    s=1.7; y=np.zeros(n_(s)); add(y,thump(r,.7,95,38,.08,.5,170,1.6),0,.75)
    b=noise(r,1.2,lambda t,f: np.clip(t/.12,0,1)*np.clip((1.2-t)/.4,0,1)*(hump(f,100+60*t,1.1)+.5*hump(f,420,1.2)))*slow(r,1.2,13,.5)*slow(r,1.2,38,.4); add(y,b/np.abs(b).max(),.02,.62)
    at=.1
    for k in range(20):
        f=np.exp(r.u(np.log(330),np.log(1100))); add(y,wood(r,.2,f,r.u(.06,.11),9,1.05),at,r.u(.3,.8)); add(y,click(r,.8,1600,8000),at,.07); at+=r.u(.018,.06)
    for k,a in enumerate([.86,.95]): add(y,wood(r,.3,[240,300][k],.13,9,.9),a,.75); add(y,thump(r,.45,[105,92][k],42,.05,.32,190,1.3),a,.8)
    add(y,grit(r,1.,34,0,.9,240,1000,'stone',.018),.1,.2)
    return air(sat(y,1.6),.2,.9,2800)
def hellgate(r):
    # a ring of fire bursts open in the road, something huge breathes out as it climbs through
    s=1.9; y=np.zeros(n_(s)); w=noise(r,.5,lambda t,f: np.clip(t/.09,0,1)*np.exp(-np.clip(t-.09,0,1)/.13)*(hump(f,300+900*np.clip(t/.12,0,1),1.3)+.25*hump(f,3200,1.2)))*slow(r,.5,40,.3); add(y,w/np.abs(w).max(),0,.9)
    add(y,thump(r,.8,90,33,.07,.55,150,1.7),.07,.95)
    f=noise(r,1.6,lambda t,q: np.clip(t/.1,0,1)*np.exp(-t/.5)*(hump(q,190,1.2)+.5*hump(q,760,1.2)+.08*hump(q,3600,1.)))*slow(r,1.6,15,.4); add(y,f/np.abs(f).max(),.08,.55); add(y,crackle(r,1.5,80,lambda t: min(1,t/.1)*np.exp(-t/.5),800,6500),.1,.2)
    t=T(1.1); g=62*(1+.35*np.sin(np.pi*np.clip(t/1.1,0,1)))*slow(r,1.1,24,.14); ph=np.cumsum(g)/SR; v=np.exp(-(ph%1)*5)*slow(r,1.1,60,.5)+.35*r.standard_normal(len(t))*np.exp(-(ph%1)*3)
    v=bp(v,150,420,1)+.7*bp(v,480,900,1)+.25*bp(v,1500,2600,1); v*=np.sin(np.pi*np.clip(t/1.1,0,1))**.8; add(y,sat(v/np.abs(v).max(),1.8),.3,.55)
    return air(sat(y,1.7),.2,1.1,2600)
def dive(r):
    # a flyer folding its wings and dropping
    s=.8; y=np.zeros(n_(s)); add(y,swish(r,.62,300,r.j(1900,.12),.62,.85),0,1.); add(y,swish(r,.62,140,520,.55,1.),0,.55)
    for k in range(2):
        w=noise(r,.11,lambda t,f: np.sin(np.pi*np.clip(t/.11,0,1))**1.4*hump(f,320,1.1)); add(y,w/np.abs(w).max(),.09*k,.5-.15*k)
    return air(y,.12)
def thunder(r,p=dict(ck=.5,cr=.6,n=9.,lo=95.,mid=330.,mg=.6,dec=.55,s1=.5,s2=.3,th=.5,rum=1.6)):
    # lightning from above: the crack tearing, then the sky rolling away
    s=2.5; y=np.zeros(n_(s)); add(y,click(r,3.,500,9000),0,p['ck'])
    for k in range(int(p['n'])): add(y,burst(r,.12,r.u(200,600),r.u(1800,5000),.002,r.u(.04,.10)),r.random()**1.4*.22,p['cr']*r.u(.4,1.))
    add(y,thump(r,.8,80,34,.08,.6,150,2.),.02,p['th'])
    b=noise(r,2.5,lambda t,f: np.clip(t/.05,0,1)*np.exp(-t/p['dec'])*(hump(f,p['lo'],1.2)+p['mg']*hump(f,p['mid']*np.exp(-t*.8),1.4)+.12*np.exp(-t/.2)*hump(f,1500,1.3)))*slow(r,2.5,5,p['s1'])*slow(r,2.5,17,p['s2']); add(y,b/np.abs(b).max(),0,p['rum'])
    return air(sat(y,1.8),.25,1.4,1900)
def tower_hit(r):
    # a blow on the tower's wall: heavy stone, mortar falling
    s=.75; y=np.zeros(n_(s)); add(y,thump(r,.35,r.j(105,.1),52,.035,.26,210,1.2),0,.9)
    for k in range(3): add(y,stone(r,.16,r.u(170,330),.075,9),k*r.u(.004,.012),.5)
    add(y,burst(r,.15,200,1100,.001,.09),0,.5); add(y,click(r,1.8,900,6000),0,.3); add(y,grit(r,.45,14,.02,.38,300,1500,'stone',.02),.02,.36)
    return air(sat(y,1.5),.16,.6,2800)
def tower_fall(r):
    # the tower coming down: a crack through the stone, then floor after floor, dust rolling out
    s=3.3; y=np.zeros(n_(s)); add(y,click(r,3.,400,3000),0,.3); add(y,stone(r,.3,150,.08,10),0,.5)
    for k,a in enumerate([.0,.32,.62,.86,1.12,1.45]): g=[.6,.7,.9,1.,.85,.6][k]; add(y,thump(r,.8,r.j(82,.15),r.u(32,42),.08,.6,150,1.6),a,1.*g); add(y,burst(r,.7,80,1100,.012,.42),a,.9*g); [add(y,stone(r,.2,r.u(120,340),.035),a+r.u(0,.12),.22*g) for _ in range(5)]
    b=noise(r,3.2,lambda t,f: np.clip(t/.5,0,1)*np.exp(-np.clip(t-1.1,0,9)/.55)*(hump(f,130,1.3)+.6*hump(f,520,1.4)+.05*hump(f,2400,1.1)))*slow(r,3.2,6,.25)*slow(r,3.2,30,.2); add(y,b/np.abs(b).max(),0,1.25)
    add(y,grit(r,2.6,170,.05,2.5,150,650,'stone',.012,1.1),.05,.14)
    return air(sat(y,1.9),.2,1.2,2400)
def brass(r,sec,f0,pts,bright=1.,scoop=.06):
    # one horn note: every overtone in step, brighter the harder it is blown
    t=T(sec); e=curve(sec,pts)*slow(r,sec,9,.035); q=f0*(1-scoop*np.exp(-t/.05))*(1+.005*np.sin(2*np.pi*5.1*t)*np.clip((t-.3)/.3,0,1)); ph=2*np.pi*np.cumsum(q)/SR; o=np.zeros(len(t))
    for h in range(1,30):
        fr=f0*h; o+=np.sin(h*ph)*h**-.5*np.exp(-fr/(433+2223*bright*e**1.4))*(1+1.4*hump(fr,731,.6)+.5*hump(fr,1600,.5))
    return e*(o/6+.05*bp(r.standard_normal(len(t)),350,2400,1)*(1+2*np.exp(-t/.08)))
def drum(r,f=62,d=.6):
    y=thump(r,d+.15,f*1.7,f,.03,d,220,.7); add(y,wood(r,.12,240,.05,7,.6),0,.16); return y
def win(r):
    # victory: drum and horns, three steps up and a held open chord
    s=3.; y=np.zeros(n_(s)); B=146.8
    for a,L,m,g in [(0,.26,1,.8),(.24,.26,1.25,.85),(.48,2.1,1.5,1.),(.48,2.1,1,.7),(.48,2.1,2,.55)]:
        for det in (1,1.004): add(y,brass(r,L,B*m*det,[(0,0),(.035,.85),(L*.35,1),(L*.72,.7),(L,0)],1.1),a+r.u(0,.012),g*.5)
    for a,g in [(0,.6),(.24,.6),(.48,1.)]: add(y,drum(r,58),a,.9*g)
    return air(sat(y/np.abs(y).max(),1.6),.30,1.4,2800,.03)
def loss(r):
    # defeat: one low horn sinking, a slow drum under it
    s=3.; y=np.zeros(n_(s)); B=146.8
    for a,L,m,g in [(0,.75,1,.9),(.62,.8,.891,.85),(1.28,1.5,.749,.9),(1.28,1.5,.5,.6)]:
        for det in (1,.9955): add(y,brass(r,L,B*m*det,[(0,0),(.09,.7),(L*.4,.75),(L*.7,.45),(L,0)],.65,.04),a,g*.5)
    for a,g in [(0,.8),(1.28,1.)]: add(y,drum(r,48,.9),a,g)
    return air(sat(y/np.abs(y).max(),1.4),.34,1.6,2000,.03)
def ui_hover(r):
    # a fingertip on wood
    y=np.zeros(n_(.09)); add(y,wood(r,.06,r.u(1000,1120),.018,7,.6),0,.8); add(y,burst(r,.03,900,3200,.001,.015),0,.3); return air(y,.04,.15)
def ui_confirm(r):
    # a seal pressed home: the wooden catch, then a warm bronze note
    y=np.zeros(n_(.9)); add(y,wood(r,.12,r.u(400,430),.05,8,.7),0,.7); add(y,click(r,.8,1500,8000),0,.18); add(y,thump(r,.1,170,105,.02,.07,380,1.),0,.45)
    f=392*r.u(.998,1.002); q=modes(r,.8,f*np.array([1,1.003,2.0,2.76,4.07]),[1,.7,.4,.25,.1],[.55,.5,.36,.24,.14],hard=.3); add(y,q/np.abs(q).max(),.012,.36); return air(y,.14,.5,5000)
def ui_back(r):
    # the same catch, letting go
    y=np.zeros(n_(.25)); add(y,wood(r,.12,r.u(330,360),.05,8,.6),0,.85); add(y,thump(r,.09,150,95,.02,.07,350,1.),0,.35); add(y,wood(r,.08,r.u(480,520),.03,8,.6),r.u(.036,.044),.4); return air(y,.05,.2)
def ui_page(r):
    # heavy parchment turned over
    s=.42; y=np.zeros(n_(s)); fl=np.interp(np.arange(n_(s)),np.linspace(0,n_(s),26),np.abs(r.standard_normal(26))**.6); 
    q=noise(r,s,lambda t,f: np.sin(np.pi*np.clip(t/s,0,1))**1.2*(hump(f,900+1500*t/s,1.1)+.22*hump(f,4800,.8)+.5*hump(f,380,1.)))*(.35+fl); add(y,q/np.abs(q).max(),0,.8)
    add(y,burst(r,.09,250,1400,.012,.06),.29,.35); return air(y,.05,.2)
def ui_whoosh(r):
    # a banner drawn across the screen
    s=.6; y=np.zeros(n_(s)); add(y,swish(r,s,240,r.j(950,.1),.45,1.1),0,1.); add(y,swish(r,s,900,2600,.5,.8),0,.22)
    for k in range(4): w=noise(r,.05,lambda t,f: np.sin(np.pi*np.clip(t/.05,0,1))*hump(f,500,1.2)); add(y,w/np.abs(w).max(),.12+.085*k+r.u(-.01,.01),.22)
    return air(y,.12)
def ui_deny(r):
    # a bolt that will not slide: two dull knocks
    y=np.zeros(n_(.36)); 
    for a,g in [(0,1.),(r.u(.10,.112),.85)]: add(y,wood(r,.12,r.u(175,195),.05,8,.45),a,.8*g); add(y,thump(r,.12,120,82,.025,.09,260,1.4),a,.7*g); add(y,metal(r,.08,r.u(700,800),6,.035,.5,2600),a,.16*g)
    return air(y,.05,.2)
def ui_chime(r):
    # something won: three bronze notes climbing, a glint on top
    s=1.7; y=np.zeros(n_(s))
    for k,m in enumerate([1,1.25,1.5]):
        f=392*m; q=modes(r,1.3,f*np.array([1,1.003,2.,2.76,4.07,5.4]),[1,.7,.45,.3,.13,.07],[1.,.95,.6,.4,.24,.15],hard=.35); add(y,q/np.abs(q).max(),.095*k,.42); add(y,wood(r,.05,900,.02,6,.5),.095*k,.07)
    sh=noise(r,.8,lambda t,f: np.clip(t/.1,0,1)*np.exp(-t/.2)*hump(f,6200,.7))*slow(r,.8,26,.5); add(y,sh/np.abs(sh).max(),.19,.10); return air(y,.24,1.,5500)
def ui_upgrade(r):
    # a hammer on the anvil, twice, and the work set down
    s=1.15; y=np.zeros(n_(s))
    for a,g in [(0,.85),(r.u(.165,.18),1.)]:
        f=r.u(1950,2080); q=modes(r,.8,f*np.array([.52,1,1.004,1.71,1.716,2.63,3.42,4.3,5.6]),[.22,1,.7,.8,.5,.65,.45,.35,.2],[.3,.75,.7,.55,.5,.38,.28,.2,.12],hard=1.6); add(y,q/np.abs(q).max(),a,.85*g); add(y,click(r,1.2,2000,11000),a,.45*g); add(y,thump(r,.14,170,95,.02,.1,330,1.3),a,.38*g); add(y,burst(r,.06,1500,7000,.001,.03),a,.2*g)
    add(y,wood(r,.16,r.u(260,300),.07,8,.6),.36,.35); add(y,thump(r,.14,110,70,.03,.1,260,1.1),.36,.4)
    return air(sat(y,1.2),.13,.5,5000)
def ui_unique(r):
    # a unique building is found: one great bell under a rising breath, then its high answer
    s=2.9; y=np.zeros(n_(s)); f=146.8
    sw=noise(r,.55,lambda t,q: np.clip(t/.5,0,1)**2.2*(hump(q,500+3200*(t/.55)**2,.7)+.25*hump(q,7000,.6)))*slow(r,.55,30,.3); add(y,sw/np.abs(sw).max(),0,.20)
    q=modes(r,2.3,f*np.array([.5,1,1.003,1.19,1.5,2.,2.52,2.66,3.01,4.17,5.43]),[.8,1,.7,.55,.4,.6,.25,.2,.2,.12,.08],[2.2,1.9,1.8,1.2,1.,.9,.6,.5,.5,.3,.2],hard=.7); add(y,q/np.abs(q).max(),.5,.72)
    add(y,thump(r,.3,110,55,.04,.2,240,1.1),.5,.5); add(y,click(r,1.4,1500,8000),.5,.12)
    for k,m in enumerate([4,6,8]): q=modes(r,1.5,f*m*np.array([1,1.003,2.76]),[1,.6,.15],[1.3,1.1,.3],hard=.2); add(y,q/np.abs(q).max(),.72+.13*k,.17-.03*k)
    sh=noise(r,1.4,lambda t,q: np.clip(t/.1,0,1)*np.exp(-t/.4)*hump(q,6500,.8))*slow(r,1.4,24,.5); add(y,sh/np.abs(sh).max(),.55,.07); return air(y,.34,1.3,5000)
ALL={'sword':(sword,6),'bite':(bite,6),'spear':(spear,5),'talon':(talon,5),'bow':(bow,5),'arrowhit':(arrowhit,5),'heavy':(heavy,5),'fire':(fire,5),'fall':(fall,5),'bolt':(bolt,5),'ui_click':(ui_click,3),'ui_coin':(ui_coin,3),'ui_place':(ui_place,3),'horn':(horn,2),
 'launch':(launch,3),'crash':(crash,4),'cartroll':(cartroll,3),'cannon':(cannon,3),'gun':(gun,3),'crossbow':(crossbow,5),'rock':(rock,5),'frost':(frost,4),'storm':(storm,5),'shadow':(shadow,4),'light':(light,4),
 'howl':(howl,3),'quake':(quake,3),'shield':(shield,3),'bless':(bless,2),'charge':(charge,3),'chain':(chain,3),'snap':(snap,4),'pop':(pop,4),'blast':(blast,3),'bones':(bones,3),'muster':(muster,3),'land':(land,4),'colossus':(colossus,2),'hellgate':(hellgate,2),'dive':(dive,3),'thunder':(thunder,3),'tower_hit':(tower_hit,4),'tower_fall':(tower_fall,1),
 'win':(win,1),'loss':(loss,1),'ui_hover':(ui_hover,3),'ui_confirm':(ui_confirm,2),'ui_back':(ui_back,2),'ui_page':(ui_page,3),'ui_whoosh':(ui_whoosh,2),'ui_deny':(ui_deny,2),'ui_chime':(ui_chime,1),'ui_upgrade':(ui_upgrade,3),'ui_unique':(ui_unique,1)}
# how loud each sits beside the others, in decibels (a sword hit is 0), by the loudest tenth of a second as the ear weighs it
BASE=.11
LEVEL={'sword':0,'bite':-1,'spear':0,'rock':-2,'heavy':3,'talon':-2,'bow':-3,'crossbow':-3,'arrowhit':-5,'fire':0,'frost':-3,'storm':-2,'shadow':-2,'light':-4,'bolt':-4,'zap':-4,'gun':-3,'launch':1,'cannon':4,'crash':4,'cartroll':-3,
 'fall':-4,'howl':-3,'quake':1,'shield':0,'bless':-5,'charge':3,'chain':1,'snap':1,'pop':0,'blast':4,'bones':-2,'muster':-2,'land':-3,'colossus':3,'hellgate':3,'dive':-5,'thunder':3,'tower_hit':0,'tower_fall':6,'horn':-2,'win':1,'loss':1,
 'harpoon':-1,'glaive':-3,'splash':-3,'parry':0,'steam':-2,'burrow':-2,'hammer':0,'bark':-3,'lance':0,'rebuild':-1,'grasp':-1,'kraken':3,'wave':1,'capture':0,'blink':-3,'breath':1,'bounty':0,'giant':3,
 'ui_hover':-12,'ui_click':0,'ui_confirm':2,'ui_back':-1,'ui_coin':1,'ui_page':-3,'ui_whoosh':-3,'ui_deny':1,'ui_chime':2,'ui_upgrade':3,'ui_place':5,'ui_unique':4}
TUNED={}
try:
    import json,os
    TUNED=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'tuned.json')))
except OSError: pass
# the ones Evan had made again, and the version he picked for each (alt.py)
import alt
PICK={'bite':'c','bow':'c','arrowhit':'a','fire':'b','bolt':'g','fall':'b','ui_place':'b','ui_coin':'a','ui_click':'a',
 'launch':'b','tower_fall':'c','storm':'a','light':'b','thunder':'c','charge':'a','bless':'c','win':'d','ui_confirm':'b','ui_back':'c','ui_deny':'e','howl':'i','loss':'i'}
SEED={'bolt':'bolt_g','zap':'bolt','gun':'cannon'}   # the very takes he heard before: made from this name's numbers, not the sound's own
ALL['zap']=(alt.bolt_a,4)   # the towers' first shot, that the giant bow took the place of: a tower's spell now
for _n,_l in PICK.items(): ALL[_n]=(getattr(alt,_n+'_'+_l),ALL[_n][1]); TUNED.pop(_n,None)
for _n,_o in {'heal':'bless','ward':'shield','roar':'hellgate'}.items(): ALL[_n]=ALL[_o]; LEVEL[_n]=LEVEL[_o]; SEED[_n]=_o   # a healing, a magic shield and a Dragon's roar keep the sound they had under another name
def take(name,v): return fin(ALL[name][0](Rng([v+1,sum(map(ord,SEED.get(name,name)))]),**({'p':TUNED[name]} if name in TUNED else {})))
def loud(x):
    y=signal.sosfilt(signal.butter(2,90,'high',fs=SR,output='sos'),x); y=y+.6*signal.sosfilt(signal.butter(1,1800,'high',fs=SR,output='sos'),y); k=n_(.1); return np.sqrt(np.convolve(y**2,np.ones(k)/k).max())
# the second pass: what each sound is made of now (picked/__init__.py). A sound that isn't in there is one clip, as above
from picked import PICKED,TODAY,render
SOUNDS=list(ALL)+[n for n in PICKED if n not in ALL]
def clips(name):                                         # [[its takes, and how loud they are on average]]
    out=[]
    for c in PICKED.get(name,[TODAY]):
        L=[take(name,v) for v in range(ALL[name][1])] if c is TODAY else [render(name,c,v) for v in c[3]]
        out.append((L,np.mean([loud(x) for x in (L if c is TODAY else L[:2])])))      # a picked clip is set by the two takes he heard
    return out
if __name__=='__main__':
    import sys
    if sys.argv[1]=='--game':                                                # the game's own files: godot/ui/sfx/*.ogg and bank.json
        import json,os,subprocess
        out=sys.argv[2]; bank=json.load(open(out+'/bank.json')); bank=bank if sys.argv[3:] else {}
        for n in sys.argv[3:] or SOUNDS:
            C=clips(n); S=[[len(L),round(float(LEVEL[n]+20*np.log10(BASE/ref)),1)] for L,ref in C]; bank[n]={'takes':sum(k for k,_ in S),'db':S[0][1]}
            if len(S)>1: bank[n]['clips']=S
            for v,(x,ref) in enumerate((x,ref) for L,ref in C for x in L):
                x=np.r_[x,np.zeros(max(0,n_(.06)-len(x)))]; x=x*min(1.25,max(.8,ref/loud(x))); x=x/max(1,np.abs(x).max()/.95)
                subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','libvorbis','-q:a','5','-fflags','+bitexact','-flags:a','+bitexact','-map_metadata','-1',f'{out}/{n}_{v}.ogg'],input=x.astype(np.float32).tobytes(),check=True)
        json.dump(dict(sorted(bank.items())),open(out+'/bank.json','w'),indent=1); sys.exit()
    import soundfile as sf
    out=sys.argv[1]
    for n in sys.argv[2:] or SOUNDS:
        for v,x in enumerate(x for L,_ in clips(n) for x in L): sf.write(f'{out}/{n}_{v}.wav',x,SR,subtype='PCM_16')
