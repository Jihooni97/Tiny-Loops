"""RunCat Neo • Catnap. Run python3 make_catnap.py to rebuild locally."""
import json
import math
import struct
import zipfile
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent
W, H, N = 72, 36, 30

NAME = "catnap"
CLEAR = (0, 0, 0, 0)
P = {k: (*bytes.fromhex(v), 255) for k, v in {
    "#": "171323", "b": "73332b", "o": "ff9526", "g": "ffc14d",
    "y": "ffe288", "w": "fffefa", "s": "e8d5c4", "p": "ff8982",
    "r": "df521f",
    # The original saucer uses its own inks.
    "K": "101426", "B": "24273e", "W": "ffffff", "S": "c7d6ed",
    "D": "7c8fb6", "R": "ff526b", "Y": "ffdb56", "C": "a0fff3",
    "T": "25ebd7", "A": "1394a8",
}.items()}


def dot(img, x, y, color):
    if 0 <= x < len(img[0]) and 0 <= y < len(img):
        img[y][x] = P[color] if isinstance(color, str) else color


def rect(img, x, y, w, h, color):
    for j in range(y, y + h):
        for i in range(x, x + w):
            dot(img, i, j, color)


def outline(img, ink="#"):
    """One-pixel contour around a sprite, preserving inner details."""
    result = [row[:] for row in img]
    for y, row in enumerate(img):
        for x, color in enumerate(row):
            if color != CLEAR:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    i, j = x + dx, y + dy
                    if 0 <= j < len(img) and 0 <= i < len(row) and img[j][i] == CLEAR:
                        result[j][i] = P[ink]
    return result


def art(img, left, top, rows):
    for y, line in enumerate(rows.split()):
        for x, ink in enumerate(line):
            if ink != ".":
                dot(img, left + x, top + y, ink)


def mix(a, b, u):
    u = min(1., max(0., u))
    return tuple(round(p + (q-p)*u) for p, q in zip(a, b))


def over(img, x, y, rgb, opacity):
    """Composite light over transparent pixels without baking in a background."""
    if 0 <= x < W and 0 <= y < H and opacity > 0:
        opacity = min(1., opacity)
        dst = img[y][x]
        alpha = opacity + (1-opacity)*dst[3]/255
        img[y][x] = (*mix(dst[:3], rgb, opacity/alpha), round(255*alpha))


def glow(img, x, y, rx, ry, color, power):
    for j in range(max(0, int(y-ry)), min(H, math.ceil(y+ry))):
        for i in range(max(0, int(x-rx)), min(W, math.ceil(x+rx))):
            r2 = ((i+.5-x)/rx)**2 + ((j+.5-y)/ry)**2
            if r2 < 1:
                over(img, i, j, color, power*(1-r2)**3)


ICE = (211, 254, 255)
BLUE = (23, 187, 255)
WHITE = (255, 255, 255)


def saucer(t):
    img = [[CLEAR] * 44 for _ in range(16)]
    # A mint glass bubble with two eyes.
    art(img, 12, 1, """
        ......CCCCCCCC......
        ...CCWWWWCCCCCTTT...
        ..CWWCCCCCTTTTTTTA..
        .CWWCTTKKTTTTKKTTTA.
        CWCTTTTKKTTTTKKTTTTA
        CCTTTTTKKTTTTKKTTTTA
        CTTTTTTTTTTTTTTTTTAA
        AAAAAAAAAAAAAAAAAAAA
    """)
    for y, half, color in [(8, 15, "K"), (9, 18, "W"), (10, 20, "W"),
                           (11, 21, "S"), (12, 19, "D"), (13, 15, "K"), (14, 8, "A")]:
        rect(img, 22 - half, y, 2 * half, 1, color)
    for i, x in enumerate((7, 14, 22, 30, 37)):
        rect(img, x - 2, 10, 4, 3, "B")
        rect(img, x - 1, 10, 2, 2, "Y" if (t - i) % 5 else "R")
    rect(img, 16, 14, 12, 1, "C" if 6 <= t <= 19 else "T")
    return outline(img, "K")


def beam(img, t, power):
    if not power:
        return
    bottom = {5: 17, 6: 23, 7: 30, 18: 31, 19: 23, 20: 17}.get(t, 36)
    for y in range(13, bottom):
        depth = (y-13)/23
        width = (6.5+16*depth)*(.5+.5*power)
        for x in range(8, 64):
            s = (x+.5-36)/width
            rim = math.exp(-((abs(s)-.91)*13)**2)
            if abs(s) < 1.20:
                strength = .31 + .5*(1-depth)**2 + .09*math.cos(18*s+t*.7)
                opacity = max(0, 1-abs(s)**9)*strength + .55*rim
                tint = mix((16, 182, 252), (153, 255, 254), rim + (1-depth)**3)
                over(img, x, y, tint, power*opacity)
    if bottom == 36:
        glow(img, 36, 34, 27, 2.4, ICE, .56)
    for side in (-1, 1):
        for k in range(3):
            u = ((t*2.7 + k*7 + side*2) % 21)
            y = int(35-u)
            x = int(36+side*(6+.73*(y-14))*(.8+.12*math.cos(3*k+t*.7)))
            if y < bottom:
                over(img, x, y, WHITE, power)
                over(img, x, y+1, ICE, power*.62)


