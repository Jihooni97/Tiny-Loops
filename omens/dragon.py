from math import pi, tau, sin, cos, exp
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from .motion import calculate_arc_motion, create_gradient_background, interpolate

N=30
S=9
W,H=72,36
SIZE=W*S,H*S
Y,X=(np.indices(SIZE[::-1],dtype='f')+.5)/S
ink='#100f13'; ebony='#211f22'; coal='#393334'; gold='#e0a657';bone='#ffdf97'
def sat(v):return np.clip(v,0,1)
def sm(a,b,v):
    u=sat((v-a)/(b-a))
    return u*u*(3-2*u)
def mix(A,B,u):
    A=np.asarray(A,'f')
    return A+(np.asarray(B,'f')-A)*np.asarray(u,'f')[...,None]
def rgb(a):return Image.fromarray(np.uint8(np.clip(a,0,255)))
def noise(w,h,n):
    arr=np.random.default_rng(n).normal(0,1,(h,w)).astype('f')
    return np.asarray(Image.fromarray(arr).resize(SIZE,Image.Resampling.BICUBIC))
def poly(d,points,c=ink):
    d.polygon([(round(x*S),round(y*S)) for x,y in points],c)
def line(d,points,c=ink,w=.26):
    d.line([(round(x*S),round(y*S)) for x,y in points],c,max(1,round(w*S)),joint='curve')
def dot(d,x,y,r,c):
    d.ellipse([(round((x-r)*S),round((y-r)*S)),(round((x+r)*S),round((y+r)*S))],c)
def bez(pts,n=38):
    a,b,c,d=np.array(pts)
    u=np.linspace(0,1,n)[:,None]
    return a*(1-u)**3+3*b*u*(1-u)**2+3*c*(1-u)*u**2+d*u**3
def brush(d,path,width,c=ink,end=.02):
    path=np.array(path)
    v=np.gradient(path,axis=0)
    normal=np.stack([-v[:,1],v[:,0]],axis=1)/np.maximum(.0001,np.linalg.norm(v,axis=1)[:,None])
    u=np.linspace(0,1,len(v))
    r=width(u) if callable(width) else width*(1-u)**.83+end
    offset=normal*r[:,None]
    poly(d,np.vstack([path+offset,(path-offset)[::-1]]),c)

# Stable paper grain prevents flicker when the animated layers cross.
grain=noise(*SIZE,12)
wash=noise(15,12,22)+noise(31,26,78)*.62+noise(73,70,81)*.44+noise(141,112,15)*.24
mist=noise(5,31,27)+noise(12,72,13)*.51+noise(21,152,19)*.22
dry=noise(74,1,15)[0]*.29+noise(147,1,53)[0]*.24+noise(338,1,27)[0]*.13
paper=np.array(create_gradient_background(*SIZE,(239,218,180),(255,249,226)),dtype='f')
paper+=(grain*4.3+wash*2.7+mist*2.4)[...,None]
sun=np.hypot(X-49,Y-15.25)
disc=mix([237,57,28],[156,11,16],sat(Y/28))+(grain*4+wash*2+mist*2)[...,None]
paper=mix(paper,disc,sm(13.48,13.22,sun+.05*grain))
paper=mix(paper,[204,142,70],.68*sm(.15,0,abs(sun-14.03)))
def hill(sky,xs,heights,seed,color,opacity,fade):
    depth=Y-np.interp(X,xs,heights)-np.roll(dry,seed*27)-wash*.22
    texture=np.roll(wash,seed*39,axis=1)
    alpha=sat((opacity+texture*.077-depth*fade+grain*.038)*sm(-.1,.1,depth))
    return mix(sky,color,alpha)
paper=hill(paper,[0,6,9,12,18,26,32,37,46,52,59,65,70,72],
    [12,18,12,17,22,17,25,20,28,26,22,18,11,13],3,[78,70,63],.48,.038)
paper=hill(paper,[0,4,11,15,18,23,28,33,39,48,55,61,67,72],
    [16,21,16,19,16,23,26,21,25,28,24,21,16,19],7,[74,67,65],.64,.06)
def wind(a):
    return np.roll(mist,round(46*sin(a)),axis=1)
