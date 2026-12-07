# -*- coding: utf-8 -*-
"""Zona C · Galerías de Guardia — escarcha y hyperdash, ritmo, armaduras, llave y obstáculos en movimiento (salas 16-23)."""
import math
from plano2 import (room, feet, gnd, run_to, jump_at, land, steer, settle, rising_done, wait_phase, hop,
                    climb_out, chimney, touching)
import tas as T
import sim as S
import sim2 as S2


def armor(s, i):
    return s.armors[i]


def blade(s, i, dt=0.0):
    return S2.pendulum_pos(s.pendulums[i], s.t + dt)


def blade_ang(s, i, dt=0.0):
    p = s.pendulums[i]
    return p["amp"] * math.sin(2 * math.pi * (s.t + dt + p["offset"]) / p["period"])


# -----------------------------------------------------------------------------
r = room("17", "Galería de la Guardia", "C", "Agilidad", 34, 14)
r.legacy = "12"
r.frame(top=2)
r.rect(0, 11, 33, 13, "#")
r.rect(14, 2, 27, 8, "#")                    # pasillo bajo: 2 tiles de alto
r.add("armor", xmin=5, xmax=11, start=8, r=11)
r.add("armor", xmin=15, xmax=26, start=17, r=11)
r.put(1, 10, "C")
r.entry = ("L", 11)
r.exit = ("R", 11)
r.skill = "La Armadura: se salta por encima con techo alto; en el pasillo bajo solo queda derribarla por la espalda"
r.new = ["Armadura"]
r.notes = ["Primera armadura en un salón de techo alto: tocarla de frente o por arriba mata, pero se puede saltar por encima.",
           "Aviso de primer encuentro: DASH POR LA ESPALDA: LA DERRIBAS Y RECUPERAS EL DASH.",
           "La segunda patrulla un pasillo de 2 tiles de alto: no se puede saltar. Se espera a que dé la vuelta,",
           "se la sigue y se le hace dash por la espalda antes de que llegue al final y gire (0.4 s de aviso)."]
r.time_est = 18


def sol17(s):
    yield from T.until(s, lambda q: armor(q, 0)["facing"] < 0 and armor(q, 0)["x"] < 9.0 or
                       armor(q, 0)["facing"] > 0 and armor(q, 0)["x"] > 7.0, 0, 0, 6)
    yield from T.until(s, lambda q: armor(q, 0)["x"] - q.x < 3.4, 1, 0, 3)
    yield from T.jump(s, 1, 0.6)
    yield from T.wait(s, 0.1)
    yield from steer(s, 13.0, gnd, 3)
    yield from T.until(s, lambda q: armor(q, 1)["facing"] > 0 and armor(q, 1)["x"] > 18.0, 0, 0, 12)
    yield from T.until(s, lambda q: armor(q, 1)["x"] - q.x < 3.2, 1, 0, 4)
    yield from T.dash(s, 1, 0, 1)
    yield from T.until(s, lambda q: not q.armors[1].get("alive", True), 1, 0, 1)
    yield from run_to(s, 35, 1)


r.solution = sol17

# -----------------------------------------------------------------------------
r = room("18", "Corredor de Péndulos", "C", "Agilidad", 44, 14)
r.legacy = "13"
r.frame(top=2)
r.rect(0, 11, 43, 13, "#")
r.add("pendulum", c=7, r=2, L=7.5, amp=60, period=2.4, offset=0.0)
r.rect(15, 2, 27, 8, "#")                    # techo bajo sobre los pinchos retráctiles
r.rect(16, 10, 19, 10, "r")
r.rect(21, 10, 24, 10, "t")
r.add("pendulum", c=31, r=2, L=7.5, amp=60, period=2.4, offset=0.0)
r.add("pendulum", c=39, r=2, L=7.5, amp=60, period=2.4, offset=1.2)
r.put(28, 10, "C")
r.put(1, 10, "C")
r.entry = ("L", 11)
r.exit = ("R", 11)
r.skill = "Sala larga al compás de la campana: péndulos y pinchos retráctiles"
r.new = ["Péndulo", "Pinchos retráctiles", "Reloj de la torre"]
r.notes = ["Un péndulo solo para leer su vaivén (2.4 s ida y vuelta, dos campanadas); se pasa justo detrás de la hoja.",
           "Bajo un techo de 2 tiles, dos tiras de 4 pinchos retráctiles alternados: la primera se esconde en el",
           "contragolpe y la segunda en el golpe. Se cruza la primera, se espera en el tile del medio y se cruza la segunda.",
           "Checkpoint a mitad de sala. Al final, dos péndulos a contratiempo separados por 8 tiles: entre ellos se espera medio vaivén."]
