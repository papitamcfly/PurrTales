# -*- coding: utf-8 -*-
"""Zona F · Campanario — síntesis, gong, persecución y la azotea (salas 38-42)."""
import math
from plano2 import (room, feet, gnd, run_to, jump_at, land, steer, settle, rising_done, wait_phase, hop,
                    climb_out, chimney, touching)
import tas as T
import sim as S
import sim2 as S2
from zona_e import bounce, grab

# -----------------------------------------------------------------------------
r = room("38", "Campanario I", "F", "Híbrido largo", 50, 26)
r.legacy = "29"
r.frame(top=2)
r.rect(0, 16, 3, 25, "#")                    # repisa de entrada
r.rect(4, 25, 19, 25, "^")
r.rect(11, 16, 12, 16, "X")                  # piedra suelta: único apoyo entre la repisa y el engrane
r.add("gear", a=(19, 15), b=(19, 4), w=3)
r.rect(22, 4, 26, 25, "#")                   # campanario intermedio (checkpoint arriba)
r.rect(26, 6, 26, 7, "P")                    # cara clara (mira a la derecha)
r.rect(27, 24, 31, 25, "#")
r.rect(28, 24, 30, 24, "P")                  # fondo claro del pozo
r.rect(32, 25, 45, 25, "^")
r.rect(46, 11, 49, 25, "#")                  # salida, 19 tiles más allá del campanario
r.put(24, 3, "C")
r.put(1, 15, "C")
r.entry = ("L", 16)
r.exit = ("R", 11)
r.skill = "Síntesis I: piedra suelta, engrane elevador, caída al portal y tiro horizontal rematado con dash"
r.notes = ["Una piedra suelta a medio vacío es el único apoyo hasta el engrane (16 tiles de pinchos).",
           "El engrane sube 11 tiles hasta la cima del campanario intermedio (checkpoint): el salto + dash no llega.",
           "De ahí, salto al pozo de la derecha: en plena caída azul al fondo claro y naranja en la cara clara del",
           "campanario (mira a la derecha). 20 tiles de caída: se sale de la pared a 24 u/s hacia la derecha.",
           "La salida está 19 tiles más allá: dejándose caer del campanario no se alcanza; el tiro sí, rematado con",
           "el dash ↗ que devuelve el portal."]
r.time_est = 30


def sol38(s):
    yield from hop(s, 3.4, 11.8, 0.6)
    yield from hop(s, 12.4, 19.0, 0.6)
    yield from settle(s, 19.0, 1.5)
    yield from T.until(s, lambda q: q.movers[0].state == "pause" and q.y > 20, 0, 0, 5)
    yield from hop(s, 20.4, 23.5, 0.4)
    yield from settle(s, 26.4, 2)
    yield from run_to(s, 27.4, 1)
    yield from steer(s, 29.0, lambda q: q.y < 14.0, 2)
    yield from T.fire(s, "blue", 29.0, 1.9)
    yield from T.fire(s, "orange", 26.95, 19.0)
    yield from steer(s, 29.0, lambda q: q.teleports > 0, 3)
    yield from T.until(s, lambda q: q.x > DASH38, 1, 0, 2)
    yield from T.dash(s, 1, 1, 1)
    yield from T.until(s, lambda q: gnd(q) and q.x > 46.2, 1, 0, 3)
    yield from run_to(s, 51, 1)


DASH38 = 36.0
r.solution = sol38

