"""Shared drawing and animation primitives in 72 x 36 menu bar coordinates."""
from math import cos, radians, sin

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from .motion import interpolate

S=6
W,H=S*72,S*36
Y,X=(np.indices((H,W),dtype=np.float32)+.5)/S
def step(t,a,b,mode='ease_in_out'):
    return interpolate(0,1,max(0,min(1,(t-a)/(b-a))),mode)
def window(t,a,b,c,d):
    return step(t,a,b)*(1-step(t,c,d))
def smooth(t):
    t=np.clip(t,0,1)
    return t*t*(3-2*t)
def ramp(a,stops):
    return np.stack([np.interp(a,[v[0] for v in stops],[v[1][i] for v in stops]) for i in range(3)],-1).astype('f')
def tint(c,w):
    return np.asarray(w)[...,None]*np.array(c,dtype='f')
def glow(x,y,w,h=None):
    return np.exp(-((X-x)/w)**2-((Y-y)/(h or w))**2)
def rgb(a):
    return Image.fromarray(np.clip(a,0,255).astype('uint8'))
def data(im):
    return np.asarray(im,dtype='f')
def avg(a,b,u):
    return tuple(int(x+(y-x)*u) for x,y in zip(a,b))
class Pen:
    def __init__(self,im,x=0,y=0,sx=1,sy=1):
        self.d=ImageDraw.Draw(im)
        self.pos=lambda u,v:(round((x+sx*u)*S),round((y+sy*v)*S))
    def poly(self,c,*pts):
        self.d.polygon([self.pos(*p) for p in pts],fill=c)
    def line(self,c,w,*pts):
        self.d.line([self.pos(*p) for p in pts],fill=c,width=max(1,round(w*S)),joint='curve')
    def dot(self,c,x,y,r,h=None):
        a,b=self.pos(x,y)
        u,v=r*S,(h or r)*S
        self.d.ellipse([a-u,b-v,a+u,b+v],fill=c)
    def star(self,c,x,y,r,k=.15):
        self.poly(c,*[(x+r*u,y+r*v) for u,v in [(0,-1),(k,-k),(1,0),(k,k),(0,1),(-k,k),(-1,0),(-k,-k)]])
    def arc(self,c,w,x,y,r,a,b):
        self.line(c,w,*[(x+r*cos(q),y+r*sin(q)) for q in np.linspace(radians(a),radians(b),100)])


def native(im):
    return im.resize((72,36),Image.Resampling.LANCZOS).filter(ImageFilter.UnsharpMask(.76,60,3)).convert('RGBA')
