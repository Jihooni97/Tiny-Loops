"""Fallen King. A crown stirs among the ruins."""
import random
from math import cos, radians, sin, tau

import numpy as np

from .art import Pen, X, Y, avg, data, glow, ramp, rgb, smooth, step, tint, window

ink='#030716'
ice='#9affff'
edge='#119ffc'
gold='#ffb632'
sun='#fff4a0'
rust='#9a3a19'

def ruins():
    a=ramp(Y,[(0,(2,2,17)),(17,(11,26,69)),(26,(32,57,107)),(36,(3,8,30))])
    a+=tint((6,50,119),glow(36,18,24,13))
    im=rgb(a)
    rng=random.Random(489)
    for side in (-1,1):
        p=Pen(im,36,0,side)
        for i in range(26):
            x=rng.uniform(8,36)
            b=rng.uniform(10,25)
            p.poly('#091330',(x-2,30),(x-1,b),(x,b-rng.uniform(0,6)),(x+1,b),(x+2,30))
        for x,y in [(19,8),(25,4),(33,1)]:
            p.poly('#05091b',(x-2,32),(x-2,y+7),(x-3,y+5),(x-1.5,y+5),(x,y-2),(x+1.3,y+5),(x+2.3,y+5),(x+2,y+8),(x+3,32))
            p.line('#29679b',.3,(x-2,26),(x-2,y+7),(x-3,y+5),(x-1.5,y+5),(x,y-2))
            for u in [-.75,.65]:
                p.poly('#203e71',(x+u-.34,y+13),(x+u-.34,y+8),(x+u,y+6.8),(x+u+.36,y+8),(x+u+.36,y+13))
            p.line('#05091b',1.1,(x,14),(x+4,16),(x+9,12))
        p.poly(ink,(12,32),(21,26),(24,26),(27,20),(29,21),(32,17),(37,14),(37,37),(12,37))
        for i in range(24):
            x=rng.uniform(11,37);y=34-(x-11)*.36+rng.uniform(-3,4)
            p.poly('#101d39',(x,y),(x+3,y-2),(x+5,y+2),(x-1,y+3))
            p.line('#275081',.25,(x,y),(x+3,y-2))
    return data(im)
SKY=ruins()

def flames(t,lift,power):
    a=t*tau/30
    z=Y-23*(1-lift)
    u=np.abs(X-36)
    # Wavering tongues rise around the cheekbones, pulling in toward the crown.
    f=X+.17*z
    curl=1.45*np.sin(.55*z+3*a+np.sin(f*.63))+.63*np.cos(z*1.12-2*a+f*.36)
    d=u+curl
    h=3*np.sin(d*1.07+2*a)+2*np.cos(1.88*d+a+z*.24)+1.6*np.sin(d*3.2-z*.42-3*a)
    v=(z-3.3-.074*(d-12)**2*3+h+power*3)*.077
    v=np.minimum(v,(21+power*3-d+.15*z+h*.6)*.22)
    v=np.minimum(v,(d-5+h*.45)*.37)
    v+=.2*np.sin(f*1.7+z*.7+4*a)+.15*np.sin(z*1.4+6*a+f)
    v*=.66+.39*power
    a=SKY+tint((0,52,133),glow(36,19+21*(1-lift),21,14)*(.45+power))
    a+=tint((0,44,105),np.exp(-abs(u-13)**2/34-(z-16)**2/136))
    im=rgb(a)
    p=Pen(im,36)
    if lift>.45:
        ring=avg((11,37,79),(55,159,212),step(lift,.45,1))
        for i in range(12):
            q=i*30+t*2
            p.arc(ring,.26,0,18,17.2,q,q+25)
            p.arc(ring,.15,0,18,18.6,q+3,q+27)
            p.dot(ice,18*cos(radians(q)),18+18*sin(radians(q)),.26)
    a=data(im)
    c=ramp(v,[(-.36,(0,10,90)),(.02,(0,50,217)),(.25,(0,120,255)),(.51,(0,211,255)),(.76,(87,255,255)),(1.25,(240,255,255))])
    blend=smooth((v+.36)*3.6)[...,None]
    return rgb(a*(1-blend)+c*blend)

def armor(p):
    p.poly(ink,(0,26),(11,18),(18,25),(29,32),(31,40),(0,40))
    p.poly('#132750',(6,29),(16,18),(14,26),(22,24),(31,36),(12,38))
    p.poly('#31509a',(9,30),(16,18),(11,30),(21,24),(15,32),(28,31),(18,35))
    p.poly('#030a20',(12,38),(19,31),(29,29),(35,38))
    p.line('#5decff',.56,(9,30),(16,18),(14,26),(22,24),(20,30),(29,29))
    p.line(gold,.8,(0,36),(9,32),(14,26))
    p.line(rust,.8,(3,37),(11,33),(14,29))
    p.poly('#1a4781',(15,35),(21,31.4),(27,30),(22,33))
    p.line('#45ccff',.34,(17,33.6),(21,31.4),(27,30))
    p.poly(rust,(14,36),(17,32.6),(19,34),(17,37))
    p.line(gold,.42,(14,36),(17,32.6),(19,34))
    p.dot(sun,17,34.4,.51)

