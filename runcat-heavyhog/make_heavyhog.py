"""RunCat Neo • Heavy Hog. Run python3 make_heavyhog.py to rebuild locally."""
import json
import math
import struct
import zipfile
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent
W, H, N = 72, 36, 30

NAME = "heavyhog"
CLEAR = (0, 0, 0, 0)
P = {k: (*bytes.fromhex(v), 255) for k, v in {
    "#": "21142a", "b": "8f264e", "p": "ff96ac", "s": "fa628c",
    "h": "ffcccf", "w": "fff2de", "r": "ec4169", "d": "b83860",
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
    # Strain, then stars in the pilot's eyes after the crash.
    if 10 <= t <= 24:
        for x in (18, 24):
            rect(img, x, 4, 4, 3, "T")
        if t <= 16:
            art(img, 18, 4, "KK......KK ..KK..KK.. KK......KK")
        # The X eyes are drawn on the banked cockpit below.
    if 10 <= t <= 24:
        for x in (7, 14, 22, 30, 37):
            rect(img, x-1, 10, 2, 2, "R" if t < 17 or t % 4 == 0 else "D")
    return outline(img, "K")


def place(img, sprite, cx, cy, tilt=0):
    for j, row in enumerate(sprite):
        for i, pixel in enumerate(row):
            if pixel != CLEAR:
                dx = i-len(row)//2
                bank = round(tilt * dx)
                dot(img, cx+dx, cy+j-len(sprite)//2+bank, pixel)


# Coordinates are the centre of the saucer and the tilt of its rim.
# Brace against the beam, hit the pig, bounce and slide off its back.
FLIGHT = [
    (4, 11, .09), (14, 10, .07), (24, 9, .04), (31, 8, .02),
    (35, 8, 0), (36, 8, 0), (36, 8, 0), (36, 8, 0),
    (36, 8, 0), (36, 8, 0), (35, 9, -.05), (37, 8, .04),
    (34, 10, -.09), (37, 8, .05), (35, 8, -.02), (34, 11, -.05),
    (32, 15, -.09), (30, 19, -.16), (28, 15, -.14), (27, 16, -.23),
    (21, 20, -.29), (18, 25, -.22), (18, 23, -.16), (18, 25, -.18),
    (18, 25, -.18), (17, 22, -.15), (16, 16, -.07), (9, 12, -.02),
    (1, 10, .04), (-2, 10, .06),
]


def pig(t):
    # Keep the hooves in exactly the same columns throughout both impacts.
    img = [[CLEAR]*46 for _ in range(20)]
    for x in (11, 17, 27, 33):
        rect(img, x, 14, 4, 4, "s" if x in (17, 27) else "p")
        rect(img, x, 18, 4, 1, "b")
    squash = {17: 2, 18: 1, 21: 1}.get(t, 0)
    # The spiral tail flicks while the pig watches the saucer.
    wag = round(math.sin(t*math.tau/6))
    if not 16 <= t <= 25:
        art(img, 1, 5+wag, """
            .ppp...
            p...p..
            p.p.p..
            .pp.ppp
            ...pp..
        """)
    else:
        # Tuck the tail against the rump as the ship slides past.
        rect(img, 6, 10 + wag, 3, 2, "s")
    for j, half in enumerate((6, 10, 12, 13, 14, 14, 15, 15, 15, 14, 13, 12, 10, 7)):
        y = 3+j+round(squash*(13-j)/13)
        rect(img, 22-half, y, half*2, 1, "h" if j == 0 else "p" if j < 11 else "s")
    rect(img, 12, 5+squash, 5, 1, "h")
    rect(img, 11, 6+squash, 2, 1, "h")
    # Ears and cheek silhouette.
    nod = int(t in (2, 3, 17, 21, 25, 26))
    head = [[CLEAR]*24 for _ in range(18)]
    art(head, 1, 1, """
        ..ppp............ppp..
        .phhpp..........pphhp.
        .pssspphhhhhhhhppsssp.
        .pssppppppppppppppssp.
        ..spppppppppppppppps..
        ..pppppppppppppppppp..
        .pppppppppppppppppppp.
        .pppppppppppppppppppp.
        .pppppppppppppppppppp.
        .psssppppppppppppsssp.
        .pppppppppppppppppppp.
        ..pppppppppppppppppp..
        ...spppppppppppppps...
        .....ssssssssssss.....
    """)
    for x in (6, 16):
        if t in (3, 17, 21):
            rect(head, x-1, 8, 4, 1, "#")
        elif 22 <= t <= 26:
            art(head, x-1, 7, ".##. #..#")
        else:
            rect(head, x, 6, 2, 3, "#")
    art(head, 6, 9, """
        ..dddddddd..
        .dhhhhhhhhd.
        dss##ss##ssd
        dss##ss##ssd
        .drrrrrrrrd.
        ..dddddddd..
    """)
    place(img, outline(head), 32, 9+nod)
    return outline(img)


def beam(img, t, cx, cy):
    if not 5 <= t <= 16:
        return
    power = {5: .4, 6: .75, 16: .7}.get(t, 1)
    bottom = {5: 20, 6: 29}.get(t, 36)
    start = cy + 5
    for y in range(start, bottom):
        u = (y-start)/(36-start)
        x0 = cx+(40-cx)*u
        width = (6+19*u)*power
        for x in range(6, W):
            s = (x+.5-x0)/width
            if abs(s) > 1.12:
                continue
            edge = math.exp(-((abs(s)-.91)*14)**2)
            bands = .5+.5*math.cos(1.12*(y+t*2))
            brightness = .34+.28*(1-u)+.15*bands
            tint = mix((14, 214, 201), (181, 255, 246), edge+(1-u)**3)
            over(img, x, y, tint, power*(brightness*max(0, 1-abs(s)**8)+edge*.8))
    if bottom == 36:
        glow(img, 40, 34, 29, 2, ICE, .7)
    for k in range(5):
        y = 34 - (2*t + 5*k) % 19
        if start < y < bottom:
            x = round(cx - 5 - (y-start)*.87 + 1.6*math.sin(k+t))
            over(img, x, y, WHITE, .9)


def effects(img, t, x, y):
    # A drop of sweat and the vibration of the hull telegraph the failed lift.
    if 10 <= t <= 15:
        drop = [[CLEAR]*7 for _ in range(10)]
        art(drop, 1, 1, "..W.. .WCW. .WCC. WWCCC WCTTT TTTTT .TTT. ..A..")
        place(img, outline(drop), x+17, y-3+(t-10)//2)
        for side in (-1, 1):
            for j in range(2):
                px = x+side*(23+j*3)
                rect(img, px, y+1-2*j+t%2, 1, 4, "W")
    if t in (16, 17, 18, 21, 22):
        age = {16: 0, 17: 1, 18: 2, 21: 1, 22: 2}[t]
        xo, yo = (7, 23) if t >= 21 else (14, 16)
        for j in range(4):
            rect(img, xo-age-j, yo-age-j, 2, 2, "Y")
            rect(img, xo+2, yo-age-3-2*j, 2, 2, "Y")
    if 19 <= t <= 25:
        # Orbiting stars after the tumble.
        for k in range(3):
            a = math.tau*(k/3+(t-18)/8)
            sx = x+round(15*math.cos(a))
            sy = max(3, y-13+round(2*math.sin(a)))
            if 2 <= sx < W-2:
                rect(img, sx-2, sy, 5, 1, "Y")
                rect(img, sx, sy-2, 1, 5, "Y")
                rect(img, sx-1, sy-1, 3, 3, "Y")
                dot(img, sx, sy, "W")


def render(frame):
    t = (frame+9) % N
    img = [[CLEAR]*W for _ in range(H)]
    x, y, tilt = FLIGHT[t]
    beam(img, t, x, y)
    place(img, saucer(t), x, y, tilt)
    if 17 <= t <= 24:
        for dx in (-4, 2):
            art(img, x+dx, y-5+round(tilt*(dx+1)), "K..K .KK. .KK. K..K")
    place(img, pig(t), 41, 26)
    effects(img, t, x, y)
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
    metadata = {"author": "Custom", "displayName": {"en": "Heavy Hog", "ko": "돼지가 너무 무거워"},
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
