"""Tiny Loops • Beyond Reality. Python 3.10+, NumPy and Pillow."""
from pathlib import Path
from math import sin, cos, pi, tau
import math, random, io, json, zipfile
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent
W,H,N=72,36,30
S=6
Y,X=np.mgrid[:H*S,:W*S].astype(np.float32)/S+.5/S
X-=36
Y-=18

@lru_cache(None)
def col(code):
    return np.array(list(bytes.fromhex(code)),dtype=np.float32)
def mix(a,b,t):
    return a+(b-a)*np.asarray(t)[...,None]
def tint(c,w):
    return col(c)*np.asarray(w)[...,None]
def step(a,b,x):
    f=np.clip((x-a)/(b-a),0,1)
    return f*f*(3-2*f)
def ramp(x,*stops):
    c=col(stops[0][1])
    for (a,_),(b,cc) in zip(stops,stops[1:]):
        c=mix(c,col(cc),np.clip((x-a)/(b-a),0,1))
    return c
def point(d,x,y,color):
    d.point((round(x),round(y)),color)
def star(d,x,y,r,color):
    x,y=round(x),round(y)
    d.line((x-r,y,x+r,y),color)
    d.line((x,y-r,x,y+r),color)
    d.point((x,y),'#ffffee')
def canvas():
    return Image.new('RGBA',(W,H))
def add(img,layer,x=0,y=0):
    img.alpha_composite(layer,(round(x),round(y)))
def border(img,c):
    shadow=Image.new('RGBA',img.size,c)
    shadow.putalpha(img.getchannel('A').filter(ImageFilter.MaxFilter(3)))
    return Image.alpha_composite(shadow,img)
def bitmap(field):
    return Image.fromarray(np.clip(field+.5,0,255).astype('uint8')).convert('RGBA')
def noise(seed,scale):
    rng=np.random.default_rng(seed)
    grid=rng.standard_normal((2+int(H/scale),2+int(W/scale))).astype('float32')
    xx,yy=(X+36)/scale,(Y+18)/scale
    i,j=xx.astype(int),yy.astype(int)
    a,b=step(0,1,xx-i),step(0,1,yy-j)
    return ((1-b)*((1-a)*grid[j,i]+a*grid[j,i+1])
            +b*((1-a)*grid[j+1,i]+a*grid[j+1,i+1]))
MIST=noise(190,6)+.5*noise(206,3)+.2*noise(471,1.25)
GRAIN=noise(79,.38)
D=np.hypot(X,Y)
A=np.arctan2(Y,X)
def space(p):
    # Bend star tracks into tangents near the photon ring.
    rng=random.Random(872)
    c=tint('311758',.42+.15*MIST)+tint('26287a',.26+.26*np.sin(3*A+.4*MIST+.2*sin(p)))
    c+=tint('b43d78',.16*np.exp(-((Y-.42*X+2*MIST)/5.1)**2))
    c+=tint('c36352',.11*np.exp(-((Y+.48*X+MIST)/3.1)**2))
    stars=np.zeros((H,W,3),np.float32)
    for i in range(151):
        x,y=rng.randrange(W),rng.randrange(H)
        w=(.63+.37*cos(i+p*(1+i%3)))*rng.uniform(.1,1)**2
        stars[y,x]=col(rng.choice(['ffe8d3','94d7ff','dcb2ff']))*w
    c+=np.repeat(np.repeat(stars,S,0),S,1)
    for i,(xx,yy) in enumerate([(6,9),(21,4),(65,26),(49,31),(7,32),(56,3)]):
        dx,dy=X+36-xx,Y+18-yy
        w=.62+.38*sin(i*2+2*p)
        c+=tint('a9caff',w*(np.exp(-.35*(dx*dx+dy*dy))+.9*np.exp(-2*abs(dx*dy)-.28*(dx*dx+dy*dy))))
    # Three infalling sparks leave successively shorter arcs behind them.
    for i in range(4):
        f=(p/tau+.26*i)%1
        a0=i*pi/2+.41+f*1.2+f**3*1.65
        radius=30-21*f
        ang=np.arctan2(np.sin(A-a0),np.cos(A-a0))
        k=np.exp(-((D-radius+6*ang)/.37)**2)
        fade=step(0,.16,f)*step(1,.81,f)
        c+=tint('ff9947',fade*k*np.exp(-np.abs(ang)*5)*step(.045,0,ang)*1.5)
        c+=tint('fff5b6',fade*1.9*np.exp(-((D-radius)**2+(ang*radius)**2)/.53))
    return np.maximum(0,c)

