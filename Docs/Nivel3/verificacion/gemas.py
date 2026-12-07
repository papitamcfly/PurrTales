# -*- coding: utf-8 -*-
"""
Verificación de las 10 gemas coleccionables del Nivel 3: La Fortaleza (v2 · 20 salas).
Distribución: Zona A (01, 03, 05), Zona B (07, 09, 10), Zona C (11, 13), Zona D (15, 17).
Cada gema debe poder recogerse Y el jugador debe llegar vivo a la salida de su sala.
"""
import itertools
import sys
import tas as T
import salas  # noqa: F401
from helpers import (
    gnd, air, touching, rising_done, run_to, jump_at, land, steer,
    climb, kick_up_single, wall_bounce, wavedash, hyperdash, wait_conduit_off, dash_skull,
)
from plano import ROOMS, feet

R = {r.id: r for r in ROOMS}


def try_grid(rid, mk, grid, need_exit=True):
    room = R[rid]
    good = []
    for vals in itertools.product(*grid.values()):
        p = dict(zip(grid.keys(), vals))
        s = room.make_sim()
        try:
            T.run(s, mk(**p), 60)
        except Exception:
            pass
        got = len(s.gems) > 0 and all(g[2] for g in s.gems)
        if got and not s.dead and (s.exited or not need_exit):
            good.append(p)
    return good


# --- GEMA #1: Sala 01 (Calzada de Obsidiana, Zona A) — G at (16.5, 14.5) ---
def g01(jx):
    def sc(s):
        # Ruta normal hasta el mirador superior (25..29, y=13)
        yield from run_to(s, 3.0, 1)
        yield from wavedash(s, 1, 0.12, 0.45)
        yield from dash_skull(s, 12.5, 5.5, 1, 2.8)
        yield from dash_skull(s, 17.5, 7.5, 1, 3.0)
        yield from dash_skull(s, 22.5, 5.5, 1, 3.0)
        yield from T.dash(s, 1, 1, 1)
        yield from steer(s, 26.2, lambda q: gnd(q) and feet(q) > 4.5)
        yield from T.jump(s, 1, 0.50)
        yield from steer(s, 28.0, lambda q: gnd(q) and feet(q) > 7.5)
        yield from T.wait(s, 0.04)
        yield from run_to(s, 29.8, 1)
        yield from T.jump(s, 1, 0.35)
        yield from T.until(s, lambda q: q.x >= 30.3 and q.vy <= 6.0, 1, 0, 1.5)
        yield from wall_bounce(s, 1, 0.06, 0.55)
        yield from steer(s, 26.8, lambda q: gnd(q) and feet(q) > 12.5)
        yield from T.wait(s, 0.04)
        # DESVÍO EXPERTO GEMA #1: salto a D (21..23, y=12) -> salto hacia Gema #1 (19.5, 13.5) -> dash ↗ de regreso al mirador!
        yield from jump_at(s, 25.0, -1, 0.35)
        yield from steer(s, 22.0, lambda q: gnd(q) and feet(q) > 11.5)
        yield from T.jump(s, -1, 0.45)
        yield from T.until(s, lambda q: q.x <= jx, -1, 0, 2.0)
        yield from T.dash(s, 1, 1, 1)                # tras coger GEMA #1, dash ↗ de regreso al mirador!
        yield from steer(s, 27.5, lambda q: gnd(q) and feet(q) > 12.5)
        yield from T.wait(s, 0.06)
        # Continuar salida normal con portales + K4/K5
        yield from T.fire(s, "blue", 29.5, 2.95)
        yield from T.fire(s, "orange", 37.0, 17.05)
        yield from T.until(s, lambda q: q.orbs[0].y < 7.5, 0, 0, 4.0)
        yield from run_to(s, 30.2, 1)
        yield from T.until(s, lambda q: q.y < 7.6, 0, 0, 2.0)
        yield from steer(s, 29.5, lambda q: q.teleports >= 1, 3.0)
        yield from T.until(s, lambda q: q.y <= 9.5, 1, 0, 2.5)
        yield from dash_skull(s, 39.5, 7.5, 1, 2.8)
        yield from dash_skull(s, 42.5, 5.5, 1, 2.8)
        yield from land(s, 1)
        yield from run_to(s, 49.0, 1)
    return sc


