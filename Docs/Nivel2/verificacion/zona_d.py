# -*- coding: utf-8 -*-
"""Zona D · Reloj del Abismo — portales a fondo: espejos, eco, velo, inercia, reloj y barrera (salas 24-31)."""
import math
from plano2 import (room, feet, gnd, run_to, jump_at, land, steer, settle, rising_done, wait_phase, hop,
                    climb_out, chimney, touching)
import tas as T
import sim as S
import sim2 as S2

# -----------------------------------------------------------------------------
r = room("24", "El Reloj", "D", "Puzle", 30, 16)
r.legacy = "18"
r.frame(top=2)
r.rect(0, 13, 29, 15, "#")
r.rect(7, 2, 7, 12, "u")                     # muro azul (sólido al entrar)
r.rect(12, 2, 12, 12, "n")                   # muro naranja
r.rect(16, 10, 18, 10, "u")                  # escalón azul
r.rect(21, 7, 23, 7, "n")                    # escalón naranja
r.rect(26, 4, 29, 12, "#")                   # salida
r.put(1, 12, "C")
r.entry = ("L", 13)
r.exit = ("R", 4)
r.skill = "Bloques de campana: cada dash alterna cuáles son sólidos (azules o naranjas)"
r.new = ["Bloques de campana"]
r.notes = ["Sala sin peligros para aprender la regla: al entrar los azules son sólidos y los naranjas son un contorno punteado.",
           "Cada dash hace sonar la campana y los cambia. Un dash atraviesa el muro azul (al empezar el dash ya se apagó);",
           "detrás, el naranja quedó sólido: otro dash para pasarlo.",
           "La subida: parado en el escalón azul se salta hacia el naranja (apagado) y en el aire un dash ↗ lo enciende",
           "justo a tiempo para caer encima; el azul de abajo desaparece. Si un bloque se enciende con el gato adentro,",
           "espera a que salga."]
r.time_est = 20


def sol24(s):
    yield from settle(s, 4.6)
    yield from T.dash(s, 1, 0, 1)
    yield from T.until(s, lambda q: not q.dashing, 1)
    yield from settle(s, 10.0)
    yield from T.dash(s, 1, 0, 1)
    yield from T.until(s, lambda q: not q.dashing, 1)
    yield from settle(s, 14.0)
    yield from hop(s, 14.6, 17.0, 0.5)
    yield from T.jump(s, 1, 0.6)
    yield from T.until(s, rising_done, 1)
    yield from T.dash(s, 1, 1, 1)
    yield from steer(s, 22.0, gnd, 2)
    yield from settle(s, 22.6, 1)
    yield from hop(s, 23.2, 27.0, 0.6)
    yield from run_to(s, 31, 1)


r.solution = sol24

# -----------------------------------------------------------------------------
r = room("26", "Foso Infinito", "D", "Puzle", 30, 26)
r.legacy = "19"
r.frame(top=2)
r.rect(0, 20, 3, 25, "#")                    # repisa de entrada
r.rect(4, 4, 4, 17, "#")                     # muro izquierdo del foso (se entra por abajo)
r.rect(4, 6, 4, 7, "P")                      # cara clara alta (mira a la derecha)
r.rect(4, 24, 9, 25, "#")
r.rect(5, 24, 8, 24, "P")                    # fondo claro del foso
r.rect(5, 2, 8, 3, "#")
r.rect(5, 3, 8, 3, "P")                      # techo claro del foso
r.rect(9, 12, 10, 23, "#")                   # muro derecho del foso (más bajo)
r.rect(11, 25, 23, 25, "^")
r.rect(24, 12, 29, 25, "#")                  # salida
r.put(15, 3, "G")
r.put(1, 19, "C")
r.entry = ("L", 20)
r.exit = ("R", 12)
r.skill = "El cañón infinito: caer en bucle entre el techo y el fondo, y en plena caída mover la salida a una pared alta"
r.notes = ["Azul en el fondo claro del foso, naranja en el techo claro: al caer en el fondo sales por el techo, otra vez",
           "hacia abajo, y cada vuelta más rápido hasta 24 u/s.",
           "En plena caída se dispara el naranja a la cara clara alta del muro izquierdo: la siguiente vez que entras",
           "por el fondo sales disparado hacia la derecha a 24 u/s, por encima del muro derecho del foso.",
           "El tiro horizontal pierde altura rápido (lección del Nivel 1): la salida está más abajo que la cara clara",
           "y el portal devuelve el dash para rematar con dash → o ↗. GEMA en lo alto del vuelo (dash ↗ temprano)."]
