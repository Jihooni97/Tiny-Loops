"""Tiny Loops Vol. 2 | python3 make_vol2.py (Pillow 10+)."""
import io, math, json, random, zipfile
from pathlib import Path
from math import sin, cos, pi, tau
from PIL import Image, ImageDraw, ImageFilter
ROOT = Path(__file__).resolve().parent
SIZE = (72,36)
INK = '#19132f'
WHITE = '#fffdf0'
PINK = '#ff729a'
PEACH = '#ffb5ae'
MINT = '#60ffe1'
YELLOW = '#ffe365'
def blank(size=SIZE):
    return Image.new('RGBA',size)
def ink(im, shade=INK):
    edge = Image.new('RGBA',im.size,shade)
    alpha = im.getchannel('A')
    # The extra pixel on diagonals keeps the silhouette readable on bright bars.
    edge.putalpha(alpha.filter(ImageFilter.MaxFilter(3)))
    return Image.alpha_composite(edge,im)
def put(dst,im,x=0,y=0):
    dst.alpha_composite(im,(round(x),round(y)))
def rgb(s):
    return bytes.fromhex(s.strip('#'))
def blend(a,b,w):
    return tuple(round(x+(y-x)*max(0,min(1,w))) for x,y in zip(rgb(a),rgb(b)))
def star(d,x,y,r,c):
    x,y=round(x),round(y)
    d.line((x-r,y,x+r,y),c)
    d.line((x,y-r,x,y+r),c)
    if r>=3: d.rectangle((x-1,y-1,x+1,y+1),c)
    d.point((x,y),'white')
def heart(d,x,y,c):
    for j,line in enumerate(('0110110','1111111','1111111','0111110','0011100','0001000')):
        for i,k in enumerate(line):
            if k=='1':d.point((x+i-3,y+j),c)
    d.point((x-2,y+1),WHITE)
def cheek(d,x,y):
    d.rectangle((x-1,y,x+1,y+1),PINK)

def beatcat(t):
    """An ivory kitten with lilac headphones. Four beats, two side leans."""
    a=t*tau/30
    out=blank()
    d=ImageDraw.Draw(out)
    violet,shade,light='#a78aff','#6245c4','#e7d7ff'
    for i in range(4):
        for side in (-1,1):
            x=35+side*(21+i*4)
            h=round((6-i)*(.55+.32*sin(4*a-i*.94+side*.55)+.13*cos(7*a+i)))
            for j in range(max(1,h)):
                y=27-j*3
                d.rectangle((x,y,x+2,y+1),[MINT,MINT,'#50cafc',violet,PINK,YELLOW][j])
    for i in range(2):
        f=(t+15*i+4)%30
        x=7+55*i+round(sin(a+pi*i)*2)
        y=round(13-10*f/30)
        if f<23:
            d.ellipse((x-3,y+4,x,y+6),YELLOW)
            d.rectangle((x-1,y,x,y+5),YELLOW)
            d.line((x,y,x+3,y+1),YELLOW,2)
        else: star(d,x,y+2,min(f-22,30-f,3),PEACH)
    # Band behind the ears.
    im=blank()
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((19,2,52,26),11,outline=shade,width=4)
    d.rounded_rectangle((19,2,52,26),11,outline=light,width=1)
    d.rounded_rectangle((21,4,50,24),9,outline=violet,width=1)
    d.line((28,3,39,3),WHITE)
    x=round(1.6*sin(2*a))
    y=round(1.4*(1-cos(4*a)))
    # Head, ears, markings.
    for left in (True,False):
        def poly(points,color):
            d.polygon([(u if left else 71-u,v) for u,v in points],color)
        poly([(22,16),(23,5),(25,5),(33,12),(33,16)],INK)
        poly([(23,16),(24,6),(25,6),(32,13),(32,16)],WHITE)
        poly([(25,14),(25,9),(30,14)],PEACH)
    d.rounded_rectangle((21,10,50,30),9,'#e2cdea')
    d.rounded_rectangle((21,10,50,28),8,WHITE)
    d.rectangle((25,13,46,15),WHITE)
    for i in [31,35,39]:
        d.rectangle((i,10,i+1,12+(i==35)), '#ffbc78')
    for i in (29,40):
        if t in [7,8,9,21,22]:d.line((i-1,20,i,21,i+2,21,i+3,20),INK)
        else:
            d.rounded_rectangle((i,18,i+2,21),1,INK)
            d.point((i+1,18),'white')
    cheek(d,27,23);cheek(d,44,23)
    d.line((32,22,33,23,34,23,35,22,36,22,37,23,38,23,39,22),INK)
    d.line((35,21,36,21),'#aa586f')
    for k in range(2):
        u=16+32*k
        d.rounded_rectangle((u,14,u+7,26),3,INK)
        d.rounded_rectangle((u+1,15,u+6,25),2,shade)
        d.rounded_rectangle((u+1,15,u+6,22),2,violet)
        d.rectangle((u+2,16,u+4,16),light)
        star(d,u+3+k,20,2,WHITE)
    put(out,ink(im),x,y)
    return out

