"""The Last Voyage, rendered at 8× menu bar resolution."""
import random
from math import cos, sin

import numpy as np
from PIL import Image, ImageDraw

from .motion import calculate_arc_motion, create_gradient_background, interpolate

S=8
W,H=72*S,36*S
ink='#090f28'
cream='#fff5cf'
ice='#beeee6'
aqua='#48c6ce'
blue='#16609a'
sea='#0e326b'

def ease(x,a,b,mode='ease_in_out'):
    return interpolate(0,1,max(0,min(1,(x-a)/(b-a))),mode)

def bez(p0,p1,p2,p3,n=48):
    return [tuple(a*(1-t)**3+3*b*t*(1-t)**2+3*c*t*t*(1-t)+d*t**3
                  for a,b,c,d in zip(p0,p1,p2,p3)) for t in (i/n for i in range(n+1))]

def path(*pts):
    out=[pts[0]]
    for p in pts[1:]:
        if len(p)==2: out.append(p)
        else: out.extend(bez(out[-1],p[:2],p[2:4],p[4:])[1:])
    return out

class Pen:
    def __init__(self,img,transform=lambda x,y:(x,y)):
        self.d=ImageDraw.Draw(img)
        self.xy=lambda pt:tuple(round(v*S) for v in transform(*pt))
    def fill(self,c,pts):
        self.d.polygon(list(map(self.xy,pts)),fill=c)
    def line(self,c,w,pts):
        self.d.line(list(map(self.xy,pts)),fill=c,width=max(1,round(w*S)),joint='curve')
    def dot(self,c,x,y,r):
        a,b=self.xy((x,y))
        k=r*S
        self.d.ellipse((a-k,b-k,a+k,b+k),fill=c)

def sky():
    y,x=np.mgrid[:H,:W]/S
    radius=np.hypot(x-49,y-14.9)
    def mix(a,b,t):
        return np.array(a)+(np.array(b,dtype=float)-a)*np.clip(t,0,1)[...,None]
    bg=mix([15,16,53],[128,48,85],y/19)
    bg=mix(bg,[255,118,71],(y-10)/15)
    bg+=np.exp(-np.maximum(0,radius-12)*.23)[...,None]*[97,31,9]
    disc=mix([255,49,40],[255,159,54],(y-2)/14)
    disc=mix(disc,[255,233,148],(y-14)/10)
    bg=np.where((radius<12.45)[...,None],disc,bg)
    bg[np.abs(radius-12.45)<.12]=[255,177,88]
    ocean=np.array(create_gradient_background(W,H,(72,45,84),(9,26,64)))
    bg[24*S:]=ocean[24*S:]
    return Image.fromarray(bg.clip(0,255).astype('uint8'))

SKY=sky()
def distance(p,t):
    rng=random.Random(88)
    for i in range(44):
        x,y=rng.random()*72,rng.random()*15
        if (x-49)**2+(y-15)**2>185:
            p.dot('#ffcb9b',x,y,.10+.08*cos(i+t*.45))
    for x,y,w,c in [(6,7,21,'#672452'),(19,10,25,'#9f3352'),(9,11.3,16,'#da4856'),
                    (68,8,11,'#9e2b49'),(68,9.4,8,'#da3c45'),(35,13.1,9,'#bf3547'),
                    (72,16,18,'#d43a42'),(63,17,5,'#fd6342'),(70,20,12,'#862849')]:
        x-=.13*t
        p.fill(c,[(x-w,y),(x-1,y-.32),(x+2,y-.87),(x+w,y+.11),(x-4,y+.23)])
    for x,y in [(65,6.4),(68,4.9),(63,4.6)]:
        h=.46+.4*cos(t*1.08+x)
        x+=.19*t
        y+=.4*sin(t*.55+x)
        p.line(cream,.26,[(x-1.2,y-h),(x-.48,y-.38),(x,y),(x+.42,y-.4),(x+1.2,y-h*.84)])
    p.fill('#592045',[(54,24),(59,23.6),(61,22),(63,22.6),(67,19),(68,20),(73,16),(73,24)])
    p.fill('#251636',[(61,24),(67,22),(69,20.6),(70,21.1),(73,19),(73,24)])
    for i in range(52):
        x=rng.uniform(34,75)+sin(i+t*.4)*1.2
        y=rng.uniform(24.25,30)
        d=rng.uniform(.4,3.2)
        c=rng.choice(['#ffaf54','#fc5b39','#ffdf8a']) if abs(x-50)<rng.uniform(0,14) else '#c14c52'
        p.line(c,.25,[(x-d,y),(x+d*.2,y)])

