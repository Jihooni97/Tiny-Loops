import random
from math import cos, pi, sin, tau
from omens.motion import calculate_arc_motion
from .atelier import Pen, blank, edged, fade, feather, glow, mix, pulse
red='#a20b2c'
fire='#ff3917'
orange='#ff870c'
gold='#ffcd24'
white='#fffee2'
def phoenix(t):
    a=t*tau/30
    lift=pulse(t,0,8,21,30)
    power=pulse(t,1,10,20,29)
    beating=cos(2*a+.68)
    y=17.7+.65*beating+5*(1-power)
    size=.10+.90*lift
    im=blank()
    rng=random.Random(48)
    # Swept primary feathers, each turning at a slightly different point in the stroke.
    for s in [-1,1]:
        p=Pen(im,36,y,size*s,size)
        for j in range(4):
            k=j/3
            wave=sin(a*3+j*.7)
            tip=3+14*k+wave*1.4
            tail=12.7-5*k-1.7*beating+sin(2*a+2*k)
            feather(p,(0,2),(k*3+wave,14),(tip,tail),2.2-k*.5,red,fire,orange)
            p.stroke(gold,.48,(0,3),(wave,7,tip*.37,16,tip,tail))
        bend=-8.7+3.8*beating
        p.fill(red,(0,-1),(6,-9,10,bend-3,14,bend),(16,bend+2,20,bend+3,23,bend+4),
               (21,0,14,3,2,6))
        for j in range(9):
            k=j/8
            flap=cos(2*a+.68-k*.85)
            q=30-12*k**1.8+1.15*sin(a*4+j)
            r=-11+21*k+(4+1.4*k)*flap-3*k*k+.72*sin(3*a+j*.6)
            u=17.7-6*k; v=bend+5.75*k
            start=(1.5+4.4*(1-k),-2.6+6.6*k)
            feather(p,start,(u+3,v+5.6*k),(q,r),1.88,red,fire,orange)
            p.fill(orange,(u-3,v+3.1*k),(u+2,v+2,q-5,r+2,q,r),
                   (q-5.3,r+3.5,u+2,v+4+4*k,u-3,v+3.1*k))
            p.stroke(gold,.48,(u-3,v+3*k),(u+3,v+3.3*k,q-6,r+2.7,q,r))
        for j in range(6):
            k=j/5
            feather(p,(.5,.4+4*k),(8,bend*.69+6*k),(19-4*k,bend+11.5*k),2.15,fire,orange,gold)
        p.fill(gold,(0,1),(7,bend-2,12,bend-3,17,bend-1),(11,bend-1,7,2,3,5))
        p.stroke(white,.62,(2,-1),(8,bend-3,11,bend-2,16,bend-1))
        for j in range(4):
            k=j/3
            feather(p,(0,3),(4,-2+3*k),(11-3*k,bend+1.5+7*k),1.2,orange,gold,white)
    p=Pen(im,36,y,size,size)
    p.fill(red,(-2,6),(-8,-3,-.8,-3,-3,-8),(-6,-12,-7,-10,-9,-14),
           (-4,-11,1,-14,4,-10),(7,-10,8,-8,8,-6),(4,-8,2,-5,3,-2),(5,2,3,7,0,10))
    p.fill(orange,(0,9),(-5,1,-1,-3,-1,-6),(-3,-11,-6,-9,-7,-12),
           (-3,-10,0,-13,4,-9),(1,-7,1,-6,2,-3),(4,1,2,6,0,9))
    p.fill(gold,(0,7),(-1,-2,2,-6,-1,-9),(2,-11,4,-10,5,-8),(1,-8,3,0,0,7))
    p.poly('#641023',(.6,-9.6),(4,-9.3),(2.6,-8.2),(1.45,-8.5))
    p.dot(white,2.5,-9,.4)
    p.fill(white,(4.1,-9.4),(6,-9.8,7,-8.2,7.6,-7),(5.6,-8),(4,-8))
    p.fill(white,(0,5),(-3,0,.9,-2,.5,-5),(3,-2,.6,2,0,5))
    p.stroke(white,.44,(3,-10),(-.2,-14,-4,-9,-9,-14))
    bird=edged(im,'#761028','#ff6800',.43,.62)
    if lift<1:fade(bird,lift)
    p=Pen(bird)
    for j in range(50):
        u=(rng.random()+t/30*2)%1
        side=rng.choice([-1,1])
        spread=1-power
        x=36+side*(rng.uniform(2,30)*(.54+.46*power)+sin(u*7+j)*1.3)
        v=32-u*29
        x=mix(x,36+sin(u*8+j)*u*21,spread)
        r=(.12+rng.random()*.41)*sin(pi*u)**.6
        p.dot(rng.choice([gold,orange,fire]),x,v,r,r*1.8)
    for s in [-1,1]:
        for j in range(3):
            k=(j/3+t/15)%1
            x=36+s*(2+25*k);v=26+5*sin(pi*k)-17*k
            r=(1-lift)*sin(k*pi)**.5
            if r>.06:
                feather(p,(36,23),(36+s*8,30),(x,v),2*r,fire,gold,white)
    if power<.99:
        for j in range(22):
            u=(t/15+j/22)%1
            side=(-1)**j
            q,r=calculate_arc_motion((36+side*27,24),(36,22),8+j%6,u)
            radius=(.44+.28*(j%3))*sin(pi*u)*(1-power)
            if radius>.09:
                p.star(gold,q,r,radius,.32)
        for j in range(4):
            k=1-power
            p.fill([red,fire,gold,white][j],(36,28),(36-k*(11-j*2.55),22,36-k*3+k*sin(a*2)*2,17+j*1.4,36+k*(3-.8*j),10+j*3.2),
                  (36+k*1.4,16+j*2,36+k*(10-j*2.3),24,36,28))
    p.star(white,36,y+1,1.5+3.4*(1-power)+.42*sin(4*a))
    return glow(bird,36,y+1,3+3*(1-power),'#ffd227',.82)