# Each pose uses a different silhouette to keep the paws and ears readable.
FACE = """
g.............g
gg...........gg
gpg.........gpg
gppgggrgrgggppg
goggggrgrggggog
ogggggggggggggo
ogw##ggwgg##wgo
ogw##gwwwg##wgo
ggwwwwwbwwwwwgg
.wwwwwwwwwwwww.
...sswwwwwss...
"""
LIFT = """
................g..........g
.gg.............gg........gg
gg..............gpg.ggrgggpg
og...ggroggrggggggggrgrggggg
oo..gggroggrgggogggggwgggggo
.ooogggggggggggggg##gwwgg##g
..rogggggggggggggg##wwbww##g
....oggggggwwwwwwgwwwwwwwwg.
....oogggwwwwwwwwwwwwwwwww..
....oggosssssswwggo.........
...og..oo.......gggo.......
..ww...sw.........ww.......
"""
SMALL = """
...........g......g
.gg........gg....gg
.g..ggrggggggrgrggg
.oggogggggggggggggg
..oogggoogg#gwwg#gg
...gggggwwwgwwbwwg.
...ogoswwwwwswwws..
..ow.o....go..g....
..w..s....w...w....
"""
TINY = """
......g....g
gg.ogggggggg
.oggggg#ww#g
..ogwwwwwww.
..w.s..w.w..
"""


def cat(t):
    img = [[CLEAR]*40 for _ in range(18)]
    running = t >= 21
    # The feet sweep back along the ground and lift on the return stroke.
    for i, foot in enumerate((17, 25, 13, 22)):
        swing = (t + (0, 2, 3, 5)[i]) % 6
        dx, lift = [(2, 0), (0, 0), (-2, 0), (-3, 1), (-1, 2), (2, 1)][swing] if running else (0, 0)
        if t >= 10 and not running:
            dx = (-1, 1, -2, 2)[i]
            lift = (t+i) % 2
        rect(img, foot, 12, 3, 3, "r" if i < 2 else "o")
        rect(img, foot+dx, 14-lift, 3, 2, "r" if i < 2 else "g")
        rect(img, foot+dx, 15-lift, 3, 2, "s" if i < 2 else "w")
    # Curled tail, with the tip lagging behind the base.
    for j, (x, y) in enumerate([(12,10),(10,10),(8,10),(6,9),(4,8),(3,6),
                                (3,4),(4,2),(5,1),(7,1)]):
        u = j/9
        dx = round(u*1.5*math.sin(t*math.tau/10-u))
        dy = round(u*(1+1*math.cos(t*math.tau/10-u)))
        rect(img, x+dx, y+dy, 3, 3 if j < 7 else 2, "o" if j not in (2, 5, 8) else "r")
    art(img, 11, 6, """
        ..gggrrgggrrggggg.
        .ggggrrgggrrgggggg
        oggggrggggrggggggg
        ooggggggggggggggww
        rogggggggggggggwww
        oogggggggggggwwwww
        .ooggggggwwwwwwwww
        ..oosssssssssswww.
    """)
    nod = int((running and t % 3 == 1) or t in (0, 1))
    art(img, 22, 1+nod, FACE)
    if t in (2, 26):
        for x in (25, 32):
            rect(img, x, 7+nod, 2, 1, "g")
    for x in (20, 36):
        rect(img, x, 9+nod, 3, 1, "w")
    if 6 <= t <= 11:
        # Rim lighting from the collector across the back and ear.
        for x in range(13, 23):
            if img[6][x] == P["g"]:
                dot(img, x, 6, "y")
        dot(img, 22, 1, "y")
        rect(img, 29, 10, 1, 1, "b")
    return outline(img)


