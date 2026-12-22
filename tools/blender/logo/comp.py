# puts sky, battle, haze by distance, glow and the final grade together: comp.py SCENE.png SKY.png ART.png
import sys,numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
f,skyf,out=sys.argv[1:4]
a=np.asarray(Image.open(f).convert('RGBA'),float)/255; H,W=a.shape[:2]; d=np.asarray(Image.open(f.replace('.png','_d.png')).convert('RGB').resize((W,H)),float)[...,0]/255
K=.76; sky=np.asarray(Image.open(skyf).convert('RGB').resize((W,int(H*K)),Image.LANCZOS),float)/255; sky=np.concatenate([sky,np.repeat(sky[-1:],H-sky.shape[0],0)])
soft=gaussian_filter(sky,(H/110,H/110,0)); edge=np.clip(np.abs(np.linspace(-1,1,W))[None,:,None]*1.5-.35,0,.8); sky=sky*(1-edge)+soft*edge
h=lambda s:np.array([int(s[i:i+2],16) for i in(0,2,4)])/255.
x=np.linspace(0,1,W)[None,:,None]; y=np.linspace(0,1,H)[:,None,None]
t=np.clip(d*80+8,0,200); fog=1-np.exp(-np.maximum(0,t-19)/26); fog=np.clip(fog,0,.93)[...,None]
hz=np.where(x<.5, h('8fb0d8')*(1-2*x)+h('ffdc9a')*(2*x), h('ffdc9a')*(2-2*x)+h('e07a4c')*(2*x-1))
rgb=a[...,:3]; al=a[...,3:]
c=rgb*(1-fog)+hz*fog
im=sky*(1-al)+c*al
# sun glow over the horizon and low mist in the valley
g=np.exp(-(((x-.5)/.17)**2+((y-.50)/.15)**2)); im=1-(1-np.clip(im,0,1))*(1-g*h('ffcf80')*.42)
# bloom
b=np.clip(im-.72,0,1); b=sum(gaussian_filter(b,(s*H/720,s*H/720,0)) for s in(4,12,30))/3; im=im+b*.9
# grade: split tone by side, vignette, a dark foot for the panel
im=im*(1+(h('a8c4ff')-.72)*.35*np.clip(1-2.4*x,0,1))*(1+(h('ffb090')-.72)*.35*np.clip(2.4*x-1.4,0,1))
l=im.mean(2,keepdims=True); im=l+(im-l)*1.14
v=1-.50*np.clip((np.sqrt(((x-.5)/.62)**2+((y-.5)/.78)**2)-.55),0,1)**1.3; im*=v; im*=1-.42*np.clip((y-.80)/.2,0,1)
im=np.clip(im,0,1); im=im*im*(3-2*im)*.35+im*.65
Image.fromarray((np.clip(im,0,1)*255).astype('uint8')).save(out)
