import random
from math import atan2, cos, pi, sin, tau
from .atelier import Pen, blank, edged, fade, feather, glow, mix, polar, pulse, shade
ink='#07154f'
shade='#0e2b86'
deep='#084abf'
blue='#048df9'
aqua='#40e6ff'
ice='#edffff'

# Knee/hock, fetlock and hoof tracks. Trailing legs land before the leading pair.
FORE=[
 (53,19,60,21,64,23),(53,21,57,27,61,29),(48,23,51,30,54,32),
 (45,23,44,30,46,32),(41,24,38,30,40,32),(42,24,34,27,33,30),
 (46,22,39,24,36,27),(50,20,43,23,40,26),(52,17,49,22,45,24),(53,17,56,21,53,24)]
HIND=[
 (17,20,11,25,7,25),(18,21,13,27,10,27),(19,23,17,29,14,30),
 (22,25,23,29,20,32),(25,24,31,28,33,31),(27,23,34,29,37,32),
 (23,24,28,30,30,32),(18,24,20,30,22,32),(15,22,13,29,15,32),(15,20,9,26,8,29)]
def pose(track,t):
    i=int(t)%10
    return [mix(x,y,t%1) for x,y in zip(track[i],track[(i+1)%10])]

def bolt(p,pts,color,width,rng):
    path=[pts[0]]
    for x,y in pts[1:]:
        q,r=path[-1]
        path.extend([((x+q)*.5+rng.uniform(-.8,.8),(y+r)*.5+rng.uniform(-.91,.91)),(x,y)])
    p.line(deep,width*2.5,*path)
    p.line(color,width,*path)

def limb(p,t,front,far,dy):
    k,v,e,f,h,g=pose(FORE if front else HIND,t)
    v+=dy*.53
    if front:
        x,y=45,15+dy
        elbow=(42.8+(k-46)*.34,20+dy)
        joint=(k,v)
    else:
        x,y=25,14.5+dy
        elbow=(27.5+(k-21)*.58,20+dy)
        joint=(k,v)
    base=ink if far else shade
    middle=deep if far else blue
    light=blue if far else aqua
    def muscle(start,end,wa,wb,c):
        x1,y1=start;x2,y2=end
        a=atan2(y2-y1,x2-x1)+pi/2
        p.poly(c,polar(x1,y1,wa,a),polar(x2,y2,wb,a),polar(x2,y2,-wb,a),polar(x1,y1,-wa,a))
        p.dot(c,x1,y1,wa)
        p.dot(c,x2,y2,wb)
    muscle((x,y),elbow,4.1 if not front else 3.4,2.75 if not front else 2.3,base)
    muscle(elbow,joint,2.32,1.21,base)
    muscle(joint,(e,f),1.26,.77,base)
    muscle((e,f),(h,g),.76,.64,base)
    p.line(middle,1.54,(x,y),elbow,joint)
    p.line(light,.63,(elbow[0]+.56,elbow[1]),(k+.5,v),(e+.3,f),(h,g))
    a=atan2(g-f,h-e)
    p.poly(ink,polar(h,g,1.54,a),polar(h,g,1.19,a+1.75),polar(h,g,1.48,a+2.64),polar(h,g,1.46,a-1.16))
    p.line(ice if not far else blue,.64,polar(h,g,1.19,a+1.75),polar(h,g,1.45,a),polar(h,g,1.2,a-.92))

