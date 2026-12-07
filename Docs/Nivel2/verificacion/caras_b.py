# -*- coding: utf-8 -*-
"""Caras B: una sala opcional por zona, más difícil, con campanillas fugaces y un cascabel."""
from plano2 import (room, feet, gnd, run_to, jump_at, land, steer, settle, rising_done, wait_phase, hop,
                    climb_out, chimney, touching)
import tas as T
import sim as S
import sim2 as S2


def hyperdash(s, d=1, hold=0.6):
    yield from T.dash(s, d, 0, d)
    yield from T.wait(s, 0.04)
    yield from T.jump(s, d, hold)
    yield from T.wait(s, 0.06)


def bside(rid, name, zone, kind, w, h, access):
    r = room(rid, name, zone, kind, w, h)
    r.optional = True
    r.access = access
    r.beat = "cara B"
    return r


# -----------------------------------------------------------------------------
r = bside("AB", "Carrera de Campanillas", "A", "Cara B · velocidad", 58, 16, "06")
r.frame(top=2)
r.rect(0, 10, 5, 15, "#")
r.rect(2, 10, 5, 10, ")")
r.rect(6, 10, 17, 10, "k")                   # senda 1
r.rect(18, 10, 21, 15, "#")
r.rect(18, 10, 21, 10, ")")
r.rect(22, 10, 33, 10, "k")                  # senda 2
r.rect(38, 8, 49, 8, "k")                    # senda 3, dos tiles más arriba tras un foso
r.rect(38, 8, 39, 8, ")")                    # runa al llegar: el salto pierde velocidad en el aire
r.rect(50, 8, 57, 15, "#")                   # salida
r.rect(6, 15, 17, 15, "^").rect(22, 15, 49, 15, "^")
r.add("rush", pts=[(9, 9), (15, 9), (26, 9), (32, 9), (42, 7), (46, 7)], limit=2.6)
r.put(52, 7, "G")
r.put(1, 9, "C")
r.entry = ("L", 10)
r.exit = ("R", 10)
r.exit = ("R", 8)
r.skill = "Seis campanillas fugaces sobre tres sendas de prisa: 2.6 s desde la primera, sin frenar nunca"
r.notes = ["Se entra por un pasadizo detrás de los estandartes de la sala 06.",
           "Todo es senda de prisa sobre pinchos: frenar es caer. Las runas devuelven los 16 u/s entre senda y senda.",
           "Al final de la senda 2, salto CORTO a la senda 3 (dos tiles más arriba) para caer en su runa de entrada:",
           "el salto largo pasa por encima de la runa y aterriza en la senda ya sin velocidad.",
           "Las campanillas van a ras de la senda: tocar la primera arranca 2.6 s; si no se juntan todas, se reinician.",
           "Premio: el cascabel de la zona A."]
r.time_est = 10


def solAB(s):
    yield from run_to(s, 33.5, 1, 6)
    yield from T.jump(s, 1, 0.2)
    yield from T.until(s, lambda q: gnd(q) and q.x > 38.5, 1, 0, 2)
    yield from run_to(s, 59, 1)


r.solution = solAB