def kickflip(t):
    """A floppy-eared skater crouches, jumps, flips the deck and lands."""
    a=t*tau/30
    out=blank()
    d=ImageDraw.Draw(out)
    step=max(0,min(1,(t-7)/14))
    jump=sin(pi*step)
    squat={5:1,6:2,7:2,21:2,22:2,23:1}.get(t,0)
    x=round(3*sin(a-.8))
    for i in range(5):
        sx=(19-3*t+i*14)%70
        d.line((sx,34-i%2,min(71,sx+2+i%4),34-i%2), '#9c91cc')
    for i in range(3):
        sx=round(12+4*cos(a*5+i))
        sy=22+i*3-round(6*jump)
        d.line((sx-6,sy,sx,sy),['#67ffe1','#a899ff','#ffabdd'][i])
    if t in (20,21,22,23,24):
        for k in (-1,1):
            star(d,36+k*(17+(t-20)*2),29-(t-20),min(2,25-t),YELLOW)
    if jump>.1:
        star(d,59,12,round(3*jump),YELLOW)
        star(d,65,19,round(2*jump),MINT)
    # Rotation about the board's long axis. Wheels disappear behind the edge.
    board=blank()
    d=ImageDraw.Draw(board)
    tilt=cos(tau*step)
    by=27-round(2*jump)
    for u in (27,45):
        cy=by+round(3*tilt)
        d.ellipse((u-2,cy-2,u+2,cy+2),INK)
        d.rectangle((u-1,cy-1,u+1,cy+1),'#8065d9')
        d.point((u+(t%3)-1,cy),WHITE)
    h=round(abs(tilt)*2)
    d.rounded_rectangle((20,by-h,52,by+h),h,'#ff518d' if tilt>0 else '#5dfed6')
    d.line((20,by-h-1,22,by-h,50,by-h,52,by-h-1),YELLOW if tilt>0 else WHITE)
    if tilt>0:
        d.line((22,by+h,50,by+h),'#c53971')
    else:
        for u in (25,32,39,46):d.line((u,by-h,u+2,by+h),'#2986b8',2)
    put(out,ink(board),x)
    # The jacket compresses while the feet stay planted.
    b=blank()
    d=ImageDraw.Draw(b)
    foot=24-round(6*jump)
    sy=foot-5+squat
    d.ellipse((23,sy-1,28,sy+4),WHITE)
    d.rounded_rectangle((27,sy-4,42,foot-1),3,'#008f91')
    d.rounded_rectangle((27,sy-4,42,foot-3),3,'#36efc2')
    d.line((28,sy+1,35,sy+1),'#aaffde')
    for u in [28-round(2*jump),39+round(2*jump)]:
        d.rounded_rectangle((u,foot-2,u+6,foot),1,WHITE)
    d.rounded_rectangle((38,sy-1,46,sy+2),2,'#00bd9c')
    d.rounded_rectangle((43,sy-1,47,sy+1),1,WHITE)
    for i in range(14):
        yy=round(sy-4+1.6*sin(i*.5-4*a)-jump*i*.21)
        d.line((30-i,yy,30-i,yy+2),'#ff4663')
    # Ears trail back in the airflow.
    ey=sy-10+round(2*jump)
    behind=blank()
    e=ImageDraw.Draw(behind)
    for i in range(17):
        yy=round(ey-1-(i/16)*(5+sin(3*a-.12*i)-5.8*jump))
        yy=max(3,yy)
        u=37-i
        e.line((u,yy-1,u,yy+2),WHITE,1)
        if 3<=i<=14:e.line((u,yy,u,yy+1),PINK)
    e.point((20,yy),WHITE)
    put(b,behind)
    d.rounded_rectangle((29,ey,48,ey+9),4,'#ead8ff')
    d.rounded_rectangle((29,ey,48,ey+8),4,WHITE)
    d.line((40,ey+3,40,ey+5),INK,2)
    d.line((46,ey+4,46,ey+5),INK)
    d.point((44,ey+6),INK)
    cheek(d,37,ey+6)
    end=round(ey+2+1.1*cos(4*a)+2*jump)
    d.line((30,ey+1,18,end-1),INK,5)
    d.line((32,ey+2,18,end),WHITE,4)
    d.line((30,ey+2,20,end),PINK,2)
    d.line((30,sy-1,41,sy-1),'#ff3556',2)
    d.rectangle((30,sy-2,35,sy-2),'#ff8e8c')
    put(out,ink(b),x)
    return out

