"""Generate the "snowfall" pixel-art runner for RunCat Neo (no dependencies)."""
import json, math, random, struct, sys, zipfile, zlib
from pathlib import Path

NAME = "snowfall"
DOT = 2                 # one art pixel = 2 x 2 image pixels = 1 pt on Retina
W, H = 36, 18           # canvas in dots -> 72 x 36 px
FRAMES = 30             # RunCat Neo maximum
WRAP = 30               # rows before a flake re-enters at the top
SEED = 11
SNOW_DEPTH = 5          # average depth of the full snow bank in dots (0 = no bank)
MELT_FRAMES = 6         # last frames of the loop, when the bank sinks back down
# Meteors: first frame, start x, start y, path length, tail length, dots per frame.
# Each must burn out before the loop ends. Empty list = no meteors.
METEORS = [(4, 33, 0, 23, 11, 4), (18, 20, 1, 15, 7, 4)]

BLACK = (0, 0, 0)
FAR, MID, NEAR = (70, 104, 168), (158, 200, 246), (255, 255, 255)
SNOW_TOP, SNOW_BODY = (255, 255, 255), (190, 214, 242)
METEOR = [(255, 250, 214), (255, 214, 102), (240, 150, 60), (168, 84, 48), (84, 42, 36)]  # head to tail
DOT1 = [(0, 0)]
BLOCK = [(0, 0), (1, 0), (0, 1), (1, 1)]
PLUS = [(1, 0), (0, 1), (1, 1), (2, 1), (1, 2)]


def scatter(rng, count, height):
    """Evenly spread random points on a wrapping W x height field."""
    points = []
    while len(points) < count:
        def gap(p):
            return min((min(abs(p[0] - q[0]), W - abs(p[0] - q[0])) ** 2
                        + min(abs(p[1] - q[1]), height - abs(p[1] - q[1])) ** 2
                        for q in points), default=0)
        points.append(max(((rng.randrange(W), rng.randrange(height)) for _ in range(40)), key=gap))
    return points


def build_flakes():
    rng = random.Random(SEED)
    flakes = []  # x, y, dots per frame, sway phase, colour, shape
    # Far flakes fall only 15 rows per loop, so each has a twin 15 rows below
    # that takes its place when the loop restarts.
    for x, y in scatter(rng, 9, 15):
        phase = rng.random() * math.tau
        flakes += [(x, y, 0.5, phase, FAR, DOT1), (x, y + 15, 0.5, phase, FAR, DOT1)]
    for x, y in scatter(rng, 13, WRAP):
        flakes.append((x, y, 1, rng.random() * math.tau, MID, DOT1))
    for i, (x, y) in enumerate(scatter(rng, 7, WRAP)):
        flakes.append((x, y, 1, rng.random() * math.tau, NEAR, PLUS if i % 2 else BLOCK))
    return flakes


def snow_height(x, t):
    """Depth of the bank in column x: it piles up slowly, then melts before the loop restarts."""
    if not SNOW_DEPTH:
        return 0
    t %= FRAMES
    melt_start = FRAMES - MELT_FRAMES
    level = t / melt_start if t <= melt_start else (FRAMES - t) / MELT_FRAMES
    angle = math.tau * x / W
    full = SNOW_DEPTH + 1.3 * math.sin(angle + 0.6) + 0.7 * math.sin(3 * angle + 2)
    grain = random.Random(x * 7919 + SEED).random() - 0.5  # columns do not all rise at once
    ripple = grain * math.sin(math.pi * level)
    return max(1, round(1 + (full - 1) * level + ripple))


