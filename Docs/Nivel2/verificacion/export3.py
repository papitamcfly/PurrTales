# -*- coding: utf-8 -*-
"""Exporta el plano del Nivel 2 rediseñado: PNG por sala con la ruta verificada (y la ruta técnica si la hay),
hojas por zona, hoja de caras B, plano general, ASCII, JSON para Unity (con entidades, caras B y metas de tiempo)
y el plano en markdown."""
import json
import math
import os
import sys
from PIL import Image, ImageDraw

import tas as T
import plano2
import sim3 as S3
import sim2 as S2
from plano2 import ROOMS, ZONES, ZONE_TITLE
import render2 as RV

plano2.load_all()

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.normpath(os.path.join(_HERE, "..", "..", ".."))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.normpath(os.path.join(_HERE, ".."))
UNITY = os.path.join(_REPO, "Assets", "_Juego", "Levels", "Nivel2", "Nivel2_Salas.json")
TP = RV.T
MAIN = [r for r in ROOMS if not r.optional]
BSIDES = [r for r in ROOMS if r.optional]


def run(r, script):
    s = r.make_sim()
    T.run(s, script, 60)
    pts, events = [], []
    for p in s.trace:
        if isinstance(p, tuple) and len(p) == 2 and not isinstance(p[0], str):
            pts.append(p)
        else:
            events.append(p)
    return s, pts, events