def horizon(t):
    p=t*tau/N
    roll=-.22+.115*sin(p)
    x=X*cos(roll)+Y*sin(roll)
    y=Y*cos(roll)-X*sin(roll)
    a=np.arctan2(y,x)
    c=space(p)
    r=9.45
    # Lensed far face and a much narrower secondary image below the shadow.
    d=D-r
    top=step(1,-1,y)
    v=np.maximum(0,d)
    warp=a+.11*v+.05*np.sin(3*a+p)
    flow=.51+.21*np.sin(7*warp-2*p+2*v)+.17*np.cos(17*warp+v*4-3*p)+.11*np.sin(39*warp-p)
    boost=.94-.37*x/(D+.01)
    width=.5+top*(1.14+.85*flow)
    band=np.exp(-((d-.93)/width)**2)*(.42+.83*flow)*boost
    light=band+.48*np.exp(-np.abs(d)/3.4)*step(-.8,.45,d)
    light+=.4*np.exp(-((d-2.5-.42*np.cos(5*a-p))/.28)**2)*flow
    rim=1.65*np.exp(-((d-.04)/.26)**2)
    shadow=step(-.18,.12,d)
    c=mix(tint('050311',.30+.6*(D/r)**2),c,shadow)
    c+=tint('ff4c0c',light*shadow*1.34)+tint('ffb746',light**2*shadow*.78)
    c+=tint('fff8cd',rim+shadow*1.2*np.maximum(0,band-.74))
    c+=tint('ff701d',.22*np.exp(-abs(d)*1.6))
    c+=tint('ff6928',.45*np.exp(-((d-3.5-.6*np.sin(2*warp+p))/.5)**2)*(.3+.7*flow))
    # A packet of gas briefly brightens on the receding arc.
    for i in (0,1):
        delta=a-p-pi*i
        arc=np.exp(-((d-1.0)/.61)**2+7*(np.cos(delta)-1))
        c+=tint('ffeb8e',1.17*arc)
    # Near face, viewed a few degrees above the equatorial plane.
    s=.14+.045*cos(p)
    yy=y-.26
    rho=np.hypot(x,yy/s)
    phi=np.arctan2(yy/s,x)
    outer=step(36,17,rho)
    inner=step(10.7,12.4,rho)
    show=np.maximum(step(-.14,.23,yy),step(9.6,12,abs(x)))
    mask=outer*inner*show
    # Kepler-like shear: more revolutions in the brighter inner lanes.
    eddies=np.zeros_like(D)
    for n in range(1,5):
        k=np.exp(-((rho-(32-5*n))/6.2)**2)
        eddies+=k*(.24*np.cos(5*phi-1.16*rho-n*p)+.15*np.cos(11*phi-2.1*rho-2*n*p))
    streak=np.sin(rho*4+.9*np.sin(phi*5+rho*.3-p))
    disk=(.72+1.02*eddies+.3*streak+.08*GRAIN)*mask*(1-.41*x/(rho+.1))
    disk+=mask*.58*np.exp(-((rho-13.2)/1.14)**2)
    disk+=.85*np.exp(-((yy-.09)/.31)**2)*step(37,17,abs(x))*step(7,13,abs(x))
    for j in range(9):
        radius=13.5+(j*7%17)
        ph=p*(2 if radius<20 else 1)+j*2.4
        delta=np.arctan2(np.sin(phi-ph),np.cos(phi-ph))
        disk+=1.52*mask*np.exp(-((rho-radius)/.78)**2-(delta/.34)**2)
    haze=np.exp(-abs(yy)/3.2)*step(39,18,abs(x))*(.26+.10*cos(2*p))
    haze*=.38+.62*step(7,12,D)
    c+=tint('ff471d',haze)
    c+=tint('ff7315',np.maximum(0,disk)*1.25)+tint('fff2b1',np.maximum(0,disk)**2*.83)
    # Streaks of light from hot gas passing in front of the black hole.
    for xx in (-14,13):
        h=np.exp(-np.abs(x-xx)/6-np.abs(yy-1.35)/.83)
        c+=tint('ffe29a',(.26+.25*cos(3*p+xx))*h)
    # A pair of hot knots sweeps across the near side.
    for i in (0,1):
        angle=p+i*pi
        xx=25*cos(angle)
        yy0=25*s*sin(angle)
        k=np.exp(-((x-xx)/1.4)**2-((yy-yy0)/.77)**2)
        c+=tint('fff4c9',2.62*k*step(-.2,.4,sin(angle)))
    return bitmap(np.clip(c,0,255).reshape(H,S,W,S,3).mean(axis=(1,3)))

