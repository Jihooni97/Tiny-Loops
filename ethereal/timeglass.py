import random
from math import cos, exp, pi, sin, tau
from PIL import Image, ImageChops, ImageDraw
from .atelier import Pen, S, SIZE, blank, curve, edged, glow, pulse
gold='#ffbb43'
sun='#fff3b2'
dark='#281329'
bronze='#934123'
glass='#51d9ff'
ice='#e8ffff'
blue='#133181'

def chamber(t,flow,fracture):
    im=blank()
    p=Pen(im,36,18)
    profile=curve((-9.65,-12),(-9.65,-5,-2.25,-3,-1.3,0),(-2.25,3,-9.65,5,-9.65,12),
                  (9.65,12),(9.65,5,2.25,3,1.3,0),(2.25,-3,9.65,-5,9.65,-12))
    p.poly((11,35,96,202),*profile)
    p.line(glass,1,*profile)
    rng=random.Random(187)
    for d in (-1,1):
        p=Pen(im,36,18,d,1)
        p.stroke(ice,.64,(9.4,-11),(8.5,-4.6,2,-3,1.2,0),(2,3,9,6,9.4,11))
        p.fill('#2a65c3',(8.5,-11),(7,-5,2,-4,.55,-1),(5,-5,5,-7,4.9,-11))
        p.stroke(glass,.7,(8.6,10),(7.8,6,3.5,4,2.8,3.6))
    p=Pen(im,36,18)
    h=8.4*(1-flow)
    w=h*.88
    p.fill('#f57b14',(0,.1),(-w,-h),(w,-h))
    p.poly(gold,(0,-.2),(-w,-h),(w*.39,-h))
    if w>.05:p.dot(sun,0,-h,w,max(.18,w*.14))
    h2=flow*6.6
    p.fill('#e88717',(-9,11.6),(-7,11,-4,11-h2,0,11-h2),(4,11-h2,7,11,9,11.6))
    p.fill(gold,(-9,11.6),(-6,10.5,-3,11-h2,0,11-h2),(5.6,11.4))
    p.stroke(sun,.63,(-8.8,11.1),(-5,10,-4,11-h2,0,11-h2),(5.7,10.2))
    for j in range(52):
        x=rng.uniform(-1,1)
        y=rng.uniform(0,1)
        if j<22:p.dot(sun,x*w*y,-h*y,.16)
        else:p.dot(sun,x*7*y,11.2-h2*(1-y),.23)
    for i in range(13):
        y=(i*.81+t*1.43)%10.5
        if y<11-h2:
            p.dot(sun,.29*sin(i*3.1),y,.29,.72)
    for d in [-1,1]:
        p=Pen(im,36,18,d,1)
        p.stroke(ice,.7,(7.8,-10),(7.6,-7,5.8,-6,5.3,-5.5))
        p.line(ice,.51,(6.6,7.3),(8,9.3))
        p.star(ice,6.8,-7.6,1.3)
        if fracture>0:
            p.line(ice,.33,(0,0),(5*fracture,-3.5*fracture),(4.5*fracture,-6*fracture),(8*fracture,-12*fracture))
            p.line(ice,.36,(0,0),(1*fracture,6*fracture),(6*fracture,10*fracture),(5*fracture,12*fracture))
    return im