r.time_est = 25


def sol26(s):
    yield from run_to(s, 5.2, 1)
    yield from steer(s, 6.5, lambda q: q.y < 5.0, 2)
    yield from T.fire(s, "blue", 6.5, 1.5)
    yield from T.fire(s, "orange", 6.5, 22.5)
    yield from steer(s, 6.5, lambda q: q.teleports >= 2 and q.y < 16.0, 4)
    yield from T.fire(s, "orange", 4.95, 19.0)
    yield from steer(s, 6.5, lambda q: q.teleports >= 3, 4)
    yield from T.wait(s, 0.1)
    yield from T.dash(s, 1, 1, 1)
    yield from T.until(s, lambda q: gnd(q) and q.x > 24.2, 1, 0, 3)
    yield from run_to(s, 31, 1)


r.solution = sol26

# -----------------------------------------------------------------------------
r = room("27", "Engranes del Reloj", "D", "Híbrido", 30, 22)
r.legacy = "20"
r.frame(top=2)
r.rect(0, 19, 29, 21, "#")
r.rect(3, 19, 5, 19, "P")                    # piso claro de partida
r.rect(6, 16, 7, 18, "#")                    # escalón para ver el elevador desde arriba
r.rect(10, 19, 16, 21, ".")                  # foso del elevador
r.rect(10, 21, 16, 21, "^")
r.add("rail", pts=[(12, 19), (12, 10)], w=3, speed=8.0, pause=0.4, portal=["up"])
r.rect(8, 2, 8, 14, "#")                     # muro: el elevador solo se ve desde su lado
r.rect(8, 15, 8, 18, "H")
r.rect(21, 3, 29, 18, "#")                   # salida (16 tiles sobre el piso)
r.put(1, 18, "C")
r.entry = ("L", 19)
r.exit = ("R", 3)
r.skill = "La salida del portal va montada en un elevador rápido: entrar mientras sube suma su impulso"
r.notes = ["Detrás de las rejas, un elevador de engranes sube y baja rápido (8 u/s) con superficie clara arriba.",
           "Azul en el piso claro de partida; desde el escalón, naranja en el elevador entre las rejas cuando va abajo.",
           "Al pisar el azul sales por el elevador hacia arriba: si va subiendo, su velocidad se suma y el salto llega a",
           "la cornisa de la salida (16 tiles); si va bajando o quieto, no alcanza ni con el dash.",
           "El portal viaja con el elevador: se dispara una vez y se espera el momento de pisar el azul."]
r.time_est = 22


def sol27(s):
    yield from settle(s, 1.6)
    yield from T.fire(s, "blue", 4.0, 2.9)
    yield from hop(s, 5.0, 7.2, 0.4)
    yield from settle(s, 7.4)
    yield from T.until(s, lambda q: q.movers[0].y < 4.0 and q.movers[0].y > 2.0, 0, 0, 6)
    yield from T.fire(s, "orange", s.movers[0].x + 1.5, s.movers[0].y + 1.0)
    yield from T.until(s, lambda q: q.movers[0].vy > 1 and q.movers[0].y > 3.2 and q.movers[0].y < 3.6, 0, 0, 8)
    yield from steer(s, 4.0, lambda q: q.teleports > 0, 2)
    yield from T.wait(s, 0.16)
    yield from T.until(s, lambda q: q.vy < 3.0, 1, 0, 2)
    yield from T.dash(s, 1, 1, 1)
    yield from T.until(s, lambda q: gnd(q) and q.x > 21.2, 1, 0, 3)
    yield from run_to(s, 31, 1)


r.solution = sol27

