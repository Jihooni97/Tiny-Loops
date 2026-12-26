from math import pi, tau, sin, cos, exp
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from .motion import calculate_arc_motion, create_gradient_background, interpolate

S=6
N=30
W,H=72,36
SIZE=W*S,H*S
Y,X=(np.indices(SIZE[::-1],dtype='f')+.5)/S

def sat(x): return np.clip(x,0,1)
def sm(a,b,v):
    k=sat((v-a)/(b-a))
    return k*k*(3-2*k)
def mix(a,b,t):
    a=np.asarray(a,'f')
    return a+(np.asarray(b,'f')-a)*np.asarray(t,'f')[...,None]
def tint(v,c): return v[...,None]*np.asarray(c,'f')
def img(v): return Image.fromarray(np.uint8(np.clip(v,0,255)))
def noise(w,h,seed):
    # Wrap before resampling, so the horizontal motion is seamless.
    a=np.random.default_rng(seed).normal(0,1,(h,w)).astype('f')
    return np.asarray(Image.fromarray(np.tile(a,(1,3))).resize((SIZE[0]*3,SIZE[1]),Image.Resampling.BICUBIC))[:,SIZE[0]:2*SIZE[0]]
def drift(a,p): return np.roll(a,round(p*SIZE[0]),axis=1)
def pts(seq): return [(round(x*S),round(y*S)) for x,y in seq]
def poly(d,seq,c): d.polygon(pts(seq),c)
def line(d,seq,c,w=.3): d.line(pts(seq),c,max(1,round(w*S)),joint='curve')
def oval(d,x,y,rx,ry,c): d.ellipse(pts([(x-rx,y-ry),(x+rx,y+ry)]),c)
def rect(d,x,y,w,h,c): d.rectangle(pts([(x,y),(x+w,y+h)]),c)
def rng(n): return random.Random(n)
def glow(im,r,power,threshold=160):
    src=np.asarray(im,'f')
    hot=img(np.maximum(src-threshold,0))
    return img(src+np.asarray(hot.filter(ImageFilter.GaussianBlur(r*S)),'f')*power)
def wave(ph): return .5+.5*cos(tau*ph)
def ribbon(d,path,width,c):
    l=[];r=[]
    for i,(x,y) in enumerate(path):
        a=path[max(0,i-1)];b=path[min(i+1,len(path)-1)]
        dx,dy=b[0]-a[0],b[1]-a[1]
        k=width(i/(len(path)-1))/max(.01,(dx**2+dy**2)**.5)
        l.append((x-dy*k,y+dx*k));r.append((x+dy*k,y-dx*k))
    poly(d,l+r[::-1],c)
def curve(xy,n=48):
    p=np.array(xy)
    return [tuple(np.array([(1-u)**3,3*(1-u)**2*u,3*(1-u)*u**2,u**3])@p) for u in np.linspace(0,1,n)]
def bolt(d,coords,width,color,seed):
    g=rng(seed)
    for i in range(4):
        add=[coords[0]]
        for a,b in zip(coords,coords[1:]):
            add.extend([((a[0]+b[0])/2+g.uniform(-1,1)*1.6/(2**i),(a[1]+b[1])/2+g.uniform(-1,1)*.85/(2**i)),b])
        coords=add
    line(d,coords,color,width)

grain=noise(*SIZE,32)
fog=noise(6,7,16)+.55*noise(12,15,15)+.27*noise(26,27,17)+.14*noise(54,52,12)+.09*noise(98,100,18)
mist=noise(6,18,44)+.38*noise(17,43,19)+.2*noise(29,85,11)
ridge=noise(90,1,26)[0]*.24+noise(29,1,17)[0]*.59+noise(9,1,27)[0]*1.2

def track(t,eased,*keys):
    """Keys have an end frame, value and optional incoming curve."""
    for k1,k2 in zip(keys,keys[1:]):
        if t<=k2[0]:
            u=max(0,(t-k1[0])/(k2[0]-k1[0]))
            return interpolate(k1[1],k2[1],u,(k2[2] if len(k2)>2 else 'ease_in_out') if eased else 'linear')
    return keys[-1][1]

def sky(top,bottom):
    return np.asarray(create_gradient_background(*SIZE,top,bottom),'f')

def native(f):
    return f.resize((72,36),Image.Resampling.LANCZOS).filter(ImageFilter.UnsharpMask(.76,54,3)).convert('RGBA')

