# -*- coding: utf-8 -*-
"""Zona A · Vestíbulo de Estandartes — calentamiento, velocidad básica y portales en carrera (salas 01-07)."""
from plano2 import room, feet, gnd, run_to, jump_at, land, steer, settle, rising_done, wait_phase, hop
import tas as T
import sim as S

# -----------------------------------------------------------------------------
r = room("01", "Puente de los Estandartes", "A", "Agilidad", 32, 14)
r.legacy = "01"
r.frame(top=2)
r.rect(0, 11, 5, 13, "#")                    # puente de entrada
r.rect(10, 11, 13, 13, "#")                  # tramo 2 (foso de 4)
r.rect(17, 9, 20, 13, "#")                   # tramo 3, 2 más alto
r.rect(29, 8, 31, 13, "#")                   # salida tras el gran foso (8 tiles)
r.rect(6, 13, 9, 13, "^").rect(14, 13, 16, 13, "^").rect(21, 13, 28, 13, "^")
r.rect(14, 2, 16, 5, "#").rect(14, 6, 16, 6, "v")   # almena con pinchos sobre el segundo foso
r.put(1, 10, "@")
r.entry = ("L", 11)
r.exit = ("R", 8)
r.skill = "Calentamiento: salto, salto con subida y salto + dash sobre el foso grande"
r.new = []
r.notes = ["Recordatorio rápido de lo que ya se sabe: foso de 4, foso de 3 con subida de 2 bajo una almena con pinchos",
           "(el salto completo pega en ella: hay que salir del borde y no antes) y foso de 8 que exige salto + dash.",
           "Banderas en las almenas: el viento todavía no sopla, solo adorna."]
r.time_est = 12


def sol01(s):
    yield from jump_at(s, 5.4, 1, 0.5)
    yield from land(s, 1)
    yield from jump_at(s, 13.5, 1, 0.5)
    yield from land(s, 1)
    yield from jump_at(s, 20.5, 1, 0.6)
    yield from T.until(s, rising_done, 1)
    yield from T.dash(s, 1, 0, 1)
    yield from land(s, 1)
    yield from run_to(s, 33, 1)


r.solution = sol01

# -----------------------------------------------------------------------------
r = room("02", "Rampa de Ladrillo Suelto", "A", "Agilidad", 28, 16)
r.legacy = "02"
r.frame(top=2)
r.rect(0, 13, 27, 15, "#")                   # piso seguro en toda la sala
r.rect(5, 11, 7, 11, "X")
r.rect(10, 9, 12, 9, "X")
r.rect(15, 7, 17, 7, "X")
r.rect(22, 5, 27, 12, "#")                   # bloque de salida
r.put(1, 12, "C")
r.entry = ("L", 13)
r.exit = ("R", 5)
r.skill = "Primeras piedras que se desmoronan, con piso seguro abajo"
r.new = ["Piedra que se desmorona"]
r.notes = ["Tres escalones de piedra suelta (X): al pisarlos tiemblan 0.5 s y caen; vuelven a los 2.5 s.",
           "Caer no mata: el piso de la sala ataja. Se aprende a no detenerse sobre la piedra suelta."]
r.time_est = 12


def sol02(s):
    yield from hop(s, 3.6, 6.2, 0.4)
    yield from hop(s, 7.4, 11.0, 0.5)
    yield from hop(s, 12.4, 16.0, 0.5)
    yield from hop(s, 17.4, 23.0, 0.5)
    yield from run_to(s, 29, 1)


r.solution = sol02

# -----------------------------------------------------------------------------
r = room("04", "Foso de la Muralla", "A", "Agilidad", 34, 14)
r.legacy = "03"
r.frame(top=2)
r.rect(0, 10, 4, 13, "#")                    # repisa de entrada
r.rect(7, 10, 9, 10, "X")
r.rect(12, 9, 13, 9, "X")
r.rect(16, 10, 17, 10, "X")
r.rect(20, 9, 22, 13, "#")                   # descanso firme
r.rect(23, 2, 33, 5, "#")                    # techo bajo de la segunda mitad
r.rect(23, 6, 30, 6, "v")
r.rect(25, 10, 26, 10, "X")
r.rect(28, 10, 29, 10, "X")
r.rect(31, 10, 33, 13, "#")                  # salida
r.rect(5, 13, 19, 13, "^").rect(23, 13, 30, 13, "^")
r.put(12, 5, "G")
r.put(1, 9, "C")
r.entry = ("L", 10)
r.exit = ("R", 10)
r.skill = "Cadena de piedras sueltas sobre el foso; después saltos cortos bajo un techo de pinchos"
r.notes = ["Primera mitad: tres tramos de piedra suelta sobre el vacío; no hay tiempo de pararse.",
           "Segunda mitad: techo de pinchos a 3.5 tiles del piso: el salto completo mata, hay que soltar el botón.",
           "GEMA secreta arriba del segundo tramo: salto + dash ↑ para tomarla y caer en el tercer tramo antes de que se desmorone."]
