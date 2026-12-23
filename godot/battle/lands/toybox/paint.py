# paints table.png (oak boards, tiles) and detail.png (R wood grain along x, G flock fibres, B soft blotches, A fine speckle). python3 paint.py
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as gf, map_coordinates
rng=np.random.default_rng(5)
def n(shape,s,seed=None):
    a=gf(rng.standard_normal(shape).astype(np.float32),s,mode='wrap'); return (a-a.mean())/a.std()
def u(a,lo=1,hi=99):
    p,q=np.percentile(a,[lo,hi]); return np.clip((a-p)/(q-p),0,1)
S=2048; B=5; e=np.linspace(0,S,B+1).astype(int)
out=np.zeros((S,S,3),np.float32)
dark=np.array([.300,.205,.142]); mid=np.array([.475,.345,.245]); lite=np.array([.600,.462,.340])
fine=n((S,S),(.9,46)); pores=n((S,S),(.7,16)); blot=n((S,S),(60,190))
for i in range(B):
    h=e[i+1]-e[i]; Y,X=np.mgrid[0:h,0:S].astype(np.float32)
    warp=n((h,S),(34,150)); w2=n((h,S),(12,70))
    c=rng.uniform(.2,.8)*h
    # cathedral figure: rings of a slightly tilted trunk, wrapped along x
    d=np.sqrt(((Y-c)/h*5.2)**2+(1.1+.75*np.cos((X/S+rng.random())*2*np.pi))**2)+.16*warp+.045*w2
    ring=(d*rng.uniform(3.2,4.4))%1.0
    ring=np.where(ring<.82,ring/.82,(1-ring)/.18)      # slow light growth, quick dark line
    t=.62-.30*ring**2.2+.075*fine[e[i]:e[i+1]]-.10*(pores[e[i]:e[i+1]]>1.5)+.05*blot[e[i]:e[i+1]]+rng.uniform(-.09,.09)
    t=np.clip(t,0,1)[...,None]
    col=np.where(t<.5,dark+(mid-dark)*t*2,mid+(lite-mid)*(t-.5)*2)
    col=col*(1+rng.uniform(-.05,.05))
    q=np.minimum(Y,h-1-Y); col*= (1-.62*np.exp(-(q/2.4)**2)-.10*np.exp(-q/9.))[...,None]
    off=int(rng.integers(0,S)); col=np.roll(col,off,1)
    out[e[i]:e[i+1]]=col
Image.fromarray((np.clip(out,0,1)*255).astype(np.uint8)).save('table.png')
D=512
g=n((D,D),(1.0,38))*.62+n((D,D),(3.2,90))*.75+n((D,D),(.6,12))*.28
f=n((D,D),1.0)*.7+n((D,D),2.6)*.6
Image.fromarray((np.stack([u(g),u(f),u(n((D,D),34)+.5*n((D,D),12)),u(n((D,D),.6))],-1)*255).astype(np.uint8)).save('detail.png')