r.time_est = 25


def crossed_right(s, i):
    """La hoja acaba de pasar por abajo hacia la derecha."""
    return blade_ang(s, i, -0.02) < 0 <= blade_ang(s, i)


def sol18(s):
    yield from settle(s, 4.0)
    yield from T.until(s, lambda q: crossed_right(q, 0), 0, 0, 4)
    yield from run_to(s, 14.6, 1)
    yield from settle(s, 15.35, 1.5)
    yield from wait_phase(s, 1.2, 0.6, 0.64)
    yield from run_to(s, 20.3, 1)
    yield from settle(s, 20.5, 1)
    yield from wait_phase(s, 1.2, 0.0, 0.04)
    yield from run_to(s, 26.0, 1)
    yield from settle(s, 27.6)
    yield from T.until(s, lambda q: crossed_right(q, 1), 0, 0, 4)
    yield from run_to(s, 35.0, 1)
    yield from settle(s, 35.5, 1.5)
    yield from T.until(s, lambda q: crossed_right(q, 2), 0, 0, 4)
    yield from run_to(s, 45, 1)


r.solution = sol18

# -----------------------------------------------------------------------------
r = room("19", "Armería", "C", "Puzle", 28, 16)
r.legacy = "14"
r.frame(top=2)
r.rect(0, 7, 27, 9, "#")                     # piso de la armería (arriba)
r.rect(3, 7, 5, 9, "H")                      # rejilla de hierro sobre la cámara
r.rect(10, 7, 12, 7, "P")                    # piso claro de la armería
r.rect(0, 10, 27, 15, "#")
r.rect(1, 10, 7, 12, ".")                    # cámara (3 tiles de alto)
r.rect(8, 11, 26, 12, ".")                   # pasillo bajo (2 tiles)
r.rect(27, 11, 27, 12, ".")
r.rect(3, 13, 5, 13, "P")                    # piso claro de la cámara
r.add("armor", xmin=12, xmax=12, r=13, face=1)
r.put(1, 10, "G")
r.put(1, 6, "C")
r.entry = ("L", 7)
r.exit = ("R", 13)
r.skill = "Ver a través de la rejilla, abrir un portal en la cámara sellada y derribar a la armadura de guardia por la espalda"
r.notes = ["La salida está en el pasillo de abajo, sellado: solo se entra por portal.",
           "Parado sobre la rejilla se ve el piso claro de la cámara: naranja ahí, azul en el piso claro de la armería.",
           "Al pisar el azul el gato sale en la cámara; hay que caer a un lado del portal (si no, regresa).",
           "La armadura de guardia mira hacia la salida y tapa el pasillo de 2 tiles: dash por la espalda y listo.",
           "GEMA en la esquina alta de la cámara; para volver hay que saltar por encima del portal (pisarlo regresa a la armería)."]
r.time_est = 20


def sol19(s):
    yield from settle(s, 4.5)
    yield from T.fire(s, "orange", 4.5, 2.5)
    yield from settle(s, 8.5)
    yield from T.fire(s, "blue", 11.0, 8.95)
    yield from steer(s, 11.0, lambda q: q.teleports > 0, 2)
    yield from T.wait(s, 0.16)
    yield from steer(s, 1.6, gnd, 2)
    yield from settle(s, 1.6, 1)
    yield from T.jump(s, 0, 0.6)
    yield from T.until(s, lambda q: q.gems[0][2], 0, 0, 1)
    yield from land(s, 0)
    yield from hop(s, 2.2, 6.8, 0.3)
    yield from settle(s, 8.0)
    yield from run_to(s, 9.0, 1)
    yield from T.dash(s, 1, 0, 1)
    yield from T.until(s, lambda q: not q.armors[0].get("alive", True), 1, 0, 1)
    yield from run_to(s, 29, 1)


