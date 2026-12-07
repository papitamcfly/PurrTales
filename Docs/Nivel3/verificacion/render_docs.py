# -*- coding: utf-8 -*-
"""
Generador de planos visuales y documentación completa del Nivel 3: La Fortaleza (v2 · 20 salas · Máxima Dificultad).
Usa EXCLUSIVAMENTE los sprites reales del proyecto (PPU = 16):
  - N3_Tileset_Fortaleza.png + N3_Tileset_Fortaleza_reglas.json
  - N3_Plataformas_Decoracion.png
  - Superficie_Portal_Universal.png + Superficie_Portal_Universal_reglas.json
  - N3_Lava_Arcana.png, N3_Craneo_Flotante.png, N3_Orbe_Oscuro.png, N3_Conducto_Energia.png
  - N2_Pinchos_Hierro.png (pinchos en muros/techos)
  - N2_Plataforma_Desmorona.png (plataformas D que se desmoronan)
  - Villano.png, Hechicera.png
  - N3_Fondo_1_Salon_Lejano .. N3_Fondo_4_Particulas
  - N1_Gema, N1_Farol_Checkpoint, N1_Corazon_Meta, UI_Fuente_5x7, UI_Mapa_Gato

Genera en Docs/Nivel3/:
  - Nivel3_Plano_General.png
  - Nivel3_Zona_A.png .. Nivel3_Zona_D.png
  - salas/sala_01.png .. sala_20.png
  - Nivel3_Salas_ASCII.txt
  - Nivel3_Salas.json
  - Plano_Nivel3.md
  - README.md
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

ART_N3 = os.path.join(REPO_ROOT, "Assets", "_Juego", "Art", "Purr-tales", "Nivel3_Fortaleza")
ART_N2 = os.path.join(REPO_ROOT, "Assets", "_Juego", "Art", "Purr-tales", "Nivel2_Torre")
ART_N1_ANIM = os.path.join(REPO_ROOT, "Assets", "_Juego", "Art", "Purr-tales", "Nivel1_Grutas", "Animado")
ART_CHARS = os.path.join(REPO_ROOT, "Assets", "_Juego", "Art", "Purr-tales", "Compartido", "Personajes")
ART_PORTAL = os.path.join(REPO_ROOT, "Assets", "_Juego", "Art", "Nuevos_Gameplay", "Superficie_Portal_Universal")
ART_UI = os.path.join(REPO_ROOT, "Assets", "_Juego", "Art", "Purr-tales", "UI")

os.makedirs(SALAS_PNG_DIR, exist_ok=True)

ZONE_COLORS = {
    "A": (255, 134, 92),    # Zona A · Puente de Obsidiana (lava cálida)
    "B": (184, 128, 255),   # Zona B · Torreón de Conductos (violeta arcano)
    "C": (102, 224, 248),   # Zona C · Crisol de la Inercia (cian eléctrico)
    "D": (255, 224, 120),   # Zona D · Bastión del Villano y Rescate (oro real)
}

BG_DARK = (14, 9, 22, 255)
HEADER_BG = (24, 15, 36, 255)
ENTRY_COLOR = (90, 235, 145, 255)
EXIT_COLOR = (255, 118, 82, 255)
BLUE_PORTAL = (48, 178, 255, 255)
ORANGE_PORTAL = (255, 146, 36, 255)
WHITE_PATH = (248, 250, 255, 235)
WALL_TINT_EDGE = (118, 226, 250, 225)
CONDUIT_GLOW = (224, 92, 255, 135)
ORB_TRACK = (232, 92, 255, 170)


# =============================================================================
# Fuente bitmap 5x7 del juego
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
                alt = {
                    "Á": "A", "É": "E", "Í": "I", "Ó": "O", "Ú": "U", "Ü": "U",
                    "Ñ": "N", "→": "-", "·": ".", "—": "-", "ª": "A",
                }.get(ch, " ")
                g = self.map.get(alt, self.map[" "])
            if scale != 1:
                g = g.resize((6 * scale, 10 * scale), Image.NEAREST)
            tinted = Image.new("RGBA", g.size, color + (255,))
            tinted.putalpha(g.split()[3])
            img.paste(tinted, (cx, cy), tinted)
            cx += 6 * scale
        return cx

    def width(self, text, scale=1):
        return len(text) * 6 * scale


# =============================================================================
# Carga de sprites reales del Nivel 3
# =============================================================================

class ArtAssets:
    def __init__(self):
        self.font = PixelFont()

        # 1. Tileset principal de la Fortaleza + reglas 47-tile blob
        self.tileset_img = Image.open(os.path.join(ART_N3, "N3_Tileset_Fortaleza.png")).convert("RGBA")
        with open(os.path.join(ART_N3, "N3_Tileset_Fortaleza_reglas.json"), "r", encoding="utf-8") as f:
            rules = json.load(f)
        self.rock_tiles = {}
        for item in rules:
            if item["mask"] in self.rock_tiles:
                continue
            c, r = item["col"], item["row"]
            self.rock_tiles[item["mask"]] = self.tileset_img.crop((c * 16, r * 16, c * 16 + 16, r * 16 + 16))
        self.rock_rune = self.tileset_img.crop((7 * 16, 5 * 16, 8 * 16, 6 * 16))

        # Variante escalable (W): tinte cian frío legible frente a '#'
        self.wall_tiles = {m: self._tint_wall(t) for m, t in self.rock_tiles.items()}

        # 2. Plataformas One-Way (=) y decoración de fortaleza
        decor = Image.open(os.path.join(ART_N3, "N3_Plataformas_Decoracion.png")).convert("RGBA")
        self.plat_left = decor.crop((0, 0, 16, 16))
        self.plat_mid = decor.crop((16, 0, 32, 16))
        self.plat_right = decor.crop((32, 0, 48, 16))
        self.plat_single = decor.crop((48, 0, 64, 16))

        # 3. Lava arcana (~): 16x32 frame 0 (top 16px superficie ondulada, bottom 16px magma profundo)
        lava_sheet = Image.open(os.path.join(ART_N3, "N3_Lava_Arcana.png")).convert("RGBA")
        self.lava_top = lava_sheet.crop((0, 0, 16, 16))
        self.lava_deep = lava_sheet.crop((0, 16, 16, 32))

        # 4. Cráneo flotante (K): frame 0 (16x16)
        self.skull = Image.open(os.path.join(ART_N3, "N3_Craneo_Flotante.png")).convert("RGBA").crop((0, 0, 16, 16))

        # 5. Orbe oscuro (O): frame 0 (16x16)
        self.orb = Image.open(os.path.join(ART_N3, "N3_Orbe_Oscuro.png")).convert("RGBA").crop((0, 0, 16, 16))

        # 6. Conducto de energía (E): 384x16 (8 frames de 48x16); frame 0 tiene segmentos H [0..16], V [16..32], chispa [32..48]
        cond_sheet = Image.open(os.path.join(ART_N3, "N3_Conducto_Energia.png")).convert("RGBA")
        self.cond_full = cond_sheet.crop((0, 0, 48, 16))
        self.cond_h = cond_sheet.crop((0, 0, 16, 16))
        self.cond_v = cond_sheet.crop((16, 0, 32, 16))
        self.cond_spark = cond_sheet.crop((32, 0, 48, 16))

        # 7. Pinchos de hierro (^ v > <) y Plataforma que se desmorona (D) reutilizados de Nivel 2
        spikes = Image.open(os.path.join(ART_N2, "N2_Pinchos_Hierro.png")).convert("RGBA")
        self.spikes = {
            "^": spikes.crop((0, 0, 16, 16)),
            "v": spikes.crop((16, 0, 32, 16)),
            ">": spikes.crop((32, 0, 48, 16)),
            "<": spikes.crop((48, 0, 64, 16)),
        }
        crumble_raw = Image.open(os.path.join(ART_N2, "N2_Plataforma_Desmorona.png")).convert("RGBA").crop((0, 0, 16, 16))
        self.crumble = self._accent_crumble(crumble_raw)

        # 8. Superficie Portal Universal (P)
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

        # 9. Jefe Final (Villano 32x32) y Hechicera (32x32)
        villano_sheet = Image.open(os.path.join(ART_CHARS, "Villano.png")).convert("RGBA")
        self.villano_idle = villano_sheet.crop((0, 0, 32, 32))
        self.villano_cast = villano_sheet.crop((10 * 32, 0, 11 * 32, 32))
        self.villano_ghost = self._make_ghost(self.villano_cast, alpha_scale=0.58)

        hech_sheet = Image.open(os.path.join(ART_CHARS, "Hechicera.png")).convert("RGBA")
        self.hech_cautiva = hech_sheet.crop((0, 0, 32, 32))
        self.hech_libre = hech_sheet.crop((7 * 32, 0, 8 * 32, 32))

        # 10. Entidades compartidas (Gema, Checkpoint, Meta, Gato)
        self.gem = Image.open(os.path.join(ART_N1_ANIM, "N1_Gema.png")).convert("RGBA").crop((0, 0, 16, 16))
        self.lantern = Image.open(os.path.join(ART_N1_ANIM, "N1_Farol_Checkpoint.png")).convert("RGBA").crop((0, 0, 16, 32))
        self.goal = Image.open(os.path.join(ART_N1_ANIM, "N1_Corazon_Meta.png")).convert("RGBA").crop((0, 0, 32, 32))
        cat_path = os.path.join(ART_UI, "Mapa", "UI_Mapa_Gato.png")
        self.cat = Image.open(cat_path).convert("RGBA").crop((0, 0, 16, 16)) if os.path.exists(cat_path) else None

        # 11. Fondo parallax compuesto de la Fortaleza (capas 1..4)
        bg = Image.open(os.path.join(ART_N3, "Fondos", "N3_Fondo_1_Salon_Lejano.png")).convert("RGBA")
        for fn in (
            "N3_Fondo_2_Columnas.png",
            "N3_Fondo_3_Cadenas_Estandartes.png",
            "N3_Fondo_4_Particulas.png",
        ):
            layer = Image.open(os.path.join(ART_N3, "Fondos", fn)).convert("RGBA")
            if layer.size != bg.size:
                layer = layer.resize(bg.size, Image.NEAREST)
            bg = Image.alpha_composite(bg, layer)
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
                nr = min(255, int(r * 0.65 + 16))
                ng = min(255, int(g * 1.25 + 42))
                nb = min(255, int(b * 1.38 + 56))
                px[x, y] = (nr, ng, nb, a)
        return out

    @staticmethod
    def _accent_crumble(tile):
        out = tile.copy()
        d = ImageDraw.Draw(out, "RGBA")
        d.rectangle([0, 0, 15, 15], outline=(255, 194, 86, 210), width=1)
        return out

    @staticmethod
    def _make_ghost(sprite, alpha_scale=0.55):
        out = sprite.copy()
        r, g, b, a = out.split()
        a = a.point(lambda v: int(v * alpha_scale))
        out.putalpha(a)
        return out


# =============================================================================
# Autotile helpers
# =============================================================================

def rock_mask(room, c, r, group_chars):
    def has(dc, dr):
        nc, nr = c + dc, r + dr
        if nc < 0 or nc >= room.w or nr < 0 or nr >= room.h:
            return True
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

    # Fondo parallax
    bg = art.bg_base
    scale = max(tw / bg.width, th / bg.height)
    bw, bh = int(round(bg.width * scale)), int(round(bg.height * scale))
    bg_s = bg.resize((bw, bh), Image.NEAREST)
    ox = (bw - tw) // 2
    oy = max(0, bh - th)
    img.paste(bg_s.crop((ox, oy, ox + tw, oy + th)), (0, 0))

    draw = ImageDraw.Draw(img, "RGBA")

    if draw_grid:
        for c in range(1, room.w):
            draw.line([(c * 16, 0), (c * 16, th - 1)], fill=(255, 255, 255, 36))
        for r in range(1, room.h):
            draw.line([(0, r * 16), (tw - 1, r * 16)], fill=(255, 255, 255, 36))

    # 1. Terreno (#), Escalable (W), PortalSurface (P), OneWay (=), Lava (~), Pinchos (^v><)
    solid_group = set("#W")
    for r in range(room.h):
        for c in range(room.w):
            ch = room.g[r][c]
            px, py = c * 16, r * 16
            if ch == "#":
                m = rock_mask(room, c, r, solid_group)
                if m == 255 and ((c * 7 + r * 13) % 13 == 0):
                    tile = art.rock_rune
                else:
                    tile = art.rock_tiles.get(m, art.rock_tiles[255])
                img.paste(tile, (px, py), tile)
            elif ch == "W":
                m = rock_mask(room, c, r, solid_group)
                tile = art.wall_tiles.get(m, art.wall_tiles[255])
                img.paste(tile, (px, py), tile)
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
            elif ch == "~":
                above_lava = (r > 0 and room.g[r - 1][c] == "~")
                tile = art.lava_deep if above_lava else art.lava_top
                img.paste(tile, (px, py), tile)
            elif ch in "^v><":
                tile = art.spikes[ch]
                img.paste(tile, (px, py), tile)

    # 2. Conductos de Energía (E): render con sprite N3_Conducto_Energia + halo brillante
    for (cells, on_t, off_t, ph) in room.conduit_specs:
        xs = [c for (c, _) in cells]
        ys = [r for (_, r) in cells]
        x0, x1 = min(xs) * 16, (max(xs) + 1) * 16 - 1
        y0, y1 = min(ys) * 16, (max(ys) + 1) * 16 - 1
        draw.rectangle([x0 - 1, y0 + 2, x1 + 1, y1 - 2], fill=CONDUIT_GLOW)
        if len(cells) == 3 and len(set(ys)) == 1:
            img.paste(art.cond_full, (min(xs) * 16, min(ys) * 16), art.cond_full)
        else:
            is_vert = (len(set(xs)) == 1 and len(set(ys)) > 1)
            seg = art.cond_v if is_vert else art.cond_h
            for (c, r) in cells:
                img.paste(seg, (c * 16, r * 16), seg)

    # 3. Trayectorias de patrulla de Orbes Oscuros (O) antes de dibujar sprites
    for (c0, r0, c1, r1, speed, ph) in room.orb_specs:
        p0 = (c0 * 16 + 8, r0 * 16 + 8)
        p1 = (c1 * 16 + 8, r1 * 16 + 8)
        draw.line([p0, p1], fill=ORB_TRACK, width=2)
        draw.ellipse([p1[0] - 3, p1[1] - 3, p1[0] + 3, p1[1] + 3], outline=ORB_TRACK, width=1)

    # 4. Puntos de fase del Jefe Final (Sala 39): fantasmas en Fases 2 y 3
    if room.boss_phases:
        for idx, (bc, br) in enumerate(room.boss_phases):
            px, py = bc * 16 - 8, br * 16 - 8
            if idx == 0:
                draw.ellipse([px - 3, py - 3, px + 35, py + 35], outline=(255, 86, 128, 220), width=2)
            else:
                draw.ellipse([px - 2, py - 2, px + 34, py + 34], outline=(220, 120, 255, 190), width=1)
                img.paste(art.villano_ghost, (px, py), art.villano_ghost)
                art.font.draw(img, px + 10, py - 10, "F%d" % (idx + 1), color=(235, 180, 255), scale=1)

    # 5. Entidades (@, C, G, K, O, V, H, M)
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
                img.paste(art.lantern, (px, py - 16), art.lantern)
            elif ch == "G":
                draw.ellipse([px - 2, py - 2, px + 18, py + 18], fill=(95, 235, 255, 65))
                img.paste(art.gem, (px, py), art.gem)
            elif ch == "K":
                draw.ellipse([px - 1, py - 1, px + 17, py + 17], fill=(255, 92, 168, 45))
                img.paste(art.skull, (px, py), art.skull)
            elif ch == "O":
                draw.ellipse([px - 2, py - 2, px + 18, py + 18], fill=(190, 50, 255, 60))
                img.paste(art.orb, (px, py), art.orb)
            elif ch == "V":
                img.paste(art.villano_idle, (px - 8, py - 8), art.villano_idle)
                art.font.draw(img, px + 2, py - 18, "F1", color=(255, 130, 150), scale=1)
            elif ch == "H":
                spr = art.hech_cautiva if room.id == "19" else art.hech_libre
                draw.ellipse([px - 10, py - 10, px + 26, py + 26], fill=(120, 220, 255, 55))
                img.paste(spr, (px - 8, py - 16), spr)
            elif ch == "M":
                draw.ellipse([px - 10, py - 18, px + 26, py + 18], fill=(255, 225, 110, 80))
                img.paste(art.goal, (px - 8, py - 16), art.goal)

    # 6. Marcas de entrada (verde) y salida (coral) en las 4 direcciones
    if room.entry:
        es, ev = room.entry
        if es == "L":
            y1 = ev * 16
            draw.rectangle([0, max(0, y1 - 48), 2, y1], fill=ENTRY_COLOR)
        elif es == "R":
            y1 = ev * 16
            draw.rectangle([tw - 3, max(0, y1 - 48), tw - 1, y1], fill=ENTRY_COLOR)
        elif es == "B":
            draw.rectangle([max(0, (ev - 1) * 16), th - 3, min(tw - 1, (ev + 3) * 16 - 1), th - 1], fill=ENTRY_COLOR)
        elif es == "T":
            draw.rectangle([max(0, (ev - 1) * 16), 0, min(tw - 1, (ev + 3) * 16 - 1), 2], fill=ENTRY_COLOR)
    if room.exit:
        xs, xv = room.exit
        if xs == "R":
            y1 = xv * 16
            draw.rectangle([tw - 3, max(0, y1 - 48), tw - 1, y1], fill=EXIT_COLOR)
        elif xs == "L":
            y1 = xv * 16
            draw.rectangle([0, max(0, y1 - 48), 2, y1], fill=EXIT_COLOR)
        elif xs == "T":
            draw.rectangle([max(0, (xv - 1) * 16), 0, min(tw - 1, (xv + 3) * 16 - 1), 2], fill=EXIT_COLOR)
        elif xs == "B":
            draw.rectangle([max(0, (xv - 1) * 16), th - 3, min(tw - 1, (xv + 3) * 16 - 1), th - 1], fill=EXIT_COLOR)

    # 7. Portales abiertos durante la solución TAS (azul/naranja)
    portals_seen = []
    for ev in sim_res.trace:
        if isinstance(ev, tuple) and ev[0] == "portal":
            _, color, (ppx, ppy, nx, ny) = ev
            portals_seen.append((color, ppx, ppy, nx, ny))
    for color, ppx, ppy, nx, ny in portals_seen:
        col = BLUE_PORTAL if color == "blue" else ORANGE_PORTAL
        tx, ty = ny, -nx
        half = S.PORTAL_W * 0.5
        ax = (ppx - tx * half) * 16 + nx * 1.5
        ay = (room.h - (ppy - ty * half)) * 16 - ny * 1.5
        bx = (ppx + tx * half) * 16 + nx * 1.5
        by = (room.h - (ppy + ty * half)) * 16 - ny * 1.5
        draw.line([(ax, ay), (bx, by)], fill=(10, 10, 20, 230), width=5)
        draw.line([(ax, ay), (bx, by)], fill=col, width=3)

    # 8. Trayectoria TAS verificada (blanca discontinua; corta en teletransportes)
    pts = [p for p in sim_res.trace if isinstance(p, tuple) and isinstance(p[0], float)]
    seg, segs = [], []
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
# Render individual salas/sala_01..40.png (32 px/tile con coordenadas legibles)
# =============================================================================

def render_single_room_card(room, sim_res, art):
    scale = 2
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

    draw.rectangle([0, 0, total_w - 1, header_h - 1], fill=HEADER_BG)
    draw.rectangle([0, 0, 5, header_h - 1], fill=zcol + (255,))
    art.font.draw(card, 14, 6, "%s  %s" % (room.id, room.name), color=zcol, scale=2)
    meta = "%dX%d  %s-%s" % (room.w, room.h, room.entry[0], room.exit[0])
    mw = art.font.width(meta, scale=1)
    art.font.draw(card, total_w - mw - 10, 10, meta, color=(195, 198, 222), scale=1)

    for c in range(room.w):
        cx = left_margin + c * 16 * scale
        col_c = (232, 234, 248) if c % 5 == 0 else (130, 136, 165)
        art.font.draw(card, cx + 9, header_h + 4, "%02d" % c, color=col_c, scale=1)
    for r in range(room.h):
        ry = header_h + top_axis + r * 16 * scale
        col_r = (232, 234, 248) if r % 5 == 0 else (130, 136, 165)
        art.font.draw(card, 6, ry + 11, "%02d" % r, color=col_r, scale=1)

    card.paste(body, (left_margin, header_h + top_axis), body)
    draw.rectangle(
        [left_margin - 1, header_h + top_axis - 1, left_margin + body.width, header_h + top_axis + body.height],
        outline=zcol + (150,), width=1
    )
    return card


# =============================================================================
# Render por Zona (Nivel3_Zona_A..D.png) — 2 columnas limpias
# =============================================================================

def render_zone_sheet(zone_letter, zone_rooms, sims, art):
    zcol = ZONE_COLORS[zone_letter]
    scale = 2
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
        extra = " (GEMA)" if r.count("G") else (" (BOSS 3 FASES)" if r.boss_phases else "")
        info = "%dX%d  %s%s" % (r.w, r.h, dir_str, extra)
        iw = art.font.width(info, scale=1)
        art.font.draw(cimg, body.width - iw - 8, 8, info, color=(195, 198, 222), scale=1)
        cimg.paste(body, (0, hdr_h), body)
        d.rectangle([0, 0, body.width - 1, hdr_h + body.height - 1], outline=zcol + (130,), width=1)
        cards.append(cimg)

    pad_x = 24
    pad_y = 22
    gap_x = 24
    gap_y = 24
    banner_h = 56
    legend_h = 26

    cols = 2
    rows_grid = [cards[i:i + cols] for i in range(0, len(cards), cols)]
    col_widths = [0] * cols
    for row_cards in rows_grid:
        for ci, cimg in enumerate(row_cards):
            col_widths[ci] = max(col_widths[ci], cimg.width)
    row_heights = [max(c.height for c in row_cards) for row_cards in rows_grid]

    content_w = sum(col_widths) + gap_x * (cols - 1)
    total_w = max(content_w + pad_x * 2, 1080)
    total_h = banner_h + legend_h + pad_y + sum(row_heights) + gap_y * (len(rows_grid) - 1) + pad_y

    sheet = Image.new("RGBA", (total_w, total_h), BG_DARK)
    draw = ImageDraw.Draw(sheet, "RGBA")
    art.font.draw(sheet, pad_x, 14, "ZONA %s   %s (%d SALAS)" % (
        zone_letter, ZONES[zone_letter], len(zone_rooms)
    ), color=zcol, scale=3)

    ly = banner_h + 2
    items = [
        ("RUTA TAS", (245, 248, 255)),
        ("PORTAL AZUL", (48, 178, 255)),
        ("NARANJA", (255, 146, 36)),
        ("~ LAVA", (255, 92, 68)),
        ("K CRANEO", (255, 110, 178)),
        ("O ORBE", (210, 96, 255)),
        ("E CONDUCTO", (180, 92, 255)),
        ("D DESMORONA", (255, 194, 86)),
        ("W ESCALABLE", (118, 226, 250)),
        ("G GEMA", (95, 235, 255)),
    ]
    lx = pad_x
    for lbl, col in items:
        draw.rectangle([lx, ly + 2, lx + 8, ly + 10], fill=col + (255,))
        lx = art.font.draw(sheet, lx + 12, ly + 1, lbl, color=(210, 214, 234), scale=1) + 12

    y = banner_h + legend_h + pad_y // 2
    for row_cards, rh in zip(rows_grid, row_heights):
        x = pad_x
        for ci, cimg in enumerate(row_cards):
            sheet.paste(cimg, (x, y), cimg)
            x += col_widths[ci] + gap_x
        y += rh + gap_y

    return sheet


# =============================================================================
# Render Plano General 2D de toda la Fortaleza (Nivel3_Plano_General.png)
# =============================================================================

def render_general_map(layout, sims, art):
    px_per_tile = 6  # 291x230 -> 1746x1380 px + márgenes (ultra nítido!)
    xs0 = [layout[r.id][0] for r in ROOMS]
    xs1 = [layout[r.id][0] + r.w for r in ROOMS]
    ys0 = [layout[r.id][1] - r.h for r in ROOMS]
    ys1 = [layout[r.id][1] for r in ROOMS]
    min_x, max_x = min(xs0), max(xs1)
    min_y, max_y = min(ys0), max(ys1)

    pad = 40
    top_bar = 72
    canvas_w = (max_x - min_x) * px_per_tile + pad * 2
    canvas_h = (max_y - min_y) * px_per_tile + pad * 2 + top_bar

    canvas = Image.new("RGBA", (canvas_w, canvas_h), BG_DARK)
    draw = ImageDraw.Draw(canvas, "RGBA")

    art.font.draw(
        canvas, pad, 12,
        "NIVEL 3: LA FORTALEZA (V2 - MAXIMA DIFICULTAD)  -  20 SALAS  -  %dX%d TILES  -  0 TRASLAPES" % (
            max_x - min_x, max_y - min_y
        ),
        color=(255, 232, 168), scale=2
    )
    lx = pad
    for z in ("A", "B", "C", "D"):
        col = ZONE_COLORS[z]
        draw.rectangle([lx, 44, lx + 10, 54], fill=col + (255,))
        lx = art.font.draw(canvas, lx + 14, 43, "%s %s" % (z, ZONES[z]), color=col, scale=1) + 22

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
        badge_w = 46 if r.id == "19" else 22
        draw.rectangle([sx + 2, sy + 2, sx + badge_w, sy + 15], fill=(12, 8, 22, 225))
        lbl = "19 BOSS" if r.id == "19" else r.id
        art.font.draw(canvas, sx + 4, sy + 3, lbl, color=zcol, scale=1)

    return canvas


# =============================================================================
# Generación de textos: ASCII, JSON, Plano_Nivel3.md, README.md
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
        "LEYENDA NIVEL 3: LA FORTALEZA v2 · 20 SALAS (1 carácter = 1 tile de 16 px = 1 unidad)",
        "  #  obsidiana / muro de fortaleza (Ground)      — NO se escala",
        "  W  muro escalable (Wall)                       — wall-slide / wall-jump / wall-bounce",
        "  P  superficie arcana universal (PortalSurface) — único lugar donde abre la pistola de portales",
        "  =  plataforma one-way (se atraviesa desde abajo; sello anti-bucle en entradas B)",
        "  D  plataforma que se desmorona (N2_Plataforma_Desmorona) — tiembla 0.50 s, colapsa, reaparece 2.50 s",
        "  ~  lava arcana (N3_Lava_Arcana)                — letal al contacto",
        "  ^ v < >  pinchos de hierro (Hazard)            — hitbox de medio tile del lado de la base",
        "  K  cráneo flotante (N3_Craneo_Flotante)        — tocar sin dash mata; dash lo destruye y recarga dash",
        "  O  orbe oscuro (N3_Orbe_Oscuro)                — proyectil móvil letal incluso durante dash",
        "  E  conducto de energía (N3_Conducto_Energia)   — haz letal pulsante (ciclo ON/OFF especificado por sala)",
        "  V  villano / Jefe Final (Sala 19, 3 fases)     — 3 golpes con portal + dash + combo K = derrota",
        "  H  hechicera (cautiva en Sala 19, libre en 20)",
        "  G  gema coleccionable (10 en total en Salas 01–18, todas verificadas con salida viva)",
        "  C  checkpoint / farol de respawn               @  inicio (Sala 01)   M  meta final (Sala 20)   .  aire",
        "Filas de arriba hacia abajo (fila 0 = techo). En Unity: y_unity = alto - 1 - fila.",
        "Entrada/salida: ('L'|'R', fila_suelo) · ('B'|'T', col_ancla) · ('M', 0).",
        "",
    ]
    for r in ROOMS:
        ox, otop = layout[r.id]
        lines.append("=" * 80)
        lines.append("SALA %s · %s  [Zona %s · %s]  %s" % (r.id, r.name, r.zone, ZONES[r.zone], r.kind))
        lines.append("Tamaño: %d x %d tiles   Origen 2D: (%d, %d)   Entrada: %r   Salida: %r   Tiempo 1ª vez: ~%ds" % (
            r.w, r.h, ox, otop, r.entry, r.exit, r.time_est
        ))
        lines.append("Habilidad: %s" % r.skill)
        if r.conduit_specs:
            c_txt = ", ".join(
                "E%d(on=%.2fs/off=%.2fs/ph=%.2fs)" % (i + 1, on_t, off_t, ph)
                for i, (_, on_t, off_t, ph) in enumerate(r.conduit_specs)
            )
            lines.append("Conductos: " + c_txt)
        if r.orb_specs:
            o_txt = ", ".join(
                "O%d((%d,%d)<->(%d,%d) v=%.1f)" % (i + 1, c0, r0, c1, r1, sp)
                for i, (c0, r0, c1, r1, sp, _) in enumerate(r.orb_specs)
            )
            lines.append("Orbes: " + o_txt)
        lines.append("")
        lines.append(format_ascii_block(r.ascii()))
        lines.append("")
        for n in r.notes:
            lines.append("  · %s" % n)
        lines.append("")
    with open(os.path.join(OUT_DIR, "Nivel3_Salas_ASCII.txt"), "w", encoding="utf-8") as f:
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
            "checkpoints": r.count("C"),
            "gema": r.count("G") > 0,
            "orbes": [
                {"c0": c0, "r0": r0, "c1": c1, "r1": r1, "speed": sp, "phase": ph}
                for (c0, r0, c1, r1, sp, ph) in r.orb_specs
            ],
            "conductos": [
                {"celdas": [list(cell) for cell in cells], "on_s": on_t, "off_s": off_t, "fase_s": ph}
                for (cells, on_t, off_t, ph) in r.conduit_specs
            ],
            "boss_fases": [list(p) for p in r.boss_phases] if r.boss_phases else [],
            "filas": r.ascii(),
            "verificada": {
                "t": round(s.t, 2),
                "teleports": s.teleports,
                "craneos_destruidos": sum(1 for k in s.skulls if not k[2]),
                "boss_golpes": s.boss.hits if s.boss else 0,
            },
        })
    with open(os.path.join(OUT_DIR, "Nivel3_Salas.json"), "w", encoding="utf-8") as f:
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
        return "meta final (`M`)"
    return repr(tup)


def write_plano_md(layout, sims):
    xs0 = [layout[r.id][0] for r in ROOMS]
    xs1 = [layout[r.id][0] + r.w for r in ROOMS]
    ys0 = [layout[r.id][1] - r.h for r in ROOMS]
    ys1 = [layout[r.id][1] for r in ROOMS]
    tw, th = max(xs1) - min(xs0), max(ys1) - min(ys0)
    total_time = sum(r.time_est for r in ROOMS)
    avg_tas = sum(sims[r.id].t for r in ROOMS[:18]) / 18.0

    lines = [
        "# Nivel 3: La Fortaleza (\"v2 · Mixto · Máxima Dificultad + Jefe Final\") — Plano Completo (20 salas)",
        "",
        "Diseño recalibrado por encima del Nivel 1 (post-Buff) y del Nivel 2 (La Torre), verificado físicamente en `Docs/Nivel3/verificacion/` (réplica exacta de `PlayerMovement.cs`, `PlayerDash.cs` con Wavedash/Hyperdash/Wall-Bounce, `PortalManager.cs`, plataformas quebradizas `D`, Lava Arcana `~`, Cráneo Flotante `K`, Orbe Oscuro `O`, Conducto de Energía `E` y Duelo contra el Villano `V` de 3 fases).",
        "",
        "- **Dimensiones totales de la fortaleza encadenada:** `%d × %d` tiles (`X: [%d, %d]`, `Y: [%d, %d]`), **20 salas**, **4 zonas**, **0 traslapes** de `RoomZone`." % (
            tw, th, min(xs0), max(xs1), min(ys0), max(ys1)
        ),
        "- **Densidad y exigencia máxima (Salas 01–18):** TAS promedio **`%.2f s`** (`5.92 s – 16.10 s`), **18/18 salas de plataformeo** con cadenas aéreas obligatorias de **4 a 7 Cráneos Flotantes (`K`)** y portales encadenados (incluyendo Caída Infinita en `12` y `18`)." % avg_tas,
        "- **Encadenamiento real en 4 direcciones:** combina corredores horizontales largos (`L→R` / `R→L`), ascensos técnicos (`T→B` con sello `=` anti-bucle en toda entrada `B`), salas mixtas en L (`L→T`, `B→L`, `R→T`, `B→R`) y descenso acelerador (`R→B→T→L` en Salas `12 → 13`).",
        "- **Portales activos desde la Sala 01** (`portalGunUnlockedAtStart = true`). Las salas altas (`28–38` tiles) aprovechan la **Vista Táctica (`Tab`)**.",
        "- **10 Gemas coleccionables (`G`):** repartidas en desvíos expertos en Salas `01, 03, 05, 07, 09, 10, 11, 13, 15, 17`, todas verificadas `10/10` (recogida + salida viva) en `verificacion/gemas.py`.",
        "- **Tiempo estimado 1.ª partida:** ~%d min %02d s (%d s en 20 salas, incluyendo la Boss Fight)." % (total_time // 60, total_time % 60, total_time),
        "",
        "## Leyenda y Sprites Reales del Proyecto (PPU = 16)",
        "",
        "| Símbolo | Elemento | Sprite real | Comportamiento físico |",
        "| --- | --- | --- | --- |",
        "| `#` | Obsidiana / Fortaleza (`Ground`) | `N3_Tileset_Fortaleza.png` | Sólida; NO se escala (variante interior con runa brillante) |",
        "| `W` | Muro escalable (`Wall`) | `N3_Tileset_Fortaleza.png` (tinte cian) | Permite Wall-Slide, Wall-Jump y Wall-Bounce |",
        "| `P` | Superficie arcana (`PortalSurface`) | `Superficie_Portal_Universal.png` | Única superficie válida para abrir portales azul/naranja |",
        "| `=` | Plataforma One-Way | `N3_Plataformas_Decoracion.png` | Se atraviesa desde abajo; sella las entradas `B` contra bucles |",
        "| `D` | Plataforma que se desmorona | `N2_Plataforma_Desmorona.png` | Sólida al pisarla; tiembla `0.50 s`, colapsa y reaparece en `2.50 s` |",
        "| `~` | Lava arcana (`Hazard`) | `N3_Lava_Arcana.png` (16×32, 8 fr.) | Letal al contacto; cubre fosos y bordes de la arena |",
        "| `^ v < >` | Pinchos de hierro (`Hazard`) | `N2_Pinchos_Hierro.png` (64×16) | Hitbox letal de medio tile en muros/techos/dinteles |",
        "| `K` | Cráneo flotante | `N3_Craneo_Flotante.png` (11 fr.) | Tocarlo sin dash mata; atravesarlo con dash lo destruye y recarga dash |",
        "| `O` | Orbe oscuro | `N3_Orbe_Oscuro.png` (8 fr.) | Proyectil móvil en patrulla lineal; siempre letal (incluso con dash) |",
        "| `E` | Conducto de energía | `N3_Conducto_Energia.png` (48×16, 8 fr.) | Haz de energía de 3 tiles; letal en fase ON, seguro en fase OFF |",
        "| `V` | Villano (Jefe Final) | `Villano.png` (32×32, 21 fr.) | Jefe de 3 fases en Sala 19; 3 golpes con portal + dash + combo `K` |",
        "| `H` | Hechicera | `Hechicera.png` (32×32, 10 fr.) | Cautiva al fondo/arriba en Sala 19; liberada en Sala 20 |",
        "| `G` | Gema coleccionable | `N1_Gema.png` | 10 coleccionables opcionales expertos (`10/10` verificadas) |",
        "| `C` | Checkpoint / Farol | `N1_Farol_Checkpoint.png` | Punto de respawn (checkpoint intermedio solo en salas >10 s TAS) |",
        "| `@` / `M` | Inicio / Meta Final | `UI_Mapa_Gato.png` / `N1_Corazon_Meta.png` | Inicio del nivel (Sala 01) y cierre final (Sala 20) |",
        "",
        "## Tabla Resumen de las 20 Salas",
        "",
        "| Sala | Nombre | Zona | Dim. | Dir. | TAS | Portales | Cráneos (`K`) | `O` / `E` | Gema | `C` |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    gem_idx = 0
    for r in ROOMS:
        s = sims[r.id]
        has_g = r.count("G") > 0
        if has_g:
            gem_idx += 1
            g_lbl = "Sí (#%d)" % gem_idx
        else:
            g_lbl = "—"
        cp = r.count("C")
        cp_lbl = str(cp) if cp else "—"
        dir_short = "%s→%s" % (r.entry[0], r.exit[0])
        skulls_k = sum(1 for k in s.skulls if not k[2])
        k_lbl = "%d/%d" % (skulls_k, len(s.skulls)) if s.skulls else "—"
        lines.append("| `%s` | %s | %s · %s | `%d×%d` | `%s` | `%.2f s` | `%d` | `%s` | `%d / %d` | %s | %s |" % (
            r.id, r.name, r.zone, ZONES[r.zone], r.w, r.h, dir_short, s.t, s.teleports, k_lbl,
            len(s.orbs), len(s.conduits), g_lbl, cp_lbl
        ))
    lines.append("")

    # Sección dedicada de diseño de la Boss Fight (Sala 19)
    lines.extend([
        "## Diseño de la Boss Fight — Sala 19: Salón del Trono (`40 × 22` tiles)",
        "",
        "La **Sala 19** es el clímax definitivo de *Purr-tales*. Combina portales, dash aéreo, combos de recarga con **Cráneos Flotantes (`K1`, `K2`)**, plataformas quebradizas (`D`), **2 Orbes Oscuros (`O1`, `O2`)** y **2 Conductos de Energía (`E1`, `E2`)** en una arena monumental con **5 superficies `PortalSurface` (`P`)** y la **Hechicera cautiva (`H`)** suspendida en la bóveda (`col 25, fila 4`).",
        "",
        "### Anatomía de la Arena (`40 × 22`)",
        "- **Piso principal de obsidiana:** columnas `6..33` (fila `19`, `y = 3`).",
        "- **Fosos de lava laterales:** columnas `3..5` y `34..36` (castigan el mal posicionamiento en los bordes).",
        "- **5 Superficies de Portales (`P`):**",
        "  1. `P1` Piso Oeste (`cols 9..12`, fila `19`) — lanzadera hacia muro este o techo.",
        "  2. `P2` Piso Este (`cols 27..30`, fila `19`) — lanzadera hacia bóveda techo o muro oeste.",
        "  3. `P3` Muro Oeste (`col 1`, filas `7..10`, normal `+X`) — cañón horizontal hacia `K2` y Fase 3.",
        "  4. `P4` Muro Este (`col 38`, filas `7..10`, normal `-X`) — cañón horizontal hacia Fase 1.",
        "  5. `P5` Bóveda Techo (`cols 18..21`, fila `2`, normal `-Y`) — picada directa sobre Fase 2 y `K1`.",
        "- **Plataformas tácticas:** nivel medio `=` (`9..14` y `25..30`, fila `14`), estrado central `=` (`17..22`, fila `15`, no bloquea líneas de tiro) y galerías altas quebradizas `D` (`10..13` y `26..29`, fila `7`).",
        "",
        "### Las 3 Fases del Villano (`Villano.png` — 21 frames de 32×32)",
        "",
        "| Fase | HP | Posición del Villano | Peligros y Cráneos (`K`, `O`, `E`) | Estrategia Portal + Dash + Cráneo (verificada) |",
        "| --- | --- | --- | --- | --- |",
        "| **Fase 1** | `3 → 2` | Flanco aéreo Este `(col 31, fila 10)` · `(31.5, 11.5)` | `O1` barre el centro (`14..24, fila 12`, `v=4.0 u/s`) + `E1` bajo central (`on 1.2s / off 1.6s`). | Abre **Azul** en `P1` Piso Oeste (`x=10.5`) y **Naranja** en `P4` Muro Este (`x=38, y=13`); cae al azul, sal disparado a la izquierda y ejecuta **Dash `←`** (**Golpe 1**). |",
        "| **Fase 2** | `2 → 1` | Bóveda Central Alta `(col 19, fila 6)` · `(19.5, 15.5)` | Se suma **Cráneo `K1`** `(19, 10)` debajo del jefe + `E2` en contrafase (`1.4s`) + `O2` bajo oeste (`12..16, fila 17`). | Espera a que `O1` pase a la izquierda (`x < 16`). Abre **Azul** en `P2` Piso Este (`x=28.5`) y **Naranja** en `P5` Techo (`x=19.5, y=19`); cae con **Dash `↓`** (**Golpe 2**), encadena **Dash `↓` sobre `K1`** (recarga extra) y escapa con **Dash `→`** a `=` este. |",
        "| **Fase 3** | `1 → 0` | Flanco aéreo Oeste `(col 11, fila 9)` · `(11.5, 12.5)` | **Cráneo escudo `K2`** `(7, 9)` bloquea el frente + `O1`/`O2` y `E1`/`E2` activos en simultáneo. | Abre **Azul** en `P2` Piso Este (`x=28.5`) y **Naranja** en `P3` Muro Oeste (`x=2, y=13`); sal catapultado a la derecha, atraviesa **`K2` con Dash `→`** (recarga instantánea) y encadena **Dash `→`** directo al Villano (**Golpe 3 = Derrota**). |",
        "",
        "### Derrota y Secuencia de Rescate (Sala 20)",
        "1. **Ventana de vulnerabilidad (`Dano`, fr. 12–15):** Al conectar cada golpe con dash, el Villano otorga `0.50 s` de invulnerabilidad, **recarga instantáneamente el dash del jugador** y se teletransporta (`Casteo_Portal`, fr. 8–11) a la siguiente fase.",
        "2. **Derrota (`Derrota`, fr. 16–20):** Tras el 3.er golpe se desbloquea el portón oriental (`R:19`) cruzando sobre `=` y el foso de lava derecho.",
        "3. **Sala 20 · Cámara del Rescate (`26 × 18`):** Cierre ceremonial sin peligros donde la **Hechicera liberada (`H`, `Hechicera.png` fr. 6–9)** recibe al gato junto al altar final (`M`).",
        "",
    ])

    zone_desc = {
        "A": "Inicio intenso sin tutoriales: corredores largos de `42–56` tiles sobre lava arcana (`~`) exigiendo **Wavedash**, cadenas obligatorias de **4–6 Cráneos Flotantes (`K`)**, plataformas quebradizas (`D`), Wall-Bounce y primeros flings por portales hasta el Bastión de Acceso (`L→T`). **Gemas #1 (01), #2 (03) y #3 (05).**",
        "B": "Ascenso técnico vertical y mixto en L/S (`28–36` tiles de alto, **Vista Táctica `Tab`**) combinando escaleras verticales de Cráneos (`K`), Wall-Bounce entre Conductos (`E`) y Orbes (`O`), cañones horizontales y doble fling reutilizando el mismo pozo (`09`). **Gemas #4 (07), #5 (09) y #6 (10).**",
        "C": "Pantallas maratón mixtas (`40–60` tiles de ancho o `30–36` de alto): **Caída Infinita entre portales** con recolocación en pleno vuelo (`12`), transición en caída libre `B→T` (`12→13`), doble fling con 6 Cráneos (`11`, `13`) y corredor final de 58 tiles (`14`). Checkpoints intermedios solo en salas >10 s (`11`, `13`). **Gemas #7 (11) y #8 (13).**",
        "D": "Clímax absoluto: las 4 pruebas más exigentes del juego (`15–18`, hasta `38` tiles de alto, `3` portales encadenados, cambios de eje `V↔H` y `6–7` Cráneos por sala), el **Duelo de 3 Fases contra el Villano (`19`, `40×22`)** con combos de `K`/`O`/`E` y la **Cámara del Rescate (`20`)**. **Gemas #9 (15) y #10 (17).**",
    }

    for z in ("A", "B", "C", "D"):
        lines.append("## Zona %s · %s" % (z, ZONES[z]))
        lines.append("")
        lines.append(zone_desc[z])
        lines.append("")
        lines.append("Hoja visual con tileset real y ruta TAS verificada: `Nivel3_Zona_%s.png`." % z)
        lines.append("")
        for r in [x for x in ROOMS if x.zone == z]:
            s = sims[r.id]
            ox, otop = layout[r.id]
            extra_stat = ", boss: %d/%d golpes" % (s.boss.hits, len(s.boss.phases)) if s.boss else ""
            skulls_k = sum(1 for k in s.skulls if not k[2])
            lines.append("### %s · %s" % (r.id, r.name))
            lines.append("")
            lines.append("**%s** · %d × %d tiles · origen 2D `(%d, %d)` · entrada: %s · salida: %s · ~%d s *(TAS %.2f s, portales: %d, K: %d/%d%s)*" % (
                r.kind, r.w, r.h, ox, otop, fmt_dir(r.entry), fmt_dir(r.exit), r.time_est, s.t, s.teleports,
                skulls_k, len(s.skulls), extra_stat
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

    with open(os.path.join(OUT_DIR, "Plano_Nivel3.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def write_readme_md(layout, sims):
    xs0 = [layout[r.id][0] for r in ROOMS]
    xs1 = [layout[r.id][0] + r.w for r in ROOMS]
    ys0 = [layout[r.id][1] - r.h for r in ROOMS]
    ys1 = [layout[r.id][1] for r in ROOMS]
    tw, th = max(xs1) - min(xs0), max(ys1) - min(ys0)
    avg_tas = sum(sims[r.id].t for r in ROOMS[:18]) / 18.0

    txt = """# Nivel 3: La Fortaleza ("v2 · Mixto · Máxima Dificultad + Jefe Final") — Planos Verificados (20 salas)