def fragments(base,f):
    # Non-overlapping triangular pieces cut from each bulb, with independent rigid rotations.
    rng=random.Random(744)
    out=blank()
    for d in [-1,1]:
        for s in [-1,1]:
            pts=[(0,0),(0,6),(0,12),(5,12),(11,12),(11,6),(5,6),(3,3),(11,0)]
            for indices in [(0,1,7),(1,2,6),(2,3,6),(3,4,6),(4,5,6),(1,6,7),(5,7,6),(8,7,5),(0,7,8)]:
                tri=[(36+x*s,18+y*d) for x,y in (pts[j] for j in indices)]
                x=sum(q[0] for q in tri)/3;y=sum(q[1] for q in tri)/3
                mask=Image.new('L',SIZE)
                scaled=[(round(i*S),round(j*S)) for i,j in tri]
                md=ImageDraw.Draw(mask);md.polygon(scaled,255)
                raw=base.copy()
                raw.putalpha(ImageChops.multiply(raw.getchannel('A'),mask))
                bb=raw.getbbox()
                if not bb:continue
                piece=raw.crop(bb)
                a=rng.uniform(-128,128)*f
                piece=piece.rotate(a,resample=Image.Resampling.BICUBIC,expand=True)
                dx=rng.uniform(3,20)*s*f
                dy=(rng.uniform(-5,2)*d+1.85*sin(y))*f
                out.alpha_composite(piece,(round((bb[0]+bb[2]-piece.width)/2+S*dx),round((bb[1]+bb[3]-piece.height)/2+S*dy)))
    return out

def timeglass(t):
    a=t*tau/30
    flight=pulse(t,12,18,19,24)
    broken=pulse(t,10,13,23,25)
    flow=.12+.84*pulse(t,0,12,23,30)
    im=chamber(t if t<=18 else (30-t)*1.5,flow,broken)
    if flight>0:im=fragments(im,flight)
    p=Pen(im)
    rng=random.Random(120)
    for i in range(54):
        u=rng.random()
        x=36+rng.choice([-1,1])*rng.uniform(2,27)*flight
        y=(18+u*10)+flight*(rng.uniform(3,32)-(18+u*10))
        if flight>0:p.dot(rng.choice([sun,gold,ice]),x,y,rng.uniform(.18,.57)*flight)
    for d in [-1,1]:
        for s in [-1,1]:
            dx=flight*7.4
            p=Pen(im,36+s*dx,18,s,d,s*flight*.11)
            rod=curve((12,12),(11,8,14,6,13,1.4))
            p.line(dark,2.45,*rod)
            p.line(bronze,1.96,*rod)
            p.line(gold,1,*rod)
            p.line(sun,.34,*rod)
            p.poly(dark,(11,0),(13,-3.2),(15.3,0),(13,3))
            p.poly(gold,(11.4,0),(13,-2.45),(14.6,0),(13,2.45))
            p.dot(blue,13,0,.89)
            p.dot(glass,13,0,.52)
            p.line(gold,.74,(10.7,8.8),(13.6,8.8))
            p.line(sun,.6,(10,10.2),(13.8,10.2))
        p=Pen(im,36,18,1,d,-.115*flight*d)
        p.poly(dark,(-15,12),(-12,10.9),(12,10.9),(15,12),(13,15.4),(-13,15.4))
        p.poly(bronze,(-14.5,12),(14.5,12),(12.4,15.3),(-12.4,15.3))
        p.line(sun,.68,(-13,11.75),(13,11.75))
        p.line(gold,1.1,(-12,14.6),(12,14.6))
        p.line(sun,.34,(-11,15.2),(11,15.2))
        for j in [-11,-8,-5,5,8,11]:
            p.dot(gold,j,13.15,.59)
        p.poly(gold,(-4,13),(0,10.4),(4,13),(0,15.7))
        p.poly(blue,(-2.5,13),(0,11.4),(2.5,13),(0,14.7))
        p.poly(ice,(-2.5,13),(0,11.4),(1,13))
    for i in range(16):
        angle=a+i*pi/8
        x=36+cos(angle)*(21+9*flight)
        y=18+sin(angle)*(9+3*flight)
        r=.45+.5*cos(3*angle+a*2)
        if r>.09:p=Pen(im);p.star(gold if i%2 else ice,x,y,r*1.46,.29)
    im=edged(im,'#201439','#31bfff',.39,.46)
    flash=exp(-((t-12)/1.19)**2)+exp(-((t-24)/1.15)**2)
    im=glow(im,36,18,3+6*flash,'#ffe065',.5+.45*flash)
    p=Pen(im);p.star('#ffffee',36,18,1.4+5*flash)
    if flash>.2:p.line(ice,.54,(36-23*flash,18),(36+23*flash,18))
    return im