def sky(p):
    field=ramp((Y+18)/36,(0,'27195c'),(.23,'623ca3'),(.49,'cb68c6'),(.72,'ffac93'),(1,'ffedbd'))
    field+=tint('f591ed',.041*MIST+.018*GRAIN)
    field+=tint('ffb765',.28*np.exp(-((X+25)/18)**2-((Y-3)/13)**2))
    field+=tint('ffe388',.32*np.exp(-((X-20)/7)**2-((Y+11)/6)**2))
    im=bitmap(field.reshape(H,S,W,S,3).mean(axis=(1,3)))
    d=ImageDraw.Draw(im)
    rng=random.Random(71)
    for i in range(45):
        x,y=rng.randrange(72),rng.randrange(17)
        c=mix(np.array(im.getpixel((x,y))[:3]),col('fffade'),.32+.23*sin(2*p+i))
        point(d,x,y,tuple(c.astype(int)))
    for i,(x,y) in enumerate([(2,15),(15,4),(35,4),(45,8),(55,3)]):
        w=.5+.5*sin(p*2+1.64*i)
        if w>.68:star(d,x,y,1,'#ffcabc')
        else:point(d,x,y,'#ffe3d0')
    # Crescent rising over the far cloud bank.
    moon=canvas()
    m=ImageDraw.Draw(moon)
    m.ellipse((51,2,60,11),'#fff1ab')
    m.ellipse((54,0,61,8),(0,0,0,0))
    m.line((52,5,52,7),'#fffde9')
    add(im,moon,-48,0)
    return im

def clouds(im,t,near=False):
    # Repeat the same banks across both ends of each parallax layer.
    if near:
        palette=['#f5b9e3','#c381ce','#784fba','#543b9e','#453883']
        h=39
        banks=[(0,10),(8,7),(13,4),(22,7),(29,4),(39,6),(46,9),(53,6),(60,6),(70,9),(79,6),(84,5)]
        period=90
        offset=3*t
    else:
        palette=['#fff2bd','#ffcfaa','#ffacb3','#f887b3','#b467bf']
        h=34
        banks=[(0,10),(6,8),(12,5),(19,7),(25,5),(30,8),(36,6),(43,9),(52,6),(57,9)]
        period=60
        offset=2*t
    yy,xx=np.mgrid[:H,:W]
    z=np.full((H,W),-50.)
    for x,r in banks:
        dx=((xx-x-offset+period/2)%period)-period/2
        y=h-1.4*cos(.23*x)
        if not near:y-=1.8*np.cos(.09*xx)
        z=np.maximum(z,r-np.hypot(dx,(yy-y)*1.04))
    z+=.6*np.cos((xx-offset)*tau*6/period+yy*1.25)+.33*np.sin(yy*.89+tau*17*(xx-offset)/period)
    d=ImageDraw.Draw(im)
    for y,x in zip(*np.where(z>=0)):
        u=z[y,x]
        idx=0 if u<.92 else 1 if u<2.1 else 2 if u<4 else 3 if u<6.4 else 4
        point(d,int(x),int(y),palette[idx])
    if not near:
        for x,y,w in [(2,20,6),(24,22,7),(12,21,4)]:
            for i in range(w):
                u=(x+i+t)%30
                for xx0 in range(u,W,30):
                    point(d,xx0,y,'#ffb8a9' if y>=19 else '#eaa2d1')
    else:
        for x,y in [(7,29),(36,32),(59,31)]:
            if sin(t*tau/N*2+x)>.32:star(d,x,y,1,'#fff4d1')