# -----------------------------------------------------------------------------
r = room("28", "Barrera Arcana", "D", "Puzle", 40, 16)
r.legacy = "21"
r.frame(top=2)
r.rect(0, 7, 3, 15, "#")                     # repisa de entrada
r.rect(4, 13, 16, 15, "#")
r.rect(9, 13, 11, 13, "P")                   # piso claro A
r.rect(14, 8, 15, 12, "#")
r.rect(14, 8, 15, 8, "P")                    # pilar claro A
r.rect(17, 4, 23, 15, "#")                   # bloque del portal (cima = umbral)
r.rect(18, 2, 18, 3, "Z")                    # barrera arcana en el umbral
r.rect(24, 13, 31, 15, "#")
r.rect(29, 13, 31, 13, "P")                  # piso claro B
r.rect(32, 2, 32, 12, "H")                   # rejas
r.rect(32, 13, 36, 15, "#")
r.rect(33, 14, 36, 14, "^")
r.rect(33, 13, 36, 13, ".")
r.rect(34, 9, 35, 13, "#")
r.rect(34, 9, 35, 9, "P")                    # pilar claro B
r.rect(37, 4, 39, 15, "#")                   # salida
r.put(21, 3, "C")
r.put(1, 6, "C")
r.entry = ("L", 7)
r.exit = ("R", 4)
r.skill = "Dos pares de portales separados por una barrera que los borra"
r.new = ["Barrera arcana"]
r.notes = ["Primera mitad: desde la repisa, azul en el piso claro y naranja en la cima del pilar; al caer 6 tiles al azul",
           "se sale por el pilar a casi 24 u/s y se aterriza en el umbral (12 tiles arriba).",
           "En el umbral cuelga la barrera arcana: cruzarla borra los dos portales (checkpoint justo después).",
           "Segunda mitad: el pilar claro está detrás de rejas. Naranja ahí entre los barrotes, saltar al vacío y",
           "disparar el azul al piso claro de abajo en plena caída: se sale por el pilar hasta la salida.",
           "Sin portales, la repisa queda 12 tiles lejos del umbral y las rejas cierran el paso al final."]
r.time_est = 30


def sol28(s):
    yield from settle(s, 3.6)
    yield from T.fire(s, "blue", 10.0, 2.9)
    yield from T.fire(s, "orange", 14.9, 7.9)
    yield from run_to(s, 4.5, 1)
    yield from steer(s, 10.0, lambda q: q.teleports > 0, 3)
    yield from T.wait(s, 0.16)
    yield from steer(s, 19.5, gnd, 3)
    yield from settle(s, 23.6)
    yield from T.fire(s, "orange", 34.9, 6.9)
    yield from run_to(s, 24.4, 1)
    yield from steer(s, 30.0, lambda q: q.y < 9.0, 2)
    yield from T.fire(s, "blue", 30.0, 2.0)
    yield from steer(s, 30.0, lambda q: q.teleports > 1, 3)
    yield from T.wait(s, 0.16)
    yield from steer(s, 38.5, gnd, 3)
    yield from run_to(s, 41, 1)


r.solution = sol28

# -----------------------------------------------------------------------------
r = room("30", "El Péndulo Mayor", "D", "Híbrido", 30, 24)
r.legacy = "22"
r.frame(top=2)
r.rect(0, 8, 7, 23, "#")                     # repisa de entrada
r.rect(8, 8, 10, 8, "X")                     # piedra suelta: la tapa del tiro
r.rect(11, 12, 12, 23, "#")                  # pared derecha del tiro
r.rect(11, 9, 12, 11, "H")                   # rejas: el rayo pasa, el gato no
r.rect(11, 8, 12, 8, "^")
r.rect(8, 22, 10, 23, "#")
r.rect(8, 22, 10, 22, "P")                   # fondo claro del tiro (escondido bajo la piedra)
r.rect(13, 23, 18, 23, "^")
r.rect(19, 18, 20, 23, "#")
r.rect(19, 18, 20, 18, "P")                  # pilar claro
r.rect(21, 23, 24, 23, "^")
r.rect(25, 4, 29, 23, "#")                   # salida, 14 tiles sobre el pilar
r.add("pendulum", c=21, r=2, L=7.0, amp=55, period=2.4, offset=0.0)
r.put(1, 7, "C")
r.entry = ("L", 8)
r.exit = ("R", 4)
r.skill = "Abrir el par de portales antes de que se caiga tu piso, con el péndulo cortando la salida"
r.notes = ["La piedra suelta es la tapa del tiro: es la única entrada al fondo claro (si no se desmoronara, no habría",
           "forma de bajar). Al caer, dos disparos en plena caída: naranja al pilar claro entre las rejas (solo se ve",
           "desde dentro del tiro) y azul al fondo claro (14 tiles → 24 u/s).",
           "Se sale por el pilar a 24 u/s, ~10 tiles; el dash ↑ en la cima remata a la salida (14 sobre el pilar).",
           "El gran péndulo barre el aire sobre el pilar: hay que pisar la piedra en el compás correcto."]
