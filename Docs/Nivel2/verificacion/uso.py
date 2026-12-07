# -*- coding: utf-8 -*-
"""Revisión de jugabilidad: ¿cada pieza de cada sala se USA (o amenaza) en la solución verificada?

Para cada sala corre la solución con el simulador instrumentado y reporta, por pieza:
  · piezas de ayuda (orbe, resorte, riel, engrane, contrapeso, eco, viento, levedad, burbuja, cañón, gong, llave,
    runa, senda, escarcha, velo, bloques de campana, espejo, superficie clara...): si el gato la usó;
  · peligros (péndulo, sierra, brasero, ballesta, armadura, aplastador, niebla, pinchos): la distancia mínima
    entre el gato y el peligro durante la solución (más de 3 tiles = decorativo).
Uso: python3 uso.py [sala ...]
"""
import math
import sys
import tas as T
import sim as S
import sim2 as S2
import plano2
from plano2 import ROOMS

plano2.load_all()
only = sys.argv[1:]
FAR = 3.0


def cells_of(r, chars):
    out = {}
    for row, line in enumerate(r.ascii()):
        for col, ch in enumerate(line):
            if ch in chars:
                out.setdefault(ch, []).append((col, r.h - row - 1))
    return out


def analyze(r):
    s = r.make_sim()
    used = {}
    near = {}

    def mark(k):
        used[k] = used.get(k, 0) + 1

    def dist(k, d):
        near[k] = min(near.get(k, 99.0), d)

    orbs0 = [o[3] for o in s.orbs]
    feet_chars = set()
    over_chars = set()
    rode = set()
    wind_hit = set()
    low_hit = set()
    portal_cells = set()
    orig_step = s.step

    def step():
        orig_step()
        x0, y0, x1, y1 = s.aabb()
        cx, cy = s.x, s.y
        # orbes, resortes, burbujas, cañones
        for i, o in enumerate(s.orbs):
            if not o[3] and orbs0[i]:
                mark("orbe" if o[2] == 1 else "orbe doble")
            orbs0[i] = o[3]
        if s.riding is not None:
            rode.add(id(s.riding))
            mark("móvil:" + s.riding.kind)
        for i, w in enumerate(s.winds):
            if S2.phase_on(s.t, w.get("period", 1.0), w.get("duty", 1.0), w.get("offset", 0.0)) and \
                    w["x0"] <= cx <= w["x1"] and w["y0"] <= cy <= w["y1"]:
                wind_hit.add(i)
        for i, z in enumerate(getattr(s, "lowgrav", [])):
            if z["x0"] <= cx <= z["x1"] and z["y0"] <= cy <= z["y1"]:
                low_hit.add(i)
        if s.check_ground():
            for ch in s.feet_raw():
                feet_chars.add(ch)
        for gx in range(int(math.floor(x0)), int(math.floor(x1 - 1e-9)) + 1):
            for gy in range(int(math.floor(y0)), int(math.floor(y1 - 1e-9)) + 1):
                over_chars.add(s.raw(gx, gy))
        for color, (px, py, nx, ny) in s.portals.items():
            portal_cells.add((int(math.floor(px - nx * 0.05)), int(math.floor(py - ny * 0.05))))
        # peligros: distancia mínima
        for i, p in enumerate(s.pendulums):
            bx, by = S2.pendulum_pos(p, s.t)
            dist("péndulo %d" % i, math.hypot(bx - cx, by - cy))
        for i, sw in enumerate(s.saws):
            bx, by = S2.path_pos(sw["pts"], sw.get("speed", 4.0), s.t + sw.get("offset", 0.0), sw.get("pause", 0.0), sw.get("loop", False))
            dist("sierra %d" % i, math.hypot(bx - cx, by - cy))
        for i, f in enumerate(s.flames):
            dx = max(f["x0"] - cx, 0, cx - f["x1"])
            dy = max(f["y0"] - cy, 0, cy - f["y1"])
            dist("brasero %d" % i, math.hypot(dx, dy))
        for i, cb in enumerate(s.crossbows):
            dist("ballesta %d (fila)" % i, abs(cb["y"] + 0.5 - cy) if (cx - cb["x"]) * cb["dir"] > 0 else 99)
        for i, a in enumerate(s.armors):
            if "x" in a:
                dist("armadura %d" % i, math.hypot(a["x"] - cx, a["y"] + 0.75 - cy))
        for i, m in enumerate(s.movers):
            if m.kind == "crusher":
                bx0, by0, bx1, by1 = m.box()
                dx = max(bx0 - cx, 0, cx - bx1)
                dy = max(by0 - cy, 0, cy - by1)
                dist("aplastador %d" % i, math.hypot(dx, dy))
        if s.fog:
            fy = s.fog["y0"] + s.fog.get("speed", S2.FOG_SPEED) * max(0.0, s.t - s.fog.get("delay", 0.0))
            dist("niebla", y0 - fy)

    s.step = step
    try:
        T.run(s, r.solution, 60)
    except Exception as e:
        return None, str(e)

    rep = []
    ascii_cells = cells_of(r, "()kiV/\\QKunpPXZYHrt^v<>")
    for ch, name in [(")", "runa →"), ("(", "runa ←"), ("k", "senda de prisa"), ("i", "escarcha")]:
        if ch in ascii_cells:
            rep.append((name, ch in feet_chars))
    for ch, name in [("V", "velo de prisa"), ("Q", "rejas rúnicas"), ("Z", "barrera arcana")]:
        if ch in ascii_cells:
            rep.append((name, ch in over_chars))
    if "K" in ascii_cells:
        rep.append(("cerradura", s.lock_open))
    if "u" in ascii_cells or "n" in ascii_cells:
        bell = ("u" in feet_chars or "n" in feet_chars or "u" in over_chars or "n" in over_chars) or \
            any(e[0] == "dash" for e in s.events)
        # útil si el gato pisó un bloque de campana o lo atravesó cuando estaba apagado
        rep.append(("bloques de campana", "u" in feet_chars or "n" in feet_chars or "u" in over_chars or "n" in over_chars))
    if "X" in ascii_cells:
        rep.append(("piedra que se desmorona", any(e[0] == "desmorona" for e in s.events)))
    if "Y" in ascii_cells:
        rep.append(("resorte", any(e[0] == "resorte" for e in s.events)))
    if "/" in ascii_cells or "\\" in ascii_cells:
        mirror_used = any(len(b) > 2 for b in s.beams)
        rep.append(("espejo arcano", mirror_used))
    if "P" in ascii_cells or "p" in ascii_cells:
        ok = any(r_ascii_at(r, c) in "Pp" for c in portal_cells)
        rep.append(("superficie clara", ok or s.teleports > 0))
    for o in ("orbe", "orbe doble"):
        n = sum(1 for oo in s.orbs if (oo[2] == 1) == (o == "orbe"))
        if n:
            rep.append(("%s ×%d (usado %d veces)" % (o, n, used.get(o, 0)), used.get(o, 0) > 0))
    for m in s.movers:
        if m.kind in ("crusher",):
            continue
        ok = id(m) in rode or (m.kind == "echo" and abs(m.s) > 0.01) or m in s.portal_attach.values()
        rep.append(("móvil %s" % m.kind, ok))
    for i in range(len(s.winds)):
        rep.append(("viento %d" % i, i in wind_hit))
    for i in range(len(s.lowgrav)):
        rep.append(("levedad %d" % i, i in low_hit))
    for name, ev in [("burbuja", "burbuja"), ("cañón", "cañón"), ("gong", "gong"), ("llave", "llave")]:
        n = len(getattr(s, {"burbuja": "bubbles", "cañón": "cannons", "gong": "gongs", "llave": "keys"}[name]))
        if n:
            k = sum(1 for e in s.events if e[0] == ev)
            rep.append(("%s ×%d (usado %d)" % (name, n, k), k > 0))
    for k, d in sorted(near.items()):
        rep.append(("%s (a %.1f tiles)" % (k, d), d <= FAR))
    return rep, ""


def r_ascii_at(r, c):
    col, y = c
    row = r.h - y - 1
    if 0 <= row < r.h and 0 <= col < r.w:
        return r.ascii()[row][col]
    return "."


bad_total = 0
for r in ROOMS:
    if only and r.id not in only:
        continue
    rep, err = analyze(r)
    if rep is None:
        print("%-3s ERROR %s" % (r.id, err))
        continue
    bad = [n for n, ok in rep if not ok]
    bad_total += len(bad)
    print("%s %-3s %-28s %s" % ("OK " if not bad else "!! ", r.id, r.name, ("SIN USO: " + "; ".join(bad)) if bad else
                                   ", ".join(n for n, ok in rep)))
print("TODO SE USA" if bad_total == 0 else "HAY %d PIEZAS SIN USO" % bad_total)
