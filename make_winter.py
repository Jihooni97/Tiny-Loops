"""Two 72 x 36 RunCat Neo runners. Run with Python 3.9+ (no dependencies)."""
import json
import math
import random
import struct
import zipfile
import zlib
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
W, H, N = 72, 36, 30
TAU = math.tau


@lru_cache(None)
def rgb(code):
    return tuple(bytes.fromhex(code))


def mix(a, b, k):
    k = min(1, max(0, k))
    return tuple(round(x + (y - x) * k) for x, y in zip(a, b))


def ramp(stops, value):
    for (start, a), (end, b) in zip(stops, stops[1:]):
        if value <= end:
            return mix(rgb(a), rgb(b), (value - start) / (end - start))
    return rgb(stops[-1][1])


class Canvas:
    def __init__(self, stops):
        self.rows = [[ramp(stops, y)] * W for y in range(H)]

    def dot(self, x, y, color, alpha=1):
        if 0 <= x < W and 0 <= y < H:
            if isinstance(color, str):
                color = rgb(color)
            row = self.rows[y]
            row[x] = color if alpha >= 1 else mix(row[x], color, alpha)

    def span(self, left, right, y, color, alpha=1):
        for x in range(left, right + 1):
            self.dot(x, y, color, alpha)

    def glow(self, x, y, rx, ry, color, power):
        for j in range(max(0, int(y - ry)), min(H, math.ceil(y + ry) + 1)):
            for i in range(max(0, int(x - rx)), min(W, math.ceil(x + rx) + 1)):
                d = ((x - i) / rx) ** 2 + ((y - j) / ry) ** 2
                if d < 1:
                    self.dot(i, j, color, power * (1 - d) ** 2)

    def sprite(self, left, top, art, colors):
        for y, row in enumerate(art.strip().split()):
            for x, char in enumerate(row):
                if char != '.':
                    self.dot(left + x, top + y, colors[char])


def aurora(c, phase):
    for x in range(W):
        edge = 11 + 3.7 * math.sin(x * .082 + .55 * math.sin(phase)) + 1.4 * math.sin(x * .19 + phase)
        opacity = (.46 + .28 * math.cos(x * .105 + 2.7 + .5 * math.cos(phase)))
        opacity *= .91 + .07 * math.sin(x * 1.7 + phase) + .04 * math.cos(x * 3)
        tint = mix(rgb("2bffdd"), rgb("ad82ff"), .5 + .5 * math.cos(x * .12 + .5))
        for y in range(19):
            d = y - edge
            light = math.exp(-((d / (6.8 if d < 0 else 1.9)) ** 2))
            c.dot(x, y, tint, opacity * light)


def moon(c):
    c.glow(11, 7, 10, 10, "8cdbff", .32)
    c.sprite(7, 3, """
        ...oo....
        ..ow.....
        .oww.....
        owww.....
        owwwo...o
        owwwwo.ow
        .owwwwww.
        ..owwww..
        ...ooo...
    """, {"o": "ffdda0", "w": "fffbe1"})


def sparkle(c, x, y, a, color="ffffff", radius=1):
    for r in range(1, radius + 1):
        for dx, dy in ((r, 0), (0, r), (-r, 0), (0, -r)):
            c.dot(x + dx, y + dy, color, a / r)
    c.dot(x, y, color)


def stars(c, phase, points):
    for i, (x, y) in enumerate(points):
        pulse = (.5 + .5 * math.cos(phase * (1 + i % 2) + i * 2.4)) ** 4
        c.dot(x, y, "effaff", .32 + .68 * pulse)
        if i % 5 == 0 and pulse > .21:
            sparkle(c, x, y, .7 * pulse, "e6fcff")