# Divine Eye II / Oracle
def oracle(t,eased):
    p=t/N; a=tau*p
    aperture=track(t,eased,(0,0),(2,.04),(7,1.065),(10,1,'ease_out'),(20,1),(23,.84),(29,0),(30,0))
    gaze=track(t,eased,(0,-4.3),(9,-4.3),(12,3.85,'ease_out'),(15,3.85),(18,0,'ease_out'),(26,0),(30,-4.3))
    focus=track(t,eased,(0,0),(7,.1),(10,.55),(15,.12),(18,1,'ease_out'),(21,.86),(26,0))
    flash=exp(-((t-7)/.91)**2)+exp(-((t-18)/1.12)**2)
    x=X-36;y=Y-15.45
    clouds=drift(fog,.047*sin(a))+.3*drift(mist,.046*cos(a))
    z=y-.0034*x*x
    h=11.65*aperture*sat(1-(abs(x)/27.5)**1.65)**.88
    slit=h-abs(z)+(.14+.62*sm(9,27,abs(x)))*clouds
    fade=sm(31,17,abs(x))
    aurora=fade*np.exp(-abs(slit)*.45)
    field=sky((2,5,24),(83,91,139))
    field+=tint((clouds-.4)*(1+.53*flash),[10,14,24])
    field+=tint(np.exp(-abs(slit)*.117)*(.42+aperture)*fade,[64,23,3])
    field+=tint(aurora*(1+.25*clouds)*(.22+aperture),[182,89,19])
    field+=tint(np.exp(-abs(slit+.21)*2.75)*fade*(.1+aperture),[250,205,105])
    # The iris follows the gaze. Narrow pupil, molten fibres, two bands of rotating marks.
    u=x-gaze;v=y-.65*cos(a);r=np.hypot(u,v);theta=np.arctan2(v,u)
    edge=r-9.56
    rays=.27*np.sin(32*theta+1.2*r+a)+.28*np.cos(56*theta-1.7*r-a)+.23*np.cos(92*theta+r*1.38)+.16*np.cos(156*theta+a)
    px=3.46-2.19*focus
    pupil=np.abs(u)/px+(v/7.86)**2
    value=.5+.29*np.cos(.82*r+.38*sin(a))+.32*rays+.20*focus
    value+=.68*np.exp(-abs(edge+.6)*2.6)+.52*np.exp(-abs(pupil-1.24)*2.1)
    iris=mix([125,12,5],[255,135,8],sm(.07,.69,value))
    iris=mix(iris,[255,251,144],sm(.59,1.05,value))
    iris=mix([9,3,16],iris,sm(.97,1.06,pupil))
    inside=mix([13,4,15],iris,sm(.02,-.28,edge))
    inside+=tint(sm(.3,2,edge)*(.35+.65*abs(np.sin(12*theta+a)))*np.exp(-abs(edge)/4),[105,28,5])
    inside+=tint(np.exp(-abs(edge-.13)*4.6)+np.exp(-abs(edge-1.51)*7),[255,189,67])
    inside+=tint(sm(.76,.985,np.cos(theta*36+a))*sm(.68,.27,abs(edge-.9)),[225,179,80])
    inside+=tint(np.exp(-((u+2.12)**2+(v+3.71)**2)/1.33),[242,235,205])
    inside+=tint(np.exp(-((u+.91)**2+(v+2.2)**2)/.18),[255,235,160])
    field=mix(field,inside,sm(-.17,.12,slit)*sm(0,.15,aperture)*sm(29,25,abs(x)))
    field+=tint(np.exp(-abs(z)*3-abs(x)/25)*(1-sm(.02,.3,aperture)),[255,170,50])
    field+=tint(np.exp(-abs(y-.25)*3.5)*sm(5,17,abs(x))*flash,[203,154,77])
    field+=tint(np.exp(-np.hypot(x*.56,Y-30)*.29),[239,119,12])
    field+=tint(np.exp(-abs(x)*2.1)*sm(24,27,Y)*focus,[245,225,144])
    field+=tint(np.exp(-abs(abs(x)-26)/6)*flash,[55,65,151])
    for i,c in enumerate([[46,37,75],[18,18,42],[4,6,20]]):
        cut=32+i*1.8-abs(x)*(.36+.005*i)+np.roll(ridge,76*i)*(1.2+i*.16)
        field=mix(field,c,sm(-.2,.2,Y-cut))
    out=img(field+grain[...,None]*2);d=ImageDraw.Draw(out)
    if t in (6,7,8,17,18,19):
        for j in ([-1,1] if t==18 else [-1 if t<10 else 1]):
            cx=lambda m:36+j*m
            tint0='#fcf9ff' if t in (7,18) else '#adacfd'
            bolt(d,[(cx(18),0),(cx(23),8),(cx(21),10.5),(cx(28),17),(cx(26),23)],.45,tint0,j+17)
            bolt(d,[(cx(23),12),(cx(30),10),(cx(35),14)],.28,tint0,j+19)
    g=rng(721)
    for i in range(43):
        xx=g.uniform(0,72);yy=(g.uniform(0,36)-p*36)%36
        if abs(xx-36)>16 or yy>26:
            oval(d,xx,yy,.1,.22,'#ffd481')
    # Spires and a path of light crossing the lake.
    for j in (-1,1):
        for i in range(3):
            xx=36+j*(1.7+1.57*i);yy=27.3+1.08*i
            poly(d,[(xx-.95,34),(xx-.58,yy+2),(xx,yy-1.35),(xx+.43,yy+2),(xx+.93,34)],'#070916')
            line(d,[(xx,yy+1.8),(xx,yy+3.1)],'#ffb73e',.25)
    poly(d,[(13,36),(26,32.6),(34,30.4),(38,30.4),(46,33),(59,36)],'#070817')
    for j in range(6):
        w=.68+.32*j
        y0=30.62+j*.9
        line(d,[(36-w,y0),(36+w,y0)],'#f6af56',.24)
    return glow(out,1.13,.52,149)

