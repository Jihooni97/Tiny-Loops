"""Tiny Loops • Eclipse. Rebuild with Python 3.10+, numpy and Pillow."""
import io
import json
import math
import zipfile
from pathlib import Path
from functools import lru_cache
import numpy as np
from PIL import Image,ImageDraw

ROOT=Path(__file__).resolve().parent
W,H,S,N=72,36,6,30
Y,X=np.mgrid[:H*S,:W*S].astype(np.float32)/S+.5/S
X-=36
Y-=15
R=np.hypot(X,Y)
A=np.arctan2(Y,X)
pi=math.pi
tau=2*pi

@lru_cache(None)
def rgb(c):
    return np.array(list(bytes.fromhex(c)),np.float32)
def sat(x):
    return np.clip(x,0,1)
def smooth(a,b,v):
    w=sat((v-a)/(b-a))
    return w*w*(3-2*w)
def mix(a,b,f):
    return a+(b-a)*np.asarray(f)[...,None]
def tint(c,w):
    return rgb(c)*np.asarray(w)[...,None]
def avg(a):
    return a.reshape(H,S,W,S,3).mean(axis=(1,3))
def ramp(v,*stops):
    cur=rgb(stops[0][1])
    for (a,_),(b,c) in zip(stops,stops[1:]):
        cur=mix(cur,rgb(c),sat((v-a)/(b-a)))
    return cur
def noise(seed,step):
    rng=np.random.default_rng(seed)
    grid=rng.normal(0,1,(math.ceil(H/step)+2,math.ceil(W/step)+2)).astype(np.float32)
    xx=(X+36)/step
    yy=(Y+15)/step
    x=xx.astype(int)
    y=yy.astype(int)
    u=smooth(0,1,xx-x)
    v=smooth(0,1,yy-y)
    return (1-v)*((1-u)*grid[y,x]+u*grid[y,x+1])+v*((1-u)*grid[y+1,x]+u*grid[y+1,x+1])
GRAIN=noise(41,.32)
ROCK=noise(35,1.05)
CLOUD=noise(19,3.6)
DUST=noise(3,8)
def moon_map():
    # Orthographic albedo, lava plains, highlands, craters and ejecta.
    x=X+.35*ROCK+.21*GRAIN
    y=Y+.28*CLOUD+.33*GRAIN
    m=np.zeros_like(X)
    for u,v,rx,ry,sl in [
        (-7.8,-.9,2.4,4,.18),(-4.5,-4.7,3.4,2.9,-.1),(-.8,-3.7,1.5,1,-.4),
        (-4.5,-.9,3.5,1.4,.24),(-5.6,1.1,1.85,2.8,-.55),(-3.8,2.8,2.2,1,-.2),
        (-2.4,-8,4.6,.74,.05),(2.7,-3.9,2.5,2.3,-.2),(4.4,-1.4,2.35,1.9,.2),
        (6.3,1.6,1.15,1.4,.3),(8.3,-3.6,1.3,1.2,0),(8.1,.2,1.6,2,-.28),
        (-8.9,3.8,1.15,1.5,-.1),(.2,.3,1.8,.7,-.28)]:
        r=np.hypot((x-u+sl*(y-v))/rx,(y-v)/ry)
        m=np.maximum(m,smooth(1.14,.80,r))
    shade=.95-.39*m+.083*ROCK+.10*GRAIN+.052*CLOUD
    for u,v,r in [(-2,6.7,.82),(-3.8,-1.5,.72),(-6.6,-2.6,.39),(2,3.2,.51),(3.1,7.3,.36),(-3.4,4,.44),(1,-6,.58),(-5.4,5.4,.4),(6.8,4,.52),(-.7,1.2,.23)]:
        dist=np.hypot(X-u,Y-v)/r
        ang=np.arctan2(Y-v,X-u)
        shade+=.28*np.exp(-((dist-1)/.34)**2)-.30*np.exp(-dist**2*2)
        shade+=.24*(np.maximum(0,np.sin(ang*9+np.sin(ang*7)))**8)*np.exp(-.23*dist)
    return np.clip(shade,.33,1.17)