def ship(img,t):
    phase=t*.42
    x=46.4+.24*t
    y=26.35+1.03*sin(phase)-.35*ease(t,15,23)
    tilt=.11*cos(phase)-.06+.24*ease(t,16,22)
    a,b=cos(tilt),sin(tilt)
    p=Pen(img,lambda u,v:(x+u*a-v*b,y+u*b+v*a))
    gold='#f99945'
    def flag(u,v,size):
        strip=[(u-i/5,v+.32*sin(i*.55-t*1.08)+.08*i/5) for i in range(size)]
        p.fill('#ec2635',strip+[(q,r+1.22*(1-i/size)) for i,(q,r) in reversed(list(enumerate(strip)))])
        p.line('#ff9542',.23,strip)
    for u,v in [(-6,-15),(-.8,-21.1),(5.6,-14.1)]:
        p.line(ink,.54,[(u,0),(u,v)])
    flag(-.8,-20.8,31)
    flag(-6,-15,17)
    for line in [[(-11,-4),(-6,-14),(-.8,-19.6),(5.6,-13.7),(13,-4.8)],
                 [(-.8,-19.5),(9,-3)],[(5.6,-13),(-2,-2)],[(-.8,-18.5),(-8,-2)],
                 [(-.8,-19),(5.6,-2)]]:
        p.line(ink,.24,line)
    def sail(x,y,w,h,col):
        u=x-w*.5
        v=x+w*.5
        right=path((v,y),(v-1,y+h*.5,v+.3,y+h-.4,v+1.1,y+h))
        p.fill(col,[(u,y)]+right+path((v+1.1,y+h),(x+.5,y+h-.87,u+.1,y+h-.25,u-.65,y+h+.5),
                    (u+.22,y+h*.5,u+.43,y+h*.34,u,y)))
        p.line(ink,.46,[(u-.55,y),(v+.68,y)])
        p.line('#80263a',.35,right)
        p.line(gold,.18,right[:29])
    sail(-6.6,-12.7,3.15,3.6,'#21102a')
    sail(-6.6,-8,4.1,4.1,ink)
    sail(5.55,-11.9,2.8,3.2,ink)
    sail(5.55,-7.7,3.5,3.5,'#20102a')
    p.fill(ink,path((7.75,-11.5),(8.1,-8,8.2,-7,8.4,-5),(12.7,-5.6)))
    sail(-.8,-18.4,4.1,3.45,'#29112e')
    sail(-.8,-13.9,5.84,4.3,'#170f29')
    sail(-.8,-8.4,6.9,4.85,ink)
    p.fill(ink,path((-11,-5),(-7,-4.7),(-6,-3.15),(-3,-2.55,5,-2.3,10.6,-4.1),
               (9,-1,6,.7,4.6,1.2),(-7.4,1.45),(-9.8,-1.6)))
    p.line(ink,.61,[(7,-2.8),(14.2,-5.25)])
    p.line(gold,.31,path((-10.35,-3.87),(-7.3,-3.5),(-5.9,-2.31),(-2,-1.4,5,-1.42,9.55,-3.22)))
    for i in range(3):
        p.dot('#ffe28c',-9+i*1.11,-2.42,.34)
    for i in range(7):
        p.dot(gold,-4.5+i*1.81,-.84-.025*(i-3)**2,.22)
    p.dot(cream,-10.2,-5.25,.56)