r.time_est = 22


def sol30(s):
    yield from settle(s, 6.6)
    yield from T.until(s, lambda q: _p22_ok(q), 0, 0, 5)
    yield from run_to(s, 9.0, 1)
    yield from settle(s, 9.5)
    yield from T.until(s, lambda q: q.y < 15.5, 0, 0, 1.5)      # cae la piedra: naranja entre las rejas
    yield from T.fire(s, "orange", 19.9, 5.9)
    yield from T.until(s, lambda q: q.y < 11.0, 0, 0, 1.5)
    yield from T.fire(s, "blue", 9.5, 1.9)
    yield from steer(s, 9.5, lambda q: q.teleports > 0, 2)
    yield from T.until(s, lambda q: q.x > 23.0 or q.vy < 1.0, 1, 0, 2)
    yield from T.until(s, rising_done, 0, 0, 1)
    yield from T.dash(s, 0, 1, 1)
    yield from T.until(s, lambda q: gnd(q) and q.x > 25.2, 1, 0, 3)
    yield from run_to(s, 31, 1)


def _p22_ok(s, lead=1.25):
    # la hoja estará del lado izquierdo y subiendo cuando el gato salga por el pilar
    p = s.pendulums[0]
    a = p["amp"] * math.sin(2 * math.pi * (s.t + lead + p["offset"]) / p["period"])
    return a < -40


r.solution = sol30

# -----------------------------------------------------------------------------
r = room("31", "Salida del Reloj", "D", "Híbrido", 40, 28)
r.legacy = "23"
r.frame(top=2)
r.rect(0, 13, 2, 27, "#")                    # repisa de entrada
r.rect(5, 12, 7, 12, "n")                    # plataforma naranja (apagada al entrar)
r.rect(12, 11, 14, 11, "u")                  # plataforma azul
r.rect(21, 18, 23, 27, "#")                  # descanso (checkpoint), bajo: de aquí no se llega a la salida
r.rect(3, 27, 20, 27, "^")                   # 18 tiles de pinchos: sin las plataformas no se cruzan
r.rect(3, 2, 20, 7, "#")                     # techo bajo sobre los pinchos: no hay salto largo que valga
r.rect(24, 2, 25, 15, "#")                   # muro colgante: de la primera mitad no se ve el orbe
r.rect(24, 25, 39, 27, "#")
r.rect(26, 25, 27, 25, "P")                  # piso claro
r.rect(32, 20, 33, 24, "#")
r.rect(32, 20, 32, 21, "P")                  # cara clara (mira a la izquierda), a la altura de un salto
r.rect(32, 19, 33, 19, "^")
r.rect(25, 22, 28, 22, "u")                  # techo azul sobre el piso claro
r.put(30, 10, "o")                           # orbe al final del primer dash: el segundo remata
r.rect(34, 8, 39, 24, "#")                   # salida, 10 tiles sobre el descanso y 17 sobre el piso
r.put(22, 17, "C")
r.put(1, 12, "C")
r.entry = ("L", 13)
r.exit = ("R", 8)
r.skill = "Bloques de campana sobre pinchos y doble dash: portal que redirige ↑, orbe y dash ↗ que vuelve a cambiar los bloques"
r.notes = ["Primera mitad sobre 18 tiles de pinchos: saltar hacia la plataforma naranja apagada y encenderla con un dash",
           "en el aire; luego lo mismo hacia la azul (cada dash cambia cuál está encendida: no se puede saltar una).",
           "Checkpoint en el descanso, que queda bajo: la salida está 10 tiles más arriba.",
           "Segunda mitad: naranja en la cara clara (a media altura), azul en el piso claro. Salto + dash → a la cara: hace",
           "sonar la campana (el techo azul se apaga) y el portal lo convierte en un dash ↑ que pasa por donde estaba el",
           "techo. El portal devuelve el dash: ↗ en la cima hasta el orbe, y con el dash del orbe otro ↗ hasta la salida.",
           "Sin el orbe el vuelo + un dash se queda 2 tiles corto."]