MAP=moon_map()

def sky(solar,e,phase):
    h=(Y+15)/30
    v=R/30
    if solar:
        noon=ramp(h,(0,'1d1035'),(.45,'632648'),(.79,'e85230'),(1,'ffbb4e'))
        dark=ramp(h,(0,'03041a'),(.58,'101336'),(.84,'55304b'),(1,'fd8246'))
        c=mix(noon,dark,e)
        c+=tint('ff7935',(.72-.58*e)*np.maximum(0,1-v)**1.65)
        c+=tint('e17562',(.07+.04*h)*DUST+.018*CLOUD)
    else:
        blue=ramp(h,(0,'04061f'),(.47,'162458'),(.80,'36468e'),(1,'628dc9'))
        red=ramp(h,(0,'06051d'),(.45,'231138'),(.74,'582358'),(1,'ed665c'))
        c=mix(blue,red,e)
        c+=tint('8578eb',(.14*DUST+.045*CLOUD+.018*ROCK)*(.55+.45*h))
        c+=tint('759eff',np.exp(-(R/16)**2)*.26*(1-e))
    # Narrow, wind-sheared banks of cloud near the horizon.
    for i in (0,1,2):
        y0=8.3+i*2.9+.55*np.sin(.19*X+i)+.6*DUST
        strength=sat(.48+.48*np.cos(.29*X+i+.3*math.sin(phase))+.25*CLOUD)
        c+=tint('ff9564' if solar else 'bf86dc',.25*strength*np.exp(-((Y-y0)/.53)**2))
    return np.maximum(c,0)

def stars(solar,e,phase):
    # Pinpoints stay locked to the native pixel grid.
    rng=np.random.default_rng(781 if solar else 312)
    field=np.zeros((H,W,3),np.float32)
    bright=.15+.85*e if solar else 1
    for i in range(105):
        x,y=rng.integers(0,72),rng.integers(0,26)
        w=rng.uniform(.08,.55)*(.76+.24*math.cos(phase*rng.integers(1,4)+i))
        field[y,x]+=rgb('ffdcba' if solar else 'b4dcff')*w*bright
    points=([(6,12),(18,4),(56,9),(66,5),(16,18),(62,19)] if solar else
            [(4,5),(13,14),(20,3),(54,6),(62,17),(68,8),(9,20)])
    for i,(x,y) in enumerate(points):
        k=.5+.5*math.cos(phase*(1+i%2)+i*2.14)
        field[y,x]+=rgb('fffbe6')*(.45+.72*k)*bright
        for u,v in [(0,1),(0,-1),(1,0),(-1,0)]:
            field[y+v,x+u]+=rgb('ffd27a' if solar else '8cc7ff')*.64*k**3*bright
    return np.repeat(np.repeat(field,S,0),S,1)