def matcha(t):
    """A seal peeks out of a matcha cup and blows a little heart."""
    a=t*tau/30
    out=blank()
    d=ImageDraw.Draw(out)
    for i in range(2):
        x=12+i*47
        star(d,x,17+sin(a+pi*i)*5,round(2+cos(2*a+i)),YELLOW)
        star(d,x+5-i*10,24+cos(a+i)*3,1,WHITE)
    f=(t+5)%30
    if f<19:
        x=51+round(f*.5+sin(a*3))
        if f<16:heart(d,x,13-round(f*.73),'#ff4972')
        else:star(d,x,5,19-f,PEACH)
    cup=blank()
    d=ImageDraw.Draw(cup)
    d.rounded_rectangle((43,16,58,28),5,'#b7e590')
    d.rounded_rectangle((46,19,55,25),3,(0,0,0,0))
    d.line((50,17,55,17),WHITE)
    d.rounded_rectangle((18,14,50,33),8,'#608e42')
    d.rectangle((18,16,50,23),'#a1d96c')
    d.rounded_rectangle((19,15,48,31),7,'#bcef74')
    d.rectangle((19,19,46,24),'#bcef74')
    d.ellipse((18,12,50,20),'#f8ffe0')
    d.ellipse((20,14,48,19),'#61953c')
    d.line((21,22,21,25),'#f7ffcd',2)
    d.rectangle((25,30,42,30),'#89bb52')
    heart(d,34,23,'#327547')
    # Rise, blink and submerge back into the foam.
    dip=(.5-.5*cos(a))**3
    sy=3+round(16*dip)
    seal=blank()
    s=ImageDraw.Draw(seal)
    cx=34+round(sin(a)*2)
    s.rounded_rectangle((cx-10,sy,cx+10,sy+16),8,'#f1e1d3')
    s.rounded_rectangle((cx-10,sy,cx+10,sy+14),8,WHITE)
    for k in [-1,1]:
        x=cx+k*5
        if t in [4,5,23,24]:
            s.line((x-1,sy+7,x,sy+6,x+2,sy+7),INK)
        else:
            s.rectangle((x-1,sy+5,x,sy+7),INK)
        cheek(s,cx+k*7,sy+9)
        s.line((cx+8*k,sy+8,cx+12*k,sy+7),'#84676a')
        s.line((cx+9*k,sy+10,cx+12*k,sy+11),'#84676a')
    s.ellipse((cx-4,sy+7,cx+4,sy+12),'#ffe4c5')
    s.line((cx-1,sy+7,cx+1,sy+7),INK)
    s.line((cx,sy+8,cx,sy+9),INK)
    s.line((cx-2,sy+9,cx-1,sy+10,cx,sy+9,cx+1,sy+10,cx+2,sy+9),INK)
    top=ink(seal,'#462e38')
    put(cup,top.crop((0,0,72,17)))
    for i in range(9):
        x=21+i*3
        y=17+round(sin(3*a+i)*1.1)
        d.ellipse((x-1,y-1,x+2,y+1),'#ffffde')
    for k in [-1,1]:
        x=34+k*9
        y=15+round(dip*2)+round(sin(2*a+k))
        d.rounded_rectangle((x-3,y,x+3,y+4),2,'#614049')
        d.rounded_rectangle((x-2,y,x+2,y+3),1,WHITE)
    put(out,ink(cup),0,0)
    d=ImageDraw.Draw(out)
    if 9<=t<=21:
        for i in range(4):
            u=(t-9+i*3)%13
            x=21+(i%2)*24+(-1 if i%2==0 else 1)*round(u*.45)
            y=14-round(8*sin(u*pi/13))
            d.ellipse((x-1,y-1,x+1,y+1),'#b9ef65')
    return out

