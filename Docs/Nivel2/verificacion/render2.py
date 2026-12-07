# -*- coding: utf-8 -*-
"""Renderiza el plano del Nivel 2 (La Torre) con el arte del proyecto: tileset de la Torre, pinchos de hierro,
piedra que se desmorona, armadura, decoración, los fondos de INTERIOR de cada zona (la azotea conserva el cielo)
y el arte nuevo de Nivel2_Torre/Piezas_v2 para los elementos del rediseño. Algunas piezas viejas (rieles,
péndulos, flamas) se siguen dibujando con formas simples en la paleta del juego."""
import json
import math
import os
from PIL import Image, ImageDraw

import sim2 as S2

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO_ART = os.path.normpath(os.path.join(_HERE, "..", "..", "..", "Assets", "_Juego", "Art"))
ART = _REPO_ART if os.path.isdir(_REPO_ART) else "/home/claude/v2/work/Assets/_Juego/Art"
N2 = ART + "/Purr-tales/Nivel2_Torre"
T = 16


def load(p):
    return Image.open(p).convert("RGBA")


tileset = load(N2 + "/N2_Tileset_Torre.png")
rules = json.load(open(N2 + "/N2_Tileset_Torre_reglas.json"))
MASK2IDX = {}
for rr in rules:
    MASK2IDX.setdefault(rr["mask"], (rr["col"], rr["row"]))
portal_sheet = load(ART + "/Nuevos_Gameplay/Superficie_Portal_Universal/Superficie_Portal_Universal.png")
prules = json.load(open(ART + "/Nuevos_Gameplay/Superficie_Portal_Universal/Superficie_Portal_Universal_reglas.json"))
P_EXP = {}
for pt in prules["tiles"]:
    e = pt["lados_expuestos"]
    P_EXP.setdefault((e["N"], e["E"], e["S"], e["O"]), (pt["col"], pt["row"]))
decor = load(N2 + "/N2_Plataformas_Decoracion.png")
spikes = load(N2 + "/N2_Pinchos_Hierro.png")
crumble = load(N2 + "/N2_Plataforma_Desmorona.png")
armor_sheet = load(N2 + "/N2_Armadura_Animada.png")
icons = load(ART + "/Purr-tales/UI/UI_Iconos.png")
mapcat = load(ART + "/Purr-tales/UI/Mapa/UI_Mapa_Gato.png").crop((96, 0, 112, 16))
font = load(ART + "/Purr-tales/UI/UI_Fuente_5x7.png")
CHARS = "ABCDEFGHIJKLMNÑOPQRSTUVWXYZÁÉÍÓÚ0123456789.,:!¡?¿-+/()%'x "

bg = Image.new("RGBA", (320, 180), (20, 22, 52, 255))
for f in ["N2_Fondo_1_Cielo", "N2_Fondo_2_Nubes_Lejanas", "N2_Fondo_3_Montanas_Castillos", "N2_Fondo_4_Niebla_Cercana"]:
    bg.alpha_composite(load(N2 + "/Fondos/" + f + ".png").crop((0, 0, 320, 180)))
INT = N2 + "/Interior"
P2 = N2 + "/Piezas_v2"
_BG = {}


def zone_bg(zone):
    """Fondo de interior de la zona (las 3 capas compuestas); la azotea conserva el cielo abierto."""
    if zone not in _BG:
        if zone == "SKY" or not os.path.isdir(INT):
            _BG[zone] = bg
        else:
            im = Image.new("RGBA", (320, 180), (20, 22, 52, 255))
            for l in ("1_Muro_Lejano", "2_Galeria_Media", "3_Primer_Plano"):
                im.alpha_composite(load("%s/N2_Int_%s_%s.png" % (INT, zone, l)))
            _BG[zone] = im
    return _BG[zone]


