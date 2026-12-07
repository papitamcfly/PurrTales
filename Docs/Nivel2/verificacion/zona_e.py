# -*- coding: utf-8 -*-
"""Zona E · Muros del Viento — wall bounce, viento, levedad, cañones y virotes (salas 32-37)."""
import math
from plano2 import (room, feet, gnd, run_to, jump_at, land, steer, settle, rising_done, wait_phase, hop,
                    climb_out, chimney, touching)
import tas as T
import sim as S
import sim2 as S2


def bounce(s, then_mx=0):
    """Pegado a un muro W en el aire: dash ↑ y salto en el cuadro siguiente (wall bounce)."""
    yield from T.dash(s, 0, 1)
    yield from T.wait(s, 0.02)
    yield from T.jump(s, None, 0.6)
    s.inp.mx = then_mx
    yield from T.until(s, lambda q: any(e[0] == "wall-bounce" for e in q.events[-3:]), then_mx, 0, 0.3)


def grab(s, side, timeout=3.0):
    yield from T.until(s, touching, side, 0, timeout)


# -----------------------------------------------------------------------------
r = room("32", "Muro Alto", "E", "Agilidad", 24, 26)
r.legacy = "24"
r.frame(top=2)
r.rect(0, 23, 23, 25, "#")
r.rect(0, 2, 3, 14, "#")                     # piedra lisa arriba del muro
r.rect(3, 15, 3, 20, "W")                    # tramo corto de enredadera (6 tiles)
r.rect(6, 5, 10, 5, "=")                     # repisa alta (solo con wall bounce + dash)
r.rect(18, 5, 23, 22, "#")                   # salida
r.put(1, 22, "C")

r.entry = ("L", 23)
r.exit = ("R", 5)
r.skill = "Wall bounce: pegado al muro, dash ↑ + salto sale disparado hacia arriba y DEVUELVE el dash"
r.new = ["Wall bounce (técnica)"]
r.notes = ["Aviso de primer encuentro: PEGADO AL MURO, DASH ↑ Y SALTA: REBOTAS ALTÍSIMO Y RECUPERAS EL DASH.",
           "El tramo de enredadera es corto (6 tiles) y arriba hay piedra lisa: trepando solo se llega a su borde.",
           "La repisa está 10.5 tiles sobre ese borde. Salto de muro + dash ↑ desde ahí sube 9.3; wall bounce (+5.8)",
           "y el dash que devuelve (+6) suben 11.8. La repisa es de un sentido: se atraviesa desde abajo.",
           "Caer no mata: el piso ataja y se reintenta en dos segundos."]
r.time_est = 15


def kick_to(s, side, top_feet, max_kicks=12):
    """Trepa un muro W único a patadas hasta tener los pies sobre top_feet (pegado al muro)."""
    for _ in range(max_kicks):
        yield from grab(s, side)
        if feet(s) >= top_feet:
            return
        yield from T.jump(s, -side, 0.6)
        yield from T.wait(s, 0.16)
        s.inp.mx = side
    raise RuntimeError("kick_to sin terminar")


def sol32(s):
    yield from settle(s, 5.0)
    yield from T.jump(s, -1, 0.6)
    yield from kick_to(s, -1, 9.6)
    yield from T.until(s, lambda q: q.vy <= 0.5 or not touching(q), -1, 0, 1)
    yield from bounce(s, 0)
    yield from T.until(s, lambda q: q.vy <= 1.0, 0, 0, 1)
    yield from T.dash(s, 0, 1)
    yield from T.until(s, lambda q: not q.dashing, 0, 0, 0.5)
    yield from steer(s, 8.0, gnd, 2)
    yield from settle(s, 9.6, 1)
    yield from T.jump(s, 1, 0.6)
    yield from T.until(s, rising_done, 1)
    yield from T.dash(s, 1, 0, 1)
    yield from T.until(s, lambda q: gnd(q) and q.x > 18.2, 1, 0, 3)
    yield from run_to(s, 25, 1)


r.solution = sol32