# -----------------------------------------------------------------------------
r = room("40", "Campanario II", "F", "Híbrido largo", 40, 26)
r.legacy = "30"
r.frame(top=2)
r.rect(0, 23, 39, 25, "#")
r.rect(15, 2, 18, 16, "#")                   # columna: el salón tiene techo alto solo al principio
r.add("armor", xmin=4, xmax=13, start=6, r=23)
r.rect(0, 2, 14, 5, "#")                     # techo del salón
r.add("pendulum", c=9, r=6, L=15.6, amp=35, period=2.4, offset=0.0)
r.rect(20, 2, 20, 22, "u")                   # muro azul
r.rect(26, 23, 27, 23, "P")                  # piso claro
r.rect(30, 19, 31, 22, "#")
r.rect(30, 21, 30, 22, "P")                  # cara clara (mira a la izquierda)
r.rect(30, 18, 31, 18, "^")                  # pinchos en la cima del pilar
r.rect(25, 20, 28, 20, "n")                  # techo naranja bajo (apagado al entrar)
r.put(30, 8, "o")                            # orbe al final del primer dash tras el portal
r.rect(32, 6, 39, 22, "#")                   # salida, 17 tiles sobre el piso
r.put(9, 13, "G")
r.put(17, 22, "C")
r.put(1, 22, "C")
r.entry = ("L", 23)
r.exit = ("R", 6)
r.skill = "Síntesis II: armadura bajo el péndulo, bloques de campana y dash redirigido con el orden correcto de campanadas"
r.notes = ["Salón con una armadura que patrulla bajo un péndulo gigante: hay que seguirla y derribarla por la espalda",
           "cuando la hoja va del otro lado. GEMA arriba del péndulo: salto + dash ↑ justo detrás de la hoja.",
           "Checkpoint. El muro azul se cruza con un dash: esa campanada enciende el techo naranja sobre el piso claro.",
           "Naranja en la cara clara, azul en el piso claro. El dash → hacia la cara apaga el techo naranja (segunda",
           "campanada) y el portal lo convierte en dash ↑. El portal devuelve el dash: ↗ en la cima hasta el orbe y,",
           "con el dash del orbe, otro ↗ a la salida (17 tiles sobre el piso: sin el orbe no llega).",
           "Si se hace un dash de más antes, el techo queda encendido y el tiro choca: hay que contar las campanadas.",
           "El techo naranja está bajo y la cima del pilar tiene pinchos: no sirven de escalón hacia la salida."]
r.time_est = 32


def blade30(s, dt=0.0):
    p = s.pendulums[0]
    return p["amp"] * math.sin(2 * math.pi * (s.t + dt + p["offset"]) / p["period"])


def sol40(s):
    yield from settle(s, 2.2)
    yield from T.until(s, lambda q: q.armors[0]["facing"] > 0 and 6.5 < q.armors[0]["x"] < 9.0 and
                       blade30(q) > 12 and blade30(q, 0.5) > 12, 0, 0, 16)
    yield from T.until(s, lambda q: q.armors[0]["x"] - q.x < 3.0, 1, 0, 4)
    yield from T.dash(s, 1, 0, 1)
    yield from T.until(s, lambda q: not q.armors[0].get("alive", True), 1, 0, 1)
    yield from settle(s, 3.5, 2)
    yield from T.until(s, lambda q: blade30(q, -0.02) < 0 <= blade30(q), 0, 0, 4)
    yield from run_to(s, 8.5, 1)
    yield from T.jump(s, 0, 0.6)
    yield from T.until(s, rising_done, 0)
    yield from T.dash(s, 0, 1)
    yield from T.until(s, lambda q: q.gems[0][2], 0, 0, 1)
    yield from T.until(s, lambda q: q.vy < 0, 1, 0, 1)
    yield from steer(s, 17.0, gnd, 3)
    yield from settle(s, 17.0)
    yield from T.dash(s, 1, 0, 1)
    yield from T.until(s, lambda q: not q.dashing, 1)
    yield from settle(s, 28.8)
    yield from T.fire(s, "orange", 30.0, 4.0)
    yield from T.fire(s, "blue", 27.0, 2.9)
    yield from T.dash(s, 1, 0, 1)
    yield from T.until(s, lambda q: q.teleports > 0, 1, 0, 1)
    yield from T.until(s, lambda q: q.charges > 0 and not q.dashing and q.vy < 1.0, 0, 0, 2)
    yield from T.dash(s, 1, 1, 1)
    yield from T.until(s, lambda q: q.charges > 0 and not q.dashing, 1, 0, 1.5)   # orbe
    yield from T.dash(s, 1, 1, 1)
    yield from T.until(s, lambda q: gnd(q) and q.x > 32.2, 1, 0, 3)
    yield from run_to(s, 41, 1)


r.solution = sol40