# --- GEMA #2: Sala 03 (Foso del Impulso, Zona A) — G at (24.5, 15.5) ---
def g03(dx):
    def sc(s):
        # Subir andamios y ejecutar Fling 1
        yield from jump_at(s, 3.0, 1, 0.50)
        yield from steer(s, 3.8, lambda q: gnd(q) and feet(q) > 5.5)
        yield from T.wait(s, 0.04)
        yield from jump_at(s, 4.8, 1, 0.50)
        yield from steer(s, 7.2, lambda q: gnd(q) and feet(q) > 8.5)
        yield from T.wait(s, 0.04)
        yield from jump_at(s, 6.2, -1, 0.50)
        yield from steer(s, 4.0, lambda q: gnd(q) and feet(q) > 11.5)
        yield from T.wait(s, 0.04)
        yield from jump_at(s, 5.0, 1, 0.50)
        yield from steer(s, 7.5, lambda q: gnd(q) and feet(q) > 14.5)
        yield from T.wait(s, 0.04)
        yield from T.fire(s, "blue", 9.0, 2.95)
        yield from T.fire(s, "orange", 1.95, 15.0)
        yield from run_to(s, 10.6, 1)
        yield from T.until(s, lambda q: q.y < 8.6, 0, 0, 2.5)
        yield from steer(s, 9.0, lambda q: q.teleports >= 1, 3.0)
        yield from dash_skull(s, 15.5, 12.5, 1, 3.0)
        yield from dash_skull(s, 19.5, 11.5, 1, 3.0)
        yield from dash_skull(s, 24.5, 10.5, 1, 3.0)  # K3 -> recarga dash!
        # DESVÍO EXPERTO GEMA #2: esperar 0.04s hasta alinear x=26.5 y hacer dash ↑ directo por Gema #2 (26.5, 14.5) cayendo en D!
        yield from T.until(s, lambda q: q.x >= 26.3, 1, 0, 1.0)
        yield from T.dash(s, dx, 1, 1)
        yield from steer(s, 30.2, lambda q: gnd(q) and feet(q) > 8.5)
        yield from T.fire(s, "orange", 41.0, 19.05)
        yield from T.jump(s, 1, 0.25)
        yield from T.until(s, lambda q: q.x >= 33.4, 1, 0, 2.0)
        yield from T.fire(s, "blue", 34.5, 2.95)
        yield from steer(s, 34.5, lambda q: q.teleports >= 2, 3.0)
        yield from T.until(s, lambda q: q.y <= 9.5, 0, 0, 2.5)
        yield from dash_skull(s, 41.5, 7.5, 1, 2.8)
        yield from T.dash(s, 1, 0, 1)
        yield from land(s, 1)
        yield from run_to(s, 49.0, 1)
    return sc


# --- GEMA #3: Sala 05 (Bastión de Acceso, Zona A) — G at (15.5, 19.5) ---
def g05(wait_after):
    def sc(s):
        # Ruta normal hasta mirador alto (29..33, y=17)
        yield from run_to(s, 2.6, 1)
        yield from T.until(s, lambda q: q.orbs[0].y < 5.2, 0, 0, 4.0)
        yield from wavedash(s, 1, 0.12, 0.45)
        yield from dash_skull(s, 11.5, 5.5, 1, 2.8)
        yield from dash_skull(s, 16.5, 7.5, 1, 3.0)
        yield from dash_skull(s, 21.5, 5.5, 1, 3.0)
        yield from T.dash(s, 1, 0, 1)
        yield from steer(s, 34.0, gnd)
        yield from run_to(s, 37.8, 1)
        yield from T.jump(s, 1, 0.35)
        yield from T.until(s, lambda q: q.x >= 38.4 and q.vy <= 4.0, 1, 0, 1.5)
        yield from wall_bounce(s, 1, 0.06, 0.55)
        yield from steer(s, 33.8, lambda q: gnd(q) and feet(q) > 9.5)
        yield from T.wait(s, 0.04)
        yield from run_to(s, 30.2, -1)
        yield from T.jump(s, -1, 0.45)
        yield from T.until(s, lambda q: q.x <= 27.6, -1, 0, 1.5)
        yield from wall_bounce(s, -1, 0.06, 0.55)
        yield from steer(s, 31.2, lambda q: gnd(q) and feet(q) > 16.5)
        yield from T.wait(s, 0.04)
        # DESVÍO EXPERTO GEMA #3: cruzar a D (21..24, y=17) -> salto por Gema #3 (17.5, 19.5) -> dash → de vuelta a mirador!
        yield from jump_at(s, 29.0, -1, 0.50)
        yield from T.until(s, lambda q: q.x <= 25.8, -1, 0, 2.0)
        yield from T.dash(s, -1, 0, -1)
        yield from steer(s, 22.0, lambda q: gnd(q) and feet(q) > 16.5)  # D (y=17)
        yield from T.jump(s, -1, 0.50)
        yield from T.until(s, lambda q: q.x <= 17.7, -1, 0, 2.0)        # recoge GEMA #3 (17.5, 19.5) en pleno salto!
        yield from T.dash(s, 1, 0, 1)                                   # dash → de vuelta al techo (cols 19..23, y=15)!
        yield from steer(s, 22.0, lambda q: gnd(q) and feet(q) > 14.5)  # aterriza seguro en techo sólido (y=15)!
        yield from T.wait(s, wait_after)
        yield from jump_at(s, 23.0, 1, 0.50)
        yield from T.until(s, lambda q: q.x >= 26.2, 1, 0, 2.0)
        yield from T.dash(s, 1, 1, 1)
        yield from steer(s, 31.2, lambda q: gnd(q) and feet(q) > 16.5)  # de vuelta en mirador (y=17)!
        yield from T.wait(s, 0.04)
        # Continuar fling vertical normal hacia T:34
        yield from T.fire(s, "blue", 30.0, 2.95)
        yield from T.fire(s, "orange", 36.5, 12.95)
        yield from wait_conduit_off(s, 0, 0.65)
        yield from run_to(s, 28.4, -1)
        yield from T.until(s, lambda q: q.y < 9.5, 0, 0, 2.5)
        yield from steer(s, 30.0, lambda q: q.teleports >= 1, 3.0)
        yield from T.until(s, lambda q: q.y >= 18.8, -1, 0, 2.0)
        yield from dash_skull(s, 35.5, 20.5, 0, 3.2, -1)
        yield from dash_skull(s, 34.5, 24.5, 0, 3.2, 0)
        yield from T.dash(s, 0, 1, 0)
        yield from T.until(s, lambda q: q.y > 28.2, 0, 0, 2.5)
    return sc


