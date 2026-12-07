# -*- coding: utf-8 -*-
"""Piezas de la Torre: versión v2 (más cuadros, brillos y avisos) de lo que ya existía y arte de los elementos nuevos.
Todo a 16 px por tile con la paleta del juego; cada hoja trae su _reglas.json."""
import math
import random
from PIL import Image
from arte_lib import *

ART = None   # carpeta Art/Purr-tales (la fija genera_arte_torre.py)


def load(p):
    return Image.open(p).convert("RGBA")


def crop(sheet, i, fw, fh, row=0):
    return sheet.crop((i * fw, row * fh, i * fw + fw, row * fh + fh))


def shift(im, dx, dy):
    out = canvas(*im.size)
    out.alpha_composite(im, (dx, dy)) if dx >= 0 and dy >= 0 else out.paste(im, (dx, dy), im)
    return out


def recolor(im, mapping):
    out = im.copy()
    px = out.load()
    for y in range(out.height):
        for x in range(out.width):
            p = px[x, y]
            if p[3] and p[:3] in mapping:
                px[x, y] = mapping[p[:3]] + (p[3],)
    return out


def sparkle(im, x, y, col=CREAM, big=False):
    put(im, x, y, col)
    if big:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            put(im, x + dx, y + dy, col[:3] + (180,))


# =============================================================================
# Existentes, versión v2
# =============================================================================
def armadura_v2():
    src = load(ART + "/Nivel2_Torre/N2_Armadura_Animada.png")
    f = [crop(src, i, 24, 24) for i in range(11)]
    eye_hi = {PAL[19]: PAL[21], PAL[20]: PAL[16]}
    out = []
    # patrulla: 4 originales + 2 intermedios con rebote de 1 px; los ojos parpadean
    pat = [f[0], shift(f[0], 0, 1), f[1], f[2], shift(f[2], 0, 1), f[3]]
    for i, im in enumerate(pat):
        out.append(recolor(im, eye_hi) if i % 3 == 0 else im)
    # aviso de giro: se detiene, levanta la espada, ojos encendidos y "!" de aviso
    for i, base in enumerate([f[0], f[4], f[4], f[5]]):
        im = recolor(base, eye_hi)
        if i >= 1:
            rect(im, 11, 0, 12, 2, GOLD)
            put(im, 11, 4, GOLD)
            put(im, 12, 4, GOLD)
            if i == 2:
                sparkle(im, 16, 3, CREAM, True)
        out.append(im)
    # derribo: 4 originales + piezas que se esparcen y se desvanecen
    out += [f[7], f[8], f[9], f[10]]
    last = f[10]
    for k in range(4):
        im = canvas(24, 24)
        pieces = [(4, 16, 6, 4), (12, 18, 5, 3), (17, 17, 4, 4), (9, 21, 4, 2)]
        for j, (x, y, w, h) in enumerate(pieces):
            dx = (j - 1.5) * (k + 1) * 1.2
            dy = min(22 - y, k * 1)
            rect(im, int(x + dx), int(y + dy), int(x + dx) + w - 1, int(y + dy) + h - 1, STONE3 if j % 2 else STONE4)
        for j in range(k + 2):
            put(im, 4 + j * 4, 22 - (k % 2), STONE5[:3] + (150,))
        out.append(with_alpha(outline(im), 255 - k * 55))
    tags = {"patrulla": [0, 5], "aviso_giro": [6, 9], "derribo": [10, 17]}
    dur = [140, 140, 140, 140, 140, 140, 100, 100, 100, 100, 80, 80, 90, 100, 110, 120, 130, 140]
    return out, tags, dur


def pinchos_v2():
    src = load(ART + "/Nivel2_Torre/N2_Pinchos_Hierro.png")
    frames = []
    # brillo que recorre las puntas (fila = dirección ^ v > <)
    tips = {0: [(2, 3), (7, 3), (12, 3)], 1: [(2, 12), (7, 12), (12, 12)], 2: [(12, 2), (12, 7), (12, 12)],
            3: [(3, 2), (3, 7), (3, 12)]}
    for d in range(4):
        base = crop(src, d, 16, 16)
        for k in range(4):
            im = base.copy()
            if k > 0:
                x, y = tips[d][k - 1]
                # busca el píxel opaco más cercano a la punta para el destello
                best = None
                for yy in range(16):
                    for xx in range(16):
                        if im.getpixel((xx, yy))[3] and (best is None or abs(xx - x) + abs(yy - y) < best[0]):
                            best = (abs(xx - x) + abs(yy - y), xx, yy)
                if best:
                    sparkle(im, best[1], best[2], CREAM)
            frames.append(im)
    return frames