def meteor(c, t, start, x, y, length, tail, speed, bright=True):
    # The luminous dust fades in place after the head burns out.
    age = (t - start) % N
    distance = speed * (age + 1)
    if distance >= length + tail:
        return
    palette = [(0, "ffffed"), (.16, "ffdf55"), (.48, "ff7923"), (1, "ed364a")]
    for s in range(min(length, distance), max(0, distance - tail) - 1, -1):
        u = (distance - s) / tail
        px, py = x - s, y + s // 2
        tint = ramp(palette, u)
        alpha = (1 - u ** 2.3) * min(1, (length + 1 - s) / 4)
        c.glow(px, py, 3, 3, "ff8331", alpha * .12)
        c.dot(px, py, tint, alpha)
        c.dot(px, py - 1, tint, .64 * alpha * (1 - u))
        if s % 7 == 3 and u > .4:
            c.dot(px, py + (2 if s % 2 else -2), "ffce75", alpha)
    if distance <= length:
        px, py = x - distance, y + distance // 2
        scale = min(1, (length - distance + 2) / 5)
        c.glow(px, py, 6, 5, "ffb532", .52 * scale)
        if bright:
            sparkle(c, px, py, .9 * scale, "fff6a6", 2)
        c.dot(px + 1, py - 1, "fff9b0", scale)
        c.dot(px + 1, py, "ffffff", scale)
        c.dot(px, py, "ffffff", scale)


def mountains(c):
    # Angular peaks, with the moon lighting the left faces.
    for cx, top, width in [(3, 17, 17), (23, 15, 16), (48, 14, 17),
                           (68, 16, 18), (34, 17, 16)]:
        for dx in range(-width, width + 1):
            ridge = top + int(abs(dx) * .73) + (abs(dx) % 5 == 2)
            for y in range(ridge, 29):
                light = dx <= -(y - top) // 3 + (y - top) % 3
                col = "596cbc" if light else "393f94"
                if y - top < 5 and y - ridge < (2 if light else 1):
                    col = "bcdfff" if light else "7a99d9"
                c.dot(cx + dx, y, col)


def tree(c, x, y, h, shade):
    for j in range(h):
        # Branch tiers flare out, then tuck back against the trunk.
        spread = max(0, round(j * .31 - (j % 4 == 0) * 1.4))
        c.span(x - spread, x + spread, y + j, shade)


FIR = """
......*......
......#......
.....*##.....
.....o##.....
....**###....
...*oo###o...
.....###.....
....**###....
...**oo###...
..**oo####o..
....#####....
...**#####...
..***oo###o..
.**ooo#####o.
...#######...
..***#####o..
.***oo#####o.
**ooo#######o
.....###.....
.....###.....
"""


def fir(c, x, y, height, shade="091438", snow="9dc9ff"):
    rows = FIR.split()
    radius = round(6 * height / len(rows))
    if height <= 14:
        rows = ["...*...", "...#...", "..*##..", "..o##..", ".**##o.", "..###..",
                ".**###.", "**oo##o", "..###..", ".**###.", "**oo###", "...#..."]
        radius = 3
    center = len(rows[0]) // 2
    for j in range(height):
        line = rows[round(j * (len(rows) - 1) / (height - 1))]
        for dx in range(-radius, radius + 1):
            pixel = line[center + round(dx * center / radius)]
            if pixel != ".":
                c.dot(x + dx, y + j, {"#": shade, "*": snow, "o": "4469ac"}[pixel])


def woods(c):
    rng = random.Random(27)
    for x in range(0, W, 3):
        h = rng.randint(4, 9)
        tree(c, x, 29 - h, h, "26367b")
    for x, y in [(0, 12), (11, 17), (15, 20), (22, 23), (39, 21), (43, 18), (65, 18), (71, 11)]:
        tree(c, x, y, 30 - y, "112158")
    for x, y in [(5, 11), (14, 19), (68, 15)]:
        fir(c, x, y, 31 - y)


CABIN = """
...............CCC...
.......SS......CwC...
......SWWs.....CCC...
.....SWWWWssssssCC...
....SWBBWWWWWWWWSS...
...SWBrrBWWWWWWWWWs..
..SWBrwwrBWSSSSSSSSs.
.SWBrraarrBWsssssssss
SWBBBBBBBBBBWBBBBBBBB
..BrrrrrrrrBdddddddB.
..BrYYYbYYrBdYYbYYdB.
..BrYYYbYYrBdYYbYYdB.
..BrbbbbbbrBdbbbbbdB.
..BryYYbYyrBdYYbYYdB.
..BryyybyyrBdyybyydB.
..BbbbbbbbbBbbbbbbbB.
"""


