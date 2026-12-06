# -*- coding: utf-8 -*-
"""ZONA B · Conductos del Abismo (Salas 07–13): Mixto H/V, Conductos de Energía (E) y Orbes Oscuros (O)."""
from plano import room, feet
from helpers import (
    gnd, air, touching, rising_done, run_to, jump_at, land, steer,
    climb, kick_up_single, wall_bounce, wavedash, hyperdash, wait_conduit_off,
)
import tas as T


# --- SALA 07: Pozo de Energía (24x20, B:12 -> L:15) ---
r = room("07", "Pozo de Energía", "B", "Intro Conducto (E)", 24, 20)
r.frame(top=2, bottom=2, right=2)
r.rect(0, 0, 1, 10, "#")            # muro izquierdo superior (hueco salida L:15 en filas 11..14)
r.rect(0, 15, 5, 19, "#")           # suelo salida izquierda
r.open_bottom_safe(12)              # entrada B:12 con sello OneWay '=' en fila 19
r.rect(10, 14, 15, 14, "=")         # plataforma intermedia 1 (y=6)
r.rect(6, 10, 10, 10, "=")          # plataforma auxiliar alta
r.add_conduit(11, 16, 13, 16, on_t=1.20, off_t=1.40, phase=0.0)   # Conducto 1 pulsante (3 tiles, y=3..4)
r.add_conduit(6, 13, 8, 13, on_t=1.20, off_t=1.40, phase=1.3)     # Conducto 2 alternado antes de la salida
r.put(14, 17, "C")
r.entry = ("B", 12)
r.exit = ("L", 15)
r.skill = "Introducción al Conducto de Energía (E): leer el ciclo ON/OFF (1.20s / 1.40s) al subir y girar a la izquierda"
r.notes = [
    "Entrada vertical `B:12` sellada con `=` anti-bucle; el jugador aterriza seguro y observa los haces de energía.",
    "Los dos conductos `E` (3 tiles de ancho c/u) pulsan en contrafase: espera la ventana OFF para saltar y cruzar a la izquierda."
]
r.time_est = 20


def sol07(s):
    yield from steer(s, 12.5, gnd)
    yield from wait_conduit_off(s, 0, 0.30)
    yield from T.jump(s, 0, 0.55)
    yield from T.until(s, lambda q: q.vy <= 1.0, 0, 0, 1.5)
    yield from T.dash(s, 0, 1, 0)
    yield from steer(s, 12.0, lambda q: gnd(q) and feet(q) > 5.5)
    yield from wait_conduit_off(s, 1, 0.30)
    yield from jump_at(s, 10.2, -1, 0.35)
    yield from steer(s, 3.0, gnd)
    yield from run_to(s, -1.0, -1)


r.solution = sol07


# --- SALA 08: Galería de Conductos (30x16, R:13 -> L:13) ---
r = room("08", "Galería de Conductos", "B", "Velocidad + Conductos (E)", 30, 16)
r.frame(top=2)
r.rect(25, 13, 29, 15, "#")         # entrada derecha
r.rect(5, 14, 24, 15, "~")          # canal de lava arcana
r.rect(18, 12, 20, 15, "#")         # pilar 1
r.rect(10, 12, 12, 15, "#")         # pilar 2
r.rect(0, 13, 4, 15, "#")           # salida izquierda
# Conductos horizontales pulsantes bloqueando la ruta aérea si están ON
r.add_conduit(21, 9, 23, 9, on_t=1.20, off_t=1.40, phase=0.0)     # sobre foso 1
r.add_conduit(14, 9, 16, 9, on_t=1.20, off_t=1.40, phase=1.3)     # sobre foso 2
r.add_conduit(6, 9, 8, 9, on_t=1.20, off_t=1.40, phase=0.0)       # sobre foso 3
r.put(15, 11, "K")                  # cráneo bajo el conducto 2 para recargar dash
r.put(28, 12, "C")
r.entry = ("R", 13)
r.exit = ("L", 13)
r.skill = "Carrera hacia la izquierda sincronizando saltos y dashes con los ciclos de 3 conductos de energía"
r.notes = [
    "Tres conductos de 3 tiles alternan su fase sobre el río de lava; puedes esperar el pulso o pasar por debajo usando el cráneo `K`."
]
r.time_est = 20