r.solution = sol19

# -----------------------------------------------------------------------------
r = room("20", "Sala de Ballestas", "C", "Híbrido", 24, 22)
r.legacy = "15"
r.frame(top=2)
r.rect(0, 19, 23, 21, "#")
r.rect(0, 2, 2, 15, "#")                     # muro de las ballestas
r.rect(14, 18, 18, 18, "#")                  # escalón
r.rect(19, 5, 23, 18, "D")                   # tablones de madera: blanco de los virotes
r.rect(19, 5, 23, 5, "#")
r.add("crossbow", c=2, r=15, dir=1, period=2.4, offset=0.0)
r.add("crossbow", c=2, r=12, dir=1, period=2.4, offset=-0.6)
r.add("crossbow", c=2, r=9, dir=1, period=2.4, offset=-1.2)
r.add("crossbow", c=2, r=6, dir=1, period=2.4, offset=-1.8)
r.put(1, 18, "C")
r.entry = ("L", 19)
r.exit = ("R", 5)
r.skill = "Los virotes se clavan en los tablones y quedan 2 s como escalones; subir esquivando los que vienen"
r.new = ["Ballesta"]
r.notes = ["Cuatro ballestas a 3 tiles de distancia disparan en escalera (cada una 0.6 s después de la de abajo).",
           "Cada virote cruza la sala en 1.1 s, se clava en los tablones y sirve de escalón de un solo sentido 2 s.",
           "Se sube de escalón en escalón: esperar a que el de arriba se clave antes de saltar, porque el que vuela mata.",
           "La cuerda de cada ballesta se tensa 0.4 s antes del disparo."]
r.time_est = 22


def stuck_at(s, y, tol=0.3, left=0.0):
    return any(abs(st[1] - y) < tol and st[3] - s.t >= left for st in s.stuck)


def sol20(s):
    yield from hop(s, 12.6, 16.0, 0.4)
    yield from settle(s, 18.4)
    for k, y in enumerate([6.6, 9.6, 12.6, 15.6]):
        yield from T.until(s, lambda q: stuck_at(q, y, left=0.9) and not any(abs(b[1] - (y - 0.1)) < 0.3 and b[0] > 6 for b in q.bolts),
                           0, 0, 6)
        yield from T.jump(s, 0, 0.6)
        yield from steer(s, 18.55, lambda q: gnd(q) and feet(q) > y - 0.05, 1.5)
    yield from T.jump(s, 1, 0.6)
    yield from T.until(s, lambda q: gnd(q) and q.x > 19.2, 1, 0, 2)
    yield from run_to(s, 25, 1)


r.solution = sol20

# -----------------------------------------------------------------------------
r = room("21", "Molino de Sierras", "C", "Agilidad", 36, 16)
r.legacy = "16"
r.frame(top=2)
r.rect(0, 10, 3, 15, "#")
r.rect(34, 10, 35, 15, "#")
r.rect(4, 15, 33, 15, "^")
HALF16 = (5 / 3.0 + 0.4)                     # medio ciclo de las plataformas
r.add("rail", pts=[(4, 10), (9, 10)], w=3, speed=3.0, pause=0.4, offset=0.0)
r.add("rail", pts=[(15, 10), (20, 10)], w=3, speed=3.0, pause=0.4, offset=HALF16)
r.add("rail", pts=[(25, 10), (30, 10)], w=3, speed=3.0, pause=0.4, offset=0.0)
SAW16 = 9 / (HALF16 - 0.2)                   # mismo ciclo que las plataformas
r.add("saw", pts=[(13, 4), (13, 13)], speed=SAW16, pause=0.2, offset=0.0)
r.add("saw", pts=[(24, 4), (24, 13)], speed=SAW16, pause=0.2, offset=2.0)
r.put(1, 9, "C")
r.entry = ("L", 10)
r.exit = ("R", 10)
r.skill = "Doble timing: subirse a plataformas en riel y saltar las sierras que cruzan su camino"
r.new = ["Sierra en riel"]
r.notes = ["Tres plataformas en riel van y vienen sobre los pinchos, a contratiempo: cuando una llega a su extremo,",
           "la siguiente llega al suyo y queda un hueco de 3 tiles. En cada hueco sube y baja una sierra.",
           "Doble timing: saltar cuando las plataformas se juntan Y la sierra está lejos de la franja del salto.",
           "Las sierras giran siempre y sacan chispas del riel: se ven venir."]
