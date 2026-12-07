# -*- coding: utf-8 -*-
r"""Buscador de rutas (búsqueda por haz) para probar que cada pieza de ayuda es NECESARIA.

No usa la solución escrita de la sala: prueba sola combinaciones de caminar, esperar, saltar, saltar + dash
(6 direcciones, 3 momentos, y dash en la cima del vuelo), hyperdash y salto de muro, quedándose en cada nivel con los estados más cercanos
a la salida. No dispara portales (las salas de portales no las resuelve: eso prueba que los portales hacen falta).

Para cada sala:
  1. busca con todas las piezas (si no la resuelve, la sala exige portales o una secuencia que el buscador no ve);
  2. quita cada pieza de ayuda (orbes, resortes, rieles, engranes, contrapeso, eco, viento, levedad, burbujas,
     cañones, runas, senda, escarcha, piedra que se desmorona, bloques de campana) y vuelve a buscar:
     si aun así sale, esa pieza NO es necesaria.
Uso: python3 busca.py [sala ...]    (usa los 2 núcleos)
"""
import copy
import math
import sys
from multiprocessing import Pool

import sim as S
import plano2

BEAM = 14
DEPTH = 14
MAX_T = 45.0


# ----------------------------------------------------------------------------- macros
def press(s, mx, my=0):
    s.inp.mx, s.inp.my = mx, my


def step(s, n=1):
    for _ in range(n):
        if s.dead or s.exited:
            return
        rel = getattr(s, "release_jump_at", None)
        if rel is not None and s.t >= rel - 1e-9:
            s.inp.jump_held = False
            s.release_jump_at = None
        s.step()


def jump(s, hold):
    s.inp.jump_pressed = True
    s.inp.jump_held = True
    s.release_jump_at = s.t + max(S.DT, hold)


def dash(s, dx, dy, then):
    s.inp.mx, s.inp.my = dx, dy
    s.inp.dash_pressed = True
    step(s)
    s.inp.mx, s.inp.my = then, 0


def settle_end(s, d, limit=2.2):
    """Sigue en la dirección d hasta tocar suelo, pegarse a una pared, recargar el dash en el aire
    (orbe, burbuja, cañón), salir lanzado por un resorte, quedar atrapado o morir."""
    t0 = s.t
    press(s, d)
    ch0 = s.charges
    vy0 = s.vy
    while not s.dead and not s.exited and s.t - t0 < limit:
        step(s)
        if s.vy > 15.0 and vy0 <= 15.0 and not s.dashing:
            break                                   # lo lanzó un resorte: deja decidir el siguiente macro
        vy0 = s.vy
        if getattr(s, "captured", None) is not None:
            break
        if s.t - t0 > 0.1 and (grounded(s) or (s.touch_wall and not grounded(s) and s.vy < 0)):
            break
        if not grounded(s) and s.charges > ch0 and not s.dashing:
            break
        ch0 = min(ch0, s.charges)


def grounded(s):
    return s.check_ground() and s.vy <= 0.1 + max(0.0, s.riding.vy if getattr(s, "riding", None) else 0.0)


def macros():
    out = []
    for d in (1, -1):
        out.append(("camina", d, 0.4))
        for run in (0.0, 0.25):
            out.append(("salto", d, run, 0.6, None, 0))
            out.append(("saltito", d, run, 0.12, None, 0))
            for dd in ((1, 0), (1, 1), (0, 1), (1, -1), (-1, 1)):
                for delay in (0.12, 0.18, 0.35):
                    out.append(("salto", d, run, 0.6, (dd[0] * d, dd[1]), delay))
            out.append(("hyper", d, run))
        out.append(("muro", d))
        out.append(("aire_espera", d))
    for dd in ((1, 0), (1, 1), (0, 1), (1, -1), (-1, 1), (-1, 0), (0, -1), (-1, -1)):
        out.append(("aire", dd))
        out.append(("apunta", dd))
        if dd[1] >= 0:
            if dd[0] == 0:
                for a in (-1, 1):
                    for b in (-1, 0, 1):
                        out.append(("cima", dd, (b, a)))     # (dirección mientras sube, dirección tras el dash)
            else:
                out.append(("cima", dd, (dd[0], dd[0])))
    out.append(("espera", 0, 0.4))
    out.append(("espera", 0, 1.0))
    return out


MACROS = macros()