def whale(t):
    p=t*tau/N
    im=sky(p)
    clouds(im,t)
    # Back fin, flukes, then body sections sampled along a flexing spine.
    body=canvas()
    d=ImageDraw.Draw(body)
    ox=round(1.8*sin(p))
    oy=round(1.8*cos(p))
    def cy(i):
        tail=max(0,(i-27)/28)
        return max(10-oy,round(17.4+.7*cos(p+.09*i)-4.1*tail**1.6+5.0*tail**2*sin(2*p-.13*i)))
    tail=cy(55)
    lift=max(10-oy-tail,round(2.3*cos(2*p-.13*55)))
    d.polygon([(24,21),(19,26),(21,26),(27,23),(31,19)],'#345bb7')
    d.polygon([(51,tail+1),(51,tail-2),(47,tail-4),(46,tail-8+lift),(50,tail-6+lift),(54,tail-3),
               (56,tail),(59,tail-3),(64,tail-4-lift),(62,tail-lift),(58,tail+2),(55,tail+3)],'#243e92')
    d.line((47,tail-7+lift,52,tail-4+lift,55,tail), '#61eff4',2)
    d.line((56,tail,60,tail-3,64,tail-4-lift),'#96f8fb',2)
    d.line((54,tail+2,57,tail+2,61,tail),'#3baadc')
    d.polygon([(32,12),(38,7),(38,10),(42,13)],'#1a4a99')
    d.line((34,10,38,7),'#98f4ff')
    # A high arched back, flattened snout, narrow tail stock and cream throat.
    widths=[(8,2,1),(9,3,3),(12,5,5),(17,7,7),(21,8,7),(29,8,7),
            (35,7,6),(42,4,5),(47,2,4),(51,1,3),(55,2,2)]
    surf=['#81fbff','#39d4ee','#168bda','#185ac5','#20439f','#292e83']
    for x in range(8,56):
        h=round(np.interp(x,[w[0] for w in widths],[w[1] for w in widths]))
        b=round(np.interp(x,[w[0] for w in widths],[w[2] for w in widths]))
        c=cy(x)
        for j in range(-h,b+1):
            q=(j+h)/(h+b)
            idx=0 if j==-h else 1 if q<.18 else 2 if q<.33 else 3 if q<.5 else 4 if q<.63 else 5
            color=surf[idx]
            if j>=round(b*.36+.7*sin((x-10)*.19)) and x<47:
                color='#dcfbff' if j<b else '#84b8f4'
                if j<b and (x-round(.54*j))%4==0:color='#88d4f1'
            point(d,x,c+j,color)
    d.line([(x,cy(x)+round(1.6+1.25*sin((x-9)*.27))) for x in range(9,24)],'#141b50')
    eye=cy(20)
    d.ellipse((17,eye-1,20,eye+2),'#0c1336')
    point(d,18,eye,'white')
    d.line((20,eye+2,22,eye+2),'#ffa9ca')
    if t in (19,20):
        d.line((17,eye,20,eye),'#2364c5',2)
        d.line((17,eye,20,eye),'#161740')
    d.line((11,cy(11)-2,13,cy(13)-3),'#95f7ff')
    # Flickering pinpoints and a tiny constellation across the back.
    for i,(x,y) in enumerate([(19,-5),(23,-3),(26,-6),(29,-1),(32,-4),(36,-2),(40,-1),(44,0),(50,0)]):
        c=cy(x)+y
        if i in (1,4,6) and sin(2*p+i)>.05:star(d,x,c,1,'#fef695')
        else:point(d,x,c,'#b5f6ff')
    fin=cy(28)
    angle=sin(p*2-.6)
    endx=round(39+2*angle)
    endy=round(fin+7-3*angle)
    d.polygon([(26,fin+1),(30,fin),(endx,endy-1),(endx,endy+1),
               (endx-4,endy+1),(30,fin+6),(27,fin+4)],'#182867')
    d.polygon([(27,fin+1),(31,fin+1),(endx-1,endy),(endx-4,endy),(31,fin+5)],'#287fd7')
    d.line((28,fin+1,31,fin+4,endx-4,endy),'#63def4')
    add(im,border(body,'#181742'),ox,oy)
    # A twin fountain disperses into points of light.
    for k in (-1,1):
        for n in range(7):
            age=(t-n-1)%30
            if age>=11:continue
            f=age/11
            bx=23+ox+k*(5.7+n*.24)*f
            by=cy(23)-8+oy-(5.2-n*.36)*4*f*(1-f)+f*1.9
            d=ImageDraw.Draw(im)
            point(d,bx,by+1,'#5ddcff')
            star(d,bx,by,int(n==0 and age in (4,5,6)),'#d1fff8')
    for j in range(6):
        f=((t+5*j)%30)/30
        x=56+ox+14*f
        y=tail+oy+5+sin(j*3+f*5)*3
        d=ImageDraw.Draw(im)
        if f<.85:star(d,x,y,1 if .2<f<.35 else 0,'#fffbb0')
    clouds(im,t,True)
    return im