def foreground(im,a):
    air=wind(a)
    flat=mix(im,[249,237,209],.94*sm(22.8,32,Y+air*.66+.35*wash-2.2*sm(24,39,X)))
    flat=hill(flat,[0,4,8,15,18,22,28,31,36,39,45,50,54,61,68,72],
              [19,25,23,28,26,30,26,21,25,24,31,27,25,29,21,22],1,[63,61,60],.80,.071)
    flat=mix(flat,[243,232,208],.47*sm(26,34,Y+air))
    flat=hill(flat,[0,5,7,11,15,21,26,31,37,43,51,55,60,64,69,72],
              [24,28,27,30,26,30,33,30,26,32,28,33,30,26,24,23],2,[15,17,22],1.13,.037)
    flat=hill(flat,[0,6,10,17,22,30,37,45,52,61,69,72],
              [27,30,32,30,34,36,32,36,32,33,28,26],9,[12,13,17],1.22,0)
    out=rgb(flat);d=ImageDraw.Draw(out)
    g=random.Random(201)
    for x,y,h in [(0,27,7),(3,29,5),(6,31,4),(12,32,3),(14,31,4),(16,31,3),
                  (35,31,3),(37,30,5),(40,32,3),(61,33,5),(64,30,6),(69,27,6),(71,27,8)]:
        line(d,[(x,y),(x-.32,y-h)],ink,.27)
        for i in range(6):
            yy=y-h+h*(.13+i*.134);r=(.3+.23*i)
            for s in [-1,1]:
                poly(d,[(x,yy-.77),(x+s*r,yy+.45),(x+s*.53*r,yy+.34),(x+s*.9*r,yy+.72),(x,yy+.5)],ink)
    for i in range(32):
        x=(g.uniform(0,82)-a/tau*82)%82-5
        y=g.uniform(2,34)+1.8*sin(a+x*.15)+.3*sin(3*a+i)
        if x>27 and y<24:continue
        r=g.uniform(.23,.88)
        poly(d,[(x-r,y+.42*r),(x,y-.33*r),(x+r,y-.46*r),(x+.21*r,y+.31*r)],'#b71512')
    return out

def key(t,points,eased):
    t=t%N
    for (t0,v0,_),(t1,v1,e) in zip(points,points[1:]):
        if t<=t1:
            u=(t-t0)/(t1-t0)
            return interpolate(v0,v1,u,e) if eased else v0+(v1-v0)*u
def pose(t,eased):
    # Anticipation, rising arc, jaw extension and a slower recovery.
    tuck=key(t,[(0,0,''),(5,1,'ease_in_out'),(11,0,'ease_in_out'),(30,0,'linear')],eased)
    rise=key(t,[(0,0,''),(5,0,'linear'),(13,1,'ease_in_out'),(17,1,'linear'),(29,0,'ease_in_out'),(30,0,'linear')],eased)
    roar=key(t,[(0,0,''),(8,0,'linear'),(14,1,'back_out'),(17,1,'linear'),(25,0,'ease_in_out'),(30,0,'linear')],eased)
    x,y=calculate_arc_motion((42.4,14.6),(45.9,11.75),.92,rise)
    a=t*tau/N
    return x-2.42*tuck-.64*sin(a),y+2.1*tuck+.43*sin(a),.085+.14*tuck-.30*rise-.055*roar,roar

