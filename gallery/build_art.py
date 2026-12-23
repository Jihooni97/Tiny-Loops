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
    # Share the pixel lettering between the website and the README banner.
    letters = {
        'T': [255,255,24,24,24,24,24,24,24],
        'i': [3,0,3,3,3,3,3,3,3],
        'n': [0,0,62,63,51,51,51,51,51],
        'y': [0,0,51,51,51,51,51,63,31,3,62,60],
        'L': [48,48,48,48,48,48,48,63,63],
        'o': [0,0,30,63,51,51,51,63,30],
        'p': [0,0,62,63,51,51,51,63,62,48,48,48],
        's': [0,0,31,63,48,30,3,63,62],
    }
    pixels = {'f5f8ff': [], '67f5d1': []}
    x = 0
    for word, color in zip(('Tiny', 'Loops'), pixels):
        for ch in word:
            rows = letters[ch]
            width = max(rows).bit_length()
            for j, row in enumerate(rows):
                for i in range(width):
                    if row & (1 << (width-i-1)):
                        pixels[color].append((x+i, j))
            x += width+1
        x += 4
    width = x-5
    paths = []
    for color, points in pixels.items():
        d = ''.join(f'M{i} {j}h1v1h-1z' for i, j in points)
        paths.append(f'<path fill="#{color}" d="{d}"/>')
    (HERE/'title.svg').write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} 12" '
        f'shape-rendering="crispEdges">{"".join(paths)}</svg>\n')
    banner(width, pixels)


def banner(width, pixels):
    hog = runpy.run_path(str(ROOT / 'runcat-heavyhog/make_heavyhog.py'))
    w.W, w.H = 352, 68
    c = w.Canvas([(0,'090e2b'), (29,'122557'), (53,'3959ad'), (67,'9288df')])
    rng = random.Random(24)
    for x in range(w.W):
        edge = 37 + 6*math.sin(x/18) + 4*math.sin(x/11)
        color = w.mix(w.rgb('38f4df'), w.rgb('9575ff'), .5+.5*math.sin(x/21))
        light = (.52+.03*math.cos(x)) * (.16+.84*min(1, abs(x-w.W/2)/100)**2)
        for y in range(56):
            c.dot(x, y, color, light*math.exp(-((y-edge)/(15 if y<edge else 3))**2))
    for _ in range(198):
        x, y = rng.randrange(w.W), rng.randrange(57)
        if 76 < x < 276 and 9 < y < 51:
            continue
        c.dot(x, y, 'e1f7ff', rng.uniform(.25,1))
    for x, y in [(9,13),(70,28),(120,6),(203,6),(265,46),(332,27),(161,44),(310,20)]:
        w.sparkle(c, x, y, .92, 'a0fff7', 2)
    w.meteor(c, 4, 0, 316, 1, 30, 24, 4)
    for x in range(0, w.W+3, 3):
        h = round(rng.randint(5,9)+3*math.sin(x/15))
        w.tree(c, x, 61-h, h, '162659')
    for x in range(w.W):
        h = round(56+1.7*math.sin(x/12)+math.sin(x/5))
        for y in range(h, w.H):
            c.dot(x, y, 'd6f6ff' if y==h else '8bace9' if y<62+math.sin(x/14)*2 else '577bd2')
    for x, h in [(1,29),(14,19),(74,16),(254,15),(284,21),(336,22),(350,35)]:
        w.fir(c, x, 62-h, h)

    def stamp(grid, x, y):
        for j, row in enumerate(grid):
            for i, px in enumerate(row):
                if px[3]:
                    c.dot(i+x, j+y, px[:3], px[3]/255)

    for y in range(27, 57):
        d = y-27
        for x in range(15, 74):
            if abs(x-44) < 7+.49*d:
                c.dot(x, y, '4cffe8', .55-.011*d)
    stamp(cat['saucer'](9), 22, 12)
    stamp(cat['cat'](9), 23, 37)
    stamp(hog['pig'](23), 288, 39)

    left = (w.W - width*3)//2
    for offset in (3, 0):
        for color, points in pixels.items():
            for i, j in points:
                x, y = left+3*i, 13+3*j+offset
                for dy in range(3):
                    c.span(x, x+2, y+dy, '071537' if offset else color)
    (ROOT/'.github/banner.png').write_bytes(w.encode([c.rows], 4))


if __name__=='__main__':
    strips()
    scene()
    logo()
    for name,sprite in [('ship',cat['saucer'](9)), ('cat',cat['cat'](8))]:
        (HERE/f'{name}.png').write_bytes(cat['encode']([sprite]))