# Last Impact II / The shock front
def towers(im,near,heat):
    d=ImageDraw.Draw(im)
    g=rng(72+near)
    x=-1
    while x<72:
        w=g.uniform(1,3.9)
        h=g.uniform(2.8,10.4) if not near else g.uniform(2,6.9)
        if 21<x<43:h*=.54
        top=27-h
        col='#0b0b21' if near else '#39203f'
        rect(d,x,top,w,h,col)
        if g.random()<.7:rect(d,x+.35,top-.64,w*.55,.7,col)
        if near:
            for yy in np.arange(top+.55,27,1.16):
                for xx in np.arange(x+.38,x+w-.18,.82):
                    if g.random()<.48:rect(d,xx,yy,.42,.45,g.choice(['#fc9e72','#97eaff','#4b6892']))
        x+=w+g.uniform(-.2,.58)
    if not near:return
    for x,h,w in [(3,10,3.6),(11,15,4.3),(17,8,2.9),(47,10,3.6),(55,13.4,4.1),(65,8.2,4.4)]:
        s=1 if x<30 else -1
        y=27-h
        poly(d,[(x-w/2,27),(x-w/2,y+1.44),(x+.28,y-.7),(x+w/2,y+.17),(x+w/2,27)],'#06091d')
        line(d,[(x,y+1),(x,y-3.51)],'#0d0a20',.39)
        oval(d,x,y-3.4,.22,.25,'#ff4945')
        for k in np.arange(-w*.31,w*.32,.78):
            for m in np.arange(y+2,26,1.15):
                if g.random()<.51:line(d,[(x+k,m),(x+k,m+.36)],g.choice(['#fed9b6','#4b8adb','#ef7464']),.34)
        side=x+s*w/2
        line(d,[(side,y+1.5),(side,26.94)],'#ffba69' if heat>.37 else '#c44c51',.23+.45*heat)
        line(d,[(x-w*.34,y+1.68),(x+w*.34,y+1.68)],'#68e1fa',.29)
    rect(d,0,26.7,73,1,'#040717')
    for j in range(60):
        x=g.random()*72
        line(d,[(x,26.85),(x+g.random()+.21,26.85)],g.choice(['#60d5e9','#ec8256','#ffb494']),.34)

def shock(t,eased):
    p=t/30;phase=p*tau
    f=track(t,eased,(0,0),(17,1,'ease_in'))
    # Keep the same endpoints. Forward travel has a base velocity plus gravitational acceleration.
    f=.47*min(1,t/17)+.53*f
    cx,cy=calculate_arc_motion((63,-4.2),(30,24.5),1.8,f)
    r=1.4+5.5*f
    dx=X-cx;dy=Y-cy;u=.75*dx-.66*dy;v=.66*dx+.75*dy
    turb=drift(fog,-p*2)
    haze=drift(mist,.035*sin(phase))
    heat=track(t,eased,(0,0),(9,.1),(17,1,'ease_in'),(21,.92),(30,0))
    scene=mix([6,6,32],[76,25,77],sm(-1,18,Y+haze))
    scene=mix(scene,[250,78,37],sm(9,28,Y+.88*haze+fog))
    scene+=tint(haze*sm(0,19,Y),[11,7,16])
    scene+=tint(np.exp(-abs(X-30)/13)*heat,[88,34,3])
    g=rng(325)
    for i in range(103):
        x0=g.randrange(430);y0=g.randrange(92)
        scene[y0:y0+2,x0:x0+2]+=g.uniform(10,100)
    if t<19:
        fade=sm(19,16,t)
        l=np.maximum(u,0)
        width=(r+.14*l)*sm(43,4,l)
        delta=abs(v+.37*turb)-width
        flame=sm(2.3,-1.66,delta-.76*turb)*sm(-3,2,u)
        scene+=tint(np.exp(-abs(v)/7)*sm(-4,0,u)*fade,[188,48,10])
        scene=mix(scene,[255,69,4],flame*fade)
        scene+=tint(sat(.93-delta*.25+.37*turb-.067*l)*flame*fade,[125,155,79])
        scene+=tint(np.exp(-abs(abs(v)-r*.9-.55*turb)*1.57)*sm(-1,3,u)*sm(36,2,l)*fade,[239,189,162])
        # A tumbling, faceted core. Fractures remain attached to its surface.
        angle=np.arctan2(dy,dx)-f*3.8
        rr=np.hypot(.87*u,v)/r
        rough=rr+.043*np.sin(7*angle)+.069*np.cos(5*angle)+.029*np.sin(11*angle)
        fx=rr*np.cos(angle);fy=rr*np.sin(angle)
        cells=np.sort(np.stack([(fx-xx)**2+(fy-yy)**2 for xx,yy in [(-.56,.5),(-.47,-.45),(.26,.03),(.43,-.81),(.85,.54),(-.16,1.0),(-1,0)]]),axis=0)
        cracks=np.exp(-abs(cells[0]-cells[1])*31)*(.46+.34*np.sin(11*fx+phase)+.16*grain)
        rock=tint(sat(.15+.28*fx+.39*fy+.19*fog+.16*grain),[95,39,24])+[22,9,22]
        rock+=tint(np.maximum(0,cracks),[360,79,11])
        scene=mix(scene,rock,sm(1.01,.91,rough)*fade)
        scene+=tint(np.exp(-abs(rough-.96)*5.9)*fade,[269,78,1])
        scene+=tint(np.exp(-abs(rough-1.05)*7.4)*sm(r*.5,-r*.49,u)*fade,[343,230,98])
        scene+=tint(np.exp(-abs(Y-cy-r*.64)*2-abs(X-cx)/12)*fade,[131,46,17])
    im=img(scene);d=ImageDraw.Draw(im)
    for i in range(8):
        q=(p+i*.173)%1
        x=14+i*10-q*32;y=q*28-5
        line(d,[(x,y),(x+5,y-4.1)],'#ec6d50',.24)
        line(d,[(x,y),(x+1.36,y-1.1)],'#fff2b0',.38)
    for i in range(50):
        k=g.uniform(-1,34);v=g.choice([-1,1])*(r+g.uniform(0,5))
        x=cx+.75*k+.66*v;y=cy-.66*k+.75*v
        length=g.uniform(.45,3.2)
        if 3<=t<18 and y>0 and k<15+f*22:
            line(d,[(x,y),(x+length,y-length*.86)],g.choice(['#ff9236','#fff68e','#ff663c']),.22)
            if i%6==1:oval(d,x,y,.41,.39,'#571823')
    towers(im,0,heat)
    scene=np.array(im,'f')
    if t>=16:
        u=X-30;v=Y-25
        age=t-16
        radius=track(t,eased,(16,0),(25,46,'ease_out'))
        wave2=np.hypot(u,1.15*v)
        intensity=track(t,eased,(16,0),(18,1,'ease_out'),(22,.9),(29,0))
        size=track(t,eased,(16,.2),(23,21,'ease_out'),(30,28))
        cloud=drift(fog,-age*.014)+.31*drift(mist,.008*age)
        core=np.hypot(u,v*.95)+cloud*(.6+.16*age)
        temp=sat(1.36-core/size+.16*cloud+.12*turb)
        hot=mix([105,26,34],[255,72,8],sm(.18,.59,temp))
        hot=mix(hot,[255,255,187],sm(.39,.97,temp))
        scene=mix(scene,hot,sm(size+4,size-3,core)*intensity)
        scene+=tint(intensity*np.exp(-wave2/18),[240,83,14])
        scene+=tint(np.exp(-abs(wave2-radius)*1.32)*intensity,[379,258,150])
        scene+=tint(np.exp(-abs(wave2-radius*.91)*2.74)*intensity,[100,66,41])
        scene+=tint(np.exp(-abs(v+3)*1.07-abs(u)/32)*intensity,[470,304,146])
        scene+=tint(np.exp(-wave2/17-abs(age-2)*.85),[437,326,194])
    im=img(scene);d=ImageDraw.Draw(im)
    if 17<=t<=26:
        for i in range(47):
            v=g.uniform(-5.2,5.2);u=g.uniform(-6.7,-1.2);dt=t-17
            x=30+v*dt;y=25+u*dt+.37*dt**2
            if y>=26:continue
            line(d,[(x,y),(x-.65*v,y-.65*(u+.74*dt))],'#ff7a16',.27)
            oval(d,x,y,.33,.32,'#fffbc3')
    towers(im,1,heat)
    raw=np.array(im,'f')
    rip=np.roll(noise(29,115,18),round(12*sin(phase)),axis=1)
    idx=np.clip((27.4-(Y-27.4)*1.79+rip*1.3)*S,0,27.4*S).astype(int)
    ix=np.clip((X+.63*haze+.44*rip)*S,0,SIZE[0]-1).astype(int)
    refl=raw[idx,ix]*[.63,.58,.62]+[4,2,17]
    refl+=tint(np.exp(-abs(X-cx)/6)*sat(rip+.28)*heat,[230,102,12])
    raw[Y>=27.4]=refl[Y>=27.4]
    return glow(img(raw+grain[...,None]*1.45),1.38,.68,144)