# -----------------------------------------------------------------------------
r = bside("BB", "Chimenea del Éter", "B", "Cara B · sin piso", 24, 40, "15")
r.frame(top=2)
r.rect(0, 2, 0, 39, "#").rect(1, 2, 1, 35, ">")       # pared izquierda con pinchos
r.rect(0, 36, 5, 39, "#")                             # repisa de entrada
r.rect(22, 7, 23, 39, "#").rect(21, 7, 21, 38, "<")   # pared derecha con pinchos
r.rect(17, 6, 23, 6, "#")                             # cornisa de salida (30 tiles arriba)
r.rect(6, 39, 21, 39, "^")
r.add("bubble", c=8, r=34)
r.add("bubble", c=8, r=19)
r.put(14, 12, "O")
r.add("rush", pts=[(8, 27), (11, 15), (15, 11), (15, 5)], limit=2.2)
r.put(19, 3, "G")
r.put(2, 35, "C")
r.entry = ("L", 36)
r.spawn_override = (2.8, 4.0 + 0.426)
r.exit = ("R", 6)
r.skill = "Chimenea de 30 tiles con paredes de pinchos: dos burbujas, un orbe doble y cuatro campanillas en 2.2 s"
r.notes = ["Se entra por la rejilla rota del techo de la sala 15.",
           "Burbuja ↑ hasta la segunda burbuja, que dispara ↗; en el aire, el orbe doble deja dos dashes: ↑ y ↗ hasta",
           "la cornisa. Las paredes son de pinchos: apuntar mal la burbuja es morir.",
           "Premio: el cascabel de la zona B."]
r.time_est = 8


def solBB(s):
    yield from settle(s, 4.2)
    yield from T.jump(s, 1, 0.2)
    yield from T.until(s, lambda q: q.captured is not None, 1, 0, 1)
    yield from T.until(s, lambda q: q.captured is None, 0, 1, 1)
    yield from T.until(s, lambda q: q.captured is not None, 0, 1, 2)
    yield from T.until(s, lambda q: q.captured is None, 1, 1, 1)
    yield from T.until(s, lambda q: any(e[0] == "orbe" for e in q.events), 0, 0, 2)
    yield from T.dash(s, 0, 1, 0)
    yield from T.until(s, lambda q: not q.dashing, 0, 0, 1)
    yield from T.until(s, lambda q: q.vy < 4.0, 0, 0, 1)
    yield from T.dash(s, 1, 1, 1)
    yield from T.until(s, lambda q: gnd(q) and q.x > 17.4, 1, 0, 3)
    yield from run_to(s, 25, 1)


r.solution = solBB

# -----------------------------------------------------------------------------
r = bside("CB", "Pista de Escarcha", "C", "Cara B · técnica", 66, 18, "22")
r.frame(top=2)
r.rect(0, 10, 10, 17, "#")
r.rect(0, 10, 10, 10, "i")                   # pista de escarcha
r.rect(26, 10, 33, 17, "#")
r.rect(26, 10, 33, 10, "i")
r.rect(44, 8, 44, 17, "#")                   # pilar del centinela, en medio del vuelo
r.add("armor", xmin=44, xmax=44, r=8, face=1)
r.rect(52, 10, 65, 17, "#")                  # salida
r.rect(11, 17, 25, 17, "^").rect(34, 17, 43, 17, "^").rect(45, 17, 51, 17, "^")
r.add("rush", pts=[(15, 7), (22, 7), (37, 6), (50, 7)], limit=2.0)
r.put(47, 6, "G")
r.put(1, 9, "C")
r.entry = ("L", 10)
r.exit = ("R", 10)
r.skill = "Hyperdash sin perder la velocidad: escarcha, salto a 25 u/s y un centinela derribado en pleno vuelo"
r.notes = ["Se entra por la armería vacía detrás de la cerradura de la sala 22.",
           "Hyperdash desde la pista; en la escarcha del descanso no se frena; salto a 25 u/s.",
           "A mitad del foso largo hay un centinela de espaldas en un pilar: el dash que lo derriba devuelve el dash",
           "para el último tramo. Cuatro campanillas en 2 s marcan la línea.",
           "Premio: el cascabel de la zona C."]
r.time_est = 8


def solCB(s):
    yield from run_to(s, 10.4, 1, 3)
    yield from hyperdash(s)
    yield from T.until(s, lambda q: gnd(q) and q.x > 26.0, 1, 0, 3)
    yield from run_to(s, 33.4, 1)
    yield from T.jump(s, 1, 0.6)
    yield from T.until(s, lambda q: q.x > 40.4, 1, 0, 2)
    yield from T.dash(s, 1, 0, 1)
    yield from T.until(s, lambda q: not q.dashing, 1, 0, 1)
    yield from T.until(s, lambda q: q.vy < -2.0, 1, 0, 1)
    yield from T.dash(s, 1, 0, 1)
    yield from T.until(s, lambda q: gnd(q) and q.x > 52.2, 1, 0, 3)
    yield from run_to(s, 67, 1)