r.time_est = 18


def sol04(s):
    yield from hop(s, 4.3, 8.0, 0.3)
    yield from hop(s, 9.0, 12.5, 0.4)
    yield from T.jump(s, 0, 0.6)
    yield from T.until(s, lambda q: q.vy <= 3.0, 0)
    yield from T.dash(s, 0, 1)
    yield from T.until(s, lambda q: q.gems[0][2], 0, 0, 1.5)
    yield from steer(s, 16.9, gnd)
    yield from hop(s, 17.4, 21.0, 0.5)
    yield from hop(s, 22.6, 25.6, 0.1)
    yield from hop(s, 26.4, 28.6, 0.08)
    yield from hop(s, 29.4, 32.0, 0.08)
    yield from run_to(s, 35, 1)


r.solution = sol04

# -----------------------------------------------------------------------------
r = room("05", "Pasillo del Ventanal", "A", "Agilidad", 40, 24)
r.legacy = "04"
r.frame(top=2)
r.rect(0, 21, 5, 23, "#")                    # entrada
r.rect(4, 19, 5, 20, "#")                    # escalón
r.rect(6, 17, 8, 23, "#")                    # torreta B
r.rect(9, 23, 28, 23, "^")                   # foso mortal de 20 tiles: sin la ráfaga no se cruza
r.rect(29, 17, 33, 23, "#")                  # torreta C
r.rect(34, 23, 36, 23, "^")                  # foso bajo el riel
r.rect(37, 5, 39, 23, "#")                   # salida alta: 12 tiles sobre la torreta C
r.add("wind", rect=(9, 2, 28, 18), dx=1, speed=10.0, period=2.4, duty=1.6, offset=0.0)
r.add("rail", pts=[(34, 17), (34, 4)], w=2, speed=4.0, pause=0.4)
r.put(1, 20, "C")
r.entry = ("L", 21)
r.exit = ("R", 5)
r.skill = "Cruzar 20 tiles con la ráfaga a favor (salto + dash ↗ dentro del viento) y subir en el riel a una salida alta"
r.new = ["Ráfaga de viento", "Plataforma en riel"]
r.notes = ["Por los ventanales rotos entra viento hacia la derecha 1.6 s de cada 2.4 s (las banderas avisan).",
           "El foso mide 20 tiles y mata: sin la ráfaga no llega ni el salto + dash, ni el hyperdash, ni wavedash + dash.",
           "Con la ráfaga: salir del borde de la torreta B al empezar el viento y dash ↗ (cualquier momento entre 0.1 y 0.5 s).",
           "La salida está 12 tiles arriba de la torreta C (el salto + dash más alto llega a 9): hay que subir en el riel.",
           "Saltar del riel mientras sube suma su impulso: es la ruta rápida."]
r.time_est = 20


def sol05(s):
    yield from hop(s, 3.6, 5.0, 0.4)
    yield from hop(s, 5.2, 7.0, 0.4)
    yield from settle(s, 6.4)
    yield from wait_phase(s, 2.4, 0.0, 0.1)
    yield from run_to(s, 8.55, 1)
    yield from T.jump(s, 1, 0.6)
    yield from T.wait(s, 0.25)
    yield from T.dash(s, 1, 1, 1)
    yield from steer(s, 31.0, gnd, 4)
    yield from settle(s, 32.8)
    yield from T.until(s, lambda q: abs(q.movers[0].y - 6.0) < 0.05, 0, 0, 10)
    yield from steer(s, 35.0, lambda q: gnd(q) and q.riding is not None, 2)
    yield from T.until(s, lambda q: q.movers[0].y > 18.9, 0, 0, 8)
    yield from run_to(s, 41, 1)


r.solution = sol05