# --- GEMA #4: Sala 07 (Espiral de los Cráneos, Zona B) — G at (27.5, 29.5) ---
def g07(wx):
    def sc(s):
        # Tramo 1 + Fling vertical
        yield from run_to(s, 12.2, 1)
        yield from T.jump(s, 1, 0.45)
        yield from dash_skull(s, 15.5, 4.5, 1, 3.2, 1)
        yield from dash_skull(s, 19.5, 7.5, 1, 3.4, 1)
        yield from dash_skull(s, 23.5, 10.5, 1, 3.4, 1)
        yield from T.dash(s, 1, 1, 1)
        yield from steer(s, 29.2, lambda q: gnd(q) and feet(q) > 10.5)
        yield from T.wait(s, 0.04)
        yield from wait_conduit_off(s, 0, 0.70)
        yield from run_to(s, 30.1, 1)
        yield from T.jump(s, 1, 0.45)
        yield from T.until(s, lambda q: q.x >= 30.4 and q.vy <= 5.0, 1, 0, 1.5)
        yield from wall_bounce(s, 1, 0.06, 0.60)
        yield from T.until(s, lambda q: q.y >= 17.5, 1, 0, 1.5)
        yield from T.dash(s, 0, 1, -1)
        yield from steer(s, 27.0, lambda q: gnd(q) and feet(q) > 19.5)
        yield from T.wait(s, 0.06)
        yield from T.fire(s, "blue", 25.5, 1.95)
        yield from T.fire(s, "orange", 7.0, 16.95)
        yield from T.until(s, lambda q: (not q.conduits[0].is_active(q.t + 0.35)) and q.orbs[0].x < 6.5, 0, 0, 6.0)
        yield from run_to(s, 24.4, -1)
        yield from steer(s, 25.5, lambda q: q.teleports >= 1, 3.0)
        # Capturar K4 -> K5 -> aterrizar en puente '=' (14..17, y=26)!
        yield from dash_skull(s, 8.5, 23.5, 0, 3.4, 1)
        yield from dash_skull(s, 11.5, 26.5, 0, 3.4, 1)
        yield from steer(s, 15.5, lambda q: gnd(q) and feet(q) > 25.5)   # puente '=' (y=26)
        yield from T.wait(s, 0.06)
        # DESVÍO EXPERTO GEMA #4: saltar a D (19..21, y=27) -> salto por Gema #4 (25.5, 29.5) -> dash ← de regreso a '='!
        yield from jump_at(s, 16.8, 1, 0.40)
        yield from steer(s, 20.5, lambda q: gnd(q) and feet(q) > 26.5)   # D (y=27)
        yield from T.jump(s, 1, 0.35)
        yield from T.until(s, lambda q: q.x >= wx, 1, 0, 2.0)            # coge GEMA #4 (25.5, 29.5) en pleno salto!
        yield from T.dash(s, -1, 1, -1)                                  # dash ↖ de vuelta sobre los pinchos hacia '='!
        yield from steer(s, 15.5, lambda q: gnd(q) and feet(q) > 25.5)   # aterriza seguro en '=' (y=26)!
        yield from T.wait(s, 0.06)
        # Desde puente '=' (y=26) esquivar O1 -> salto + dash_skull K6 (10.5, 30.5) -> Wall-Bounce/kick en W (col 13) -> T:10!
        yield from T.until(s, lambda q: q.orbs[0].x < 6.5, 0, 0, 6.0)
        yield from jump_at(s, 14.2, -1, 0.55)
        yield from dash_skull(s, 10.5, 30.5, -1, 3.6, 1)
        yield from T.dash(s, 1, 1, 1)                # hacia muro W (col 13) junto a T:10!
        yield from T.until(s, lambda q: touching(q) or q.y > 36.2, 1, 0, 1.5)
        if s.y <= 36.2:
            yield from T.jump(s, -1, 0.55)           # wall-jump final por T:10!
            yield from steer(s, 11.0, lambda q: q.y > 36.2, 2.5)
    return sc