def serpent(im,t,eased):
    d=ImageDraw.Draw(im)
    a=t*tau/N
    hx,hy,angle,roar=pose(t,eased)
    # The two bends have separate phases. Continuous tangents keep the belly attached.
    mid=np.array([22.3+1.99*sin(a+.2),22.1+2.12*cos(a-.6)])
    crest=np.array([9.45+1.72*cos(a-.42),10+2.7*sin(a-.74)])
    neck=np.array([hx-6.1,hy+1.68])
    path=np.concatenate([
        bez([(-6,23+4.6*sin(a)),(1,24+2*sin(a)),crest+[-8.8,0],crest],85)[:-1],
        bez([crest,crest+[7.3,0],mid+[-7.3,0],mid],100)[:-1],
        bez([mid,mid+[8.5,0],neck+[-7.1,3.9],neck],100)[:-1],
        bez([neck,neck+[3,-1.65],(hx-2,hy),(hx,hy)],52)])
    dl=np.r_[0,np.linalg.norm(np.diff(path,axis=0),axis=1)].cumsum()
    u=np.linspace(0,dl[-1],301)
    spine=np.stack([np.interp(u,dl,b) for b in path.T],axis=1)
    dv=np.gradient(spine,axis=0)
    norm=np.stack([dv[:,1],-dv[:,0]],axis=1)/np.linalg.norm(dv,axis=1)[:,None]
    def pos(b,h=0):
        i=round(min(1,max(0,b))*300)
        return spine[i]+norm[i]*h*(1.57+1.95*b+.28*sin(pi*b))
    def band(l,r,clr):
        s=np.linspace(0,1,243)
        poly(d,[pos(b,l) for b in s]+[pos(b,r) for b in s[::-1]],clr)
    def limb(b,sg):
        x,y=pos(b,-.4)
        q=.8*sin(2*a+6*b)
        p=np.array([(x,y),(x+sg*1.5,y+3),(x+sg*5.1,y+3.8+q),(x+sg*6,y+5.6+q)])
        brush(d,p,lambda u:1.18-.57*u)
        for j in (-1,0,1):
            bx,by=p[-1]
            brush(d,bez([(bx,by),(bx+sg*j*1.6,by+.7),(bx+sg*(j*1.7+.3),by+1.52),(bx+sg*(j*1.6-.55),by+2.57)]),.4)
    limb(.335,-1);limb(.716,1)
    for i,b in enumerate(np.linspace(.035,.91,36)):
        size=1.48+.29*sin(i*2)+.28*b
        poly(d,[pos(b-.032,.75),pos(b-.057,size),pos(b-.014,1.16),pos(b+.012,.8)])
    band(-1,1,ink)
    band(-.9,-.54,'#cd9852')
    band(-.80,-.59,'#f6d995')
    band(.48,.61,'#423830')
    for b in np.linspace(.06,.88,42):
        line(d,[pos(b,-.54),pos(b-.006,-.71),pos(b-.002,-.93)],'#3e281d',.19)
        for si in range(2):
            k=b+.008*si
            line(d,[pos(k,.34-si*.37),pos(k-.01,.17-si*.37),pos(k+.001,.03-si*.37)],'#57504a',.18)
    def pt(x,y):
        return (hx+x*cos(angle)-y*sin(angle),hy+x*sin(angle)+y*cos(angle))
    def face(coords,c=ink):poly(d,[pt(*p) for p in coords],c)
    def pen(coords,c=ink,w=.3):line(d,[pt(*p) for p in coords],c,w)
    def curl(control,w,c=ink):brush(d,bez([pt(*p) for p in control]),w,c)
    # Shifting mane and antlers. Leave open paper between branches.
    for j in range(13):
        y=-4.3+j*.82
        spread=1.4*y+1.22*sin(a+j*2.1)
        curl([(-.6,y*.71),(-5,y*1.82),(-9,y*.9+1.34*cos(2*a+j)),(-12-2*sin(j*2.7)-roar,spread)],
             1.32+.32*cos(j*4))
        if j%2==0:
            curl([(-1,y*.73),(-5,y*1.75),(-9,y*.91+1.37*cos(2*a+j)),(-10,spread)],.21,'#574537')
    for k in (0,1):
        x,y=pt(.38-3*k,-3.25)
        L=1-.11*k
        h=min(y-1.2,7.8-1.42*k)
        # Secondary branches fan away from the crest, keeping the antler tips distinct.
        def ant(x0,y0):return x+x0*L,y-y0*h
        def tine(ctrl,w,c=ink):
            brush(d,bez([ant(*p) for p in ctrl]),w,c)
        tine([(0,0),(-2,.64),(-9,.44),(-13.3,1)],1.09)
        tine([(-4,.42),(-5.4,.56),(-5,.83),(-6.5,1.07)],.75)
        tine([(-7,.62),(-8.4,.62),(-8.6,.94),(-9.3,.99)],.53)
        tine([(-9,.73),(-10,.68),(-12,.46),(-14.85,.62)],.49)
        tine([(-.72,.2),(-3,.58),(-8,.58),(-10,.74)],.18,gold)
    # Snout and cheek, lit ridges, a two-part jaw with interlocking fangs.
    face([(-5,-2.4),(-7,-5.5),(-2,-4.1),(1,-5.2),(4,-4.55),(5,-5.2),(6.3,-2.7),
          (8.6,-2),(10.2,-3),(12.3,-2.66),(13.25,-1.2),(12.5,.6),(10.7,.97),
          (9.5,.5),(6.3,.88),(3.75,1.6),(.5,4.7),(-3.2,5.4),(-6.2,7),(-4,2.9)])
    face([(1.9,.05),(-.44,2.6),(-5,4.9),(-2.3,1.4),(-5,1.8),(-3,.03)],coal)
    face([(-4,-2.6),(-1,-3.3),(2.3,-2.4),(4.8,-3.63),(4.3,-1.56),(2.4,-.38),(.42,-.81)],'#b5380b')
    face([(-1.4,-2.23),(2,-1.9),(4.77,-3.11),(3.3,-1.1),(1.55,-.6)],'#ffaf0e')
    pen([(1.02,-1.68),(2.48,-1.49),(4.12,-2.35)],'#fffdb9',.95)
    pen([(-3.4,-4.5),(1,-3.37),(3.1,-3.53),(4.8,-4.66)],'#dbc28b',.3)
    pen([(6,-2.6),(8.65,-1.63),(10.4,-2.65),(12.06,-2.53)],gold,.39)
    pen([(10.72,-1.19),(12.1,-1.77)],'#fbae40',.51)
    pen([(-3,2),(0,1.5),(1.7,.5)],gold,.28)
    for x,w,length in [(5.5,.85,1.37),(7.6,.7,1.25),(9.8,.76,1.25),(11.6,1.05,2.5)]:
        face([(x-w,.45),(x+.24,.4),(x+.03,length),(x-.95,length+.75)])
    opening=.052+roar*.414
    def mandible(x,y):
        return 2.8+(x-2.8)*cos(opening)-(y-2.1)*sin(opening),2.1+(x-2.8)*sin(opening)+(y-2.1)*cos(opening)
    def jaw(seq,c=ink):face([mandible(x,y) for x,y in seq],c)
    jaw([(-1.3,3.7),(3.2,2.25),(7.4,2.46),(10.8,2.47),(12.1,1.81),(11.52,3.76),
         (8.97,4.47),(5.56,4.37),(3.18,5.6),(-.68,7.67),(.5,5.36),(-4,6.2)])
    jaw([(8.3,2.8),(8.9,1.22),(9.23,2.9)])
    pen([mandible(4,3.58),mandible(9,4),mandible(11,3.39)],'#a16a35',.3)
    for j in range(5):
        curl([mandible(9-j*.74,3.66),mandible(6-j,7.33),(-2,7+sin(a+j)*2),
             (-6-j,9+1.34*sin(a+j))],.63)
    for j in [0,1,2]:
        curl([(-1,1.25+j*.75),(-3,4.6+j*.65),(-7.7,3+j),(-11.4,5.6+j+.6*sin(a+j))],.24, '#79533e' if j==0 else '#403034')
    # Whisker curves remain in world space near the tips.
    for side in (1,-1):
        b=pt(11.9,-.22)
        path=bez([b,(b[0]+3.6,b[1]+side*5.8),(61,13+side*11.8+2.1*sin(a)),(70,13+side*4.3+.94*sin(2*a+side))])
        brush(d,path,.413)
    return hx,hy,roar