# -----------------------------------------------------------------------------
r = room("07", "Patio del Portón", "A", "Híbrido", 30, 16)
r.legacy = "05"
r.frame(top=2)
r.rect(0, 9, 12, 15, "#")                    # patio
r.rect(6, 9, 8, 9, "P")                      # piso claro del patio
r.rect(13, 2, 13, 9, "H")                    # rejas: el rayo pasa, el gato no
r.rect(13, 10, 13, 15, "#")
r.rect(25, 5, 29, 15, "#")                   # salida
r.rect(21, 7, 22, 7, "#")                    # cornisa de la gema
r.put(21, 6, "G")
r.rect(14, 15, 24, 15, "^")
r.add("rail", pts=[(15, 13), (15, 6)], w=4, speed=3.0, pause=0.6, portal=["up"])
r.put(1, 8, "C")
r.entry = ("L", 9)
r.exit = ("R", 5)
r.skill = "Superficie clara montada en una plataforma en riel, vista a través de las rejas"
r.new = ["Rejas", "Superficie clara móvil"]
r.notes = ["Las rejas cierran el patio: el gato no pasa, pero el rayo sí.",
           "Detrás sube y baja una plataforma con superficie clara arriba: cuando va baja se le puede disparar desde el patio.",
           "Portal azul en el piso claro del patio y naranja en la plataforma: el portal viaja con ella.",
           "Al pisar el azul sales hacia arriba desde la plataforma; hay que caer a un lado del portal (si no, te regresa al patio) y la plataforma te sube a la salida.",
           "GEMA en la cornisa del medio, de paso entre la plataforma y la salida."]
r.time_est = 20


def sol07(s):
    yield from settle(s, 12.5)
    yield from T.until(s, lambda q: 3.5 < q.movers[0].y < 4.5 and q.movers[0].vy > 0, 0, 0, 8)
    yield from T.fire(s, "orange", s.movers[0].x + 0.9, s.movers[0].y + 1.0)
    yield from T.fire(s, "blue", 7.5, 6.9)
    yield from T.until(s, lambda q: q.teleports > 0, -1, 0, 3)
    s.inp.mx = 0
    yield from T.wait(s, 0.16)
    yield from steer(s, 18.4, lambda q: gnd(q) and q.riding is not None, 3)
    yield from steer(s, 18.4, lambda q: q.movers[0].y >= 8.9, 6)
    yield from hop(s, 18.5, 21.6, 0.4)
    yield from hop(s, 22.5, 26.5, 0.5)
    yield from run_to(s, 31, 1)


r.solution = sol07

# =============================================================================
# Salas nuevas del rediseño (velocidad)
# =============================================================================
r = room("03", "Galería de Runas", "A", "Agilidad", 52, 24)
r.beat = "presentar"
r.frame(top=2)
r.rect(0, 12, 9, 23, "#")                    # repisa de salida
r.rect(6, 12, 9, 12, ")")                    # runa de impulso
r.rect(10, 2, 27, 9, "#")                    # techo de la galería (pasillo de 2 tiles)
r.rect(10, 12, 27, 12, "k")                  # senda de prisa (18 tiles)
r.rect(28, 12, 33, 23, "#")                  # pilar de descanso
r.rect(30, 12, 33, 12, ")")                  # segunda runa
r.rect(47, 12, 51, 23, "#")                  # salida (foso de 13 tiles)
r.rect(10, 22, 46, 23, "#")                  # fondo seguro (10 tiles abajo)
r.rect(10, 14, 11, 21, "#").rect(12, 16, 13, 21, "#").rect(14, 18, 15, 21, "#").rect(16, 20, 17, 21, "#")   # escalera de regreso
r.rect(34, 14, 35, 21, "#").rect(36, 16, 37, 21, "#").rect(38, 18, 39, 21, "#").rect(40, 20, 41, 21, "#")   # escalera de regreso 2
r.put(1, 11, "C")
r.entry = ("L", 12)
r.exit = ("R", 12)
r.skill = "Runa de Impulso y Senda de Prisa: correr a 16 u/s por la senda y saltar con impulso un foso de 13"
r.new = ["Runa de Impulso", "Senda de Prisa"]
r.notes = ["Sala sin muerte: caer deja en el fondo y una escalera regresa a la repisa.",
           "La runa deja al gato a 16 u/s; la senda solo sostiene a quien va a 10 u/s o más y encima no frena (salvo que presiones ←).",
           "El techo bajo de la galería impide cruzar saltando: solo la senda lleva al pilar (18 tiles).",
           "Segunda runa en el pilar: el salto con 16 u/s + dash cruza el foso de 13 tiles; el salto + dash normal llega a 11.6."]
r.time_est = 12


def sol03(s):
    yield from run_to(s, 33.4, 1, 6)
    yield from T.jump(s, 1, 0.6)
    yield from T.until(s, lambda q: q.vy <= -1.0, 1, 0, 2)
    yield from T.dash(s, 1, 0, 1)
    yield from T.until(s, lambda q: gnd(q) and q.x > 47.2, 1, 0, 3)
    yield from run_to(s, 53, 1)