# --- GEMA #5: Sala 09 (Torreón de la Vista Táctica, Zona B) — G at (4.5, 30.5) ---
def g09(wb_t):
    def sc(s):
        # Fling 1 hasta puente central Checkpoint (12..20, y=20)
        yield from jump_at(s, 28.2, -1, 0.45)
        yield from steer(s, 24.5, lambda q: gnd(q) and feet(q) > 5.5)
        yield from T.jump(s, 1, 0.45)
        yield from steer(s, 29.5, lambda q: gnd(q) and feet(q) > 7.5)
        yield from T.wait(s, 0.04)
        yield from wait_conduit_off(s, 0, 0.65)
        yield from run_to(s, 30.2, 1)
        yield from T.jump(s, 1, 0.40)
        yield from T.until(s, lambda q: q.x >= 30.4 and q.vy <= 5.0, 1, 0, 1.5)
        yield from wall_bounce(s, 1, 0.06, 0.60)
        yield from steer(s, 26.5, lambda q: gnd(q) and feet(q) > 14.5)
        yield from T.wait(s, 0.06)
        yield from T.fire(s, "blue", 21.2, 1.95)
        yield from T.fire(s, "orange", 7.0, 12.95)
        yield from run_to(s, 23.4, -1)
        yield from steer(s, 21.2, lambda q: q.teleports >= 1, 3.0)
        yield from dash_skull(s, 9.5, 20.5, 0, 3.4, 1)
        yield from T.dash(s, 1, 0, 1)
        yield from steer(s, 15.5, lambda q: gnd(q) and feet(q) > 19.5)
        yield from T.wait(s, 0.06)
        # DESVÍO EXPERTO GEMA #5: saltar al oeste desde puente central -> dash ↖ a D (4..6, y=25) -> Wall-Bounce en W (col 2) por Gema #5 (4.5, 30.5) -> volver a puente central!
        yield from T.until(s, lambda q: q.orbs[0].x > 16.5, 0, 0, 5.0)
        yield from jump_at(s, 12.4, -1, 0.55)
        yield from T.until(s, lambda q: q.x <= 9.2, -1, 0, 2.0)
        yield from T.dash(s, -1, 1, -1)
        yield from steer(s, 5.2, lambda q: gnd(q) and feet(q) > 24.5)    # D (y=25)
        yield from T.jump(s, -1, 0.35)
        yield from T.until(s, lambda q: touching(q), -1, 0, 1.5)
        yield from wall_bounce(s, -1, wb_t, 0.55)    # atraviesa GEMA #5 (4.5, 30.5) y vuela sobre los pinchos!
        yield from steer(s, 15.5, lambda q: gnd(q) and feet(q) > 19.5)   # cae seguro al puente central!
        yield from T.wait(s, 0.06)
        # Continuar Fling 2 normal hacia T:16
        yield from T.until(s, lambda q: q.orbs[0].x < 15.0, 0, 0, 4.0)
        yield from jump_at(s, 18.8, 1, 0.45)
        yield from steer(s, 21.5, lambda q: gnd(q) and feet(q) > 22.5)
        yield from T.wait(s, 0.06)
        yield from T.fire(s, "orange", 28.0, 21.95)
        yield from T.until(s, lambda q: (not q.conduits[1].is_active(q.t + 1.15)) and (not q.conduits[1].is_active(q.t + 1.45)) and q.orbs[1].pos_at(q.t + 2.25)[0] < 13.5, 0, 0, 6.0)
        yield from run_to(s, 24.4, 1)
        yield from T.until(s, lambda q: q.y < 19.5, -1, 0, 2.0)
        yield from T.dash(s, -1, 0, -1)
        yield from steer(s, 21.2, lambda q: q.teleports >= 2, 3.0)
        yield from dash_skull(s, 25.5, 28.5, -1, 3.5, -1)
        yield from dash_skull(s, 21.5, 30.5, -1, 3.5, -1)
        yield from dash_skull(s, 17.5, 31.5, -1, 3.5, 0)
        yield from T.dash(s, 0, 1, 0)
        yield from steer(s, 17.0, lambda q: q.y > 36.2, 2.5)
    return sc


# --- GEMA #6: Sala 10 (Aguja de la Bóveda, Zona B) — G at (32.5, 28.5) ---
def g10(dx_dash):
    def sc(s):
        # Ruta normal hasta mirador alto (24..28, y=23)
        yield from run_to(s, 21.2, 1)
        yield from T.until(s, lambda q: (not q.conduits[0].is_active(q.t + 0.55)) and (not q.conduits[1].is_active(q.t + 1.05)), 0, 0, 5.0)
        yield from T.jump(s, 1, 0.45)
        yield from dash_skull(s, 24.5, 4.5, 1, 3.3, 1)
        yield from dash_skull(s, 27.5, 7.5, 0, 3.4, -1)
        yield from dash_skull(s, 26.5, 10.5, 0, 3.4, 1)
        yield from dash_skull(s, 28.5, 12.5, 0, 3.4, 1)
        yield from T.dash(s, 1, 1, 1)
        yield from steer(s, 32.0, lambda q: gnd(q) and feet(q) > 14.5)
        yield from T.wait(s, 0.04)
        yield from run_to(s, 34.0, 1)
        yield from T.jump(s, 1, 0.35)
        yield from T.until(s, lambda q: q.x >= 34.4 and q.vy <= 5.0, 1, 0, 1.5)
        yield from wall_bounce(s, 1, 0.06, 0.55)
        yield from steer(s, 26.5, lambda q: gnd(q) and feet(q) > 22.5)   # mirador alto (y=23)
        yield from T.wait(s, 0.06)
        # DESVÍO EXPERTO GEMA #6: frenar en x=27.2, salto + dash ↑ limpio sobre D alta (28..30, y=27) -> Gema #6 (32.5, 27.5)!
        yield from run_to(s, 27.2, 1)
        yield from T.hold(s, 0, 0, 0.14)             # frena inercia horizontal antes de saltar vertical
        yield from T.jump(s, 0, 0.55)
        yield from T.until(s, lambda q: q.vy <= 1.5, 0, 0, 1.5)
        yield from T.dash(s, 0, 1, 1)                # sube vertical sobre el borde izquierdo de D (y > 28)
        yield from T.until(s, lambda q: not q.dashing, 1, 0, 1.0)
        yield from steer(s, 29.5, lambda q: gnd(q) and feet(q) > 26.5)   # D alta (y=27)
        yield from T.jump(s, 1, 0.12)
        yield from T.until(s, lambda q: q.x >= dx_dash, 1, 0, 1.5)       # coge GEMA #6 (32.5, 27.5) en salto corto!
        yield from T.dash(s, -1, 0, -1)              # dash ← de vuelta limpio al borde derecho del mirador (lejos de K5)!
        yield from steer(s, 28.4, lambda q: gnd(q) and feet(q) > 22.5 and feet(q) < 24.0)  # regresa al mirador (y=23)!
        yield from T.wait(s, 0.06)
        # Continuar cañón portal hacia L:10
        yield from T.fire(s, "blue", 22.0, 14.95)
        yield from T.fire(s, "orange", 35.05, 25.0)
        yield from T.until(s, lambda q: all(not q.conduits[2].is_active(q.t + dt) for dt in (1.3, 1.6, 1.9)) and q.orbs[0].y > 23.5, 0, 0, 7.0)
        yield from run_to(s, 23.4, -1)
        yield from steer(s, 22.0, lambda q: q.teleports >= 1, 3.0)
        yield from dash_skull(s, 26.5, 24.5, -1, 3.5, -1)
        yield from dash_skull(s, 20.5, 22.5, -1, 3.5, -1)
        yield from T.dash(s, -1, 1, -1)
        yield from steer(s, 13.2, lambda q: gnd(q) and feet(q) > 21.5)
        yield from T.jump(s, -1, 0.45)
        yield from T.until(s, lambda q: q.x <= 9.2, -1, 0, 2.0)
        yield from T.dash(s, -1, 0, -1)
        yield from land(s, -1)
        yield from run_to(s, -1.0, -1)
    return sc