def sol08(s):
    yield from run_to(s, 26.0, -1)
    yield from wait_conduit_off(s, 0, 0.25)
    yield from jump_at(s, 25.1, -1, 0.50)
    yield from steer(s, 19.2, gnd)
    yield from wait_conduit_off(s, 1, 0.25)
    yield from jump_at(s, 18.2, -1, 0.30)
    yield from T.until(s, lambda q: q.x <= 17.2, -1, 0, 2.0)
    yield from T.dash(s, -1, 0, -1)     # atraviesa K (15.5, 4.5)
    yield from steer(s, 11.0, gnd)
    yield from wait_conduit_off(s, 2, 0.25)
    yield from jump_at(s, 10.2, -1, 0.50)
    yield from T.until(s, lambda q: q.x <= 8.0, -1, 0, 2.0)
    yield from T.dash(s, -1, 0, -1)
    yield from land(s, -1)
    yield from run_to(s, -1.0, -1)


r.solution = sol08


# --- SALA 09: Orbes del Abismo (28x16, R:13 -> L:13) · GEMA 3 ---
r = room("09", "Orbes del Abismo", "B", "Intro Orbe Oscuro (O)", 28, 16)
r.frame(top=2)
r.rect(23, 13, 27, 15, "#")
r.rect(5, 14, 22, 15, "~")
r.rect(14, 12, 17, 15, "#")         # isla central segura
r.rect(0, 13, 4, 15, "#")
r.rect(14, 7, 17, 7, "=")           # plataforma alta para la Gema #3
r.add_orb(20, 10, 20, 6, speed=4.0, phase=0.0)   # Orbe 1 patrulla vertical sobre foso derecho
r.add_orb(9, 10, 9, 6, speed=4.0, phase=1.0)     # Orbe 2 patrulla vertical sobre foso izquierdo
r.add_orb(13, 4, 18, 4, speed=3.5, phase=0.5)    # Orbe 3 custodia la Gema #3
r.put(15, 5, "G")                   # GEMA 3
r.put(26, 12, "C")
r.entry = ("R", 13)
r.exit = ("L", 13)
r.skill = "Introducción al Orbe Oscuro (O): proyectil móvil letal incluso durante el dash; leer ventanas de paso"
r.notes = [
    "Los Orbes Oscuros (`O`) NO pueden destruirse con dash: esquívalos leyendo su patrulla vertical/horizontal.",
    "Gema #3: sube a la plataforma alta `=` central (fila 7), esquiva el orbe superior y salta hacia la salida izquierda."
]
r.time_est = 22


def sol09(s):
    yield from run_to(s, 23.8, -1)
    # Esperar a que Orbe 1 suba (y > 8.2) para pasar por debajo con salto + dash
    yield from T.until(s, lambda q: q.orbs[0].y > 8.3, 0, 0, 4.0)
    yield from jump_at(s, 23.2, -1, 0.45)
    yield from T.until(s, lambda q: q.x <= 21.2, -1, 0, 2.0)
    yield from T.dash(s, -1, 0, -1)
    yield from steer(s, 15.5, gnd)
    # Esperar a que Orbe 2 suba (y > 8.3)
    yield from T.until(s, lambda q: q.orbs[1].y > 8.3, 0, 0, 4.0)
    yield from jump_at(s, 14.3, -1, 0.50)
    yield from T.until(s, lambda q: q.x <= 11.0, -1, 0, 2.0)
    yield from T.dash(s, -1, 0, -1)
    yield from land(s, -1)
    yield from run_to(s, -1.0, -1)


r.solution = sol09