# -----------------------------------------------------------------------------
r = room("33", "Ventanal del Norte", "E", "Agilidad", 32, 24)
r.legacy = "25"
r.frame(top=2)
r.rect(0, 21, 5, 23, "#")                    # repisa de entrada
r.rect(10, 21, 31, 23, "#")
r.rect(6, 23, 9, 23, "^")
r.add("wind", rect=(6, 6, 9, 22), dy=1, speed=10.0)      # corriente ascendente (siempre)
r.rect(10, 9, 13, 20, "#")                   # columna junto a la corriente
r.add("wind", rect=(14, 4, 20, 9), dx=-1, speed=10.0, period=2.4, duty=1.2, offset=0.0)
r.rect(22, 7, 22, 16, "W")                   # muro de enredadera al otro lado del ventanal
r.rect(22, 17, 22, 20, "#")
r.rect(14, 20, 21, 20, "^")
r.rect(23, 5, 31, 20, "#")                   # salida
r.put(7, 9, "G")
r.put(1, 20, "C")
r.entry = ("L", 21)
r.exit = ("R", 5)
r.skill = "Corriente ascendente y ráfagas en contra; cruzar en la calma y rematar con wall bounce"
r.notes = ["Una corriente de aire sube por el hueco del ventanal: el gato flota hasta arriba (siempre sopla).",
           "Arriba de la columna, el viento del ventanal sopla en contra 1.2 s de cada 2.4 s: se cruza en la calma.",
           "Del otro lado, un muro de enredadera: trepar hasta su borde, wall bounce y dash ↗ hasta la salida.",
           "GEMA dentro de la corriente: hay que desviarse hacia ella mientras se sube."]
r.time_est = 25


def wind_off(s, i, look=0.0):
    w = s.winds[i]
    return not S2.phase_on(s.t + look, w["period"], w["duty"], w["offset"])


def sol33(s):
    yield from settle(s, 4.0)
    yield from T.jump(s, 1, 0.6)
    yield from steer(s, 7.6, lambda q: q.y > 13.0, 3)
    yield from steer(s, 7.6, lambda q: q.gems[0][2], 2)
    yield from steer(s, 7.6, lambda q: q.y > 17.4, 3)
    yield from steer(s, 12.0, gnd, 2)
    yield from settle(s, 13.4, 2)
    yield from T.until(s, lambda q: wind_off(q, 1) and wind_off(q, 1, 1.0), 0, 0, 4)
    yield from T.jump(s, 1, 0.6)
    yield from grab(s, 1, 2)
    yield from kick_up(s, 1, 14.5)
    yield from bounce(s, 0)
    yield from T.until(s, lambda q: q.vy <= 1.0, 0, 0, 1)
    yield from T.dash(s, 1, 1, 1)
    yield from land(s, 1, 3)
    if s.x < 23.2:
        yield from hop(s, s.x, 24.5, 0.5)
    yield from run_to(s, 33, 1)


def kick_up(s, side, top_feet, max_kicks=12):
    for _ in range(max_kicks):
        yield from grab(s, side)
        if feet(s) >= top_feet:
            return
        yield from T.jump(s, -side, 0.6)
        yield from T.wait(s, 0.16)
        s.inp.mx = side
    raise RuntimeError("kick_up sin terminar")


r.solution = sol33

# -----------------------------------------------------------------------------
r = room("35", "Escalera de Virotes", "E", "Híbrido", 24, 26)
r.legacy = "26"
r.frame(top=2)
r.rect(0, 23, 23, 25, "#")
r.rect(0, 2, 2, 19, "#")                     # muro de las ballestas
r.rect(14, 22, 18, 22, "#")                  # escalón
r.rect(19, 12, 23, 22, "D")                  # tablones
r.rect(19, 7, 19, 11, "W")                   # enredadera sobre los tablones
r.rect(20, 7, 23, 11, "#")
r.rect(19, 6, 23, 6, "#")                    # salida
r.add("crossbow", c=2, r=19, dir=1, period=2.4, offset=0.0)
r.add("crossbow", c=2, r=16, dir=1, period=2.4, offset=-0.6)
r.add("crossbow", c=2, r=13, dir=1, period=2.4, offset=-1.2)
r.put(1, 22, "C")
r.entry = ("L", 23)
r.exit = ("R", 6)
r.skill = "Subir solo por virotes clavados y rematar con wall bounce en la enredadera de arriba"
r.notes = ["Tres ballestas arman una escalera de virotes en los tablones (como en la sala 15, pero sin piso intermedio).",
           "Desde el tercer virote se salta a la enredadera: wall bounce y el dash que devuelve llevan a la salida,",
           "17 tiles sobre el piso. Las ballestas siguen disparando mientras se sube: cuidado al cruzar sus líneas."]
r.time_est = 22


def stuck_at26(s, y, left=0.0):
    return any(abs(st[1] - y) < 0.3 and st[3] - s.t >= left for st in s.stuck)