Planos visuales renderizados con los sprites reales del proyecto, mapas ASCII/JSON y simulación física completa del **Nivel 3: La Fortaleza (v2)** — recalibrado a **20 pantallas largas, mixtas y de máxima exigencia** por encima del Nivel 1 (post-Buff) y del Nivel 2 (La Torre).

- **Dimensiones totales de la fortaleza:** `{tw} × {th}` tiles (`20` salas, `4` zonas `A–D`, **0 traslapes** de `RoomZone`).
- **Dificultad clímax (Salas 01–18):** TAS promedio **`{avg:.2f} s`** (`5.92 s – 16.10 s`), **18/18 salas de plataformeo** con cadenas aéreas de **4–7 Cráneos Flotantes (`K`)**, portales encadenados (`1–3` por sala, incluyendo Caída Infinita en `12` y `18`), plataformas quebradizas (`D`), Orbes Oscuros (`O`) y Conductos de Energía (`E`).
- **Recorrido mixto en 4 direcciones:** combina corredores largos (`L→R` / `R→L`), ascensos verticales (`T→B` con sello `=` anti-bucle), salas en L (`L→T`, `B→L`, `R→T`, `B→R`) y descenso de alta velocidad (`B→T` en Salas `12 → 13`).
- **Portales activos desde la Sala 01** (`portalGunUnlockedAtStart = true`).
- **10 Gemas coleccionables (`G`):** desvíos de dificultad experta en Salas `01, 03, 05, 07, 09, 10, 11, 13, 15, 17`, todas verificadas **`10/10`** (recogida + salida viva).
- **Jefe Final (Sala 19, rediseñado):** arena de `40 × 22` con 6 superficies `P` (2 pisos, 2 muros, bóveda y pilar central). El Villano tiene escudo; sus hechizos (rastreadores, meteoros, saetas) **cruzan los portales** y salen devueltos contra él. Escudo roto = aturdido = golpe con dash. Fase 1 (2 golpes), Fase 2 furioso (2) y **Forma Verdadera** (3, escudo doble, ondas de choque). La Hechicera ya no está en el Salón del Trono: espera en la `Sala 20`, donde convierte al gato en **hechicero** y termina el juego.

