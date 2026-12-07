"""Genera N3_Hechizos_Jefe.png (16x16): 0-3 orbe hostil, 4-7 orbe devuelto, 8-11 meteoro, 12-15 onda de choque,
16-19 estallido; y N3_Escudo_Jefe.png (32x32): 0-3 escudo arcano, 4-7 escudo rompiéndose."""
import math, sys, random
from PIL import Image
D1, D2 = sys.argv[1], sys.argv[2]
T = (0, 0, 0, 0); OUT = (17, 5, 35, 255)

def orb(k, core, mid, rim, spark):
    img = Image.new("RGBA", (16, 16), T); px = img.load()
    r = 5.2 + (0.4 if k % 2 else 0)
    for y in range(16):
        for x in range(16):
            d = math.hypot(x - 7.5, y - 7.5)
            if d <= r: px[x, y] = core if d < 2.2 else (mid if d < r - 1.4 else rim)
            elif d <= r + 1: px[x, y] = OUT
    for j in range(2):
        a = k * math.pi / 2 + j * math.pi
        x = int(round(7.5 + math.cos(a) * 7)); y = int(round(7.5 + math.sin(a) * 7))
        if 0 <= x < 16 and 0 <= y < 16: px[x, y] = spark
    px[6, 5] = (255, 255, 255, 255); px[5, 6] = core
    return img

def meteor(k):
    img = Image.new("RGBA", (16, 16), T); px = img.load()
    for y in range(16):
        w = max(0, (y - 4) * 0.55) if y < 13 else (15 - y) * 1.6
        for x in range(16):
            if abs(x - 7.5) <= w:
                px[x, y] = (208, 140, 242, 255) if abs(x - 7.5) < w * 0.45 else (155, 79, 201, 255)
    for y in range(0, 7):   # estela
        if (y + k) % 3 != 0:
            px[7, y] = (155, 79, 201, 180); px[8, y] = (208, 140, 242, 140)
    # contorno
    out = img.copy(); po = out.load()
    for y in range(16):
        for x in range(16):
            if px[x, y][3] == 255: continue
            if px[x, y][3] == 0 and any(0 <= x+dx < 16 and 0 <= y+dy < 16 and px[x+dx, y+dy][3] == 255 for dx, dy in ((1,0),(-1,0),(0,1),(0,-1))):
                po[x, y] = OUT
    return out

def wave(k):
    img = Image.new("RGBA", (16, 16), T); px = img.load()
    for x in range(16):
        h = int(6 + 5 * math.sin((x / 15.0) * math.pi) + 1.5 * math.sin(x * 1.3 + k * 1.6))
        for y in range(16 - h, 16):
            dy = y - (16 - h)
            px[x, y] = (242, 86, 75, 255) if dy < 2 else ((196, 40, 60, 255) if dy < 5 else (74, 26, 110, 255))
        if 16 - h - 1 >= 0: px[x, 16 - h - 1] = OUT
    return img

def burst(k):
    img = Image.new("RGBA", (16, 16), T); px = img.load()
    r = 2 + k * 1.8
    for y in range(16):
        for x in range(16):
            d = math.hypot(x - 7.5, y - 7.5)
            if abs(d - r) < 0.9: px[x, y] = (255, 240, 170, 255) if k < 2 else (208, 140, 242, 255)
            elif d < r - 1 and k == 0: px[x, y] = (255, 255, 255, 255)
    return img

frames = [orb(k, (255, 214, 240, 255), (242, 86, 75, 255), (196, 40, 60, 255), (208, 140, 242, 255)) for k in range(4)]
frames += [orb(k, (255, 255, 230, 255), (243, 197, 60, 255), (47, 211, 214, 255), (141, 247, 232, 255)) for k in range(4)]
frames += [meteor(k) for k in range(4)] + [wave(k) for k in range(4)] + [burst(k) for k in range(4)]
sheet = Image.new("RGBA", (16 * len(frames), 16), T)
for i, f in enumerate(frames): sheet.alpha_composite(f, (i * 16, 0))
sheet.save(D1)

def shield(k, broken=0):
    img = Image.new("RGBA", (32, 32), T); px = img.load()
    rnd = random.Random(k)
    for y in range(32):
        for x in range(32):
            d = math.hypot(x - 15.5, y - 15.5)
            a = math.atan2(y - 15.5, x - 15.5)
            if 13.2 <= d <= 15.2:
                if broken and (int((a + 3.2) * 3 + k) % 3 == 0 or rnd.random() < broken * 0.18): continue
                hi = (math.sin(a * 3 + k * 1.57) > 0.55)
                px[x, y] = (141, 247, 232, 230) if hi else (47, 211, 214, 200)
            elif 11.5 <= d < 13.2 and not broken:
                if (int((a + 3.2) * 4 + k) % 4) == 0: px[x, y] = (208, 140, 242, 150)
    return img
sf = [shield(k) for k in range(4)] + [shield(k, broken=k + 1) for k in range(4)]
s2 = Image.new("RGBA", (32 * len(sf), 32), T)
for i, f in enumerate(sf): s2.alpha_composite(f, (i * 32, 0))
s2.save(D2)
print("ok", len(frames), len(sf))