def sol35(s):
    yield from hop(s, 12.6, 16.0, 0.4)
    yield from settle(s, 18.4)
    for y in (6.6, 9.6, 12.6):
        yield from T.until(s, lambda q: stuck_at26(q, y, 0.9) and
                           not any(abs(b[1] - (y - 0.1)) < 0.3 and b[0] > 6 for b in q.bolts), 0, 0, 6)
        yield from T.jump(s, 0, 0.6)
        yield from steer(s, 18.55, lambda q: gnd(q) and feet(q) > y - 0.05, 1.5)
    yield from T.jump(s, 1, 0.6)
    yield from grab(s, 1, 1.5)
    yield from T.until(s, lambda q: q.vy <= 1.0, 1, 0, 1)
    yield from bounce(s, 0)
    yield from T.until(s, lambda q: q.vy <= 1.0, 0, 0, 1)
    yield from T.dash(s, 1, 1, 1)
    yield from T.until(s, lambda q: gnd(q) and q.x > 19.2, 1, 0, 3)
    yield from run_to(s, 25, 1)


r.solution = sol35

# -----------------------------------------------------------------------------
r = room("36", "Braseros del Viento", "E", "Agilidad", 26, 24)
r.legacy = "27"
r.frame(top=2)
r.rect(0, 21, 25, 23, "#")
r.put(5, 20, "Y")                            # resorte 1 (piso)
r.rect(8, 17, 11, 17, "#")                   # repisa 1
r.put(10, 16, "Y")
r.rect(13, 13, 16, 13, "#")                  # repisa 2
r.put(15, 12, "Y")
r.rect(18, 9, 21, 9, "#")                    # repisa 3
r.rect(22, 5, 25, 20, "#")                   # salida
r.rect(0, 2, 0, 16, "#")
r.add("flame", c=0, r=15, dir="right", len=7, period=2.4, duty=1.2, offset=0.0)
r.add("flame", c=17, r=11, dir="left", len=4, period=2.4, duty=1.2, offset=1.2)
r.add("wind", rect=(12, 3, 21, 10), dx=-1, speed=8.0, period=2.4, duty=1.2, offset=0.6)
r.put(1, 20, "C")
r.entry = ("L", 21)
r.exit = ("R", 5)
r.skill = "Subida a resortes cruzando flamas horizontales y una ráfaga en contra"
r.notes = ["Tres resortes en escalera (cada uno lanza 5.3 tiles). Una flama sale de la pared izquierda y cruza el",
           "vuelo del primer resorte; otra, a contratiempo, sale de la columna de la repisa 2.",
           "Arriba sopla una ráfaga en contra en el medio compás: el tercer salto se hace en la calma.",
           "De la repisa 3, salto + dash a la salida."]
r.time_est = 22


def flame_on27(s, i, dt=0.0):
    f = s.flames[i]
    return S2.phase_on(s.t + dt, f["period"], f["duty"], f["offset"])


def sol36(s):
    yield from settle(s, 3.6)
    yield from T.until(s, lambda q: not flame_on27(q, 0) and not flame_on27(q, 0, 0.7), 0, 0, 4)
    yield from run_to(s, 5.3, 1)
    s.inp.mx = 0
    yield from T.until(s, lambda q: any(e[0] == "resorte" for e in q.events), 0, 0, 1)
    yield from steer(s, 9.0, gnd, 3)
    yield from settle(s, 9.2, 1.5)
    yield from T.until(s, lambda q: not flame_on27(q, 1) and not flame_on27(q, 1, 0.8), 0, 0, 4)
    yield from run_to(s, 10.3, 1)
    s.inp.mx = 0
    yield from T.until(s, lambda q: sum(1 for e in q.events if e[0] == "resorte") >= 2, 0, 0, 1)
    yield from steer(s, 14.0, gnd, 3)
    yield from settle(s, 14.2, 1.5)
    yield from T.until(s, lambda q: _calm27(q), 0, 0, 4)
    yield from run_to(s, 15.3, 1)
    s.inp.mx = 0
    yield from T.until(s, lambda q: sum(1 for e in q.events if e[0] == "resorte") >= 3, 0, 0, 1)
    yield from steer(s, 19.5, gnd, 3)
    yield from settle(s, 20.0, 1.5)
    yield from T.jump(s, 1, 0.6)
    yield from T.until(s, rising_done, 1)
    yield from T.dash(s, 1, 1, 1)
    yield from T.until(s, lambda q: gnd(q) and q.x > 22.2, 1, 0, 3)
    yield from run_to(s, 27, 1)


def _calm27(s):
    w = s.winds[0]
    return all(not S2.phase_on(s.t + k * 0.1, w["period"], w["duty"], w["offset"]) for k in range(0, 9))


r.solution = sol36

