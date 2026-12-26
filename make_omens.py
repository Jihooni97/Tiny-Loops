"""Omens | Tiny Loops. Procedural 72x36 runners. Python 3.10+, NumPy and Pillow."""
from math import pi, tau, sin, cos, exp
from pathlib import Path
import io, json, random, zipfile
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT=Path(__file__).resolve().parent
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

def eye(t):
    p=t/N; a=tau*p
    # An opening between two moving banks of storm clouds.
    gate=sm(0,7,t)*sm(30,24,t)
    fire=exp(-((t-8)/1.9)**2)+.72*exp(-((t-21)/1.7)**2)
    x=X-36;y=Y-16
    bank=drift(fog,.063*sin(a))+.29*drift(mist,-.04*cos(a))
    span=sat(1-(abs(x)/26)**1.51)**.91
    h=(11.3+fire)*gate*span
    dist=h-abs(y-.85*(x/22)**2)+(.48+.67*(1-span))*bank
    edge=np.exp(-abs(dist)*.44)
    # The iris moves before the lids close. A moving caustic surrounds the pupil.
    u=x+2.2*sin(a+.1); v=y+.55*sin(2*a)
    r=np.hypot(u,v)
    theta=np.arctan2(v,u)
    filaments=(np.sin(45*theta+r*.72+.5*sin(a))*.38+np.cos(86*theta-r*.41)*.28+
               np.sin(27*theta-r*1.18+a)*.35+.18*np.sin(121*theta+r*1.8))
    pupil=4.25-.9*fire+.25*sin(2*a)
    power=(.62-.27*np.sin(.65*r)+.23*filaments+.17*fire+
           .68*np.exp(-abs(r-pupil-.45)*1.45)+.54*np.exp(-abs(r-9.3)*2.8))
    iris=tint(power,[315,151,29])+tint(sm(.78,1.38,power),[56,105,127])
    iris=mix([12,6,10],iris,sm(pupil-.19,pupil+.15,r)*sm(9.95,9.34,r))
    iris+=tint(np.exp(-abs(r-10.25)*4.8),[236,157,57])
    iris+=tint(np.exp(-((u+2.45)**2+(v+3.3)**2)/.9),[255,242,185])
    iris+=tint(np.exp(-((u+1.05)**2+(v+2.05)**2)/.13),[235,190,89])
    iris+=tint(sm(10,17,r)*(.15+edge*.65),[104,50,9])
    sky=mix([5,8,20],[59,74,99],sat(.35+bank*.27+fire*.14))
    sky+=tint(edge*sm(32,18,abs(x))*(.3+.7*gate)*(.86+bank*.18),[182,96,31])
    sky+=tint(np.exp(-abs(dist+.32)*2.35)*gate*sm(30,19,abs(x)),[219,160,70])
    sky=mix(sky,iris,sm(-.15,.22,dist)*sm(.01,.15,gate))
    sky+=tint(np.exp(-abs(y)*2.8-abs(x)/24)*(1-gate),[198,126,27])
    sky+=tint(np.exp(-abs(y)*3.3-abs(x)/22)*sm(7,13,r)*fire,[115,71,32])
    sky+=tint(np.exp(-abs(Y-31)*.53-abs(x)/12),[136,75,22])
    for i in range(3):
        skyline=30+i*2.65-abs(x)*(.25-.036*i)+np.roll(ridge,74*i)*(.88-.13*i)
        sky=mix(sky,([36,32,44],[17,18,31],[4,6,14])[i],sm(-.1,.1,Y-skyline))
    im=img(sky+grain[...,None]*2.7); d=ImageDraw.Draw(im)
    # A tiny temple on the ridge gives scale to the eye above.
    for dx,b in [(-2,29),(2,29),(0,26.8)]:
        poly(d,[(35.3+dx,34),(35.5+dx,b+1),(36+dx,b-1),(36.5+dx,b+1),(36.7+dx,34)],'#0b0910')
    poly(d,[(26,36),(32,33),(35,31),(38,31),(45,36)],'#080810')
    line(d,[(36,29),(36,31)],'#ffc356',.37)
    for k,side in [(6,1),(7,1),(19,-1),(20,-1),(21,1)]:
        if t!=k: continue
        xs=lambda u:36+side*u
        c='#fff8e6' if k in (6,19,21) else '#9b9bc9'
        bolt(d,[(xs(17),9),(xs(24),13),(xs(21),16),(xs(28),22)],.42,c,k//2)
        bolt(d,[(xs(22),16),(xs(28),14),(xs(33),16)],.24,c,k//2)
    return glow(im,1.36,.63,142)

def native(im):
    return im.resize((W,H),Image.Resampling.LANCZOS).filter(ImageFilter.UnsharpMask(.7,51,3)).convert('RGBA')

def dragon(t):
    p=t/N;a=p*tau; ink='#111115'
    # Vermilion lacquer on fibrous paper.
    paper=np.array([244,230,198],'f')+tint(grain*4+3*mist+3*fog-17*(abs(X-36)/36)**3,[1,1,.95])
    paper=mix(paper,[190,27,17],sm(12.25,12.05,np.hypot(X-49,Y-15)))
    paper+=tint(grain*2.4+drift(mist,.07*sin(a))*4,[1,1,1])
    air=drift(mist,.06*cos(a))
    for i,(xx,yy) in enumerate([
      ([0,4,9,15,22,32,40,51,58,63,68,72],[8,14,12,22,16,25,20,27,18,19,8,10]),
      ([0,6,9,16,25,36,41,52,58,67,72],[15,18,16,27,24,28,21,26,24,17,20])]):
        delta=Y-np.interp(X,xx,yy)-np.roll(ridge,84*i)-noise(115,1,21+i)[0]*.27
        paper=mix(paper,([111,101,90],[54,55,54])[i],sat(.75-delta*.05+fog*.12+grain*.06)*sm(0,.27,delta))
    paper=mix(paper,[243,231,206],sm(17,34,Y+air*1.2))
    im=img(paper);d=ImageDraw.Draw(im)
    hx=45.3+2.4*sin(a);hy=12.0+2.72*cos(a)+.45*sin(2*a)
    roar=sm(.1,.91,-cos(a))
    # A travelling bend from neck to tail, built outwards from the spine.
    def spine(u):
        return hx-52*u+1.7*sin(10*u+a)*u, hy+(18.7-hy)*sm(0,.4,u)+sm(0,.3,u)*(6.65*sin(10.7*u-1.3-a)+3.1*u)
    def thick(u): return 2.43+.91*sin(pi*(1-u))-.92*u-1.22*u**2
    def bone(u,v=0):
        x,y=spine(u);b,c=spine(u+.001)
        dx,dy=b-x,c-y
        q=v*thick(u)/(dx*dx+dy*dy)**.5
        return (x-dy*q,y+dx*q)
    def segment(u,v=0):return [bone(k,v) for k in np.linspace(u,0,145)]
    # Paired claws emerge at different depths.
    def claw(u,sign):
        x,y=bone(u,-.44)
        k=sin(a+7*u)
        arm=[(x,y),(x+sign*2.8,y+3.6),(x+sign*(6+k),y+4.1),(x+sign*(6+k),y+7)]
        ribbon(d,arm,lambda f:1.28-.7*f,ink)
        for j in (-1,0,1):
            xx,yy=arm[-1]
            line(d,[(xx,yy-.5),(xx+j*1.6,yy+1),(xx+j*1.45-.37,yy+2)],ink,.51)
    claw(.21,1);claw(.67,-1)
    ribbon(d,segment(1),lambda f:thick(1-f),ink)
    for i in range(46):
        u=.018+.021*i
        peak=.42+.42*wave(u*6-p)+.38*(1-u)
        poly(d,[bone(u,.69),bone(u+.013,1+.44*peak),bone(u+.05,1+peak),bone(u+.033,.65)],ink)
        if i%2==0:
            line(d,[bone(u,.27),bone(u+.008,.58),bone(u+.024,.5)],'#47423b',.2)
        line(d,[bone(u,-.45),bone(u+.005,-.86)],'#655849',.18)
    ribbon(d,segment(.95,-.75),lambda q:.12+.18*q,'#82745e')
    # Horns, swept mane, snout, teeth and whiskers use a shared head transform.
    def pt(x,y):
        angle=.10*cos(a)-.18*roar
        return hx+x*cos(angle)-y*sin(angle),hy+x*sin(angle)+y*cos(angle)
    def face(path,c=ink):poly(d,[pt(*v) for v in path],c)
    def stroke(path,c=ink,w=.3):line(d,[pt(*v) for v in path],c,w)
    for i in range(12):
        x=-.28-(i%3)*1.25; y=-3.6+i*.79
        length=7+3*sin(3.87*i)+2*sin(a+i)
        path=curve([pt(x,y*.7),pt(-5,y*1.86),pt(-length*.8,y*1.34+1.72*sin(a+i)),pt(-length-3,y*1.8+1.6*cos(a+i))])
        ribbon(d,path,lambda u:1.03*(1-u)**1.32,ink)
    for j in (0,1):
        ox=j*3.6
        path=[(ox-2,-2),(ox-4,-5.85),(ox-8,-6.4),(ox-12,-9.4+j*1.9)]
        ribbon(d,[pt(*v) for v in path],lambda q:1.2*(1-q)+.17,ink)
        stroke([(ox-5,-5.48),(ox-6.7,-8.5)],ink,.77)
        stroke([(ox-8.5,-6.1),(ox-10.5,-6.2)],ink,.39)
    face([(-6,-1),(-6,-4),(-3,-3),(0,-4.2),(2.5,-3.2),(4,-3.8),(5.2,-1.2),(8,-.6),
          (9,-1.6),(10.5,-1.3),(11.1,.2),(10,1.85),(8.1,.97),(5.2,1.4),(2,2),(0,4.9),(-4,3)])
    face([(0,1.3),(3.4,3.1),(8.9,3.1+1.7*roar),(10,2.5+1.6*roar),(9.3,4.5+1.9*roar),
          (6,4.8+1.7*roar),(3.1,4.2+1.35*roar),(1,6.6+roar),(-.6,5.4),(-3,7.4)])
    for i in (4,6,8.5):face([(i,1.1),(i+.7,1),(i+.28,2.2+.65*(i>7))])
    face([(-.8,-1.85),(3.2,-1.2),(4,-2.36),(2.7,-.1),(1,-.35)],'#f33919')
    stroke([(1.1,-1.05),(2.8,-.85),(3.6,-1.7)],'#fff3b5',.82)
    stroke([(9,-.7),(9.78,-.31)],'#f77231',.43)
    for j in [-1,1]:
        whisker=curve([pt(9.7,.6),pt(14,1+j*3),pt(16,j*6+cos(a)),pt(20,j*3+sin(a)*1.6)])
        ribbon(d,whisker,lambda u:.34*(1-u)+.08,ink)
        ribbon(d,curve([pt(8,3.9+roar),pt(10,6),pt(4,8+roar),pt(j*3,9+1.4*sin(a+j))]),lambda u:.58*(1-u),ink)
    # Ink wash over the lower body, plus two layers of foreground peaks.
    wash=mix(np.asarray(im),[236,226,207],sm(20,33,Y+air*.71)*.91)
    for i,outline in enumerate([[22,26,20,29,28,26,30,22,27,20],[25,30,27,34,32,31,28,29,24,26]]):
        depth=Y-np.interp(X,np.linspace(0,W,10),outline)-np.roll(ridge,i*173)
        wash=mix(wash,([81,78,71],[20,21,23])[i],sm(-.1,.1,depth)*sat(1.02-.049*depth+.14*fog+.044*grain))
    im=img(wash);d=ImageDraw.Draw(im)
    for x in (1,3,5,63,66,69,71):
        h=4.3+sin(x*2)*2;y0=26+2.1*cos(x*.4)
        for k in (0,1,2):
            y=y0+k*h*.23
            poly(d,[(x,y-h),(x-1.2-k*.36,y-h*.35),(x+1.2+k*.36,y-h*.31)],ink)
        line(d,[(x,y0-h),(x,y0+1)],ink,.43)
    g=rng(38)
    for _ in range(21):
        x=(g.uniform(0,76)-p*76)%76-2;y=g.uniform(4,36)+sin(a+x*.2)
        if y<22 and 29<x<61:continue
        poly(d,[(x,y),(x+1.21,y-.69),(x+.67,y+.31)],'#b71511')
    return im

def skyline(im,t,layer,heat):
    d=ImageDraw.Draw(im)
    g=rng(230+layer)
    x=-2
    while x<73:
        w=g.uniform(1.6,4.35)
        h=g.uniform(2.7,9.8) if layer==0 else g.uniform(2.4,6.7)
        if 20<x<40: h*=.46
        c=['#322347','#0e1025'][layer]
        if layer==1 and (9<x<13 or 49<x<53 or 61<x<63):
            h=12+g.random()*3
            rect(d,x+.6,27-h-1,w*.58,2,c)
            line(d,[(x+w*.5,27-h),(x+w*.5,23-h)],c,.41)
            oval(d,x+w*.5,23-h,.2,.23,'#ff5332')
        rect(d,x,27-h,w,h+1,c)
        if layer and heat>.08:
            xx=x if x>29 else x+w
            line(d,[(xx,27-h),(xx,27)],'#ff6e32',heat*.38)
        if g.random()<.38:rect(d,x+.4,26.3-h,w*.4,1,c)
        for i in np.arange(x+.49,x+w-.18,.83):
            for j in np.arange(27.54-h,26.7,1.16):
                lit=g.random()
                if lit<.57 and layer:
                    rect(d,i,j,.36,.54,'#fff2b8' if lit<.14 else '#fb835f' if lit<.26 else '#487fc2')
        x+=w+g.uniform(-.4,.59)
    if layer==1:
        rect(d,0,26.7,73,1.4,'#09091b')
        for i in range(68):
            xx=g.randrange(73)
            line(d,[(xx,26.84),(xx+.6,26.84)],g.choice(['#ed573a','#ffce77','#57c8ff']),.26)

def impact(t):
    p=t/N;a=p*tau
    k=t-17
    f=min(1,(t+1)/18)
    progress=.58*f+.42*f*f
    cx=61-32*progress;cy=-3.8+28.25*progress
    size=1.45+4.13*f
    haze=drift(mist,-.051*sin(a))
    sky=mix([9,10,40],[99,45,112],sm(-2,19,Y))
    sky=mix(sky,[255,105,61],sm(9,27,Y+haze))
    sky+=tint(haze*sm(-3,18,Y),[11,6,15])
    g=rng(592)
    for i in range(102):
        u,v=g.randrange(SIZE[0]),g.randrange(102)
        sky[v:v+2,u:u+2]+=[76,75,76]
    dx=X-cx;dy=Y-cy; radius=np.hypot(dx,dy)
    tail=.75*dx-.66*dy
    cross=.66*dx+.75*dy
    out=1-sm(16,19,t)
    heat=exp(-max(0,k)*.24)*sm(9,17,t)
    plasma=drift(fog,-p*2)
    if out:
        # The core is incandescent on its leading side and sheds bright material.
        streak=abs(cross+.29*plasma+.39*np.sin(tail*.9+a))
        width=size*(.84+.22*np.cos(.28*tail)+.11*plasma)*sm(43,4,tail)
        burning=sm(width+1.3,width-1.1,streak)*sm(-1,2,tail)
        sky+=tint(out*np.exp(-streak/(size*1.6))*sm(-5,4,tail),[249,46,0])
        sky=mix(sky,[255,95,13],out*burning)
        sky+=tint(out*burning*sat(1.44-streak/(size*.77)+plasma*.34-tail*.024),[170,175,119])
        sky+=tint(out*np.exp(-radius/(2*size)),[187,47,16])
        body=radius+.28*plasma
        edge=body-size
        fire=sm(-2.8,1.4,edge)*sm(3,.65,edge)
        sky=mix(sky,[96,21,24],sm(.25,-.2,edge)*out)
        sky+=tint(out*sm(size+1,size,body)*sat(.35*plasma-.24*drift(mist,p)+.26),[185,54,3])
        sky+=tint(out*fire,[456,197,22])
        sky+=tint(out*np.exp(-edge**2*2),[225,194,131])
        sky+=tint(np.exp(-abs(Y-cy)*2.5-abs(X-cx)/15)*out*.48,[193,83,16])
    im=img(sky);d=ImageDraw.Draw(im)
    for i in range(46):
        u=g.uniform(0,41);v=g.choice([-1,1])*g.uniform(1.05,2.24)*size
        x=cx+u*.75+v*.66;y=cy-u*.66+v*.75
        ln=g.uniform(.4,3.7)
        if t<=17:line(d,[(x,y),(x+.75*ln,y-.66*ln)],g.choice(['#ffbe52','#ff6b13','#ffecb1']),g.choice([.15,.25,.4]))
    for i in range(7):
        phase=(i*.167+p)%1
        x=20+i*9.4-phase*29;y=phase*28-5
        line(d,[(x,y),(x+3.8,y-3.3)],'#e68b66',.19)
        line(d,[(x,y),(x+1,y-.86)],'#ffe7a5',.37)
    skyline(im,t,0,heat)
    sky=np.array(im,'f')
    rx=X-29;ry=Y-25
    if k>=-1:
        # Expanding shock front and a turbulent fireball behind the waterfront.
        k1=max(0,k+.5)
        rad=2+5.4*k1**.63
        fade=sm(12,6,k)
        dist=np.hypot(rx,ry*1.11)
        shock=np.exp(-abs(dist-(5+5*k1))*.95)
        sky+=tint(fade*shock,[225,134,77])
        sky+=tint(fade*np.exp(-abs(ry+2)*.54-abs(rx)/32),[300,166,57])
        turb=drift(fog,-.014*k)+.38*drift(mist,-.03*k)
        d=dist+(turb+.4*np.sin(rx))*(.5+.29*k1)
        hot=sat(1-d/rad+.17*turb+.18)
        cloud=sm(rad+3,rad-2,d)*fade
        billow=mix([174,33,23],[255,134,17],sm(0,.45,hot))
        billow=mix(billow,[255,255,224],sm(.27,.78,hot))
        sky=mix(sky,billow,cloud)
        sky+=tint(np.exp(-dist/(rad+2))*fade,[215,69,5])
        sky+=tint(np.exp(-abs(ry+4)*1.8)*exp(-abs(k-1)*.83),[250,200,194])
        sky+=tint(np.exp(-dist/12)*exp(-abs(k-1)*.8),[357,325,213])
    im=img(sky);d=ImageDraw.Draw(im)
    if 17<=t<=26:
        g=rng(53)
        for _ in range(32):
            ux,uy=g.uniform(-4.5,4.5),g.uniform(-6,-1)
            x=29+k*ux;y=24+k*uy+.35*k*k
            line(d,[(x,y),(x-ux*.52,y-(uy+.7*k)*.52)],'#ffbf51',.29)
            oval(d,x,y,.25,.24,'#fffdeb')
    skyline(im,t,1,heat)
    data=np.array(im,'f')
    # Broken, compressed reflections follow the same light as the sky.
    rip=noise(29,137,3)
    y0=27.6
    water=Y>=y0
    iy=np.clip((y0-(Y-y0)*1.72+1.51*rip)*S,0,y0*S).astype(int)
    ix=np.clip((X+.53*haze+.64*rip)*S,0,SIZE[0]-1).astype(int)
    refl=data[iy,ix]*[.55,.52,.6]+[3,2,18]
    refl+=tint(np.exp(-abs(X-cx)/4.5)*sat(rip+.32)*(out+.65*heat),[241,100,9])
    data[water]=refl[water]
    return glow(img(data+grain[...,None]*1.45),1.23,.52,145)

def beast(im,t):
    # All points live on the same travelling spine. Delay increases toward the tail.
    ph=t/N*tau
    base=76-5.65*t+7.3*sin((t-12)*tau/24)
    gape=sm(5,13,t)*sm(23,16,t)
    def v(x,y):
        wag=(1.04+.00072*x*x)*sin(ph*1.8-x*.087)
        return base+x,13.8+y+wag
    d=ImageDraw.Draw(im)
    black='#010712';slate='#062236';rim='#168299'
    def skin(pts,c=black):poly(d,[v(x,y) for x,y in pts],c)
    def streak(pts,c,w):line(d,[v(x,y) for x,y in pts],c,w)
    def path(control,c,w):
        ribbon(d,[v(x,y) for x,y in curve(control)],lambda u:w*(1-u)**.8,c)
    # Crescent tail and trailing fins.
    skin([(51,-3),(61,-2),(67,-4),(77,-13),(75,-7),(70,0),(72,5),(80,11),
          (73,10),(66,5),(61,3),(46,5)])
    streak([(58,-2),(67,-4),(77,-13)],rim,.49)
    for j in range(5):
        path([(39,3+j*.6),(52,12+j),(56,4+j*.2),(71+3*j,11+4*sin(ph+j*.41))],slate if j%2 else black,1.07)
    for j in range(12):
        x=10+j*3.76
        y=-9+abs(28-x)*.23
        l=(5.4-abs(24-x)*.105)*(1+.22*cos(x))
        skin([(x,y+2),(x+l*.7,y-1),(x+l*1.76,y-l),(x+l*1.23,y+2)])
        streak([(x,y+1),(x+l*.7,y-1),(x+l*1.76,y-l)],'#0c5369',.37)
    top=[(0,1),(1,-1.4),(7,-4.6),(15,-8.6),(22,-9.7),(30,-9.4),(39,-7.6),(54,-3.7),(64,-2)]
    skin(top+[(64,2.3),(51,4.4),(37,8.2),(25,10),(16,7),(12,1.3)])
    skin(top+[(50,-2.6),(38,-5),(26,-6.8),(17,-7),(7,-3.5)],slate)
    streak(top,'#27869b',.5)
    # Hinged black mouth, silhouetted against a broken row of icy teeth.
    jaw=4.7+4.6*gape
    mouth=[(6,1),(23,-.4),(16,jaw-2.9),(9,jaw-.83),(12,jaw*.45)]
    skin([(0,1),(21,-1),(19,4.1),(10,jaw),(3,jaw-.2),(5,jaw*.64),(5,jaw*.38)],'#021322')
    skin(mouth,'#02000c')
    skin([(1.3,jaw-.4),(10,jaw-1),(19,3.2),(28,4.6),(25,9.6),(13,jaw+1.7),(4,jaw+1.4)])
    skin([(0,.1),(10,.14),(9,1.63),(.02,1.45)])
    skin([(1.35,jaw-.6),(10,jaw-1.1),(12,jaw+.55),(3,jaw+1.35)])
    streak([(1.1,jaw-.3),(9,jaw-.65),(14,jaw-1.9),(22,1)],'#185066',.53)
    streak([(0,1),(6,1.5),(15,.7),(22,-.2)],'#124155',.52)
    for i in range(10):
        x=1.56+i*1.97
        y=1.26-.095*max(0,x-7)
        l=(1.2+gape*3.25)*(.74+.29*cos(i*2.9))*(1-.026*x)
        skin([(x-.68,y),(x+.78,y),(x+.15,y+l*.65),(x+.61,y+l)],'#cef1ed' if i%3==0 else '#74b5c8')
        y2=jaw-.35-.09*max(0,x-6)-.38*max(0,x-11)
        skin([(x-.55,y2),(x+.8,y2),(x+.13,y2-l*.66)],'#62abc3')
    for i in range(4):
        x=23+i*2.7
        path([(x,-4.6),(x+3,-3.1),(x+2,1.4),(x-.7,3.8)],'#0b4359',.43)
    path([(22,5),(34,7),(39,19),(48,16)],black,3.1)
    path([(26,6),(34,8),(37,13),(44,15)],'#0b2f40',.57)
    g=rng(123)
    for i in range(27):
        x=22+i*1.46;y=-7+(x-22)*.176+g.uniform(-.6,.6)
        radius=(.22+.19*wave(x*.11-t/15))*(1 if i%3 else 1.44)
        oval(d,*v(x,y),radius,radius*.84,'#25cade' if i%3==0 else '#0a7286')
    # Slanted orbit with a hot, contracting slit.
    ex,ey=v(14.5,-3.23)
    skin([(9,-4.3),(13,-4.8),(22,-6.9),(17,-2.4),(12,-2.2)],'#03111c')
    skin([(10.5,-3.9),(14.2,-3.97),(19.3,-5.38),(16,-2.24),(13.3,-1.84)],'#f6480b')
    skin([(11.6,-3.45),(15,-3.6),(18,-4.57),(15.6,-2.7),(13.2,-2.41)],'#ffcb40')
    oval(d,ex,ey,.36,1.03,'#370906')
    streak([(10,-4.35),(15,-4.61),(20,-6.04)],'#15647a',.37)
    eye=np.exp(-np.hypot(X-ex,(Y-ey)*1.44)*.61)*sm(69,46,ex)
    return np.asarray(im,'f')+tint(eye,[124,39,4])

def abyss(t):
    p=t/N;a=p*tau
    src=X+.38*Y-35+sin(a)*2.2
    shafts=(np.sin(src*.37)+np.sin(src*.91+.4*sin(a))*.4+np.cos(src*1.54-a)*.26)
    water=np.exp(-.064*Y-(src/36)**2)*(.88+.16*shafts+.07*drift(fog,.06*cos(a)))
    sea=mix([1,10,29],[33,214,237],water)
    sea+=tint(sm(4,0,Y)*(.63+.29*drift(mist,.14*sin(a))),[68,97,92])
    im=img(sea)
    d=ImageDraw.Draw(im)
    g=rng(244)
    for i in range(26):
        x=(g.uniform(0,80)-p*80)%80-4
        y=g.uniform(8,26)+sin(a+.65*x)
        poly(d,[(x,y),(x+1.8,y-.57),(x+1.6,y+.37)],'#0a4260')
    sea=beast(im,t)
    # Suspended plankton catches the yellow research sub's searchlight.
    sx=23.5+2.35*sin(a);sy=25.3+.95*cos(a)
    dx=X-sx-6.1;dy=Y-sy-.7
    beam=sm(0,1,dx)*np.exp(-np.maximum(dx,0)/17)*sm(.7,-.34,abs(dy-.057*dx)-1-dx*.26)
    sea+=tint(beam,[76,131,135])
    sea+=tint(np.exp(-np.hypot(dx,dy)*.65),[230,231,206])
    sea+=tint(np.exp(-np.hypot(X-sx+6,Y-sy)*.83),[118,19,5])
    sea+=tint(np.exp(-np.hypot(X-sx,Y-sy)*.27),[13,23,21])
    for i in range(2):
        h=36-9*(abs(X-34)/36)**3-i*-2.2+np.roll(ridge,i*93)*.89
        sea=mix(sea,([3,25,41],[1,7,19])[i],sm(-.3,.1,Y-h))
    im=img(sea);d=ImageDraw.Draw(im)
    for j in range(115):
        x=(g.uniform(0,72)-3.8*sin(a))%72
        y=(g.uniform(0,36)-p*36)%36
        if 4<=t<=16 and 3<y<18:continue
        r=g.uniform(.07,.19)
        oval(d,x,y,r,r,'#97f7ef' if j%7==0 else '#2c8197')
    for i in range(14):
        u=(i/14+2*p)%1
        x=sx-6-u*13
        y=sy+.28*sin(i*3)-5.6*u*u+.4*cos(8*u+i)
        r=.37*(1-u)+.08
        oval(d,x,y,r,r,'#7cdae7')
    # Hull in front of both the monster and the cone of light.
    def part(path,c):poly(d,[(sx+x,sy+y) for x,y in path],c)
    dark='#051023'
    part([(-4,-.8),(-7,-2.6),(-7,2),(-4,.88)],'#cd601a')
    rect(d,sx-2.6,sy-4,3.6,2.5,'#e99b29')
    line(d,[(sx-1,sy-4),(sx-1,sy-5.6),(sx+.8,sy-5.6)],'#ffb432',.55)
    oval(d,sx,sy,6.05,2.95,dark)
    oval(d,sx+.1,sy-.25,5.69,2.42,'#ee8411')
    part([(-5.4,-1),(-3.6,-2.3),(2,-2.6),(4,-1.3)],'#ffda36')
    line(d,[(sx-4,sy+1.6),(sx+3,sy+1.9)],'#9d360e',.55)
    for j in (-2.8,-.9):
        oval(d,sx+j,sy-.4,.96,1.06,dark)
        oval(d,sx+j,sy-.51,.46,.56,'#caffff')
    part([(.55,-1.75),(3.35,-1.75),(5.5,-.4),(4.7,1.52),(1,1.58)],'#06182c')
    part([(1.1,-1.39),(3.2,-1.39),(4.63,-.5),(3.73,.23),(1.1,.23)],'#6de9f6')
    line(d,[(sx+2,sy+.3),(sx+2,sy-1.53)],dark,.34)
    line(d,[(sx-5,sy+3.2),(sx+4,sy+3.2)],'#010612',.63)
    line(d,[(sx-4,sy+2),(sx-4,sy+3.2)],dark,.55)
    line(d,[(sx+3,sy+2),(sx+3,sy+3.2)],dark,.55)
    rect(d,sx-2.14,sy-3.72,2.5,.73,dark)
    rect(d,sx-7.68,sy-1.95,.58,3.9,'#132839')
    oval(d,sx+5.7,sy+.43,.86,.96,'#fffee4')
    oval(d,sx-6.5,sy,.61,.48,'#ff4b15')
    return glow(im,.83,.65,149)

RUNNERS=[
    ('divine-eye','신의 눈','Divine Eye',eye,9),
    ('ink-dragon','묵룡','Ink Dragon',dragon,12),
    ('last-impact','멸망의 순간','Last Impact',impact,12),
    ('abyssal-dread','심해의 공포','Abyssal Dread',abyss,11)
]

def apng(dest,seq):
    seq[0].save(dest,format='PNG',save_all=True,append_images=seq[1:],duration=125,loop=0,blend=0,disposal=0)
def archive(dest,files):
    with zipfile.ZipFile(dest,'w') as z:
        for name,data in files.items():
            z.writestr(zipfile.ZipInfo(name),data,compress_type=zipfile.ZIP_DEFLATED)
def png(im):
    buf=io.BytesIO()
    im.save(buf,format='PNG')
    return buf.getvalue()


def export():
    gallery = ROOT / 'gallery'
    gallery.mkdir(exist_ok=True)
    for slug, ko, en, render, offset in RUNNERS:
        dest = ROOT / ('runcat-' + slug)
        dest.mkdir(exist_ok=True)
        frames = [native(render((t + offset) % N)) for t in range(N)]
        assert len({im.tobytes() for im in frames}) == N
        meta = {'author':'Custom', 'type':'color', 'displayName':{'ko':ko, 'en':en}, 'tags':[]}
        files = {'metadata.json':json.dumps(meta, ensure_ascii=False, indent=2).encode()}
        files.update({f'frames/{slug}-frame-{i}.png':png(im) for i, im in enumerate(frames)})
        archive(dest / (slug + '.zip'), files)
        apng(dest / (slug + '-preview.png'), [im.resize(SIZE, 0) for im in frames])
        sheet = Image.new('RGBA', (W*N, H))
        for i, frame in enumerate(frames):
            sheet.paste(frame, (i*W, 0))
        (gallery / (slug + '.png')).write_bytes(png(sheet))
        print(ko, (dest / (slug + '.zip')).stat().st_size, 'bytes')

if __name__ == '__main__':
    export()