def draw_meteors(grid, t):
    """Streaks falling to the lower left, one row down for every two columns."""
    for start, x, y, path, tail, speed in METEORS:
        assert start + math.ceil((path + tail) / speed) <= FRAMES, "meteor outlives the loop"
        head = speed * (t % FRAMES - start + 1)
        if head <= 0:
            continue
        for back in range(tail):
            step = head - back
            if 0 <= step < path:  # past the end of the path the head is gone and the tail catches up
                column, row = x - step, y + step // 2
                if 0 <= column < W and 0 <= row < H:
                    grid[row][column] = METEOR[back * len(METEOR) // tail]
        if head < path:  # round head, two dots thick
            row = y + head // 2
            for column in (x - head, x - head + 1):
                if 0 <= column < W and 0 <= row < H:
                    grid[row][column] = grid[row - 1][column] = METEOR[0]


def render(flakes, t):
    grid = [[BLACK] * W for _ in range(H)]
    draw_meteors(grid, t)  # behind the snow
    for x, y, speed, phase, colour, shape in flakes:
        sway = round(1.2 * math.sin(math.tau * t / FRAMES + phase))
        top = (y + math.floor(speed * t)) % WRAP - 3  # -3: enter from above the edge
        for dx, dy in shape:
            if 0 <= top + dy < H:
                grid[top + dy][(x + sway + dx) % W] = colour
    for x in range(W):  # drawn last, so flakes disappear into the bank
        height = snow_height(x, t)
        for depth in range(height):
            grid[H - height + depth][x] = SNOW_BODY if depth else SNOW_TOP
    return grid


def chunk(kind, data):
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))


def pixels(grid, scale):
    return zlib.compress(b"".join(
        (b"\0" + b"".join(bytes(c) * scale for c in row)) * scale for row in grid), 9)


def header(grid, scale):
    size = struct.pack(">II", len(grid[0]) * scale, len(grid) * scale)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", size + bytes([8, 2, 0, 0, 0])), size


def png(grid, scale):
    return header(grid, scale)[0] + chunk(b"sRGB", b"\0") + chunk(b"IDAT", pixels(grid, scale)) + chunk(b"IEND", b"")


def apng(grids, scale, fps):
    head, size = header(grids[0], scale)
    out, seq = head + chunk(b"acTL", struct.pack(">II", len(grids), 0)), 0
    for i, grid in enumerate(grids):
        out += chunk(b"fcTL", struct.pack(">I", seq) + size + struct.pack(">IIHHBB", 0, 0, 1, fps, 0, 0))
        seq += 1
        if i == 0:
            out += chunk(b"IDAT", pixels(grid, scale))
        else:
            out += chunk(b"fdAT", struct.pack(">I", seq) + pixels(grid, scale))
            seq += 1
    return out + chunk(b"IEND", b"")


flakes = build_flakes()
assert render(flakes, 0) == render(flakes, FRAMES), "loop is not seamless"
grids = [render(flakes, t) for t in range(FRAMES)]
metadata = {
    "author": "Custom",
    "displayName": {"en": "Snow and Meteors", "ko": "눈과 유성의 밤"},
    "type": "color",
    "tags": [],
}
root = Path(__file__).parent
(root / NAME / "frames").mkdir(parents=True, exist_ok=True)
with zipfile.ZipFile(root / f"{NAME}.zip", "w", zipfile.ZIP_DEFLATED) as archive:
    archive.writestr("metadata.json", json.dumps(metadata, ensure_ascii=False, indent=2))
    for i, grid in enumerate(grids):
        path = f"frames/{NAME}-frame-{i}.png"
        (root / NAME / path).write_bytes(png(grid, DOT))
        archive.write(root / NAME / path, path)
(root / f"{NAME}-preview.png").write_bytes(apng(grids, 10, 8))

if len(sys.argv) > 1:  # optional: write a contact sheet of all frames to this path
    red, sheet = (200, 60, 60), []
    for r in range(0, FRAMES, 5):
        sheet += [sum((g[y] + [red] for g in grids[r:r + 5]), []) for y in range(H)]
        sheet.append([red] * len(sheet[0]))
    Path(sys.argv[1]).write_bytes(png(sheet, 5))
