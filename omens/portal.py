"""Other Side. Last light on the black dunes."""
import random
from math import cos, pi, sin, tau

import numpy as np

from .art import Pen, X, Y, avg, data, glow, ramp, rgb, smooth, step, tint, window

dark='#07071b'
pink='#ff7481'
bright='#ffe8b4'
cyan='#86faff'
L,R,T,B=30,49,4.1,27.4
def desert():
    sky=ramp(Y,[(0,(7,4,34)),(9,(44,17,76)),(17,(145,36,99)),(23,(255,99,68)),(27,(255,187,106)),(36,(15,8,34))])
    sky+=tint((123,36,6),glow(60,18,9,7))
    r=np.hypot(X-60,Y-17)
    disk=ramp(Y,[(10,(255,74,86)),(21,(255,222,131))])
    sky=np.where((r<5.35)[...,None],disk,sky)
    sky+=tint((68,22,7),np.exp(-np.abs(r-5.36)*6))
    im=rgb(sky)
    p=Pen(im)
    for x,y,w,c in [(59,15,3,'#ff5762'),(68,16,8,'#e54a6a'),(63,18,10,'#e24967'),(58,18.7,9,'#fc6860'),(13,13,15,'#9b3265'),(4,12,13,'#712564'),(16,20,14,'#fc825a')]:
        p.poly(c,(x-w,y),(x+3,y-.41),(x+w,y+.13))
    rng=random.Random(382)
    for j in range(2):
        c=['#943060','#451944'][j]
        points=[(-1,32)]
        for i in range(48):
            x=i*1.6
            y=21+2.5*j-3*cos(x*.18+j*2.1)+rng.uniform(-2,2)
            points.append((x,y))
        p.poly(c,*points,(74,33))
    for x,b,w,h in [(1,24,2.4,13),(8,25,1.2,7),(10.6,25,.73,4),(22,26,1,7),(53,26,.7,4.3),(66,23,1.45,9.4),(70,22,1.8,15)]:
        p.poly('#200e36',(x-w,b),(x-.62*w,b-h),(x+.8*w,b-h-.48),(x+w,b))
        p.line('#ff7367',.22,(x+w,b),(x+.8*w,b-h-.48),(x-.62*w,b-h))
    for j,c in enumerate(['#36102e','#170c29','#08081b']):
        pts=[(x/4,23.5+j*2.7+1.82*sin(x/33+1.52*j)-.004*(x/4-36)**2) for x in range(290)]
        p.poly(c,(0,36),*pts,(73,36))
        p.line(['#e4515c','#7d2547','#4b204d'][j],.25,*pts)
    for i in range(90):
        x=rng.uniform(0,72); y=rng.uniform(28,36)
        p.line(rng.choice(['#210e2b','#441635','#411838']),.21,(x,y),(x+rng.uniform(.3,2),y-.15))
    return im