r.time_est = 25


def saw_xy(s, i, dt=0.0):
    w = s.saws[i]
    return S2.path_pos(w["pts"], w["speed"], s.t + dt + w["offset"], w["pause"], w["loop"])


def saw_clear(s, i, look=0.6):
    """La sierra no cruza la franja de salto (y 5-10) durante los próximos look segundos."""
    for k in range(0, int(look / 0.05) + 1):
        x, y = saw_xy(s, i, k * 0.05)
        if 4.6 < y < 10.6:
            return False
    return True


def ride_to(s, mi, rel_x):
    """Se queda parado en la plataforma mi en la posición rel_x (desde su borde izquierdo)."""
    m = s.movers[mi]
    d = m.x + rel_x - s.x
    s.inp.mx = 0 if abs(d) < 0.12 else (1 if d > 0 else -1)


def sol21(s):
    yield from settle(s, 3.0)
    yield from T.until(s, lambda q: q.movers[0].x < 4.05, 0, 0, 8)
    yield from steer(s, 5.2, lambda q: gnd(q) and q.riding is q.movers[0], 2)
    for mi, si in ((0, 0), (1, 1)):
        t0 = s.t
        while True:
            ride_to(s, mi, 2.4)
            m, n = s.movers[mi], s.movers[mi + 1]
            if m.vx == 0 and n.vx == 0 and n.x - (m.x + 3) < 3.1 and saw_clear(s, si) and abs(s.x - (m.x + 2.4)) < 0.2:
                break
            if s.t - t0 > 14:
                raise RuntimeError("timeout esperando hueco")
            yield
        yield from T.jump(s, 1, 0.5)
        yield from T.wait(s, 0.06)
        t0 = s.t
        while not (gnd(s) and s.riding is s.movers[mi + 1]):
            ride_to(s, mi + 1, 1.2)
            if s.t - t0 > 2:
                raise RuntimeError("no aterrizó en la plataforma")
            yield
    t0 = s.t
    while not (s.movers[2].x > 29.95 and s.movers[2].vx == 0):
        ride_to(s, 2, 2.4)
        yield
    yield from T.jump(s, 1, 0.5)
    yield from steer(s, 34.8, gnd, 2)
    yield from run_to(s, 37, 1)


r.solution = sol21

# -----------------------------------------------------------------------------
r = room("23", "Salón del Brasero", "C", "Híbrido", 34, 18)
r.legacy = "17"
r.frame(top=2)
r.rect(0, 15, 33, 17, "#")
r.add("flame", c=4, r=15, dir="up", len=4, offset=0.0)
r.add("flame", c=7, r=15, dir="up", len=4, offset=1.2)
r.add("flame", c=10, r=15, dir="up", len=4, offset=0.0)
r.add("armor", xmin=15, xmax=23, start=19, r=15)
r.rect(30, 4, 33, 14, "#")                   # bloque de salida (11 tiles)
r.rect(30, 13, 30, 14, "P")                  # cara clara del bloque (mira a la izquierda)
r.rect(26, 15, 27, 15, "P")                  # piso claro al pie del bloque
r.put(19, 8, "G")
r.put(13, 14, "C")
r.put(1, 14, "C")
r.entry = ("L", 15)
r.exit = ("R", 4)
r.skill = "Flamas al compás, armadura en el salón y dash redirigido por portal hacia arriba"
r.new = ["Brasero"]
r.notes = ["Tres braseros escupen flamas de 4 tiles: el del medio a contratiempo. Se cruza de hueco en hueco con la campana.",
           "Checkpoint. En el salón patrulla una armadura (se salta o se derriba por la espalda).",
           "GEMA sobre la armadura: salto + dash ↑ en el momento justo, y caer por detrás de ella.",
           "La salida está 11 tiles arriba. Parado entre el piso claro y el bloque: naranja en la cara clara del bloque,",
           "azul en el piso claro a sus espaldas. Dash → hacia la cara: el portal lo convierte en un dash ↑ a 22 u/s",
           "y devuelve el dash para rematar ↗ hasta la cima. (Si se dispara antes de cruzar el piso claro, se cae en él.)"]