def place(img, sprite, cx, cy, tilt=0):
    for j, row in enumerate(sprite):
        for i, pixel in enumerate(row):
            if pixel != CLEAR:
                dx = i-len(row)//2
                dot(img, cx+dx, cy+j-len(sprite)//2+round(tilt*dx), pixel)


def kitten(img, t):
    if t <= 11 or t >= 21:
        x = (-13, -7, 0, 7, 14, 21, 27, 31, 34)[t-21] if t >= 21 else 35
        place(img, cat(t), x, 26 if t == 11 else 27)
    elif t <= 18:
        pose, y, tilt = [(LIFT, 26, .04), (LIFT, 25, .035), (LIFT, 24, .01),
                         (SMALL, 23, 0), (SMALL, 21, -.06), (TINY, 18, 0),
                         (TINY, 15, 0)][t-12]
        lines = pose.split()
        sprite = [[CLEAR]*(max(map(len, lines))+2) for _ in range(len(lines)+2)]
        art(sprite, 1, 1, pose)
        if pose == LIFT:
            # Two distinct front paws paddle in opposite directions.
            rect(sprite, 16, 10, 13, 3, CLEAR)
            for leg, x in enumerate((17, 22)):
                swing = [(-2, 2), (2, -1), (-1, 2)][t-12][leg]
                rect(sprite, x, 10, 2, 1, "o")
                rect(sprite, x+swing//2, 11, 2, 1, "g")
                rect(sprite, x+swing, 12, 2, 1, "w")
        place(img, outline(sprite), 36, y, tilt)


def render(frame):
    t = (frame+9) % N
    img = [[CLEAR]*W for _ in range(H)]
    power = {5: .24, 6: .6, 7: .85, 18: .95, 19: .74, 20: .36}.get(t, float(8 <= t <= 17))
    beam(img, t, power)
    kitten(img, t)
    x, y, bank = 36, 0, 0
    if t < 6:
        x = (3, 15, 25, 32, 36, 37)[t]
        y = (2, 1.4, .6, 0, 0, 0)[t]
        bank = (.103, .074, .036, 0, 0, 0)[t]
    elif t >= 19:
        x = (36, 36, 36, 39, 46, 57, 71, 86, 102, -26, -11)[t-19]
        y = (.5, 2, 3.5, 4, 3.6, 2.6, 1.6, 1, 0, 3, 2)[t-19]
        bank = (0, 0, 0, -.026, -.07, -.12, -.13, -.11, 0, .1, .11)[t-19]
    if 23 <= t <= 27:
        for i in range(22, 49):
            glow(img, x-i, y+10-bank*i, 2, 1.9, BLUE, .55*(49-i)/23)
    place(img, saucer(t), x, 8+round(y), bank)
    if 17 <= t <= 21:
        flash = (.25, .7, .95, .5, .13)[t-17]
        glow(img, x, y+14.5, 32, 1.6, ICE, flash)
        glow(img, x, y+14.5, 11, 6, ICE, flash*.85)
    return img


def chunk(kind, data):
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))


def encode(grids, scale=1, fps=8):
    """Encode a single PNG or a looping full-frame APNG, using the same RGBA data."""
    size = struct.pack(">II", len(grids[0][0]) * scale, len(grids[0]) * scale)
    out = bytearray(b"\x89PNG\r\n\x1a\n")
    out += chunk(b"IHDR", size + bytes([8, 6, 0, 0, 0]))
    out += chunk(b"sRGB", b"\0")
    if len(grids) > 1:
        out += chunk(b"acTL", struct.pack(">II", len(grids), 0))
    for i, grid in enumerate(grids):
        if len(grids) > 1:
            control = struct.pack(">I", max(0, 2 * i - 1)) + size + struct.pack(">IIHHBB", 0, 0, 1, fps, 0, 0)
            out += chunk(b"fcTL", control)
        pixels = zlib.compress(b"".join(
            (b"\0" + b"".join(bytes(c) * scale for c in row)) * scale for row in grid), 9)
        if i == 0:
            out += chunk(b"IDAT", pixels)
        else:
            out += chunk(b"fdAT", struct.pack(">I", 2 * i) + pixels)
    return out + chunk(b"IEND", b"")


def menu_strip(frame):
    """1:1 playback over dark, medium and light backgrounds."""
    strip = []
    for y in range(-13, H + 13):
        row = []
        for bg in ((34, 36, 42), (101, 114, 119), (225, 229, 234)):
            for x in range(-22, W + 22):
                r, g, b, a = frame[y][x] if 0 <= y < H and 0 <= x < W else CLEAR
                pixel = tuple((s * a + d * (255 - a) + 127) // 255 for s, d in zip((r, g, b), bg))
                row.append((*pixel, 255))
        strip.append(row)
    return strip


def export():
    frames = [render(t) for t in range(N)]
    assert len({tuple(map(tuple, f)) for f in frames}) == N
    metadata = {"author": "Custom", "displayName": {"en": "Catnap", "ko": "UFO와 고양이"},
                "type": "color", "tags": []}
    files = {"metadata.json": json.dumps(metadata, ensure_ascii=False, indent=2).encode()}
    for i, frame in enumerate(frames):
        files[f"frames/{NAME}-frame-{i}.png"] = encode([frame])
    (ROOT / NAME / "frames").mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(ROOT / f"{NAME}.zip", "w") as archive:
        for path, data in files.items():
            (ROOT / NAME / path).write_bytes(data)
            archive.writestr(zipfile.ZipInfo(path), data, compress_type=zipfile.ZIP_DEFLATED)
    (ROOT / f"{NAME}-preview.png").write_bytes(encode(frames, scale=5))
    (ROOT / f"{NAME}-menu.png").write_bytes(encode([menu_strip(f) for f in frames]))


if __name__ == "__main__":
    export()
