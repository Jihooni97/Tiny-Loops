"""Ouroboros. Articulated scales follow a coil that closes at the fangs."""
from math import atan2, cos, pi, sin, tau

from .atelier import Pen, blank, ease, edged, fade, glow, mix, polar, pulse, tone


ink='#071522'
teal='#087a68'
mint='#4cfbd2'
gold='#ffb932'
sun='#fff4ab'

def spark(p,x,y,r,base='#ffb22f',core='#fff9c5'):
    if r<.12:return
    p.star(base,x,y,r,.27)
    p.star(core,x,y,.7*r,.18)


def sigil(t,power):
    a=t*tau/30
    im=blank()
    p=Pen(im,36,18)
    for side in [-1,1]:
        q=Pen(im,36,18,side)
        for k in range(3):
            x=16+k*4.8+1.7*cos(a*2+k)
            h=3.6-k*.8
            q.line(gold,.63,(x-1,0),(x+1,-h),(x+3,0),(x+1,h),(x-1,0))
            q.dot(sun,x+1,0,.54)
        q.line(gold,.66,(12,0),(32,0))
        spark(q,30,0,2.15+.8*sin(3*a))
    for i in range(16):
        angle=tau*i/16+a*.75
        p.ring(gold,.36,0,0,16.25,angle,angle+.31)
        p.line(sun,.57,polar(0,0,15.5,angle),polar(0,0,16.61,angle))
        p.dot(gold,*polar(0,0,8.86,angle),.35)
    p.ring(gold,.38,0,0,8.07)
    for j in range(2):
        ps=[polar(0,0,7.75,(i*2+j)*pi/3+a) for i in range(4)]
        p.line('#f9a315',.47,*ps)
    p.poly(ink,(0,-6.6),(4.7,0),(0,6.6),(-4.7,0))
    p.line(sun,.76,(0,-6.6),(4.7,0),(0,6.6),(-4.7,0),(0,-6.6))
    p.poly(teal,(0,-5),(3.3,0),(0,5),(-3.3,0))
    p.poly(mint,(0,-4.7),(0,4.7),(-3.3,0))
    p.star(sun,0,0,2.9+sin(4*a))
    return fade(edged(im,'#784312','#ffcd17',.19,.5),power)

def serpent(t):
    a=t*tau/30
    close=pulse(t,1,12,18,30)
    lightup=pulse(t,10,14,19,24)
    y=18+.6*cos(a)
    head=-2.25+.11*sin(a)
    def spine(f):
        ang=head-5.76*f
        rr=12.16+.52*sin(a*2+f*10)*(1-close)
        x,z=polar(36,y,rr,ang)
        w=(1-close)*ease(f,.39,1,'ease_out')
        u=(f-.39)/.61
        if w:
            x=mix(x,34+30*u,w)
            z=mix(z,24+6*sin(8*u+a*2)-13*u,w)
        return x,z
    bg=sigil(t,lightup)
    im=blank()
    p=Pen(im)
    # Back-to-front rows of overlapping lamellae with a moving gold ridge.
    pts=[spine(i/110) for i in range(111)]
    for j in reversed(range(110)):
        f=j/110
        w=3.24-2.88*f**3
        p.line(ink,w*2.16,pts[j],pts[j+1])
        p.dot(ink,*pts[j],w)
    for i in reversed(range(34)):
        f=i/34
        x,z=spine(f);u,v=spine(f+.012)
        q=Pen(im,x,z,1,1,atan2(v-z,u-x))
        w=3.09-2.65*f**3
        gleam=.5+.5*cos(f*22-2*a)
        q.fill('#0b4547',(-1.8,-w),(1,-w),(2.7,0),(.8,w),(-1.7,w))
        q.poly(ink,(-1.4,-w*.65),(1.2,-w*.7),(2.5,0),(1,w*.76),(-1.7,w*.5))
        q.line(tone('#167669',mint,.76*gleam),.48,(.18,-w*.91),(2.36,0),(.18,.81*w))
        q.line(gold if i%4==0 else '#d88825',.47,(-1.48,w*.8),(.51,w*.91),(1.76,.38*w))
        q.line(mint,.53,(-1.3,-.86*w),(.56,-w*.86))
        if i%4==0:q.poly(gold,(-.73,0),(.5,-w*.5),(1.54,0),(.24,.5*w))
    x,z=spine(0)
    r=head+pi/2+.14+.24*(1-close)*sin(2*a)
    p=Pen(im,x,z,1,1,r)
    gape=1.65*(1-close)
    if close<.9:
        p.line('#ff3458',.47,(6,2),(10,3),(12,4+sin(a*4)))
        p.line('#ff3458',.43,(10,3),(12,2+.55*sin(a*4)))
    p.fill(gold,(-2,2),(1,3+gape,6,2+gape,8,3+gape),(6,4+gape,2,5+gape,-2,3))
    p.fill(ink,(-4,1),(-5,-3,-1,-5,3,-3.2),(6,-2.6,7,-.3,9,1),(8,2.8,4,2,2,1.4),(-1,3),(-3,2))
    p.fill(teal,(-4,.6),(-2,-3,0,-4,4,-2.5),(5,-1,7,-.5,8,.89),(4.3,.7),(.2,1.3))
    p.fill(gold,(-6,-4),(-1,-1,1,-5,5,-1.6),(2.8,-2,2.6,2,-2,-.2))
    p.poly(ink,(-1,-1.55),(3,-1.65),(1.8,.19),(.5,.19))
    p.dot(sun,1,-.79,.79)
    p.line(ink,.27,(1,-1.5),(1,-.1))
    p.line(mint,.48,(-4,1),(-2,-.37),(-4,-1.9))
    p.line(sun,.52,(4,-2.47),(7,-.3),(8.7,1.2))
    p.poly(sun,(5,1.85),(6.4,2),(5.4,3.91))
    p.dot(ink,6.33,.03,.4)
    p.line(gold,.63,(-3.9,1.6),(-.75,2.34),(1.6,1.45))
    im=edged(im,'#171323','#36ffc1',.4,.54)
    bg.alpha_composite(im)
    p=Pen(bg)
    for j in range(12):
        u=(j/12+t/30)%1
        xx=36+(20+7*sin(j*2.5))*cos(u*tau)
        v=18+12.7*sin(u*tau)
        spark(p,xx,v,.63+.59*sin(a*2+j*3.14),gold)
    if lightup>0:
        bg=glow(bg,36,18,7,'#27ffd2',.57*lightup)
        p=Pen(bg);spark(p,36,18,3.4*lightup)
    return bg