def solar_eclipse(t,clear=False):
    phase=t*tau/N
    # Hold totality. Accelerate through the long partial phases.
    travel=[0,.15,.33,.61,1.02,1.85,3.25,5.45,8.35,11.85,15.65,19.5,23.3,27.3,31.2,35.2]
    offset=travel[abs(t)]*(-1 if t<0 else 1)
    theta=-.49
    u,v=math.cos(theta),math.sin(theta)
    mx,my=offset*u,offset*v
    sun=10.92
    lunar=11.73
    edge=R-sun
    r=np.hypot(X-mx,Y-my)
    ma=np.arctan2(Y-my,X-mx)
    limb=r-lunar+.07*np.sin(27*ma)+.045*np.sin(41*ma+1)
    e=1-smooth(.35,15.5,abs(offset))
    skybox=sky(True,e,phase)+stars(True,e,phase)
    # Streamers wind out of the corona. The longest two extend equatorially.
    rad=np.maximum(edge,0)
    a=A+.008*rad*np.sin(5*A)+.016*np.sin(phase+3*A)
    streamer=.50+.27*np.cos(a*2+.19)+.12*np.sin(a*7)+.12*np.sin(a*13)
    fine=.49+.18*np.sin(a*51)+.17*np.sin(a*87+1.2)+.12*np.cos(a*129+.13*rad)
    falloff=np.exp(-rad/(1.25+6.4*streamer))
    corona=e*fine*(.38+.69*streamer)*falloff
    aura=tint('ffe4be',corona)
    for ang,length,width in [(.08,12,.077),(-.21,7,.06),(2.88,10,.09),(-2.99,8,.06),
                            (-.72,6,.05),(.56,9,.04),(2.56,6,.055),(-2.41,7,.045)]:
        ray=np.exp((np.cos(a-ang)-1)/width**2-rad/length)
        aura+=tint('fff1d7',.53*ray*e)
    # Daylight hides the pearly K-corona, revealing the solar limb.
    aura+=tint('ff6914',(.77-.6*e)*np.exp(-rad/3.6))
    aura+=tint('ff9826',(.41+.16*np.sin(39*a))*np.exp(-rad/1.3))
    aura+=tint('ff4423',.51*np.exp(-((rad-.5)/.72)**2))
    aura+=tint('fff6ef',e*1.66*np.exp(-((rad-.88)/.98)**2))
    for i,ang in enumerate([-2.4,-1.1,.45,1.96,2.75]):
        w=.5+.35*math.sin(phase*2+i)
        d=np.hypot(X-11.7*math.cos(ang),Y-11.7*math.sin(ang))
        aura+=tint('ff4518',np.exp(-((d-1.36-w)/.46)**2)*1.13)
    photosphere=ramp(R/sun,(0,'fffcd0'),(.64,'fff388'),(.92,'ffba37'),(1,'ff8320'))
    photosphere+=tint('ffb73f',.05*GRAIN+.045*ROCK+.035*CLOUD)
    light=mix(aura,photosphere,smooth(.12,-.12,edge))
    # Faint earthshine on the near side of the Moon.
    disk=tint('11132e',(.41+.62*(r/lunar)**4)*(.7+.3*MAP))
    disk+=tint('ff7328',.27*np.exp(-np.abs(limb)/.4))
    solid=smooth(.09,-.09,limb)*smooth(17.8,11.55,R)
    skycover=np.maximum(solid,smooth(.12,-.12,edge))
    skybox*=1-smooth(8,0,rad)[...,None]
    obj=mix(light,disk,solid)
    # The last/first point of sunlight at the two inner contacts.
    for sign in (-1,1):
        strength=math.exp(-((t-sign*3.95)/1.09)**2)
        dx=X+sign*11.54*u
        dy=Y+sign*11.54*v
        dist=np.hypot(dx,dy)
        flare=2.8*np.exp(-dist**2/3.8)+.95*np.exp(-dist**2/23)
        flare+=2.04*np.exp(-abs(dy)*3.0-abs(dx)/8.9)
        flare+=1.72*np.exp(-abs(dx)*3.2-abs(dy)/4.6)
        flare+=1.27*np.exp(-abs(dx+dy)*2.2-dist/4.2)
        obj+=tint('fff1cd',flare*strength)
    return compose(obj,skybox,skycover,clear,True,e,phase)