# --- GEMA #7: Sala 11 (Puente del Acelerador, Zona C) — G at (24.5, 19.5) ---
def g11(wb_t):
    def sc(s):
        # Tramo 1 + Cañón Portal hasta Checkpoint central (20..25, y=10)
        yield from run_to(s, 56.5, -1)
        yield from T.until(s, lambda q: q.orbs[0].y < 7.0, 0, 0, 4.0)
        yield from wavedash(s, -1, 0.12, 0.45)
        yield from dash_skull(s, 49.5, 6.5, -1, 3.3, -1)
        yield from dash_skull(s, 45.5, 7.5, -1, 3.3, -1)
        yield from dash_skull(s, 41.5, 6.5, -1, 3.3, -1)
        yield from dash_skull(s, 37.5, 7.5, -1, 3.3, -1)
        yield from steer(s, 35.5, lambda q: gnd(q) and feet(q) > 5.5)
        yield from T.wait(s, 0.04)
        yield from jump_at(s, 36.2, 1, 0.50)
        yield from steer(s, 36.5, lambda q: gnd(q) and feet(q) > 8.5)
        yield from T.wait(s, 0.04)
        yield from jump_at(s, 35.4, -1, 0.50)
        yield from steer(s, 32.8, lambda q: gnd(q) and feet(q) > 11.5)
        yield from T.wait(s, 0.06)
        yield from T.fire(s, "blue", 32.0, 2.95)
        yield from T.fire(s, "orange", 39.05, 16.0)
        yield from T.until(s, lambda q: all(not q.conduits[0].is_active(q.t + dt) for dt in (0.7, 1.0, 1.3, 1.6)), 0, 0, 5.0)
        yield from run_to(s, 30.4, -1)
        yield from steer(s, 32.0, lambda q: q.teleports >= 1, 3.0)
        yield from T.until(s, lambda q: q.x <= 32.0, -1, 0, 2.0)
        yield from T.dash(s, -1, 0, -1)
        yield from steer(s, 22.5, lambda q: gnd(q) and feet(q) > 9.5)    # Checkpoint (y=10)
        yield from T.wait(s, 0.06)
        # DESVÍO EXPERTO GEMA #7: Wall-Bounce en cara este de W (col 20 -> x=21.0) -> D (22..24, y=15) -> dash ↗ por Gema #7 (24.5, 17.5) -> volver al Checkpoint!
        yield from run_to(s, 22.2, -1)
        yield from T.jump(s, -1, 0.45)
        yield from T.until(s, lambda q: touching(q), -1, 0, 1.5)
        yield from wall_bounce(s, -1, wb_t, 0.55)
        yield from steer(s, 23.0, lambda q: gnd(q) and feet(q) > 14.5)   # D (y=15)
        yield from T.jump(s, 1, 0.35)
        yield from T.dash(s, 1, 1, -1)               # recoge GEMA #7 (24.5, 17.5)!
        yield from steer(s, 22.5, lambda q: gnd(q) and feet(q) > 9.5 and feet(q) < 11.0)  # regresa al Checkpoint!
        yield from T.wait(s, 0.06)
        # Continuar Tramo 2 normal hacia L:21
        yield from T.until(s, lambda q: q.orbs[1].y > 11.5 and all(not q.conduits[1].is_active(q.t + dt) for dt in (0.7, 1.0, 1.3, 1.6)), 0, 0, 6.0)
        yield from jump_at(s, 20.2, -1, 0.35)
        yield from steer(s, 17.2, lambda q: gnd(q) and feet(q) > 9.5)
        yield from T.jump(s, -1, 0.40)
        yield from steer(s, 13.0, lambda q: gnd(q) and feet(q) > 10.5)
        yield from T.fire(s, "orange", 7.0, 21.05)
        yield from T.jump(s, -1, 0.25)
        yield from T.until(s, lambda q: q.x <= 11.4, -1, 0, 2.0)
        yield from T.fire(s, "blue", 12.5, 2.95)
        yield from steer(s, 12.5, lambda q: q.teleports >= 2, 3.0)
        yield from T.until(s, lambda q: q.y <= 12.0, 0, 0, 2.5)
        yield from dash_skull(s, 7.5, 9.5, 0, 3.3, -1)
        yield from dash_skull(s, 6.5, 5.5, 0, 3.3, -1)
        yield from T.dash(s, -1, 0, -1)
        yield from land(s, -1)
        yield from run_to(s, -1.0, -1)
    return sc