def breaker(img,t):
    rise=ease(t,-4,13)
    fall=ease(t,14,24,'ease_in')
    sx=.8+.2*rise+.26*fall
    sy=.27+.73*rise-.42*fall
    dx=-8+.92*t+10*fall
    def coord(x,y):
        return dx+sx*x,29+(y-29)*sy+fall*max(0,x-25)*.88
    p=Pen(img,coord)
    back=path((-35,24),(-5,28,3,10,14,6),(24,1,38,3.5,36.4,14.2))
    lip=path((36.4,14.2),(34,9.8,31.5,10.4,29,10.9),(20,13,24,27,38,34))
    p.fill(sea,back+lip+[(37,50),(-35,50)])
    bands=[
      ('#0c204b',(-35,25),(-2,29,6,8,21,6),(9,9,1,34,-35,33)),
      ('#2074a7',(-32,23),(-2,26,1,11,19,5),(7,10,5,23,-10,27)),
      ('#1888ac',(-7,33),(11,24,7,5,30,6),(10,9,16,26,-7,33)),
      ('#11315f',(-4,36),(8,35,15,11,24,9),(12,15,17,28,-4,36)),
      ('#0a1a40',(3,39),(22,30,14,11,29,9),(16,17,27,32,35,37)),
      ('#15719a',(16,36),(25,24,13,16,27,10),(17,19,30,27,34,35)),
      ('#1ea9b6',(24,34),(25,29,17,16,28,11),(20,21,31,29,37,33)),
      ('#228eb3',(11,11),(15,1,34,1,36.4,14.2),(31,6,27,8,20,13),(25,5,18,7,11,11))]
    for color,*pts in bands:
        p.fill(color,path(*pts))
    rng=random.Random(56)
    for j in range(16):
        k=j/15
        run=bez((-28+53*k,33+5*k), (10+13*k,24+21*k),(3+9*k,5+9*k),(23+7*k,4+6*k),90)
        for i in range(4):
            start=int((i*23+t*2.2+rng.uniform(-9,9))%92)
            seg=run[start:start+rng.randrange(7,22)]
            if len(seg)>1:
                p.line(rng.choice([aqua,'#3489b3',blue,'#235086']),rng.choice([.21,.3,.53]),seg)
    p.line(ice,.58,lip[27:76])
    p.line('#6cdde1',1.4,back)
    p.line(cream,.73,back)
    # Individual clumps of foam follow the crest into the barrel.
    for j in range(68):
        f=(j/68+.018*t)%1
        x,y=back[int(f*(len(back)-1))]
        r=.44+rng.random()*.72
        p.dot(ice,x,y+.7,r*1.36)
        p.dot(cream,x,y-.41,r*.89)
    for j,(x,y,l) in enumerate([(9,8.3,2.1),(14,6.8,2.2),(18,4.9,3.1),(21,5,1.7),(24,4,3.4),(28,4.3,3.7),
                               (31,6,5.1),(33,7,4.4),(34.8,8.7,5.6),(32.1,9.5,2.6),(27.2,8.5,2.7)]):
        a=sin(t*.66+j*5)
        x+=a*.57
        l+=.6*a
        curl=path((x-2.8,y+1.2),(x-1.1,y-1.6,x+2.6,y-.72,x+2.7,y+l),
                    (x+1.9,y+l-1.9,x+.7,y+l-2.8,x-.9,y+l-1.45))
        p.fill(ice,curl)
        p.line(cream,.84,curl[:45])
        p.dot(cream,x+2.7,y+l,.47)
        p.dot(ice,x+1.1,y+l+.9,.27)
    for i in range(88):
        u=(t*.054+rng.random())%1
        x,y=back[rng.randrange(32,93)]
        xx,yy=calculate_arc_motion((x,y),(x+rng.uniform(2,13),y+rng.uniform(3,14)),rng.uniform(2,8),u)
        p.dot(rng.choice([cream,ice]),xx,yy,rng.uniform(.12,.45))
    for i in range(13):
        u=(t*.08+rng.random())%1
        p.dot(cream,36+6*u+sin(i*12),13+11*u*u+2*cos(i),.48*(1-u)+.15)

def swells(p,t):
    rng=random.Random(112)
    for j,(level,depth,edge) in enumerate([(27,'#135783','#67cbd6'),(29,'#123667','#49acc6'),(32,'#0a2048','#2976a6'),(35,ink,'#135688')]):
        def wave(x):
            return level+1.33*sin(x*.22-t*.42+j*2)+.59*cos(x*.49-t*.53+j)+.34*sin(.82*x-t*.6)
        rim=[(x/4,wave(x/4)) for x in range(289)]
        p.fill(depth,rim+[(73,38),(-1,38)])
        p.line(edge,.55,rim)
        for n in range(39):
            x=(rng.uniform(0,84)+t*(.53+j*.23))%84-7
            y=wave(x)
            width=rng.uniform(.7,4.9)
            offset=rng.choice([0,0,.9,1.8,3.2])
            c=ice if not offset else edge
            if abs(x-49)<rng.uniform(4,15) and j<3:
                c=rng.choice(['#ffb256','#f56543',cream])
            p.line(c,rng.choice([.28,.47,.64]),[(x-width*.5+i*width/10,wave(x-width*.5+i*width/10)+offset) for i in range(11)])
            if not offset and y<level-.8:
                p.dot(cream,x+.4,y-.54,.35)

