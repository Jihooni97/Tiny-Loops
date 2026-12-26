import random
from math import cos, pi, sin, tau
import numpy as np
from PIL import Image
from .atelier import Pen, S, SIZE, blank, edged, feather, glow, pulse
ink='#09071c'
deep='#1f1646'
blue='#5149a2'
violet='#8c7ce2'
silver='#d8daff'

def loose(p,x,y,angle,r,light):
    c,s=cos(angle),sin(angle)
    def pos(i,j):return (x+r*(c*i-s*j),y+r*(s*i+c*j))
    p.fill(ink,pos(-3,0),(*pos(-2,-2),*pos(1,-2),*pos(4,-.3)),pos(.5,.86),pos(.2,.3),pos(0,1),pos(-2,1.1))
    p.fill(light,pos(-2.8,0),(*pos(-2,-2),*pos(1,-2),*pos(4,-.3)),(*pos(2,-.5),*pos(0,-.7),*pos(-2.8,0)))
    p.stroke(violet,.27*r,pos(-4.5,.56),(*pos(-3,-.32),*pos(.4,-.64),*pos(3,-.42)))

def raven(t):
    a=t*tau/30
    alive=pulse(t,2,10,19,28)
    flap=cos(2*a+.66)
    y=18.9-1.3*flap
    im=blank()
    # Far wing opens behind the beak. The near wing leads the downstroke.
    for far in [True,False]:
        if not far:
            p=Pen(im,36,y)
            for j in range(6):
                feather(p,(2,1),(-7,6+j*.43),(-23+j*1.35,5.8+j*1.35+sin(a*2+j*.25)),2.1,ink,deep,blue)
            p.fill(ink,(-12,6),(-4,-1,6,-5,10,-7),(12,-13,18,-13.6,20,-10),(24,-10,28,-8,29,-5),
                   (26,-6,23,-5,20,-5),(19,-1,16,2,14,2),(15,3.4),(11,3),(11.7,4.6),(6,4),(-5,11,-9,7,-12,6))
            p.fill(deep,(3,-1),(10,-5,11,-13.7,17,-11.6),(22,-10),(18,-9,13,-10,14,-6),(14,-3,7,2,8,3))
            p.stroke(violet,.54,(8,-5),(14,-11,12,-13.6,20,-10))
            p.fill(blue,(20,-9.7),(23,-9.4,27,-8,28.7,-5.4),(26,-7.1,23,-7.6,18.7,-7))
            p.stroke(silver,.34,(19.8,-9.9),(23,-9.5,27.1,-8.5,28.6,-5.6))
            p.line('#6657a4',.32,(19.6,-6),(25,-6.7),(28,-5.6))
            for j in range(4):
                p.stroke(blue,.43,(17-j,-5),(15-j,-3,16-j,-2,12-j,1))
            p.fill(ink,(13,-8.2),(17,-9.55),(19,-8),(16,-6))
            p.poly('#ed174f',(14.5,-8.8),(18.2,-8.3),(16,-6.7))
            p.dot('#ffddd1',16.42,-7.96,.55)
            for i in range(2):
                x=3+4*i
                p.line(ink,.97,(x,5),(x-1,7),(x+1,9),(x+2.5,9.3))
                p.line(blue,.33,(x-.4,7),(x+1,9))
                p.stroke(ink,.6,(x+.5,8.8),(x+4,8.7,x+4,9.3,x+4,10.5))
        swing=cos(2*a+(.14 if far else .66))
        p=Pen(im,36+(4 if far else 1),y+(0 if far else .2))
        for j in range(10):
            k=j/9
            s=cos(2*a+(.15 if far else .66)-k*.93)
            if far:
                tip=(7-19*k+3*s,-12+7*k+6.7*s)
                mid=(7-11*k,-11+5*s)
            else:
                tip=(-15-14*sin(1.8*k)+1.8*s,-11.6+13.9*k+7.6*s+1.1*cos(3*k+2*a))
                mid=(-4-11*k,-13.5+10*k+5.6*s)
            tip=(tip[0],max(-y+1.8,tip[1]))
            mid=(mid[0],max(-y+2,mid[1]))
            feather(p,(3,1+k*2),mid,tip,2.23,ink,deep,blue if far else violet)
        if not far:
            bend=-7.6+5*swing
            p.fill(ink,(4,2),(1,bend-4,-4,bend-3,-12,bend+1),(-17,bend+3,-21,bend+4,-23,bend+6),
                   (-12,bend+6,-7,9,4,2))
            for j in range(7):
                k=j/6
                feather(p,(3,1.4),(-4,bend+2*k+2),(-10-9*k,bend+9.1*k),2.5,ink,deep,blue)
            p.stroke(silver,.58,(4,1),(0,bend-3,-3,bend-3,-12,bend+.7))
            for j in range(4):
                k=j/3
                feather(p,(4,.9),(-1,bend*.56+2*k),(-7-4*k,bend+2+5*k),1.24,deep,blue,violet)
    # A moving irregular cutoff lets loose feathers replace the silhouette.
    if alive<1:
        yy,xx=np.indices((SIZE[1],SIZE[0]),dtype='f')/S
        edge=abs(xx-39)+.43*abs(yy-18)+1.7*np.sin(yy*1.8+xx*.85+t*.32)
        mask=np.clip((alive*42-2-edge)*.5,0,1)
        im.putalpha(Image.fromarray((np.asarray(im.getchannel('A'))*mask).astype('uint8')))
    rng=random.Random(414)
    p=Pen(im)
    for j in range(29):
        v=(j/29+t/30)%1
        radius=(1-alive)*.83+.17
        x=36+sin(v*tau)*radius*rng.uniform(14,31)
        z=18+cos(v*tau)*radius*rng.uniform(6,13)+sin(a*3+j)
        if j<4:
            x=7+v*58
            z=24+6*sin(v*tau+j)
        sc=rng.uniform(.51,1.17)*(sin(v*pi) if j<4 else (1-alive)**.6)
        if sc>.13 and (j>=4 or abs(x-34)>22 or z>y+12):loose(p,x,z,a*2+j*1.4,sc,blue if j%2 else deep)
    # Silver leading edge on dark menu bars, ink silhouette on bright ones.
    im=edged(im,'#9792db','#6955ff',.33,.28)
    if alive>.96:
        shine=pulse(t,9,13,16,21)
        im=glow(im,52.2,y-8,2.8,'#ff0035',.72*shine)
        p=Pen(im)
        p.star('#ff3056',52.25,y-7.95,.38+1.62*shine)
        p.dot('#fff1ed',52.3,y-8,.4+.24*shine)
        if shine>.3:p.line('#ff3b58',.28,(52.25-6*shine,y-8),(52.25+6*shine,y-8))
    return im