def run_macro(s, m):
    k = m[0]
    # ningún movimiento empieza en pleno dash (saltar durante un dash en el piso es un hyperdash)
    n = 0
    while s.dashing and not s.dead and not s.exited and n < 20:
        step(s)
        n += 1
    if k == "camina":
        press(s, m[1])
        for _ in range(int(m[2] / S.DT)):
            vy0 = s.vy
            step(s)
            if s.vy > 15.0 and vy0 <= 15.0:
                return True                         # pisó un resorte: el siguiente macro decide
        settle_end(s, 0, 1.0)
    elif k == "espera":
        press(s, 0)
        step(s, int(m[2] / S.DT))
    elif k in ("salto", "saltito"):
        _, d, run, hold, dd, delay = m
        if not grounded(s) and not s.touch_wall:
            return False
        press(s, d)
        step(s, int(run / S.DT))
        jump(s, hold)
        step(s)
        if dd is not None:
            step(s, max(1, int(delay / S.DT)))
            dash(s, dd[0], dd[1], d)
        settle_end(s, d)
    elif k == "hyper":
        _, d, run = m
        if not grounded(s):
            return False
        press(s, d)
        step(s, int(run / S.DT))
        dash(s, d, 0, d)
        step(s, 2)
        jump(s, 0.6)
        step(s)
        settle_end(s, d)
    elif k == "aire":
        _, dd = m
        if grounded(s) or s.charges <= 0 or getattr(s, "captured", None) is not None:
            return False
        dash(s, dd[0], dd[1], dd[0])
        settle_end(s, dd[0] if dd[0] else 0)
    elif k == "cima":
        # espera a la cima del vuelo (vy <= 0) y ahí hace el dash
        _, dd, (rise, d) = m
        if grounded(s) or s.charges <= 0 or getattr(s, "captured", None) is not None or s.vy <= 0:
            return False
        press(s, rise)
        n = 0
        while s.vy > 0 and not s.dead and not grounded(s) and n < 120:
            step(s)
            n += 1
        if s.dead or grounded(s) or s.charges <= 0:
            return False
        dash(s, dd[0], dd[1], d)
        settle_end(s, d)
    elif k == "aire_espera":
        _, d = m
        if grounded(s) or getattr(s, "captured", None) is not None:
            return False
        settle_end(s, d)
    elif k == "apunta":
        _, dd = m
        if getattr(s, "captured", None) is None:
            return False
        t0 = s.t
        press(s, dd[0], dd[1])
        while getattr(s, "captured", None) is not None and not s.dead and s.t - t0 < 1.5:
            step(s)
        settle_end(s, dd[0] if dd[0] else 0)
    elif k == "muro":
        _, d = m
        if not (s.touch_wall and not grounded(s)):
            return False
        press(s, d)
        jump(s, 0.6)
        step(s, 8)
        settle_end(s, d)
    return True


# ----------------------------------------------------------------------------- búsqueda
def heuristic(r, s):
    ex, ey = r.w, r.h - r.exit[1]
    feet = s.y - S.PH / 2
    return abs(ex - s.x) + 1.3 * max(0.0, ey - feet) + 0.4 * max(0.0, feet - ey - 4)


def key(s):
    return (int(s.x * 2), int(s.y * 2), s.charges, getattr(s, "bell", 0), grounded(s),
            getattr(s, "captured", None) is not None)


def search(r, patch=None, basic=False, want_path=False):
    s0 = r.make_sim()
    s0._path = []
    if patch:
        patch(s0)
    # deja que se asiente en la entrada
    press(s0, 0)
    step(s0, 5)
    beam = [s0]
    seen = {}
    for depth in range(DEPTH):
        cand = []
        for s in beam:
            for m in MACROS:
                # básico: sin hyperdash ni dashes dentro del búfer de salto (wavedash accidental)
                if basic and (m[0] == "hyper" or (m[0] == "salto" and m[4] is not None and m[5] < 0.15)):
                    continue
                if not basic and m[0] == "salto" and m[4] is not None and abs(m[5] - 0.18) < 1e-6:
                    continue
                c = copy.deepcopy(s)
                c.trace = []
                if not run_macro(c, m) or c.dead or c.t > MAX_T:
                    continue
                c._path = s._path + [(m, round(c.x, 1), round(c.y, 1))]
                if c.exited:
                    return (True, c._path) if want_path else (True, depth + 1)
                k = key(c)
                h = heuristic(r, c)
                if k in seen and seen[k] <= h:
                    continue
                seen[k] = h
                cand.append((h, c))
        if not cand:
            return False, depth
        cand.sort(key=lambda e: e[0])
        beam = [c for _, c in cand[:BEAM]]
    return False, DEPTH


# ----------------------------------------------------------------------------- piezas
def set_tiles(s, mapping):
    s.room.rows = ["".join(mapping.get(ch, ch) for ch in row) for row in s.room.rows]