def leviathan(p,t):
    # The wave hides the cut back to the start of the voyage.
    opening=ease(t,21.8,24.5,'ease_out')*(1-ease(t,25.1,27.65,'ease_in'))
    if opening<=0:
        return
    cx=35+1.1*(t-25)
    cy=19+.65*(t-25)
    def lid(q,top=True):
        bend=(1-q*q)
        return cy+1.75*q+(-7.8 if top else 6.7)*opening*bend
    def arc(top,offset,length=1):
        return [(cx+q*17,lid(q,top)+offset*(1-.32*q*q)) for q in (length*(i/40-1) for i in range(81))]
    for side in [True,False]:
        sign=-1 if side else 1
        for r,c,w in [(5.3,'#103464',1.2),(3.1,'#145687',.47),(1,'#071732',2.1)]:
            p.line(c,w,arc(side,r*sign,.88+r*.054))
        p.line('#29839b' if side else '#19518a',.49,arc(side,sign*1.9,.82))
    p.fill('#f04b21',arc(True,0)+arc(False,0)[::-1])
    for j,c in enumerate(['#ff9727','#ffcb45','#fff39f']):
        q0=.87-j*.17
        lines=[]
        for i in range(81):
            q=q0*(i/40-1)
            a=(1-(q/q0)**2)**.5
            mid=cy+1.75*q
            lines.append((cx+17*q,mid-6.65*a*opening*(1-.17*j),mid+5.85*a*opening*(1-.17*j)))
        p.fill(c,[(x,y) for x,y,z in lines]+[(x,z) for x,y,z in reversed(lines)])
    x=cx+3-5.5*ease(t,24,26)
    p.fill('#130f25',path((x,cy-8*opening),(x+5,cy-3*opening,x+3,cy+4*opening,x,cy+7*opening),
                 (x-3,cy+4*opening,x-5,cy-3*opening,x,cy-8*opening)))
    p.line('#080e25',1.16,arc(True,0))
    p.line('#080e25',.78,arc(False,0))
    p.line('#ffac30',.42,arc(False,-.62*opening,.75))
    p.dot('#ffffff',x-2,cy-2.6*opening,1.05*opening)
    p.dot(cream,x-4.2,cy-1.6*opening,.45*opening)
    for d in [-1,1]:
        for k in range(3):
            x=cx+d*(17+3*k)
            y=cy+1.5*d
            p.line('#1a6893',.55,[(x-2*d,y-2-k),(x+3*d,y-4-k),(x+6*d,y-4-k)])
            p.line('#103969',1.2,[(x-2*d,y+2+k),(x+4*d,y+6+k)])

def surge(p,t):
    if t<17 or t>30: return
    h=53-67*ease(t,17,24.2)+67*ease(t,25.5,30.7)
    rng=random.Random(184)
    def surface(x):
        return h+(.3-.42*ease(t,24,27))*(x-36)+2.2*sin(x*.19-t*.86)+1.1*sin(x*.57-t*1.46)
    for j,c in enumerate([ice,'#289cb4','#11568b','#0c2350']):
        def edge(x):
            return surface(x)+j*4.6+1.2*sin(.3*x+t*.93+j*2)
        rim=[(x/4,edge(x/4)) for x in range(289)]
        p.fill(c,rim+[(73,66),(-1,66)])
        for i in range(108):
            x=(i*.69+t*1.12)%74-1
            y=edge(x)
            r=rng.uniform(.3,1.8)
            p.dot(c,x,y,r)
            if j==0:
                p.dot(cream,x,y-.75,r*.85)
                p.dot(cream,x+1,y-rng.uniform(.8,6),r*.31)
            elif i%3==1:
                p.line([cream,ice,'#42bccc','#1566a5'][j],.44,[(x+k*.4,edge(x+k*.4)+1.8) for k in range(8)])
    leviathan(p,t)
    for i in range(92):
        x=rng.random()*72+sin(i+t)
        y=(rng.uniform(0,44)-t*1.75)%44-4
        c=rng.choice([blue,ice,aqua])
        r=rng.uniform(.12,.57)
        if y>surface(x)+9 and (abs(y-19)>6 or abs(x-35)>13): p.dot(c,x,y,r)

def render(t):
    img=SKY.copy()
    p=Pen(img)
    phase=t if t<25 else t-30
    distance(p,phase)
    breaker(img,phase)
    ship(img,phase)
    swells(p,phase)
    surge(p,t)
    return img