def draw_path(img, r, pts, col, head, every=2, width=2, dash=False):
    d = ImageDraw.Draw(img, "RGBA")
    seg = []
    for i, (x, y) in enumerate(pts):
        px, py = RV.to_px(r, x, y, head)
        if seg and abs(px - seg[-1][0]) + abs(py - seg[-1][1]) > TP * 3:
            seg = []
        seg.append((px, py))
        if i % every == 0 and len(seg) > 1 and (not dash or (i // 6) % 2 == 0):
            d.line([seg[-2], seg[-1]], fill=col, width=width)


def render(r, scale=2):
    head = 18
    img = RV.render_room(r, label=True, grid=True)
    d = ImageDraw.Draw(img, "RGBA")
    s, pts, events = run(r, r.solution)
    fast = None
    if r.fast:
        fast = run(r, r.fast)
        draw_path(img, r, fast[1], (243, 197, 60, 210), head, 2, 2, dash=True)
    # rayos de la pistola que dieron en espejos (trayectoria completa)
    for beam in s.beams:
        if len(beam) > 2:
            for a, b in zip(beam, beam[1:]):
                RV.dashed(d, RV.to_px(r, *a, head), RV.to_px(r, *b, head), (224, 255, 249, 200), 3)
    draw_path(img, r, pts, (255, 255, 255, 210), head)
    for e in events:
        if e[0] in ("portal", "portal-movil"):
            px, py, nx, ny = e[2]
            cx, cy = RV.to_px(r, px, py, head)
            col = RV.BLUE if e[1] == "blue" else RV.ORANGE
            tx, ty = ny, -nx
            a = (cx + tx * TP * 0.8, cy - ty * TP * 0.8)
            b = (cx - tx * TP * 0.8, cy + ty * TP * 0.8)
            d.line([a, b], fill=col, width=4)
    if scale != 1:
        img = img.resize((img.width * scale, img.height * scale), Image.NEAREST)
    return img, s, fast[0] if fast else None


def sheet(rooms, title, sub):
    ims = [render(r, 1)[0] for r in rooms]
    W = max(i.width for i in ims) + 40
    H = sum(i.height + 24 for i in ims) + 84
    img = Image.new("RGBA", (W, H), (20, 14, 38, 255))
    RV.text(img, title, 20, 20, RV.ZONE_COLOR[rooms[0].zone] + (255,), 2)
    RV.text(img, sub, 20, 50, (200, 194, 220, 255))
    y = 76
    for im in ims:
        img.alpha_composite(im, (20, y))
        y += im.height + 24
    return img


def layout():
    pos, prev = {}, None
    for r in MAIN:
        if prev is None:
            pos[r.id] = (0, 0)
        else:
            px, py = pos[prev.id]
            pos[r.id] = (px + prev.w, py + prev.exit[1] - r.entry[1])
        prev = r
    # caras B: encima de la sala desde la que se entra (fuera del camino principal)
    for r in BSIDES:
        src = [m for m in MAIN if m.id == r.access][0]
        sx, sy = pos[src.id]
        pos[r.id] = (sx + (src.w - r.w) // 2, sy - r.h - 4)
    return pos


def overview(tile_px=4):
    pos = layout()
    allr = MAIN + BSIDES
    minx = min(p[0] for p in pos.values()); miny = min(p[1] for p in pos.values())
    maxx = max(pos[r.id][0] + r.w for r in allr); maxy = max(pos[r.id][1] + r.h for r in allr)
    k = tile_px / float(TP)
    margin = 40
    W = int((maxx - minx) * tile_px) + margin * 2
    H = int((maxy - miny) * tile_px) + margin * 2 + 40
    img = Image.new("RGBA", (W, H), (20, 14, 38, 255))
    d = ImageDraw.Draw(img, "RGBA")
    for r in allr:
        rx, ry = pos[r.id]
        ox = int((rx - minx) * tile_px) + margin
        oy = int((ry - miny) * tile_px) + margin + 40
        im = RV.render_room(r, label=False, grid=False)
        im = im.resize((int(im.width * k), int(im.height * k)), Image.BOX)
        img.alpha_composite(im, (ox, oy))
        cc = RV.ZONE_COLOR[r.zone]
        d.rectangle([ox, oy, ox + im.width - 1, oy + im.height - 1], outline=cc + (255,), width=2 if not r.optional else 1)
        if r.optional:
            for t in range(0, im.width, 8):
                d.line([(ox + t, oy - 3), (ox + t + 4, oy - 3)], fill=cc + (255,))
        tw = RV.text_width(r.id, 2)
        d.rectangle([ox + 3, oy + 3, ox + tw + 9, oy + 25], fill=(20, 14, 38, 220))
        RV.text(img, r.id, ox + 6, oy + 5, cc + (255,), 2)
    x0 = margin
    for z in "ABCDEF":
        cc = RV.ZONE_COLOR[z]
        lab = z + " · " + ZONES[z].upper()
        d.rectangle([x0, 12, x0 + 10, 22], fill=cc + (255,))
        RV.text(img, lab, x0 + 16, 12, cc + (255,))
        x0 += RV.text_width(lab) + 36
    t = "PURR-TALES · NIVEL 2: LA TORRE · 42 SALAS + 6 CARAS B (LÍNEA PUNTEADA) · 1 TILE = 4 PX"
    RV.text(img, t, W - RV.text_width(t) - margin, H - 22, (220, 214, 232, 255))
    return img, pos


LEGEND = """LEYENDA (1 carácter = 1 tile de 16 px = 1 unidad). Filas de arriba hacia abajo (fila 0 = techo).
  #  piedra de la torre (Ground)        W  muro de enredadera (Wall: wall slide, wall jump y wall bounce)
  P  superficie clara (PortalSurface)   p  superficie de campana (portal solo mientras suena)
  =  andamio de un sentido              H  rejas (el gato no pasa, el rayo de la pistola sí)
  ^ v < >  pinchos de hierro (hitbox de medio tile del lado de la base)
  r t  pinchos retráctiles (r fuera en el golpe de campana, t en el contragolpe; 0.6 s cada uno)
  X  piedra que se desmorona (0.5 s de temblor, vuelve a los 2.5 s)
  u n  bloques de campana azul / naranja (cada dash alterna cuál es sólido; al entrar, azul sólido)
  g j  plataformas fantasma (g en la campanada, j en la siguiente)
  Z  barrera arcana (cruzarla borra los portales)      D  tablones: ahí se clavan los virotes
  { }  ballesta que dispara a la izquierda / derecha    Y  resorte
  ( )  runa de impulso ← / → (16 u/s)                   k  senda de prisa (sólida a >= 10 u/s en horizontal)
  V  velo de prisa (se cruza a >= 23 u/s)               i  escarcha lunar (piso sin fricción)
  / \\  espejo arcano (endereza el rayo 90°)            Q  rejas rúnicas (las abre el gong de prisa 3.6 s)
  K  cerradura de bronce (la abre la llave)
  o  orbe de éter   O  orbe doble   G  gema (en caras B: cascabel)   C  checkpoint   M  meta   .  aire
Las piezas con recorrido van en la lista de entidades de cada sala con sus parámetros (columna, fila desde arriba):
riel, engrane, aplastador, contrapeso, péndulo, sierra, flama, viento, armadura, niebla, ballesta, burbuja, cañón,
bloque de eco, gong, llave, zona de levedad y campanillas fugaces.
Entrada/salida: (lado, fila del piso que se pisa). El constructor cierra los bordes de la sala salvo esos huecos."""


def ents_json(r):
    out = []
    for e in r.ents:
        e2 = {}
        for k, v in e.items():
            if isinstance(v, tuple):
                v = list(v)
            if isinstance(v, list):
                v = [list(x) if isinstance(x, tuple) else x for x in v]
            e2[k] = v
        out.append(e2)
    return out


def describe(e):
    k = e["type"]
    if k == "rail":
        return "riel %s ancho %d a %.1f u/s%s" % (" → ".join("(%d,%d)" % tuple(p) for p in e["pts"]), e["w"], e.get("speed", 3),
                                                  " con superficie clara " + "/".join(e["portal"]) if e.get("portal") else "")
    if k == "gear":
        return "engrane (%d,%d) → (%d,%d) ancho %d%s" % (e["a"][0], e["a"][1], e["b"][0], e["b"][1], e["w"],
                                                        " con superficie clara" if e.get("portal") else "")
    if k == "crusher":
        return "aplastador en (%d,%d) de %dx%d" % (e["c"], e["r"], e["w"], e["h"])
    if k == "counter":
        return "contrapeso A(%d,%d) B(%d,%d) recorrido %d" % (e["a"][0], e["a"][1], e["b"][0], e["b"][1], e["travel"])
    if k == "pendulum":
        return "péndulo colgado en (%d,%d), cadena %.1f, ±%d°, desfase %.1f s" % (e["c"], e["r"], e["L"], e.get("amp", 60), e.get("offset", 0))
    if k == "saw":
        return "sierra %s a %.1f u/s, desfase %.1f s" % (" ↔ ".join("(%d,%d)" % tuple(p) for p in e["pts"]), e.get("speed", 4), e.get("offset", 0))
    if k == "flame":
        return "brasero (%d,%d) hacia %s, %d tiles, desfase %.1f s" % (e["c"], e["r"], {"up": "arriba", "down": "abajo", "left": "la izquierda", "right": "la derecha"}[e["dir"]], e.get("len", 3), e.get("offset", 0))
    if k == "wind":
        c0, r0, c1, r1 = e["rect"]
        d = "↑" if e.get("dy", 0) > 0 else ("←" if e.get("dx", 0) < 0 else "→")
        pat = "siempre" if e.get("duty", 1.0) >= e.get("period", 1.0) else "%.1f s de cada %.1f s (desfase %.1f)" % (e["duty"], e["period"], e.get("offset", 0))
        return "viento %s en (%d,%d)-(%d,%d), %s" % (d, c0, r0, c1, r1, pat)
    if k == "armor":
        if e["xmin"] == e["xmax"]:
            return "armadura de guardia en la columna %d mirando a la %s" % (e["xmin"], "derecha" if e.get("face", 1) > 0 else "izquierda")
        return "armadura patrullando columnas %d-%d" % (e["xmin"], e["xmax"])
    if k == "fog":
        return "niebla desde abajo a %.1f u/s tras %.1f s" % (e.get("speed", 2.5), e.get("delay", 0))
    if k == "crossbow":
        return "ballesta (%d,%d) cada %.1f s, desfase %.1f s" % (e["c"], e["r"], e.get("period", 2.4), e.get("offset", 0))
    if k == "bubble":
        return "burbuja de éter en (%d,%d)" % (e["c"], e["r"])
    if k == "cannon":
        dx, dy = e["dir"]
        arrows = {(1, 0): "→", (-1, 0): "←", (0, 1): "↑", (0, -1): "↓", (1, 1): "↗", (-1, 1): "↖", (1, -1): "↘", (-1, -1): "↙"}
        return "cañón de campana en (%d,%d) disparando %s" % (e["c"], e["r"], arrows.get((dx, dy), str(e["dir"])))
    if k == "echo":
        return "bloque de eco %dx%d en riel (%d,%d) → (%d,%d), %d tiles por dash%s" % (
            e["w"], e.get("h", 1), e["a"][0], e["a"][1], e["b"][0], e["b"][1], e.get("step", 3),
            " con superficie clara" if e.get("portal") else "")
    if k == "gong":
        return "gong de prisa en (%d,%d)" % (e["c"], e["r"])
    if k == "key":
        return "llave de bronce en (%d,%d)" % (e["c"], e["r"])
    if k == "lowgrav":
        c0, r0, c1, r1 = e["rect"]
        return "zona de levedad (%d,%d)-(%d,%d)" % (c0, r0, c1, r1)
    if k == "rush":
        return "%d campanillas fugaces en %.1f s: %s" % (len(e["pts"]), e.get("limit", 3.0), " → ".join("(%d,%d)" % tuple(p) for p in e["pts"]))
    return k


def half_up(x):
    return math.ceil(x * 2 - 1e-9) / 2.0


def goals(r, s, f):
    best = min(s.t, f.t) if f else s.t
    return {"oro": half_up(best * 1.25 + 0.5), "plata": float(math.ceil(s.t * 2.0 + 1))}


def md_room(r, s, f, img_rel):
    g = goals(r, s, f)
    head = "### %s · %s%s" % (r.id, r.name, "  *(cara B)*" if r.optional else "")
    lines = [head, "",
             "**%s** · %s · %d × %d tiles · entra por la izquierda (piso en la fila %d), sale por la derecha (fila %d) · ~%d s la primera vez" % (
                 r.kind, r.beat or "—", r.w, r.h, r.entry[1], r.exit[1], r.time_est), ""]
    if r.optional:
        lines += ["**Acceso:** pasadizo secreto en la sala %s. Premio: cascabel de la zona %s." % (r.access, r.zone), ""]
    elif r.legacy:
        lines += ["*Antes: sala %s del plano de 32.*" % r.legacy, ""]
    else:
        lines += ["*Sala nueva del rediseño.*", ""]
    lines += ["**Exige:** " + r.skill, ""]
    if r.new:
        lines += ["**Pieza nueva:** " + ", ".join(r.new), ""]
    lines += ["![Sala %s](%s)" % (r.id, img_rel), "", "```text"]
    cols1 = "".join(str((x // 10) % 10) if x % 10 == 0 else " " for x in range(r.w))
    cols2 = "".join(str(x % 10) for x in range(r.w))
    lines += ["    " + cols1, "    " + cols2]
    lines += ["%2d  %s" % (i, row) for i, row in enumerate(r.ascii())]
    lines += ["```", ""]
    if r.ents:
        lines += ["Entidades: " + "; ".join(describe(e) for e in r.ents), ""]
    lines += ["- " + n for n in r.notes]
    lines += ["", "Verificada en el simulador: %.1f s, %d teletransportes, gemas %d/%d%s. Metas: oro %.1f s, plata %.0f s." % (
        s.t, s.teleports, sum(1 for x in s.gems if x[2]), len(s.gems),
        ", campanillas completas" if s.rushes and all(x["done"] for x in s.rushes) else "", g["oro"], g["plata"])]
    if f:
        lines += ["", "**Ruta técnica (opcional, línea dorada):** %s — %.1f s." % (r.fast_note, f.t)]
    lines += [""]
    return lines


ELEMENTS = [
    ("Runa de Impulso", "( )", "piso; al pisarla la velocidad en su dirección sube a %.0f u/s y se sostiene %.2f s sin frenar (salvo que presiones al lado contrario)" % (S3.RUNE_V, S3.RUNE_KEEP)),
    ("Senda de Prisa", "k", "sólida solo si el gato va a ≥ %.0f u/s en horizontal; encima no frena salvo que presiones al lado contrario" % S3.HASTE_MIN),
    ("Velo de Prisa", "V", "sólido salvo que se cruce a ≥ %.0f u/s (fling de portal, hyperdash, cañón, burbuja); el dash (22) rebota" % S3.VEIL_MIN),
    ("Escarcha Lunar", "i", "piso sin fricción: aceleración ×%.2f, frenado %.0f u/s² sin input; conserva el hyperdash" % (S3.FROST_ACC, S3.FROST_DEC)),
    ("Espejo Arcano", "/ \\", "sólido; desvía el rayo de la pistola 90° alineado con la rejilla (hasta %d rebotes)" % S3.MIRROR_MAX),
    ("Burbuja de Éter", "bubble", "atrapa %.1f s, sale a %.0f u/s sin gravedad %.1f s en la dirección sostenida (8); recarga el dash; reaparece en %.1f s" % (S3.BUBBLE_HOLD, S3.BUBBLE_V, S3.BUBBLE_FLY, S3.BUBBLE_RESPAWN)),
    ("Cañón de Campana", "cannon", "dispara en el siguiente medio golpe (0.6 s, mínimo %.2f s adentro) a %.0f u/s sin gravedad %.2f s; recarga el dash" % (S3.CANNON_MIN_HOLD, S3.CANNON_V, S3.CANNON_FLY)),
    ("Bloque de Eco", "echo", "sólido en riel; cada dash lo desliza %.0f tiles a %.0f u/s en la dirección del dash (si tiene componente > 0.3 en su riel)" % (S3.ECHO_STEP, S3.ECHO_SPEED)),
    ("Gong de Prisa + rejas rúnicas", "gong / Q", "golpearlo a ≥ %.0f u/s abre las rejas Q durante %.1f s (3 campanadas); si el gato está dentro al cerrarse, esperan" % (S3.VEIL_MIN, S3.GONG_OPEN)),
    ("Llave de Bronce + cerradura", "key / K", "la llave se recoge a %.1f tiles, sigue al gato (también por portales) y abre todas las K al tocarlas" % (S3.KEY_R + 0.4)),
    ("Zona de Levedad", "lowgrav", "gravedad ×%.2f y caída máxima %.0f u/s (el dash no cambia)" % (S3.LOWGRAV, S3.LOWGRAV_FALL)),
    ("Campanillas Fugaces", "rush", "tocar la primera arranca el tiempo de la sala; todas a tiempo dan el premio, si no, se reinician (radio %.1f)" % S3.RUSH_R),
]


def main():
    os.makedirs(OUT + "/salas", exist_ok=True)
    data, txt = [], [LEGEND, ""]
    results = {}
    for r in ROOMS:
        im, s, f = render(r, 2 if r.w <= 32 else 1)
        im.save("%s/salas/sala_%s.png" % (OUT, r.id))
        results[r.id] = (s, f)
        rows = r.ascii()
        cols1 = "".join(str((x // 10) % 10) if x % 10 == 0 else " " for x in range(r.w))
        cols2 = "".join(str(x % 10) for x in range(r.w))
        block = ["=" * 72,
                 "SALA %s · %s  [Zona %s · %s]  %s%s" % (r.id, r.name, r.zone, ZONES[r.zone], r.kind, "  (CARA B, desde la sala %s)" % r.access if r.optional else ""),
                 "Tamaño: %d x %d tiles   Entrada: %s   Salida: %s   Tiempo 1ª vez: ~%ds" % (r.w, r.h, r.entry, r.exit, r.time_est),
                 "Habilidad: " + r.skill, ""]
        block += ["     " + cols1, "     " + cols2]
        block += ["%3d  %s" % (i, row) for i, row in enumerate(rows)]
        if r.ents:
            block += [""] + ["  > " + describe(e) for e in r.ents]
        block += [""] + ["  · " + n for n in r.notes]
        if f:
            block += ["  · Ruta técnica: " + r.fast_note]
        block += [""]
        txt += block
        g = goals(r, s, f)
        data.append({"id": r.id, "nombre": r.name, "zona": r.zone, "tipo": r.kind, "ritmo": r.beat, "ancho": r.w, "alto": r.h,
                     "entrada": list(r.entry), "salida": list(r.exit), "habilidad": r.skill, "notas": r.notes,
                     "tiempo_s": r.time_est, "filas": rows, "entidades": ents_json(r), "cara_b": r.optional,
                     "acceso": r.access, "antes": r.legacy, "metas": g,
                     "verificada": {"t": round(s.t, 2), "teleports": s.teleports,
                                    "ruta_tecnica": round(f.t, 2) if f else None}})
    open(OUT + "/Nivel2_Salas_ASCII.txt", "w", encoding="utf-8").write("\n".join(txt))
    json.dump(data, open(OUT + "/Nivel2_Salas.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for z in "ABCDEF":
        rs = [r for r in MAIN if r.zone == z]
        sheet(rs, "ZONA %s · %s" % (z, ZONES[z].upper()), ZONE_TITLE[z].upper()).save("%s/Nivel2_Zona_%s.png" % (OUT, z))
    sheet(BSIDES, "CARAS B · UNA SALA OPCIONAL POR ZONA", "MÁS DIFÍCILES, CON CAMPANILLAS FUGACES Y UN CASCABEL").save(OUT + "/Nivel2_Caras_B.png")
    ov, pos = overview()
    ov.save(OUT + "/Nivel2_Plano_General.png")

    # ---- JSON para Unity (mismo formato que el Nivel 1 + entidades, caras B y metas)
    rooms = []
    for r in ROOMS:
        x, y = pos[r.id]
        s, f = results[r.id]
        rooms.append({"id": r.id, "name": r.name, "zone": r.zone, "zoneName": ZONES[r.zone], "kind": r.kind,
                      "beat": r.beat, "optional": r.optional, "access": r.access, "legacy": r.legacy,
                      "width": r.w, "height": r.h, "originX": x, "originTop": -y,
                      "entry": list(r.entry), "exit": list(r.exit), "rows": r.ascii(),
                      "entities": ents_json(r), "goals": goals(r, s, f),
                      "background": "SKY" if r.id == "42" else r.zone})
    os.makedirs(os.path.dirname(UNITY), exist_ok=True)
    spec = {"beat": S2.BEAT, "halfBeat": S2.HALF, "runeSpeed": S3.RUNE_V, "runeKeep": S3.RUNE_KEEP, "hasteMin": S3.HASTE_MIN, "veilMin": S3.VEIL_MIN,
            "frostAccel": S3.FROST_ACC, "frostDecel": S3.FROST_DEC, "bubbleHold": S3.BUBBLE_HOLD, "bubbleSpeed": S3.BUBBLE_V,
            "bubbleFly": S3.BUBBLE_FLY, "bubbleRespawn": S3.BUBBLE_RESPAWN, "cannonSpeed": S3.CANNON_V, "cannonFly": S3.CANNON_FLY,
            "cannonMinHold": S3.CANNON_MIN_HOLD, "echoStep": S3.ECHO_STEP, "echoSpeed": S3.ECHO_SPEED, "gongOpen": S3.GONG_OPEN,
            "keyRadius": S3.KEY_R + 0.4, "lowGravity": S3.LOWGRAV, "lowGravityFall": S3.LOWGRAV_FALL, "rushRadius": S3.RUSH_R,
            "orbRadius": S2.ORB_R, "orbRespawn": S2.ORB_RESPAWN, "crumbleShake": S2.CRUMBLE_SHAKE, "crumbleGone": S2.CRUMBLE_GONE,
            "springSpeed": S2.SPRING_V, "gearSpeed": S2.GEAR_SPEED, "gearReturn": S2.GEAR_RETURN, "gearPause": S2.GEAR_PAUSE,
            "crusherFall": S2.CRUSH_FALL, "crusherRise": S2.CRUSH_RISE, "crusherWait": S2.CRUSH_WAIT, "crusherTell": S2.CRUSH_TELL,
            "armorSpeed": S2.ARMOR_SPEED, "armorTurn": S2.ARMOR_TURN, "boltSpeed": S2.BOLT_SPEED, "boltStuck": S2.BOLT_STUCK,
            "windSpeed": S2.WIND_SPEED, "fogSpeed": S2.FOG_SPEED, "counterSpeed": S2.CW_SPEED}
    json.dump({"level": 2, "title": "La Torre", "version": 3, "beat": S2.BEAT, "spec": spec,
               "backgrounds": "Assets/_Juego/Art/Purr-tales/Nivel2_Torre/Interior/N2_Interior_Zona_<zona>.json",
               "rooms": rooms}, open(UNITY, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    # ---- markdown
    tot = sum(results[r.id][0].t for r in MAIN)
    gold = sum(goals(r, *results[r.id])["oro"] for r in MAIN)
    silver = sum(goals(r, *results[r.id])["plata"] for r in MAIN)
    md = ["# Purr-tales · Nivel 2: La Torre — Plano (rediseño)", "",
          "42 salas en 6 zonas más 6 caras B opcionales, todas verificadas en el simulador (física del gato, dash, wavedash,",
          "hyperdash, wall bounce, portales, las piezas de la torre y los 12 elementos nuevos). Cada sala trae su mapa tile por",
          "tile, sus entidades con parámetros y la ruta verificada: línea blanca; azul y naranja = portales; línea dorada",
          "punteada = ruta técnica opcional; línea clara punteada = rayo que rebota en espejos.", "",
          "![Plano general](Nivel2_Plano_General.png)", "",
          "Camino principal verificado: %.0f s de solución exacta. Metas de speedrun del nivel: **oro %.0f s · plata %.0f s**" % (tot, gold, silver),
          "(oro ≈ ruta más rápida verificada × 1.25; plata ≈ solución × 2).", "",
          "## Elementos nuevos (valores del simulador, la especificación para Unity)", "",
          "| Elemento | Tile / entidad | Cómo funciona |", "| --- | --- | --- |"]
    for n, t, h in ELEMENTS:
        md.append("| %s | `%s` | %s |" % (n, t, h))
    md += ["", "## Tabla de salas", "",
           "| Sala | Zona | Ritmo | Tipo | Tamaño | Exige | Gema | Checkpoints | Oro / plata | Antes |",
           "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for r in MAIN:
        g = goals(r, *results[r.id])
        md.append("| %s %s | %s | %s | %s | %d×%d | %s | %s | %d | %.1f / %.0f s | %s |" % (
            r.id, r.name, r.zone, r.beat or "—", r.kind, r.w, r.h, r.skill, "sí" if r.count("G") else "", r.count("C"),
            g["oro"], g["plata"], r.legacy or "nueva"))
    md += ["", "### Caras B", "", "| Sala | Zona | Se entra desde | Exige | Oro / plata |", "| --- | --- | --- | --- | --- |"]
    for r in BSIDES:
        g = goals(r, *results[r.id])
        md.append("| %s %s | %s | sala %s | %s | %.1f / %.0f s |" % (r.id, r.name, r.zone, r.access, r.skill, g["oro"], g["plata"]))
    md += ["", "## Leyenda", "", "```text", LEGEND, "```", ""]
    for z in "ABCDEF":
        md += ["## Zona %s · %s (%s)" % (z, ZONES[z], ZONE_TITLE[z]), "", "![Zona %s](Nivel2_Zona_%s.png)" % (z, z), ""]
        for r in [x for x in MAIN if x.zone == z]:
            md += md_room(r, *results[r.id], "salas/sala_%s.png" % r.id)
    md += ["## Caras B", "", "![Caras B](Nivel2_Caras_B.png)", ""]
    for r in BSIDES:
        md += md_room(r, *results[r.id], "salas/sala_%s.png" % r.id)
    open(OUT + "/Plano_Nivel2.md", "w", encoding="utf-8").write("\n".join(md))
    print("ok %d salas + %d caras B; gemas %d; cascabeles %d; general %s; camino %.1f s (oro %.0f, plata %.0f)" % (
        len(MAIN), len(BSIDES), sum(r.count("G") for r in MAIN), sum(r.count("G") for r in BSIDES), ov.size, tot, gold, silver))


if __name__ == "__main__":
    main()