DUSK=desert()
def cosmos(t):
    a=t*tau/30
    x=X-39.55; y=Y-14.4+.58*sin(a)
    r=np.hypot(x,y)
    u=.84*x-.54*y
    v=.54*x+.84*y
    cloud=np.sin(.39*X+.6*Y+a)+.45*np.sin(X+.83*Y+2*a)+.3*np.cos(X*2-Y*.67-a)+.15*np.sin(X*4.5+Y*2+a)
    band=v+4*cloud+1.1*sin(a)
    sky=ramp(Y,[(3,(4,4,51)),(10,(26,26,126)),(20,(27,2,88)),(26,(6,174,217)),(28,(178,255,255))])
    sky+=tint((111,23,148),np.exp(-abs(band-3)/4))
    sky+=tint((85,120,255),np.exp(-abs(band+6)/1.6))
    sky+=tint((120,69,78),np.exp(-abs(band-4)/.77))
    sky+=tint((0,136,211),np.exp(-abs(r-6.2)*.94))
    light=np.clip((.6*x-.78*y)/6.05,0,1)
    atmosphere=np.clip((r/6.13)**5,0,1)
    zone=-.26*x+y+.27*np.cos(x*1.05+y*1.65+a)+.21*np.sin(x*.32-y*1.74-2*a)
    belts=np.sin(zone*2.1+a)+.56*np.sin(zone*4.3)+.37*np.cos(zone*7-a)
    planet=ramp(light+.19*atmosphere+.05*belts,[(0,(16,4,54)),(.25,(45,7,126)),(.48,(77,53,212)),(.72,(4,162,249)),(1,(87,247,255)),(1.25,(248,251,255))])
    planet+=tint((109,13,100),atmosphere)
    planet+=tint((255,140,83),np.exp(-abs(r-5.96)*3)*(1-light))
    # Orbit inclined to the horizon, with separate near and far arcs.
    rx=.922*x-.387*y
    ry=.387*x+.922*y
    ring=np.hypot(rx,ry*4.45)
    front=(ry>0)|(r>6.08)
    saturn=np.where((r<6.07)[...,None],planet,sky)
    weight=(.95*np.exp(-((ring-8.35)/.82)**2)+.7*np.exp(-((ring-9.76)/.29)**2)+.6*np.exp(-((ring-7.21)/.28)**2))*front
    saturn+=tint((255,168,146),weight*1.24)
    saturn+=tint((255,102,56),.6*np.exp(-abs(ry-1.5)*1.44)*front)
    im=rgb(saturn)
    p=Pen(im)
    rng=random.Random(99)
    for i in range(129):
        xx=rng.uniform(L,R);yy=T+((rng.random()+t/30)%1)*(B-T)
        if (xx-39.55)**2+(yy-14.4+.58*sin(a))**2>41:
            p.dot(rng.choice([cyan,'#ffd0f7','#fffaff']),xx,yy,rng.uniform(.07,.24))
    for xx,yy in [(33,8),(46.8,19.4),(37,23.2),(45,5.8)]:
        p.star('#fff9e6',xx,yy,.91+.31*sin(a*3+xx),.23)
    return data(im)

def gate(p):
    p.poly(dark,(27.9,28),(27.9,3.4),(29,2.15),(50.6,2.15),(50.6,28))
    p.line('#996987',.42,(27.9,28),(27.9,3.4),(29,2.15),(50.6,2.15))
    p.line('#ffc77f',.36,(29,27.6),(29,3),(49.9,3),(49.9,27.6))
    p.line('#d77866',.46,(30,27.5),(30,4.1),(49,4.1),(49,27.5))
    for x in [29,49.95]:
        for y in [3,9,15,21,27]:
            p.poly(bright,(x-.44,y),(x,y-.73),(x+.44,y),(x,y+.73))

def door(im,amt,t):
    # Projection of the door leaf about a vertical hinge.
    theta=amt*1.928
    def project(u,v):
        z=1/(1-.203*sin(theta)*u)
        return (L+19*cos(theta)*u*z,15.75+(v-15.75)*z)
    p=Pen(im)
    def shape(c,*pts):
        p.poly(c,*[project(*pt) for pt in pts])
    def line(c,w,*pts):
        p.line(c,w,*[project(*pt) for pt in pts])
    shape('#100824',(0,T),(1,T),(1,B),(0,B))
    shape('#271139',(0,T),(1,T),(1,T+.55),(.5,16),(0,B))
    for s in (0,1):
        d=1-2*s
        line('#b9616b',.32,(s+.065*d,B-1),(s+.065*d,T+1),(.5,T+1))
        line('#7f3964',.37,(s+.12*d,24.7),(s+.12*d,7),(.5,15),(s+.12*d,24.7))
        shape('#361843',(s+.1*d,15.7),(.5,6.5),(.5,24))
        line('#e59c7e',.41,(s+.15*d,15.7),(.5,6.5),(.5,24.5),(s+.15*d,15.7))
    shape('#080823',(.5,9),(.72,15.7),(.5,22.4),(.28,15.7))
    shape('#ffa754',(.5,12),(.59,15.7),(.5,19.4),(.41,15.7))
    line('#fff2cb',.51,(.5,13),(.5,18.4))
    if theta>pi/2:
        shape('#035fcb',(.5,11),(.68,15.7),(.5,20.4),(.32,15.7))
        shape(cyan,(.5,12.6),(.60,15.7),(.5,18.8),(.4,15.7))
    line(cyan if amt>.16 else '#ffc673',.66,(1,T),(1,B))
    line('#f7b980',.34,(0,T),(1,T))