def bone(p,s,jaw):
    b=('#fff7d4' if s<0 else '#c1d4da')
    shade=('#9dbac9' if s<0 else '#6e86a7')
    p.poly(ink,(-.1,10),(11.3,10),(11,16.3),(9.6,19),(10.2,22.3),(7.4,24.8),(6.1,29),(3.6,31+jaw),(0,32+jaw))
    p.poly('#627ca1',(-.1,30+jaw),(4,29+jaw),(7.4,24),(6,30+jaw),(3,32+jaw),(-.1,32.3+jaw))
    p.poly('#c9d8de',(0,29+jaw),(4.1,28.8+jaw),(3,31+jaw),(0,31.6+jaw))
    p.poly(shade,(-.1,9),(10.5,10),(10.1,15.5),(8.4,19.7),(9.7,22),(6.1,23.8),(4.6,27),(-.1,27.4))
    p.poly(b,(-.1,11),(9.8,11),(9.3,14),(6,16),(1,18.3),(-.1,17.8))
    p.poly(b,(0,18),(2.6,17.4),(1.7,21.6),(5.8,22.8),(4.6,26.2),(0,26.7))
    p.poly('#43597a',(2.1,18.2),(9.5,14.5),(8.6,19.2),(5,23.5),(2,22))
    p.poly(ink,(1.35,18.5),(8.8,15.5),(8.6,19.2),(6.7,21.6),(3.7,22.2),(1.7,21))
    p.poly('#fff3ce',(1.3,18.6),(4.9,15.8),(9.6,14.6),(8.4,16.2))
    p.poly('#101c36',(0,21.2),(2.1,24.9),(.75,24.65),(0,24.15))
    p.poly(b,(5.1,22.8),(8.8,20.3),(9.8,21.5),(6.5,23.3))
    p.line(edge,.52,(10.5,11),(10.2,15),(9.1,18.7),(10,21.6),(7,24.3),(6,28))
    for i in range(3):
        x=i*1.52
        y=26.3-.18*i
        p.poly(b,(x+.12,y),(x+1.42,y-.3),(x+1.25,y+1.5),(x+.17,y+1.7))
        p.line(shade,.85,(x+.66,29.4+jaw),(x+.66,28.55+jaw-.2*i))
    if s>0:
        p.line('#44536d',.3,(3,11),(4.6,13.9),(3.7,14.1),(4.4,15.5))
        p.poly('#92aaca',(.1,14.25),(8.8,12.7),(3.3,14.2),(2,16))
        p.poly('#7f9cb5',(2.1,21.85),(4.2,23.4),(3.9,25.1))
    else:
        p.poly('#e1c698',(.1,14),(8.8,12.6),(5.8,13.8))
        p.line('#717a91',.22,(9.6,13.4),(7.6,14.2),(8.1,14.4),(6.9,15.1))
        p.line('#61708a',.22,(4.6,26),(3.45,24.84),(4.04,24.45),(3.47,23.5))

def diadem(p):
    p.poly('#492042',(-.1,1),(4.3,7),(7.4,2.6),(9,7.6),(13.9,4.1),(11,12.3),(-.1,14))
    p.poly(gold,(-.1,1),(4.3,6.6),(7.5,2),(9,7),(13.8,3.7),(10.6,11.6),(-.1,13.3))
    p.poly('#be5719',(0,2),(4.4,7.6),(0,12.6))
    p.poly(sun,(4.5,7),(7.5,2),(6.7,9.2))
    p.poly('#ac4914',(7.5,2),(9,7.7),(6.7,9.2))
    p.poly('#90302a',(9,8.5),(13.8,3.7),(10.6,10.5))
    p.poly('#561f29',(0,9.6),(10.9,8.4),(10.5,11),(0,12.4))
    p.line(sun,.57,(0,9.6),(10.9,8.4))
    p.line(sun,.62,(0,13.3),(10.7,11.7),(13.8,3.7))
    p.poly('#ffed80',(-.1,3.2),(3.5,8.7),(-.1,13.4))
    p.poly('#c20a32',(-.1,5.1),(2.43,8.7),(-.1,11.8))
    p.poly('#ff5160',(-.1,5.1),(2.43,8.7),(-.1,8.4))
    p.dot(gold,6.5,10.1,.78)
    p.dot(sun,6.36,9.84,.36)

def render(t):
    rise=window(t,3,13,22,30)
    power=window(t,1,10,21,29)
    flare=window(t,10,13,21,25)
    jaw=2.0*window(t,12,16,17,22)
    y=20.95*(1-rise)+.55*sin(t*tau/15)*rise
    im=flames(t,rise,power)
    for side in [-1,1]:
        p=Pen(im,36,y,side)
        armor(p)
        bone(p,side,jaw)
    for side in [-1,1]:
        diadem(Pen(im,36,y-.5*power,side))
    p=Pen(im)
    for j in range(2):
        side=Pen(im,36,0,1 if j==0 else -1)
        side.poly(ink,(0,35),(8,34.6),(10,33.7),(13,33),(15,34),(21,33),(32,36),(0,37))
        side.line('#375490',.35,(8,34.6),(10,33.7),(13,33),(15,34))
    p.star('#ffffff',35.4,7+y-.5*power,1.3)
    rng=random.Random(331)
    for i in range(88):
        u=(rng.random()+t/30*rng.choice([1,2]))%1
        x=36+rng.choice([-1,1])*(rng.uniform(11,35)+1.1*sin(u*9+i))
        v=37-u*36
        r=rng.uniform(.1,.5)*(1-u*.7)
        p.dot(rng.choice([ice,edge,'#e5f7ff',gold]),x,v,r,r*1.68)
    a=data(im)
    for side in [-1,1]:
        x=36+side*5.1; v=y+19.5
        energy=flare*(.9+.15*sin(t*tau/5))
        a+=tint((0,106,255),energy*glow(x,v,3.1,1.9))
        a+=tint((27,177,255),energy*glow(x,v,2.1,.92))
        a+=tint((245,255,255),energy*glow(x,v,.74,1.27))
        a+=tint((62,179,240),window(t,11,13,13,17)*glow(x,v,15,.29))
    a+=tint((0,89,234),jaw*.48*glow(36,y+29.35,3.1,.76))
    a+=tint((124,8,20),glow(36,y+8,2.35)*(.5+power))
    return rgb(a)