DARK='#16122d'
SNOW='#fffef2'
LIME='#a6fc75'
GOLD='#ffcf55'
def planet(t):
    # Rotating longitude/latitude map with a cold rim on the night side.
    m=Image.new('L',(96,48))
    d=ImageDraw.Draw(m)
    for poly in [
        [(3,9),(12,5),(21,7),(23,12),(19,18),(16,19),(15,23),(11,21),(6,15)],
        [(16,21),(21,20),(28,25),(24,30),(19,37),(17,34),(17,29),(14,25)],
        [(28,4),(34,4),(32,11),(28,9)],
        [(39,13),(45,8),(55,8),(61,6),(79,6),(85,10),(79,16),(75,20),(71,17),(67,24),(63,18),(60,20),(54,17),(48,18),(45,14)],
        [(39,17),(47,16),(54,22),(51,26),(49,33),(45,31),(44,25),(37,23)],
        [(72,29),(77,27),(82,29),(82,33),(79,35),(72,33)],
        [(72,22),(80,23),(81,25),(74,25)],
        [(0,41),(17,40),(49,42),(63,41),(89,40),(95,42),(95,47),(0,47)]]:
        d.polygon(poly,255)
    screen=Image.new('RGBA',(19,19))
    d=ImageDraw.Draw(screen)
    for j in range(-8,9):
        for i in range(-8,9):
            x,y=i/8.32,j/8.32
            # Tilt the spin axis.
            x,y=x*.96+y*.28,y*.96-x*.28
            if x*x+y*y>1:continue
            z=math.sqrt(1-x*x-y*y)
            u=(.51+math.atan2(x,z)/tau+t/N)%1
            v=.5+math.asin(y)/pi
            land=m.getpixel((int(96*u),int(47*v)))
            lum=-.49*x-.43*y+.7*z
            colors=['#156951','#19ae71','#55e47f','#a4f072'] if land else ['#192691','#1050c9','#197ff3','#2aafff']
            c=colors[sum(lum>k for k in [.08,.41,.68])]
            if abs(y)>.88 or sin(5*tau*u+2*cos(13*v))+cos(v*36+tau*u)>1.72:
                c='#ecffff' if lum>.5 else '#94ccf4'
            if z<.41:c='#89f7fc' if lum>.13 else '#375ee2'
            if i==-4 and j in (-4,-3):c='#ffffff'
            point(d,i+9,j+9,c)
    return border(screen,DARK)