# -----------------------------------------------------------------------------
r = room("41", "La Niebla Maldita", "F", "Persecución", 28, 40)
r.legacy = "31"
r.frame(top=2)
r.rect(0, 37, 27, 39, "#")
r.rect(6, 34, 8, 34, "X")
r.rect(11, 31, 13, 31, "X")
r.rect(16, 28, 18, 28, "X")
r.rect(20, 25, 22, 36, "#")                  # descanso
r.put(18, 21, "O")                           # orbe doble 1
r.rect(14, 15, 16, 15, "X")                  # cuarta piedra suelta, 10 tiles sobre el descanso
r.put(18, 11, "O")                           # orbe doble 2
r.rect(23, 5, 27, 36, "#")                   # salida, 10 tiles sobre la cuarta piedra
r.add("fog", row=40, speed=3.5, delay=1.0)
r.put(21, 24, "C")
r.put(1, 36, "C")
r.entry = ("L", 37)
r.exit = ("R", 5)
r.skill = "Persecución vertical: la Niebla Maldita sube desde abajo; piedras sueltas y orbes dobles hasta la cima"
r.new = ["Niebla Maldita", "Orbe doble"]
r.notes = ["La niebla morada empieza a subir un segundo después de entrar (3.5 u/s) y tocarla mata.",
           "Tres piedras sueltas en escalera hasta el descanso (checkpoint: la niebla vuelve a empezar desde abajo).",
           "Cada tramo siguiente sube 10 tiles: el salto + dash (≈9) no alcanza; el orbe doble deja DOS dashes y sí.",
           "Salto ← al orbe doble, dos dash ↑ y a la cuarta piedra suelta; salto al segundo orbe doble, dash ↑ y",
           "dash ↗ a la cornisa de salida."]
r.time_est = 22


def sol41(s):
    yield from hop(s, 4.4, 7.0, 0.4)
    yield from hop(s, 8.6, 12.0, 0.5)
    yield from hop(s, 13.6, 17.0, 0.5)
    yield from hop(s, 18.6, 21.4, 0.5)
    yield from settle(s, 21.0, 1)
    yield from T.jump(s, -1, 0.6)
    yield from T.until(s, lambda q: q.charges >= 2, -1, 0, 1)        # orbe doble 1
    yield from T.dash(s, 0, 1, 0)
    yield from T.until(s, lambda q: not q.dashing, 0, 0, 1)
    yield from T.dash(s, 0, 1, 0)
    yield from T.until(s, lambda q: not q.dashing, 0, 0, 1)
    yield from T.until(s, lambda q: q.y > 26.2, 0, 0, 1)
    yield from steer(s, 15.5, gnd, 2)
    yield from T.jump(s, 1, 0.6)
    yield from T.until(s, lambda q: q.charges >= 2, 1, 0, 1)         # orbe doble 2
    yield from T.dash(s, 0, 1, 1)
    yield from T.until(s, lambda q: not q.dashing, 1, 0, 1)
    yield from T.dash(s, 1, 1, 1)
    yield from T.until(s, lambda q: gnd(q) and q.x > 23.2, 1, 0, 2)
    yield from run_to(s, 29, 1)


r.solution = sol41

# -----------------------------------------------------------------------------
r = room("42", "Azotea de la Torre", "F", "Descanso", 32, 14)
r.legacy = "32"
r.frame(top=2)
r.rect(0, 11, 31, 13, "#")
r.rect(8, 10, 9, 10, "=")
r.put(26, 10, "M")
r.put(1, 10, "C")
r.entry = ("L", 11)
r.exit = ("R", 11)
r.skill = "Llegada: cielo estrellado, la Hechicera y el adelanto del villano de la Fortaleza"
r.notes = ["Nada mata. La azotea bajo el cielo estrellado: la campana mayor deja de sonar.",
           "La Hechicera espera junto a la meta; escena corta y adelanto del villano de la Fortaleza (Nivel 3).",
           "Al tocar la meta se guardan gemas, tiempo y muertes y se vuelve al mapa."]
r.time_est = 15


def sol42(s):
    yield from run_to(s, 33, 1)


r.solution = sol42