def pinkline(t):
    """Coastal expressway. The skyline, railing and lane markers wrap separately."""
    a=t*tau/30
    im=blank()
    d=ImageDraw.Draw(im)
    for y in range(36):
        col=(blend('#2f206e','#e75eab',y/10) if y<10 else
             blend('#ff77a1','#ffbe75',(y-10)/7) if y<17 else
             blend('#b855b3','#462682',(y-17)/6) if y<23 else
             blend('#160f39','#412467',(y-23)/12))
        d.line((0,y,71,y),col)
    for y in range(2,18):
        r=round((81-(y-11)**2)**.5)
        if y in (11,14,16): continue
        d.line((51-r,y,51+r,y),blend('#fffbc2','#ff9b4d',(y-1)/17))
    for x,y in [(7,6),(13,2),(25,4),(34,1),(65,4),(41,7),(68,1)]:
        d.point((x,y),blend('#b286e4',WHITE,.6+.4*sin(2*a+x)))
    star(d,18,4,1 if sin(2*a)>0 else 0,'#ffa8e4')
    for x,y,w in [(8,8,15),(46,9,10),(61,6,7),(21,11,13)]:
        for i in range(w):
            d.point(((x+i)%72,y),'#ffbb94')
    for j in range(7):
        x=(51+round(8*sin(j*3+a*2)))
        d.line((x-4,17+j,x+3,17+j),'#ffb48a')
    for layer in range(2):
        rng=random.Random(90+layer)
        period=30*(layer+1)
        heights=[rng.randrange(3,12) for _ in range(period//5)]
        for n in range(-1,period//5+16):
            x=n*5-t*(1+layer)
            if x < -5 or x>71: continue
            rng=random.Random(70+layer*200+n%len(heights))
            h=heights[n%len(heights)]
            h=min(h,3+layer+max(0,abs(x-49)-7)//2)
            col=['#9b478f','#372365'][layer]
            d.rectangle((x,18-h,x+3,18),col)
            if h>9:d.line((x+1,15-h,x+1,18-h),col)
            for dy in range(1,h,2):
                if rng.random()>.34:
                    d.point((x+rng.choice([1,2]),18-dy),rng.choice(['#ffb09e','#ffe69a','#a5a2ff']))
    # Roadside silhouettes pass the camera three times per loop.
    for k in range(3):
        x=(k*30-3*t)%90-9
        d.rectangle((x,19,x+1,23),'#180e33')
        if k==0:
            d.line((x-2,22,x,6,x+3,3,x+9,3),INK,2)
            d.line((x+4,4,x+9,4),WHITE)
    d.line((0,20,71,20),'#26154c',2)
    d.line((0,22,71,22),'#f777ac')
    for k in range(4):
        x=(30*k-8*t)%120-19
        d.line((x,34,x+16,34),'#e1a9f6')
        x=(30*k-4*t)%120-19
        d.line((x,26,x+10,26),'#6e4390')
    # Reflections, headlights and bodywork.
    car=blank()
    c=ImageDraw.Draw(car)
    c.ellipse((10,28,58,32),'#941d76')
    c.ellipse((19,29,52,31),'#fc4286')
    for i in range(15):
        c.line((56+i,24-i//6,56+i,25+i//6),(255,213,133,round(175*(1-i/14)**2)))
    for i in range(3):
        c.line((3+round(3*cos(a*5+i*2)),23+2*i,18,23+2*i),['#ff4274','#f74693','#8d33c9'][i])
    b=blank()
    c=ImageDraw.Draw(b)
    c.polygon([(14,22),(21,21),(27,16),(40,16),(48,21),(56,22),(59,25),(59,28),(14,28)],'#fe3c83')
    c.polygon([(23,21),(28,17),(39,17),(45,21)],'#281d4b')
    c.polygon([(35,18),(39,18),(44,21),(40,21)],'#6afef6')
    c.line((30,18,26,21),'#7057ce',2)
    c.line((33,17,33,21),'#ff527b')
    c.line((27,16,40,16),'#ffb8ac')
    c.line((14,22,53,22),'#ffa8a6')
    c.line((15,26,58,26),'#c21e66',2)
    c.line((15,28,59,28),'#ff6ac1')
    c.rectangle((12,19,19,20),'#ff6c98')
    c.rectangle((15,21,16,22),'#fc5094')
    c.rectangle((14,23,17,24),'#ff412f')
    c.line((14,23,17,23),'#fff595')
    c.line((31,23,34,23),INK)
    c.rectangle((54,23,58,24),'#fffde1')
    c.rectangle((54,26,57,26),INK)
    c.line((26,26,42,26),PEACH)
    put(car,ink(b),0,-int(t in [6,7,22]))
    c=ImageDraw.Draw(car)
    for x in [23,48]:
        c.ellipse((x-4,24,x+4,32),'#100d26')
        c.ellipse((x-2,26,x+2,30),'#8076ae')
        for j in range(3):
            angle=a*7+j*tau/3
            c.line((x,28,x+round(2*cos(angle)),28+round(2*sin(angle))),WHITE)
        c.point((x,28),INK)
    put(im,car,round(4*sin(a)))
    return im

def moonjelly(t):
    """A bioluminescent jellyfish with a pulsing bell and trailing ribbons."""
    a=t*tau/30
    out=blank()
    d=ImageDraw.Draw(out)
    for i,(x,y) in enumerate([(8,11),(16,26),(54,19),(61,6),(56,31),(10,35),(65,24),(18,15)]):
        f=(t+y)%30
        x+=round(2*sin(a*2+i))
        y=32-f
        if f in (0,29): continue
        if i in (1,3,6):
            star(d,x,y,round(1.4+1.25*cos(a*3+i)),['#ac92ff','#ff9adb',MINT][i%3])
        elif f<4 or f>25:d.point((x,y),MINT)
        else:
            r=1+i%2
            d.ellipse((x-r,y-r,x+r,y+r),outline='#6599fc')
            d.point((x-1,y-1),'#efffff')
    x=36+round(2*sin(a))
    y=16+round(2*sin(a*2-.7))
    pulse=.5+.5*cos(2*a)
    radius=round(15-3*pulse)
    h=round(10+2*pulse)
    im=blank()
    d=ImageDraw.Draw(im)
    for k in [-3,3,-1,1,-2,2,0]:
        length=min(31-y,[15,11,14,9][abs(k)]+round(1.4*sin(2*a+k-.9)))
        points=[]
        for j in range(length):
            sway=(1+j*.16)*sin(a*2-j*.52+k*.7)
            u=x+round(k*(radius-3)/3+sway+j*.14*cos(a-j*.21))
            v=y+2+j
            points.append((u,v))
        tone=['#ff92ea','#9f7dff','#74fff1','#56c4ff'][abs(k)]
        d.line(points,tone,2 if abs(k)!=1 else 1)
        for j,(u,v) in enumerate(points):
            if (j-t)%6==0:d.point((u,v),WHITE)
        u,v=points[-1]
        d.line((u,v,u+1,v),WHITE)
    d.ellipse((x-radius,y-3,x+radius,y+4),'#342797')
    for k in range(-3,4):
        cx=x+round(k*(radius-2)/3)
        d.ellipse((cx-2,y-1,cx+2,y+3+(k%2)),'#bc86ff')
        d.line((cx-1,y+3+(k%2),cx+1,y+3+(k%2)),'#ffc5f0')
    for dy in range(-h,2):
        w=round(radius*math.sqrt(1-((dy+.5)/(h+.1))**2)) if dy<0 else radius
        for dx in range(-w,w+1):
            f=1+dy/h
            col=blend('#39e2ff','#6657f2',f)
            if abs(dx)>=w-1 or dy<=-h+1:col=blend('#dcffff','#5ef7fe',f)
            elif abs(dx)>w-4:col=blend('#69ffff','#3290ff',f)
            elif dy==-2 or dy==-1:col=blend('#6467de','#e67ffa',pulse)
            if dy==0:col=rgb('#85eeff')
            if dy==1:col=rgb('#dbffff')
            d.point((x+dx,y+dy),tuple(col))
    d.line((x-7,y-h+4,x-4,y-h+2,x-2,y-h+2),WHITE,2)
    d.point((x-8,y-h+6),WHITE)
    d.rectangle((x+6,y-h+4,x+7,y-h+5),'#9bfff8')
    for i in [-5,5]:
        if t in [11,12]: d.line((x+i-1,y-4,x+i+1,y-4),INK)
        else:
            d.rectangle((x+i-1,y-6,x+i,y-4),INK)
            d.point((x+i-1,y-6),WHITE)
        d.line((x+round(i*1.6)-1,y-3,x+round(i*1.6)+1,y-3),'#ff9fdc')
    d.line((x-2,y-4,x-1,y-3,x+1,y-3,x+2,y-4),INK)
    # A soft transparent halo sits behind an opaque indigo contour.
    halo=Image.new('RGBA',SIZE,'#3c95ff')
    halo.putalpha(im.getchannel('A').filter(ImageFilter.GaussianBlur(3)).point(lambda p:p*.58))
    put(out,halo)
    put(out,ink(im,'#292160'))
    return out

LOOPS=[
    ('beatcat','비트냥','Beat Cat',beatcat),
    ('kickflip','킥플립 토끼','Kickflip',kickflip),
    ('matcha','말차에 퐁당','Matcha Dip',matcha),
    ('pinkline','선셋 드라이브','Sunset Drive',pinkline),
    ('moonjelly','달빛 해파리','Moon Jelly',moonjelly)]

def png(img):
    buf=io.BytesIO()
    img.save(buf,format='PNG',compress_level=9)
    return buf.getvalue()

def archive(dest,files):
    with zipfile.ZipFile(dest,'w') as z:
        for name,data in files.items():
            z.writestr(zipfile.ZipInfo(name),data,compress_type=zipfile.ZIP_DEFLATED)

def animate(dest,frames):
    frames[0].save(dest,format='PNG',save_all=True,append_images=frames[1:],duration=125,loop=0,disposal=0,blend=0)

def export():
    (ROOT/'gallery').mkdir(exist_ok=True)
    for slug,ko,en,draw in LOOPS:
        frames=[draw(t) for t in range(30)]
        assert len({img.tobytes() for img in frames})==30
        folder=ROOT/('runcat-'+slug)
        folder.mkdir(exist_ok=True)
        meta=dict(author='Custom',displayName=dict(ko=ko,en=en),type='color',tags=[])
        entries={'metadata.json':json.dumps(meta,ensure_ascii=False,indent=2).encode()}
        entries.update({f'frames/{slug}-frame-{i}.png':png(f) for i,f in enumerate(frames)})
        target=folder/(slug+'.zip')
        archive(target,entries)
        sheet=blank((72*len(frames),36))
        for i,frame in enumerate(frames):
            sheet.paste(frame,(72*i,0))
        (ROOT/'gallery'/(slug+'.png')).write_bytes(png(sheet))
        animate(folder/(slug+'-preview.png'),[f.resize((432,216),0) for f in frames])
        print(slug, target.stat().st_size, 'bytes')
if __name__=='__main__':
    export()
