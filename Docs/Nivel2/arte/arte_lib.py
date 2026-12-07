# -*- coding: utf-8 -*-
"""Utilidades de pixel art para el arte de la Torre (Nivel 2): paleta del juego (48 colores, la misma de los .aseprite
de Purr-tales), primitivas sin antialias, contorno, tramado y hojas de sprites con sus reglas de corte en JSON."""
import json
import math
import os
from PIL import Image, ImageDraw

HEX = ['110523', '1A1028', '2A1E3D', '3D2F54', '56486E', '776A8C', 'A49BB5', 'DCD6E8', '201331', '2F253A', '3C3442',
       '5A2A1A', '9C4A22', 'D9772B', 'F3A63C', 'F3C53C', 'FFF1A8', '3B0D1E', '7A1530', 'C4283C', 'F2564B', 'F7878A',
       '2B0F45', '4A1A6E', '6D3290', '9B4FC9', 'D08CF2', '0B2A3A', '10506A', '1C8C9E', '2FD3D6', '8DF7E8', 'E0FFF9',
       '12301F', '1F5A35', '3FA34D', '9BE36B', '141B3A', '23305C', '3A4F82', '6478A8', 'A3B4D6', '6B3B3A', 'C27B6A',
       'F2C1A0', '3A2218', '6B4026', '9C6A3A']
PAL = [tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) for h in HEX]


def c(i, a=255):
    return PAL[i] + (a,)


# nombres útiles
INK, NIGHT, STONE0, STONE1, STONE2, STONE3, STONE4, STONE5 = [c(i) for i in range(8)]
DUSK0, DUSK1, DUSK2 = c(8), c(9), c(10)
RUST0, RUST1, ORANGE, AMBER, GOLD, CREAM = c(11), c(12), c(13), c(14), c(15), c(16)
WINE, RED0, RED1, RED2, PINK = c(17), c(18), c(19), c(20), c(21)
VIO0, VIO1, VIO2, VIO3, VIO4 = c(22), c(23), c(24), c(25), c(26)
TEAL0, TEAL1, TEAL2, CYAN, MINT, ICE = c(27), c(28), c(29), c(30), c(31), c(32)
GRN0, GRN1, GRN2, GRN3 = c(33), c(34), c(35), c(36)
BLU0, BLU1, BLU2, BLU3, BLU4 = c(37), c(38), c(39), c(40), c(41)
WOOD0, WOOD1, WOOD2 = c(45), c(46), c(47)
CLEAR = (0, 0, 0, 0)

ZONE_ACCENT = {"A": (GOLD, RED1), "B": (CYAN, TEAL1), "C": (RED2, RED0), "D": (VIO3, VIO1), "E": (GRN3, TEAL2),
               "F": (CREAM, AMBER)}


def canvas(w, h, fill=CLEAR):
    return Image.new("RGBA", (w, h), fill)