r.time_est = 28


def sol31(s):
    yield from settle(s, 2.4)
    yield from T.jump(s, 1, 0.6)
    yield from T.until(s, lambda q: q.x > 3.6, 1, 0, 1)
    yield from T.dash(s, 1, 0, 1)
    yield from steer(s, 6.4, gnd, 2)
    yield from settle(s, 6.4, 1)
    yield from T.jump(s, 1, 0.6)
    yield from T.until(s, lambda q: q.x > 9.0, 1, 0, 1)
    yield from T.dash(s, 1, 0, 1)
    yield from steer(s, 13.2, gnd, 2)
    yield from settle(s, 13.2, 1)
    yield from hop(s, 14.0, 22.0, 0.5)
    yield from settle(s, 22.4, 1.5)
    yield from steer(s, 30.6, gnd, 3)
    yield from settle(s, 30.6)
    yield from T.fire(s, "orange", 32.0, 7.0)
    yield from T.fire(s, "blue", 26.9, 2.9)
    yield from T.jump(s, 0, 0.6)
    yield from T.until(s, rising_done, 0, 0, 1)
    yield from T.dash(s, 1, 0, 1)
    yield from T.until(s, lambda q: q.teleports > 0, 1, 0, 1)
    yield from T.until(s, lambda q: q.charges > 0 and not q.dashing and q.vy < 1.0, 0, 0, 2)
    yield from T.dash(s, 1, 1, 1)
    yield from T.until(s, lambda q: q.charges > 0 and not q.dashing, 1, 0, 1.5)   # orbe
    yield from T.dash(s, 1, 1, 1)
    yield from T.until(s, lambda q: gnd(q) and q.x > 34.2, 1, 0, 3)
    yield from run_to(s, 41, 1)


r.solution = sol31

# =============================================================================
# Salas nuevas del rediseño
# =============================================================================
r = room("25", "Galería de Espejos", "D", "Puzle", 46, 34)
r.beat = "presentar"
r.frame(top=2)
r.rect(0, 30, 21, 33, "#")                   # patio
r.rect(6, 30, 8, 30, "P")                    # piso claro
r.rect(22, 19, 33, 33, "#")                  # galería alta (11 tiles sobre el patio)
r.rect(26, 19, 28, 19, "P")                  # piso claro de la galería: no se ve desde abajo
r.put(10, 14, "/")                           # periscopio: espejo bajo el techo...
r.put(27, 14, "\\")                          # ...y espejo sobre la galería
r.rect(34, 33, 36, 33, "^")                  # pozo del ascensor
r.add("echo", a=(34, 19), b=(34, 10), w=3, h=1)
r.rect(37, 4, 45, 33, "#")                   # salida (15 tiles sobre la galería)
r.put(1, 29, "C")
r.put(23, 18, "C")
r.entry = ("L", 30)
r.exit = ("R", 4)
r.skill = "Espejo Arcano (el rayo da vuelta a la esquina) y Bloque de Eco (cada dash ↑ sube el ascensor 3 tiles)"
r.new = ["Espejo Arcano", "Bloque de Eco"]
r.notes = ["Mitad 1, sin muerte: la cima de la galería tiene piso claro, pero desde el patio no se ve.",
           "Disparar hacia el espejo del techo: el rayo sale derecho hacia el otro espejo y baja sobre la galería.",
           "Azul en el piso claro del patio; al dejarse caer en él se sale por la galería.",
           "Mitad 2: un Bloque de Eco hace de ascensor. Cada dash del gato lo desliza 3 tiles en la dirección del dash",
           "(si tiene componente en su riel): parado encima, dash ↑ y se cae de nuevo sobre él, 3 tiles más arriba.",
           "Tres dashes ↑ y desde ahí salto + dash ↗ a la salida (15 tiles sobre la galería; sin el eco no se llega)."]
r.time_est = 22


