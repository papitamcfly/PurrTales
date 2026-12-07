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
r = room("38", "Campanario I", "F", "Híbrido largo", 40, 22)
r.legacy = "29"
r.frame(top=2)
r.rect(0, 12, 3, 21, "#")                    # repisa de entrada
r.rect(6, 12, 7, 12, "X")
r.rect(10, 11, 11, 11, "X")
r.add("gear", a=(14, 11), b=(14, 4), w=3)
r.rect(17, 4, 21, 21, "#")                   # campanario intermedio (checkpoint arriba)
r.rect(21, 8, 21, 9, "P")                    # cara clara (mira a la derecha)
r.rect(22, 20, 27, 21, "#")
r.rect(23, 20, 25, 20, "P")                  # fondo claro del pozo
r.rect(28, 21, 35, 21, "^")
r.rect(4, 21, 16, 21, "^")
r.put(31, 10, "o")
r.rect(36, 10, 39, 21, "#")                  # salida
r.put(19, 3, "C")
r.put(1, 11, "C")
r.entry = ("L", 12)
r.exit = ("R", 10)
r.skill = "Síntesis I: piedra suelta, engrane elevador, caída al portal y tiro horizontal rematado con orbe"
r.notes = ["Dos piedras sueltas sobre el vacío llevan al engrane, que sube 7 tiles hasta la cima del campanario intermedio",
           "(checkpoint). De ahí, salto al pozo de la derecha: en plena caída azul al fondo claro y naranja en la cara",
           "clara del campanario (mira a la derecha). 16 tiles de caída: se sale de la pared a 24 u/s hacia la derecha.",
           "El tiro cae rápido: el orbe a medio camino devuelve el dash y un dash ↗ deja en la salida."]
r.time_est = 30


def sol38(s):
    yield from hop(s, 3.4, 6.8, 0.4)
    yield from hop(s, 7.4, 10.8, 0.4)
    yield from hop(s, 11.4, 15.5, 0.4)
    yield from T.until(s, lambda q: q.movers[0].state == "pause", 0, 0, 3)
    yield from hop(s, 16.4, 19.0, 0.4)
    yield from settle(s, 21.4, 2)
    yield from run_to(s, 22.4, 1)
    yield from steer(s, 24.0, lambda q: q.y < 14.0, 2)
    yield from T.fire(s, "blue", 24.0, 1.5)
    yield from T.fire(s, "orange", 21.95, 13.0)
    yield from steer(s, 24.0, lambda q: q.teleports > 0, 3)
    yield from T.until(s, lambda q: q.x > 29.5, 1, 0, 2)
    yield from T.dash(s, 1, 1, 1)
    yield from T.until(s, lambda q: gnd(q) and q.x > 36.2, 1, 0, 3)
    yield from run_to(s, 41, 1)


r.solution = sol38

# -----------------------------------------------------------------------------
r = room("40", "Campanario II", "F", "Híbrido largo", 40, 22)
r.legacy = "30"
r.frame(top=2)
r.rect(0, 19, 39, 21, "#")
r.rect(15, 2, 18, 12, "#")                   # columna: el salón tiene techo alto solo al principio
r.add("armor", xmin=4, xmax=13, start=6, r=19)
r.add("pendulum", c=9, r=2, L=15.6, amp=35, period=2.4, offset=0.0)
r.rect(20, 2, 20, 18, "u")                   # muro azul
r.rect(26, 19, 27, 19, "P")                  # piso claro
r.rect(30, 15, 31, 18, "#")
r.rect(30, 17, 30, 18, "P")                  # cara clara (mira a la izquierda)
r.rect(25, 12, 28, 12, "n")                  # techo naranja (apagado al entrar)
r.put(27, 7, "o")
r.rect(32, 6, 39, 18, "#")                   # salida
r.put(9, 9, "G")
r.put(17, 18, "C")
r.put(1, 18, "C")
r.entry = ("L", 19)
r.exit = ("R", 6)
r.skill = "Síntesis II: armadura bajo el péndulo, bloques de campana y dash redirigido con el orden correcto de campanadas"
r.notes = ["Salón con una armadura que patrulla bajo un péndulo gigante: hay que seguirla y derribarla por la espalda",
           "cuando la hoja va del otro lado. GEMA arriba del péndulo: salto + dash ↑ justo detrás de la hoja.",
           "Checkpoint. El muro azul se cruza con un dash: esa campanada enciende el techo naranja sobre el piso claro.",
           "Naranja en la cara clara, azul en el piso claro. El dash → hacia la cara apaga el techo naranja (segunda",
           "campanada) y el portal lo convierte en dash ↑ que pasa por el orbe; dash ↗ a la salida.",
           "Si se hace un dash de más antes, el techo queda encendido y el tiro choca: hay que contar las campanadas."]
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
    yield from T.until(s, lambda q: q.charges > 0 and not q.dashing and q.vy < 4.0, 0, 0, 2)
    yield from T.dash(s, 1, 1, 1)
    yield from T.until(s, lambda q: gnd(q) and q.x > 32.2, 1, 0, 3)
    yield from run_to(s, 41, 1)


r.solution = sol40