# --- GEMA #8: Sala 13 (Crisol de los Portales, Zona C) — G at (36.5, 25.5) ---
def g13(jx):
    def sc(s):
        # Fling 1 + chimenea central hasta mirador alto (25..29, y=23)
        yield from steer(s, 42.5, lambda q: gnd(q) and feet(q) > 20.5)
        yield from T.wait(s, 0.06)
        yield from T.fire(s, "blue", 48.5, 2.95)
        yield from T.fire(s, "orange", 53.05, 17.0)
        yield from T.until(s, lambda q: all(not q.conduits[0].is_active(q.t + dt) for dt in (1.1, 1.4, 1.7)), 0, 0, 5.0)
        yield from run_to(s, 46.2, 1)
        yield from steer(s, 48.5, lambda q: q.teleports >= 1, 3.0)
        yield from dash_skull(s, 43.5, 15.5, -1, 3.5, -1)
        yield from dash_skull(s, 39.5, 15.5, -1, 3.5, -1)
        yield from dash_skull(s, 35.5, 15.5, -1, 3.5, -1)
        yield from T.dash(s, -1, 1, -1)
        yield from steer(s, 27.0, lambda q: gnd(q) and feet(q) > 12.5)
        yield from T.wait(s, 0.06)
        yield from T.until(s, lambda q: q.orbs[0].pos_at(q.t + 0.75)[0] < 26.5, 0, 0, 5.0)
        yield from jump_at(s, 25.5, -1, 0.45)
        yield from climb(s, -1, lambda q: feet(q) > 22.6)
        yield from steer(s, 27.5, lambda q: gnd(q) and feet(q) > 22.5)   # mirador alto (y=23)
        yield from T.wait(s, 0.06)
        # DESVÍO EXPERTO GEMA #8: saltar a D (32..33, y=24) -> salto por Gema #8 (36.5, 25.5) sobre pinchos -> dash ↖ de regreso al mirador!
        yield from jump_at(s, 29.0, 1, 0.45)
        yield from steer(s, 32.8, lambda q: gnd(q) and feet(q) > 23.5)   # D (y=24)
        yield from T.jump(s, 1, 0.45)
        yield from T.until(s, lambda q: q.x >= jx, 1, 0, 2.0)
        yield from T.dash(s, -1, 1, -1)              # tras coger GEMA #8 (36.5, 25.5), dash ↖ de vuelta sobre el abismo!
        yield from steer(s, 27.5, lambda q: gnd(q) and feet(q) > 22.5)   # regresa al mirador alto (y=23)!
        yield from T.wait(s, 0.06)
        # Continuar Fling 2 normal hacia L:27
        yield from jump_at(s, 24.4, -1, 0.30)
        yield from steer(s, 20.5, lambda q: gnd(q) and feet(q) > 15.5 and feet(q) < 17.0)
        yield from T.wait(s, 0.06)
        yield from T.fire(s, "blue", 21.5, 2.95)
        yield from T.fire(s, "orange", 24.05, 9.0)
        yield from T.until(s, lambda q: all(q.orbs[1].pos_at(q.t + dt)[1] < 6.8 for dt in (1.45, 1.65, 1.85)) and all(not q.conduits[1].is_active(q.t + dt) for dt in (1.50, 1.75, 2.00)), 0, 0, 9.0)
        yield from run_to(s, 23.2, 1)
        yield from T.until(s, lambda q: q.y < 14.5, 0, 0, 2.0)
        yield from steer(s, 21.5, lambda q: q.teleports >= 2, 3.0)
        yield from dash_skull(s, 18.5, 8.5, -1, 3.5, -1)
        yield from dash_skull(s, 14.5, 7.5, -1, 3.5, -1)
        yield from dash_skull(s, 10.5, 7.5, -1, 3.5, -1)
        yield from steer(s, 7.8, lambda q: gnd(q) and feet(q) > 5.5)
        yield from T.jump(s, -1, 0.35)
        yield from land(s, -1)
        yield from run_to(s, -1.0, -1)
    return sc


