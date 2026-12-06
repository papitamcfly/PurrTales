# -*- coding: utf-8 -*-
"""
Verificación de las 10 gemas coleccionables del Nivel 2: La Torre.
Cada gema debe poder recogerse Y el jugador debe llegar vivo a la salida de la sala.
"""
import itertools
import sys
import tas as T
import salas  # noqa: F401
from salas import (
    gnd, touching, rising_done, run_to, jump_at, land, steer,
    climb, kick_up_single, wall_bounce, wavedash,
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
            T.run(s, mk(**p), 40)
        except Exception:
            pass
        got = len(s.gems) > 0 and all(g[2] for g in s.gems)
        if got and not s.dead and (s.exited or not need_exit):
            good.append(p)
    return good


# --- GEMA 1: Sala 02 (Suelo Quebradizo) ---
def g02(jx, a, dx):
    def sc(s):
        yield from jump_at(s, 5.2, 1, 0.45)
        yield from steer(s, 9.2, gnd)
        yield from jump_at(s, 10.2, 1, 0.55)
        yield from steer(s, 15.2, gnd)
        yield from jump_at(s, jx, 1, 0.6)
        yield from T.wait(s, a)
        yield from T.dash(s, dx, 1, 1)
        yield from steer(s, 20.6, gnd)
        yield from jump_at(s, 21.3, 1, 0.35)
        yield from land(s, 1)
        yield from run_to(s, 29, 1)
    return sc


# --- GEMA 2: Sala 04 (Campanario Bajo) ---
def g04(a):
    def sc(s):
        yield from jump_at(s, 11.4, -1, 0.55)
        yield from steer(s, 7.2, gnd)
        yield from jump_at(s, 6.4, -1, 0.55)
        yield from climb(s, -1, lambda q: feet(q) > 21.3)
        yield from steer(s, 6.0, gnd)
        yield from jump_at(s, 7.4, 1, 0.55)
        yield from steer(s, 12.2, gnd)
        # Desvío hacia el balcón derecho (GEMA 2 en (19, 13), D en fila 15 y=11)
        yield from run_to(s, 14.2, 1)
        yield from steer(s, 18.8, lambda q: gnd(q) and feet(q) > 10.5 and feet(q) < 12.0)
        yield from T.jump(s, 1, 0.55)
        yield from T.wait(s, a)
        yield from T.dash(s, 1, 1, 1)
        yield from kick_up_single(s, 1, lambda q: q.y > 26.2)
    return sc


# --- GEMA 3: Sala 06 (Galería del Foso) ---
def g06(jx, a, dx):
    def sc(s):
        yield from jump_at(s, 4.3, 1, 0.45)
        yield from steer(s, 8.5, gnd)
        yield from jump_at(s, 9.4, 1, 0.04)
        yield from T.until(s, lambda q: q.x >= 11.1, 1, 0, 2.0)
        yield from T.dash(s, 1, 0, -1)      # mata Armadura 1 y frena sobre isla 1
        yield from T.until(s, lambda q: not q.dashing, -1, 0, 1.0)
        yield from steer(s, 12.6, gnd)
        yield from jump_at(s, jx, 1, 0.6)
        yield from T.wait(s, a)
        yield from T.dash(s, dx, 1, 1)      # recoge GEMA 3 (16, 6) y cae en D2
        yield from steer(s, 19.2, gnd)
        yield from run_to(s, 21.1, 1)
        yield from T.until(s, lambda q: q.x >= 21.8, 1, 0, 2.0)
        yield from T.dash(s, 1, 0, 1)       # mata Armadura 2
        yield from T.wait(s, 0.18)
        yield from T.dash(s, 1, 0, 1)
        yield from land(s, 1)
        yield from run_to(s, 33, 1)
    return sc


# --- GEMA 4: Sala 08 (Escalera Rota) ---
def g08(a):
    def sc(s):
        yield from jump_at(s, 12.1, -1, 0.55)
        yield from steer(s, 8.2, lambda q: gnd(q) and feet(q) > 3.5 and q.x < 9.5)
        yield from jump_at(s, 7.2, -1, 0.55)
        yield from steer(s, 3.8, lambda q: gnd(q) and feet(q) > 6.5 and q.x < 4.5)
        yield from jump_at(s, 4.6, 1, 0.55)
        yield from steer(s, 8.2, lambda q: gnd(q) and feet(q) > 9.5 and q.x > 7.3)
        yield from jump_at(s, 9.2, 1, 0.55)
        yield from steer(s, 11.8, lambda q: gnd(q) and feet(q) > 12.5)
        yield from T.hold(s, 0, 0, 0.06)
        yield from T.fire(s, "orange", 3.8, 11.95)
        yield from T.until(s, lambda q: any(ar.alive and abs(ar.x - q.x) < 2.2 for ar in q.armors), 1, 0, 4.0)
        yield from T.dash(s, 1, 0, 1)
        yield from T.wait(s, 0.16)
        yield from steer(s, 15.8, gnd)
        yield from jump_at(s, 16.5, 1, 0.25)
        yield from T.until(s, lambda q: q.x >= 17.8, 1, 0, 2.0)
        yield from T.fire(s, "blue", 19.0, 0.95)
        yield from steer(s, 19.0, lambda q: q.teleports > 0, 4.0)
        yield from T.until(s, lambda q: feet(q) > 21.2, 1, 0, 2.5)
        yield from steer(s, 9.5, gnd)
        # Desvío derecho: D (fila 9) -> dash ↗ a GEMA 4 (19, 6) -> caída directa al portal azul abierto (19, 1) para volver arriba!
        yield from jump_at(s, 11.5, 1, 0.55)
        yield from steer(s, 16.5, gnd)
        yield from jump_at(s, 17.2, 1, 0.55)
        yield from T.wait(s, a)
        yield from T.dash(s, 1, 1, 1)
        yield from steer(s, 19.0, lambda q: q.teleports > 1, 4.5)
        yield from T.until(s, lambda q: feet(q) > 21.2, 1, 0, 2.5)
        yield from steer(s, 9.5, gnd)
        yield from jump_at(s, 8.6, -1, 0.55)
        yield from T.until(s, rising_done, -1)
        yield from T.dash(s, -1, 1, -1)
        yield from steer(s, 6.8, gnd)
        yield from jump_at(s, 6.8, 0, 0.55)
        yield from T.until(s, rising_done, 0)
        yield from T.dash(s, 0, 1, 0)
        yield from T.until(s, lambda q: q.y > 30.2, 0, 0, 2.0)
    return sc


# --- GEMA 5: Sala 09 (Puente de las Almenas) ---
def g09(dx_at):
    def sc(s):
        yield from jump_at(s, 31.0, -1, 0.55)
        yield from steer(s, 28.0, lambda q: gnd(q) and feet(q) > 2.5)
        yield from run_to(s, 27.2, -1)
        yield from wavedash(s, -1, 0.14, 0.55)
        yield from T.until(s, lambda q: q.x <= dx_at, -1, 0, 2.0)
        yield from T.dash(s, -1, 1, -1)     # dash ↖ recargado para coger GEMA 5 (16, 8) bajo el arco
        yield from steer(s, 11.5, lambda q: gnd(q) and feet(q) > 3.5)
        yield from jump_at(s, 10.3, -1, 0.5)
        yield from land(s, -1)
        yield from run_to(s, -1.0, -1)
    return sc


# --- GEMA 6: Sala 12 (Atalaya del Viento) ---
def g12(a):
    def sc(s):
        yield from jump_at(s, 13.8, 1, 0.55)
        yield from T.until(s, rising_done, 1)
        yield from T.dash(s, 1, 1, 1)
        yield from steer(s, 17.0, lambda q: gnd(q) and feet(q) > 5.5)
        yield from jump_at(s, 18.4, 1, 0.45)
        yield from T.until(s, touching, 1, 0, 2.0)
        yield from wall_bounce(s, 1, 0.08, 0.55)
        yield from T.until(s, lambda q: q.x <= 17.6 and feet(q) <= 15.2, -1, 0, 2.0)
        yield from T.dash(s, -1, 0, -1)
        yield from T.until(s, lambda q: not q.dashing and gnd(q), 0, 0, 2.0)
        # Desvío izquierdo al nicho de GEMA 6 (D en fila 12 y=16, G en (4, 9) y=18.5)
        yield from jump_at(s, 8.6, -1, 0.55)
        yield from steer(s, 4.5, lambda q: gnd(q) and feet(q) > 15.5)
        yield from T.jump(s, -1, 0.55)
        yield from T.wait(s, a)
        yield from T.until(s, touching, -1, 0, 2.0)
        yield from T.jump(s, 1, 0.55)
        yield from steer(s, 12.0, lambda q: gnd(q) and feet(q) > 13.5)
        # Remate normal hacia T:18
        yield from jump_at(s, 15.8, 1, 0.55)
        yield from steer(s, 19.2, lambda q: gnd(q) and feet(q) > 16.5)
        yield from jump_at(s, 20.1, 1, 0.35)
        yield from T.until(s, touching, 1, 0, 1.5)
        yield from wall_bounce(s, 1, 0.08, 0.55)
        yield from steer(s, 15.5, lambda q: gnd(q) and feet(q) > 22.5)
        yield from jump_at(s, 16.4, 1, 0.55)
        yield from T.until(s, rising_done, 1)
        yield from T.dash(s, 1, 1, 1)
        yield from T.until(s, lambda q: q.y > 28.2, 0, 0, 2.0)
    return sc


# --- GEMA 7: Sala 14 (Corredor del Relámpago) ---
def g14(jx, a, dx):
    def sc(s):
        yield from jump_at(s, 7.3, 1, 0.55) # salto controlado hacia isla 1 para frenar y subir a la ventana
        yield from T.until(s, lambda q: q.x >= 12.6 and feet(q) <= 5.2, 1, 0, 2.0)
        yield from T.dash(s, 1, 0, -1)      # mata Armadura 1 y frena sobre isla 1 (cols 14..17, y=4)
        yield from T.until(s, lambda q: not q.dashing, -1, 0, 1.0)
        yield from steer(s, 15.2, gnd)
        yield from jump_at(s, jx, 1, 0.6)
        yield from T.wait(s, a)
        yield from T.dash(s, dx, 1, 1)      # recoge GEMA 7 (21, 5) sobre D y cae sobre D
        yield from steer(s, 21.4, gnd)
        yield from run_to(s, 23.0, 1)
        yield from T.until(s, lambda q: q.x >= 24.4, 1, 0, 2.0)
        yield from T.dash(s, 1, 0, 1)       # mata Armadura 2
        yield from T.wait(s, 0.16)
        yield from T.dash(s, 1, 0, 1)
        yield from land(s, 1)
        yield from run_to(s, 37.0, 1)
    return sc


# --- GEMA 8: Sala 16 (Cámara de los Caballeros) ---
def g16(a):
    def sc(s):
        yield from jump_at(s, 16.5, 1, 0.55)
        yield from steer(s, 14.8, lambda q: gnd(q) and feet(q) > 3.5)
        yield from T.until(s, lambda q: any(ar.alive and abs(ar.x - q.x) < 2.2 for ar in q.armors), -1, 0, 4.0)
        yield from T.dash(s, -1, 0, 0)
        yield from T.until(s, lambda q: not q.dashing and gnd(q), 0, 0, 2.0)
        yield from jump_at(s, 15.2, 1, 0.55)
        yield from steer(s, 20.0, lambda q: gnd(q) and feet(q) > 6.5)
        yield from jump_at(s, 21.5, 1, 0.45)
        yield from T.until(s, touching, 1, 0, 2.0)
        yield from wall_bounce(s, 1, 0.08, 0.55)
        yield from T.until(s, lambda q: q.x <= 20.6 and feet(q) <= 14.3, -1, 0, 2.0)
        yield from T.dash(s, -1, 0, -1)     # mata Armadura 2
        yield from T.until(s, lambda q: not q.dashing and gnd(q), 0, 0, 2.0)
        # Bajar al nicho izquierdo D (fila 17, cols 4..6, y=11), coger GEMA 8 (4, 14 -> y=13.5) y subir por W
        yield from run_to(s, 9.6, -1)
        yield from steer(s, 5.2, lambda q: gnd(q) and feet(q) > 10.5 and feet(q) < 12.0)
        yield from T.jump(s, -1, 0.55)
        yield from T.wait(s, a)
        yield from T.until(s, touching, -1, 0, 2.0)
        yield from wall_bounce(s, -1, 0.08, 0.55)
        yield from steer(s, 6.2, lambda q: gnd(q) and feet(q) > 15.5)
        # Wall-Bounce normal hacia Nivel 3 '=' (fila 6, y=22)
        yield from jump_at(s, 5.1, -1, 0.45)
        yield from T.until(s, touching, -1, 0, 2.0)
        yield from wall_bounce(s, -1, 0.08, 0.55)
        yield from steer(s, 13.5, lambda q: gnd(q) and feet(q) > 21.5)
        yield from jump_at(s, 13.5, 0, 0.55)
        yield from T.until(s, rising_done, 0)
        yield from T.dash(s, 0, 1, 0)
        yield from T.until(s, lambda q: q.y > 28.2, 0, 0, 2.0)
    return sc


# --- GEMA 9: Sala 17 (Espiral de Piedra) ---
def g17(a):
    def sc(s):
        yield from jump_at(s, 15.2, 1, 0.55)
        yield from steer(s, 18.4, lambda q: gnd(q) and feet(q) > 3.5)
        yield from jump_at(s, 19.6, 1, 0.45)
        yield from T.until(s, touching, 1, 0, 2.0)
        yield from wall_bounce(s, 1, 0.08, 0.55)
        yield from steer(s, 17.0, lambda q: gnd(q) and feet(q) > 10.5)
        yield from T.until(s, lambda q: any(ar.alive and abs(ar.x - q.x) < 2.2 for ar in q.armors), -1, 0, 4.0)
        yield from T.dash(s, -1, 0, -1)
        yield from T.until(s, lambda q: not q.dashing and gnd(q), 0, 0, 2.0)
        yield from steer(s, 10.2, lambda q: gnd(q) and abs(q.x - 10.2) < 0.25)
        yield from T.hold(s, 0, 0, 0.06)
        yield from T.fire(s, "orange", 4.8, 9.95)
        yield from jump_at(s, 17.3, 1, 0.25)
        yield from T.until(s, lambda q: q.x >= 20.0, 1, 0, 2.0)
        yield from T.fire(s, "blue", 21.4, 0.95)
        yield from steer(s, 21.4, lambda q: q.teleports > 0, 4.0)
        yield from T.until(s, lambda q: q.vy <= 4.0 and feet(q) > 18.0, 0, 0, 2.5)
        yield from T.dash(s, 1, 1, 1)
        yield from steer(s, 9.8, lambda q: gnd(q) and feet(q) > 19.5)
        yield from jump_at(s, 10.8, 1, 0.55)
        yield from T.until(s, rising_done, 1)
        yield from T.dash(s, 1, 1, 1)
        yield from steer(s, 13.5, lambda q: gnd(q) and feet(q) > 23.5)
        # Desvío derecho: bajar hacia GEMA 9 (20, 9 -> y=20.5) y cornisa D (fila 12 y=18), luego Wall-Bounce en W derecho!
        yield from jump_at(s, 15.4, 1, 0.20)
        yield from steer(s, 20.5, lambda q: gnd(q) and feet(q) > 17.5 and feet(q) < 19.0)
        yield from T.wait(s, a)
        yield from jump_at(s, 21.2, 1, 0.45)
        yield from T.until(s, touching, 1, 0, 2.0)
        yield from wall_bounce(s, 1, 0.08, 0.55)
        yield from steer(s, 13.8, lambda q: gnd(q) and feet(q) > 23.5)
        yield from T.jump(s, 0, 0.55)
        yield from T.until(s, rising_done, 0)
        yield from T.dash(s, 0, 1, 0)
        yield from T.until(s, lambda q: q.y > 30.2, 0, 0, 2.0)
    return sc


# --- GEMA 10: Sala 19 (Último Ascenso) ---
def g19(a):
    def sc(s):
        yield from jump_at(s, 19.4, -1, 0.55)
        yield from steer(s, 15.2, lambda q: gnd(q) and feet(q) > 5.5)
        yield from jump_at(s, 14.2, -1, 0.55)
        yield from steer(s, 9.2, lambda q: gnd(q) and feet(q) > 8.5)
        yield from jump_at(s, 8.2, -1, 0.45)
        yield from T.until(s, touching, -1, 0, 2.0)
        yield from wall_bounce(s, -1, 0.08, 0.55)
        yield from steer(s, 9.8, lambda q: gnd(q) and feet(q) > 12.5)
        yield from T.until(s, lambda q: any(ar.alive and abs(ar.x - q.x) < 2.2 for ar in q.armors), 1, 0, 4.0)
        yield from T.dash(s, 1, 0, 1)
        yield from T.until(s, lambda q: not q.dashing and gnd(q), 0, 0, 2.0)
        yield from steer(s, 17.4, lambda q: gnd(q) and abs(q.x - 17.4) < 0.25)
        yield from T.hold(s, 0, 0, 0.06)
        yield from T.fire(s, "orange", 21.0, 11.95)
        yield from jump_at(s, 9.5, -1, 0.25)
        yield from T.until(s, lambda q: q.x <= 6.5, -1, 0, 2.0)
        yield from T.fire(s, "blue", 4.8, 0.95)
        yield from steer(s, 4.8, lambda q: q.teleports > 0, 4.0)
        yield from T.until(s, lambda q: q.vy <= 4.0 and feet(q) > 20.0, 0, 0, 2.5)
        yield from T.dash(s, -1, 1, -1)
        yield from steer(s, 14.0, lambda q: gnd(q) and feet(q) > 21.5)
        # Desvío izquierdo a la 10.ª gema: cornisa D (fila 10, cols 4..6, y=24), GEMA 10 en (5, 7 -> y=26.5)
        yield from jump_at(s, 11.4, -1, 0.55)
        yield from T.until(s, rising_done, -1)
        yield from T.dash(s, -1, 1, -1)
        yield from steer(s, 5.2, lambda q: gnd(q) and feet(q) > 23.5)
        yield from T.jump(s, -1, 0.55)
        yield from T.wait(s, a)
        yield from T.until(s, touching, -1, 0, 2.0)
        yield from T.jump(s, 1, 0.55)
        yield from T.wait(s, 0.12)
        yield from T.dash(s, 1, 0, 1)
        yield from steer(s, 13.5, lambda q: gnd(q) and feet(q) > 21.5)
        # Remate Fase 3 hacia T:13
        yield from jump_at(s, 15.8, 1, 0.55)
        yield from steer(s, 20.2, lambda q: gnd(q) and feet(q) > 24.5)
        yield from jump_at(s, 21.4, 1, 0.45)
        yield from T.until(s, touching, 1, 0, 2.0)
        yield from wall_bounce(s, 1, 0.08, 0.55)
        yield from T.until(s, rising_done, -1, 0, 2.0)
        yield from T.dash(s, -1, 0, -1)
        yield from steer(s, 13.8, lambda q: gnd(q) and feet(q) > 28.5)
        yield from jump_at(s, 13.5, 0, 0.55)
        yield from T.until(s, rising_done, 0)
        yield from T.dash(s, 0, 1, 0)
        yield from T.until(s, lambda q: q.y > 34.2, 0, 0, 2.0)
    return sc


TESTS = [
    ("02", g02, {"jx": [15.4, 15.8, 16.2], "a": [0.06, 0.12, 0.18, 0.24], "dx": [0, 1]}),
    ("04", g04, {"a": [0.08, 0.14, 0.20, 0.26]}),
    ("06", g06, {"jx": [12.8, 13.4, 14.0], "a": [0.06, 0.12, 0.18, 0.24], "dx": [0, 1]}),
    ("08", g08, {"a": [0.06, 0.12, 0.18, 0.24]}),
    ("09", g09, {"dx_at": [20.5, 19.5, 18.5, 17.5]}),
    ("12", g12, {"a": [0.04, 0.10, 0.16, 0.22]}),
    ("14", g14, {"jx": [16.2, 16.8, 17.4], "a": [0.08, 0.14, 0.20, 0.26], "dx": [0, 1]}),
    ("16", g16, {"a": [0.04, 0.10, 0.16, 0.22]}),
    ("17", g17, {"a": [0.02, 0.06, 0.10, 0.14]}),
    ("19", g19, {"a": [0.04, 0.10, 0.16, 0.22]}),
]


if __name__ == "__main__":
    all_ok = True
    total_gems = sum(r.count("G") for r in ROOMS)
    print("Verificando %d gemas en el Nivel 2..." % total_gems)
    for rid, mk, grid in TESTS:
        good = try_grid(rid, mk, grid, need_exit=True)
        status = "OK " if good else "FALLA"
        if not good:
            all_ok = False
        print("%s Gema sala %s (%-22s): %d rutas válidas  ej=%s" % (
            status, rid, R[rid].name, len(good), good[:3]
        ))
    print("TODO OK" if all_ok and len(TESTS) == total_gems else "HAY FALLAS")
    sys.exit(0 if all_ok and len(TESTS) == total_gems else 1)
