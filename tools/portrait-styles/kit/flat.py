import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
from PIL import Image,ImageDraw
ORDER=['candlelit-oil','broad-brush','bold-cartoon','storybook-wash','clay-puppet','carved-idol','cut-paper','chapel-glass','war-poster','old-woodcut']
def backdrop():
    b=Image.new('RGBA',(1024,1280)); d=ImageDraw.Draw(b)
    for y in range(1280): t=y/1280; d.line([(0,y),(1024,y)],(int(120-80*t),int(66-46*t),int(26-14*t),255))
    return b
def whole(s):
    d=ROOT+s+'/'; b=Image.open(d+'back.png').convert('RGBA') if os.path.exists(d+'back.png') else backdrop()
    b.alpha_composite(Image.open(d+'final.png').convert('RGBA')); return b.convert('RGB')
if __name__=='__main__':
    os.makedirs('/tmp/w/flat',exist_ok=True)
    for s in ORDER: im=whole(s); im.save('/tmp/w/flat/%s.png'%s); print(s,im.size)