# -----------------------------------------------------------------------------
r = room("37", "El Tiro Recto", "E", "Híbrido", 26, 26)
r.legacy = "28"
r.frame(top=2)
r.rect(0, 12, 4, 25, "#")                    # repisa de entrada (alta)
r.rect(5, 24, 17, 25, "#")
r.rect(6, 24, 8, 24, "P")                    # fondo claro del pozo
r.rect(10, 2, 10, 23, "H")                   # rejas
r.rect(13, 24, 15, 24, "P")                  # piso claro del tiro
r.rect(18, 7, 18, 20, "W")                   # enredadera
r.rect(18, 21, 18, 23, "#")
r.rect(19, 6, 25, 23, "#")                   # salida
r.put(14, 11, "o")
r.put(16, 4, "G")
r.put(1, 11, "C")
r.entry = ("L", 12)
r.exit = ("R", 6)
r.skill = "Portal + wall bounce: salir disparado hacia arriba pegado a la enredadera y rebotar para rematar"
r.notes = ["Detrás de las rejas, un piso claro al pie de un muro de enredadera de 15 tiles. Desde la repisa no se ve:",
           "se salta al pozo y en plena caída se disparan los dos (naranja entre los barrotes, azul al fondo claro).",
           "12 tiles de caída = 24 u/s de salida hacia arriba.",
           "Subiendo junto a la enredadera: pegarse, wall bounce y el dash ↗ que devuelve llegan a la salida (18 tiles).",
           "GEMA en lo alto, en el arco del dash final. El orbe sobre el tiro es el seguro si el rebote sale bajo."]
r.time_est = 22


def sol37(s):
    yield from run_to(s, 4.5, 1)
    yield from steer(s, 7.0, lambda q: q.y < 11.0, 2)
    yield from T.fire(s, "orange", 14.5, 1.9)
    yield from steer(s, 7.0, lambda q: q.y < 8.0, 2)
    yield from T.fire(s, "blue", 7.0, 1.5)
    yield from steer(s, 7.0, lambda q: q.teleports > 0, 2)
    yield from T.wait(s, 0.16)
    yield from grab(s, 1, 2)
    yield from T.until(s, lambda q: q.vy <= 6.0, 1, 0, 1)
    yield from bounce(s, 0)
    yield from T.until(s, lambda q: q.vy <= 1.0, 0, 0, 1)
    yield from T.dash(s, 1, 1, 1)
    yield from T.until(s, lambda q: gnd(q) and q.x > 19.2, 1, 0, 3)
    yield from run_to(s, 27, 1)


r.solution = sol37

# =============================================================================
# Salas nuevas del rediseño
# =============================================================================
r = room("34", "Cámara Ingrávida", "E", "Agilidad", 46, 26)
r.beat = "presentar"
r.frame(top=2)
r.rect(0, 22, 9, 25, "#")                    # piso de entrada
r.add("lowgrav", rect=(6, 2, 24, 21))         # zona de levedad
r.rect(10, 25, 19, 25, "^")
r.rect(20, 12, 27, 25, "#")                  # repisa del cañón (10 tiles más arriba)
r.add("cannon", c=26, r=11, dir=(1, 1))
r.rect(28, 25, 39, 25, "^")
r.rect(40, 5, 45, 25, "#")                   # salida
r.put(1, 21, "C")
r.put(21, 11, "C")
r.entry = ("L", 22)
r.exit = ("R", 5)
r.skill = "Zona de Levedad (gravedad × 0.35) y Cañón de Campana (dispara en el medio golpe a 26 u/s)"
r.new = ["Zona de Levedad", "Cañón de Campana"]
r.notes = ["Mitad 1: el aire brilla con motas que suben despacio; ahí la gravedad es un tercio y la caída máxima 8 u/s.",
           "El salto sube 9 tiles y flota: con un dash ↗ en lo alto se llega a la repisa, 10 tiles arriba y 10 a la derecha.",
           "Mitad 2: el Cañón de Campana se carga al entrar y dispara en el siguiente medio golpe del reloj (0.6 s) a 26 u/s",
           "en su dirección (↗). El tiro pega en el techo y planea hasta la salida, 7 tiles arriba y 13 a la derecha.",
           "Sin levedad no se sube a la repisa; sin cañón no se llega a la salida."]
r.time_est = 14


def sol34(s):
    yield from run_to(s, 9.2, 1)
    yield from T.jump(s, 1, 2.0)
    yield from T.until(s, lambda q: q.vy <= 0.5, 1, 0, 3)
    yield from T.dash(s, 1, 1, 1)
    yield from T.until(s, lambda q: not q.dashing, 1, 0, 1)
    yield from steer(s, 22.0, gnd, 3)
    yield from T.until(s, lambda q: q.captured is not None, 1, 0, 2)
    yield from T.until(s, lambda q: q.captured is None, 0, 0, 1)
    yield from T.until(s, lambda q: gnd(q) and q.x > 40.2, 1, 0, 3)
    yield from run_to(s, 47, 1)


r.solution = sol34
