from math import cos, exp, sin, tau
from .atelier import Pen, blank, curve, edged, glow, mix, polar
ink='#200f20'
shadow='#643024'
gold='#f3a746'
brass='#b66025'
sun='#fff3b3'
wine='#740e2f'
def cog(p,x,y,r,n,angle):
    teeth=[]
    for i in range(n):
        for u,rad in [(-.48,.84),(-.28,.84),(-.19,1),(.19,1),(.28,.84),(.48,.84)]:
            teeth.append(polar(x,y,r*rad,angle+(i+u)*tau/n))
    p.poly(ink,*teeth)
    p.line(ink,.95,*teeth,teeth[0])
    p.poly(brass,*teeth)
    p.line(gold,.45,*teeth,teeth[0])
    p.dot(ink,x,y,r*.645)
    spokes={14:7,12:6,8:4}[n]
    for j in range(spokes):
        a=angle+j*tau/spokes
        tip=polar(x,y,.7*r,a)
        p.line(brass,r*.15,(x,y),tip)
        p.line(sun,.24,(x,y-.24),(tip[0],tip[1]-.24))
    p.ring(gold,.63,x,y,r*.71)
    p.ring(sun,.44,x,y,r*.76,3.2,5.4)
    p.ring(shadow,.35,x,y,r*.76,.12,2.46)
    p.dot(ink,x,y,r*.35)
    p.dot(gold,x,y,r*.27)
    p.dot(shadow,x,y,r*.16)
    p.dot(sun,x-.24*r,y-.15*r,.35)
def heart(t):
    a=t*tau/30
    b=t%15
    throb=exp(-((b-3)/1.5)**2)+.71*exp(-((b-7.2)/1.24)**2)
    scale=.89+.105*throb
    im=blank()
    # Twin traces echo the double heartbeat.
    for d in [-1,1]:
        p=Pen(im,36,18,d)
        pts=[(15,0),(18.6,0),(20,-1.8),(21,1.3),(22.5,-2.9),(24,5.5+throb*1.3),(26,-8-throb*3.3),(28,2.5),(29.6,-.9),(31,0),(34,0)]
        p.line('#a91835',1.36,*pts)
        p.line('#ff6252',.68,*pts)
        p.line('#ffe5a1',.27,*pts)
        u=15+b/15*19
        for (x,y),(q,r) in zip(pts,pts[1:]):
            if x<=u<q:
                p.star('#fff3a9',u,mix(y,r,(u-x)/(q-x)),1.18)
        p.dot(gold,34,0,.65)
    for d in [-1,1]:
        p=Pen(im,36,17.1,scale*d,scale)
        shell=curve((-.1,-9),(8,-20,19,-12.7,17.4,-4),(16.4,4,7,10,.0,16))
        p.poly(ink,*shell)
        p.line(shadow,2.65,*shell)
        p.line(gold,1.64,*shell)
        p.line(sun,.54,*shell)
        p.fill(wine,(0,-6),(10,-17,18,-10,15,-2),(13.9,3,4,10,0,13))
        p.fill('#d62431',(.2,11),(6,-3,14,-10,15,-5),(13.7,3,5,7,.2,11))
        p.fill('#451633',(0,1),(4,-12,13,-17,15,-6),(16,-1,10,4,6,2))
        p.stroke('#ffcf76',.68,(0,13),(4,8,10,6,14.3,.7))
        for i in range(5):
            x,y=shell[5+i*6]
            p.dot(shadow,x,y,.72)
            p.dot(sun,x-.16,y-.2,.36)
    p=Pen(im,36,17.1,scale,scale)
    speed=a*3/7+.05*sin(2*a)
    cog(p,-8.55,-4.6,6.8,14,speed)
    cog(p,2.8,-7.25,5.7,12,-speed*14/12+.083)
    cog(p,11,-3.25,4.02,8,speed*14/8+.21)
    cog(p,-5.45,4.42,3.66,8,-speed*14/8+.18)
    cog(p,5.1,4.0,3.65,8,speed*14/8)
    for d in [-1,1]:
        p=Pen(im,36,17.1,d*scale,scale)
        p.stroke(ink,1.74,(1,13.8),(6.8,8,15,7,15.4,-3.2))
        p.stroke(gold,.94,(1,13.8),(6.8,8,15,7,15.4,-3.2))
        p.stroke(sun,.42,(1.4,13.5),(6.8,8,15,7,15.4,-3.2))
        p.poly(brass,(0,16),(0,9.8),(3.4,10.2))
        p.line(sun,.55,(0,15.6),(3.4,10.2))
        p.dot('#ff5540',13.6,3,.84)
        p.dot(sun,13.3,2.7,.36)
    p=Pen(im,36,17.1,scale,scale)
    p.dot(ink,0,1.2,6)
    p.ring(brass,1.1,0,1.2,5.3)
    p.ring(sun,.5,0,1.2,5.5,-3,0)
    for j in range(8):
        x,y=polar(0,1.2,5.2,j*tau/8+a*.25)
        p.dot(gold,x,y,.48)
    p.dot('#86002b',0,1.2,4.32)
    for j in range(8):
        p.poly(['#f40839','#aa072f','#ff6255','#e11027'][j%4],(0,1.2),polar(0,1.2,4.17,j*tau/8),polar(0,1.2,4.17,(j+1)*tau/8))
    p.dot('#ff4133',0,1.2,2.56)
    p.star('#ffc264',0,1.2,2.1+2*throb,.36)
    p.dot('#fff9cf',-1.3,-.33,.77)
    p.star(sun,-13,-9,1.7+sin(a*3))
    p.star(sun,15,-8,1.45+cos(a*2))
    im=edged(im,'#461627','#ff9640',.48,.44)
    im=glow(im,36,18.2,6+throb*3,'#ff1541',.54+.46*throb)
    p=Pen(im)
    p.star('#fffacf',36,18.2,1.5+2.3*throb)
    if throb>.32:p.line('#ffb791',.32,(36-8*throb,18.2),(36+8*throb,18.2))
    return im