# Abyssal Dread II / Angler
def angler(t,eased):
    p=t/30;a=p*tau
    offset=85-4.1*t+track(t,eased,(0,0),(8,-24,'ease_out'),(17,-24),(30,-82,'ease_in'))
    gape=track(t,eased,(0,.08),(7,.08),(13,1,'back_out'),(16,.92),(22,0))
    look=track(t,eased,(0,0),(9,0),(13,1,'ease_out'),(18,.5),(22,0))
    ray=X+.55*Y-39+sin(a)*3
    beams=.78+.16*np.sin(ray*.36)+.085*np.sin(ray*1.04+a)+.068*np.cos(1.63*ray)+.045*drift(fog,.04*sin(a))
    water=sky((5,61,94),(0,4,22))
    water+=tint(beams*np.exp(-.073*Y-(ray/33)**2),[35,175,174])
    water+=tint(sm(2.35,0,Y)*sat(.54+.41*drift(mist,.15*cos(a))),[87,131,127])
    back=img(water);d=ImageDraw.Draw(back)
    g=rng(63)
    for j in range(30):
        xx=(g.random()*83-83*p)%83-4;yy=g.uniform(7,30)+sin(a+xx*.37)
        poly(d,[(xx,yy),(xx+2.1,yy-.53),(xx+1.82,yy+.15),(xx+1.18,yy+.27)],'#104d69')
    black='#000610'
    def v(x,y):
        return (offset+x,14.5+y+(.95+.00072*x*x)*sin(2*a-x*.072))
    def body(pts,c=black):poly(d,[v(*xy) for xy in pts],c)
    def edge(pts,c,w=.35):line(d,[v(*xy) for xy in pts],c,w)
    def fin(ctrl,w,c=black):
        ribbon(d,curve([v(*xy) for xy in ctrl]),lambda u:w*(1-u)**.76,c)
    # Long flexible streamers, forked tail and rayed fins.
    body([(50,-4),(68,-2),(78,-7),(91,-13),(83,-2),(87,5),(97,11),(82,8),(71,3),(52,6)])
    edge([(69,-2),(78,-7),(91,-13)],'#19919b',.55)
    for j in range(7):
        fin([(40,4+j*.63),(57,16-j*.91),(63,-2+j*.47),(92+1.86*j,11+4*cos(a+j*.54))],1.37,'#092b42' if j%2 else black)
    for i in range(12):
        x=20+i*3.54;y=-10.8+.155*(x-21)
        h=3.1+2.77*sin(pi*i/12)
        body([(x,y+3),(x+6,y-h),(x+5,y-h*.23),(x+8,y+.66),(x+5,y+3)])
        edge([(x,y+.64),(x+6,y-h)],'#0f6376')
    top=[(0,.5),(1,-2.1),(5,-4.7),(12,-9.3),(19,-11.24),(26,-11.5),(38,-9.9),(48,-7.6),(61,-4),(72,-2)]
    body(top+[(72,2),(59,6),(39,10.6),(27,10),(15,6),(7,2.15)])
    body(top+[(69,-1),(48,-4.3),(31,-6),(19,-8),(8,-4.8)],'#052339')
    edge(top,'#2396a7',.6)
    fin([(28,5),(31,12),(43,18),(54,18)],3.72)
    for j in range(4):
        fin([(29,4+j*.38),(34,10+j),(44,16),(51,17)],.35,'#0b455c')
    for i in range(5):
        fin([(26+i*2.3,-6.6),(31+i*2,-3),(30+i*2,1.5),(24+i*2.7,5.4)],.59,'#0b465c')
    for i in range(28):
        x=30+i*1.51;y=-7+(x-30)*.152+g.uniform(-.58,.58)
        r=(.26+.21*wave(x*.073-p*2))*(1.34 if i%3==0 else 1)
        oval(d,*v(x,y),r,r*.74,'#32dcd8' if i%3==0 else '#16889e')
    # Jaw bones rotate around the hinge at the back of the mouth.
    def jaw(x):
        return .42+(.20+gape*.29)*(23-x)+.54*sin(x*.19)
    def lip(x):return 1.11-.066*x+.36*sin(x*.23)
    upper=[(x,lip(x)) for x in np.linspace(0,23,33)]
    lower=[(x,jaw(x)) for x in np.linspace(2,23,33)]
    body(upper+[(24,2)]+lower[::-1], '#01020c')
    body(lower+[(33,7),(28,10.1),(17,10.25),(7,jaw(7)+2.65),(2.3,jaw(2)+1.1),(1.2,jaw(2)-1.3)])
    edge(upper,'#0b6681',.51);edge(lower,'#0d5e7a',.54)
    g=rng(89)
    for i in range(12):
        x=1+i*1.8
        d0=max(.53,(jaw(x)-lip(x)))
        l=(.4+.20*cos(i*2.95))*d0
        y=lip(x)
        body([(x-.78,y),(x+.77,y),(x+.41,y+l*.61),(x+.85,y+l)],'#74c0d3')
        edge([(x-.68,y+.11),(x+.81,y+l)],'#c6f4ec',.19)
        x+=1.45;y=jaw(x)
        body([(x-.79,y),(x+.58,y),(x+.92,y-l*.77)],'#4593af')
        edge([(x-.59,y),(x+.92,y-l*.77)],'#99f1f1',.23)
    # Ridged brow, narrow pupil and the living light on its feeler.
    ex,ey=v(15.7,-4.6)
    body([(7,-4.52),(14,-8.1),(21,-8.8),(24,-5.2),(21,-1.73),(14,-1.5)],'#071827')
    body([(9,-4.1),(17,-6.3),(23,-6.6),(19,-2.3),(14.6,-1.5)],'#cf310f')
    oval(d,ex,ey,2.92,2.29,'#fc5b0b')
    oval(d,ex,ey,2.18,1.93,'#ffcb37')
    oval(d,ex-.6+look,ey+.38,.58,1.67,black)
    oval(d,ex-1.21,ey-.65,.48,.42,'#fffadd')
    fin([(7,-4.74),(13,-5.2),(18,-8.2),(25,-7.2)],1.05)
    edge([(8,-5.7),(15,-7.24),(22,-8.2)],'#1e7793',.42)
    for i in range(3):
        edge([(6+i*1.67,-3.66-i*.52),(5+i*1.5,-.4)],'#145266',.42)
    bulb=v(-3.7+1.43*sin(a*2),-2.12+1.7*cos(a))
    arch=curve([v(13,-8),v(2,-17.3),v(-4,-10.55),bulb])
    line(d,arch,black,1.05);line(d,arch,'#2096a3',.31)
    oval(d,*bulb,1.12,1.29,'#cafffa')
    field=np.asarray(back,'f')
    field+=tint(np.exp(-np.hypot(X-ex,Y-ey)*.52),[93,20,2])
    field+=tint(np.exp(-np.hypot(X-bulb[0],Y-bulb[1])*.67),[64,203,234])
    # Submersible moves into a dive as the monster crosses its path.
    dive=track(t,eased,(0,0),(9,0),(15,1,'ease_out'),(20,.91),(29,0),(30,0))
    sx=22+1.65*sin(a)+4*dive;sy=24.85+2.51*dive+.61*cos(a)
    dx=X-sx-5.5;dy=Y-sy
    beam=sm(0,.5,dx)*np.exp(-np.maximum(dx,0)/16)*sm(.44,-.69,abs(dy-(.015+.07*dive)*dx)-.97-dx*.24)
    field+=tint(beam,[101,161,146])
    field+=tint(np.exp(-np.hypot(dx,dy)*.60),[224,233,202])
    field+=tint(np.exp(-np.hypot(X-sx+6,Y-sy)*.67),[161,28,3])
    for i in range(2):
        bottom=35.7-10*(abs(X-34)/36)**3+i*2.2+np.roll(ridge,i*93)*.8
        field=mix(field,([3,25,41],[1,7,19])[i],sm(-.3,.1,Y-bottom))
    im=img(field);d=ImageDraw.Draw(im)
    for j in range(90):
        x=(g.uniform(0,72)-2.5*sin(a))%72
        y=(g.uniform(0,36)-p*36)%36
        if y<21 and offset-6<x<offset+40:continue
        r=g.uniform(.08,.16)
        oval(d,x,y,r,r,'#97f7ef' if j%7==0 else '#326b7d')
    for i in range(17):
        u=(i/17+2*p)%1
        x=sx-6-u*14
        y=sy+.35*sin(i*3)-5.8*u*u+.4*cos(8*u+i)
        r=.33*(1-u)+.08
        oval(d,x,y,r,r,'#7cdae7')
    def detail(path,c):poly(d,[(sx+x,sy+y) for x,y in path],c)
    detail([(-4,-.8),(-7,-2.1),(-7,1.66),(-4,1.1)],'#de6220')
    rect(d,sx-2.37,sy-3.63,3.9,1.65,'#eda315')
    line(d,[(sx-1,sy-3.4),(sx-1,sy-4.9),(sx+.67,sy-4.9)],'#ffdb57',.48)
    oval(d,sx,sy,6.02,2.75,black)
    oval(d,sx+.15,sy-.23,5.58,2.34,'#fa8613')
    detail([(-5,-1),(-2.9,-2.33),(2.6,-2.34),(4,-.95)],'#ffdb44')
    for j in [-2.9,-1.1]:
        oval(d,sx+j,sy-.32,.79,.85,black)
        oval(d,sx+j,sy-.4,.42,.47,'#b6edff')
    detail([(.48,-1.7),(3.2,-1.7),(5.35,-.21),(4.6,1.38),(.8,1.16)],'#082036')
    detail([(1,-1.2),(3.15,-1.2),(4.33,-.37),(3.73,.3),(1,.3)],'#76fafa')
    line(d,[(sx-4.4,sy+2.7),(sx+3.9,sy+2.7)],black,.54)
    oval(d,sx+5.7,sy+.12,.83,.87,'#fffddd')
    oval(d,sx-6.7,sy,.65,.52,'#ff3912')
    return glow(im,.91,.75,136)

