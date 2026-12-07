# -*- coding: utf-8 -*-
"""Fondos parallax de INTERIOR de la Torre, por zona (A-F): 3 capas de 320×180 que se repiten en horizontal
y utilería animada (antorchas, engranes, campanas, haces de luz de vitral, cortinas, estandartes y polvo)."""
import json
import math
import os
import random
from arte_lib import *

W, H = 320, 180
STARS = [(random.Random(7).randrange(0, 999), 0)]


def bricks(img, x0, y0, x1, y1, base, mortar, hi, seed=0, row_h=8, brick_w=16):
    rect(img, x0, y0, x1, y1, base)
    rnd = random.Random(seed)
    for y in range(y0, y1 + 1, row_h):
        line(img, x0, y, x1, y, mortar)
        off = (brick_w // 2) if ((y - y0) // row_h) % 2 else 0
        for x in range(x0 - off, x1 + 1, brick_w):
            line(img, x, y, x, min(y + row_h - 1, y1), mortar)
            if rnd.random() < 0.35:
                line(img, x + 2, y + 1, x + brick_w - 4, y + 1, hi)        # canto iluminado
            if rnd.random() < 0.08:
                put(img, x + rnd.randrange(3, brick_w - 3), y + rnd.randrange(2, row_h - 1), mortar)   # grieta


def night_sky(img, x0, y0, x1, y1, seed, moon=False, accent=None):
    vgrad(img, x0, y0, x1, y1, [BLU0, BLU1, VIO0, BLU1])
    rnd = random.Random(seed)
    for _ in range((x1 - x0) * (y1 - y0) // 60):
        put(img, rnd.randint(x0, x1), rnd.randint(y0, y1), rnd.choice([STONE5, BLU4, ICE, CREAM]))
    if moon:
        cx, cy = (x0 + x1) // 2 + 3, y0 + 18
        ellipse(img, cx - 7, cy - 7, cx + 7, cy + 7, STONE5)
        ellipse(img, cx - 4, cy - 9, cx + 9, cy + 5, BLU1)          # luna creciente (como el fondo exterior)
        ellipse(img, cx - 7, cy - 7, cx + 7, cy + 7, None, outline=None)


def arched_window(img, cx, top, bottom, w, zone, seed, moon=False, broken=False, louver=False):
    acc, acc2 = ZONE_ACCENT[zone]
    x0, x1 = cx - w // 2, cx + w // 2
    r = w // 2
    # hueco con cielo
    win = canvas(W, H)
    night_sky(win, x0, top, x1, bottom, seed, moon)
    mask = canvas(W, H)
    rect(mask, x0, top + r, x1, bottom, (255, 255, 255, 255))
    ellipse(mask, x0, top, x1, top + 2 * r, (255, 255, 255, 255))
    if broken:
        rnd = random.Random(seed + 3)
        for k in range(6):                                   # bordes rotos
            yy = rnd.randint(top + r, bottom - 6)
            ellipse(mask, x0 - 4 + rnd.randint(-2, 2), yy, x0 + 3, yy + rnd.randint(3, 7), (255, 255, 255, 255))
            ellipse(mask, x1 - 3, yy, x1 + 4 + rnd.randint(-2, 2), yy + rnd.randint(3, 7), (255, 255, 255, 255))
    img.paste(win, (0, 0), mask)
    if louver:
        rect(img, x0, top + r, x1, bottom, INK)
        for y in range(top + r, bottom, 6):                  # tablillas del campanario
            line(img, x0, y, x1, y + 2, WOOD0)
            line(img, x0, y + 1, x1, y + 3, WOOD1)
        return
    # emplomado y vidrios de color
    rnd = random.Random(seed + 9)
    if not broken:
        for y in range(top + r + 6, bottom, 12):
            line(img, x0, y, x1, y, INK)
        for x in range(x0 + w // 4, x1, w // 4):
            line(img, x, top + r // 2, x, bottom, INK)
        for _ in range(5):                                   # algunos vidrios de color tenue
            px = x0 + rnd.randrange(1, max(2, w - 6))
            py = top + r + rnd.randrange(1, max(2, bottom - top - r - 8))
            dither(img, px, py, px + 4, py + 6, acc[:3] + (255,), phase=rnd.randrange(2), density=4)
        # rosetón en el arco
        ellipse(img, cx - r // 2, top + r // 2, cx + r // 2, top + r // 2 + r, None, outline=INK)
        dither(img, cx - 2, top + r - 2, cx + 2, top + r + 2, acc2, density=2)
    # marco de piedra
    ImageDraw.Draw(img).arc([x0 - 2, top - 2, x1 + 2, top + 2 * r + 2], 180, 360, fill=STONE2, width=3)
    rect(img, x0 - 3, top + r, x0 - 1, bottom, STONE2)
    rect(img, x1 + 1, top + r, x1 + 3, bottom, STONE2)
    line(img, x0 - 1, top + r, x0 - 1, bottom, STONE3)
    rect(img, x0 - 5, bottom + 1, x1 + 5, bottom + 4, STONE2)  # alféizar
    line(img, x0 - 5, bottom + 1, x1 + 5, bottom + 1, STONE3)


def layer_far(zone):
    """Capa 1 (lejana, parallax 0.15): muro de ladrillo oscuro con ventanales arqueados al cielo nocturno."""
    img = canvas(W, H, NIGHT)
    bricks(img, 0, 0, W - 1, H - 1, NIGHT, INK, DUSK0, seed=ord(zone))
    vgrad(img, 0, 0, W - 1, 30, [INK, NIGHT])                 # bóveda en sombra arriba
    for k in range(4):
        cx = 40 + 80 * k
        if zone == "D" and k in (1, 3):
            continue                                          # en el reloj, dos ventanales los tapa la esfera (capa media)
        arched_window(img, cx, 26, 122, 30 if zone != "F" else 26, zone, seed=k * 13 + ord(zone),
                      moon=(k == 2), broken=(zone == "E" and k % 2 == 0), louver=(zone == "F" and k % 2 == 1))
        # pilastras entre ventanales
    for k in range(4):
        x = 80 * k
        rect(img, x - 4, 0, x + 3, H - 1, DUSK1)
        line(img, x - 4, 0, x - 4, H - 1, STONE1)
        line(img, x + 3, 0, x + 3, H - 1, INK)
    rect(img, 0, 150, W - 1, H - 1, INK)                      # zócalo en sombra
    dither(img, 0, 140, W - 1, 149, INK, density=2)
    return img


def column(img, x, w, top, bottom, zone):
    acc, acc2 = ZONE_ACCENT[zone]
    rect(img, x, top, x + w - 1, bottom, STONE1)
    for k in range(2, w - 2, 5):
        line(img, x + k, top + 10, x + k, bottom - 8, DUSK1)  # estrías
    line(img, x + 1, top, x + 1, bottom, STONE2)
    line(img, x + w - 1, top, x + w - 1, bottom, NIGHT)
    rect(img, x - 3, top + 4, x + w + 2, top + 9, STONE2)      # capitel
    line(img, x - 3, top + 4, x + w + 2, top + 4, STONE3)
    rect(img, x - 4, bottom - 7, x + w + 3, bottom, STONE2)    # basa
    line(img, x - 4, bottom - 7, x + w + 3, bottom - 7, STONE3)


def layer_mid(zone):
    """Capa 2 (media, parallax 0.4): columnas, arcos y la utilería de la zona en silueta."""
    img = canvas(W, H)
    acc, acc2 = ZONE_ACCENT[zone]
    # arcadas: arco grande entre columnas cada 160
    for k in range(2):                                         # arcada entre columna y columna
        cx = 160 * k
        ImageDraw.Draw(img).arc([cx + 4, 6, cx + 156, 150], 180, 360, fill=DUSK1, width=7)
        ImageDraw.Draw(img).arc([cx + 4, 6, cx + 156, 150], 180, 360, fill=STONE1, width=1)
    for x in (-10, 150, 310):
        column(img, x, 20, 0, H - 1, zone)
    d = ImageDraw.Draw(img)
    rnd = random.Random(ord(zone) * 7)
    if zone == "A":                                            # estandartes colgantes
        for bx in (55, 95, 215, 255):
            rect(img, bx - 1, 18, bx + 13, 20, WOOD1)
            poly(img, [(bx, 21), (bx + 12, 21), (bx + 12, 88), (bx + 6, 80), (bx, 88)], acc2)
            rect(img, bx + 2, 21, bx + 3, 84, RED0)
            ellipse(img, bx + 3, 34, bx + 9, 40, acc)
            put(img, bx + 6, 37, RED0)
    elif zone == "B":                                          # escalera de caracol rota al fondo
        for base in (40, 200):
            for s in range(10):
                y = 160 - s * 13
                x = base + (s % 5) * 16 if (s // 5) % 2 == 0 else base + (4 - s % 5) * 16
                rect(img, x, y, x + 22, y + 4, STONE1)
                line(img, x, y, x + 22, y, STONE2)
                if s % 3 == 2:
                    rect(img, x + 6, y + 5, x + 9, y + 9, DUSK1)   # piedras cayendo
            line(img, base + 4, 30, base + 4, 165, DUSK1)
    elif zone == "C":                                          # nichos con armaduras y armeros
        for nx in (50, 210):
            ImageDraw.Draw(img).arc([nx, 60, nx + 30, 90], 180, 360, fill=STONE2, width=2)
            rect(img, nx, 75, nx + 30, 140, DUSK0)
            rect(img, nx, 75, nx + 1, 140, STONE2)
            rect(img, nx + 29, 75, nx + 30, 140, STONE2)
            # silueta de armadura
            ellipse(img, nx + 11, 82, nx + 19, 92, STONE1)
            rect(img, nx + 9, 92, nx + 21, 116, STONE1)
            rect(img, nx + 10, 116, nx + 13, 136, STONE1)
            rect(img, nx + 17, 116, nx + 20, 136, STONE1)
            put(img, nx + 13, 87, RED1)
            put(img, nx + 17, 87, RED1)
        for rx in (100, 260):                                  # armero con lanzas
            rect(img, rx, 70, rx + 30, 73, WOOD0)
            rect(img, rx, 120, rx + 30, 123, WOOD0)
            for k in range(5):
                line(img, rx + 3 + k * 6, 50, rx + 3 + k * 6, 135, WOOD1)
                poly(img, [(rx + 1 + k * 6, 52), (rx + 3 + k * 6, 44), (rx + 5 + k * 6, 52)], STONE3)
    elif zone == "D":                                          # esfera del reloj gigante
        for cx in (80, 240):
            cy = 74
            ellipse(img, cx - 46, cy - 46, cx + 46, cy + 46, DUSK1)
            ellipse(img, cx - 42, cy - 42, cx + 42, cy + 42, VIO0)
            ellipse(img, cx - 40, cy - 40, cx + 40, cy + 40, DUSK0)
            for h in range(12):
                a = h * math.pi / 6
                x0, y0 = cx + math.cos(a) * 34, cy + math.sin(a) * 34
                x1, y1 = cx + math.cos(a) * 39, cy + math.sin(a) * 39
                line(img, x0, y0, x1, y1, acc if h % 3 == 0 else STONE3)
            line(img, cx, cy, cx + 18, cy - 22, STONE4)
            line(img, cx, cy, cx - 26, cy + 6, STONE3)
            ellipse(img, cx - 3, cy - 3, cx + 3, cy + 3, acc2)
    elif zone == "E":                                          # ventanal reventado con cortinas
        for wx in (40, 200):
            rect(img, wx, 30, wx + 80, 132, None)
            d.rectangle([wx, 30, wx + 80, 132], outline=STONE2, width=3)
            for k in range(4):
                line(img, wx + 20 * k, 30, wx + 20 * k + rnd.randint(-6, 6), 60 + rnd.randint(0, 20), STONE2)
            poly(img, [(wx + 3, 33), (wx + 18, 33), (wx + 26, 90), (wx + 12, 128), (wx + 3, 128)], VIO1)
            poly(img, [(wx + 77, 33), (wx + 62, 33), (wx + 58, 70), (wx + 70, 128), (wx + 77, 128)], VIO1)
            dither(img, wx + 5, 40, wx + 14, 120, VIO2, density=4)
            dither(img, wx + 66, 40, wx + 75, 120, VIO2, density=4)
    elif zone == "F":                                          # vigas de madera y campanas colgadas
        rect(img, 0, 22, W - 1, 28, WOOD0)
        line(img, 0, 22, W - 1, 22, WOOD1)
        for bx in (40, 120, 200, 280):
            line(img, bx - 30, 28, bx + 30, 90, WOOD0)
            line(img, bx + 30, 28, bx - 30, 90, WOOD0)
        for bx in (80, 240):
            line(img, bx, 28, bx, 50, STONE2)
            poly(img, [(bx - 8, 50), (bx + 8, 50), (bx + 14, 82), (bx + 18, 88), (bx - 18, 88), (bx - 14, 82)], WOOD1)
            line(img, bx - 18, 88, bx + 18, 88, AMBER)
            dither(img, bx - 6, 54, bx - 2, 80, AMBER, density=4)
    return img


def layer_near(zone):
    """Capa 3 (cercana, parallax 0.75): siluetas oscuras en primer plano (pilar, cadenas) casi transparentes."""
    img = canvas(W, H)
    acc, acc2 = ZONE_ACCENT[zone]
    rect(img, 0, 0, 9, H - 1, INK)                              # pilar de borde (se repite a 320)
    rect(img, W - 6, 0, W - 1, H - 1, INK)
    line(img, 10, 0, 10, H - 1, NIGHT)
    rnd = random.Random(ord(zone) * 31)
    for cx in (70, 190, 250):                                   # cadenas colgantes
        L = rnd.randint(40, 90)
        for y in range(0, L, 5):
            if (y // 5) % 2 == 0:
                rect(img, cx - 1, y, cx + 1, y + 3, INK)
            else:
                line(img, cx, y, cx, y + 4, INK)
        if zone in "BDF":
            ellipse(img, cx - 4, L, cx + 4, L + 6, INK)          # contrapeso / gancho
    if zone == "F":
        rect(img, 0, 0, W - 1, 6, INK)                           # viga del primer plano
    if zone == "E":
        for k in range(30):                                     # hojas y trizas que vuelan
            put(img, rnd.randrange(W), rnd.randrange(H), (DUSK2 if k % 2 else NIGHT))
    rect(img, 0, H - 10, W - 1, H - 1, INK)
    dither(img, 0, H - 16, W - 1, H - 11, INK, density=2)
    return img


# =============================================================================
# Utilería animada de fondo
# =============================================================================
def torch_frames():
    frames = []
    for f in range(6):
        im = canvas(16, 32)
        # halo
        for r_, col in ((7, AMBER[:3] + (40,)), (5, GOLD[:3] + (60,))):
            ellipse(im, 8 - r_ - (f % 2), 9 - r_, 8 + r_ + (f % 2), 9 + r_, col)
        rect(im, 6, 16, 9, 18, STONE3)                          # copa
        rect(im, 7, 19, 8, 28, WOOD1)                           # soporte
        rect(im, 4, 28, 11, 29, STONE2)
        h = 6 + [0, 1, 2, 1, 0, -1][f]
        sway = [0, 1, 0, -1, 0, 1][f]
        poly(im, [(5, 16), (10, 16), (8 + sway, 16 - h)], ORANGE)
        poly(im, [(6, 16), (9, 16), (7 + sway, 16 - h + 3)], GOLD)
        put(im, 7 + sway, 14, CREAM)
        if f in (1, 4):
            put(im, 9 + sway, 16 - h - 2, AMBER)                 # chispa
        frames.append(im)
    return frames


def gear_img(r_out, teeth, ang, col_body, col_hi, col_dark, hole=True):
    s = r_out * 2 + 4
    im = canvas(s, s)
    cx = cy = s / 2 - 0.5
    pts = []
    for k in range(teeth * 2):
        a = ang + k * math.pi / teeth
        rr = r_out if k % 2 == 0 else r_out - 3
        a2 = a + math.pi / teeth * 0.5
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
        pts.append((cx + math.cos(a2) * rr, cy + math.sin(a2) * rr))
    poly(im, pts, col_body, outline=col_dark)
    ellipse(im, cx - r_out + 6, cy - r_out + 6, cx + r_out - 6, cy + r_out - 6, None, outline=col_hi)
    for k in range(4):                                         # rayos
        a = ang + k * math.pi / 2
        line(im, cx, cy, cx + math.cos(a) * (r_out - 6), cy + math.sin(a) * (r_out - 6), col_dark)
    if hole:
        ellipse(im, cx - 3, cy - 3, cx + 3, cy + 3, col_dark)
        put(im, int(cx), int(cy), INK)
    return im


def big_gear_frames():
    return [gear_img(22, 10, k * (2 * math.pi / 10) / 8, DUSK2, STONE2, NIGHT) for k in range(8)]


def bell_frames(col=WOOD1):
    frames = []
    for f in range(8):
        ang = 12 * math.sin(2 * math.pi * f / 8)
        im = canvas(48, 48)
        b = canvas(48, 48)
        line(b, 24, 0, 24, 8, STONE2)
        rect(b, 20, 6, 27, 9, STONE2)
        poly(b, [(17, 10), (30, 10), (34, 30), (39, 38), (8, 38), (13, 30)], AMBER)
        poly(b, [(19, 12), (24, 12), (22, 34), (13, 36), (15, 28)], GOLD)
        line(b, 8, 38, 39, 38, RUST1)
        line(b, 9, 37, 38, 37, ORANGE)
        rect(b, 22, 38, 25, 42, RUST0)                       # badajo
        b = rotate_px(b, -ang, center=(24, 2))
        im.alpha_composite(b)
        frames.append(outline(im, INK))
    return frames


def light_shaft_frames():
    frames = []
    for f in range(4):
        im = canvas(32, 96)
        for y in range(96):
            w = 8 + y // 6
            x0 = 16 - w // 2 + y // 8
            a = 34 + 10 * math.sin(f * math.pi / 2 + y / 12.0)
            for x in range(x0, x0 + w):
                if (x + y + f) % 3 == 0:
                    put(im, x, y, BLU4[:3] + (int(a),))
        for k in range(6):                                    # motas en el haz
            yy = (k * 17 + f * 5) % 96
            put(im, 14 + (k * 5) % 10 + yy // 8, yy, ICE[:3] + (160,))
        frames.append(im)
    return frames


def curtain_frames():
    frames = []
    for f in range(6):
        im = canvas(24, 48)
        pts = [(2, 0), (14, 0)]
        for y in range(0, 49, 6):
            pts.append((14 + int(4 * math.sin(f * math.pi / 3 + y / 9.0) + y / 6), y))
        pts.append((2 + int(3 * math.sin(f * math.pi / 3 + 3)), 48))
        poly(im, pts, VIO1, outline=INK)
        for y in range(4, 46, 8):
            line(im, 4, y, 9 + int(2 * math.sin(f + y)), y + 3, VIO2)
        frames.append(im)
    return frames


def banner_frames(col, col2):
    frames = []
    for f in range(8):
        im = canvas(16, 40)
        rect(im, 1, 0, 14, 2, WOOD1)
        pts_l, pts_r = [], []
        for y in range(3, 40, 2):
            dx = int(round(2 * math.sin(2 * math.pi * f / 8 + y / 7.0) * (y / 40.0)))
            pts_l.append((2 + dx, y))
            pts_r.append((13 + dx, y))
        tail = [(13 + pts_r[-1][0] - 13, 39), (8 + pts_r[-1][0] - 13, 33), (2 + pts_l[-1][0] - 2, 39)]
        poly(im, pts_l + tail[::-1][:0] + list(reversed(pts_r)), col)
        poly(im, [pts_l[-1], (pts_r[-1][0], 39), ((pts_l[-1][0] + pts_r[-1][0]) // 2, 33)], CLEAR)
        for (x, y) in pts_l[::3]:
            put(im, x + 1, y, col2)
        cx = 8 + int(round(2 * math.sin(2 * math.pi * f / 8 + 2)))
        ellipse(im, cx - 3, 10, cx + 3, 16, GOLD)
        put(im, cx, 13, RED0)
        frames.append(outline(im, INK))
    return frames


def dust_frames():
    frames = []
    rnd = random.Random(5)
    motes = [(rnd.randrange(W), rnd.randrange(H), rnd.choice([1, 1, 2]), rnd.random()) for _ in range(70)]
    for f in range(8):
        im = canvas(W, H)
        for (x, y, s, ph) in motes:
            xx = int(x + f * 4 + 3 * math.sin(ph * 6 + f * 0.8)) % W
            yy = int(y - f * 2) % H
            col = (STONE4 if s == 1 else STONE5)[:3] + (int(110 + 80 * math.sin(ph * 9 + f)),)
            put(im, xx, yy, col)
            if s == 2:
                put(im, xx + 1, yy, col)
        frames.append(im)
    return frames


ZONE_PROPS = {
    "A": [("antorcha", 0.4, 24, 104), ("antorcha", 0.4, 184, 104), ("estandarte_rojo", 0.4, 120, 40),
          ("estandarte_rojo", 0.4, 280, 40), ("haz_de_luz", 0.15, 26, 40), ("haz_de_luz", 0.15, 186, 40)],
    "B": [("antorcha", 0.4, 104, 112), ("antorcha", 0.4, 264, 112), ("engrane_grande", 0.4, 124, 20),
          ("haz_de_luz", 0.15, 106, 40)],
    "C": [("antorcha", 0.4, 40, 96), ("antorcha", 0.4, 120, 96), ("antorcha", 0.4, 200, 96), ("antorcha", 0.4, 280, 96),
          ("estandarte_rojo", 0.4, 160, 36), ("haz_de_luz", 0.15, 266, 40)],
    "D": [("engrane_grande", 0.4, 28, 120), ("engrane_grande", 0.4, 192, 120), ("campana", 0.4, 136, 4),
          ("antorcha", 0.4, 296, 104)],
    "E": [("cortina", 0.4, 44, 36), ("cortina", 0.4, 204, 36), ("haz_de_luz", 0.15, 26, 40), ("haz_de_luz", 0.15, 186, 40),
          ("antorcha", 0.4, 140, 104)],
    "F": [("campana", 0.4, 56, 30), ("campana", 0.4, 216, 30), ("antorcha", 0.4, 140, 110), ("antorcha", 0.4, 300, 110)],
}


def build(out_dir):
    for z in "ABCDEF":
        layers = [("1_Muro_Lejano", layer_far(z), 0.15), ("2_Galeria_Media", layer_mid(z), 0.4),
                  ("3_Primer_Plano", layer_near(z), 0.75)]
        for name, img, par in layers:
            save_image("%s/N2_Int_%s_%s.png" % (out_dir, z, name), quantize(img), {
                "archivo": "N2_Int_%s_%s.png" % (z, name), "tamano": [W, H], "pixeles_por_unidad": 16, "filtro": "Point",
                "repetir": "horizontal (borde a borde sin costura)", "parallax": par, "orden_de_dibujo": layers.index((name, img, par)),
                "notas": "Fondo de interior, zona %s, capa %s." % (z, name.split("_", 1)[1].replace("_", " ").lower())})
        json.dump({"zona": z, "capas": [{"png": "N2_Int_%s_%s.png" % (z, n), "parallax": p} for n, _, p in layers] +
                   [{"png": "N2_Int_Polvo.png", "parallax": 0.9, "animado": True, "cuadro": [W, H], "cuadros": 8, "fps": 6}],
                   "utileria_animada": [{"pieza": k, "parallax": p, "x": x, "y": y} for k, p, x, y in ZONE_PROPS[z]],
                   "notas": "Coordenadas en píxeles dentro del panel de 320×180 de la capa indicada; se repiten cada 320 px."},
                  open("%s/N2_Interior_Zona_%s.json" % (out_dir, z), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    save_sheet(out_dir + "/N2_Int_Antorcha.png", torch_frames(), 16, 32, durations=[90] * 6, pivot=(0.5, 0.1),
               notes="Antorcha de pared: llama con parpadeo, halo y chispas (6 cuadros, bucle).")
    save_sheet(out_dir + "/N2_Int_Engrane_Grande.png", big_gear_frames(), 48, 48, durations=[110] * 8,
               notes="Engrane del mecanismo del reloj: 8 cuadros = un diente (36°), bucle sin costura.")
    save_sheet(out_dir + "/N2_Int_Campana.png", bell_frames(), 48, 48, durations=[150] * 8, pivot=(0.5, 1.0),
               notes="Campana colgada: oscila ±12° con el reloj de la torre (8 cuadros = 2 campanadas de 1.2 s).")
    save_sheet(out_dir + "/N2_Int_Haz_Luz.png", light_shaft_frames(), 32, 96, durations=[200] * 4, pivot=(0.5, 1.0),
               notes="Haz de luz de luna que entra por los vitrales (semitransparente, 4 cuadros).", quant=False)
    save_sheet(out_dir + "/N2_Int_Cortina.png", curtain_frames(), 24, 48, durations=[120] * 6, pivot=(0.5, 1.0),
               notes="Cortina rota agitada por el viento (zona E, 6 cuadros).")
    for nm, col, col2 in (("Rojo", RED1, RED0), ("Azul", BLU2, BLU1), ("Morado", VIO2, VIO1)):
        save_sheet(out_dir + "/N2_Int_Estandarte_%s.png" % nm, banner_frames(col, col2), 16, 40, durations=[110] * 8,
                   pivot=(0.5, 1.0), notes="Estandarte que ondea (8 cuadros). También sirve como decoración en las salas.")
    dust = dust_frames()
    strip = canvas(W * 8, H)
    for i, f in enumerate(dust):
        strip.alpha_composite(f, (i * W, 0))
    save_image(out_dir + "/N2_Int_Polvo.png", strip, {
        "archivo": "N2_Int_Polvo.png", "cuadro": [W, H], "cuadros": 8, "pixeles_por_unidad": 16, "filtro": "Point",
        "duracion_ms": [160] * 8, "parallax": 0.9, "notas": "Polvo flotando en el aire de la torre (capa de partículas, 8 cuadros)."})