def horse(t):
    a=t*tau/10
    dy=1.45-.89*cos(a)+.47*sin(2*a)
    nod=dy+.46*sin(a+.5)
    trans=pulse(t,20,24,25,30)
    rng=random.Random(6720+int(t)%10)
    im=blank();p=Pen(im)
    limb(p,t+1.44,False,True,dy)
    limb(p,t+1.25,True,True,dy)
    # Streaming tail and bright perimeter strands.
    for j in range(8):
        k=j/7
        pointy=(2.6+4.5*k+1.6*sin(a+j*.6),8+14*k+2*sin(a+4*k))
        c=(11-2*k,4.8+14*k+3.3*sin(a+.61+2*k))
        feather(p,(24.6,13.2+dy+2*k),c,pointy,2.3-k,shade,blue,aqua)
        p.stroke(ice if j%3==0 else aqua,.42,(24,14+dy),(18,12+dy,c[0],c[1],*pointy))
    limb(p,t,False,False,dy)
    limb(p,t,True,False,dy)
    p=Pen(im,0,dy)
    p.fill(shade,(20,17),(18,12,23,8.6,28,10.7),(35,12.7,39,11.6,43,9.2),
           (49,7,51,16,45,19),(42,22.7,34,21.8,30,20),(26,18.5,24,21,20,17))
    p.fill(blue,(20.4,15.2),(21,10,25,9.5,31,12),(32,14,28.5,17.5,25,18.9),
           (27.7,15.2,24,12,20.4,15.2))
    p.fill(deep,(29,18.7),(32,16,34,12.7,30,11.2),(35,12.8,40.5,11.6,44,9.6),
           (40.3,12,39,16.2,41,19),(37,21,32,19,29,18.7))
    p.stroke(aqua,1,(20,14.8),(22,8.3,27,10.4,31,11.6),(37,13.1,42,10.5,44,9))
    p.fill(aqua,(21.5,15),(23,11,27,11.6,28.6,13),(25,12.4,24,13.5,21.5,15))
    p.stroke(blue,.68,(28.7,18),(32,19,37,21.3,40,19.9))
    p.stroke(ice,.53,(29,20),(33,20,38,23,43,20.5))
    # Arched neck, withers, chest and cheek.
    dh=nod-dy
    p.fill(shade,(37,13),(45,8,46,2+dh,55,5+dh),(58,6+dh,55,10+dh,52,11+dh),
            (49,12,50,16,47,19),(43.7,21,40.3,18.5,40.2,17))
    p.fill(blue,(39,13),(44,9,47,4+dh,54,5.8+dh),(47,7.2,49,13,43,15),(48,9.5,44,11,39,13))
    p.fill(deep,(42,19),(49,16,47,9,52,8),(51,12,48,21,42,19))
    p.stroke(aqua,1,(54,9+dh),(48,10,51,18.5,45.5,19))
    p.stroke(ice,.48,(41.3,18.8),(40,15,43,13,46,13))
    p.stroke(blue,.8,(40,17),(39.8,16,40.1,13,42,12))
    for j in range(9):
        k=j/8
        start=(54-11*k,4.6+6.5*k+dh)
        end=(39-12*k+sin(a+4*k),3.9+6.5*k+1.4*sin(2*a+5*k))
        feather(p,start,(44-9*k,2.15+8.3*k+1.02*sin(a+4*k)),end,1.62,deep,blue,aqua)
        p.stroke(ice,.48,start,(48-10*k,4+7*k,43-11*k,1.8+7*k+sin(a+k),*end))
    p=Pen(im,0,nod)
    p.fill(shade,(51,6),(52,4,55,4,56,4.2),(59,3.4,60,5.7,61,7.1),
         (65,10.2),(65.5,11.6),(64.3,13.1),(62.2,12.7),(61,11.8),(57,10.7),
         (52,12.4,51.2,9,51,6))
    p.poly(shade,(54,5.4),(53,1.4),(56,3.55),(56.3,5),(58,1.35),(58.6,5))
    p.line(aqua,.6,(53,1.4),(56,3.55),(58,4.6),(58,1.35))
    p.fill(blue,(52,6),(54,4.2,58,3.7,59,5.2),(61,8),(55,7),(56,9,53,10,52,6))
    p.stroke(ice,.72,(52,5.3),(57,4.4,58.5,3.4,61,7.2),(65,10.3))
    p.poly(ink,(55.8,5.9),(60,6.3),(58,8.1))
    p.line(ice,.85,(57,6.55),(59.3,6.9))
    p.dot(ice,58.6,6.8,.52)
    p.line(aqua,.55,(57,10.7),(61.5,11.15),(63.6,11.9))
    p.dot(ink,63.8,10.5,.57)
    p.line(blue,.6,(61.5,12),(64,13),(65.3,11.6))
    im=edged(im,'#061141','#00bfff',.45,.65)
    if trans:
        im=fade(im,1-trans)
    # A discharge takes the place of the gallop, then resolves into the next stride.
    p=Pen(im)
    for j in range(3):
        y=10+j*7+rng.uniform(-2,2)
        limit=21 if j==0 else (13 if j==1 else 16)
        if j!=1 and trans<.1 and t%3!=j:continue
        pts=[(rng.uniform(2,5),y)]
        for i in range(1,7):
            x=3+i/6*mix(limit,63,trans)
            v=y+rng.uniform(-3.5,3.5)*(1+trans)
            pts.append((x,v))
        bolt(p,pts,aqua,.5+.29*trans,rng)
    if trans>.1:
        k=trans
        q=Pen(im,36,18,k,k)
        q.poly(deep,(-33,7),(-3,-2),(-12,-5),(32,-11),(5,0),(13,4),(-32,11))
        q.poly(aqua,(-33,7),(1,-2),(-9,-5),(32,-11),(2,0),(11,4),(-32,10))
        q.poly(ice,(-30,8),(4,-2),(-5,-4),(30,-10),(0,.55),(7,3))
        im=glow(im,36,18,8,'#39ccff',.7*trans)
    p=Pen(im)
    rng=random.Random(338)
    for j in range(33):
        u=(t/10+j*.136)%1
        x=3+u*60;y=31+sin(a*2+j)*1.92
        if j%3==0:y=12+sin(a+j)*8
        p.dot(aqua if j%2 else ice,x,y,.11+.36*rng.random())
    return im