# Red Divide II / Afterimage. Reuse the original silhouette and rig the draw and recovery.
BLACK='#07060b'; CLOTH='#23161f'; RED='#f92818'
def polygon(d,seq,color=BLACK):poly(d,seq,color)
def dot(d,x,y,r,c):oval(d,x,y,r,r,c)
def terrain(d,t):
    rng=random.Random(711)
    for i in range(55):
        x=rng.uniform(-1,73)
        h=rng.uniform(.4,4.8)*(1 if x<17 or x>44 else .45)
        y=30.8+.036*(x-24)+rng.uniform(-.6,.6)
        wind=h*(.5+.15*sin(x/6-t*.65))
        polygon(d,[(x+.45,y+.2),(x-wind*.22,y-h*.6),(x-wind,y-h),(x-.35,y)])
    polygon(d,[(-1,27.2),(3,29),(6,28.8),(10,30.4),(18,29.6),(23,30),(29,29.2),
               (38,29.9),(42,30.5),(45,30.1),(53,31.4),(58,30.2),(63,29.9),
               (67,28.1),(72,28),(73,37),(-1,37)])
    for i in range(32):
        x=rng.uniform(-2,74)
        y=rng.uniform(31.1,36)
        line(d,[(x,y),(x+rng.random()*3.4,y-.38)],'#382029',.16)
    for i in range(5):
        x=69-i*3.2-t*.27
        y=6+i%3*1.5+.6*sin(i+t*.21)
        a=.52*sin(t*.82+i*2.5)
        line(d,[(x-1.1,y+a-.38),(x,y+.2),(x+.7,y+a-.5)],'#2e2028',.26)

