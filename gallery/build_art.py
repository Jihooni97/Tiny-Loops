"""Build the site artwork and animation strips using only the Python standard library."""
import sys
from pathlib import Path
import math
import random
import runpy
import struct
import zipfile
import zlib

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
import make_winter as w

cat = runpy.run_path(str(ROOT / 'runcat-catnap/make_catnap.py'))


def strips():
    # All five generators write RGB(A) rows with PNG filter 0.
    for name in ('catnap','heavyhog','winterlight','snowglow','snowfall'):
        rows = [bytearray(b'\0') for _ in range(36)]
        with zipfile.ZipFile(ROOT / f'runcat-{name}/{name}.zip') as z:
            for i in range(30):
                png = z.read(f'frames/{name}-frame-{i}.png')
                assert struct.unpack('>II', png[16:24]) == (72,36)
                color = png[25]
                stride = 72 * {2:3, 6:4}[color] + 1
                pos = png.index(b'IDAT')
                data = zlib.decompress(png[pos+4:])
                assert len(data)==stride*36
                for j,row in enumerate(rows):
                    assert data[j*stride] == 0
                    row.extend(data[j*stride+1:(j+1)*stride])
        header = struct.pack('>II5B', 72*30,36,8,color,0,0,0)
        out = png[:8]+w.chunk(b'IHDR',header)+w.chunk(b'IDAT',zlib.compress(b''.join(rows),9))+w.chunk(b'IEND',b'')
        (HERE / f'{name}.png').write_bytes(out)


def scene():
    W,H = w.W,w.H = 600,156
    rng = random.Random(278)
    c=w.Canvas([(0,'090d20'),(40,'101936'),(73,'202d61'),(100,'5d56a4'),(122,'f79598'),(155,'44429a')])
    for x in range(W):
        edge = 76 + 10*math.sin(x/36)+7*math.sin(x/19)
        light = (.7+.26*math.cos(x/8)+.06*rng.random())*math.exp(-((x-434)/156)**2)
        for y in range(118):
            color = w.mix(w.rgb("18edee"),w.rgb("8674fa"),.5+.5*math.cos(x/42))
            strength=math.exp(-((y-edge)/(28 if y<edge else 5))**2)
            c.dot(x,y,color,light*strength*.62)
            c.dot(x,y,'0a0e27',.95*math.exp(-((x-147)/168)**2-((y-89)/53)**2))
    for _ in range(435):
        x,y=rng.randrange(W),rng.randrange(110)
        if 45<x<325 and 39<y<110 and rng.random()<.89: continue
        c.dot(x,y,'c6eaff',rng.uniform(.16,.85))
    for x,y in [(22,62),(71,38),(236,31),(291,99),(326,52),(367,78),(448,25),(486,49),(563,76),(586,38),(119,118)]:
        c.glow(x,y,6,6,'73e6ff',.17)
        w.sparkle(c,x,y,.85,'bcf5ff',2)
    w.meteor(c,7,0,407,22,55,42,5)
    w.meteor(c,3,0,547,58,26,22,4,False)
    # Distant mountain range, with angular snow caps and branching ridges.
    for depth in range(2):
        for cx,peak,span in ([(0,93,65),(84,119,48),(348,103,81),(386,110,67),(482,94,58),(589,82,89)]
                              if not depth else [(41,116,60),(240,129,40),(312,118,50),(414,110,62),(522,86,78),(565,103,57)]):
            for dx in range(-span,span):
                x=cx+dx
                y0=round(peak+abs(dx)*.62+math.sin(dx*.5)+math.sin(dx*.25)+rng.random())
                for y in range(y0,H):
                    ridge = dx+(y-peak)*.26 + 3*math.sin((y-peak)/4)
                    sun = ridge < 0
                    col = (('5c65b0','3b4689'),('303e80','202853'))[depth][int(not sun)]
                    length = 4 + 2*math.cos(dx*.32) + 2*math.sin(dx*.47)
                    if y-peak < 16+3*math.sin(dx*.32) and y-y0 < length*(1 if sun else .44):
                        col = ('a79fdd','6369b4')[int(not sun)] if not depth else ('c5d3fa','778cda')[int(not sun)]
                    elif y-y0<13 and math.sin(dx*.42+(y-peak)*.5)>.52 and sun:
                        col = ('7577c6','5368ad')[depth]
                    c.dot(x,y,col)
    for n,shade in enumerate(['263163','161e42','0b1022']):
        for x in range(0,W):
            base=round(125+n*10+5*math.sin(.028*x+2*n)+4*math.sin(.062*x+n))
            for j in range(base,H):c.dot(x,j,shade)
            if x%3==0:
                length=rng.randint(4,13)+int(9*math.cos(x*.034)**2)
                w.tree(c,x,base-length+2,length,shade)
    for x,h in [(0,80),(15,56),(33,37),(63,30),(290,37),(310,27),(475,38),(525,45),(551,32),(579,71),(598,86)]:
        w.tree(c,x,156-h,h,'0b1022')
    for x in range(W):
        for y in range(135,H):
            c.dot(x,y,'0b1022',(y-135)/18)
    (HERE/'night.png').write_bytes(w.encode([c.rows],1))


def logo():
    # Custom pixel lettering, using a 9-row baseline with a two-row descender.
    letters = {
        'R':[126,127,99,99,126,124,110,103,99],
        'u':[0,0,51,51,51,51,51,63,31],
        'n':[0,0,62,63,51,51,51,51,51],
        'e':[0,0,30,63,51,63,48,63,30],
        'r':[0,0,27,31,28,24,24,24,24],
        'G':[62,127,99,96,111,111,99,127,62],
        'a':[0,0,30,31,3,31,51,63,31],
        'l':[6,6,6,6,6,6,6,7,3],
        'y':[0,0,51,51,51,51,51,63,31,3,62,60]
    }
    out=[]
    x=0
    for ch in 'Runner Gallery':
        if ch==' ':
            x+=4
            continue
        width=max(letters[ch]).bit_length()
        commands=[]
        for j,row in enumerate(letters[ch]):
            for i in range(width):
                if row & (1<<(width-i-1)):
                    commands.append(f'M{x+i} {j}h1v1h-1z')
        fill='#f5f8ff' if x<38 else '#67f5d1'
        out.append(f'<path fill="{fill}" d="{"".join(commands)}"/>')
        x+=width+1
    (HERE/'title.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {x-1} 12" shape-rendering="crispEdges">{"".join(out)}</svg>\n')


if __name__=='__main__':
    strips()
    scene()
    logo()
    for name,sprite in [('ship',cat['saucer'](9)), ('cat',cat['cat'](8))]:
        (HERE/f'{name}.png').write_bytes(cat['encode']([sprite]))
