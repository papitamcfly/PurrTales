# -*- coding: utf-8 -*-
"""
Generador de planos visuales y documentación del Nivel 2: La Torre (Ascenso).
Usa los sprites reales del proyecto (N2_Tileset_Torre, N2_Plataformas_Decoracion,
N2_Pinchos_Hierro, N2_Plataforma_Desmorona, N2_Armadura_Animada,
Superficie_Portal_Universal, fondos parallax de Torre y UI_Fuente_5x7) para renderizar:
  - Docs/Nivel2/Nivel2_Plano_General.png
  - Docs/Nivel2/Nivel2_Zona_A..E.png
  - Docs/Nivel2/salas/sala_01..20.png
  - Docs/Nivel2/Nivel2_Salas_ASCII.txt
  - Docs/Nivel2/Nivel2_Salas.json
  - Docs/Nivel2/Plano_Nivel2.md
  - Docs/Nivel2/README.md
"""
import json
import math
import os
from PIL import Image, ImageDraw, ImageEnhance

import sim as S
import tas as T
import salas  # noqa: F401
from plano import ROOMS, ZONES, validate_layout

VERIF_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.normpath(os.path.join(VERIF_DIR, ".."))
SALAS_PNG_DIR = os.path.join(OUT_DIR, "salas")
REPO_ROOT = os.path.normpath(os.path.join(OUT_DIR, "..", ".."))
ART_N2 = os.path.join(REPO_ROOT, "Assets", "_Juego", "Art", "Purr-tales", "Nivel2_Torre")
ART_N1_ANIM = os.path.join(REPO_ROOT, "Assets", "_Juego", "Art", "Purr-tales", "Nivel1_Grutas", "Animado")
ART_PORTAL = os.path.join(REPO_ROOT, "Assets", "_Juego", "Art", "Nuevos_Gameplay", "Superficie_Portal_Universal")
ART_UI = os.path.join(REPO_ROOT, "Assets", "_Juego", "Art", "Purr-tales", "UI")

os.makedirs(SALAS_PNG_DIR, exist_ok=True)

ZONE_COLORS = {
    "A": (255, 212, 102),
    "B": (102, 224, 248),
    "C": (184, 144, 255),
    "D": (255, 134, 96),
    "E": (255, 232, 168),
}

BG_DARK = (16, 12, 26, 255)
HEADER_BG = (22, 18, 36, 255)
ENTRY_COLOR = (90, 235, 145, 255)
EXIT_COLOR = (255, 120, 82, 255)
BLUE_PORTAL = (48, 178, 255, 255)
ORANGE_PORTAL = (255, 146, 36, 255)
WHITE_PATH = (248, 250, 255, 235)
CRUMBLE_ACCENT = (255, 186, 74, 255)
WALL_TINT_EDGE = (110, 222, 245, 220)


# =============================================================================
# Carga de fuente bitmap 5x7 del juego
# =============================================================================

class PixelFont:
    def __init__(self):
        self.sheet = Image.open(os.path.join(ART_UI, "UI_Fuente_5x7.png")).convert("RGBA")
        orden_path = os.path.join(ART_UI, "UI_Fuente_5x7_orden.txt")
        with open(orden_path, "r", encoding="utf-8") as f:
            lines = [l.rstrip("\r\n") for l in f]
        self.chars = lines[1]
        self.map = {}
        for i, ch in enumerate(self.chars):
            c = i % 16
            r = i // 16
            glyph = self.sheet.crop((c * 6, r * 10, c * 6 + 6, r * 10 + 10))
            self.map[ch] = glyph

    def draw(self, img, x, y, text, color=(255, 255, 255), scale=1):
        cx = int(x)
        cy = int(y)
        for ch in text.upper():
            if ch == "×":
                ch = "x"
            g = self.map.get(ch)
            if g is None:
                # Fallback sin acento o espacio
                alt = {"Á": "A", "É": "E", "Í": "I", "Ó": "O", "Ú": "U", "Ü": "U", "→": "-", "·": "."}.get(ch, " ")
                g = self.map.get(alt, self.map[" "])
            if scale != 1:
                g = g.resize((6 * scale, 10 * scale), Image.NEAREST)
            # Teñir manteniendo alpha
            tinted = Image.new("RGBA", g.size, color + (255,))
            alpha = g.split()[3]
            tinted.putalpha(alpha)
            img.paste(tinted, (cx, cy), tinted)
            cx += 6 * scale
        return cx

    def width(self, text, scale=1):
        return len(text) * 6 * scale


# =============================================================================
# Carga de sprites reales del Nivel 2
# =============================================================================