# --- GEMA #9: Sala 15 (Bastión de la Sombra, Zona D) — G at (4.5, 30.5) ---
def g15(wb_t):
    def sc(s):
        # Fling 1 hasta puente central Checkpoint (12..19, y=21)
        yield from run_to(s, 18.2, 1)
        yield from T.jump(s, 1, 0.45)
        yield from dash_skull(s, 21.5, 5.5, 1, 3.4, 1)
        yield from dash_skull(s, 25.5, 8.5, 1, 3.4, 1)
        yield from dash_skull(s, 29.5, 11.5, 1, 3.4, 1)
        yield from T.dash(s, 1, 1, 1)
        yield from steer(s, 31.5, lambda q: gnd(q) and feet(q) > 11.5)
        yield from T.wait(s, 0.04)
        yield from wait_conduit_off(s, 0, 0.65)
        yield from run_to(s, 32.1, 1)
        yield from T.jump(s, 1, 0.40)
        yield from T.until(s, lambda q: q.x >= 32.4 and q.vy <= 5.0, 1, 0, 1.5)
        yield from wall_bounce(s, 1, 0.06, 0.55)
        yield from steer(s, 27.5, lambda q: gnd(q) and feet(q) > 16.5)
        yield from T.wait(s, 0.06)
        yield from T.fire(s, "blue", 22.5, 1.95)
        yield from T.fire(s, "orange", 7.0, 13.95)
        yield from run_to(s, 24.4, -1)
        yield from steer(s, 22.5, lambda q: q.teleports >= 1, 3.0)
        yield from dash_skull(s, 9.5, 20.5, 0, 3.5, 1)
        yield from T.dash(s, 1, 1, 1)
        yield from T.until(s, lambda q: not q.dashing, 1, 0, 1.0)
        yield from steer(s, 15.5, lambda q: gnd(q) and feet(q) > 20.5)   # puente central (y=21)
        yield from T.wait(s, 0.06)
        # DESVÍO EXPERTO GEMA #9: saltar al oeste -> dash ↖ a D (5..7, y=25) -> Wall-Bounce en W (col 2) por Gema #9 (4.5, 30.5) -> volver al puente central!
        yield from T.until(s, lambda q: q.orbs[0].x > 16.5 and all(q.orbs[1].pos_at(q.t + dt)[0] > 14.0 for dt in (1.7, 2.0, 2.3, 2.6)), 0, 0, 8.0)
        yield from jump_at(s, 12.2, -1, 0.55)
        yield from T.until(s, lambda q: q.x <= 9.2, -1, 0, 2.0)
        yield from T.dash(s, -1, 1, -1)
        yield from steer(s, 6.0, lambda q: gnd(q) and feet(q) > 24.5)    # D (y=25)
        yield from T.jump(s, -1, 0.35)
        yield from T.until(s, lambda q: touching(q), -1, 0, 1.5)
        yield from wall_bounce(s, -1, wb_t, 0.55)    # atraviesa GEMA #9 (4.5, 30.5) y vuela sobre los pinchos!
        yield from steer(s, 15.5, lambda q: gnd(q) and feet(q) > 20.5)   # regresa seguro al puente central!
        yield from T.wait(s, 0.06)
        # Continuar Fling 2 normal hacia T:18
        yield from T.until(s, lambda q: q.orbs[0].x < 15.5, 0, 0, 4.0)
        yield from jump_at(s, 18.2, 1, 0.45)
        yield from steer(s, 20.5, lambda q: gnd(q) and feet(q) > 23.5)
        yield from T.wait(s, 0.06)
        yield from T.fire(s, "orange", 30.0, 21.95)
        yield from T.until(s, lambda q: all(not q.conduits[1].is_active(q.t + dt) for dt in (1.0, 1.3, 1.6)) and q.orbs[1].pos_at(q.t + 2.2)[0] < 15.5, 0, 0, 6.0)
        yield from run_to(s, 23.2, 1)
        yield from steer(s, 22.5, lambda q: q.teleports >= 2, 3.0)
        yield from dash_skull(s, 27.5, 29.5, -1, 3.5, -1)
        yield from dash_skull(s, 23.5, 31.5, -1, 3.5, -1)
        yield from dash_skull(s, 19.5, 33.5, -1, 3.5, 0)
        yield from T.dash(s, 0, 1, 0)
        yield from steer(s, 18.8, lambda q: q.y > 38.2, 2.5)
    return sc