r.solution = sol03

# -----------------------------------------------------------------------------
r = room("06", "Carrera del Portón", "A", "Híbrido", 50, 24)
r.beat = "combinar"
r.frame(top=2)
r.rect(0, 20, 16, 23, "#")                   # patio de abajo
r.rect(10, 20, 16, 20, ")")                  # runa hasta el portón
r.rect(17, 12, 17, 23, "#")                  # portón (cara clara hacia el patio)
r.rect(17, 18, 17, 19, "P")
r.rect(2, 7, 4, 9, "#")                      # atalaya (cara clara hacia la derecha)
r.rect(4, 8, 4, 9, "P")
r.rect(5, 10, 29, 10, "k")                   # senda de prisa alta
r.rect(18, 23, 33, 23, "^")                  # foso del portón
r.rect(34, 10, 49, 23, "#")                  # salida (foso de 4 tras la senda)
r.put(1, 19, "C")
r.entry = ("L", 20)
r.exit = ("R", 10)
r.skill = "Runa → portal de pared → senda: la velocidad entra por un portal y sale por el otro"
r.notes = ["Azul en la cara clara del portón, naranja en la atalaya de arriba (la senda deja pasar el rayo).",
           "Se corre por la runa (16 u/s) hacia el portón: el portal escupe al gato hacia la derecha, arriba, a la misma",
           "velocidad, justo sobre la senda de prisa. Sosteniendo → la senda no frena y lleva hasta la salida.",
           "La salida queda 10 tiles sobre el patio: sin portales no hay forma de subir. Al final de la senda, un salto",
           "corto sobre un foso de 4 (con la velocidad intacta llega sobrado)."]
r.time_est = 14


def sol06(s):
    yield from settle(s, 8.0)
    yield from T.fire(s, "blue", 16.9, 4.5)
    yield from T.fire(s, "orange", 4.99, 15.0)
    yield from run_to(s, 15.5, 1, 4)
    yield from T.until(s, lambda q: q.teleports > 0, 1, 0, 2)
    yield from run_to(s, 29.4, 1, 3)
    yield from T.jump(s, 1, 0.3)
    yield from T.until(s, lambda q: gnd(q) and q.x > 34.2, 1, 0, 3)
    yield from run_to(s, 51, 1)


r.solution = sol06


# ---- rutas técnicas (opcionales, para quien domine el hyperdash) ----
def _hyper(s, d=1, hold=0.6):
    yield from T.dash(s, d, 0, d)
    yield from T.wait(s, 0.04)
    yield from T.jump(s, d, hold)
    yield from T.wait(s, 0.06)


def fast01(s):
    yield from run_to(s, 5.2, 1)
    yield from _hyper(s)
    yield from T.until(s, lambda q: gnd(q) and q.x > 17.0, 1, 0, 3)
    yield from run_to(s, 20.4, 1)
    yield from _hyper(s)
    yield from T.until(s, lambda q: gnd(q) and q.x > 29.2, 1, 0, 3)
    yield from run_to(s, 33, 1)


_r = [x for x in __import__("plano2").ROOMS if x.id == "01"][0]
_r.fast = fast01
_r.fast_note = "dos hyperdash: del puente de entrada al tercer tramo y sobre el foso grande"


def fast05(s):
    yield from hop(s, 3.6, 5.0, 0.4)
    yield from hop(s, 5.2, 7.0, 0.4)
    yield from settle(s, 6.4)
    yield from wait_phase(s, 2.4, 0.0, 0.1)
    yield from run_to(s, 8.0, 1)
    yield from _hyper(s)
    yield from steer(s, 32.5, gnd, 4)
    yield from settle(s, 32.8)
    yield from T.until(s, lambda q: q.movers[0].y < 6.6 and q.movers[0].vy >= 0, 0, 0, 10)
    yield from steer(s, 35.0, lambda q: gnd(q) and q.riding is not None, 2)
    yield from T.until(s, lambda q: q.movers[0].y > 12.0, 0, 0, 6)
    yield from T.jump(s, 1, 0.6)
    yield from T.until(s, rising_done, 1, 0, 2)
    yield from T.dash(s, 1, 1, 1)
    yield from T.until(s, lambda q: gnd(q) and q.x > 37.2, 1, 0, 3)
    yield from run_to(s, 41, 1)


_r = [x for x in __import__("plano2").ROOMS if x.id == "05"][0]
_r.fast = fast05
_r.fast_note = "hyperdash dentro de la ráfaga y salto desde el riel a media subida (hereda su impulso) + dash ↗ a la salida"