# -----------------------------------------------------------------------------
r = room("41", "La Niebla Maldita", "F", "Persecución", 28, 26)
r.legacy = "31"
r.frame(top=2)
r.rect(0, 23, 27, 25, "#")
r.rect(6, 20, 8, 20, "X")
r.rect(11, 17, 13, 17, "X")
r.rect(16, 14, 18, 14, "X")
r.rect(21, 11, 24, 11, "#")                  # descanso 1
r.put(19, 7, "O")                            # orbe doble
r.rect(12, 6, 14, 6, "X")
r.put(17, 2, "O")
r.rect(24, 4, 27, 22, "#")                   # salida
r.rect(21, 11, 23, 22, "#")
r.add("fog", row=26, speed=2.5, delay=1.0)
r.put(22, 10, "C")
r.put(1, 22, "C")
r.entry = ("L", 23)
r.exit = ("R", 4)
r.skill = "Persecución: la Niebla Maldita sube desde abajo; piedras sueltas y orbes dobles hasta la cima"
r.new = ["Niebla Maldita", "Orbe doble"]
r.notes = ["La niebla morada empieza a subir un segundo después de entrar (2.5 u/s) y tocarla mata.",
           "Tres piedras sueltas en escalera hasta el descanso (checkpoint: la niebla vuelve a empezar desde abajo).",
           "Del descanso hacia la izquierda: orbe doble (deja DOS dashes) y dash ↖ a la cuarta piedra suelta;",
           "de ahí, salto al segundo orbe doble bajo el techo y dos dash → seguidos hasta la cornisa de salida.",
           "No hay tiempo para pensar: es ejecución pura."]
r.time_est = 20


def sol41(s):
    yield from hop(s, 4.4, 7.0, 0.4)
    yield from hop(s, 8.6, 12.0, 0.5)
    yield from hop(s, 13.6, 17.0, 0.5)
    yield from hop(s, 18.6, 22.5, 0.5)
    yield from T.jump(s, -1, 0.6)
    yield from T.until(s, rising_done, -1)
    yield from T.dash(s, -1, 1, -1)
    yield from T.until(s, lambda q: not q.dashing, -1, 0, 1)
    yield from steer(s, 13.4, gnd, 2)
    yield from T.jump(s, 1, 0.6)
    yield from T.until(s, lambda q: q.charges >= 2 or gnd(q), 1, 0, 1)
    yield from T.dash(s, 1, 0, 1)
    yield from T.until(s, lambda q: not q.dashing, 1, 0, 1)
    yield from T.dash(s, 1, 0, 1)
    yield from T.until(s, lambda q: not q.dashing, 1, 0, 1)
    yield from T.until(s, lambda q: gnd(q) and q.x > 24.2, 1, 0, 2)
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
r.rect(17, 13, 21, 13, ")")                  # runa hacia el cañón
r.add("gong", c=13, r=11)
r.add("cannon", c=22, r=12, dir=(1, 0))
r.rect(23, 27, 33, 27, "^")
r.rect(30, 2, 30, 15, "Q")                   # rejas rúnicas
r.rect(34, 16, 47, 27, "#")                  # salida
r.put(1, 5, "C")
r.entry = ("L", 6)
r.exit = ("R", 16)
r.skill = "Gong de Prisa: golpearlo a 23 u/s o más abre las rejas rúnicas 3 campanadas; fling de portal y cañón"
r.new = ["Gong de Prisa y rejas rúnicas"]
r.notes = ["El Gong de Prisa cuelga a la salida del pozo: solo suena si se le pega a 23 u/s o más (el dash no basta).",
           "Bajando por el pozo: naranja en la cara clara de la pared, azul en el fondo. El fling sale a 24 u/s, golpea el",
           "gong y las rejas rúnicas de la salida se abren durante 3 campanadas (3.6 s; tic-tac en la última).",
           "La runa lleva al Cañón de Campana, que dispara → en el siguiente medio golpe por encima del foso y entre las",
           "rejas abiertas. Ruta rápida: saltar el pozo y un hyperdash ← en la galería también hace sonar el gong."]
r.time_est = 16


def sol39(s):
    yield from run_to(s, 6.5, 1)
    yield from steer(s, 7.6, lambda q: q.y < 19.0, 2)
    yield from T.fire(s, "orange", 5.02, 18.0)
    yield from T.fire(s, "blue", 7.8, 1.9)
    yield from steer(s, 7.8, lambda q: q.teleports > 0, 3)
    yield from T.until(s, lambda q: q.captured is not None, 1, 0, 3)
    yield from T.until(s, lambda q: q.captured is None, 0, 0, 1)
    yield from T.until(s, lambda q: gnd(q) and q.x > 34.2, 1, 0, 3)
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
    yield from T.until(s, lambda q: gnd(q) and q.x > 34.2, 1, 0, 3)
    yield from run_to(s, 49, 1)


def hyperdash_f(s, d=1, hold=0.6):
    yield from T.dash(s, d, 0, d)
    yield from T.wait(s, 0.04)
    yield from T.jump(s, d, hold)
    yield from T.wait(s, 0.06)


r.solution = sol39
r.fast = fast39
r.fast_note = "saltar el pozo y hacer sonar el gong con un hyperdash ← desde la galería"