def fish(t):
    p=t*tau/N
    # A telltale tug, a long pull, an overshoot, then two quick settling bounces.
    def keys(*pairs):
        return float(np.interp(t,*zip(*pairs)))
    pull=keys((0,0),(4,0),(7,-.18),(9,.14),(12,.83),(15,1),(17,.94),(20,.14),(22,-.25),(24,.16),(26,-.08),(28,0),(30,0))
    strain=keys((0,0),(4,0),(7,1),(9,.6),(12,.14),(16,.05),(19,.2),(22,1),(24,.05),(27,0),(30,0))
    im=canvas()
    d=ImageDraw.Draw(im)
    for k,(x,y) in enumerate([(4,12),(33,28),(41,17),(65,6),(60,30)]):
        f=.5+.5*sin(p*2+k*1.7)
        if f>.24:star(d,x,y,int(f*2.25),['#ffe986','#bc9afa','#70e6ff'][k%3])
    moon=canvas()
    d=ImageDraw.Draw(moon)
    d.ellipse((3,17,23,33),'#6b60aa')
    d.ellipse((3,17,22,31),'#a897dc')
    d.ellipse((4,17,20,29),'#e3dcff')
    d.arc((4,18,21,32),154,271,SNOW,2)
    for x,y,r in [(9,24,2),(14,29,1),(7,28,1),(16,23,1),(19,28,2),(12,20,1)]:
        d.ellipse((x-r,y-r,x+r,y+r),'#9786cb')
        d.arc((x-r,y-r,x+r,y+r),190,320,'#7765b1')
        d.line((x-r+1,y+r+1,x,y+r+1),'#f0e6ff')
    add(im,border(moon,DARK))
    pos=round(16-4*pull+strain)
    hy=round(10+strain)
    pilot=canvas()
    d=ImageDraw.Draw(pilot)
    # Boot and glove silhouettes give the little angler a seat on the moon.
    d.rounded_rectangle((10,12,15,18),1,'#735aca')
    d.rounded_rectangle((15,12,23,20),2,'#735ed9')
    d.rounded_rectangle((15,14,21,19),2,'#f1f4ff')
    d.line((18,17,20,17),'#44bacc')
    d.line((19,19,23,19,26,22),'#bfb4fd',3)
    d.rounded_rectangle((24,21,28,23),1,'#856cef')
    d.line((25,21,27,21),SNOW)
    d.line((17,19,20,23,20,25),'#7f78c1',3)
    d.rounded_rectangle((19,24,23,26),1,'#b39eff')
    d.line((20,24,22,24),SNOW)
    # Ear-to-ear green head with two antlers and saucer-shaped eyes.
    for side in (-1,1):
        x=pos+side*5
        d.line((x,hy-3,x+side*2,hy-7),'#38cc83')
        d.ellipse((x+side*2-1,hy-8,x+side*2+1,hy-6),GOLD)
    d.rounded_rectangle((pos-9,hy-5,pos+9,hy+5),5,'#39c982')
    d.rounded_rectangle((pos-9,hy-5,pos+9,hy+3),4,LIME)
    d.line((pos-6,hy-4,pos,hy-4),'#e3ffae')
    for k in (-1,1):
        x=pos+1+k*5
        if t in (2,3,25) or (t in (10,11)):
            d.line((x-k,hy-1,x+k,hy,x-k,hy+1),DARK)
        else:
            d.ellipse((x-2,hy-2,x+1,hy+2),DARK)
            d.line((x-1,hy-1,x,hy-1),SNOW)
        d.line((x-1,hy+3,x+1,hy+3),'#ff819b')
    if 12<=t<=22:d.ellipse((pos,hy+1,pos+2,hy+3),'#412353')
    else:d.line((pos-1,hy+1,pos,hy+2,pos+2,hy+2,pos+3,hy+1),DARK)
    add(im,border(pilot,DARK))
    # A sprung rod with a quadratic profile and a short grip.
    handx=round(25-2.5*pull)
    handy=round(16-2*pull+strain)
    tipx=round(53-8*pull+1.6*sin(p*2))
    tipy=round(7-3*pull+4*strain)
    control=(handx+14,round(-2+2*strain))
    points=[]
    for j in range(34):
        f=j/33
        points.append(tuple(round((1-f)**2*a+2*(1-f)*f*b+f*f*c)
                            for a,b,c in zip((handx,handy),control,(tipx,tipy))))
    rod=canvas()
    d=ImageDraw.Draw(rod)
    d.line(points,'#ffb341',2)
    d.line(points[:17],'#fff3ac',1)
    d.line(points[17:],'#ff7051',1)
    d.ellipse((handx,handy,handx+4,handy+4),'#ff8272')
    d.ellipse((handx+1,handy+1,handx+3,handy+3),DARK)
    point(d,handx+2,handy+2,GOLD)
    d.line((20,16,handx-1,handy+1),'#b7acf7',3)
    d.rounded_rectangle((handx-2,handy-1,handx+1,handy+2),1,LIME)
    add(im,border(rod,DARK))
    cx=round(tipx+3.4*sin(p*2-.3)+1.4*pull)
    cy=min(25,round(24-7*pull+strain+1.1*sin(p*3)))
    # Two-tone line for both light and dark menu bars.
    d=ImageDraw.Draw(im)
    d.line((tipx+1,tipy,cx+1,cy-7),DARK)
    d.line((tipx,tipy,cx,cy-7),'#f8fcff')
    d.line((tipx,tipy+1,tipx+1,tipy+1),'#ff5c61')
    d.line((cx-1,cy-9,cx+1,cy-9),GOLD)
    add(im,planet(t),cx-9,cy-9)
    if 12<=t<=19:
        for k in range(3):
            ang=-.98+.82*k
            r=10+(t-12)//2
            x,y=cx+round(r*cos(ang)),cy+round(r*sin(ang))
            star(d,x,y,1 if k!=1 else 2,GOLD)
    if t in (6,7,8,20,21,22):
        x=pos+13
        d.line((x,hy-6,x,hy-3),GOLD,2)
        d.line((x,hy-1,x+1,hy-1),GOLD)
    return im