def lunar_eclipse(t,clear=False):
    phase=t*tau/N
    radius=12.15
    # Projected umbra and penumbra move over the stationary lunar terrain.
    travel=[0,2.4,5.1,8,11.2,14.6,17.9,21.3,24.6,27.8,31.1,34.4,37.8,41.3,45,48.7]
    q=travel[abs(t)]*(-1 if t<0 else 1)
    u,v=math.cos(.39),math.sin(.39)
    depth=29.4-np.hypot(X-u*q+v*8,Y-v*q-u*8)
    shade=smooth(-4.1,1.8,depth)
    e=float(np.mean(shade[R<radius]))
    skybox=sky(False,e,phase)+stars(False,e,phase)
    # Light refracted through the Earth's atmosphere near the shadow boundary.
    bronze=ramp(depth,(-3,'b9432a'),(0,'ffb470'),(4,'ff8343'),(10,'fd542a'),
                (18,'d42d24'),(29,'951b32'))
    ice=ramp(depth,(-10,'e7f6ff'),(-5,'e5f6ff'),(-2.4,'99dfff'),(.3,'5278b7'))
    color=mix(ice,bronze,shade)
    diffuse=.66+.39*np.sqrt(sat(1-(R/radius)**2))
    albedo=(MAP-.03)*diffuse
    moon=color*albedo[...,None]*1.11
    moon+=mix(rgb('9fdfff'),rgb('ff8950'),shade)*np.exp(-abs(R-radius)[...,None]/.46)*.77
    moon+=tint('ffb563',.50*np.exp(-((depth-2.6)/1.6)**2))
    disk=smooth(.12,-.12,R-radius)
    rad=np.maximum(R-radius,0)
    rimscale=radius/np.maximum(R,radius)
    halo_depth=29.4-np.hypot(X*rimscale-u*q+v*8,Y*rimscale-v*q-u*8)
    aura=mix(rgb('78b5ff'),rgb('ff532e'),smooth(-4.1,1.8,halo_depth))
    light=aura*(.51*np.exp(-rad/1.48)+.18*np.exp(-rad/5.3))[...,None]
    obj=mix(light,moon,disk)
    return compose(obj,skybox,disk,clear,False,e,phase)

def compose(obj,skybox,disk,clear,solar,e,phase):
    if clear:
        # Premultiplied sampling keeps the halo soft on either menu bar color.
        # Anchor the rim with a subpixel dark outline against white menu bars.
        rim=smooth(12,13.4,R)*smooth(15.3,13.4,R)
        power=sat(np.max(obj,axis=2)/255+.35*rim)
        opacity=np.maximum(disk,power)*smooth(36,28,abs(X))*smooth(18,14,abs(Y-3))
        coverage=opacity.reshape(H,S,W,S).mean(axis=(1,3))
        pix=avg(np.clip(obj,0,255)*smooth(36,28,abs(X))[...,None]*smooth(18,14,abs(Y-3))[...,None])
        pix=pix/np.maximum(.0001,coverage[...,None])
        rgba=np.clip(np.dstack([pix,coverage*255])+.5,0,255).astype('uint8')
        rgba[rgba[:,:,3]==0]=0
        return Image.fromarray(rgba)
    img=avg(np.clip(obj+skybox*(1-disk[...,None]),0,255))
    return landscape(img,solar,e,phase)