# --- SALA 10: Cámara de Compuertas (26x22, R:19 -> T:12) ---
r = room("10", "Cámara de Compuertas", "B", "Mixta en L (R→T)", 26, 22)
r.frame(top=2, bottom=2, left=2)
r.rect(24, 0, 25, 14, "#")          # muro derecho (entrada R:19 en filas 15..18)
r.rect(20, 19, 25, 21, "#")         # plataforma de entrada derecha
r.rect(6, 20, 19, 21, "~")          # foso de lava
r.rect(2, 19, 6, 21, "#")           # base izquierda
r.rect(3, 19, 5, 19, "P")           # portal en suelo izquierdo
r.open_top(12)                      # salida T:12 (cols 11..14)
r.rect(2, 5, 2, 12, "W")            # muro escalable izquierdo
r.rect(9, 2, 9, 8, "W")             # muro escalable central superior
r.rect(16, 2, 16, 4, "W")           # dintel derecho del tiro superior (libre filas 5..14 para entrar desde portal)
r.rect(10, 14, 15, 14, "=")         # descanso central
r.rect(10, 8, 15, 8, "=")           # plataforma alta bajo T:12
r.rect(10, 19, 13, 21, "#")         # isla central en la lava
r.rect(11, 19, 13, 19, "P")         # superficie portal central
r.rect(23, 5, 23, 8, "P")           # superficie portal alta en muro derecho (y=13..17)
r.add_orb(17, 17, 17, 13, speed=3.5, phase=0.0)
r.add_conduit(11, 5, 13, 5, on_t=1.20, off_t=1.40, phase=0.0)
r.put(24, 18, "C")
r.entry = ("R", 19)
r.exit = ("T", 12)
r.portal_required = True
r.skill = "Transición R→T: sortear orbe y lava, abrir portales para subir al tiro central y cruzar el conducto superior"
r.notes = [
    "Combina orbe oscuro en la entrada con ascenso por portales/wall-jump y un conducto pulsante bajo el vano `T:12`."
]
r.time_est = 25


def sol10(s):
    yield from run_to(s, 21.0, -1)
    yield from T.until(s, lambda q: q.orbs[0].y > 7.5, 0, 0, 4.0)
    yield from jump_at(s, 20.2, -1, 0.50)
    yield from T.until(s, lambda q: q.x <= 18.0, -1, 0, 2.0)
    yield from T.dash(s, -1, 0, -1)
    yield from steer(s, 11.2, gnd)      # aterriza en isla central (y=3)
    yield from T.hold(s, 0, 0, 0.04)
    yield from T.fire(s, "blue", 12.5, 2.95)
    yield from T.fire(s, "orange", 23.05, 15.5)  # pared derecha alta mirando a la izquierda
    yield from jump_at(s, 11.5, 1, 0.35)
    yield from steer(s, 12.5, lambda q: q.teleports > 0, 3.0)
    yield from T.wait(s, 0.14)
    yield from T.dash(s, -1, 0, -1)     # remata el salto hacia '=' fila 8 (y=14)
    yield from steer(s, 13.0, lambda q: gnd(q) and feet(q) > 13.5)
    yield from run_to(s, 12.5, -1)
    yield from T.wait(s, 0.06)
    yield from wait_conduit_off(s, 0, 0.30)
    yield from T.jump(s, 0, 0.55)
    yield from T.until(s, lambda q: q.vy <= 1.0, 0, 0, 1.5)
    yield from T.dash(s, 0, 1, 0)
    yield from T.until(s, lambda q: q.y > 22.2, 0, 0, 2.0)


r.solution = sol10