def cabin(c, phase):
    # Successive wisps replace one another across the frame boundary.
    for i in range(9):
        u = i + (phase / TAU * 3) % 1
        x = 57 + u * .89 + 1.25 * math.sin(u * 1.25 - phase)
        y = 13 - u * 1.18
        c.glow(x, y, 2.1 + u * .19, 2.0, "f6cde0", .42 * (1 - u / 9) * min(1, u))
    flicker = .5 + .3 * math.sin(phase * 2) + .2 * math.cos(phase * 5)
    c.sprite(41, 13, CABIN, {
        "S": "e4faff", "W": "f9fdff", "s": "8eb9ee", "B": "100e2e",
        "r": "863538", "d": "4c1d34", "b": "652032", "C": "271335",
        "w": "dc7450", "a": "ffdf7e", "y": "ff8326",
        "Y": mix(rgb("ffb631"), rgb("fff084"), flicker),
    })
    for x in (47, 56):
        c.glow(x, 25, 7, 6, "ff822a", .20 + .13 * flicker)


def drifts(c, phase):
    for x in range(W):
        h = round(27.6 + 1.3 * math.sin(x * .121 - 1.8) + .32 * math.sin(.43 * x + phase))
        for y in range(h, H):
            c.dot(x, y, "ddf8ff" if y == h else "91bdf9")
        low = round(32 + 1.8 * math.cos(.14 * x + .3) + .3 * math.sin(.3 * x + phase))
        for y in range(low, H):
            c.dot(x, y, "6493e2" if y == low else "466aca")
    for j, (left, right) in enumerate([(44, 51), (43, 49), (41, 46), (38, 44),
                                          (39, 46), (43, 50), (44, 53), (43, 54)]):
        c.span(left, right, 28 + j, "ffe39a", .93 - .09 * j)
    c.glow(49, 28, 13, 4, "ffbd5b", .51)
    for x, y in [(0, 17), (12, 21), (65, 22), (71, 18)]:
        c.span(x - 4, x + 3, 33, "27449c")
        fir(c, x, y, 34 - y, "040e2a", "ceeaff")


@lru_cache(None)
def particles(count, step):
    """Keep flakes in each depth layer apart, even across tile edges."""
    rng = random.Random(88 if count == 6 else 105 + count)
    points = []
    for i in range(count):
        angle = rng.random() * TAU
        x = (i + rng.random()) * W / count

        def spacing(y):
            return min((min(abs(px - x), W - abs(px - x)) ** 2 +
                        min(abs(py - y), step - abs(py - y)) ** 2
                        for px, py, _ in points), default=0)

        base = max((rng.random() * step for _ in range(12)), key=spacing)
        points.append((x, base, angle))
    return points


def snowfall(c, t, layers):
    # Each layer travels an entire tile vertically over one cycle.
    phase = TAU * t / N
    for count, step, color, size in layers:
        for x, base, angle in particles(count, step):
            x += 1.7 * math.sin(phase + angle) - 1.1 * math.cos(phase)
            y = (base + step * t / N) % step
            for row in range(-1, math.ceil(H / step) + 1):
                px, py = round(x) % W, round(y + row * step)
                if size == 1:
                    c.dot(px, py, color, .8)
                elif size == 2:
                    c.dot(px, py, color)
                    c.dot(px + 1, py, color, .8)
                    c.dot(px, py + 1, color, .75)
                    c.dot(px + 1, py + 1, color, .52)
                else:
                    sparkle(c, px, py, .95, color, size - 2)
                    if size == 4:
                        for dx in (-1, 1):
                            for dy in (-1, 1):
                                c.dot(px + dx, py + dy, color, .42)