def witness(p,t):
    x=17.7
    phase=t*tau/30
    p.poly(dark,(x-1,27),(x+1.3,27),(x+1.8,31.8),(x+.8,31.8),(x,29.3),(x-.87,31.8),(x-1.86,31.8))
    p.poly('#050514',(x-1.34,23.2),(x-.79,21.7),(x+.71,21.4),(x+1.52,23),(x+1.25,24),(x+2.22,27.6),(x-1.84,29.7))
    p.line('#ffd295',.45,(x-.58,21.75),(x+.69,21.4),(x+1.32,22.53),(x+.92,23.4),(x+1.99,27))
    for i,c in [(1,'#86114a'),(0,'#ec273d')]:
        pts=[(x+1.03-u*12,24+u*(3.5+i)+u*sin(7*u-3*phase+i)*1.35) for u in np.linspace(0,1,52)]
        p.poly(c,*pts,(x-6,27.2+i),(x-8,29.6+i),(x-2,28.6+i))
        p.line('#fd7553',.32,*pts)
    p.line(dark,.41,(x+1.6,31.65),(x+2.92,23.7))
    p.dot(bright,x+2.92,23.65,.52)
    p.line('#431536',.42,(x+2,32),(x-3.7,32),(x-8,33))

def render(t):
    a=t*tau/30
    amt=window(t,2,13,21,30)
    light=window(t,3,11,22,29)
    im=DUSK.copy()
    rng=random.Random(55)
    p=Pen(im)
    for i in range(84):
        x=rng.uniform(0,72);y=rng.uniform(0,14)
        p.dot('#ffe5e7',x,y,.13+.082*sin(3*a+i))
    p.star('#ffce93',12,6,.85+.24*sin(2*a))
    x=29-(t%30)*1.25;y=-2+t*.81
    if y<14:
        m=1-step(y,9,14)
        p.poly(avg((83,26,98),(234,187,254),m),(x,y),(x+7*m,y-4.65*m),(x+.25,y+.21))
        p.dot('#ffffed',x,y,.31*m)
    gate(p)
    scene=data(im)
    mask=(X>=L)&(X<R)&(Y>T)&(Y<B)
    scene[mask]=cosmos(t)[mask]
    # Reflection of the portal in shallow rippling water.
    z=Y-B
    spread=9.6+z*.93
    width=spread*np.clip(1-np.cos(amt*1.928),0,1)
    u=X-39.5
    delta=1.24*np.sin(z*5-a*4)+.46*np.cos(z*12+a*3)
    refl=smooth((spread-abs(u+delta))/2)*smooth((u+delta-spread+2*width)*1.6)*smooth(z*3)
    grain=(.31+.36*np.sin(Y*6-a*4+X*.17)+.16*np.cos(Y*11+X*.04+a*2)+.16*np.sin(Y*22-a*3))
    water=ramp(u+delta,[(-16,(220,26,141)),(-7,(81,57,219)),(4,(28,202,255)),(17,(147,43,199))])
    scene+=water*tint([1,1,1],light*refl*(np.clip(grain,0,1)+.24)*np.exp(-abs(z)/8))
    scene+=tint((121,198,239),light*glow(40,27.25,11,1.2))
    im=rgb(scene)
    door(im,amt,t)
    p=Pen(im)
    for i in range(59):
        phase=(rng.random()+t/30)%1
        dx=rng.uniform(-18,18)
        x=39.5+dx*(.37+phase*1.26)
        y=27.35-phase*rng.uniform(5,27)
        r=rng.uniform(.1,.41)*light*sin(phase*pi)
        if r>.065:
            p.dot(rng.choice([cyan,'#ffb8dd','#ffeff3']),x,y,r)
    for i in range(34):
        x=39.5+rng.uniform(-14,14)
        y=27.5+(rng.random()+t/30)%1*8.4
        if 49-19*light<x<50 and light>.22:
            w=rng.uniform(.25,2.2)*light
            p.line(avg((23,16,49),(134,213,246),light*.65),.21,(x-w,y),(x+w,y))
    witness(p,t)
    scene=data(im)
    scene+=tint((79,179,224),light*(glow(49,15.65,.62,14)+glow(30,15.65,.52,14)))
    scene+=tint((67,94,211),light*(glow(48.6,19,2.8,13)+glow(30,18,2.3,13)))
    scene+=tint((104,196,210),light*glow(39.5,B,10,.64))
    scene+=tint((210,70,16),(1-light)*glow(39.5,15.7,2.1,3.6)*(.8+.23*cos(3*a)))
    scene+=tint((45,61,132),window(t,6,9,10,14)*glow(41,17,19,10))
    return rgb(scene)