r.solution = solCB

# -----------------------------------------------------------------------------
r = bside("DB", "El Reloj Roto", "D", "Cara B · puzle", 40, 24, "31")
r.frame(top=2)
r.rect(0, 20, 17, 23, "#")                   # patio
r.rect(4, 20, 6, 20, "P")                    # piso claro
r.rect(18, 23, 23, 23, "^")
r.rect(24, 9, 39, 23, "#")                   # galería alta (11 tiles arriba)
r.rect(30, 9, 32, 9, "p")                    # superficie de campana: portal solo mientras suena
r.put(10, 4, "/")
r.put(31, 4, "\\")
r.rect(20, 2, 20, 8, "u")                    # muro de campana azul en el camino del rayo
r.put(34, 5, "G")
r.put(1, 19, "C")
r.entry = ("L", 20)
r.exit = ("R", 9)
r.skill = "Periscopio de espejos, bloque de campana y superficie de campana: un portal con 1.2 s de vida"
r.notes = ["Se entra por la esfera rota del reloj de la sala 31.",
           "El rayo del periscopio choca con un muro de campana azul: un dash cualquiera lo apaga (y enciende los naranjas).",
           "La cima de la galería es superficie de campana: solo acepta portal mientras suena (1.2 s de cada 2.4 s) y al",
           "callarse cierra el portal. Hay que disparar el naranja por el periscopio al inicio de la campanada, el azul",
           "al piso claro y dejarse caer antes de que se calle.",
           "Premio: el cascabel de la zona D."]
r.time_est = 18


def solDB(s):
    yield from settle(s, 13.5)
    yield from T.dash(s, -1, 0, 0)
    yield from T.until(s, lambda q: not q.dashing, 0, 0, 1)
    yield from settle(s, 10.5)
    yield from wait_phase(s, 2.4, 0.02, 0.2)
    yield from T.fire(s, "orange", 10.6, 19.5)
    yield from T.fire(s, "blue", 5.5, 3.9)
    yield from T.jump(s, -1, 0.3)
    yield from steer(s, 5.5, lambda q: q.teleports > 0, 2)
    yield from T.until(s, gnd, 1, 0, 2)
    yield from run_to(s, 41, 1)


r.solution = solDB

# -----------------------------------------------------------------------------
r = bside("EB", "Ojo del Huracán", "E", "Cara B · aire", 48, 30, "37")
r.frame(top=2)
r.rect(0, 26, 7, 29, "#")                    # piso de entrada
r.add("cannon", c=5, r=25, dir=(0, 1))
r.add("lowgrav", rect=(0, 2, 33, 13))        # la levedad solo arriba: del piso no se llega a ella sin el cañón
r.add("wind", rect=(8, 3, 33, 12), dx=-1, speed=6.0, period=2.4, duty=1.2, offset=1.2)   # ráfagas en contra
r.rect(8, 29, 33, 29, "^")
r.rect(34, 14, 47, 29, "#")                  # bloque de salida, 28 tiles más allá del cañón...
r.rect(33, 15, 33, 28, "<")                  # ...con pinchos en la pared
r.add("rush", pts=[(5, 14), (9, 4), (15, 5), (24, 3), (28, 6)], limit=3.6)
r.put(31, 9, "G")
r.put(1, 25, "C")
r.entry = ("L", 26)
r.exit = ("R", 14)
r.skill = "Cañón ↑ a la levedad y vuelo largo contra las ráfagas sobre 26 tiles de pinchos"
r.notes = ["Se entra por la ventana rota de la sala 37.",
           "Del piso no se alcanza la zona de levedad (empieza 12 tiles arriba): el cañón dispara ↑ y deja al gato flotando",
           "bajo la bóveda. Sin la levedad no hay forma de cruzar los 26 tiles de pinchos: con ella el gato planea → y el",
           "dash ↗ (recargado por el cañón) se estira muchísimo. Las ráfagas en contra (6 u/s, medio compás sí y medio no)",
           "lo frenan. La pared de la salida tiene pinchos: hay que llegar por encima.",
           "Cinco campanillas en 3.6 s a lo largo del vuelo. Premio: el cascabel de la zona E."]