def put(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((int(x), int(y)), col)


def rect(img, x0, y0, x1, y1, col):
    if x1 < x0 or y1 < y0:
        return
    ImageDraw.Draw(img).rectangle([x0, y0, x1, y1], fill=col)


def line(img, x0, y0, x1, y1, col):
    ImageDraw.Draw(img).line([(x0, y0), (x1, y1)], fill=col)


def ellipse(img, x0, y0, x1, y1, col, outline=None):
    if x1 < x0 or y1 < y0:
        return
    ImageDraw.Draw(img).ellipse([x0, y0, x1, y1], fill=col, outline=outline)


def poly(img, pts, col, outline=None):
    ImageDraw.Draw(img).polygon(pts, fill=col, outline=outline)


def dither(img, x0, y0, x1, y1, col, phase=0, density=2):
    """Tramado en damero (density 2) o disperso (density 3/4)."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if density == 2 and (x + y + phase) % 2 == 0:
                put(img, x, y, col)
            elif density == 4 and (x % 2 == 0) and ((y + phase) % 2 == 0):
                put(img, x, y, col)
            elif density == 3 and ((x + 2 * y + phase) % 3 == 0):
                put(img, x, y, col)


def vgrad(img, x0, y0, x1, y1, cols):
    """Degradado vertical en bandas tramadas entre colores de la paleta."""
    n = len(cols) - 1
    h = y1 - y0 + 1
    for y in range(y0, y1 + 1):
        t = (y - y0) / max(1, h - 1) * n
        k = min(int(t), n - 1)
        f = t - k
        for x in range(x0, x1 + 1):
            # tramado ordenado 4x4
            b = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]][y % 4][x % 4] / 16.0
            put(img, x, y, cols[k + 1] if f > b else cols[k])


def outline(img, col=INK):
    """Contorno de 1 px alrededor de los píxeles opacos."""
    src = img.copy()
    W, H = img.size
    px = src.load()
    for y in range(H):
        for x in range(W):
            if px[x, y][3] > 0:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                xx, yy = x + dx, y + dy
                if 0 <= xx < W and 0 <= yy < H and px[xx, yy][3] > 100:
                    img.putpixel((x, y), col)
                    break
    return img


def with_alpha(img, a):
    out = img.copy()
    al = out.split()[3].point(lambda v: v * a // 255)
    out.putalpha(al)
    return out


def tint(img, col, k):
    """Mezcla los píxeles opacos hacia col (k 0..1)."""
    out = img.copy()
    px = out.load()
    for y in range(out.height):
        for x in range(out.width):
            r, g, b, a = px[x, y]
            if a:
                px[x, y] = (int(r + (col[0] - r) * k), int(g + (col[1] - g) * k), int(b + (col[2] - b) * k), a)
    return out


def quantize(img):
    """Ajusta cada píxel opaco al color más cercano de la paleta (para que todo quede en paleta)."""
    out = img.copy()
    px = out.load()
    cache = {}
    for y in range(out.height):
        for x in range(out.width):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            k = (r, g, b)
            if k not in cache:
                cache[k] = min(PAL, key=lambda p: (p[0] - r) ** 2 + (p[1] - g) ** 2 + (p[2] - b) ** 2)
            p = cache[k]
            px[x, y] = (p[0], p[1], p[2], 255 if a > 127 else a)
    return out


# =============================================================================
# Hojas de sprites + reglas de corte
# =============================================================================
INDEX = []


def save_sheet(path, frames, fw, fh, tags=None, durations=None, pivot=(0.5, 0.5), notes="", cols=None, ppu=16,
               rows_named=None, loop=True, quant=True):
    """Guarda frames (lista de imágenes fw×fh) en una tira o rejilla y escribe <png>_reglas.json."""
    n = len(frames)
    cols = cols or n
    rows = (n + cols - 1) // cols
    sheet = canvas(fw * cols, fh * rows)
    for i, f in enumerate(frames):
        if quant:
            f = quantize(f)
        sheet.alpha_composite(f, ((i % cols) * fw, (i // cols) * fh))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    sheet.save(path)
    rules = {"archivo": os.path.basename(path), "cuadro": [fw, fh], "cuadros": n, "columnas": cols, "filas": rows,
             "pixeles_por_unidad": ppu, "pivote": list(pivot), "filtro": "Point", "compresion": "ninguna",
             "orden": "de izquierda a derecha y de arriba a abajo (como el Grid Slicer de Unity)",
             "duracion_ms": durations or [100] * n, "etiquetas": tags or {"todo": [0, n - 1]}, "bucle": loop,
             "notas": notes}
    if rows_named:
        rules["filas_nombradas"] = rows_named
    json.dump(rules, open(path[:-4] + "_reglas.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    INDEX.append({"png": path, "cuadro": [fw, fh], "cuadros": n, "notas": notes})
    return sheet


def save_image(path, img, rules):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.save(path)
    json.dump(rules, open(path[:-4] + "_reglas.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    INDEX.append({"png": path, "cuadro": list(img.size), "cuadros": 1, "notas": rules.get("notas", "")})


def rotate_px(img, ang, center=None):
    """Rotación con vecino más cercano (sin suavizado)."""
    return img.rotate(ang, resample=Image.NEAREST, center=center)
