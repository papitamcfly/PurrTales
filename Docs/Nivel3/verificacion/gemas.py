# -*- coding: utf-8 -*-
"""
Verificación de las 10 gemas coleccionables del Nivel 3: La Fortaleza (2 por zona A–E).
Cada gema debe poder recogerse Y el jugador debe llegar vivo a la salida de su sala.
"""
import itertools
import sys
import tas as T
import salas  # noqa: F401
from helpers import (
    gnd, air, touching, rising_done, run_to, jump_at, land, steer,
    climb, kick_up_single, wall_bounce, wavedash, hyperdash, wait_conduit_off,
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
            T.run(s, mk(**p), 50)
        except Exception:
            pass
        got = len(s.gems) > 0 and all(g[2] for g in s.gems)
        if got and not s.dead and (s.exited or not need_exit):
            good.append(p)
    return good


# --- GEMA 1: Sala 03 (Cráneos del Puente, Zona A) ---
def g03(dx_k2, dy_k3):
    def sc(s):
        yield from jump_at(s, 4.1, 1, 0.45)
        yield from T.until(s, lambda q: q.x >= 7.6, 1, 0, 2.0)
        yield from T.dash(s, 1, 0, 1)           # K1
        yield from steer(s, 14.2, gnd)
        yield from T.wait(s, 0.06)
        yield from jump_at(s, 15.1, 1, 0.50)
        yield from T.until(s, lambda q: q.x >= dx_k2, 1, 0, 2.0)
        yield from T.dash(s, 1, 0, 1)           # K2 (19.5, 6.5) -> recarga dash!
        yield from T.until(s, lambda q: not q.dashing, -1, 0, 1.0)
        yield from T.dash(s, -1, 1, 1)          # diagonal ↖ recoge GEMA 1 (19.5, 10.5)!
        yield from T.until(s, lambda q: q.y <= dy_k3, 1, 0, 2.5)
        yield from land(s, 1)
        yield from run_to(s, 31, 1)
    return sc


# --- GEMA 2: Sala 06 (Bastión del Puente, Zona A) ---
def g06(jx):
    def sc(s):
        yield from jump_at(s, 4.0, 1, 0.30)
        yield from T.until(s, lambda q: q.x >= 7.0, 1, 0, 2.0)
        yield from T.dash(s, 1, 0, 1)           # K1
        yield from T.until(s, lambda q: q.x >= 11.0, 1, 0, 2.0)
        yield from T.dash(s, 1, 0, 1)           # K2
        yield from steer(s, 18.0, gnd)
        yield from T.wait(s, 0.06)
        yield from T.jump(s, 0, 0.55)
        yield from T.until(s, lambda q: q.vy <= 1.0, 0, 0, 1.5)
        yield from T.dash(s, 0, 1, 0)
        yield from steer(s, 17.5, lambda q: gnd(q) and feet(q) > 6.5)  # '=' fila 11 (y=7)
        yield from T.wait(s, 0.06)
        # Cruza a la izquierda al balcón '=' (5..8, 11)
        yield from jump_at(s, 16.0, -1, 0.50)
        yield from T.until(s, lambda q: q.x <= 13.0, -1, 0, 2.0)
        yield from T.dash(s, -1, 1, -1)         # diagonal ↖ aterriza encima de '=' (5..8, 11)
        yield from steer(s, 6.5, lambda q: gnd(q) and feet(q) > 6.5)
        yield from T.wait(s, 0.06)
        # Sube al balcón alto '=' (4..8, 7, y=11) para recoger GEMA 2 (6.5, 12.5)
        yield from T.jump(s, 0, 0.55)
        yield from T.until(s, lambda q: q.vy <= 1.0, 0, 0, 1.5)
        yield from T.dash(s, 0, 1, 0)
        yield from steer(s, 6.5, lambda q: gnd(q) and feet(q) > 10.5)
        yield from T.wait(s, 0.06)
        # Baja al balcón inferior '=' (5..10, 11, y=7) y salta de regreso por el arco (filas 9..10) a la chimenea
        yield from run_to(s, 9.1, 1)
        yield from steer(s, 9.5, lambda q: gnd(q) and feet(q) > 6.5 and feet(q) < 8.0)
        yield from T.wait(s, 0.06)
        yield from jump_at(s, jx, 1, 0.50)
        yield from T.until(s, lambda q: q.x >= 11.4, 1, 0, 2.0)
        yield from T.dash(s, 1, 0, 1)
        yield from steer(s, 19.5, lambda q: gnd(q) and feet(q) > 2.5)
        yield from T.wait(s, 0.06)
        yield from jump_at(s, 20.5, 1, 0.55)
        yield from climb(s, 1, lambda q: feet(q) > 12.2)
        yield from steer(s, 19.5, lambda q: gnd(q) and feet(q) > 11.5)
        yield from T.wait(s, 0.06)
        yield from T.jump(s, 0, 0.60)
        yield from T.until(s, lambda q: q.vy <= 1.0, 0, 0, 1.5)
        yield from T.dash(s, 0, 1, 0)
        yield from T.until(s, lambda q: q.y > 18.2, 0, 0, 2.0)
    return sc


# --- GEMA 3: Sala 09 (Orbes del Abismo, Zona B) ---
def g09(ox):
    def sc(s):
        yield from run_to(s, 23.8, -1)
        yield from T.until(s, lambda q: q.orbs[0].y > 8.3, 0, 0, 4.0)
        yield from jump_at(s, 23.2, -1, 0.45)
        yield from T.until(s, lambda q: q.x <= 21.2, -1, 0, 2.0)
        yield from T.dash(s, -1, 0, -1)
        yield from steer(s, 15.5, gnd)
        yield from T.wait(s, 0.06)
        # Esperar a que Orbe 3 esté lejos a la derecha (x > ox) para subir a '=' (y=9) y recoger GEMA 3 (15.5, 10.5)
        yield from T.until(s, lambda q: q.orbs[2].x > ox, 0, 0, 5.0)
        yield from T.jump(s, 0, 0.55)
        yield from T.until(s, lambda q: q.y >= 6.4, 0, 0, 1.5)
        yield from T.dash(s, 0, 1, 0)           # toca GEMA 3 y aterriza en '=' (y=9)
        yield from steer(s, 15.5, lambda q: gnd(q) and feet(q) > 8.5)
        yield from T.wait(s, 0.06)
        # Bajar desde '=' hacia la salida izquierda sorteando Orbe 2
        yield from T.until(s, lambda q: q.orbs[1].y < 7.0, 0, 0, 5.0)
        yield from jump_at(s, 14.2, -1, 0.40)
        yield from T.until(s, lambda q: q.x <= 10.5, -1, 0, 2.0)
        yield from T.dash(s, -1, 0, -1)
        yield from land(s, -1)
        yield from run_to(s, -1.0, -1)
    return sc


# --- GEMA 4: Sala 12 (Corredor del Vacío, Zona B) ---
def g12(dy_trigger):
    def sc(s):
        yield from run_to(s, 27.6, -1)
        yield from T.until(s, lambda q: q.orbs[0].y > 8.5, 0, 0, 4.0)
        yield from jump_at(s, 27.2, -1, 0.45)
        yield from T.until(s, lambda q: q.x <= 25.2, -1, 0, 2.0)
        yield from T.dash(s, -1, 0, -1)         # K1
        yield from steer(s, 17.2, gnd)          # isla central (y=4)
        yield from T.wait(s, 0.06)
        # Subir al balcón '=' (16..18, 6, y=10) para recoger GEMA 4 (17.5, 11.5)
        yield from T.jump(s, 0, 0.55)
        yield from T.until(s, lambda q: q.y >= dy_trigger, 0, 0, 1.5)
        yield from T.dash(s, 0, 1, 0)
        yield from steer(s, 17.5, lambda q: gnd(q) and feet(q) > 9.5)
        yield from T.wait(s, 0.06)
        yield from T.jump(s, 0, 0.30)           # toca GEMA 4 (17.5, 11.5)
        yield from steer(s, 17.2, lambda q: gnd(q) and feet(q) > 9.5)
        yield from run_to(s, 15.6, -1)          # camina al borde izquierdo de '=' (16..18) para bajar sin tocar E (12..14)
        yield from steer(s, 16.2, lambda q: gnd(q) and feet(q) < 5.0)
        yield from T.wait(s, 0.06)
        yield from wait_conduit_off(s, 0, 0.25)
        yield from jump_at(s, 15.2, -1, 0.35)
        yield from T.until(s, lambda q: q.x <= 13.4, -1, 0, 2.0)
        yield from T.dash(s, -1, 0, -1)         # K2
        yield from T.until(s, lambda q: not q.dashing, -1, 0, 1.0)
        yield from T.wait(s, 0.06)
        yield from T.dash(s, -1, 0, -1)         # K3
        yield from land(s, -1)
        yield from run_to(s, -1.0, -1)
    return sc


# --- GEMA 5: Sala 15 (Escalera de Cráneos, Zona C) ---
def g15(h_top):
    def sc(s):
        yield from steer(s, 12.0, gnd)
        yield from T.jump(s, -1, 0.55)
        yield from T.until(s, lambda q: q.vy <= 1.0, -1, 0, 1.5)
        yield from T.dash(s, -1, 1, -1)
        yield from steer(s, 9.0, lambda q: gnd(q) and feet(q) > 6.5)
        yield from T.wait(s, 0.06)
        yield from jump_at(s, 9.6, 1, 0.50)
        yield from T.until(s, lambda q: q.x >= 10.6, 1, 0, 1.5)
        yield from T.dash(s, 1, 1, 1)           # K1
        yield from T.until(s, lambda q: not q.dashing, 1, 0, 1.0)
        yield from T.dash(s, 1, 1, 1)
        yield from steer(s, 16.5, lambda q: gnd(q) and feet(q) > 11.5)  # repisa media derecha (y=12)
        yield from T.wait(s, 0.06)
        # Sube directo al balcón superior derecho '=' (15..17, 7, y=17) y recoge GEMA 5 (16.5, 18.5)
        yield from T.jump(s, 0, 0.55)
        yield from T.until(s, lambda q: q.y >= h_top, 0, 0, 1.5)
        yield from T.dash(s, 0, 1, 0)
        yield from steer(s, 16.5, lambda q: gnd(q) and feet(q) > 16.5)
        yield from T.wait(s, 0.06)
        yield from T.jump(s, -1, 0.45)          # salta a la izquierda hacia '=' (7..13, 7)
        yield from steer(s, 12.2, lambda q: gnd(q) and feet(q) > 16.5)
        yield from T.wait(s, 0.06)
        yield from T.jump(s, 0, 0.55)
        yield from T.until(s, lambda q: q.vy <= 1.0, 0, 0, 1.5)
        yield from T.dash(s, 0, 1, 0)
        yield from T.until(s, lambda q: q.y > 24.2, 0, 0, 2.0)
    return sc


# --- GEMA 6: Sala 18 (Anexo de los Orbes, Zona C) ---
def g18(x_dash):
    def sc(s):
        yield from run_to(s, 3.6, 1)
        yield from jump_at(s, 4.1, 1, 0.20)
        yield from T.until(s, lambda q: q.x >= x_dash, 1, 0, 2.0)
        yield from T.dash(s, 1, 0, 0)           # destruye K (9.5, 9.5) y recarga dash!
        yield from T.until(s, lambda q: not q.dashing, -1, 0, 1.0)
        yield from T.dash(s, -1, 1, -1)         # sube a '=' (6..9, 8, y=12) para recoger GEMA 6 (7.5, 13.5)!
        yield from steer(s, 7.5, lambda q: gnd(q) and feet(q) > 11.5)
        yield from T.wait(s, 0.06)
        yield from T.jump(s, 0, 0.25)           # recoge GEMA 6
        yield from steer(s, 8.8, lambda q: gnd(q) and feet(q) > 11.5)
        yield from T.wait(s, 0.06)
        # Ahora espera a que el orbe baje (< 10.5) para cruzar sobre él hacia el tiro derecho!
        yield from T.until(s, lambda q: q.orbs[0].y < 10.5, 0, 0, 5.0)
        yield from jump_at(s, 9.2, 1, 0.25)
        yield from T.until(s, lambda q: q.x >= 12.5, 1, 0, 2.0)
        yield from T.dash(s, 1, 0, 1)           # aterriza seguro en la plataforma (x=14..25, y=8)
        yield from steer(s, 18.5, gnd)
        yield from T.wait(s, 0.06)
        yield from T.jump(s, 0, 0.55)
        yield from T.until(s, lambda q: q.vy <= 1.0, 0, 0, 1.5)
        yield from T.dash(s, 0, 1, 0)
        yield from steer(s, 18.5, lambda q: gnd(q) and feet(q) > 12.5)
        yield from T.wait(s, 0.06)
        yield from T.jump(s, 0, 0.55)
        yield from T.until(s, lambda q: q.vy <= 1.0, 0, 0, 1.5)
        yield from T.dash(s, 0, 1, 0)
        yield from T.until(s, lambda q: q.y > 20.2, 0, 0, 2.0)
    return sc


# --- GEMA 7: Sala 22 (Cañón Gravitatorio, Zona D) ---
def g22(x_d1, x_d2):
    def sc(s):
        yield from run_to(s, 5.5, 1)
        yield from T.hold(s, 0, 0, 0.04)
        yield from T.fire(s, "blue", 9.5, 1.95)
        yield from T.fire(s, "orange", 1.95, 13.5)
        yield from jump_at(s, 5.6, 1, 0.40)
        yield from steer(s, 9.5, lambda q: q.teleports > 0, 4.0)
        yield from T.until(s, lambda q: q.x >= x_d1, 1, 0, 2.5)
        yield from T.dash(s, 1, 1, 1)           # dash ↗ recoge GEMA 7 (14.5, 14.5)!
        yield from T.until(s, lambda q: q.x >= x_d2, 1, 0, 2.0)
        yield from land(s, 1)
        yield from run_to(s, 33.0, 1)
    return sc


# --- GEMA 8: Sala 26 (Galería del Relámpago, Zona D) ---
def g26(x_k3):
    def sc(s):
        yield from jump_at(s, 4.0, 1, 0.30)
        yield from T.until(s, lambda q: q.x >= 6.8, 1, 0, 2.0)
        yield from T.dash(s, 1, 0, 1)           # K1
        yield from T.until(s, lambda q: not q.dashing, 1, 0, 1.0)
        yield from T.wait(s, 0.06)
        yield from T.dash(s, 1, 0, 1)           # K2
        yield from steer(s, 16.5, gnd)
        yield from T.wait(s, 0.06)
        yield from T.until(s, lambda q: q.orbs[0].y > 8.8, 0, 0, 4.0)
        yield from jump_at(s, 17.8, 1, 0.30)
        yield from T.until(s, lambda q: q.x >= x_k3, 1, 0, 2.0)
        yield from T.dash(s, 1, 0, 1)           # K3 (22.5, 5.5) -> recarga dash!
        yield from T.until(s, lambda q: not q.dashing, 1, 0, 1.0)
        yield from T.dash(s, 1, 1, 1)           # sube a '=' (23..25, 9, y=9) y recoge GEMA 8 (24.5, 10.5)!
        yield from steer(s, 24.5, lambda q: gnd(q) and feet(q) > 8.5)
        yield from T.wait(s, 0.06)
        yield from T.jump(s, 1, 0.35)           # recoge GEMA 8 y salta hacia la salida (x=29)
        yield from T.until(s, lambda q: q.x >= 26.8, 1, 0, 2.0)
        yield from T.dash(s, 1, 0, 1)
        yield from land(s, 1)
        yield from run_to(s, 35.0, 1)
    return sc


# --- GEMA 9: Sala 30 (Crisol de Fuego, Zona E) ---
def g30(x_k3):
    def sc(s):
        yield from run_to(s, 3.6, 1)
        yield from wait_conduit_off(s, 0, 0.35)
        yield from jump_at(s, 4.0, 1, 0.30)
        yield from T.until(s, lambda q: q.x >= 6.8, 1, 0, 2.0)
        yield from T.dash(s, 1, 0, 1)           # K1
        yield from T.until(s, lambda q: not q.dashing, 1, 0, 1.0)
        yield from T.wait(s, 0.06)
        yield from T.dash(s, 1, 0, 1)           # K2
        yield from steer(s, 16.5, gnd)
        yield from T.wait(s, 0.06)
        yield from T.until(s, lambda q: (not q.conduits[1].is_active(q.t + 0.70)) and q.orbs[0].y > 9.5, 0, 0, 8.0)
        yield from jump_at(s, 17.8, 1, 0.30)
        yield from T.until(s, lambda q: q.x >= x_k3, 1, 0, 2.0)
        yield from T.dash(s, 1, 0, 1)           # K3 (22.5, 5.5) -> recarga!
        yield from T.until(s, lambda q: not q.dashing, 1, 0, 1.0)
        yield from T.dash(s, 1, 1, 1)           # sube a '=' (23..25, 9, y=9)
        yield from steer(s, 24.5, lambda q: gnd(q) and feet(q) > 8.5)
        yield from T.wait(s, 0.06)
        yield from T.jump(s, 1, 0.35)           # recoge GEMA 9 (24.5, 10.5) y salta hacia la salida
        yield from T.until(s, lambda q: q.x >= 26.8, 1, 0, 2.0)
        yield from T.dash(s, 1, 0, 1)
        yield from land(s, 1)
        yield from run_to(s, 35.0, 1)
    return sc


# --- GEMA 10: Sala 34 (Pasillo de la Maestría, Zona E) ---
def g34(jx):
    def sc(s):
        yield from run_to(s, 27.6, -1)
        yield from wait_conduit_off(s, 0, 0.40)
        yield from jump_at(s, 27.2, -1, 0.35)
        yield from T.until(s, lambda q: q.x <= 25.0, -1, 0, 2.0)
        yield from T.dash(s, -1, 0, -1)         # K1
        yield from steer(s, 16.5, gnd)          # isla central (y=5)
        yield from T.wait(s, 0.06)
        # Sube directo con salto + dash ↑ al balcón '=' (14..18, 9, y=11)
        yield from steer(s, jx, lambda q: abs(q.x - jx) < 0.25)
        yield from T.jump(s, 0, 0.55)
        yield from T.until(s, lambda q: q.vy <= 1.0, 0, 0, 1.5)
        yield from T.dash(s, 0, 1, 0)
        yield from steer(s, 16.5, lambda q: gnd(q) and feet(q) > 10.5)
        yield from T.wait(s, 0.06)
        yield from T.jump(s, 0, 0.30)           # recoge GEMA 10 (16.5, 12.5)!
        yield from steer(s, 16.5, lambda q: gnd(q) and feet(q) > 10.5)
        yield from T.wait(s, 0.06)
        # Salta a la izquierda sobre el orbe hacia K2 y K3
        yield from T.until(s, lambda q: q.orbs[0].y < 10.0, 0, 0, 5.0)
        yield from jump_at(s, 14.3, -1, 0.25)
        yield from T.until(s, lambda q: q.x <= 12.5, -1, 0, 2.0)
        yield from T.dash(s, -1, 0, -1)         # K2 o cruza hacia K3
        yield from T.until(s, lambda q: not q.dashing, -1, 0, 1.0)
        yield from T.wait(s, 0.06)
        yield from T.dash(s, -1, 0, -1)         # K3
        yield from land(s, -1)
        yield from run_to(s, -1.0, -1)
    return sc


TESTS = [
    ("03", g03, {"dx_k2": [17.4, 17.6, 17.8], "dy_k3": [6.5, 7.0]}),
    ("06", g06, {"jx": [9.8, 10.2, 10.5]}),
    ("09", g09, {"ox": [16.8, 17.2, 17.6]}),
    ("12", g12, {"dy_trigger": [6.2, 6.6, 7.0]}),
    ("15", g15, {"h_top": [14.0, 14.5, 15.0]}),
    ("18", g18, {"x_dash": [6.6, 6.8, 7.2, 7.5]}),
    ("22", g22, {"x_d1": [10.0, 10.6, 11.2, 11.8], "x_d2": [21.0]}),
    ("26", g26, {"x_k3": [20.2, 20.5, 20.8]}),
    ("30", g30, {"x_k3": [20.2, 20.5, 20.8]}),
    ("34", g34, {"jx": [17.6, 18.0, 18.3]}),
]


def main():
    ok = 0
    for idx, (rid, fn, grid) in enumerate(TESTS, 1):
        good = try_grid(rid, fn, grid)
        status = "OK " if good else "FALLA"
        if good:
            ok += 1
        print("%s Gema %2d (Sala %s): %d/%d rutas validas -> %s" % (
            status, idx, rid, len(good),
            len(list(itertools.product(*grid.values()))),
            good[:2]
        ))
    print("\nRESUMEN GEMAS: %d/%d verificadas (ida + salida viva)" % (ok, len(TESTS)))
    sys.exit(0 if ok == len(TESTS) else 1)


if __name__ == "__main__":
    main()