def winterlight(t):
    phase = TAU * t / N
    c = Canvas([(0, "060e35"), (8, "172460"), (16, "574aa1"), (24, "ff98a0")])
    aurora(c, phase)
    moon(c)
    stars(c, phase, [(23, 5), (30, 2), (4, 6), (40, 7), (18, 10), (64, 5),
                     (69, 8), (33, 10), (8, 1), (28, 12), (56, 4), (19, 2)])
    meteor(c, t, 26, 55, -1, 29, 21, 4)
    meteor(c, t, 12, 40, 0, 18, 13, 3, False)
    mountains(c)
    woods(c)
    cabin(c, phase)
    drifts(c, phase)
    snowfall(c, t, [(23, 35, "b5deff", 1), (13, 49, "ffffff", 2), (3, 60, "ffffff", 3)])
    return c.rows


def snowbank(c, phase):
    # A rounded crest moves across the snow as it accumulates and subsides.
    surface = []
    for x in range(W):
        a = TAU * x / W
        level = (.5 - .5 * math.cos(phase - .5 * math.cos(a))) ** .83
        back = round(5 + 1.7 * math.cos(a + 1.45) + 4.8 * level)
        front = round(3.7 + 1.2 * math.sin(a - .4) + 1.1 * math.sin(2 * a)
                      + (4.6 + 1.2 * math.cos(3 * a + .2)) * level)
        surface.append(H - front)
        for y in range(H - back, H):
            c.dot(x, y, ramp([(0, "b1eaff"), (1, "619bde"), (5, "243878")], y - H + back))
        for y in range(H - front, H):
            c.dot(x, y, ramp([(0, "ffffff"), (1, "dcfaff"), (4, "81b1f5"),
                              (9, "4563bd")], y - H + front))
    for i, x in enumerate((8, 23, 51, 66)):
        y = surface[x]
        power = max(0, math.sin(phase + i * 1.7)) ** 7
        c.dot(x, y - 1, "ffffff", power)
        c.dot(x, y - 2, "ffffff", power * .5)
        c.dot(x, y + 1, "ffffff", power)


def snowglow(t):
    phase = TAU * t / N
    c = Canvas([(0, "01020a"), (14, "050b20"), (25, "10234a"), (35, "3462a4")])
    stars(c, phase, [(11, 8), (26, 4), (3, 14), (66, 14), (36, 3), (57, 17),
                     (70, 7), (17, 1), (46, 9), (16, 20), (30, 17)])
    snowfall(c, t, [(20, 25, "759fe2", 1), (15, 45, "a3d3ff", 2)])
    meteor(c, t, 25, 65, -1, 48, 30, 6)
    meteor(c, t, 12, 39, 1, 31, 21, 5)
    snowbank(c, phase)
    snowfall(c, t, [(8, 51, "f6fcff", 3), (6, 60, "ffffff", 4)])
    return c.rows


def chunk(kind, data):
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))


def encode(grids, scale=1, fps=8):
    """Encode a single PNG or a looping full-frame APNG, using the same RGB data."""
    size = struct.pack(">II", W * scale, H * scale)
    out = bytearray(b"\x89PNG\r\n\x1a\n")
    out += chunk(b"IHDR", size + bytes([8, 2, 0, 0, 0]))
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


def export(name, render, en, ko):
    output = ROOT / f"runcat-{name}"
    frames = [render(t) for t in range(N)]
    assert frames[0] == render(N), "Loop boundary mismatch"
    metadata = {"author": "Custom", "displayName": {"en": en, "ko": ko}, "type": "color", "tags": []}
    files = {"metadata.json": json.dumps(metadata, ensure_ascii=False, indent=2).encode()}
    for i, frame in enumerate(frames):
        files[f"frames/{name}-frame-{i}.png"] = encode([frame])
    (output / name / "frames").mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output / f"{name}.zip", "w") as archive:
        for path, data in files.items():
            (output / name / path).write_bytes(data)
            archive.writestr(zipfile.ZipInfo(path), data, compress_type=zipfile.ZIP_DEFLATED)
    (output / f"{name}-preview.png").write_bytes(encode(frames, scale=5))


if __name__ == "__main__":
    export("winterlight", winterlight, "Aurora Cabin", "오로라 산장")
    export("snowglow", snowglow, "Snow and Starlight", "눈과 별똥별")
