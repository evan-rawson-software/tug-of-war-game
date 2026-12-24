# paints ink.png (tileable, linear data, not colours): R brush "axe-cut" strokes running down (v), G dry-brush streaks along v,
# B soft wash blotches, A paper fibres. G, B and A are levelled, so a threshold t covers a share t of the surface.
import numpy as np
from PIL import Image
S=1024; rg=np.random.default_rng(4)
fx=np.fft.fftfreq(S)*S; X,Y=np.meshgrid(fx,fx)
def blur(a,sx,sy): return np.real(np.fft.ifft2(np.fft.fft2(a)*np.exp(-2*(np.pi/S)**2*((X*sx)**2+(Y*sy)**2))))
def level(a):
    r=np.empty(a.size); r[np.argsort(a.ravel())]=np.linspace(0,1,a.size); return r.reshape(a.shape)
def n(sx,sy):
    a=blur(rg.standard_normal((S,S)),sx,sy); return (a-a.mean())/a.std()
# strokes: tapered, slightly bent, in loose families of three to five; stored as a soft height so the shader draws them crisp
h=np.zeros((S,S))
yy,xx=np.mgrid[0:S,0:S]
def stroke(x,y,l,w,b):
    t=np.linspace(0,1,int(l))
    for k in t:
        cx=x+b*np.sin(k*2.2)*l*.1; cy=y+k*l; r=w*np.sin(np.pi*min(1,k*1.0+.12)**.7)+.4
        x0,x1=int(cx-w*3-2),int(cx+w*3+3); cyi=int(cy)
        xs=np.arange(x0,x1); d=np.abs(xs-cx)/max(r,.3)
        v=np.clip(1-d*.5,0,1); i=xs%S; j=cyi%S; h[j,i]=np.maximum(h[j,i],v)
for f in range(46):
    x,y=rg.random(2)*S; m=rg.integers(2,6); l0=rg.uniform(60,190); b=rg.uniform(-1,1)
    for k in range(m): stroke(x+k*rg.uniform(13,26),y+k*rg.uniform(6,30),l0*rg.uniform(.45,1.),rg.uniform(1.6,4.4),b)
h=blur(h,.8,.8)
dry=level(n(1.6,70)+.55*n(6,130)+.35*n(.9,24))
wash=level(n(60,60)+.6*n(24,24)+.3*n(9,9))
fib=level(n(1.2,1.2)+.5*n(3,3))
Image.fromarray((np.clip(np.stack([h,dry,wash,fib],-1),0,1)*255).astype('uint8'),'RGBA').save('ink.png')