class ArtAssets:
    def __init__(self):
        self.font = PixelFont()

        # 1. Tileset principal de la Torre + reglas 47-tile blob
        self.tileset_img = Image.open(os.path.join(ART_N2, "N2_Tileset_Torre.png")).convert("RGBA")
        with open(os.path.join(ART_N2, "N2_Tileset_Torre_reglas.json"), "r", encoding="utf-8") as f:
            rules = json.load(f)
        self.rock_tiles = {}
        for item in rules:
            if item["mask"] in self.rock_tiles:
                continue  # conservar variante principal (index 46 para mask 255)
            c, r = item["col"], item["row"]
            self.rock_tiles[item["mask"]] = self.tileset_img.crop((c * 16, r * 16, c * 16 + 16, r * 16 + 16))
        self.rock_crack = self.tileset_img.crop((7 * 16, 5 * 16, 8 * 16, 6 * 16))

        # Variante escalable (W): tinte azulado frío para diferenciarla con total claridad de '#'
        self.wall_tiles = {}
        for mask, tile in self.rock_tiles.items():
            self.wall_tiles[mask] = self._tint_wall(tile)

        # 2. Plataformas One-Way (=) y decoración
        decor = Image.open(os.path.join(ART_N2, "N2_Plataformas_Decoracion.png")).convert("RGBA")
        self.plat_left = decor.crop((0, 0, 16, 16))
        self.plat_mid = decor.crop((16, 0, 32, 16))
        self.plat_right = decor.crop((32, 0, 48, 16))
        self.plat_single = decor.crop((48, 0, 64, 16))
        self.banner_tall = decor.crop((64, 0, 80, 32))
        self.torch = decor.crop((96, 0, 112, 16))

        # 3. Pinchos de hierro (^ v > <)
        spikes = Image.open(os.path.join(ART_N2, "N2_Pinchos_Hierro.png")).convert("RGBA")
        self.spikes = {
            "^": spikes.crop((0, 0, 16, 16)),
            "v": spikes.crop((16, 0, 32, 16)),
            ">": spikes.crop((32, 0, 48, 16)),
            "<": spikes.crop((48, 0, 64, 16)),
        }

        # 4. Plataforma que se desmorona (D): frame 0 (16x16) con borde/grieta ámbar legible
        crumble_sheet = Image.open(os.path.join(ART_N2, "N2_Plataforma_Desmorona.png")).convert("RGBA")
        crumble_raw = crumble_sheet.crop((0, 0, 16, 16))
        self.crumble = self._accent_crumble(crumble_raw)

        # 5. Armadura animada (A): frame 0 (24x24)
        armor_sheet = Image.open(os.path.join(ART_N2, "N2_Armadura_Animada.png")).convert("RGBA")
        self.armor = armor_sheet.crop((0, 0, 24, 24))

        # 6. Superficie Portal Universal (P) + reglas
        portal_sheet = Image.open(os.path.join(ART_PORTAL, "Superficie_Portal_Universal.png")).convert("RGBA")
        with open(os.path.join(ART_PORTAL, "Superficie_Portal_Universal_reglas.json"), "r", encoding="utf-8") as f:
            prules = json.load(f)["tiles"]
        self.portal_tiles = {}
        for item in prules:
            s = item["lados_expuestos"]
            key = (s["N"], s["E"], s["S"], s["O"])
            c, r = item["col"], item["row"]
            self.portal_tiles[key] = portal_sheet.crop((c * 16, r * 16, c * 16 + 16, r * 16 + 16))
        self.portal_fallback = self.portal_tiles[(1, 1, 1, 1)]

        # 7. Entidades compartidas (Gema, Checkpoint, Meta, Gato)
        self.gem = Image.open(os.path.join(ART_N1_ANIM, "N1_Gema.png")).convert("RGBA").crop((0, 0, 16, 16))
        self.lantern = Image.open(os.path.join(ART_N1_ANIM, "N1_Farol_Checkpoint.png")).convert("RGBA").crop((0, 0, 16, 32))
        self.goal = Image.open(os.path.join(ART_N1_ANIM, "N1_Corazon_Meta.png")).convert("RGBA").crop((0, 0, 32, 32))
        cat_path = os.path.join(ART_UI, "Mapa", "UI_Mapa_Gato.png")
        self.cat = Image.open(cat_path).convert("RGBA").crop((0, 0, 16, 16)) if os.path.exists(cat_path) else None

        # 8. Fondo compuesto de la Torre (parallax 1..4)
        bg = Image.open(os.path.join(ART_N2, "Fondos", "N2_Fondo_1_Cielo.png")).convert("RGBA")
        for fn in ("N2_Fondo_2_Nubes_Lejanas.png", "N2_Fondo_3_Montanas_Castillos.png", "N2_Fondo_4_Niebla_Cercana.png"):
            layer = Image.open(os.path.join(ART_N2, "Fondos", fn)).convert("RGBA")
            bg = Image.alpha_composite(bg, layer)
        # Oscurecer ligeramente el fondo para máximo contraste de la geometría y la ruta blanca
        bg = ImageEnhance.Brightness(bg).enhance(0.55)
        self.bg_base = bg

    @staticmethod
    def _tint_wall(tile):
        out = tile.copy()
        px = out.load()
        for y in range(16):
            for x in range(16):
                r, g, b, a = px[x, y]
                if a == 0:
                    continue
                nr = min(255, int(r * 0.62 + 18))
                ng = min(255, int(g * 1.15 + 36))
                nb = min(255, int(b * 1.32 + 52))
                px[x, y] = (nr, ng, nb, a)
        return out

    @staticmethod
    def _accent_crumble(tile):
        out = tile.copy()
        px = out.load()
        for y in range(16):
            for x in range(16):
                r, g, b, a = px[x, y]
                if a == 0:
                    continue
                nr = min(255, int(r * 1.28 + 38))
                ng = min(255, int(g * 1.05 + 16))
                nb = min(255, int(b * 0.72))
                px[x, y] = (nr, ng, nb, a)
        # Línea superior ámbar sutil para identificación instantánea de 'D'
        draw = ImageDraw.Draw(out)
        draw.line([(1, 0), (14, 0)], fill=CRUMBLE_ACCENT)
        return out


# =============================================================================
# Autotile helpers
# =============================================================================

