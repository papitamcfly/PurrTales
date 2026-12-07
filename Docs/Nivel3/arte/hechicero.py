"""Genera Hechicero.png (hechicero, versión masculina de la Hechicera) a partir de Hechicera.png.
Cuadros 32x32: 0-3 idle, 4-7 caminar, 8 salto, 9 caída, 10-13 celebrar/conjurar."""
import sys
from PIL import Image
SRC, DST = sys.argv[1], sys.argv[2]
src = Image.open(SRC).convert("RGBA")
def frame(i): return src.crop((i*32, 0, i*32+32, 32))

SKIN = (242,193,160,255); SKIN_SH = (194,123,106,255)
RECOLOR = {
    (100,120,168,255): (126, 92,176,255),   # túnica clara -> morado
    (58,79,130,255):   ( 82, 54,128,255),
    (35,48,92,255):    ( 46, 28, 84,255),
    (90,42,26,255):    ( 30, 24, 40,255),   # pelo -> negro (como el gato)
    (156,74,34,255):   ( 62, 50, 82,255),
    (217,119,43,255):  (104, 88,136,255),
    (107,59,58,255):   ( 40, 30, 52,255),   # cejas
}
BEARD = (84, 66, 98, 255); BEARD_HI = (122, 102, 140, 255); OUT = (17,5,35,255)

def face_top(f):
    ys = [y for y in range(32) for x in range(32) if f.getpixel((x,y)) == SKIN and 9 <= x <= 22]
    return min(ys)

def male(f):
    f = f.copy()
    fy = face_top(f)          # fila de la frente (11 en el cuadro 0)
    dy = fy - 11
    px = f.load()
    for y in range(32):
        for x in range(32):
            c = px[x, y]
            if c in RECOLOR: px[x, y] = RECOLOR[c]
    def put(x, y, c):
        y += dy
        if 0 <= y < 32: px[x, y] = c
    # bigote y barba corta
    for x in range(15, 18): put(x, 13, BEARD)
    for x in range(13, 20): put(x, 14, BEARD)
    put(12, 14, SKIN_SH); put(20, 14, SKIN_SH)
    put(16, 14, OUT)
    put(13, 14, BEARD_HI); put(18, 14, BEARD_HI)
    for x in range(13, 19): put(x, 15, BEARD)
    put(14, 15, BEARD_HI)
    put(15, 16, BEARD); put(16, 16, BEARD); put(17, 16, OUT); put(14, 16, OUT)
    put(15, 17, OUT); put(16, 17, OUT)
    # patillas cortas en lugar del pelo largo
    for (x, y) in ((10,14),(11,13),(11,14),(20,13),(21,14),(22,14),(20,14)):
        put(x, y, BEARD)
    return f

def shift(f, rows, dx, dy):
    out = Image.new("RGBA", (32, 32), (0,0,0,0))
    part = Image.new("RGBA", (32, 32), (0,0,0,0))
    for y in rows:
        for x in range(32):
            part.putpixel((x, y), f.getpixel((x, y)))
    return part, (dx, dy)

def compose(layers):
    out = Image.new("RGBA", (32, 32), (0,0,0,0))
    for img, (dx, dy) in layers:
        out.alpha_composite(img, (dx, dy))
    return out

def walk(base, k):
    bob = (0, 1, 0, 1)[k]; sway = (-1, 0, 1, 0)[k]
    hem, o1 = shift(base, range(25, 32), sway, 0)
    torso, o2 = shift(base, range(0, 25), 0, bob)
    img = compose([(hem, o1), (torso, o2)])
    # pies que asoman bajo el dobladillo
    foot = (30, 24, 40, 255)
    fx = (12, 19)[k % 2] + sway
    for x in range(fx, fx + 3):
        if 0 <= x < 32: img.putpixel((x, 31), foot)
    return img

def flare(base, up):
    img = base.copy()
    if up:   # salto: el dobladillo se abre
        hem, _ = shift(base, range(27, 32), 0, 0)
        left = hem.crop((0, 0, 16, 32)); right = hem.crop((16, 0, 32, 32))
        img2 = Image.new("RGBA", (32, 32), (0,0,0,0))
        top, _ = shift(base, range(0, 27), 0, 0)
        img2.alpha_composite(left, (-1, 0)); img2.alpha_composite(right, (17, 0)); img2.alpha_composite(top, (0, 0))
        # rellenar el hueco del centro
        for y in range(27, 32):
            for x in (15, 16):
                img2.putpixel((x, y), base.getpixel((x, y)))
        return img2
    else:    # caída: la túnica se recoge hacia arriba
        body, _ = shift(base, range(0, 30), 0, 1)
        img2 = Image.new("RGBA", (32, 32), (0,0,0,0))
        img2.alpha_composite(body, (0, 0))
        return img2

idle = [male(frame(i)) for i in range(4)]
cast = [male(frame(i)) for i in range(6, 10)]
frames = idle + [walk(idle[0], k) for k in range(4)] + [flare(idle[0], True), flare(idle[0], False)] + cast
sheet = Image.new("RGBA", (32 * len(frames), 32), (0,0,0,0))
for i, fr in enumerate(frames): sheet.alpha_composite(fr, (i * 32, 0))
sheet.save(DST)
print("ok", len(frames), "cuadros ->", DST)