def actor(d,t,eased):
    # The pelvis stays between planted feet. Torso and head pitch into the cut.
    windup=track(t,eased,(0,0),(4,0),(10,1,'ease_in'))
    attack=t>=11
    force=track(t,eased,(11,1),(12,1),(22,.03,'ease_out')) if attack else 0
    if attack:
        hip=29.4+force*2.25
        lean=2.7+force*2.8
        drop=1.03+force*2.3
    else:
        hip=22.7-windup*1.96
        lean=1.1+.15*sin(t*.65)+windup*2.7
        drop=.31*sin(t*.7)+windup*3.8
    foot=38.1 if attack else 31.2
    rear=16.9 if attack else 16.8
    waist=19.6+drop
    def p(u,v):
        return hip+u+lean*(20-v)/9,v+drop
    def shape(coords,c=BLACK):
        polygon(d,[p(u,v) for u,v in coords],c)
    # Scabbard behind the waist, long divided robe and planted feet.
    line(d,[(hip-18,waist+4.8),(hip-9,waist+2.9),(hip+1.2,waist-.45)],BLACK,1.4)
    line(d,[(hip-18,waist+4.45),(hip-15.5,waist+3.98)],'#b87842',.44)
    polygon(d,[(hip-3,waist-.8),(hip+2,waist),(foot+.25,25.1),(foot-.4,28.8),
               (foot+1.8,29.7),(foot+1.9,30.3),(foot-2.8,30.1),(foot-3.4,28.7),
               (hip+.2,25.1),(rear+4.2,29),(rear-1.9,29.9),(rear+.4,28.4),
               (hip-6.8,25.1),(hip-11,26.4),(hip-6.2,22.2)])
    polygon(d,[(hip-3.2,waist+.4),(hip-7,26),(hip-9.4,26.9),(rear+2.5,30),
               (hip+.3,28.1),(hip+1.2,26.2),(foot-.5,29),(foot+1.6,27.1),
               (hip+4.8,waist+2.6),(hip+2.5,waist)])
    polygon(d,[(hip+1.6,waist+1),(foot-.4,27.1),(hip+2,25.5)],CLOTH)
    polygon(d,[(hip-1.1,waist+1),(hip-3,26.1),(hip-6.3,27.1)],CLOTH)
    # Kimono and collar.
    shape([(-2.5,11.5),(1.2,11.1),(3.1,13),(2.1,17.4),(3.6,21),(-4.8,21),
           (-3.5,17.9),(-4.7,16.2),(-8,17.6),(-5.1,14.1)])
    shape([(-2,12.1),(-4.8,16.1),(-2.4,15.4),(-1.5,18),(0,14)],CLOTH)
    shape([(1.5,12),(2.8,14.3),(2,15.8),(2,14.3)],'#7b372d')
    shape([(-4,18.9),(2.3,18.1),(2.7,18.9),(-4.1,19.5)],'#75141a')
    # Long, torn scarf with two wind-driven tips.
    sx,sy=p(-1.5,11.7)
    for j in (1,0):
        length=sx-1.4-j*3.7
        top=[]; bottom=[]
        for k in range(61):
            u=k/60
            x=sx-length*u
            y=sy-(2.1+2.1*force)*u+u*2.72*sin(8*u-.76*t+j*.8)+.48*sin(10*u-t*.83)+j*(2*u)
            top.append((x,y))
            bottom.append((x,y+(2.05+.33*sin(8*u-t))*(1-u**2)))
        polygon(d,top+bottom[::-1],RED if not j else '#8b0816')
    # Exposed sword in the follow-through, hilt at the hip before the cut.
    if attack:
        hand=(hip+8.2,waist-3.9)
        lift=track(t,eased,(11,-6.8),(14,-12.6,'ease_out'),(22,.3),(26,2.4,'ease_out'))
        tip=(hand[0]+(23**2-lift**2)**.5,hand[1]+lift)
        polygon(d,[p(1,12.1),p(4,13.5),(hand[0]-.5,hand[1]-1),hand,
                   (hand[0]-1.1,hand[1]+1.1),p(4.6,17.3),p(3.4,19.2),p(1.2,17.6)])
        line(d,[(hand[0]-3.8,hand[1]+1.5),hand,tip],BLACK,1.55)
        line(d,[(hand[0]+1,hand[1]-1.6),(hand[0]+2.2,hand[1]+.64)],BLACK,.89)
        line(d,[(hand[0]+1.8,hand[1]-.68),(tip[0],tip[1]-.63)],'#fff5d4',.64)
        if 15<=t<=18:
            k=track(t,eased,(14,0),(18,1,"ease_out"))
            glint(d,hand[0]+(tip[0]-hand[0])*k,hand[1]+k*(tip[1]-hand[1])-.63,3.6)
        dot(d,*hand,.98,BLACK)
        shape([(-2.5,12.7),(-7,15.2),(-9.1,16.8),(-6.6,17),(-6.2,18.9),(-2,17.3)])
    else:
        shape([(1.5,13),(3.4,14),(4.1,17.7),(.5,19.3),(-1,18),(1.2,17.1)])
        line(d,[(hip-.3,waist+.25),(hip+7,waist-2.55)],BLACK,1.48)
        line(d,[(hip+3.4,waist-2.8),(hip+4.5,waist+.1)],BLACK,.81)
        line(d,[(hip+4.35,waist-1.82),(hip+7,waist-2.75)],'#ffcb7b',.41)
    # Rice-straw hat, chin and the lit edge of the brim.
    shape([(-2.6,7.3),(2.1,8.3),(1.95,10),(1.45,11.3),(.5,11.1),(.2,12.3),
           (-2,12.5),(-2.8,10.5),(-4.6,11.7),(-3.3,9.5)])
    shape([(-2.9,11.1),(1.4,11.6),(.4,12.55),(-2.6,12.3)],RED)
    shape([(-7,7.6),(-4.4,6.7),(-.8,3.7),(.3,3.8),(5.7,8.7),(6.8,9.38),
           (3.5,9.6),(-3.1,8.9)])
    shape([(-5,7.3),(-.7,4.3),(-1.3,6.1),(3.1,8.3)],'#251a1c')
    line(d,[p(.1,4),p(5.6,8.65)],'#cc6e36',.32)
    line(d,[p(-5.1,7.8),p(6.74,9.31)],'#6a3a2a',.22)
    line(d,[p(.82,9.48),p(2,9.37)],'#ffad56',.39)
    for k in range(3):
        line(d,[p(-1,4.7),p(-4.5+2*k,7.54)],'#51312b',.19)
    for i in range(4):
        ribbon(d,curve([p(-3,18+i*.56),p(-6,18+i),p(-10,19+1.25*i),p(-14+sin(i*3+t*.77),19+i*1.4+sin(i+t*.42))]),lambda u:.81*(1-u),BLACK)
    return (hip+4,waist-1.5)

