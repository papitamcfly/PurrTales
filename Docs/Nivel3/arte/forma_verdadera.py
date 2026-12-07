"""Genera Villano_Forma_Verdadera.png: la forma verdadera del Villano (48x48 por cuadro).
0-3 flotando, 4-7 conjurando (manos arriba), 8-9 daño (destello), 10-13 aturdido, 14-19 derrota (se deshace)."""
import math, random, sys
from PIL import Image, ImageDraw
DST = sys.argv[1]
S = 48
OUT = (17, 5, 35, 255); DARK = (26, 16, 40, 255); B = (43, 15, 69, 255); C = (74, 26, 110, 255)
L = (104, 46, 148, 255); MAG = (155, 79, 201, 255); MAG2 = (208, 140, 242, 255)
RED = (196, 40, 60, 255); RED2 = (242, 86, 75, 255); BONE = (164, 155, 181, 255); BONE2 = (119, 106, 140, 255)
GOLD = (243, 197, 60, 255); WHITE = (246, 240, 255, 255)
T = (0, 0, 0, 0)

def body(img, t, hands_up=0.0, eye=1.0, rune=1.0, dim=False):
    px = img.load()
    bob = 0
    cx = 24
    # capucha + túnica: para cada fila, ancho
    for y in range(5, 44):
        if y < 18:
            dy = (17 - y) / 12.0
            half = 12.5 * math.sqrt(max(0.0, 1 - dy * dy))
        else:
            half = 12.5 + (y - 18) * 0.28
        # dobladillo rasgado y animado
        for x in range(int(cx - half), int(cx + half) + 1):
            if not (0 <= x < S): continue
            if y > 36:
                tear = 36 + 4 + 3 * math.sin(x * 1.7 + t * 1.6) + 2 * math.sin(x * 0.6 - t)
                if y > tear: continue
            u = (x - (cx - half)) / max(1.0, 2 * half)
            col = L if u < 0.18 else (C if u < 0.45 else (B if u < 0.75 else DARK))
            px[x, y] = col
    # pliegues
    for y in range(20, 40):
        for x in (18, 30):
            if px[x, y] != T: px[x, y] = B if x == 18 else DARK
    # cara: vacío
    for y in range(12, 25):
        for x in range(16, 33):
            if ((x - 24) / 7.5) ** 2 + ((y - 18) / 6.2) ** 2 <= 1.0: px[x, y] = OUT
    # ojos (tres)
    e1 = RED2 if eye > 0.6 else (RED if eye > 0.25 else B)
    e2 = RED if eye > 0.25 else B
    for (ex, ey) in ((20, 18), (27, 18)):
        px[ex, ey] = e1; px[ex + 1, ey] = e1; px[ex, ey + 1] = e2; px[ex + 1, ey + 1] = e2
    px[24, 14] = e1; px[24, 15] = e2
    # cuernos / corona
    horns = [((14, 9), (8, 1), (11, 9)), ((34, 9), (40, 1), (37, 9)), ((22, 5), (24, -1), (26, 5))]
    d = ImageDraw.Draw(img)
    for (a, tip, b) in horns:
        d.polygon([a, tip, b], fill=BONE)
        d.line([a, tip], fill=BONE2)
    # runa del pecho
    rc = MAG2 if rune > 0.66 else (MAG if rune > 0.33 else C)
    for (x, y) in ((24, 28), (23, 29), (25, 29), (24, 30), (24, 31), (22, 31), (26, 31), (24, 32), (24, 33)):
        px[x, y] = rc
    # manos espectrales
    for side in (-1, 1):
        hx = 24 + side * 19
        hy = int(round(30 - hands_up * 14 + math.sin(t * 1.3 + side) * 1.2))
        for yy in range(hy - 3, hy + 3):
            for xx in range(hx - 3, hx + 4):
                if 0 <= xx < S and 0 <= yy < S and ((xx - hx) / 3.4) ** 2 + ((yy - hy) / 3.0) ** 2 <= 1:
                    px[xx, yy] = C if side < 0 else B
        for k in (-2, 0, 2):   # garras
            for j in range(3):
                xx = hx + k; yy = hy - 3 - j if hands_up > 0.5 else hy + 3 + j
                if 0 <= xx < S and 0 <= yy < S: px[xx, yy] = BONE if j < 2 else BONE2
        if hands_up > 0.5:     # chispas de conjuro
            for j in range(4):
                a = t * 2 + j * 1.6
                sx = int(hx + math.cos(a) * 5); sy = int(hy - 6 + math.sin(a) * 3)
                if 0 <= sx < S and 0 <= sy < S: px[sx, sy] = MAG2 if j % 2 else MAG
    if dim:
        for y in range(S):
            for x in range(S):
                c = px[x, y]
                if c[3] and c not in (OUT,):
                    g = (c[0] + c[1] + c[2]) // 3
                    px[x, y] = ((c[0] + g) // 2, (c[1] + g) // 2, (c[2] + g) // 2 + 8, 255)

def outline(img):
    px = img.load(); out = img.copy(); po = out.load()
    for y in range(S):
        for x in range(S):
            if px[x, y][3]: continue
            for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)):
                xx, yy = x + dx, y + dy
                if 0 <= xx < S and 0 <= yy < S and px[xx, yy][3] and px[xx, yy] != OUT:
                    po[x, y] = OUT; break
    return out

def make(t, **kw):
    img = Image.new("RGBA", (S, S), T)
    body(img, t, **kw)
    return outline(img)

def flash(img, amount):
    px = img.load()
    for y in range(S):
        for x in range(S):
            c = px[x, y]
            if c[3]:
                px[x, y] = tuple(int(c[i] + (WHITE[i] - c[i]) * amount) for i in range(3)) + (255,)
    return img

def stars(img, t):
    px = img.load()
    for j in range(3):
        a = t + j * 2.09
        x = int(24 + math.cos(a) * 14); y = int(4 + math.sin(a) * 3)
        for dx, dy in ((0,0),(1,0),(-1,0),(0,1),(0,-1)):
            if 0 <= x+dx < S and 0 <= y+dy < S: px[x+dx, y+dy] = GOLD if (dx, dy) == (0, 0) else (255, 240, 170, 255)
    return img

def dissolve(img, k, seed=7):
    rnd = random.Random(seed)
    px = img.load()
    keep = 1.0 - k / 6.0
    for y in range(S):
        for x in range(S):
            if px[x, y][3] and rnd.random() > keep - (S - y) / S * 0.15 * k:
                px[x, y] = T
    for j in range(10 + k * 6):
        x = rnd.randrange(4, S - 4); y = rnd.randrange(2, S - 2) - k * 2
        if 0 <= y < S: px[x, y] = MAG2 if j % 3 else MAG
    return img

frames = []
for k in range(4): frames.append(make(k * 1.57, eye=1.0, rune=(1, 0.7, 0.4, 0.7)[k]))
for k in range(4): frames.append(make(k * 1.57, hands_up=1.0, eye=1.0, rune=1.0))
frames.append(flash(make(0.0, eye=1.0), 0.85)); frames.append(flash(make(0.8, eye=1.0), 0.45))
for k in range(4): frames.append(stars(make(k * 0.4, eye=0.2, rune=0.2, dim=True), k * 1.57))
for k in range(6): frames.append(dissolve(make(0.0, eye=0.2, rune=0.0, dim=True), k + 1, seed=11 + k))
sheet = Image.new("RGBA", (S * len(frames), S), T)
for i, f in enumerate(frames): sheet.alpha_composite(f, (i * S, 0))
sheet.save(DST)
print("ok", len(frames), "cuadros ->", DST)