r.time_est = 10


def solEB(s):
    yield from T.until(s, lambda q: q.captured is not None, 1, 0, 2)
    yield from T.until(s, lambda q: q.captured is None, 0, 0, 1)
    yield from T.until(s, lambda q: q.y > 22.0, 1, 0, 3)
    yield from T.until(s, lambda q: q.vy < 0 and q.y < 20.8, 1, 0, 4)     # planear → y dash ↗ ya bajando
    yield from T.dash(s, 1, 1, 1)
    yield from T.until(s, lambda q: gnd(q) and q.x > 34.2, 1, 0, 6)
    yield from run_to(s, 49, 1)


r.solution = solEB

# -----------------------------------------------------------------------------
r = bside("FB", "Huida por el Campanario", "F", "Cara B · persecución", 28, 40, "41")
r.frame(top=2)
r.rect(0, 36, 27, 39, "#")                   # piso
r.rect(8, 33, 12, 33, "=")                   # andamios
r.rect(12, 30, 16, 30, "=")
r.rect(2, 27, 8, 27, "#")
r.rect(4, 27, 6, 27, "P")                    # piso claro a media altura
r.rect(0, 5, 1, 12, "#")
r.rect(1, 7, 1, 8, "P")                     # cara clara arriba a la izquierda (mira a la derecha)
r.rect(6, 11, 27, 12, "#")                   # balcón de las campanas
r.add("cannon", c=18, r=10, dir=(1, 0))
r.add("gong", c=22, r=10)
r.rect(25, 2, 25, 10, "Q")
r.add("fog", row=39, speed=2.5, delay=1.5)
r.put(21, 10, "G")
r.put(1, 35, "C")
r.entry = ("L", 36)
r.exit = ("R", 11)
r.skill = "Persecución: la niebla sube y el portal es la única salida; el cañón hace sonar el gong que abre las rejas"
r.notes = ["Se entra por la trampilla del techo de la sala 41.",
           "La niebla sube a 2.5 u/s. Dos andamios llevan a una repisa con piso claro, pero el balcón está 16 tiles más",
           "arriba: azul en el piso de la repisa, naranja en la cara clara de arriba a la izquierda (se ve por el hueco",
           "junto al balcón) y dejarse caer al azul. El portal escupe al gato sobre el balcón, lejos de la niebla.",
           "El cañón del balcón dispara → en el medio golpe a 26 u/s: suena el gong y las rejas se abren al paso.",
           "Premio: el cascabel de la zona F."]
r.time_est = 12


def solFB(s):
    yield from hop(s, 7.0, 10.0, 0.6)
    yield from hop(s, 11.6, 14.0, 0.6)
    yield from T.jump(s, -1, 0.6)
    yield from steer(s, 7.4, gnd, 2)
    yield from settle(s, 7.6, 1)
    yield from T.fire(s, "orange", 1.98, 32.0)
    yield from T.fire(s, "blue", 5.0, 12.9)
    yield from T.jump(s, -1, 0.3)
    yield from steer(s, 5.0, lambda q: q.teleports > 0, 2)
    yield from T.until(s, lambda q: q.captured is not None, 1, 0, 3)
    yield from T.until(s, lambda q: q.captured is None, 0, 0, 1)
    yield from run_to(s, 29, 1)


r.solution = solFB