def helpers(r):
    """(nombre, parche) de cada pieza de ayuda presente en la sala."""
    rows = "".join(r.ascii())
    kinds = [e["type"] for e in r.ents]
    out = []
    if "o" in rows or "O" in rows:
        out.append(("orbes", lambda s: setattr(s, "orbs", [])))
    if "Y" in rows:
        out.append(("resortes", lambda s: setattr(s, "springs", [])))
    for kind in ("rail", "gear", "counter", "echo"):
        if kind in kinds:
            out.append((kind, lambda s, k=kind: setattr(s, "movers", [m for m in s.movers if m.kind != k])))
    if "wind" in kinds:
        out.append(("viento", lambda s: setattr(s, "winds", [])))
    if "lowgrav" in kinds:
        out.append(("levedad", lambda s: setattr(s, "lowgrav", [])))
    if "bubble" in kinds:
        out.append(("burbujas", lambda s: setattr(s, "bubbles", [])))
    if "cannon" in kinds:
        out.append(("cañones", lambda s: setattr(s, "cannons", [])))
    if "(" in rows or ")" in rows:
        out.append(("runas", lambda s: set_tiles(s, {"(": "#", ")": "#"})))
    if "k" in rows:
        out.append(("senda de prisa", lambda s: set_tiles(s, {"k": "."})))
    if "i" in rows:
        out.append(("escarcha", lambda s: set_tiles(s, {"i": "#"})))
    if "X" in rows:
        out.append(("piedra floja", lambda s: set_tiles(s, {"X": "."})))
    if "u" in rows or "n" in rows:
        out.append(("bloques de campana", lambda s: set_tiles(s, {"u": ".", "n": "."})))
    return out


def check_room(rid):
    plano2.load_all()
    r = [x for x in plano2.ROOMS if x.id == rid][0]
    base, d = search(r)
    calm = None
    if not base:
        # quitar los peligros (flamas, sierras, péndulos, ballestas, armaduras) solo facilita la búsqueda:
        # si aun así una pieza hace falta, con peligros hace falta igual
        calm = no_hazards
        base, d = search(r, calm)
    res = [("todas las piezas", base, d)]
    rows = "".join(r.ascii())
    if base and ("P" in rows or "p" in rows):
        # el buscador nunca dispara portales: si sale con movimientos básicos, los portales sobran
        ok, _ = search(r, calm, basic=True)
        res.append(("sin portales", "básico" if ok else "técnica", d))
    if base:
        for name, patch in helpers(r):
            pp = patch if calm is None else (lambda s, p=patch: (calm(s), p(s)))
            ok, d2 = search(r, pp, basic=True)
            tech = False
            if not ok:
                tech, _ = search(r, pp)
            res.append(("sin " + name, "básico" if ok else ("técnica" if tech else False), d2))
    return rid, r.name + (" (sin peligros)" if calm else ""), res


def no_hazards(s):
    for k in ("pendulums", "saws", "flames", "crossbows", "armors"):
        if hasattr(s, k):
            setattr(s, k, [])


if __name__ == "__main__":
    plano2.load_all()
    ids = sys.argv[1:] or [r.id for r in plano2.ROOMS]
    with Pool(2) as pool:
        for rid, name, res in pool.imap(check_room, ids):
            base = res[0][1]
            extra = [n for n, ok, _ in res[1:] if ok == "básico"]
            tech = [n for n, ok, _ in res[1:] if ok == "técnica"]
            if not base:
                tag = "-- el buscador no la resuelve sin portales/secuencia"
            elif extra or tech:
                tag = ("!! NO NECESARIAS (sin técnica): " + ", ".join(e.replace("sin ", "") for e in extra) if extra else "") + \
                      ("   ~ solo con hyperdash: " + ", ".join(e.replace("sin ", "") for e in tech) if tech else "")
            else:
                tag = "OK todas necesarias (" + ", ".join(n.replace("sin ", "") for n, _, _ in res[1:]) + ")" if len(res) > 1 \
                    else "OK (sin piezas de ayuda)"
            print("%-3s %-42s %s" % (rid, name, tag), flush=True)


# ----------------------------------------------------------------------------- soluciones por macros
def macro_solution(seq):
    """Convierte una lista de macros del buscador en una solución TAS (graba el input cuadro a cuadro sobre una
    copia de la sala y luego lo reproduce). Sirve para las salas que se resuelven con movimientos básicos."""
    def sol(s):
        c = copy.deepcopy(s)
        log = []
        orig = c.step

        def rec():
            i = c.inp
            log.append((i.mx, i.my, i.jump_held, i.jump_pressed, i.dash_pressed))
            orig()
        c.step = rec
        press(c, 0)
        step(c, 5)
        for m in seq:
            if c.dead or c.exited:
                break
            run_macro(c, m)
        for mx, my, jh, jp, dp in log:
            s.release_jump_at = None
            s.inp.mx, s.inp.my, s.inp.jump_held, s.inp.jump_pressed, s.inp.dash_pressed = mx, my, jh, jp, dp
            yield
    return sol