def aureole(t):
    """A black sky, a nearly edge-on gas disk and two lensed views of its far side."""
    p=t*tau/N
    # Use a narrow field of view and a slow, shallow change in inclination.
    roll=-.054+.036*sin(p)
    inc=.102+.041*cos(p)
    x=X*cos(roll)+(Y-.58)*sin(roll)
    y=(Y-.58)*cos(roll)-X*sin(roll)
    r=np.hypot(x,y)
    a=np.arctan2(y,x)
    ux=abs(x)
    bend=10.78
    edge=r-bend
    def gauss(v,w):
        return np.exp(-(v/w)**2)
    def filament(q,angle):
        # Periodic lanes slip past each other without a cut at frame 30.
        f=.72+.23*np.cos(5*angle-2*p+q*1.63)
        f+=.16*np.cos(9*angle-3*p+q*2.38+.32*np.sin(4*angle-p))
        f+=.18*np.sin(7.8*q+1.1*np.sin(angle*3-p)+.51*np.cos(6*angle-3*p))
        f+=.095*np.sin(15.2*q+9*angle-5*p)+.06*GRAIN
        return np.maximum(.08,f)
    # Rays grazing the shadow form a narrow photon ring. The upper image
    # broadens into sweeping wings as it rejoins the plane of the disk.
    top=step(1.4,-1.4,y)
    gap=.88+.31*top
    width=.46+top*(1.81+4.4*inc)
    wing=np.maximum(0,ux-8)
    q=(edge-gap)/(width+.18*wing)
    arc=filament(q*1.43,a)
    # Clumps travel along the higher-order image as well as the direct disk.
    for i in range(3):
        phase=a-p+i*tau/3-.21*q
        arc+=1.6*np.exp(14*(np.cos(phase)-1))*gauss(q-.53,.5)
    boost=1-.23*x/(r+.1)
    light=gauss(edge,.232)*1.72
    light+=step(-.03,.32,q)*np.exp(-np.maximum(0,q)*1.46)*arc*boost*(1.88+.04*top)
    light+=gauss(q-.42,.16)*(.7+.41*np.sin(5*a-p))*boost
    light+=gauss(q-1.32,.17)*.23*arc+gauss(q-1.65,.12)*.10
    light+=.048*gauss(edge-.9,3.7)
    light*=step(-.45,-.09,edge)*step(24,12,ux)
    # Near side. Map narrow spiral bands onto an inclined ellipse, retaining
    # both foreshortening and the dark lane just below the primary image.
    h=y+1.06
    radial=np.hypot(x,h/inc)
    az=np.arctan2(h/inc,x)
    side=step(-.15,.28,h)
    visible=np.maximum(side,step(11.2,15,ux))
    disk=step(11.7,13.4,radial)*step(39,21,radial)*visible
    lanes=filament((radial-11)*.63,az)
    lanes+=.35*np.sin(.97*radial-4*az+2*p)
    lanes+=.25*np.cos(1.74*radial-3*az+3*p)
    for j in range(6):
        ring=14.8+3.13*j
        phase=az-(2 if j<2 else 1)*p+j*2.34+.12*(radial-ring)
        lanes+=1.84*np.exp(10*(np.cos(phase)-1))*gauss(radial-ring,1.15)
    direct=disk*(.33+.72*np.maximum(0,lanes))*(1-.19*x/(radial+.1))
    direct+=gauss(radial-13.7,1)*visible*1.52
    direct+=.58*gauss(h,.36)*step(38,14,ux)*step(9,19,ux)
    light+=direct
    # Thin slivers of incandescent gas on the receding and approaching limbs.
    for i in (-1,1):
        z=abs(x-i*(17+3.4*sin(p+i)))
        light+=.79*np.exp(-z/7.8-abs(h-.22)/.72)*(.74+.23*cos(2*p+i))
    # Analytic glow is tightly limited so empty space remains true black.
    glow=gauss(h,2.5)*step(38,18,ux)*(.043+.052*step(7,14,ux))
    glow+=.048*gauss(edge-1.7,3.0)
    glow+=.045*gauss(h,4.6)*gauss(ux-16,6.7)
    # Project the brightest knots along the foreground arc and over the rim.
    for j in (0,1):
        angle=p+pi*j
        kx,ky=28.5*cos(angle),28.5*inc*sin(angle)
        light+=2.2*gauss(x-kx,2.35)*gauss(h-ky,.79)*step(-.16,.35,sin(angle))
    light+=.56*gauss(q-.57,.31)*np.maximum(0,np.cos(4*a-3*p))**6
    energy=np.maximum(0,light+glow-.016)*step(36,32,ux)
    c=ramp(energy,(0,'000000'),(.065,'361909'),(.19,'81411c'),(.4,'ce712b'),
           (.73,'ffb155'),(1.03,'ffdc9b'),(1.46,'fff3c8'),(2.12,'fffefa'))
    return bitmap(c.reshape(H,S,W,S,3).mean(axis=(1,3)))