## Archivos entregados

- `Nivel3_Plano_General.png` — Mapa completo 2D de las 20 salas encadenadas (silueta mixta horizontal + vertical sin traslapes).
- `Nivel3_Zona_A.png` .. `Nivel3_Zona_D.png` — Hojas por zona renderizadas con `N3_Tileset_Fortaleza.png`, sprites reales y ruta TAS verificada (blanco = trayectoria, azul/naranja = portales).
- `salas/sala_01.png` .. `salas/sala_20.png` — Imagen individual de cada sala a `32 px/tile` con rejilla y coordenadas fila/columna legibles.
- `Plano_Nivel3.md` — Documento maestro: tabla resumen de las 20 salas con métricas TAS, sección dedicada de la Boss Fight (Fases 1–3) y mapas ASCII numerados con notas.
- `Nivel3_Salas_ASCII.txt` — Planos ASCII puros de las 20 salas con leyenda y ciclos de `E`/`O`.
- `Nivel3_Salas.json` / `Nivel3_Salas_Unity.json` — Exportación estructurada con `originX`, `originTop`, orbes, conductos y fases del jefe lista para el constructor de Unity en Fase 2.

## Reproducir la verificación física

```bash
python3 Docs/Nivel3/verificacion/verify.py        # 20/20 salas + Boss Fight 3/3 + 0 traslapes
python3 Docs/Nivel3/verificacion/gemas.py         # 10/10 gemas (recogida + salida viva)
python3 Docs/Nivel3/verificacion/export_unity.py  # regenera Nivel3_Salas_Unity.json
python3 Docs/Nivel3/verificacion/render_docs.py   # regenera PNGs, ASCII, JSON y Markdown
```
""".format(tw=tw, th=th, avg=avg_tas)
    with open(os.path.join(OUT_DIR, "README.md"), "w", encoding="utf-8") as f:
        f.write(txt)


# =============================================================================
# Main
# =============================================================================

def main():
    layout, errors = validate_layout(ROOMS)
    if errors:
        raise RuntimeError("Errores de geometría:\n" + "\n".join(errors))

    print("Simulando %d salas..." % len(ROOMS))
    sims = {}
    for r in ROOMS:
        s = r.make_sim()
        T.run(s, r.solution, 60)
        boss_ok = (s.boss is None) or s.boss.defeated
        if not s.exited or s.dead or not boss_ok:
            raise RuntimeError("Sala %s falló la verificación: %s" % (r.id, s.death_reason))
        sims[r.id] = s

    art = ArtAssets()

    print("Renderizando salas individuales (sala_01..20.png)...")
    for r in ROOMS:
        card = render_single_room_card(r, sims[r.id], art)
        card.save(os.path.join(SALAS_PNG_DIR, "sala_%s.png" % r.id))

    print("Renderizando hojas por zona (Nivel3_Zona_A..D.png)...")
    for z in ("A", "B", "C", "D"):
        zrooms = [r for r in ROOMS if r.zone == z]
        sheet = render_zone_sheet(z, zrooms, sims, art)
        sheet.save(os.path.join(OUT_DIR, "Nivel3_Zona_%s.png" % z))

    print("Renderizando Plano General 2D (Nivel3_Plano_General.png)...")
    gmap = render_general_map(layout, sims, art)
    gmap.save(os.path.join(OUT_DIR, "Nivel3_Plano_General.png"))

    print("Generando ASCII, JSON, Plano_Nivel3.md y README.md...")
    write_ascii_txt(layout, sims)
    write_salas_json(layout, sims)
    write_plano_md(layout, sims)
    write_readme_md(layout, sims)

    print("LISTO: todos los entregables de Docs/Nivel3/ generados correctamente.")


if __name__ == "__main__":
    main()