# =============================================================================
# Salas nuevas del rediseño
# =============================================================================
r = room("39", "El Gong Mayor", "F", "Híbrido", 48, 28)
r.beat = "combinar"
r.frame(top=2)
r.rect(0, 6, 5, 27, "#")                     # repisa alta
r.rect(5, 9, 5, 10, "P")                     # cara clara dentro del pozo (mira a la derecha)
r.rect(6, 26, 9, 27, "#")
r.rect(6, 26, 9, 26, "P")                    # fondo claro del pozo
r.rect(10, 14, 10, 27, "#")
r.rect(12, 13, 22, 27, "#")                  # galería del gong
r.add("gong", c=13, r=11)
r.add("cannon", c=22, r=12, dir=(1, 0))
r.rect(23, 27, 37, 27, "^")
r.rect(30, 2, 30, 26, "Q")                   # rejas rúnicas de techo a pinchos: no se pasa por debajo
r.rect(38, 15, 47, 27, "#")                  # salida, 15 tiles más allá de la galería
r.put(1, 5, "C")
r.entry = ("L", 6)
r.exit = ("R", 15)
r.skill = "Gong de Prisa: golpearlo a 23 u/s o más abre las rejas rúnicas 3 campanadas; fling de portal y cañón"
r.new = ["Gong de Prisa y rejas rúnicas"]
r.notes = ["El Gong de Prisa cuelga a la salida del pozo: solo suena si se le pega a 23 u/s o más (el dash no basta).",
           "Bajando por el pozo: naranja en la cara clara de la pared, azul en el fondo. El fling sale a 24 u/s, golpea el",
           "gong y las rejas rúnicas se abren durante 3 campanadas (3.6 s; tic-tac en la última). Van de techo a pinchos.",
           "El Cañón de Campana dispara → en el siguiente medio golpe entre las rejas abiertas; la salida está 15 tiles",
           "más allá (el salto + dash no llega): el cañón recarga el dash y un dash ↗ al final del vuelo remata.",
           "Ruta rápida: saltar el pozo y un hyperdash ← en la galería también hace sonar el gong."]
r.time_est = 16


def sol39(s):
    yield from run_to(s, 6.5, 1)
    yield from steer(s, 7.6, lambda q: q.y < 19.0, 2)
    yield from T.fire(s, "orange", 5.02, 18.0)
    yield from T.fire(s, "blue", 7.8, 1.9)
    yield from steer(s, 7.8, lambda q: q.teleports > 0, 3)
    yield from T.until(s, lambda q: q.captured is not None, 1, 0, 3)
    yield from T.until(s, lambda q: q.captured is None, 0, 0, 1)
    yield from T.until(s, lambda q: q.t > q.launch_until, 1, 0, 1)
    yield from T.dash(s, 1, 1, 1)
    yield from T.until(s, lambda q: gnd(q) and q.x > 38.2, 1, 0, 3)
    yield from run_to(s, 49, 1)


def fast39(s):
    yield from run_to(s, 5.5, 1)
    yield from T.jump(s, 1, 0.6)
    yield from T.until(s, lambda q: gnd(q) and q.x > 12.3, 1, 0, 3)
    yield from settle(s, 16.4)
    yield from hyperdash_f(s, -1)
    yield from T.until(s, lambda q: any(e[0] == "gong" for e in q.events), -1, 0, 1)
    yield from T.until(s, lambda q: q.captured is not None, 1, 0, 3)
    yield from T.until(s, lambda q: q.captured is None, 0, 0, 1)
    yield from T.until(s, lambda q: q.t > q.launch_until, 1, 0, 1)
    yield from T.dash(s, 1, 1, 1)
    yield from T.until(s, lambda q: gnd(q) and q.x > 38.2, 1, 0, 3)
    yield from run_to(s, 49, 1)


def hyperdash_f(s, d=1, hold=0.6):
    yield from T.dash(s, d, 0, d)
    yield from T.wait(s, 0.04)
    yield from T.jump(s, d, hold)
    yield from T.wait(s, 0.06)


r.solution = sol39
r.fast = fast39
r.fast_note = "saltar el pozo y hacer sonar el gong con un hyperdash ← desde la galería"
