# The clips Evan picked on the sounds pages (2027-01-01), and the last step that each of them goes through.
import crisp
from crisp import *
from . import a,b,c,d,e,f,h,i,k,l,m,n
# sound -> its clips, in the order of the game's files. TODAY is the sound the game had before (make.py). Any other clip: its number on the page he picked from
# (it seeds the takes), its maker, how much its hits are let ring on (crisp.A_, found once by measuring, so that nothing is searched for here), and its takes:
# a number is missing where a take came out much longer or shorter than the ones he heard, the first two. Clips 6 to 10 are from the second set (h.py and
# i.py), 11 to 15 from the third (k.py and l.py) and 16 to 20 from the fourth (m.py and n.py): made full from the start, so nothing is added to them: FULL in place of the ring
FULL=None
TODAY=None
PICKED={
 'arrowhit':[TODAY, (1,a.arrow1,0.67,[0,1,2,3])],
 'bolt':[TODAY, (1,b.bo1,0.42,[0,1,3,4])],
 'spear':[TODAY, (1,a.spear1,0.6,[0,1,2,3]), (2,a.spear2,0.6,[0,1,2,3])],
 'sword':[TODAY, (1,a.sword1,0.67,[0,1,2,3])],
 'bow':[TODAY, (1,b.bow1,0.15,[0,1,2,3])],
 'crossbow':[TODAY, (1,b.xb1,0.67,[0,1,2])],
 'thunder':[TODAY, (1,c.thunder1,0.67,[0,1,2])],
 'snap':[TODAY, (1,e.snap1,0.67,[0,1,2])],
 'zap':[TODAY, (1,c.zap1,0.67,[0,1,2]), (5,c.zap5,0.3,[0,1,2])],
 'heavy':[(1,a.heavy1,0.67,[0,1,2])],
 'bless':[(2,d.bless2,0.67,[0,1,2]), (5,d.bless5,0.67,[0,1,2])],
 'chain':[(2,e.chain2,0.67,[0,1,2]), (3,e.chain3,0.67,[0,1,2])],
 'dive':[(5,e.dive5,0.67,[0,1,2])],
 'pop':[(4,e.pop4,0.15,[0,1,2])],
 'bones':[(1,e.bones1,0,[0,1,2]), (4,e.bones4,0.67,[0,1,2]), (5,e.bones5,0.67,[0,1,9])],
 'harpoon':[(3,b.ha3,0,[0,1,2])],
 'glaive':[(1,b.gl1,0,[0,1,2]), (3,b.gl3,0,[0,1,2])],
 'splash':[(4,f.splash4,0.15,[0,1,2])],
 'parry':[(1,a.parry1,0.67,[0,1,2]), (2,a.parry2,0.67,[0,1,2]), (5,a.parry5,0.67,[0,1,2])],
 'steam':[(3,f.steam3,0.3,[0,1,2])],
 'burrow':[(3,f.burrow3,0.67,[0,1,2]), (5,f.burrow5,0.67,[0,1,2])],
 'hammer':[(1,b.hm1,0.42,[0,1,2])],
 'bark':[(4,d.bark4,0.67,[0,1,2])],
 'lance':[(1,b.ln1,0.6,[0,1,2])],
 'rebuild':[(1,f.rebuild1,0.67,[0,1,2]), (2,f.rebuild2,0.67,[0,1,2])],
 'charge':[(9,i.charge4,FULL,[0,1,2])],
 'grasp':[(6,h.gr1,FULL,[0,1,3])],
 'kraken':[(6,h.kr1,FULL,[0,1,2]), (8,h.kr3,FULL,[0,1,2]), (10,h.kr5,FULL,[0,1,2])],
 'wave':[(6,h.wave1,FULL,[0,1,2]), (7,h.wave2,FULL,[0,1,2])],
 'capture':[(6,i.capt1,FULL,[0,1,2])],
 'blink':[(11,k.blink1,FULL,[0,1,2]), (12,k.blink2,FULL,[0,1,2])],
 'breath':[(12,k.breath2,FULL,[0,1,2]), (15,k.breath5,FULL,[0,1,2])],
 'hellgate':[(11,l.gate1,FULL,[0,1,2])],
 'bounty':[(14,l.gold4,FULL,[0,1,2])],
 'shield':[(16,m.shield1,FULL,[0,1,2]), (17,m.shield2,FULL,[0,1,2]), (18,m.shield3,FULL,[0,1,2]), (19,m.shield4,FULL,[0,1,2]), (20,m.shield5,FULL,[0,1,3])],
 'giant':[(19,n.giant4,FULL,[0,1,2])],
}
WEIGHT={'thunder':3,'hammer':2,'heavy':4,'bolt':2,'spear':1,'snap':1}   # how much of the low weight (under 150 Hz) is given back; 1.5 for the rest
def render(name,clip,take):
    n,maker,ring,_=clip
    if ring is FULL: return fin(maker(Rng([take+1,(n-1)%5+1,sum(map(ord,name))])),.9)
    crisp.A_=ring; x=maker(Rng([take+1,n,sum(map(ord,name))])); crisp.A_=0.
    return fin(nz(x+lp(x,150,2)*(10**(1.6*WEIGHT.get(name,1.5)/20)-1)),.9)