r.time_est = 28


def flame_on(s, i, dt=0.0):
    f = s.flames[i]
    return S2.phase_on(s.t + dt, f["period"], f["duty"], f["offset"])


def sol23(s):
    yield from settle(s, 2.6)
    yield from T.until(s, lambda q: not flame_on(q, 0) and not flame_on(q, 0, 0.3), 0, 0, 4)
    yield from run_to(s, 5.6, 1)
    yield from settle(s, 5.7, 1)
    yield from T.until(s, lambda q: not flame_on(q, 1) and not flame_on(q, 1, 0.3), 0, 0, 4)
    yield from run_to(s, 8.6, 1)
    yield from settle(s, 8.7, 1)
    yield from T.until(s, lambda q: not flame_on(q, 2) and not flame_on(q, 2, 0.3), 0, 0, 4)
    yield from run_to(s, 12.0, 1)
    yield from settle(s, 13.0)
    yield from T.until(s, lambda q: armor(q, 0)["facing"] > 0 and armor(q, 0)["x"] > 17.0, 0, 0, 12)
    yield from T.until(s, lambda q: armor(q, 0)["x"] - q.x < 3.0, 1, 0, 4)
    yield from T.dash(s, 1, 0, 1)
    yield from T.until(s, lambda q: not q.armors[0].get("alive", True), 1, 0, 1)
    yield from settle(s, 19.5)
    yield from T.jump(s, 0, 0.6)
    yield from T.until(s, rising_done, 0)
    yield from T.dash(s, 0, 1)
    yield from T.until(s, lambda q: q.gems[0][2], 0, 0, 1)
    yield from land(s, 0)
    yield from settle(s, 28.8)
    yield from T.fire(s, "orange", 30.0, 4.0)
    yield from T.fire(s, "blue", 27.0, 2.9)
    yield from T.dash(s, 1, 0, 1)
    yield from T.until(s, lambda q: q.teleports > 0, 1, 0, 1)
    yield from T.until(s, lambda q: not q.dashing and q.vy < 2.0, 1, 0, 2)
    yield from T.dash(s, 1, 1, 1)
    yield from T.until(s, lambda q: gnd(q) and q.x > 30.2, 1, 0, 3)
    yield from run_to(s, 35, 1)


r.solution = sol23

# =============================================================================
# Salas nuevas del rediseño
# =============================================================================
r = room("16", "Salón de Escarcha", "C", "Agilidad", 58, 20)
r.beat = "presentar"
r.frame(top=2)
r.rect(0, 8, 12, 19, "#")                    # repisa de entrada
r.rect(3, 8, 12, 8, "i")                     # escarcha lunar
r.rect(28, 8, 35, 19, "#")                   # descanso
r.rect(28, 8, 35, 8, "i")
r.rect(50, 8, 57, 19, "#")                   # salida
r.rect(13, 18, 49, 19, "#")                  # fondo seguro (10 tiles abajo)
r.rect(19, 16, 20, 17, "#").rect(17, 14, 18, 17, "#").rect(15, 12, 16, 17, "#").rect(13, 10, 14, 17, "#")   # escalera 1
r.rect(40, 16, 41, 17, "#").rect(38, 14, 39, 17, "#").rect(36, 12, 37, 17, "#")                             # escalera 2
r.put(1, 7, "C")
r.entry = ("L", 8)
r.exit = ("R", 8)
r.skill = "Escuela del hyperdash: dash → en el piso + salto = 25 u/s; en la escarcha esa velocidad no se pierde"
r.new = ["Escarcha Lunar", "Hyperdash (enseñado)"]
r.notes = ["Sala sin muerte: el fondo está 10 tiles abajo y una escalera regresa. Aviso en pantalla la primera vez:",
           "«DASH → EN EL PISO Y SALTA: HYPERDASH».",
           "Foso 1 (15 tiles): el salto + dash normal llega a 11.6; el hyperdash (dash → pegado al piso y salto al instante)",
           "sale a 25 u/s y cruza. Foso 2 (14 tiles): la escarcha del descanso conserva los 25 u/s mientras sostengas →,",
           "y un salto normal con esa velocidad cruza. Frenar o soltar la dirección en la escarcha y ya no alcanza."]