# --- SALA 11: Chimenea Eléctrica (24x20, B:12 -> L:16) ---
r = room("11", "Chimenea Eléctrica", "B", "Vertical + Conductos (E) + K", 24, 20)
r.frame(top=2, bottom=2, right=2)
r.rect(0, 0, 1, 11, "#")            # salida L:16 en filas 12..15
r.rect(0, 16, 4, 19, "#")
r.open_bottom_safe(12)              # entrada B:12 con '=' anti-bucle
r.rect(9, 2, 9, 9, "W")             # muro izquierdo alto (libre filas 10..15 para girar a la izquierda)
r.rect(16, 2, 16, 17, "W")          # muro derecho de la chimenea
r.rect(10, 13, 15, 13, "=")         # plataforma 1 (y=7)
r.rect(11, 6, 15, 6, "=")           # plataforma 2 (alta)
r.add_conduit(11, 16, 13, 16, on_t=1.10, off_t=1.50, phase=0.0)   # haz bajo (y=3..4)
r.add_conduit(11, 8, 13, 8, on_t=1.10, off_t=1.50, phase=1.3)     # haz alto (y=11..12)
r.add_conduit(5, 14, 7, 14, on_t=1.10, off_t=1.50, phase=0.6)     # haz en la salida
r.put(7, 12, "K")                   # cráneo para cruzar rápido hacia L:16
r.put(14, 17, "C")
r.entry = ("B", 12)
r.exit = ("L", 16)
r.skill = "Ascenso corto entre conductos alternados + caída controlada y dash por cráneo hacia la salida izquierda"
r.notes = [
    "El jugador sube desde `B:12`, sortea el conducto bajo hacia la repisa central y gira a la izquierda atravesando `K`."
]
r.time_est = 22


def sol11(s):
    yield from steer(s, 12.5, gnd)
    yield from wait_conduit_off(s, 0, 0.30)
    yield from T.jump(s, 0, 0.55)
    yield from T.until(s, lambda q: q.vy <= 1.0, 0, 0, 1.5)
    yield from T.dash(s, 0, 1, 0)
    yield from steer(s, 11.5, lambda q: gnd(q) and feet(q) > 6.5)
    yield from T.wait(s, 0.06)
    yield from wait_conduit_off(s, 2, 0.30)
    yield from jump_at(s, 10.6, -1, 0.25)
    yield from T.until(s, lambda q: q.x <= 9.2, -1, 0, 2.0)
    yield from T.dash(s, -1, 0, -1)     # atraviesa K (7.5, 7.5)
    yield from land(s, -1)
    yield from run_to(s, -1.0, -1)


r.solution = sol11


# --- SALA 12: Corredor del Vacío (32x16, R:13 -> L:13) · GEMA 4 ---
r = room("12", "Corredor del Vacío", "B", "Velocidad + O + E + K", 32, 16)
r.frame(top=2)
r.rect(27, 13, 31, 15, "#")         # entrada derecha
r.rect(5, 14, 26, 15, "~")          # gran foso de lava
r.rect(15, 12, 18, 15, "#")         # isla central
r.rect(0, 13, 4, 15, "#")           # salida izquierda
r.put(23, 10, "K")                  # cráneo 1
r.put(11, 9, "K")                   # cráneo 2 (a altura de salto desde isla central)
r.put(7, 9, "K")                    # cráneo 3 encadenado
r.add_orb(20, 11, 20, 6, speed=4.0, phase=0.0)
r.add_conduit(12, 7, 14, 7, on_t=1.20, off_t=1.40, phase=0.0)
# GEMA 4 arriba a la derecha de la isla central (sobre plataforma alta)
r.rect(16, 6, 18, 6, "=")
r.put(17, 4, "G")                   # GEMA 4
r.put(30, 12, "C")
r.entry = ("R", 13)
r.exit = ("L", 13)
r.skill = "Combinación de alta velocidad hacia la izquierda: cráneos flotantes, orbe oscuro vertical y conducto pulsante"
r.notes = [
    "Combina todas las mecánicas de Zona B en un sprint fluido hacia la izquierda.",
    "Gema #4: desde la isla central, salta + dash vertical (↑) hacia el balcón `=` (fila 6) para recoger la gema."
]
r.time_est = 24