def sheet_frame(path, i, fw, fh, cols=None):
    sh = _SHEETS.get(path)
    if sh is None:
        sh = _SHEETS[path] = load(path)
    cols = cols or sh.width // fw
    return sh.crop(((i % cols) * fw, (i // cols) * fh, (i % cols) * fw + fw, (i // cols) * fh + fh))


_SHEETS = {}

ZONE_COLOR = {"A": (243, 197, 60), "B": (47, 211, 214), "C": (242, 86, 75), "D": (155, 79, 201),
              "E": (140, 220, 140), "F": (255, 241, 168)}
SPIKE_FRAME = {"^": 0, "v": 1, ">": 2, "<": 3}
ROCK = set("#WPDXp{}H()i/\\KQ")   # para el autotile (la piedra se une con estas)
CYAN = (110, 235, 255, 255)
BLUE = (60, 150, 255, 255)
ORANGE = (255, 150, 40, 255)
IRON = (120, 126, 150, 255)
DARK = (26, 16, 40, 255)


def icon(i):
    return icons.crop(((i % 8) * 16, (i // 8) * 16, (i % 8) * 16 + 16, (i // 8) * 16 + 16))


def tile(col, row, sheet=tileset, size=T):
    return sheet.crop((col * size, row * size, col * size + size, row * size + size))


def text(img, s, x, y, color=(255, 255, 255, 255), scale=1):
    s = s.upper()
    for i, c in enumerate(s):
        if c not in CHARS or c == " ":
            continue
        k = CHARS.index(c)
        g = font.crop(((k % 16) * 6, (k // 16) * 10, (k % 16) * 6 + 6, (k // 16) * 10 + 10))
        a = g.split()[3]
        col = Image.new("RGBA", g.size, color)
        col.putalpha(a)
        if scale != 1:
            col = col.resize((6 * scale, 10 * scale), Image.NEAREST)
        img.alpha_composite(col, (x + i * 6 * scale, y))


def text_width(s, scale=1):
    return (len(s) * 6 - 1) * scale


def solid_rock(r, x, y):
    if not (0 <= x < r.w and 0 <= y < r.h):
        cx = min(max(x, 0), r.w - 1)
        cy = min(max(y, 0), r.h - 1)
        return r.g[cy][cx] in ROCK
    return r.g[y][x] in ROCK


def rock_tile(r, x, y):
    n = solid_rock(r, x, y - 1)
    e = solid_rock(r, x + 1, y)
    s = solid_rock(r, x, y + 1)
    o = solid_rock(r, x - 1, y)
    m = (1 if n else 0) | (4 if e else 0) | (16 if s else 0) | (64 if o else 0)
    if n and e and solid_rock(r, x + 1, y - 1):
        m |= 2
    if s and e and solid_rock(r, x + 1, y + 1):
        m |= 8
    if s and o and solid_rock(r, x - 1, y + 1):
        m |= 32
    if n and o and solid_rock(r, x - 1, y - 1):
        m |= 128
    col, row = MASK2IDX.get(m, MASK2IDX.get(255, (0, 0)))
    return tile(col, row)


def portal_tile(r, x, y):
    def air(xx, yy):
        return not solid_rock(r, xx, yy)
    key = (1 if air(x, y - 1) else 0, 1 if air(x + 1, y) else 0, 1 if air(x, y + 1) else 0, 1 if air(x - 1, y) else 0)
    col, row = P_EXP.get(key, P_EXP[(0, 0, 0, 0)])
    return tile(col, row, portal_sheet)


def tinted(im, color, alpha):
    t = Image.new("RGBA", im.size, color[:3] + (alpha,))
    out = im.copy()
    mask = im.split()[3]
    t.putalpha(Image.eval(mask, lambda a: a * alpha // 255))
    out.alpha_composite(t)
    return out


def draw_flag(d, px, py):
    d.rectangle([px + 5, py + 1, px + 6, py + 15], fill=(204, 191, 166, 255))
    d.polygon([(px + 7, py + 2), (px + 14, py + 4), (px + 7, py + 7)], fill=(90, 255, 140, 255))


def draw_orb(d, cx, cy, double=False):
    d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=(110, 235, 255, 50))
    d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=(170, 245, 255, 255), outline=(40, 120, 170, 255))
    d.ellipse([cx - 2, cy - 3, cx, cy - 1], fill=(255, 255, 255, 255))
    if double:
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], outline=CYAN, width=1)


def draw_saw(d, cx, cy, r=11):
    pts = []
    for k in range(16):
        a = k * math.pi / 8
        rr = r if k % 2 == 0 else r - 3
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    d.polygon(pts, fill=(170, 176, 196, 255), outline=(60, 60, 80, 255))
    d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=(60, 60, 80, 255))


def draw_gear_icon(d, cx, cy, r=5):
    for k in range(8):
        a = k * math.pi / 4
        d.rectangle([cx + math.cos(a) * r - 1, cy + math.sin(a) * r - 1, cx + math.cos(a) * r + 1, cy + math.sin(a) * r + 1],
                    fill=(212, 170, 80, 255))
    d.ellipse([cx - r + 1, cy - r + 1, cx + r - 1, cy + r - 1], fill=(190, 140, 60, 255), outline=(90, 60, 30, 255))
    d.ellipse([cx - 1, cy - 1, cx + 1, cy + 1], fill=(60, 40, 20, 255))


def stone_block(img, px, py, w, h, portal=(), alpha=255):
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([px, py, px + w - 1, py + h - 1], fill=(92, 86, 120, alpha), outline=(30, 22, 48, alpha))
    d.line([(px + 1, py + 1), (px + w - 2, py + 1)], fill=(150, 144, 180, alpha))
    for xx in range(px + 8, px + w - 1, 16):
        d.line([(xx, py + 3), (xx, py + h - 3)], fill=(60, 54, 86, alpha))
    if "up" in portal:
        d.rectangle([px, py, px + w - 1, py + 3], fill=(235, 232, 245, alpha), outline=(150, 210, 255, alpha))
    if "left" in portal:
        d.rectangle([px, py, px + 3, py + h - 1], fill=(235, 232, 245, alpha), outline=(150, 210, 255, alpha))
    if "right" in portal:
        d.rectangle([px + w - 4, py, px + w - 1, py + h - 1], fill=(235, 232, 245, alpha), outline=(150, 210, 255, alpha))


def dashed(d, a, b, color, step=4, width=1):
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    if L < 1:
        return
    n = int(L // step)
    for k in range(0, n, 2):
        t0, t1 = k / max(1, n), min(1.0, (k + 1) / max(1, n))
        d.line([(a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0),
                (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1)], fill=color, width=width)


def arrow(d, a, b, color, width=1):
    d.line([a, b], fill=color, width=width)
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    for s in (2.5, -2.5):
        d.line([b, (b[0] - 4 * math.cos(ang + s / 4 * math.pi / 2), b[1] - 4 * math.sin(ang + s / 4 * math.pi / 2))],
               fill=color, width=width)


def render_room(r, label=True, grid=True, entities=True):
    W, H = r.w * T, r.h * T
    head = 18 if label else 0
    img = Image.new("RGBA", (W, H + head), (20, 22, 52, 255))
    zb = zone_bg("SKY" if r.id == "42" else r.zone)
    for bx in range(0, W, 320):
        for by in range(0, H, 180):
            img.alpha_composite(zb, (bx, by + head))
    img.alpha_composite(Image.new("RGBA", (W, H), (12, 8, 30, 96)), (0, head))
    d = ImageDraw.Draw(img, "RGBA")

    for y in range(r.h):
        for x in range(r.w):
            c = r.g[y][x]
            px, py = x * T, y * T + head
            if c in "#W{}":
                img.alpha_composite(rock_tile(r, x, y), (px, py))
                if c == "W":
                    # enredadera sobre la piedra
                    for k in range(4):
                        vx = px + 2 + k * 4
                        d.line([(vx, py), (vx + (1 if (x + y + k) % 2 else -1), py + 15)], fill=(70, 160, 90, 255))
                        d.point((vx + 1, py + 4 + (k * 5) % 10), fill=(140, 220, 140, 255))
                if c in "{}":
                    k = 1 if c == "}" else -1
                    cx = px + 8
                    d.rectangle([px + 3, py + 6, px + 13, py + 10], fill=(110, 70, 40, 255), outline=(50, 30, 20, 255))
                    d.line([(cx, py + 2), (cx + 6 * k, py + 8), (cx, py + 14)], fill=(220, 210, 180, 255))
                    d.line([(cx - 2 * k, py + 8), (cx + 7 * k, py + 8)], fill=(200, 200, 210, 255))
            elif c == "P":
                img.alpha_composite(portal_tile(r, x, y), (px, py))
            elif c == "p":
                img.alpha_composite(tinted(portal_tile(r, x, y), (255, 215, 90), 110), (px, py))
            elif c == "D":
                d.rectangle([px, py, px + 15, py + 15], fill=(132, 88, 52, 255))
                for k in range(0, 16, 5):
                    d.line([(px, py + k), (px + 15, py + k)], fill=(86, 54, 30, 255))
                d.line([(px + 7, py), (px + 7, py + 15)], fill=(96, 62, 36, 255))
            elif c == "X":
                img.alpha_composite(tile(0, 0, crumble), (px, py))
            elif c in "un":
                col = BLUE if c == "u" else ORANGE
                if c == "u":
                    d.rectangle([px, py, px + 15, py + 15], fill=col[:3] + (200,), outline=(20, 40, 90, 255))
                    d.line([(px + 2, py + 2), (px + 13, py + 2)], fill=(170, 210, 255, 255))
                else:
                    for k in range(0, 16, 3):
                        d.point((px + k, py), fill=col)
                        d.point((px + k, py + 15), fill=col)
                        d.point((px, py + k), fill=col)
                        d.point((px + 15, py + k), fill=col)
            elif c in "gj":
                alpha = 255 if c == "g" else 110
                pl = tile(1, 0, decor)
                pl.putalpha(Image.eval(pl.split()[3], lambda a: a * alpha // 255))
                img.alpha_composite(pl, (px, py))
            elif c in SPIKE_FRAME:
                img.alpha_composite(tile(SPIKE_FRAME[c], 0, spikes), (px, py))
            elif c in "rt":
                sp = tile(0, 0, spikes)
                if c == "t":
                    sp.putalpha(Image.eval(sp.split()[3], lambda a: a * 120 // 255))
                img.alpha_composite(sp, (px, py))
                d.rectangle([px, py + 14, px + 15, py + 15], fill=(255, 215, 90, 255) if c == "r" else (200, 120, 255, 255))
            elif c == "=":
                left = r.at(x - 1, y) == "="
                right = r.at(x + 1, y) == "="
                t = 1 if (left and right) else (0 if not left else 2)
                img.alpha_composite(tile(t, 0, decor), (px, py))
            elif c == "H":
                for k in (2, 7, 12):
                    d.rectangle([px + k, py, px + k + 1, py + 15], fill=IRON)
                d.line([(px, py + 1), (px + 15, py + 1)], fill=(80, 84, 104, 255))
            elif c == "Z":
                d.rectangle([px + 3, py, px + 12, py + 15], fill=(190, 90, 255, 70))
                for k in range(0, 16, 4):
                    d.point((px + 5 + (k % 8) // 2, py + k), fill=(230, 170, 255, 255))
            elif c == "Y":
                d.rectangle([px + 2, py + 12, px + 13, py + 15], fill=(150, 110, 50, 255))
                for k in range(3):
                    d.line([(px + 3, py + 11 - k * 3), (px + 12, py + 9 - k * 3)], fill=(220, 180, 90, 255))
                d.rectangle([px + 1, py + 2, px + 14, py + 4], fill=(212, 170, 80, 255), outline=(90, 60, 30, 255))
            elif c in "()":
                t = sheet_frame(P2 + "/Nuevas/N2_Runa_Impulso.png", 1, 16, 16)
                img.alpha_composite(t if c == ")" else t.transpose(Image.FLIP_LEFT_RIGHT), (px, py))
            elif c == "k":
                img.alpha_composite(sheet_frame(P2 + "/Nuevas/N2_Senda_Prisa.png", 3, 16, 16), (px, py))
            elif c == "V":
                img.alpha_composite(sheet_frame(P2 + "/Nuevas/N2_Velo_Prisa.png", (x + y) % 6, 16, 16), (px, py))
            elif c == "i":
                left = r.at(x - 1, y) == "i"
                right = r.at(x + 1, y) == "i"
                img.alpha_composite(sheet_frame(P2 + "/Nuevas/N2_Escarcha_Lunar.png", 1 if left and right else (0 if not left else 2), 16, 16), (px, py))
            elif c in "/\\":
                t = sheet_frame(P2 + "/Nuevas/N2_Espejo_Arcano.png", 0, 16, 16)
                img.alpha_composite(t if c == "/" else t.transpose(Image.FLIP_LEFT_RIGHT), (px, py))
            elif c == "Q":
                img.alpha_composite(sheet_frame(P2 + "/Nuevas/N2_Rejas_Runicas.png", 0, 16, 16), (px, py))
            elif c == "K":
                img.alpha_composite(sheet_frame(P2 + "/Nuevas/N2_Cerradura_Bronce.png", 0, 16, 16), (px, py))
            elif c == "o":
                img.alpha_composite(sheet_frame(P2 + "/Existentes_v2/N2_Orbe_Eter.png", 0, 16, 16), (px, py))
            elif c == "O":
                img.alpha_composite(sheet_frame(P2 + "/Existentes_v2/N2_Orbe_Eter_Doble.png", 0, 16, 16), (px, py))
            elif c == "G":
                if getattr(r, "optional", False):
                    img.alpha_composite(sheet_frame(P2 + "/Nuevas/N2_Cascabel_CaraB.png", 0, 16, 16), (px, py))
                else:
                    img.alpha_composite(icon(3), (px, py))
            elif c == "C":
                draw_flag(d, px, py)
            elif c == "@":
                img.alpha_composite(mapcat, (px, py))
            elif c == "M":
                img.alpha_composite(icon(6), (px, py))

    if entities:
        draw_entities(img, r, head)

    d = ImageDraw.Draw(img, "RGBA")
    if grid:
        gl = Image.new("RGBA", img.size, (0, 0, 0, 0))
        gd = ImageDraw.Draw(gl)
        for x in range(0, W + 1, T):
            gd.line([(x, head), (x, H + head)], fill=(255, 255, 255, 22))
        for y in range(0, H + 1, T):
            gd.line([(0, y + head), (W, y + head)], fill=(255, 255, 255, 22))
        img.alpha_composite(gl)
    for side, col in ((r.entry, (90, 255, 140, 255)), (r.exit, (255, 120, 90, 255))):
        if side is None:
            continue
        s, yf = side
        x = 0 if s == "L" else W - 3
        d.rectangle([x, (yf - 3) * T + head, x + 2, yf * T + head - 1], fill=col)
    if label:
        cc = ZONE_COLOR[r.zone]
        d.rectangle([0, 0, W, head - 1], fill=DARK)
        d.rectangle([0, 0, 3, head - 1], fill=cc)
        text(img, r.id + "  " + r.name, 8, 4, cc + (255,))
        tag = "%dX%d TILES" % (r.w, r.h)
        text(img, tag, W - text_width(tag) - 6, 4, (164, 155, 181, 255))
    return img


def draw_entities(img, r, head):
    d = ImageDraw.Draw(img, "RGBA")
    H = r.h
    P = lambda c, row: (c * T, row * T + head)            # esquina sup. izq. de un tile
    for e in r.ents:
        k = e["type"]
        if k == "rail":
            pts = e["pts"]
            w, h = e["w"], e.get("h", 1)
            for a, b in zip(pts, pts[1:] + ([pts[0]] if e.get("loop") else [])):
                ax, ay = P(*a)
                bx, by = P(*b)
                d.line([(ax + w * T / 2, ay + h * T / 2), (bx + w * T / 2, by + h * T / 2)], fill=(60, 54, 70, 255), width=3)
                dashed(d, (ax + w * T / 2, ay + h * T / 2), (bx + w * T / 2, by + h * T / 2), (180, 170, 200, 255))
            for q in pts[1:]:
                qx, qy = P(*q)
                stone_block(img, qx, qy, w * T, h * T, e.get("portal", ()), alpha=90)
            px0, py0 = P(*pts[0])
            stone_block(img, px0, py0, w * T, h * T, e.get("portal", ()))
        elif k == "gear":
            ax, ay = P(*e["a"])
            bx, by = P(*e["b"])
            w = e["w"]
            d.line([(ax + w * T / 2, ay + 8), (bx + w * T / 2, by + 8)], fill=(60, 54, 70, 255), width=3)
            arrow(d, (ax + w * T / 2, ay), (bx + w * T / 2, by + 16), (255, 215, 90, 255))
            stone_block(img, bx, by, w * T, T, e.get("portal", ()), alpha=90)
            stone_block(img, ax, ay, w * T, T, e.get("portal", ()))
            draw_gear_icon(d, ax + 6, ay + 8)
            draw_gear_icon(d, ax + w * T - 7, ay + 8)
        elif k == "crusher":
            px, py = P(e["c"], e["r"])
            w, h = e["w"] * T, e["h"] * T
            d.rectangle([px + w / 2 - 1, head, px + w / 2 + 1, py], fill=(70, 70, 90, 255))
            stone_block(img, px, py, w, h)
            d.rectangle([px + 4, py + 6, px + 8, py + 9], fill=(255, 90, 60, 255))
            d.rectangle([px + w - 9, py + 6, px + w - 5, py + 9], fill=(255, 90, 60, 255))
            d.line([(px + 5, py + h - 5), (px + w - 6, py + h - 5)], fill=(30, 22, 48, 255), width=2)
            # recorrido de caída
            fy = py + h
            row = e["r"] + e["h"]
            while row < r.h and all(r.g[row][cc] not in "#WPDX" for cc in range(e["c"], e["c"] + e["w"])):
                row += 1
            dashed(d, (px + w / 2, fy), (px + w / 2, row * T + head), (255, 120, 90, 200), 3)
        elif k == "counter":
            for key in ("a", "b"):
                c, row, w = e[key]
                px, py = P(c, row)
                d.line([(px + w * T / 2, head), (px + w * T / 2, py)], fill=(150, 150, 170, 255))
                stone_block(img, px, py, w * T, T)
            ca, ra, wa = e["a"]
            cb, rb, wb = e["b"]
            d.line([(ca * T + wa * T / 2, head + 6), (cb * T + wb * T / 2, head + 6)], fill=(150, 150, 170, 255))
            draw_gear_icon(d, ca * T + wa * T / 2, head + 6)
            draw_gear_icon(d, cb * T + wb * T / 2, head + 6)
        elif k == "pendulum":
            cx, cy = e["c"] * T + 8, e["r"] * T + 8 + head
            L = e["L"] * T
            amp = math.radians(e.get("amp", 60))
            arc = [(cx + math.sin(a) * L, cy + math.cos(a) * L) for a in [amp * (i / 20.0 - 1) * 1 for i in range(0, 41)]]
            for i in range(0, len(arc) - 1, 2):
                d.line([arc[i], arc[i + 1]], fill=(255, 120, 90, 160))
            bxp, byp = cx, cy + L
            d.line([(cx, cy), (bxp, byp)], fill=(150, 150, 170, 255), width=1)
            d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=IRON)
            d.polygon([(bxp - 10, byp - 4), (bxp + 10, byp - 4), (bxp + 6, byp + 6), (bxp - 6, byp + 6)],
                      fill=(190, 196, 214, 255), outline=(60, 60, 80, 255))
        elif k == "saw":
            pts = [(c * T + 8, row * T + 8 + head) for c, row in e["pts"]]
            for a, b in zip(pts, pts[1:]):
                d.line([a, b], fill=(60, 54, 70, 255), width=3)
                dashed(d, a, b, (255, 200, 120, 255))
            draw_saw(d, pts[0][0], pts[0][1])
        elif k == "flame":
            c, row, dr, L = e["c"], e["r"], e["dir"], e.get("len", 3)
            px, py = P(c, row)
            vec = {"up": (0, -1), "down": (0, 1), "right": (1, 0), "left": (-1, 0)}[dr]
            d.rectangle([px + 3, py + 3, px + 12, py + 12], fill=(70, 60, 80, 255), outline=(30, 22, 48, 255))
            for i in range(1, L + 1):
                fx, fy = px + vec[0] * T * i, py + vec[1] * T * i
                a = 170 - i * 20
                d.ellipse([fx + 3, fy + 2, fx + 12, fy + 14], fill=(255, 140, 40, a))
                d.ellipse([fx + 5, fy + 5, fx + 10, fy + 12], fill=(255, 230, 120, a))
        elif k == "wind":
            c0, r0, c1, r1 = e["rect"]
            x0, y0 = c0 * T, r0 * T + head
            x1, y1 = (c1 + 1) * T, (r1 + 1) * T + head
            img.alpha_composite(Image.new("RGBA", (x1 - x0, y1 - y0), (200, 230, 255, 26)), (int(x0), int(y0)))
            dx, dy = e.get("dx", 0), -e.get("dy", 0)
            col = (220, 240, 255, 200)
            for yy in range(int(y0) + 8, int(y1), 24):
                for xx in range(int(x0) + 8, int(x1), 24):
                    arrow(d, (xx - dx * 5, yy - dy * 5), (xx + dx * 5, yy + dy * 5), col)
        elif k == "armor":
            fr = armor_sheet.crop((0, 0, 24, 24))
            if e.get("face", 1) < 0:
                fr = fr.transpose(Image.FLIP_LEFT_RIGHT)
            start = e.get("start", e["xmin"])
            px = int(start * T + 8 - 12)
            py = int(e["r"] * T + head - 24)
            if e["xmax"] != e["xmin"]:
                y = e["r"] * T + head - 2
                d.line([(e["xmin"] * T + 8, y), ((e["xmax"]) * T + 8, y)], fill=(255, 120, 90, 160))
            img.alpha_composite(fr, (px, py))
        elif k == "fog":
            y = (e["row"] - 2) * T + head
            img.alpha_composite(Image.new("RGBA", (r.w * T, r.h * T + head - y), (150, 60, 200, 90)), (0, y))
            for xx in range(12, r.w * T, 48):
                arrow(d, (xx, y + 18), (xx, y + 4), (220, 170, 255, 255))
        elif k == "crossbow":
            pass
        elif k == "bubble":
            img.alpha_composite(sheet_frame(P2 + "/Nuevas/N2_Burbuja_Eter.png", 0, 24, 24), (e["c"] * T - 4, e["r"] * T + head - 4))
        elif k == "cannon":
            dx, dy = e["dir"]
            ang = math.degrees(math.atan2(dy, dx))
            t = sheet_frame(P2 + "/Nuevas/N2_Canon_Campana.png", 0, 24, 24).rotate(ang, resample=Image.NEAREST)
            img.alpha_composite(t, (e["c"] * T - 4, e["r"] * T + head - 4))
            cx, cy = e["c"] * T + 8, e["r"] * T + head + 8
            arrow(d, (cx, cy), (cx + dx / math.hypot(dx, dy) * 40, cy - dy / math.hypot(dx, dy) * 40), (255, 215, 90, 255), 2)
        elif k == "echo":
            ax, ay = P(*e["a"])
            bx, by = P(*e["b"])
            w, h = e["w"], e.get("h", 1)
            d.line([(ax + w * T / 2, ay + h * T / 2), (bx + w * T / 2, by + h * T / 2)], fill=(60, 40, 90, 255), width=3)
            dashed(d, (ax + w * T / 2, ay + h * T / 2), (bx + w * T / 2, by + h * T / 2), (208, 140, 242, 255))
            for (qx, qy, al) in ((bx, by, 90), (ax, ay, 255)):
                for j in range(w):
                    for i in range(h):
                        rx = 0 if j == 0 else (2 if j == w - 1 else 1)
                        ry = 0 if i == 0 else (2 if i == h - 1 else 1)
                        if h == 1:
                            ry = 1
                        t = sheet_frame(P2 + "/Nuevas/N2_Bloque_Eco.png", ry * 3 + rx, 16, 16, 3)
                        if al < 255:
                            t.putalpha(Image.eval(t.split()[3], lambda a: a * al // 255))
                        img.alpha_composite(t, (qx + j * T, qy + i * T))
                if e.get("portal"):
                    stone_block(img, qx, qy, w * T, h * T, e.get("portal", ()), alpha=al)
        elif k == "gong":
            img.alpha_composite(sheet_frame(P2 + "/Nuevas/N2_Gong_Prisa.png", 1, 24, 32), (e["c"] * T - 4, e["r"] * T + head - 12))
        elif k == "key":
            img.alpha_composite(sheet_frame(P2 + "/Nuevas/N2_Llave_Bronce.png", 0, 16, 16), P(e["c"], e["r"]))
        elif k == "lowgrav":
            c0, r0, c1, r1 = e["rect"]
            x0, y0 = c0 * T, r0 * T + head
            img.alpha_composite(Image.new("RGBA", ((c1 - c0 + 1) * T, (r1 - r0 + 1) * T), (155, 79, 201, 34)), (x0, y0))
            mot = sheet_frame(P2 + "/Nuevas/N2_Zona_Levedad.png", 0, 16, 16)
            for yy in range(r0, r1 + 1, 2):
                for xx in range(c0, c1 + 1, 2):
                    img.alpha_composite(mot, (xx * T, yy * T + head))
            d.rectangle([x0, y0, (c1 + 1) * T - 1, (r1 + 1) * T + head - 1], outline=(208, 140, 242, 160))
        elif k == "rush":
            pts = [(c * T + 8, row * T + head + 8) for c, row in e["pts"]]
            for a, b in zip(pts, pts[1:]):
                dashed(d, a, b, (243, 197, 60, 200), 3)
            for (qx, qy) in pts:
                img.alpha_composite(sheet_frame(P2 + "/Nuevas/N2_Campanilla_Fugaz.png", 0, 16, 16), (qx - 8, qy - 8))
            text(img, "%.1fS" % e.get("limit", 3.0), pts[0][0] - 8, pts[0][1] - 20, (243, 197, 60, 255))


def to_px(r, x, y, head):
    return x * T, (r.h - y) * T + head