def render(t,eased=True):
    a=t*tau/N
    im=rgb(paper)
    x,y,roar=serpent(im,t,eased)
    im=foreground(np.asarray(im,'f'),a)
    d=ImageDraw.Draw(im)
    # A gold pearl traces a shallow arc between the two whiskers.
    bx=64.78+1.16*sin(a+.72)+.86*roar;by=13.6+1.64*cos(a+.1)
    r=1.86+.33*roar
    dot(d,bx,by,r+.4,'#82230d');dot(d,bx,by,r,'#ef6011')
    dot(d,bx,by,r*.75,'#ffbd21');dot(d,bx-.23,by-.33,r*.41,'#fffad1')
    for j in range(3):
        s=a*2+tau*j/3
        brush(d,[(bx+cos(s-u)*(r+.72+u*.72),by+sin(s-u)*(r+.72+u*.72)) for u in np.linspace(0,1.72,24)],.24,'#c6420a')
    for j in range(9):
        spark=(t/10+j*.171)%1
        radius=3.35+spark*2.28
        phi=a*2.0+j*2.91
        dot(d,bx+radius*cos(phi),by+radius*sin(phi),.09+.14*sin(pi*spark),'#bc3306')
    return im
def native(im):
    return im.resize((72,36),Image.Resampling.LANCZOS).filter(ImageFilter.UnsharpMask(.75,56,3)).convert('RGBA')