def glint(d,x,y,w):
    for ang,r in [(-.42,w),(1.15,w*.42)]:
        u,v=cos(ang),sin(ang)
        polygon(d,[(x-u*r,y-v*r),(x-v*.5,y+u*.5),(x+u*r,y+v*r),(x+v*.5,y-u*.5)],'#fffbe3')
    dot(d,x,y,.55,'white')


def divide(t,eased):
    f=t
    if t>=26:t-=30
    gust=track(t,eased,(0,0),(10,0),(18,1,'ease_out'))
    part=track(t,eased,(0,0),(11,0),(21,1,'ease_out'))
    air=drift(mist,-.003*t-.11*gust)
    image=sky((134,83,87),(255,225,172))
    image=mix(image,[255,235,193],sm(0,15,Y+air*1.52))
    image+=tint(air+grain*.55,[6.8,6.9,7.4])
    image+=tint(np.exp(-np.hypot(X-45,Y-15)/23),[30,8,-14])
    # Shift along the cutting plane, while the cut edges retain a line of heat.
    sunmask=np.zeros_like(Y,dtype=bool)
    for sign in [-1,1]:
        u=X-43.5-sign*part*4.46;v=Y-15.5-sign*part*1.75
        r=np.hypot(u,v)
        cut=sign*(v+.49*u)
        mask=(r<=13.64)&(cut>=0)
        red=mix([255,57,12],[134,0,18],sm(-14,14,v))
        red+=tint(air*.56+grain*.53,[7,5,2])
        red+=tint(np.exp(-abs(cut)*1.15)*gust,[123,152,38])
        red+=tint(np.exp(-abs(cut)*4.6)*gust,[178,187,110])
        image[mask]=red[mask]
        sunmask|=mask
        image+=tint(np.exp(-abs(r-14.34)*5.6)*(cut>=0),[48,27,-19])
    for i,(ys,c) in enumerate([([9,16,14,22,17,24,20,27,20,14,17,7,13],[105,58,67]),([13,21,17,23,25,21,25,23,20,24,15,16,12],[47,34,49]),([18,19,24,24,28,27,28,28,24,22,20,17,20],[21,17,27])]):
        h=Y-np.interp(X,np.linspace(0,72,len(ys)),ys)-np.roll(ridge,66*i)*.75
        image=mix(image,c,sm(-.05,.12,h)*sat(1.01-.083*h+.12*air)*(1-.94*sunmask*sm(27,21,Y)))
    image=mix(image,[255,215,171],sm(22,30,Y+air)*.68)
    image=mix(image,[31,18,25],sm(27,35,Y)*.95)
    heat=exp(-abs(t-11.55)*1.18)
    image+=tint(np.exp(-abs(Y-15.5+.49*(X-43.5))*.47)*heat,[146,117,64])
    im=img(image);d=ImageDraw.Draw(im)
    for i in range(26):
        x=(i*17.5)%72
        if 15<x<55:continue
        b=31.25-abs(x-35)*.068+1.16*sin(x)
        line(d,[(x,b-2),(x,32)],BLACK,.45)
        for j in range(4):
            v=b+j*.92
            w=.48+j*.37
            poly(d,[(x,v-2.5),(x-w,v+.41),(x+w,v)],'#170e1c')
    terrain(d,t)
    hx,hy=actor(d,t,eased)
    if 7<=t<=10:
        glint(d,hx,hy,track(t,eased,(7,.25),(10,8,'ease_in')))
    if 11<=t<=15:
        reach=track(t,eased,(11,.37),(14,1,'ease_out'))
        w=track(t,eased,(11,1.26),(15,.03,'ease_out'))
        def point(u):
            x=18+u*58
            return x,15.5-.49*(x-43.5)-2.2*sin(u*pi)
        path=[point(u) for u in np.linspace(.1+(t-11)*.165,.23+reach*.85,50)]
        ribbon(d,path,lambda u:w*(.55+sin(u*pi)), '#ff7c29')
        ribbon(d,path,lambda u:w*(.45+.72*sin(u*pi)), '#fffbd3')
        for j in [-1,1]:
            line(d,[(x,y+j*2.23*w) for x,y in path[9:44]],'#fff4cb',.29)
        if t<=13:glint(d,*path[-6],9.5)
    g=rng(77)
    for i in range(42):
        x=(g.uniform(0,78)-t*g.uniform(.4,1.2)-gust*10)%78-3
        y=(g.uniform(0,37)-t*.26+.89*sin(t*.55+i))%37
        if 16<x<53 and y<25:continue
        poly(d,[(x-.44,y+.54),(x+.51,y-.46),(x+1.37,y-.44),(x+.51,y+.31)],g.choice(['#c51e16','#ff571d','#160c18']))
    if 12<=t<25:
        for j in range(48):
            dt=t-11
            x=g.uniform(28,53)+dt*g.uniform(.45,1.74)
            y=15.5-.49*(x-41)+g.uniform(-1.65,1.68)*dt+.061*dt*dt
            if y>30:continue
            line(d,[(x,y),(x+max(.2,1.7-dt*.14),y-.65)],g.choice(['#fff4bf','#f33d0d','#ff9b00']),.34)
    im=glow(im,1.02,.41 if 11<=t<=13 else .11,161)
    if f>=22:
        # A dry brush wipes the pose change as the next cycle starts behind it.
        stroke=drift(mist,.05)*3+grain*.58
        s=72-X-.56*(Y-16)+stroke
        front=(f-22)*26-s
        rear=(f-26)*26-s
        alpha=sat(sm(0,3,front)-sm(0,3,rear))
        wet=sky((18,8,16),(4,5,12))+tint(stroke,[1.5,1,1])
        wet+=tint(np.exp(-abs(front)*.19),[192,12,6])
        im=img(mix(np.asarray(im),wet,alpha))
    return im

# Compare at the exact same frame offset as the originals.