# --- GEMA #10: Sala 17 (Santuario de la Precisión, Zona D) — G at (31.5, 21.5) ---
def g17(wb_t):
    def sc(s):
        # Tramo 1 + Fling 1 hasta Checkpoint central (29..34, y=12)
        yield from run_to(s, 3.0, 1)
        yield from T.until(s, lambda q: q.orbs[0].pos_at(q.t + 0.65)[1] > 10.2 and (not q.conduits[0].is_active(q.t + 0.90)) and (not q.conduits[0].is_active(q.t + 1.20)), 0, 0, 6.0)
        yield from wavedash(s, 1, 0.12, 0.45)
        yield from dash_skull(s, 11.5, 8.5, 1, 3.4, 1)
        yield from dash_skull(s, 15.5, 9.5, 1, 3.4, 1)
        yield from dash_skull(s, 19.5, 8.5, 1, 3.4, 1)
        yield from T.dash(s, 1, 1, 1)
        yield from steer(s, 23.5, lambda q: gnd(q) and feet(q) > 9.5)
        yield from T.wait(s, 0.04)
        yield from run_to(s, 24.2, 1)
        yield from T.jump(s, 1, 0.35)
        yield from T.until(s, lambda q: q.x >= 24.4 and q.vy <= 5.0, 1, 0, 1.5)
        yield from wall_bounce(s, 1, 0.06, 0.50)
        yield from steer(s, 22.5, lambda q: gnd(q) and feet(q) > 14.5)
        yield from T.wait(s, 0.06)
        yield from T.fire(s, "blue", 22.0, 2.95)
        yield from T.fire(s, "orange", 19.95, 17.0)
        yield from run_to(s, 20.4, -1)
        yield from T.until(s, lambda q: q.y < 9.5, 0, 0, 2.0)
        yield from steer(s, 22.0, lambda q: q.teleports >= 1, 3.0)
        yield from T.until(s, lambda q: q.x >= 25.5, 1, 0, 2.0)
        yield from T.dash(s, 1, 0, 1)
        yield from steer(s, 31.5, lambda q: gnd(q) and feet(q) > 11.5)   # Checkpoint (y=12)
        yield from T.wait(s, 0.06)
        # DESVÍO EXPERTO GEMA #10: Wall-Bounce en W derecho (col 34) -> D alta (29..31, y=18) -> salto + dash ↑ por Gema #10 (30.5, 21.5) -> regreso al Checkpoint!
        yield from run_to(s, 32.8, 1)
        yield from T.jump(s, 1, 0.45)
        yield from T.until(s, lambda q: touching(q), 1, 0, 1.5)
        yield from wall_bounce(s, 1, wb_t, 0.55)
        yield from steer(s, 30.6, lambda q: gnd(q) and feet(q) > 17.5)   # D alta (y=18)
        yield from T.jump(s, 1, 0.45)
        yield from T.until(s, lambda q: q.y >= 20.2, 0, 0, 1.5)
        yield from T.dash(s, 0, 1, 0)                # coge la 10.ª GEMA (30.5, 21.5)!
        yield from steer(s, 31.5, lambda q: gnd(q) and feet(q) > 11.5 and feet(q) < 13.0)  # regresa seguro al Checkpoint!
        yield from T.wait(s, 0.06)
        # Continuar Tramo 2 normal hacia R:20
        yield from T.until(s, lambda q: all(q.orbs[1].pos_at(q.t + dt)[1] < 11.2 for dt in (0.75, 0.95, 1.15)) and all(not q.conduits[1].is_active(q.t + dt) for dt in (1.0, 1.3, 1.6)), 0, 0, 7.0)
        yield from jump_at(s, 33.8, 1, 0.35)
        yield from steer(s, 37.2, lambda q: gnd(q) and feet(q) > 11.5)
        yield from T.jump(s, 1, 0.40)
        yield from steer(s, 41.2, lambda q: gnd(q) and feet(q) > 11.5)
        yield from T.fire(s, "orange", 47.5, 23.05)
        yield from T.jump(s, 1, 0.25)
        yield from T.until(s, lambda q: q.x >= 43.2, 1, 0, 2.0)
        yield from T.fire(s, "blue", 42.5, 2.95)
        yield from steer(s, 42.5, lambda q: q.teleports >= 2, 3.0)
        yield from T.until(s, lambda q: q.y <= 15.0, 0, 0, 2.5)
        yield from dash_skull(s, 47.5, 12.5, 0, 3.4, 1)
        yield from dash_skull(s, 48.5, 8.5, 0, 3.4, 1)
        yield from dash_skull(s, 49.5, 6.5, 0, 3.4, 1)
        yield from T.dash(s, 1, 1, 1)
        yield from land(s, 1)
        yield from run_to(s, 57.0, 1)
    return sc


TESTS = [
    ("01", "Gema #1  (Zona A)", g01, {"jx": [19.2, 19.5, 19.8]}),
    ("03", "Gema #2  (Zona A)", g03, {"dx": [0, 1]}),
    ("05", "Gema #3  (Zona A)", g05, {"wait_after": [0.04, 0.08, 0.12]}),
    ("07", "Gema #4  (Zona B)", g07, {"wx": [25.2, 25.5, 25.8]}),
    ("09", "Gema #5  (Zona B)", g09, {"wb_t": [0.04, 0.06, 0.08]}),
    ("10", "Gema #6  (Zona B)", g10, {"dx_dash": [32.2, 32.5, 32.8]}),
    ("11", "Gema #7  (Zona C)", g11, {"wb_t": [0.04, 0.06, 0.08]}),
    ("13", "Gema #8  (Zona C)", g13, {"jx": [35.2, 35.5, 35.8]}),
    ("15", "Gema #9  (Zona D)", g15, {"wb_t": [0.04, 0.06, 0.08]}),
    ("17", "Gema #10 (Zona D)", g17, {"wb_t": [0.04, 0.06, 0.08]}),
]

if __name__ == "__main__":
    only = sys.argv[1:]
    ok_all = True
    for rid, label, fn, grid in TESTS:
        if only and rid not in only:
            continue
        good = try_grid(rid, fn, grid, need_exit=True)
        status = "OK " if good else "FALLA"
        if not good:
            ok_all = False
        print("%s Sala %s (%s): %d/%d rutas válidas (recogida + salida viva)  ej=%s" % (
            status, rid, label, len(good),
            len(list(itertools.product(*grid.values()))),
            good[:2]
        ))
    print("GEMAS: 10/10 OK" if (ok_all and not only) else ("PARCIAL OK" if ok_all else "HAY GEMAS FALLANDO"))
    sys.exit(0 if ok_all else 1)