RUNNERS=[
 ('aureole','금빛 블랙홀','Golden Halo',aureole,0,'#ffdc9b'),
 ('event-horizon','블랙홀','Event Horizon',horizon,0,'#ffb776'),
 ('cloud-whale','하늘을 나는 고래','Cloud Whale',whale,6,'#9adfff'),
 ('planet-fishing','외계인의 지구 낚시','Planet Fishing',fish,0,'#b9f885')
]
def archive(file,parts):
    with zipfile.ZipFile(file,'w') as z:
        for name,data in parts.items():
            z.writestr(zipfile.ZipInfo(name),data,compress_type=zipfile.ZIP_DEFLATED)
def png(im):
    buffer=io.BytesIO()
    im.save(buffer,format='PNG',compress_level=9)
    return buffer.getvalue()
def animation(dest,seq):
    seq[0].save(dest,format='PNG',save_all=True,append_images=seq[1:],loop=0,duration=125,blend=0,disposal=0)
def export():
    (ROOT/'gallery').mkdir(exist_ok=True)
    for slug,ko,en,fn,offset,_ in RUNNERS:
        seq=[fn((t+offset)%N) for t in range(N)]
        assert len(set(f.tobytes() for f in seq))==N
        meta={'author':'Custom','type':'color','displayName':{'ko':ko,'en':en},'tags':[]}
        entries={'metadata.json':json.dumps(meta,indent=2,ensure_ascii=False).encode()}
        entries.update({f'frames/{slug}-frame-{i}.png':png(img) for i,img in enumerate(seq)})
        folder=ROOT/('runcat-'+slug)
        folder.mkdir(exist_ok=True)
        dest=folder/(slug+'.zip')
        archive(dest,entries)
        sheet=Image.new('RGBA',(W*N,H))
        for i,frame in enumerate(seq):
            sheet.paste(frame,(i*W,0))
        (ROOT/'gallery'/(slug+'.png')).write_bytes(png(sheet))
        animation(folder/(slug+'-preview.png'),[img.resize((432,216),0) for img in seq])
        print(ko,dest.stat().st_size,'bytes')

if __name__=='__main__':
    export()