def sol25(s):
    yield from settle(s, 10.5)
    yield from T.fire(s, "orange", 10.6, 19.5)
    yield from T.fire(s, "blue", 7.5, 3.9)
    yield from T.jump(s, -1, 0.3)
    yield from steer(s, 7.5, lambda q: q.teleports > 0, 2)
    yield from T.until(s, gnd, 1, 0, 2)
    yield from settle(s, 35.5)
    for k in range(3):
        yield from T.dash(s, 0, 1, 0)
        yield from T.wait(s, 0.1)
        yield from T.until(s, gnd, 0, 0, 2)
        yield from T.wait(s, 0.04)
    yield from T.jump(s, 0, 0.6)
    yield from T.until(s, rising_done, 0)
    yield from T.dash(s, 1, 1, 1)
    yield from T.until(s, lambda q: gnd(q) and q.x > 37.2, 1, 0, 3)
    yield from run_to(s, 47, 1)


r.solution = sol25

# -----------------------------------------------------------------------------
r = room("29", "Puente Arcano", "D", "Híbrido", 50, 30)
r.beat = "combinar"
r.frame(top=2)
r.rect(0, 6, 5, 29, "#")                     # repisa alta
r.rect(5, 8, 5, 9, "P")                      # cara clara dentro del pozo (mira a la derecha)
r.rect(6, 28, 9, 29, "#")
r.rect(6, 28, 9, 28, "P")                    # fondo claro del pozo (22 tiles abajo)
r.rect(10, 12, 10, 29, "#")                  # pared derecha del pozo (más baja)
r.rect(13, 2, 13, 28, "V")                   # velo de prisa
r.rect(11, 29, 27, 29, "^")
r.rect(28, 18, 49, 29, "#")                  # salida (9 tiles bajo la salida del portal)
r.put(1, 5, "C")
r.entry = ("L", 6)
r.exit = ("R", 18)
r.skill = "Fling horizontal: caer 22 tiles a un portal y salir de lado a 24 u/s, cruzar el Velo de Prisa y rematar con dash"
r.new = ["Velo de Prisa"]
r.notes = ["El Velo de Prisa es una cortina de luz que solo se cruza a 23 u/s o más; el dash (22) rebota en él.",
           "Se baja al pozo y, cayendo, naranja en la cara clara de la pared y azul en el fondo: tras 22 tiles de caída",
           "(24 u/s) el portal escupe al gato hacia la derecha a toda velocidad. Cruza el velo, y el dash que devuelve el",
           "portal (velocidad conservada, sin gravedad) estira el vuelo sobre el foso de 17 tiles: el dash tarde corta la caída (idea del «Puente Arcano»).",
           "Ruta rápida: un hyperdash desde la repisa alta también llega al velo a más de 23 u/s."]
r.time_est = 16


def sol29(s):
    yield from run_to(s, 6.5, 1)
    yield from steer(s, 7.6, lambda q: q.y < 21.0, 2)
    yield from T.fire(s, "orange", 5.02, 21.0)
    yield from T.fire(s, "blue", 7.8, 1.9)
    yield from steer(s, 7.8, lambda q: q.teleports > 0, 3)
    yield from T.until(s, lambda q: q.x > 14.5, 1, 0, 1)
    yield from T.until(s, lambda q: q.y < 14.0, 1, 0, 1)
    yield from T.dash(s, 1, 0, 1)
    yield from T.until(s, lambda q: gnd(q) and q.x > 28.2, 1, 0, 3)
    yield from run_to(s, 51, 1)


def fast29(s):
    yield from run_to(s, 5.3, 1)
    yield from hyperdash(s)
    yield from T.until(s, lambda q: q.x > 14.5, 1, 0, 2)
    yield from T.until(s, lambda q: q.y < 15.0, 1, 0, 2)
    yield from T.dash(s, 1, 0, 1)
    yield from T.until(s, lambda q: gnd(q) and q.x > 28.2, 1, 0, 3)
    yield from run_to(s, 51, 1)


def hyperdash(s, d=1, hold=0.6):
    yield from T.dash(s, d, 0, d)
    yield from T.wait(s, 0.04)
    yield from T.jump(s, d, hold)
    yield from T.wait(s, 0.06)


r.solution = sol29
r.fast = fast29
r.fast_note = "hyperdash desde la repisa alta: cruza el velo a 25 u/s sin usar los portales"