def desmorona_v2():
    src = load(ART + "/Nivel2_Torre/N2_Plataforma_Desmorona.png")
    f = [crop(src, i, 16, 16) for i in range(8)]
    out = [f[0], f[0].copy()]
    sparkle(out[1], 12, 3, STONE5)
    for i, dx in enumerate((-1, 1, -1, 1)):                     # tiembla 0.5 s con polvo
        im = shift(f[min(1 + i // 2, 2)], dx if dx > 0 else 0, 0) if dx > 0 else f[min(1 + i // 2, 2)].crop((1, 0, 16, 16)).resize((15, 16))
        frame = canvas(16, 16)
        frame.alpha_composite(f[min(1 + i // 2, 2)], (max(dx, 0), 0)) if dx > 0 else frame.alpha_composite(
            f[min(1 + i // 2, 2)].crop((1, 0, 16, 16)), (0, 0))
        for k in range(i + 1):
            put(frame, 2 + k * 3, 14 + (k % 2), STONE5[:3] + (170,))
        out.append(frame)
    out += [f[3], f[4], f[5], f[6], f[7]]                      # se rompe y cae
    ghost = with_alpha(f[0], 90)                               # aviso de regreso (0.3 s)
    out += [ghost, canvas(16, 16)]
    tags = {"quieta": [0, 1], "tiembla": [2, 5], "se_rompe": [6, 10], "regreso_aviso": [11, 12]}
    dur = [400, 120, 120, 120, 130, 130, 80, 80, 90, 100, 120, 150, 150]
    return out, tags, dur


def plataformas_v2():
    frames = []
    for variant in range(2):
        for part in range(3):                                   # izquierda, centro, derecha
            im = canvas(16, 16)
            rect(im, 0, 0, 15, 5, STONE3)
            line(im, 0, 0, 15, 0, STONE5)
            line(im, 0, 5, 15, 5, STONE1)
            for x in (3, 12):
                put(im, x, 2, STONE5)                             # remaches
                put(im, x, 3, STONE1)
            if variant == 1:
                rect(im, 0, 6, 15, 7, WOOD1)                     # tablón de madera debajo
                line(im, 0, 7, 15, 7, WOOD0)
            if part == 0:
                rect(im, 0, 0, 1, 7, STONE2)
                poly(im, [(2, 6), (6, 6), (2, 12)], STONE2)        # ménsula
            if part == 2:
                rect(im, 14, 0, 15, 7, STONE2)
                poly(im, [(13, 6), (9, 6), (13, 12)], STONE2)
            frames.append(outline(im))
    return frames


def cadena_frames():
    frames = []
    for f in range(4):
        im = canvas(8, 32)
        sway = [0, 1, 0, -1][f]
        for k in range(8):
            y = k * 4
            x = 3 + round(sway * k / 7.0)
            if k % 2 == 0:
                rect(im, x - 1, y, x + 1, y + 3, STONE3)
                put(im, x, y + 1, NIGHT)
                put(im, x, y + 2, NIGHT)
            else:
                rect(im, x, y, x, y + 3, STONE4)
        frames.append(outline(im))
    return frames


def superficie_brillo():
    frames = []
    for f in range(6):
        im = canvas(16, 16)
        k = f * 6 - 6
        for i in range(-16, 16):
            x, y = k + i, i + 8
            for w in range(2):
                if 0 <= x + w < 16 and 0 <= 15 - y < 16:
                    put(im, x + w, 15 - (y % 16), ICE[:3] + (120,))
        frames.append(im)
    return frames


def orbe_frames(double=False):
    idle = []
    for f in range(8):
        im = canvas(16, 16)
        r = 5 + (1 if f in (3, 4) else 0)
        ellipse(im, 8 - r - 1, 8 - r - 1, 8 + r, 8 + r, TEAL2[:3] + (90,))
        ellipse(im, 3, 3, 12, 12, CYAN, outline=TEAL1)
        ellipse(im, 5, 5, 10, 10, MINT)
        rect(im, 6, 5, 7, 6, ICE)
        a = f * math.pi / 4
        sparkle(im, int(8 + math.cos(a) * 6.5), int(8 + math.sin(a) * 6.5), ICE)
        if double:
            ellipse(im, 1, 1, 14, 14, None, outline=ICE)
            sparkle(im, int(8 - math.cos(a) * 6.5), int(8 - math.sin(a) * 6.5), CREAM)
        idle.append(outline(im, TEAL0))
    burst = []
    for k in range(4):
        im = canvas(16, 16)
        r = 3 + k * 2
        ellipse(im, 8 - r, 8 - r, 7 + r, 7 + r, None, outline=ICE if k < 2 else MINT)
        for j in range(6):
            a = j * math.pi / 3 + k * 0.3
            put(im, int(8 + math.cos(a) * (r + 1)), int(8 + math.sin(a) * (r + 1)), CYAN)
        burst.append(with_alpha(im, 255 - k * 50))
    ghost = with_alpha(idle[0], 70)
    return idle + burst + [ghost]


def engrane_elevador():
    frames = []
    for part in range(3):
        im = canvas(16, 16)
        rect(im, 0, 0, 15, 15, STONE2)
        rect(im, 0, 0, 15, 3, STONE3)
        line(im, 0, 0, 15, 0, STONE5)
        rect(im, 0, 12, 15, 15, WOOD1)
        line(im, 0, 12, 15, 12, WOOD2)
        for x in range(2, 16, 5):
            put(im, x, 13, GOLD)
        frames.append(outline(im) if part != 1 else im)
    for k in range(4):                                          # engrane girando (encaja en los lados)
        g = gear_small(k * (math.pi / 8) / 2)
        frames.append(g)
    for k in range(3):                                          # chispas al arrancar
        im = canvas(16, 16)
        rnd = random.Random(k)
        for j in range(5 - k):
            x, y = 8 + rnd.randint(-6, 6), 12 - rnd.randint(0, 8)
            put(im, x, y, GOLD if j % 2 else CREAM)
        frames.append(im)
    return frames


def gear_small(ang):
    im = canvas(16, 16)
    pts = []
    for k in range(16):
        a = ang + k * math.pi / 8
        rr = 7 if k % 2 == 0 else 5
        pts.append((7.5 + math.cos(a) * rr, 7.5 + math.sin(a) * rr))
    poly(im, pts, AMBER, outline=RUST0)
    ellipse(im, 4, 4, 11, 11, GOLD)
    ellipse(im, 6, 6, 9, 9, RUST1)
    put(im, int(7.5 + math.cos(ang) * 2), int(7.5 + math.sin(ang) * 2), CREAM)
    return im


def sierra_frames():
    out = []
    for f in range(4):
        im = canvas(24, 24)
        pts = []
        for k in range(24):
            a = f * (math.pi / 12) / 2 + k * math.pi / 12
            rr = 11 if k % 2 == 0 else 8
            pts.append((11.5 + math.cos(a) * rr, 11.5 + math.sin(a) * rr))
        poly(im, pts, STONE4, outline=NIGHT)
        ellipse(im, 4, 4, 19, 19, STONE5)
        ellipse(im, 6, 6, 17, 17, STONE4)
        ellipse(im, 9, 9, 14, 14, STONE2)
        a = f * math.pi / 2
        line(im, 11 + math.cos(a) * 3, 11 + math.sin(a) * 3, 11 + math.cos(a) * 7, 11 + math.sin(a) * 7, ICE)
        out.append(im)
    for k in range(3):
        im = canvas(24, 24)
        for j in range(4 + k):
            a = -math.pi / 2 + (j - 2) * 0.5
            L = 4 + k * 3
            put(im, int(12 + math.cos(a) * L), int(22 + math.sin(a) * L), GOLD if j % 2 else ORANGE)
        out.append(im)
    return out


def pendulo_frames():
    blade = canvas(32, 24)
    poly(blade, [(2, 6), (29, 6), (25, 18), (16, 22), (6, 18)], STONE4, outline=NIGHT)
    poly(blade, [(4, 7), (27, 7), (24, 12), (7, 12)], STONE5)
    line(blade, 6, 18, 25, 18, ICE)
    rect(blade, 13, 0, 18, 7, STONE2)
    ellipse(blade, 14, 1, 17, 4, NIGHT)
    frames = [blade]
    for k in range(3):                                          # destello que recorre el filo
        im = blade.copy()
        x = 8 + k * 7
        sparkle(im, x, 18, CREAM, True)
        frames.append(im)
    link = canvas(32, 24)
    for y in (2, 10):
        rect(link, 14, y, 17, y + 5, STONE3)
        rect(link, 15, y + 1, 16, y + 4, NIGHT)
    line(link, 15, 7, 16, 10, STONE4)
    frames.append(outline(link))
    return frames


def brasero_frames():
    out = []
    base = canvas(16, 48)
    rect(base, 3, 40, 12, 44, STONE2)
    rect(base, 2, 38, 13, 40, STONE3)
    line(base, 2, 38, 13, 38, STONE5)
    rect(base, 5, 45, 10, 47, STONE1)
    for x in (4, 8, 11):
        put(base, x, 42, RUST1)
    for f in range(6):                                          # llamarada de 3 tiles (hacia arriba; se rota en Unity)
        im = base.copy()
        sway = [0, 1, 0, -1, 0, 1][f]
        h = 34 + [0, 2, 1, 3, 1, 2][f]
        poly(im, [(3, 38), (12, 38), (9 + sway, 38 - h * 0.6), (8 + sway, 38 - h)], RED1)
        poly(im, [(4, 38), (11, 38), (8 + sway, 38 - h * 0.7)], ORANGE)
        poly(im, [(6, 38), (10, 38), (8 + sway, 38 - h * 0.45)], GOLD)
        poly(im, [(7, 38), (9, 38), (8, 38 - h * 0.2)], CREAM)
        out.append(im)
    for f in range(4):                                          # aviso: chispas 0.3 s antes
        im = base.copy()
        rnd = random.Random(f)
        for j in range(3 + f):
            put(im, 8 + rnd.randint(-4, 4), 36 - rnd.randint(0, 6 + f * 2), GOLD if j % 2 else ORANGE)
        out.append(im)
    out.append(base)
    return out


def pinchos_retractiles():
    src = load(ART + "/Nivel2_Torre/N2_Pinchos_Hierro.png")
    up = crop(src, 0, 16, 16)
    out = []
    for k, dy in enumerate((16, 14, 9, 0)):                     # escondido, asoma 2 px, a medias, fuera
        im = canvas(16, 16)
        rect(im, 0, 14, 15, 15, STONE1)
        line(im, 0, 14, 15, 14, STONE2)
        sp = up.crop((0, 0, 16, 16 - dy)) if dy < 16 else None
        if sp:
            im.alpha_composite(sp, (0, dy))
        if k == 1:
            for x in (2, 7, 12):
                put(im, x, 13, GOLD)                            # brillo de aviso 0.2 s antes
        out.append(im)
    im = out[3].copy()
    sparkle(im, 7, 3, CREAM)
    out.append(im)
    return out


def ballesta_frames():
    out = []
    for k, tension in enumerate((0, 1, 2, 0, 0)):
        im = canvas(16, 16)
        rect(im, 1, 6, 11, 9, WOOD1)                             # culata (mira a la derecha)
        line(im, 1, 6, 11, 6, WOOD2)
        bend = tension
        line(im, 12 - bend, 1, 14, 7, STONE4)                      # arco
        line(im, 12 - bend, 14, 14, 8, STONE4)
        line(im, 12 - bend, 1, 6 - bend * 2, 7, CREAM)             # cuerda
        line(im, 12 - bend, 14, 6 - bend * 2, 8, CREAM)
        if k in (0, 1, 2):
            line(im, 5 - bend * 2, 7, 13, 7, STONE5)               # virote cargado
        if k == 3:
            for j in range(3):
                put(im, 14 + 0, 4 + j * 4, GOLD)                 # destello del disparo
        out.append(outline(im))
    bolt = canvas(16, 16)
    line(bolt, 1, 7, 13, 7, WOOD2)
    poly(bolt, [(12, 5), (15, 7), (12, 9)], STONE5)
    line(bolt, 1, 6, 3, 6, RED1)
    line(bolt, 1, 8, 3, 8, RED1)
    out.append(outline(bolt))
    stuck = canvas(16, 16)                                      # clavado (con polvo)
    line(stuck, 3, 7, 15, 7, WOOD2)
    line(stuck, 3, 6, 5, 6, RED1)
    line(stuck, 3, 8, 5, 8, RED1)
    for j in range(3):
        put(stuck, 15 - j, 4 + j * 3, STONE4)
    out.append(outline(stuck))
    return out


def bloques_campana():
    out = []
    for col, hi, dark in ((BLU2, BLU4, BLU0), (ORANGE, GOLD, RUST0)):
        im = canvas(16, 16)
        rect(im, 0, 0, 15, 15, col)
        rect(im, 1, 1, 14, 2, hi)
        line(im, 0, 15, 15, 15, dark)
        line(im, 15, 0, 15, 15, dark)
        ellipse(im, 5, 5, 10, 10, hi)                            # campanita grabada
        put(im, 7, 11, dark)
        out.append(outline(im, INK))
        off = canvas(16, 16)
        for k in range(0, 16, 3):
            for (x, y) in ((k, 0), (k, 15), (0, k), (15, k)):
                put(off, x, y, col)
        put(off, 7, 7, col[:3] + (120,))
        put(off, 8, 8, col[:3] + (120,))
        out.append(off)
    for k in range(3):                                          # destello del cambio
        im = canvas(16, 16)
        r = 2 + k * 3
        rect(im, 8 - r, 8 - r, 7 + r, 7 + r, None)
        ImageDraw.Draw(im).rectangle([8 - r, 8 - r, 7 + r, 7 + r], outline=CREAM)
        out.append(with_alpha(im, 255 - k * 70))
    return out


def resorte_frames():
    out = []
    for k, h in enumerate((10, 6, 12, 10)):                      # quieto, comprimido, estirado, regreso
        im = canvas(16, 16)
        rect(im, 2, 13, 13, 15, RUST1)
        line(im, 2, 13, 13, 13, AMBER)
        top = 13 - h
        for j in range(3):
            y = 13 - (j + 1) * h // 4
            line(im, 3, y, 12, y - 1, GOLD)
        rect(im, 1, top, 14, top + 2, AMBER)
        line(im, 1, top, 14, top, CREAM)
        out.append(outline(im))
    for k in range(4):                                          # polea del contrapeso
        out.append(gear_small(k * math.pi / 16))
    return out


def rejas_barrera():
    out = []
    im = canvas(16, 16)
    for x in (2, 7, 12):
        rect(im, x, 0, x + 1, 15, STONE3)
        put(im, x, 0, STONE5)
    line(im, 0, 1, 15, 1, STONE2)
    line(im, 0, 14, 15, 14, STONE2)
    out.append(im)
    for f in range(6):                                          # barrera arcana: ondas moradas
        im = canvas(16, 16)
        for y in range(16):
            x = 7 + int(round(2 * math.sin((y + f * 2) * math.pi / 8)))
            put(im, x, y, VIO4)
            put(im, x - 1, y, VIO3[:3] + (160,))
            put(im, x + 1, y, VIO2[:3] + (120,))
        for j in range(2):
            put(im, 4 + (f * 3 + j * 7) % 9, (f * 5 + j * 9) % 16, CREAM[:3] + (200,))
        out.append(im)
    return out


def aplastador_frames():
    out = []
    for f in range(6):
        im = canvas(32, 32)
        rect(im, 1, 1, 30, 30, STONE2)
        rect(im, 1, 1, 30, 3, STONE4)
        line(im, 1, 30, 30, 30, NIGHT)
        for y in (10, 20):
            line(im, 2, y, 29, y, STONE1)
        eyes = f >= 1 and f <= 3
        for x in (7, 21):
            rect(im, x, 9, x + 4, 13, RED1 if eyes else STONE1)
            if eyes:
                rect(im, x + 1, 10, x + 2, 11, GOLD if f == 2 else RED2)
        rect(im, 9, 22, 22, 24, NIGHT)                           # boca de piedra
        for x in range(10, 22, 3):
            put(im, x, 22, STONE4)
        if f >= 4:
            for j in range(6):
                put(im, 2 + j * 5 + (f % 2), 31, STONE5[:3] + (180,))   # polvo al golpear
        out.append(outline(im))
    return out


def niebla_frames():
    out = []
    for f in range(6):
        im = canvas(64, 16)
        for x in range(64):
            top = 5 + int(round(2 * math.sin((x + f * 4) * math.pi / 16) + math.sin((x * 3 + f * 7) * math.pi / 32)))
            for y in range(top, 16):
                col = VIO2 if y < top + 2 else VIO1
                put(im, x, y, col[:3] + (200 if y < top + 2 else 170,))
            if (x + f) % 9 == 0:
                put(im, x, top - 2, VIO4[:3] + (200,))
        out.append(im)
    return out


def farol_torre():
    out = []
    for f in range(10):
        im = canvas(16, 32)
        rect(im, 7, 10, 8, 30, STONE2)
        rect(im, 4, 29, 11, 31, STONE3)
        rect(im, 4, 2, 11, 10, NIGHT)
        ImageDraw.Draw(im).rectangle([4, 2, 11, 10], outline=STONE3)
        poly(im, [(3, 2), (12, 2), (8, -1)], STONE3)
        lit = f >= 3
        if lit:
            k = (f - 3)
            col = [VIO2, VIO3, VIO4, VIO3][k % 4] if k < 3 else [VIO3, VIO4][f % 2]
            rect(im, 5, 3, 10, 9, col)
            put(im, 7, 5, CREAM)
            if f in (4, 6, 8):
                sparkle(im, 13, 1 + f % 3, VIO4)
        else:
            rect(im, 5, 3, 10, 9, DUSK2)
        out.append(im)
    return out


# =============================================================================
# Elementos nuevos
# =============================================================================
def runa_frames():
    out = []
    for f in range(6):
        im = canvas(16, 16)
        rect(im, 0, 0, 15, 15, STONE2)
        rect(im, 0, 0, 15, 2, STONE3)
        line(im, 0, 0, 15, 0, STONE5)
        glow = TEAL2 if f < 4 else CYAN
        for k in range(2):                                      # flechas → que se deslizan
            x = (k * 8 + f * 2) % 16
            for d in range(3):
                put(im, (x + d) % 16, 6 + d, glow)
                put(im, (x + d) % 16, 12 - d, glow)
        if f >= 4:
            dither(im, 1, 3, 14, 14, MINT[:3] + (255,), phase=f, density=4)
        out.append(im)
    return out


def senda_frames():
    out = []
    for f in range(2):                                          # apagada: contorno punteado
        im = canvas(16, 16)
        for x in range(0, 16, 2):
            put(im, (x + f) % 16, 0, TEAL2[:3] + (180,))
            put(im, (x + f + 1) % 16, 5, TEAL1[:3] + (140,))
        out.append(im)
    for f in range(4):                                          # encendida: cristal de luz con prisa
        im = canvas(16, 16)
        rect(im, 0, 0, 15, 5, CYAN[:3] + (220,))
        line(im, 0, 0, 15, 0, ICE)
        line(im, 0, 5, 15, 5, TEAL1)
        for k in range(3):
            x = (k * 6 + f * 4) % 16
            line(im, x, 2, x + 2, 2, ICE)
        for k in range(2):
            put(im, (f * 5 + k * 8) % 16, 7 + k, MINT[:3] + (160,))
        out.append(im)
    return out


def velo_frames():
    out = []
    for f in range(6):
        im = canvas(16, 16)
        for y in range(16):
            for x in range(3, 13):
                w = math.sin((y + f * 3) * math.pi / 6 + x * 0.4)
                if w > 0.2:
                    put(im, x, y, CYAN[:3] + (90,))
                elif w > -0.4:
                    put(im, x, y, TEAL2[:3] + (60,))
            put(im, 7 + int(round(math.sin((y + f * 2) * math.pi / 4))), y, ICE[:3] + (200,))
        out.append(im)
    return out


def escarcha_frames():
    out = []
    for part in range(3):
        im = canvas(16, 16)
        rect(im, 0, 0, 15, 15, BLU2)
        rect(im, 0, 0, 15, 3, BLU4)
        line(im, 0, 0, 15, 0, ICE)
        for (x, y) in ((3, 6), (9, 9), (12, 5), (5, 12)):
            line(im, x, y, x + 2, y + 1, BLU3)
        if part == 0:
            rect(im, 0, 0, 1, 15, BLU1)
        if part == 2:
            rect(im, 14, 0, 15, 15, BLU1)
        out.append(im)
    for f in range(4):                                          # brillo que corre por la escarcha
        im = canvas(16, 16)
        x = f * 5
        line(im, x, 1, x + 3, 1, ICE)
        put(im, x + 1, 0, CREAM)
        out.append(im)
    return out


def espejo_frames():
    out = []
    for f in range(4):
        im = canvas(16, 16)
        poly(im, [(0, 15), (3, 15), (15, 3), (15, 0), (12, 0), (0, 12)], STONE5)
        poly(im, [(1, 14), (2, 14), (14, 2), (14, 1), (13, 1), (1, 13)], ICE)
        rect(im, 0, 13, 2, 15, VIO2)                             # monturas arcanas
        rect(im, 13, 0, 15, 2, VIO2)
        x = 3 + f * 3
        sparkle(im, x, 15 - x - 1, CREAM, f == 2)
        out.append(outline(im, NIGHT))
    return out


def burbuja_frames():
    out = []
    for f in range(6):                                          # flotando
        im = canvas(24, 24)
        r = 9 + (1 if f in (2, 3) else 0)
        ellipse(im, 12 - r, 12 - r, 11 + r, 11 + r, CYAN[:3] + (70,), outline=MINT)
        ellipse(im, 12 - r + 2, 12 - r + 2, 11 + r - 2, 11 + r - 2, None, outline=TEAL2[:3] + (160,))
        rect(im, 7, 6, 9, 7, ICE)
        a = f * math.pi / 3
        sparkle(im, int(12 + math.cos(a) * (r - 1)), int(12 + math.sin(a) * (r - 1)), ICE)
        out.append(im)
    for f in range(4):                                          # atrapa (se aprieta)
        im = canvas(24, 24)
        r = 9 - f
        ellipse(im, 12 - r, 12 - r, 11 + r, 11 + r, MINT[:3] + (110,), outline=ICE)
        for j in range(4):
            a = j * math.pi / 2 + f * 0.4
            put(im, int(12 + math.cos(a) * (r + 2)), int(12 + math.sin(a) * (r + 2)), CYAN)
        out.append(im)
    for f in range(4):                                          # estalla
        im = canvas(24, 24)
        r = 6 + f * 3
        for j in range(10):
            a = j * math.pi / 5
            put(im, int(12 + math.cos(a) * r), int(12 + math.sin(a) * r), MINT if f < 2 else CYAN)
            put(im, int(12 + math.cos(a) * (r - 1)), int(12 + math.sin(a) * (r - 1)), ICE[:3] + (150,))
        out.append(with_alpha(im, 255 - f * 50))
    for f in range(3):                                          # reaparece
        im = canvas(24, 24)
        r = 3 + f * 3
        ellipse(im, 12 - r, 12 - r, 11 + r, 11 + r, CYAN[:3] + (40 + f * 15,), outline=MINT[:3] + (120 + f * 40,))
        out.append(im)
    return out


def canon_frames():
    out = []
    for f in range(12):
        im = canvas(24, 24)
        # soporte
        poly(im, [(4, 22), (19, 22), (16, 15), (7, 15)], WOOD1)
        line(im, 4, 22, 19, 22, WOOD0)
        # caño de bronce (mira a la derecha; Unity lo rota)
        recoil = 2 if f in (8, 9) else (1 if f == 10 else 0)
        rect(im, 4 - recoil, 8, 19 - recoil, 15, AMBER)
        rect(im, 4 - recoil, 8, 19 - recoil, 9, GOLD)
        line(im, 4 - recoil, 15, 19 - recoil, 15, RUST1)
        rect(im, 18 - recoil, 7, 21 - recoil, 16, GOLD)          # boca
        rect(im, 20 - recoil, 9, 21 - recoil, 14, RUST0)
        for x in (8, 13):
            line(im, x - recoil, 8, x - recoil, 15, RUST1)         # aros grabados
        ellipse(im, 1 - recoil, 9, 6 - recoil, 14, AMBER, outline=RUST1)   # campana trasera
        if 4 <= f < 8:                                          # carga: la campana brilla al compás
            k = f - 4
            for j in range(k + 1):
                put(im, 9 + j * 3 - recoil, 11, CREAM)
            sparkle(im, 3 - recoil, 11, CREAM, k >= 2)
        if f in (8, 9):                                         # fogonazo
            for j in range(5):
                put(im, 22, 8 + j * 2, CREAM if j % 2 else GOLD)
            put(im, 23, 11, CREAM)
        if f < 4:
            put(im, 10, 9, CREAM if f % 2 else GOLD)
        out.append(outline(im))
    return out


def eco_frames():
    out = []
    for ry in range(3):                                         # 9 piezas: bloque rúnico de cualquier tamaño
        for rx in range(3):
            im = canvas(16, 16)
            rect(im, 0, 0, 15, 15, VIO1)
            dither(im, 0, 0, 15, 15, VIO0, density=4)
            if ry == 0:
                rect(im, 0, 0, 15, 2, VIO2)
                line(im, 0, 0, 15, 0, VIO4)
            if ry == 2:
                line(im, 0, 15, 15, 15, INK)
            if rx == 0:
                rect(im, 0, 0, 1, 15, VIO2)
            if rx == 2:
                line(im, 15, 0, 15, 15, INK)
            if rx == 1 and ry == 1:
                for d in range(1, 4):                           # runa del eco (ondas)
                    ellipse(im, 8 - d * 2, 8 - d * 2, 7 + d * 2, 7 + d * 2, None, outline=VIO3 if d % 2 else VIO4)
            out.append(im)
    for f in range(4):                                          # pulso al deslizarse (encima del bloque)
        im = canvas(16, 16)
        r = 2 + f * 2
        ellipse(im, 8 - r, 8 - r, 7 + r, 7 + r, None, outline=VIO4[:3] + (220 - f * 40,))
        out.append(im)
    return out


def gong_frames():
    out = []
    for f in range(8):
        im = canvas(24, 32)
        rect(im, 1, 0, 22, 2, WOOD1)                             # marco
        rect(im, 1, 0, 2, 31, WOOD1)
        rect(im, 21, 0, 22, 31, WOOD1)
        line(im, 1, 0, 22, 0, WOOD2)
        sw = 0 if f < 2 else int(round(2 * math.sin((f - 2) * math.pi / 2.5) * (1 - (f - 2) / 6)))
        line(im, 8, 2, 8 + sw, 6, STONE3)
        line(im, 15, 2, 15 + sw, 6, STONE3)
        ellipse(im, 4 + sw, 6, 19 + sw, 21, AMBER, outline=RUST1)
        ellipse(im, 7 + sw, 9, 16 + sw, 18, GOLD)
        ellipse(im, 10 + sw, 12, 13 + sw, 15, AMBER)
        if f >= 2:                                              # ondas de sonido
            r = 9 + (f - 2) * 2
            ImageDraw.Draw(im).arc([11 + sw - r, 13 - r, 11 + sw + r, 13 + r], 300, 60, fill=CREAM[:3] + (220 - (f - 2) * 30,))
            ImageDraw.Draw(im).arc([11 + sw - r, 13 - r, 11 + sw + r, 13 + r], 120, 240, fill=CREAM[:3] + (220 - (f - 2) * 30,))
        if f == 1:
            sparkle(im, 7, 9, CREAM, True)                       # brillo de "golpéame"
        out.append(im)
    return out


def rejas_runicas():
    out = []
    for f in range(6):                                          # cerrada (0) → abierta (5)
        im = canvas(16, 16)
        k = f / 5.0
        for x in (2, 7, 12):
            top = int(16 * k)
            if top < 16:
                rect(im, x, top, x + 1, 15, STONE3)
                put(im, x, top, VIO4)
        if f == 0:
            for y in (4, 11):
                line(im, 0, y, 15, y, VIO3)
            put(im, 7, 7, VIO4)
            put(im, 8, 8, VIO4)
        out.append(im)
    return out


def llave_frames():
    out = []
    for f in range(6):
        im = canvas(16, 16)
        dy = [0, -1, -1, 0, 1, 1][f]
        ellipse(im, 2, 4 + dy, 8, 10 + dy, GOLD, outline=RUST1)
        ellipse(im, 4, 6 + dy, 6, 8 + dy, None, outline=RUST0)
        rect(im, 8, 6 + dy, 14, 8 + dy, GOLD)
        rect(im, 11, 9 + dy, 12, 10 + dy, GOLD)
        rect(im, 13, 9 + dy, 14, 11 + dy, GOLD)
        line(im, 8, 6 + dy, 14, 6 + dy, CREAM)
        if f in (1, 4):
            sparkle(im, 3, 3 + dy, CREAM)
        out.append(outline(im))
    return out


def cerradura_frames():
    out = []
    for f in range(6):                                          # cerrada → se abre (se hunde en el piso)
        im = canvas(16, 16)
        drop = f * 3
        if drop < 16:
            rect(im, 1, drop, 14, 15, STONE2)
            rect(im, 1, drop, 14, min(drop + 1, 15), STONE4)
            rect(im, 3, drop + 2, 12, min(drop + 13, 15), AMBER)
            ellipse(im, 6, drop + 4, 9, drop + 7, INK)
            rect(im, 7, drop + 7, 8, min(drop + 10, 15), INK)
        if f == 1:
            sparkle(im, 12, 1, CREAM, True)
        out.append(im)
    return out


def levedad_frames():
    out = []
    for f in range(6):                                          # motas que suben despacio
        im = canvas(16, 16)
        for j in range(4):
            x = (j * 5 + 2) % 16
            y = (15 - (f * 2 + j * 4)) % 16
            put(im, x, y, VIO4[:3] + (170,))
            put(im, x, (y + 1) % 16, VIO3[:3] + (90,))
        out.append(im)
    for f in range(4):                                          # borde de la zona
        im = canvas(16, 16)
        for x in range(16):
            if (x + f * 2) % 4 < 2:
                put(im, x, 0, VIO4[:3] + (200,))
        out.append(im)
    return out


def campanilla_frames():
    out = []
    for f in range(8):
        im = canvas(16, 16)
        ang = 15 * math.sin(f * math.pi / 4)
        b = canvas(16, 16)
        poly(b, [(6, 4), (10, 4), (12, 11), (4, 11)], GOLD)
        line(b, 4, 11, 12, 11, AMBER)
        put(b, 8, 12, RUST1)
        rect(b, 7, 2, 8, 3, STONE5)
        im.alpha_composite(rotate_px(b, ang, center=(8, 2)))
        im = outline(im)
        if f % 4 == 0:
            sparkle(im, 13, 3, CREAM)
        out.append(im)
    for f in range(4):                                          # recogida
        im = canvas(16, 16)
        r = 2 + f * 2
        for j in range(8):
            a = j * math.pi / 4
            put(im, int(8 + math.cos(a) * r), int(8 + math.sin(a) * r), CREAM if f < 2 else GOLD)
        out.append(with_alpha(im, 255 - f * 50))
    return out


def cascabel_frames():
    out = []
    for f in range(8):
        im = canvas(16, 16)
        dy = [0, -1, -1, -2, -2, -1, -1, 0][f]
        ellipse(im, 3, 4 + dy, 12, 13 + dy, VIO3, outline=VIO1)
        ellipse(im, 4, 5 + dy, 9, 9 + dy, VIO4)
        line(im, 4, 10 + dy, 11, 10 + dy, VIO1)
        put(im, 7, 12 + dy, INK)
        rect(im, 6, 2 + dy, 9, 4 + dy, GOLD)
        if f in (2, 6):
            sparkle(im, 12, 3 + dy, CREAM, True)
        out.append(outline(im))
    return out


# =============================================================================
def build(out_dir, art_dir):
    global ART
    ART = art_dir
    E = out_dir + "/Existentes_v2"
    N = out_dir + "/Nuevas"
    fr, tags, dur = armadura_v2()
    save_sheet(E + "/N2_Armadura_v2.png", fr, 24, 24, tags=tags, durations=dur, pivot=(0.5, 0.0),
               notes="Armadura v2: patrulla con rebote y ojos que parpadean, aviso de giro (se detiene 0.4 s, levanta la espada, "
                     "'!' dorado) y derribo con piezas que se esparcen.")
    save_sheet(E + "/N2_Pinchos_Hierro_v2.png", pinchos_v2(), 16, 16, cols=4, durations=[600, 90, 90, 90] * 4,
               tags={"arriba": [0, 3], "abajo": [4, 7], "derecha": [8, 11], "izquierda": [12, 15]},
               rows_named=["^", "v", ">", "<"], notes="Pinchos de hierro con un destello que recorre las puntas (fila = dirección).")
    fr, tags, dur = desmorona_v2()
    save_sheet(E + "/N2_Piedra_Desmorona_v2.png", fr, 16, 16, tags=tags, durations=dur, loop=False,
               notes="Piedra que se desmorona v2: quieta, tiembla 0.5 s con polvo, se rompe en 5 cuadros y aviso de regreso 0.3 s.")
    save_sheet(E + "/N2_Andamio_v2.png", plataformas_v2(), 16, 16, cols=3, tags={"piedra": [0, 2], "piedra_y_madera": [3, 5]},
               notes="Andamio de un sentido con remaches y ménsulas (izquierda, centro, derecha; dos variantes).")
    save_sheet(E + "/N2_Cadena_Colgante.png", cadena_frames(), 8, 32, durations=[180] * 4, pivot=(0.5, 1.0),
               notes="Cadena que se mece (4 cuadros).")
    save_sheet(E + "/N2_Superficie_Clara_Brillo.png", superficie_brillo(), 16, 16, durations=[90] * 6, quant=False,
               notes="Brillo que recorre las superficies claras (se dibuja encima del tile P, semitransparente).")
    save_sheet(E + "/N2_Orbe_Eter.png", orbe_frames(), 16, 16, tags={"flota": [0, 7], "se_rompe": [8, 11], "translucido": [12, 12]},
               durations=[100] * 8 + [50, 60, 70, 80, 2500], notes="Orbe de Éter: flota con chispa girando, se rompe en anillo y queda translúcido 2.5 s.")
    save_sheet(E + "/N2_Orbe_Eter_Doble.png", orbe_frames(True), 16, 16, tags={"flota": [0, 7], "se_rompe": [8, 11], "translucido": [12, 12]},
               durations=[100] * 8 + [50, 60, 70, 80, 2500], notes="Orbe doble (deja 2 dashes): dos anillos y dos chispas.")
    save_sheet(E + "/N2_Engrane_Elevador.png", engrane_elevador(), 16, 16,
               tags={"plataforma": [0, 2], "engrane": [3, 6], "chispas": [7, 9]}, durations=[100] * 10,
               notes="Engrane elevador: plataforma (izq, centro, der), engrane que gira y chispas al arrancar.")
    save_sheet(E + "/N2_Sierra.png", sierra_frames(), 24, 24, tags={"gira": [0, 3], "chispas": [4, 6]}, durations=[50] * 7,
               notes="Sierra en riel: gira siempre (4 cuadros) y suelta chispas al tocar el riel.")
    save_sheet(E + "/N2_Pendulo_Hacha.png", pendulo_frames(), 32, 24, tags={"hoja": [0, 3], "eslabon": [4, 4]},
               pivot=(0.5, 1.0), durations=[300, 60, 60, 60, 100], notes="Hoja del péndulo (gira por código) con destello en el filo, y eslabón de cadena.")
    save_sheet(E + "/N2_Brasero.png", brasero_frames(), 16, 48, tags={"llama": [0, 5], "aviso": [6, 9], "apagado": [10, 10]},
               pivot=(0.5, 0.0), durations=[80] * 6 + [75] * 4 + [100], notes="Brasero y llamarada de 3 tiles (hacia arriba; rotar para otras direcciones). Aviso de chispas 0.3 s antes.")
    save_sheet(E + "/N2_Pinchos_Retractiles.png", pinchos_retractiles(), 16, 16, durations=[100, 200, 60, 60, 120],
               tags={"escondido": [0, 0], "asoma": [1, 1], "sale": [2, 3], "brillo": [4, 4]},
               notes="Pinchos retráctiles: asoman 2 px y brillan 0.2 s antes de salir.")
    save_sheet(E + "/N2_Ballesta_Virote.png", ballesta_frames(), 16, 16,
               tags={"tensa": [0, 2], "dispara": [3, 4], "virote": [5, 5], "virote_clavado": [6, 6]}, durations=[200, 200, 200, 80, 150, 100, 100],
               notes="Ballesta (la cuerda se tensa 0.4 s antes), virote en vuelo y clavado (andamio de 2 s).")
    save_sheet(E + "/N2_Bloques_Campana.png", bloques_campana(), 16, 16,
               tags={"azul_solido": [0, 0], "azul_apagado": [1, 1], "naranja_solido": [2, 2], "naranja_apagado": [3, 3], "destello": [4, 6]},
               notes="Bloques de campana: sólido y contorno punteado de cada color, más el destello del cambio.")
    save_sheet(E + "/N2_Resorte_Polea.png", resorte_frames(), 16, 16, tags={"resorte": [0, 3], "polea": [4, 7]},
               durations=[100, 60, 80, 100, 120, 120, 120, 120], notes="Resorte de bronce (se comprime al pisarlo) y polea del contrapeso.")
    save_sheet(E + "/N2_Rejas_Barrera.png", rejas_barrera(), 16, 16, tags={"rejas": [0, 0], "barrera_arcana": [1, 6]},
               durations=[100] + [90] * 6, notes="Rejas de hierro (el rayo pasa) y barrera arcana con ondas moradas.")
    save_sheet(E + "/N2_Aplastador.png", aplastador_frames(), 32, 32, tags={"quieto": [0, 0], "aviso_ojos": [1, 3], "golpe": [4, 5]},
               durations=[300, 80, 80, 90, 60, 120], notes="Aplastador: los ojos se encienden 0.25 s antes de caer; polvo al golpear.")
    save_sheet(E + "/N2_Niebla_Maldita.png", niebla_frames(), 64, 16, durations=[120] * 6, quant=False,
               notes="Borde de la Niebla Maldita en bucle (64 px, se repite en horizontal); debajo, relleno morado.")
    save_sheet(E + "/N2_Farol_Torre.png", farol_torre(), 16, 32, tags={"apagado": [0, 2], "se_enciende": [3, 5], "encendido": [6, 9]},
               pivot=(0.5, 0.0), durations=[200, 200, 200, 80, 80, 80, 150, 150, 150, 150],
               notes="Farol de checkpoint de la Torre (mismo sistema que el farol del Nivel 1, llama arcana morada).")
    # nuevas
    save_sheet(N + "/N2_Runa_Impulso.png", runa_frames(), 16, 16, tags={"quieta": [0, 3], "activa": [4, 5]},
               durations=[110] * 6, notes="Runa de Impulso (→; voltear en X para ←): flechas que se deslizan; destello al activarse.")
    save_sheet(N + "/N2_Senda_Prisa.png", senda_frames(), 16, 16, tags={"apagada": [0, 1], "encendida": [2, 5]},
               durations=[200, 200, 70, 70, 70, 70], quant=False,
               notes="Senda de Prisa: contorno punteado cuando el gato va lento; cristal de luz cuando va a >= 10 u/s.")
    save_sheet(N + "/N2_Velo_Prisa.png", velo_frames(), 16, 16, durations=[100] * 6, quant=False,
               notes="Velo de Prisa: cortina de luz ondulante (se cruza a >= 23 u/s).")
    save_sheet(N + "/N2_Escarcha_Lunar.png", escarcha_frames(), 16, 16, tags={"tiles": [0, 2], "brillo": [3, 6]},
               durations=[100] * 3 + [90] * 4, notes="Escarcha Lunar: tiles izquierda/centro/derecha y brillo que corre encima.")
    save_sheet(N + "/N2_Espejo_Arcano.png", espejo_frames(), 16, 16, durations=[400, 80, 80, 80],
               notes="Espejo Arcano '/'; para '\\' voltear en X. Destello que lo recorre.")
    save_sheet(N + "/N2_Burbuja_Eter.png", burbuja_frames(), 24, 24,
               tags={"flota": [0, 5], "atrapa": [6, 9], "estalla": [10, 13], "reaparece": [14, 16]},
               durations=[120] * 6 + [50] * 4 + [50] * 4 + [300, 300, 300], quant=False,
               notes="Burbuja de Éter: flota, se aprieta al atrapar (0.2 s), estalla al disparar y reaparece en 1 s.")
    save_sheet(N + "/N2_Canon_Campana.png", canon_frames(), 24, 24, tags={"espera": [0, 3], "carga": [4, 7], "disparo": [8, 11]},
               durations=[150] * 4 + [150] * 4 + [50, 60, 80, 120],
               notes="Cañón de Campana (mira a la derecha; rotar en Unity a su dirección): espera, carga al compás y disparo.")
    save_sheet(N + "/N2_Bloque_Eco.png", eco_frames(), 16, 16, cols=3, tags={"nueve_piezas": [0, 8], "pulso": [9, 12]},
               durations=[100] * 9 + [60] * 4, notes="Bloque de Eco: 9 piezas (esquinas, bordes y centro con la runa) y pulso al deslizarse.")
    save_sheet(N + "/N2_Gong_Prisa.png", gong_frames(), 24, 32, tags={"espera": [0, 1], "suena": [2, 7]},
               durations=[400, 150, 60, 60, 80, 100, 120, 140], pivot=(0.5, 0.0),
               notes="Gong de Prisa: brilla esperando el golpe; al sonar se mece y suelta ondas.")
    save_sheet(N + "/N2_Rejas_Runicas.png", rejas_runicas(), 16, 16, durations=[60] * 6, loop=False,
               notes="Rejas rúnicas: cerrada (0) → abierta (5); en reversa al cerrarse, con tic-tac en la última campanada.")
    save_sheet(N + "/N2_Llave_Bronce.png", llave_frames(), 16, 16, durations=[120] * 6,
               notes="Llave de Bronce flotando (sigue al gato).")
    save_sheet(N + "/N2_Cerradura_Bronce.png", cerradura_frames(), 16, 16, durations=[200, 80, 70, 70, 70, 70], loop=False,
               notes="Cerradura de bronce: brilla y se hunde en el piso al llegar con la llave.")
    save_sheet(N + "/N2_Zona_Levedad.png", levedad_frames(), 16, 16, tags={"motas": [0, 5], "borde": [6, 9]},
               durations=[160] * 6 + [120] * 4, quant=False, notes="Zona de Levedad: motas moradas que suben despacio y borde punteado.")
    save_sheet(N + "/N2_Campanilla_Fugaz.png", campanilla_frames(), 16, 16, tags={"flota": [0, 7], "recogida": [8, 11]},
               durations=[90] * 8 + [50] * 4, notes="Campanilla fugaz: se mece; al tocarla, destello (arranca el tiempo).")
    save_sheet(N + "/N2_Cascabel_CaraB.png", cascabel_frames(), 16, 16, durations=[110] * 8,
               notes="Cascabel de cara B (premio de cada sala opcional), morado arcano para distinguirlo de las gemas.")