def rock_mask(room, c, r, group_chars):
    def has(dc, dr):
        nc, nr = c + dc, r + dr
        if nc < 0 or nc >= room.w or nr < 0 or nr >= room.h:
            return True  # borde de sala cuenta como conectado para bordes limpios
        return room.g[nr][nc] in group_chars

    n = has(0, -1)
    e = has(1, 0)
    s = has(0, 1)
    o = has(-1, 0)
    ne = n and e and has(1, -1)
    se = s and e and has(1, 1)
    so = s and o and has(-1, 1)
    no = n and o and has(-1, -1)
    return (1 if n else 0) | (2 if ne else 0) | (4 if e else 0) | (8 if se else 0) | \
           (16 if s else 0) | (32 if so else 0) | (64 if o else 0) | (128 if no else 0)


def portal_key(room, c, r):
    def exposed(dc, dr):
        nc, nr = c + dc, r + dr
        if nc < 0 or nc >= room.w or nr < 0 or nr >= room.h:
            return 0
        return 0 if room.g[nr][nc] == "P" else 1
    return (exposed(0, -1), exposed(1, 0), exposed(0, 1), exposed(-1, 0))


# =============================================================================
# Render de una sala (16 px/tile nativos)
# =============================================================================

def render_room_native(room, sim_res, art, draw_grid=False):
    tw, th = room.w * 16, room.h * 16
    img = Image.new("RGBA", (tw, th), BG_DARK)

    # Fondo parallax escalado preservando aspecto y rellenando la sala
    bg = art.bg_base
    scale = max(tw / bg.width, th / bg.height)
    bw, bh = int(round(bg.width * scale)), int(round(bg.height * scale))
    bg_s = bg.resize((bw, bh), Image.NEAREST)
    ox = (bw - tw) // 2
    oy = max(0, bh - th)
    img.paste(bg_s.crop((ox, oy, ox + tw, oy + th)), (0, 0))

    draw = ImageDraw.Draw(img, "RGBA")

    # Rejilla sutil sobre el fondo (si se solicita)
    if draw_grid:
        for c in range(1, room.w):
            draw.line([(c * 16, 0), (c * 16, th - 1)], fill=(255, 255, 255, 38))
        for r in range(1, room.h):
            draw.line([(0, r * 16), (tw - 1, r * 16)], fill=(255, 255, 255, 38))

    # 1. Terreno (#), Paredes escalables (W), Superficies Portal (P), Plataformas (=, D), Pinchos (^v><)
    solid_group = set("#W")
    for r in range(room.h):
        for c in range(room.w):
            ch = room.g[r][c]
            px, py = c * 16, r * 16
            if ch == "#":
                m = rock_mask(room, c, r, solid_group)
                if m == 255 and ((c * 7 + r * 13) % 11 == 0):
                    tile = art.rock_crack
                else:
                    tile = art.rock_tiles.get(m, art.rock_tiles[255])
                img.paste(tile, (px, py), tile)
            elif ch == "W":
                m = rock_mask(room, c, r, solid_group)
                tile = art.wall_tiles.get(m, art.wall_tiles[255])
                img.paste(tile, (px, py), tile)
                # Borde luminoso en caras laterales expuestas para señalar escalabilidad
                if c > 0 and room.g[r][c - 1] not in solid_group:
                    draw.line([(px, py), (px, py + 15)], fill=WALL_TINT_EDGE)
                if c < room.w - 1 and room.g[r][c + 1] not in solid_group:
                    draw.line([(px + 15, py), (px + 15, py + 15)], fill=WALL_TINT_EDGE)
            elif ch == "P":
                k = portal_key(room, c, r)
                tile = art.portal_tiles.get(k, art.portal_fallback)
                img.paste(tile, (px, py), tile)
            elif ch == "=":
                left_eq = (c > 0 and room.g[r][c - 1] == "=")
                right_eq = (c < room.w - 1 and room.g[r][c + 1] == "=")
                if left_eq and right_eq:
                    tile = art.plat_mid
                elif left_eq:
                    tile = art.plat_right
                elif right_eq:
                    tile = art.plat_left
                else:
                    tile = art.plat_single
                img.paste(tile, (px, py), tile)
            elif ch == "D":
                img.paste(art.crumble, (px, py), art.crumble)
            elif ch in "^v><":
                tile = art.spikes[ch]
                img.paste(tile, (px, py), tile)

    # 2. Barras de patrulla de Armaduras (A) antes de dibujar sprites
    for arm in sim_res.armors:
        ay_px = int(round((room.h - arm.y) * 16)) - 2
        x0_px = int(round(arm.min_x * 16))
        x1_px = int(round(arm.max_x * 16))
        if x1_px - x0_px > 6:
            draw.line([(x0_px, ay_px), (x1_px, ay_px)], fill=(255, 92, 92, 165), width=2)
            draw.polygon([(x0_px, ay_px), (x0_px + 4, ay_px - 3), (x0_px + 4, ay_px + 3)], fill=(255, 92, 92, 200))
            draw.polygon([(x1_px, ay_px), (x1_px - 4, ay_px - 3), (x1_px - 4, ay_px + 3)], fill=(255, 92, 92, 200))

    # 3. Entidades (@, C, G, A, M)
    for r in range(room.h):
        for c in range(room.w):
            ch = room.g[r][c]
            px, py = c * 16, r * 16
            if ch == "@":
                if art.cat is not None:
                    cw, chh = art.cat.size
                    img.paste(art.cat, (px + (16 - cw) // 2, py + 16 - chh), art.cat)
                else:
                    draw.ellipse([px + 3, py + 3, px + 13, py + 13], fill=(255, 220, 80, 255))
            elif ch == "C":
                # Farol / bandera de checkpoint apoyado en la base del tile
                img.paste(art.lantern, (px, py - 16), art.lantern)
            elif ch == "G":
                # Halo suave + sprite de gema
                draw.ellipse([px - 2, py - 2, px + 18, py + 18], fill=(95, 235, 255, 55))
                img.paste(art.gem, (px, py), art.gem)
            elif ch == "A":
                # Armadura 24x24 centrada en el tile y apoyada en el suelo (py + 16)
                img.paste(art.armor, (px - 4, py - 8), art.armor)
            elif ch == "M":
                # Meta 32x32 centrada sobre el altar
                draw.ellipse([px - 10, py - 18, px + 26, py + 18], fill=(255, 225, 110, 75))
                img.paste(art.goal, (px - 8, py - 16), art.goal)

    # 4. Marcas de entrada (verde) y salida (coral)
    if room.entry:
        es, ev = room.entry
        if es == "L":
            y1 = ev * 16
            draw.rectangle([0, max(0, y1 - 48), 2, y1], fill=ENTRY_COLOR)
        elif es == "R":
            y1 = ev * 16
            draw.rectangle([tw - 3, max(0, y1 - 48), tw - 1, y1], fill=ENTRY_COLOR)
        elif es == "B":
            x0 = max(0, (ev - 1) * 16)
            x1 = min(tw - 1, (ev + 3) * 16 - 1)
            draw.rectangle([x0, th - 3, x1, th - 1], fill=ENTRY_COLOR)
    if room.exit:
        xs, xv = room.exit
        if xs == "R":
            y1 = xv * 16
            draw.rectangle([tw - 3, max(0, y1 - 48), tw - 1, y1], fill=EXIT_COLOR)
        elif xs == "L":
            y1 = xv * 16
            draw.rectangle([0, max(0, y1 - 48), 2, y1], fill=EXIT_COLOR)
        elif xs == "T":
            x0 = max(0, (xv - 1) * 16)
            x1 = min(tw - 1, (xv + 3) * 16 - 1)
            draw.rectangle([x0, 0, x1, 2], fill=EXIT_COLOR)

    # 5. Portales abiertos durante la solución TAS (barras azul/naranja orientadas)
    portals_seen = []
    for ev in sim_res.trace:
        if isinstance(ev, tuple) and ev[0] == "portal":
            _, color, (ppx, ppy, nx, ny) = ev
            portals_seen.append((color, ppx, ppy, nx, ny))
    for color, ppx, ppy, nx, ny in portals_seen:
        col = BLUE_PORTAL if color == "blue" else ORANGE_PORTAL
        tx, ty = ny, -nx
        half = S.PORTAL_W * 0.5
        ax = (ppx - tx * half) * 16
        ay = (room.h - (ppy - ty * half)) * 16
        bx = (ppx + tx * half) * 16
        by = (room.h - (ppy + ty * half)) * 16
        # Desplazar 1 px hacia fuera para visibilidad sobre el borde de P
        ax += nx * 1.5
        ay -= ny * 1.5
        bx += nx * 1.5
        by -= ny * 1.5
        draw.line([(ax, ay), (bx, by)], fill=(10, 10, 20, 230), width=5)
        draw.line([(ax, ay), (bx, by)], fill=col, width=3)

    # 6. Trayectoria TAS verificada (línea blanca discontinua; se corta en teletransportes)
    pts = [p for p in sim_res.trace if isinstance(p, tuple) and isinstance(p[0], float)]
    seg = []
    segs = []
    for x, y in pts:
        sx, sy = x * 16.0, (room.h - y) * 16.0
        if seg and math.hypot(sx - seg[-1][0], sy - seg[-1][1]) > 40:
            segs.append(seg)
            seg = [(sx, sy)]
        else:
            seg.append((sx, sy))
    if seg:
        segs.append(seg)

    for spts in segs:
        acc = 0.0
        for i in range(len(spts) - 1):
            x0, y0 = spts[i]
            x1, y1 = spts[i + 1]
            d = math.hypot(x1 - x0, y1 - y0)
            if d < 1e-4:
                continue
            # Trazar segmentos discontinuos de 5 px / 4 px hueco
            pos = 0.0
            while pos < d:
                step = min(2.5, d - pos)
                if int((acc + pos) / 4.5) % 2 == 0:
                    t0, t1 = pos / d, (pos + step) / d
                    p0 = (x0 + (x1 - x0) * t0, y0 + (y1 - y0) * t0)
                    p1 = (x0 + (x1 - x0) * t1, y0 + (y1 - y0) * t1)
                    draw.line([p0, p1], fill=WHITE_PATH, width=2)
                pos += step
            acc += d

    return img


# =============================================================================
# Render individual sala_XX.png (con cabecera, rejilla y coordenadas legibles)
# =============================================================================

def render_single_room_card(room, sim_res, art):
    scale = 2  # 32 px/tile -> coordenadas súper nítidas
    native = render_room_native(room, sim_res, art, draw_grid=True)
    body = native.resize((native.width * scale, native.height * scale), Image.NEAREST)

    left_margin = 28
    top_axis = 18
    header_h = 30
    pad = 8
    total_w = left_margin + body.width + pad
    total_h = header_h + top_axis + body.height + pad

    card = Image.new("RGBA", (total_w, total_h), BG_DARK)
    draw = ImageDraw.Draw(card, "RGBA")
    zcol = ZONE_COLORS[room.zone]

    # Cabecera
    draw.rectangle([0, 0, total_w - 1, header_h - 1], fill=HEADER_BG)
    draw.rectangle([0, 0, 5, header_h - 1], fill=zcol + (255,))
    art.font.draw(card, 14, 6, "%s  %s" % (room.id, room.name), color=zcol, scale=2)
    meta = "%dX%d  %s-%s" % (room.w, room.h, room.entry[0], room.exit[0])
    mw = art.font.width(meta, scale=1)
    art.font.draw(card, total_w - mw - 10, 10, meta, color=(190, 195, 215), scale=1)

    # Eje de columnas (arriba)
    for c in range(room.w):
        cx = left_margin + c * 16 * scale
        lbl = "%02d" % c
        col_c = (230, 232, 245) if c % 5 == 0 else (130, 136, 162)
        art.font.draw(card, cx + 9, header_h + 4, lbl, color=col_c, scale=1)

    # Eje de filas (izquierda)
    for r in range(room.h):
        ry = header_h + top_axis + r * 16 * scale
        lbl = "%02d" % r
        col_r = (230, 232, 245) if r % 5 == 0 else (130, 136, 162)
        art.font.draw(card, 6, ry + 11, lbl, color=col_r, scale=1)

    card.paste(body, (left_margin, header_h + top_axis), body)
    # Borde exterior fino
    draw.rectangle(
        [left_margin - 1, header_h + top_axis - 1, left_margin + body.width, header_h + top_axis + body.height],
        outline=zcol + (140,), width=1
    )
    return card


# =============================================================================
# Render por Zona (Nivel2_Zona_A..E.png)
# =============================================================================

def render_zone_sheet(zone_letter, zone_rooms, sims, art):
    zcol = ZONE_COLORS[zone_letter]
    scale = 2  # 32 px/tile, crisp pixel art
    cards = []
    for r in zone_rooms:
        native = render_room_native(r, sims[r.id], art, draw_grid=False)
        body = native.resize((native.width * scale, native.height * scale), Image.NEAREST)
        hdr_h = 26
        cimg = Image.new("RGBA", (body.width, hdr_h + body.height), HEADER_BG)
        d = ImageDraw.Draw(cimg, "RGBA")
        d.rectangle([0, 0, 5, hdr_h - 1], fill=zcol + (255,))
        art.font.draw(cimg, 12, 4, "%s  %s" % (r.id, r.name), color=zcol, scale=2)
        dir_str = "%s-%s" % (r.entry[0], r.exit[0])
        gema_str = "  (GEMA)" if r.count("G") else ""
        info = "%dX%d TILES  %s%s" % (r.w, r.h, dir_str, gema_str)
        iw = art.font.width(info, scale=1)
        art.font.draw(cimg, body.width - iw - 8, 8, info, color=(190, 195, 220), scale=1)
        cimg.paste(body, (0, hdr_h), body)
        d.rectangle([0, 0, body.width - 1, hdr_h + body.height - 1], outline=zcol + (120,), width=1)
        cards.append(cimg)

    pad_x = 24
    pad_y = 22
    gap_y = 24
    banner_h = 56
    legend_h = 26
    max_w = max(c.width for c in cards)
    total_w = max(max_w + pad_x * 2, 760)
    total_h = banner_h + legend_h + pad_y + sum(c.height for c in cards) + gap_y * (len(cards) - 1) + pad_y

    sheet = Image.new("RGBA", (total_w, total_h), BG_DARK)
    draw = ImageDraw.Draw(sheet, "RGBA")
    # Banner superior
    art.font.draw(sheet, pad_x, 14, "ZONA %s   %s" % (zone_letter, ZONES[zone_letter]), color=zcol, scale=3)
    # Barra de leyenda compacta
    ly = banner_h + 2
    items = [
        ("RUTA TAS", (245, 248, 255)),
        ("PORTAL AZUL", (48, 178, 255)),
        ("NARANJA", (255, 146, 36)),
        ("D DESMORONA", (255, 186, 74)),
        ("W ESCALABLE", (110, 222, 245)),
        ("A ARMADURA", (255, 102, 102)),
        ("G GEMA", (95, 235, 255)),
    ]
    lx = pad_x
    for lbl, col in items:
        draw.rectangle([lx, ly + 2, lx + 8, ly + 10], fill=col + (255,))
        lx = art.font.draw(sheet, lx + 12, ly + 1, lbl, color=(205, 210, 230), scale=1) + 14

    y = banner_h + legend_h + pad_y // 2
    for cimg in cards:
        sheet.paste(cimg, (pad_x, y), cimg)
        y += cimg.height + gap_y
    return sheet


# =============================================================================
# Render Plano General 2D de toda la Torre (Nivel2_Plano_General.png)
# =============================================================================

def render_general_map(layout, sims, art):
    px_per_tile = 6  # 155x310 -> 930x1860 px + márgenes (súper nítido y legible)
    xs0 = [layout[r.id][0] for r in ROOMS]
    xs1 = [layout[r.id][0] + r.w for r in ROOMS]
    ys0 = [layout[r.id][1] - r.h for r in ROOMS]
    ys1 = [layout[r.id][1] for r in ROOMS]
    min_x, max_x = min(xs0), max(xs1)
    min_y, max_y = min(ys0), max(ys1)

    pad = 36
    top_bar = 68
    canvas_w = (max_x - min_x) * px_per_tile + pad * 2
    canvas_h = (max_y - min_y) * px_per_tile + pad * 2 + top_bar

    canvas = Image.new("RGBA", (canvas_w, canvas_h), BG_DARK)
    draw = ImageDraw.Draw(canvas, "RGBA")

    # Título y leyenda de zonas
    art.font.draw(canvas, pad, 12, "NIVEL 2: LA TORRE (ASCENSO)  -  20 SALAS  -  %dX%d TILES" % (
        max_x - min_x, max_y - min_y
    ), color=(255, 232, 168), scale=2)
    lx = pad
    for z in ("A", "B", "C", "D", "E"):
        col = ZONE_COLORS[z]
        draw.rectangle([lx, 42, lx + 10, 52], fill=col + (255,))
        lx = art.font.draw(canvas, lx + 14, 41, "%s %s" % (z, ZONES[z]), color=col, scale=1) + 18

    # Dibujar cada sala en su posición exacta 2D
    for r in ROOMS:
        ox, otop = layout[r.id]
        sx = pad + (ox - min_x) * px_per_tile
        sy = top_bar + pad + (max_y - otop) * px_per_tile
        rw = r.w * px_per_tile
        rh = r.h * px_per_tile

        native = render_room_native(r, sims[r.id], art, draw_grid=False)
        mini = native.resize((rw, rh), Image.NEAREST)
        canvas.paste(mini, (sx, sy), mini)

        zcol = ZONE_COLORS[r.zone]
        draw.rectangle([sx, sy, sx + rw - 1, sy + rh - 1], outline=zcol + (255,), width=2)
        # Etiqueta de número de sala con fondo oscuro legible
        draw.rectangle([sx + 2, sy + 2, sx + 22, sy + 15], fill=(12, 10, 22, 220))
        art.font.draw(canvas, sx + 4, sy + 3, r.id, color=zcol, scale=1)

    return canvas


# =============================================================================
# Generación de textos: ASCII, JSON, Plano_Nivel2.md, README.md
# =============================================================================

def format_ascii_block(rows):
    w = len(rows[0])
    tens = "".join(str(c // 10) if c % 10 == 0 else " " for c in range(w))
    ones = "".join(str(c % 10) for c in range(w))
    out = ["     " + tens, "     " + ones]
    for i, row in enumerate(rows):
        out.append("%3d  %s" % (i, row))
    return "\n".join(out)


def write_ascii_txt(layout, sims):
    lines = [
        "LEYENDA (1 carácter = 1 tile de 16 px = 1 unidad)",
        "  #  piedra de torre (Ground)            — NO se escala",
        "  W  muro escalable (Wall)               — wall-slide / wall-jump / wall-bounce",
        "  P  superficie arcana (PortalSurface)   — único lugar donde abre la pistola de portales",
        "  =  plataforma one-way (se atraviesa desde abajo; usada también como sello anti-bucle en entradas B)",
        "  D  plataforma que se desmorona         — sólida 0.50 s al pisarla, colapsa y reaparece en 2.50 s",
        "  ^ v < >  pinchos de hierro (Hazard)    — hitbox de medio tile del lado de la base",
        "  A  armadura animada                    — patrulla su cornisa; tocar sin dash mata, dash derrota y recarga dash",
        "  G  gema coleccionable (10 en total)    — todas verificadas con ruta ida + salida viva",
        "  C  checkpoint / farol de respawn",
        "  @  inicio del nivel                    M  meta (cima de la torre)                    .  aire",
        "Filas de arriba hacia abajo (fila 0 = techo). En el Tilemap con origen abajo-izquierda: y_unity = alto - 1 - fila.",
        "Entrada/salida: ('L'|'R', fila_suelo) · ('B'|'T', col_ancla) · ('M', 0).",
        "",
    ]
    for r in ROOMS:
        ox, otop = layout[r.id]
        lines.append("=" * 76)
        lines.append("SALA %s · %s  [Zona %s · %s]  %s" % (r.id, r.name, r.zone, ZONES[r.zone], r.kind))
        lines.append("Tamaño: %d x %d tiles   Origen 2D: (%d, %d)   Entrada: %r   Salida: %r   Tiempo 1ª vez: ~%ds" % (
            r.w, r.h, ox, otop, r.entry, r.exit, r.time_est
        ))
        lines.append("Habilidad: %s" % r.skill)
        lines.append("")
        lines.append(format_ascii_block(r.ascii()))
        lines.append("")
        for n in r.notes:
            lines.append("  · %s" % n)
        lines.append("")
    with open(os.path.join(OUT_DIR, "Nivel2_Salas_ASCII.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def write_salas_json(layout, sims):
    data = []
    for r in ROOMS:
        ox, otop = layout[r.id]
        s = sims[r.id]
        data.append({
            "id": r.id,
            "nombre": r.name,
            "zona": r.zone,
            "zona_nombre": ZONES[r.zone],
            "tipo": r.kind,
            "ancho": r.w,
            "alto": r.h,
            "originX": ox,
            "originTop": otop,
            "entrada": list(r.entry),
            "salida": list(r.exit),
            "habilidad": r.skill,
            "notas": r.notes,
            "tiempo_s": r.time_est,
            "gema": r.count("G") > 0,
            "filas": r.ascii(),
            "verificada": {
                "t": round(s.t, 2),
                "teleports": s.teleports,
                "armaduras": sum(1 for a in s.armors if not a.alive),
            },
        })
    with open(os.path.join(OUT_DIR, "Nivel2_Salas.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)


def fmt_dir(tup):
    side, val = tup
    if side == "L":
        return "izquierda, piso en fila %d" % val
    if side == "R":
        return "derecha, piso en fila %d" % val
    if side == "B":
        return "abajo (col %d, sello `=` anti-bucle)" % val
    if side == "T":
        return "arriba (col %d)" % val
    if side == "M":
        return "meta (`M`)"
    return repr(tup)


def write_plano_md(layout, sims):
    xs0 = [layout[r.id][0] for r in ROOMS]
    xs1 = [layout[r.id][0] + r.w for r in ROOMS]
    ys0 = [layout[r.id][1] - r.h for r in ROOMS]
    ys1 = [layout[r.id][1] for r in ROOMS]
    tw, th = max(xs1) - min(xs0), max(ys1) - min(ys0)
    total_time = sum(r.time_est for r in ROOMS)

    lines = [
        "# Nivel 2: La Torre (\"Ascenso\") — Plano Completo (20 salas)",
        "",
        "Diseño verificado físicamente en `Docs/Nivel2/verificacion/` (réplica exacta de `PlayerMovement.cs`, `PlayerDash.cs`, portales, plataformas que se desmoronan `D` y armaduras animadas `A`).",
        "",
        "- **Dimensiones totales de la torre encadenada:** `%d × %d` tiles (`X: [%d, %d]`, `Y: [%d, %d]`), **0 traslapes** de `RoomZone`." % (
            tw, th, min(xs0), max(xs1), min(ys0), max(ys1)
        ),
        "- **Portales activos desde la Sala 01** (Cascabel Arcano obtenido en el Nivel 1); las salas de 30–34 tiles están diseñadas para aprovechar la **Vista Táctica (`Tab`)**.",
        "- **Regla anti-bucle en entradas verticales (`B`):** toda sala con entrada inferior tiene plataforma `OneWay` (`=`) sellando el umbral en la fila inferior para aterrizar de inmediato sin caer de vuelta a la sala previa.",
        "- **10 Gemas coleccionables (`G`):** 2 por zona, todas opcionales y verificadas con ruta de ida y salida viva en `verificacion/gemas.py`.",
        "- **Tiempo estimado 1.ª partida:** ~%d min %02d s (%d s en 20 salas)." % (total_time // 60, total_time % 60, total_time),
        "",
        "## Leyenda",
        "",
        "| Símbolo | Elemento | Comportamiento físico |",
        "| --- | --- | --- |",
        "| `#` | Piedra de torre (`Ground`) | Sólida; NO se escala |",
        "| `W` | Muro escalable (`Wall`) | Permite Wall-Slide, Wall-Jump y Wall-Bounce |",
        "| `P` | Superficie arcana (`PortalSurface`) | Única superficie válida para abrir portales azul/naranja |",
        "| `=` | Plataforma One-Way | Se atraviesa desde abajo; sella las entradas verticales `B` contra bucles |",
        "| `D` | Plataforma que se desmorona | Sólida al pisarla; tiembla `0.50 s`, colapsa y reaparece en `2.50 s` |",
        "| `^ v < >` | Pinchos de hierro (`Hazard`) | Hitbox letal de medio tile del lado de la base |",
        "| `A` | Armadura animada | Patrulla horizontalmente su cornisa; tocarla sin dash mata, atravesarla con dash la derrota y recarga el dash |",
        "| `G` | Gema coleccionable | Coleccionable opcional (10 en total, 100% verificadas) |",
        "| `C` | Checkpoint / Farol | Punto de respawn de la sala |",
        "| `@` | Inicio | Spawn inicial del nivel (Sala 01) |",
        "| `M` | Meta | Cúspide del Nivel 2 (Sala 20) |",
        "",
        "## Tabla Resumen de Salas",
        "",
        "| Sala | Nombre | Zona | Dimensiones | Dirección | Mecánica principal | Tiempo est. | Gema |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    gem_idx = 0
    for r in ROOMS:
        has_g = r.count("G") > 0
        if has_g:
            gem_idx += 1
            g_lbl = "Sí (#%d)" % gem_idx
        else:
            g_lbl = "No"
        dir_short = "%s→%s" % (r.entry[0], r.exit[0])
        lines.append("| `%s` | %s | %s · %s | `%d×%d` | `%s` | %s | ~%d s | %s |" % (
            r.id, r.name, r.zone, ZONES[r.zone], r.w, r.h, dir_short, r.kind, r.time_est, g_lbl
        ))
    lines.append("")

    zone_desc = {
        "A": "Calentamiento con portales activos desde el minuto cero, introducción a las plataformas que se desmoronan (`D`) y primera transición vertical `L→T→B→T`.",
        "B": "Introducción a la Armadura Animada (`A`) y al Wall-Bounce vertical; galerías horizontales que alternan ritmo antes de trepar el torreón este.",
        "C": "Giro arquitectónico hacia la izquierda por puentes exteriores expuestos (Wavedash + cadenas de Armaduras) y doble fling vertical en el Torreón Oeste.",
        "D": "Regreso a la derecha por el Puente Arcano (fling horizontal de 24 u/s) y el Corredor del Relámpago, seguido de la Chimenea de Portales (32 tiles) y la Cámara de los Caballeros.",
        "E": "Ascenso final sobre las nubes combinando todas las mecánicas (Espiral de Piedra, Puente de las Nubes y el Último Ascenso de 34 tiles) hasta el altar abierto de La Cima (`M`).",
    }

    for z in ("A", "B", "C", "D", "E"):
        lines.append("## Zona %s · %s" % (z, ZONES[z]))
        lines.append("")
        lines.append(zone_desc[z])
        lines.append("")
        lines.append("Hoja visual con tileset real y ruta TAS verificada: `Nivel2_Zona_%s.png`." % z)
        lines.append("")
        for r in [x for x in ROOMS if x.zone == z]:
            s = sims[r.id]
            ox, otop = layout[r.id]
            lines.append("### %s · %s" % (r.id, r.name))
            lines.append("")
            lines.append("**%s** · %d × %d tiles · origen 2D `(%d, %d)` · entrada: %s · salida: %s · ~%d s *(TAS %.2f s, portales: %d)*" % (
                r.kind, r.w, r.h, ox, otop, fmt_dir(r.entry), fmt_dir(r.exit), r.time_est, s.t, s.teleports
            ))
            lines.append("")
            lines.append("**Exige:** %s" % r.skill)
            lines.append("")
            lines.append("```text")
            lines.append(format_ascii_block(r.ascii()))
            lines.append("```")
            lines.append("")
            for n in r.notes:
                lines.append("- %s" % n)
            lines.append("")

    with open(os.path.join(OUT_DIR, "Plano_Nivel2.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def write_readme_md(layout):
    xs0 = [layout[r.id][0] for r in ROOMS]
    xs1 = [layout[r.id][0] + r.w for r in ROOMS]
    ys0 = [layout[r.id][1] - r.h for r in ROOMS]
    ys1 = [layout[r.id][1] for r in ROOMS]
    tw, th = max(xs1) - min(xs0), max(ys1) - min(ys0)

    txt = """# Nivel 2: La Torre ("Ascenso") — Planos Verificados (20 salas)

Planos visuales, mapas ASCII/JSON y simulación física completa del **Nivel 2: La Torre** listos para revisión antes de construir la escena en Unity (Fase 2).

- **Dimensiones totales de la torre:** `{tw} × {th}` tiles (`20` salas, `5` zonas, **0 traslapes** de `RoomZone`).
- **10 Gemas coleccionables (`G`):** 2 por zona, todas verificadas (recoger gema + llegar vivo a la salida).
- **Portales activos desde la Sala 01** y regla anti-bucle (`=`) en toda entrada vertical `B`.

| Archivo | Qué es |
| --- | --- |
| `Nivel2_Plano_General.png` | Las 20 salas encadenadas en 2D (`{tw} × {th}` tiles, 1 tile = 6 px) |
| `Nivel2_Zona_A..E.png` | Hojas por zona con el tileset real de la Torre y la ruta TAS verificada encima |
| `salas/sala_01..20.png` | Cada sala individual con rejilla y coordenadas `(col, fila)` legibles |
| `Plano_Nivel2.md` | Documento maestro: tabla resumen, leyenda, mapas ASCII numerados y notas de diseño |
| `Nivel2_Salas_ASCII.txt` | Mapas ASCII con numeración de filas y columnas, listos para Tilemap |
| `Nivel2_Salas.json` | Datos completos de las 20 salas en JSON (formato compatible con Nivel 1 + `originX`/`originTop`) |
| `Nivel2_Salas_Unity.json` | Exportación directa al esquema del constructor de Unity (`export_unity.py`) |
| `verificacion/` | Simulador físico (`sim.py`), generador de planos (`plano.py`, `render_docs.py`) y pruebas (`verify.py`, `gemas.py`) |

## Leyenda

`#` piedra de torre (`Ground`, no se escala) · `W` muro escalable (`Wall`, wall-jump / wall-bounce) ·
`P` superficie arcana (`PortalSurface`) · `=` plataforma one-way (y sello anti-bucle en entradas `B`) ·
`D` plataforma que se desmorona (tiembla `0.50 s`, colapsa y reaparece en `2.50 s`) ·
`^ v < >` pinchos de hierro (hitbox de medio tile del lado de la base) ·
`A` armadura animada (patrulla horizontalmente; tocar sin dash mata, atravesar con dash derrota y recarga dash) ·
`G` gema · `C` checkpoint · `@` inicio · `M` meta · `.` aire.

Fila 0 = techo; en el Tilemap con origen abajo-izquierda: `y_unity = alto - 1 - fila`.

## Volver a verificar y regenerar

```bash
cd Docs/Nivel2/verificacion
python3 verify.py          # verifica las 20 salas y 0 traslapes 2D
python3 gemas.py           # verifica las 10 rutas de gemas opcionales
python3 render_docs.py     # regenera todos los PNG, ASCII, JSON y Markdown
python3 export_unity.py    # genera Nivel2_Salas_Unity.json listo para Fase 2
```
""".format(tw=tw, th=th)
    with open(os.path.join(OUT_DIR, "README.md"), "w", encoding="utf-8") as f:
        f.write(txt)


# =============================================================================
# Ejecución principal
# =============================================================================

def main():
    layout, errors = validate_layout(ROOMS)
    if errors:
        raise RuntimeError("Errores de geometría:\n" + "\n".join(errors))

    print("1/5 Ejecutando simulaciones TAS de las 20 salas...")
    sims = {}
    for r in ROOMS:
        s = r.make_sim()
        T.run(s, r.solution, 60)
        if s.dead or not s.exited:
            raise RuntimeError("La sala %s falló la verificación: %s" % (r.id, s.death_reason))
        sims[r.id] = s

    print("2/5 Cargando sprites reales del Nivel 2...")
    art = ArtAssets()

    print("3/5 Renderizando salas/sala_01..20.png...")
    for r in ROOMS:
        card = render_single_room_card(r, sims[r.id], art)
        card.save(os.path.join(SALAS_PNG_DIR, "sala_%s.png" % r.id))

    print("4/5 Renderizando Nivel2_Zona_A..E.png y Nivel2_Plano_General.png...")
    for z in ("A", "B", "C", "D", "E"):
        zrooms = [r for r in ROOMS if r.zone == z]
        sheet = render_zone_sheet(z, zrooms, sims, art)
        sheet.save(os.path.join(OUT_DIR, "Nivel2_Zona_%s.png" % z))

    gen = render_general_map(layout, sims, art)
    gen.save(os.path.join(OUT_DIR, "Nivel2_Plano_General.png"))

    print("5/5 Generando Nivel2_Salas_ASCII.txt, Nivel2_Salas.json, Plano_Nivel2.md y README.md...")
    write_ascii_txt(layout, sims)
    write_salas_json(layout, sims)
    write_plano_md(layout, sims)
    write_readme_md(layout)
    print("LISTO: Todos los planos y documentos generados en", OUT_DIR)


if __name__ == "__main__":
    main()