def sol12(s):
    yield from run_to(s, 27.6, -1)
    yield from T.until(s, lambda q: q.orbs[0].y > 8.5, 0, 0, 4.0)
    yield from jump_at(s, 27.2, -1, 0.45)
    yield from T.until(s, lambda q: q.x <= 25.2, -1, 0, 2.0)
    yield from T.dash(s, -1, 0, -1)     # K1 (23.5, 5.5)
    yield from steer(s, 16.5, gnd)      # aterriza en isla central
    yield from T.wait(s, 0.06)
    yield from wait_conduit_off(s, 0, 0.25)
    yield from jump_at(s, 15.2, -1, 0.35)
    yield from T.until(s, lambda q: q.x <= 13.4, -1, 0, 2.0)
    yield from T.dash(s, -1, 0, -1)     # K2 (11.5, 6.5)
    yield from T.until(s, lambda q: not q.dashing, -1, 0, 1.0)
    yield from T.wait(s, 0.06)
    yield from T.dash(s, -1, 0, -1)     # K3 (7.5, 6.5)
    yield from land(s, -1)
    yield from run_to(s, -1.0, -1)


r.solution = sol12


# --- SALA 13: Compuerta del Torreón (26x18, R:15 -> T:10) ---
r = room("13", "Compuerta del Torreón", "B", "Mixta (R→T) + C", 26, 18)
r.frame(top=2, left=2)
r.rect(21, 15, 25, 17, "#")         # entrada derecha
r.rect(13, 16, 20, 17, "~")         # foso de lava
r.rect(2, 15, 12, 17, "#")          # vestíbulo del torreón
r.open_top(10)                      # salida T:10 hacia Zona C (Torreón Interior)
r.rect(6, 2, 6, 11, "W")            # muro izquierdo del tiro
r.rect(13, 2, 13, 11, "W")          # muro derecho del tiro
r.rect(7, 11, 12, 11, "=")          # plataforma intermedia (y=7)
r.rect(7, 6, 12, 6, "=")            # plataforma superior bajo T:10 (y=12)
r.add_orb(17, 13, 17, 9, speed=3.5, phase=0.0)
r.add_conduit(8, 7, 10, 7, on_t=1.20, off_t=1.40, phase=0.5)  # haz bajo plataforma superior (y=10..11)
r.put(24, 14, "C")
r.put(4, 14, "C")                   # checkpoint de entrada al Torreón Interior
r.entry = ("R", 15)
r.exit = ("T", 10)
r.skill = "Cierre de Zona B: cruzar el foso custodiado por un orbe y escalar el pórtico hacia el Torreón Interior"
r.notes = [
    "Marca la entrada a Zona C con un segundo checkpoint al pie del tiro vertical `T:10`."
]
r.time_est = 22


def sol13(s):
    yield from run_to(s, 21.8, -1)
    yield from T.until(s, lambda q: q.orbs[0].y > 7.5, 0, 0, 4.0)
    yield from jump_at(s, 21.1, -1, 0.50)
    yield from T.until(s, lambda q: q.x <= 18.0, -1, 0, 2.0)
    yield from T.dash(s, -1, 0, -1)
    yield from steer(s, 10.0, gnd)
    yield from T.wait(s, 0.06)
    yield from wait_conduit_off(s, 0, 0.55)
    yield from T.jump(s, 0, 0.55)
    yield from T.until(s, lambda q: q.vy <= 1.0, 0, 0, 1.5)
    yield from T.dash(s, 0, 1, 0)
    yield from steer(s, 10.5, lambda q: gnd(q) and feet(q) > 6.5)
    yield from T.wait(s, 0.06)
    yield from wait_conduit_off(s, 0, 0.55)
    yield from T.jump(s, 0, 0.55)
    yield from T.until(s, lambda q: q.vy <= 1.0, 0, 0, 1.5)
    yield from T.dash(s, 0, 1, 0)
    yield from steer(s, 10.5, lambda q: gnd(q) and feet(q) > 11.5)
    yield from T.wait(s, 0.06)
    yield from T.jump(s, 0, 0.55)
    yield from T.until(s, lambda q: q.vy <= 1.0, 0, 0, 1.5)
    yield from T.dash(s, 0, 1, 0)
    yield from T.until(s, lambda q: q.y > 18.2, 0, 0, 2.0)


r.solution = sol13