def landscape(buf,solar,e,phase):
    # Hard pixel ridgelines, snow on the sunward faces and a narrow lake.
    moonlight=mix(rgb('8edcff'),rgb('ff855d'),e)
    if solar:
        sky=mix(rgb('ffba3a'),rgb('ff693b'),e)
        far=mix(rgb('9f2932'),rgb('572039'),e)
        near=rgb('341530')
        lake=rgb('33122a')
        snow=mix(rgb('ffb14b'),rgb('e76e53'),e)
        black=rgb('100c21')
    else:
        sky=moonlight
        far=mix(rgb('343882'),rgb('65244e'),e)
        near=mix(rgb('1b2054'),rgb('35204c'),e)
        lake=rgb('101336')
        snow=sky
        black=rgb('060920')
    rng=np.random.default_rng(51 if solar else 119)
    def ridge(points,base,detail):
        heights=np.interp(np.arange(W),*zip(*points))
        heights=np.rint(heights+rng.uniform(-.68,.68,W)).astype(int)
        for x,y in enumerate(heights):
            slope=(heights[min(71,x+1)]-heights[max(0,x-1)])*(1 if x<36 else -1)
            buf[y:,x]=base*(1+min(1,max(-1,slope))*.21)
            if detail and y<27:
                n=max(0,round(.46*(27-y)+rng.random()*.9))
                for j in range(n):
                    w=(1-j/(n+.2))*(.83 if slope>0 else .34)*rng.uniform(.6,1.25)
                    buf[y+j,x]=mix(base,snow,w)
            elif not detail:
                buf[y,x]=mix(base,sky,.22+.08*math.sin(.66*x))
    ridge([(0,23),(6,20),(14,26),(21,23),(28,28),(34,29),(40,29),(51,24),(55,26),(64,20),(71,23)],far,False)
    ridge([(0,22),(5,24),(11,18 if not solar else 21),(15,22),(18,24),(21,23),(26,28),(32,30),
           (38,30),(47,28),(54,22),(57,24),(62,19 if not solar else 21),(66,24),(71,21)],near,True)
    for y in range(30,H):
        for x in range(W):
            xx=x-35.5
            v=.5+.5*math.sin(y*17+phase*2+xx*.9+.55*math.sin(phase+x))
            glint=math.exp(-((xx+1.3*math.cos(y*7+phase*2))/(5+(y-30)*.8))**2)
            light=(.13+.75*glint)*(.34+.66*v)+.07*rng.random()
            if abs(xx)<5 and y%2==0: light+=.35*v
            buf[y,x]=mix(lake,sky,light)
    out=Image.fromarray(np.uint8(np.clip(buf+.5,0,255))).convert('RGBA')
    d=ImageDraw.Draw(out)
    for side in (0,1):
        color=tuple(int(x) for x in black)
        for i in range(30):
            x=71-i if side else i
            h=round(26+i*.35+1.2*math.sin(i*.49+side))
            d.line((x,h,x,H),color)
            if i%3==1 and i<23:
                height=round((1-i/30)*rng.integers(4,11))
                d.line((x,h-height,x,h),color)
                for j in range(2,height):
                    width=int(j*.3+.43-.63*(j%3==1))
                    d.line((x-width,h-height+j,x+width,h-height+j),color)
    return out

RUNNERS=[
    ('diamond-ring','개기일식','Diamond Ring',solar_eclipse,False),
    ('blood-moon','개기월식','Blood Moon',lunar_eclipse,False),
    ('diamond-ring-clear','개기일식 · 투명','Diamond Ring · Clear',solar_eclipse,True),
    ('blood-moon-clear','개기월식 · 투명','Blood Moon · Clear',lunar_eclipse,True)
]

def archive(dest,files):
    with zipfile.ZipFile(dest,'w') as z:
        for path,content in files.items():
            z.writestr(zipfile.ZipInfo(path),content,compress_type=zipfile.ZIP_DEFLATED)

def still(f):
    buf=io.BytesIO()
    f.save(buf,format='PNG',compress_level=9)
    return buf.getvalue()

def animation(path,frames):
    frames[0].save(path,format='PNG',save_all=True,append_images=frames[1:],
                   duration=125,loop=0,blend=0,disposal=0)

def export():
    (ROOT/'gallery').mkdir(exist_ok=True)
    for slug,ko,en,draw,clear in RUNNERS:
        # The poster frame falls at the first diamond, just before totality.
        frames=[draw((i+11)%N-15,clear) for i in range(N)]
        assert len(set(img.tobytes() for img in frames))==N
        meta={'author':'Custom','displayName':{'ko':ko,'en':en},'type':'color','tags':[]}
        files={'metadata.json':json.dumps(meta,ensure_ascii=False,indent=2).encode()}
        for i,f in enumerate(frames):
            files[f'frames/{slug}-frame-{i}.png']=still(f)
        folder=ROOT/('runcat-'+slug)
        folder.mkdir(exist_ok=True)
        dest=folder/(slug+'.zip')
        archive(dest,files)
        sheet=Image.new('RGBA',(N*W,H))
        for i,frame in enumerate(frames):
            sheet.paste(frame,(i*W,0))
        (ROOT/'gallery'/(slug+'.png')).write_bytes(still(sheet))
        animation(folder/(slug+'-preview.png'),[f.resize((432,216),0) for f in frames])

if __name__=='__main__':
    export()
