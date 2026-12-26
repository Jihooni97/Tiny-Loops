"""Drawing tools for 72 × 36 transparent RGBA runners. Coordinates are in menu pixels."""
from math import cos, hypot, sin, sqrt, tau

import numpy as np
from PIL import Image, ImageColor, ImageDraw, ImageFilter

from omens.motion import interpolate

S=6
SIZE=(72*S,36*S)
def ease(t,a,b,kind='ease_in_out'):
    return interpolate(0,1,max(0,min(1,(t-a)/(b-a))),kind)
def pulse(t,a,b,c,d):
    return ease(t,a,b)*(1-ease(t,c,d))
def mix(a,b,t):return a+(b-a)*t
def point(a,b,t):return tuple(mix(x,y,t) for x,y in zip(a,b))
def tone(c,d,t):
    return tuple(round(mix(x,y,t)) for x,y in zip(ImageColor.getrgb(c),ImageColor.getrgb(d)))
def polar(x,y,r,a):return x+r*cos(a),y+r*sin(a)
def curve(a,*pts):
    out=[a]
    for p in pts:
        if len(p)==2:out.append(p)
        else:
            x,y=out[-1]
            for i in range(1,19):
                t=i/18; v=1-t
                out.append((v**3*x+3*v*v*t*p[0]+3*v*t*t*p[2]+t**3*p[4],
                            v**3*y+3*v*v*t*p[1]+3*v*t*t*p[3]+t**3*p[5]))
    return out
def blank():return Image.new('RGBA',SIZE,(0,0,0,0))
class Pen:
    def __init__(self,im,x=0,y=0,sx=1,sy=1,r=0):
        self.d=ImageDraw.Draw(im)
        c,s=cos(r),sin(r)
        self.xy=lambda u,v:(round(S*(x+c*sx*u-s*sy*v)),round(S*(y+s*sx*u+c*sy*v)))
        self.scale=sqrt(abs(sx*sy))
    def poly(self,col,*pts):
        self.d.polygon([self.xy(*p) for p in pts],fill=col)
    def line(self,col,w,*pts):
        self.d.line([self.xy(*p) for p in pts],fill=col,width=max(1,round(w*S*self.scale)),joint='curve')
    def fill(self,col,*pts):self.poly(col,*curve(*pts))
    def stroke(self,col,w,*pts):self.line(col,w,*curve(*pts))
    def dot(self,col,x,y,r,h=None):
        a,b=self.xy(x,y);k=S*self.scale
        u=r*k;v=(h or r)*k
        self.d.ellipse((a-u,b-v,a+u,b+v),fill=col)
    def star(self,col,x,y,r,ratio=.2):
        self.poly(col,*[(x+r*u,y+r*v) for u,v in [(0,-1),(ratio,-ratio),(1,0),(ratio,ratio),(0,1),(-ratio,ratio),(-1,0),(-ratio,-ratio)]])
    def ring(self,col,w,x,y,r,a=0,b=tau):
        self.line(col,w,*[polar(x,y,r,a+(b-a)*i/84) for i in range(85)])
def shade(im,col,mask):
    layer=Image.new('RGBA',SIZE,col)
    layer.putalpha(mask)
    return Image.alpha_composite(im,layer)
def glow(im,x,y,r,col,strength=.68):
    mask=Image.new('L',SIZE)
    k=r*S*.54
    ImageDraw.Draw(mask).ellipse((x*S-k,y*S-k,x*S+k,y*S+k),fill=int(255*strength))
    return shade(im,col,mask.filter(ImageFilter.GaussianBlur(.32*S*r)))
def fade(im,f):
    im.putalpha(im.getchannel('A').point(lambda x:round(x*f)))
    return im
def edged(im,ink,light,w=.48,halo=.38):
    # Keep the outer light localized. The alpha channel remains completely clear elsewhere.
    a=im.getchannel('A')
    outer=a.filter(ImageFilter.MaxFilter(2*max(1,round(S*w))+1))
    haze=outer.filter(ImageFilter.GaussianBlur(S*.81)).point(lambda c:int(c*halo))
    dest=shade(blank(),light,haze)
    dest=shade(dest,ink,outer)
    return Image.alpha_composite(dest,im)
def native(im):
    reduced=im.resize((72,36),Image.Resampling.LANCZOS)
    a=np.array(reduced)
    a[a[:,:,3]<10]=0
    return Image.fromarray(a)
def feather(p,start,mid,end,w,base,lit,edge=None):
    x,y=start;u,v=mid;q,r=end
    dx=q-x;dy=r-y
    k=w/max(.1,hypot(dx,dy));nx,ny=-dy*k,dx*k
    top=(mix(x,u,.82)+nx,mix(y,v,.82)+ny,mix(u,q,.22)+nx,mix(v,r,.22)+ny,q,r)
    bottom=(mix(u,q,.23)-nx,mix(v,r,.23)-ny,mix(x,u,.8)-nx,mix(y,v,.8)-ny,x,y)
    p.fill(base,start,top,bottom)
    p.fill(lit,start,top,(q,r,u,v,x,y))
    if edge:p.stroke(edge,min(.38,w*.3),start,top)