r.time_est = 14


def hyperdash(s, d=1, hold=0.6):
    yield from T.dash(s, d, 0, d)
    yield from T.wait(s, 0.04)
    yield from T.jump(s, d, hold)
    yield from T.wait(s, 0.06)


def sol16(s):
    yield from run_to(s, 12.4, 1)
    yield from hyperdash(s)
    yield from T.until(s, lambda q: gnd(q) and q.x > 28.0, 1, 0, 3)
    yield from run_to(s, 35.5, 1)
    yield from T.jump(s, 1, 0.6)
    yield from T.until(s, lambda q: gnd(q) and q.x > 50.2, 1, 0, 3)
    yield from run_to(s, 59, 1)


r.solution = sol16

# -----------------------------------------------------------------------------
r = room("22", "Pasarela del Centinela", "C", "Híbrido", 60, 18)
r.beat = "combinar"
r.frame(top=2)
r.rect(0, 10, 7, 17, "#")                    # repisa de entrada
r.rect(8, 2, 22, 6, "#")                     # techo bajo de la pasarela
r.rect(8, 7, 22, 7, "v")                     # con pinchos: pasillo de 2 tiles
for c in (10, 13, 16, 19):
    r.rect(c, 11, c, 16, "#")                # pilares de los centinelas (un tile abajo del paso)
    r.add("armor", xmin=c, xmax=c, r=11, face=1)
r.rect(8, 17, 22, 17, "^")
r.rect(23, 11, 33, 17, "#")                  # rellano con escarcha
r.rect(26, 11, 33, 11, "i")
r.rect(34, 17, 47, 17, "^")
r.rect(48, 10, 59, 17, "#")                  # salida
r.rect(52, 2, 52, 9, "K")                    # cerradura de bronce
r.add("key", c=29, r=10)
r.put(1, 9, "C")
r.put(27, 10, "C")
r.entry = ("L", 10)
r.exit = ("R", 10)
r.skill = "Cadena de dashes por la espalda de cuatro centinelas, llave de bronce y hyperdash sobre la escarcha"
r.new = ["Llave de Bronce y cerradura"]
r.notes = ["La pasarela tiene techo de pinchos a 2 tiles: no se salta. Los cuatro centinelas miran hacia la salida, así que",
           "el gato llega por su espalda: cada dash que atraviesa a uno lo derriba y devuelve el dash. Cuatro dashes seguidos",
           "sin tocar el piso: los centinelas están a 3 tiles y cada dash mide 3.5 (idea de la propuesta de 20 salas).",
           "En el rellano flota la Llave de Bronce: se pega al gato. La cerradura de la salida se abre al llegar con ella.",
           "El último foso mide 14 tiles: hyperdash desde la escarcha (salto + dash normal llega a 11.6)."]
r.time_est = 16


def sol22(s):
    yield from run_to(s, 6.6, 1)
    for k in range(4):
        yield from T.dash(s, 1, 0, 1)
        yield from T.until(s, lambda q, k=k: not q.dashing, 1, 0, 1)
    yield from T.until(s, lambda q: gnd(q) and q.x > 23.2, 1, 0, 2)
    yield from T.until(s, lambda q: q.keys[0]["held"], 1, 0, 2)
    yield from run_to(s, 33.4, 1)
    yield from hyperdash(s)
    yield from T.until(s, lambda q: gnd(q) and q.x > 48.2, 1, 0, 3)
    yield from run_to(s, 61, 1)


r.solution = sol22
