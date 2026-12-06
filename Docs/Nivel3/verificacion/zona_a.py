# -*- coding: utf-8 -*-
"""ZONA A · Puente de Obsidiana (Salas 01–06): Entrada rápida sobre lava arcana, portales y cráneos flotantes."""
from plano import room, feet
from helpers import (
    gnd, air, touching, rising_done, run_to, jump_at, land, steer,
    climb, kick_up_single, wall_bounce, wavedash, hyperdash,
)
import tas as T


# --- SALA 01: Portón de Obsidiana (26x16, L:13 -> R:13) ---
r = room("01", "Portón de Obsidiana", "A", "Portales + Lava", 26, 16)
r.frame(top=2)
r.rect(0, 13, 6, 15, "#")
r.rect(7, 14, 18, 15, "~")          # foso de lava arcana
r.rect(11, 10, 14, 15, "#")         # pilar central del portón con arco libre arriba (2..9)
r.rect(11, 9, 14, 9, "^")
r.rect(19, 13, 25, 15, "#")
r.rect(3, 13, 5, 13, "P")           # portal en suelo izquierdo
r.rect(7, 10, 9, 10, "=")           # plataforma mirador para apuntar sobre el portón
r.rect(17, 2, 19, 2, "P")           # bóveda portal del lado derecho
r.put(1, 12, "@")
r.entry = ("L", 13)
r.exit = ("R", 13)
r.portal_required = True
r.skill = "Portales activos desde el inicio: saltar sobre lava arcana y cruzar el portón de obsidiana"
r.notes = [
    "Presenta la lava arcana (`~`) bajo el puente y exige portales desde la primera sala.",
    "Sube al mirador `=`, abre naranja en la bóveda derecha y azul en el suelo izquierdo, y cae para cruzar."
]
r.time_est = 15


def sol01(s):
    yield from jump_at(s, 5.2, 1, 0.55)
    yield from steer(s, 8.2, lambda q: gnd(q) and feet(q) > 5.5)
    yield from T.hold(s, 0, 0, 0.06)
    yield from T.fire(s, "orange", 18.5, 13.05)
    yield from T.fire(s, "blue", 4.5, 2.95)
    yield from jump_at(s, 7.2, -1, 0.15)
    yield from steer(s, 4.5, lambda q: q.teleports > 0, 3.0)
    yield from steer(s, 21.0, gnd)
    yield from run_to(s, 27, 1)


r.solution = sol01


# --- SALA 02: Puente en Llamas (30x16, L:13 -> R:13) ---
r = room("02", "Puente en Llamas", "A", "Wavedash + Lava", 30, 16)
r.frame(top=2)
r.rect(0, 13, 5, 15, "#")
r.rect(6, 14, 23, 15, "~")          # gran río de lava arcana
r.rect(12, 13, 15, 15, "#")         # isla central de obsidiana
r.rect(24, 13, 29, 15, "#")
r.rect(19, 10, 21, 10, "=")         # plataforma auxiliar de seguridad
r.put(1, 12, "C")
r.entry = ("L", 13)
r.exit = ("R", 13)
r.skill = "Wavedash / Hyperdash y dash aéreo a máxima velocidad sobre fosos de lava arcana"
r.notes = [
    "Dos tramos amplios sobre lava (6 y 8 tiles) diseñados para encadenar Wavedash o salto + dash.",
    "La plataforma `=` ofrece margen visual si el jugador llega un poco bajo al segundo salto."
]
r.time_est = 14


def sol02(s):
    yield from run_to(s, 3.6, 1)
    yield from hyperdash(s, 1, 0.55)
    yield from steer(s, 13.5, gnd)
    yield from run_to(s, 14.5, 1)
    yield from hyperdash(s, 1, 0.55)
    yield from T.until(s, lambda q: q.x >= 20.5, 1, 0, 2.5)
    yield from land(s, 1)
    yield from run_to(s, 31, 1)


r.solution = sol02


# --- SALA 03: Cráneos del Puente (30x16, L:13 -> R:13) · GEMA 1 ---
r = room("03", "Cráneos del Puente", "A", "Cráneos (K)", 30, 16)
r.frame(top=2)
r.rect(0, 13, 4, 15, "#")
r.rect(5, 14, 24, 15, "~")
r.rect(13, 12, 15, 15, "#")         # pilar central de apoyo
r.rect(25, 13, 29, 15, "#")
r.put(9, 10, "K")                   # Cráneo 1 sobre el primer foso
r.put(19, 9, "K")                   # Cráneo 2 sobre el segundo foso
r.put(22, 10, "K")                  # Cráneo 3 encadenado
r.put(19, 5, "G")                   # GEMA 1: encima de Cráneo 2 (exige dash ↗ desde K2 y caer a K3)
r.put(1, 12, "C")
r.entry = ("L", 13)
r.exit = ("R", 13)
r.skill = "Introducción al Cráneo Flotante (K): atravesarlo con dash lo destruye y recarga el dash en el aire"
r.notes = [
    "Cráneo 1 enseña la recarga de dash sobre un foso corto; Cráneos 2 y 3 piden encadenar dos dashes seguidos.",
    "Gema #1: tras destruir Cráneo 2 con dash, usa la recarga para dashear hacia arriba (↑) a la gema y cae con dash a Cráneo 3."
]
r.time_est = 18


def sol03(s):
    yield from jump_at(s, 4.1, 1, 0.45)
    yield from T.until(s, lambda q: q.x >= 7.6, 1, 0, 2.0)
    yield from T.dash(s, 1, 0, 1)       # destruye K1 (9.5, 5.5) y recarga dash
    yield from steer(s, 14.2, gnd)
    yield from jump_at(s, 15.1, 1, 0.50)
    yield from T.until(s, lambda q: q.x >= 17.6, 1, 0, 2.0)
    yield from T.dash(s, 1, 0, 1)       # destruye K2 (19.5, 6.5) y recarga dash
    yield from T.wait(s, 0.14)
    yield from T.dash(s, 1, 0, 1)       # destruye K3 (22.5, 5.5) y cruza al otro lado
    yield from land(s, 1)
    yield from run_to(s, 31, 1)


r.solution = sol03


# --- SALA 04: Cañón de Obsidiana (32x16, L:13 -> R:13) ---
r = room("04", "Cañón de Obsidiana", "A", "Fling Horizontal + K", 32, 16)
r.frame(top=2)
r.rect(0, 13, 5, 15, "#")
r.rect(6, 14, 26, 15, "~")          # lago ancho de lava (21 tiles)
r.rect(7, 13, 9, 15, "#")
r.rect(7, 13, 9, 13, "P")           # portal en foso del suelo (entrada de cañón)
r.rect(0, 2, 0, 9, "#")             # muro alto sobre la entrada izquierda
r.rect(1, 5, 1, 8, "P")             # muro portal alto mirando a la derecha (salida de cañón)
r.rect(1, 2, 1, 4, "#")
r.rect(27, 13, 31, 15, "#")
r.put(11, 9, "K")                   # cráneo 1: enganche tras salir del portal
r.put(17, 10, "K")                  # cráneo 2: medio del lago
r.put(23, 10, "K")                  # cráneo 3: remate hacia la cornisa de salida
r.put(1, 12, "C")
r.entry = ("L", 13)
r.exit = ("R", 13)
r.portal_required = True
r.skill = "Fling horizontal por portales combinado con cadena de cráneos flotantes sobre un lago de lava"
r.notes = [
    "Abre azul en la losa del suelo (x=8) y naranja en el muro superior izquierdo (x=1, mirando a la derecha).",
    "Salta alto hacia el portal azul para salir disparado en horizontal y encadena los 3 cráneos flotantes."
]
r.time_est = 20


def sol04(s):
    yield from run_to(s, 4.2, 1)
    yield from T.hold(s, 0, 0, 0.04)
    yield from T.fire(s, "blue", 8.5, 2.95)
    yield from T.fire(s, "orange", 1.95, 9.5)
    yield from jump_at(s, 5.1, 1, 0.55)
    yield from steer(s, 8.5, lambda q: q.teleports > 0, 3.0)
    yield from T.until(s, lambda q: q.x >= 7.6, 1, 0, 2.5)
    yield from T.dash(s, 1, 0, 1)       # destruye K1 (11.5, 6.5)
    yield from T.until(s, lambda q: q.x >= 14.8, 1, 0, 2.0)
    yield from T.dash(s, 1, 1, 1)       # destruye K2 (17.5, 5.5)
    yield from T.until(s, lambda q: q.x >= 20.8, 1, 0, 2.0)
    yield from T.dash(s, 1, 0, 1)       # destruye K3 (23.5, 5.5) hacia la salida
    yield from land(s, 1)
    yield from run_to(s, 33, 1)


r.solution = sol04


# --- SALA 05: Arcos de Magma (32x16, L:13 -> R:13) ---
r = room("05", "Arcos de Magma", "A", "Velocidad + Portal + K", 32, 16)
r.frame(top=2)
r.rect(0, 13, 4, 15, "#")
r.rect(5, 14, 26, 15, "~")
r.rect(13, 12, 16, 15, "#")         # isla central
r.rect(14, 12, 16, 12, "P")         # portal en la isla central
r.rect(18, 10, 19, 15, "#")         # muro divisorio inferior (arco libre arriba filas 2..8)
r.rect(18, 9, 19, 9, "^")           # pinchos sobre el dintel
r.rect(22, 2, 24, 2, "P")           # bóveda portal derecha visible por el arco alto
r.rect(27, 13, 31, 15, "#")
r.put(9, 10, "K")                   # cráneo para saltar hacia la isla central
r.put(24, 10, "K")                  # cráneo de enlace para caer con control hacia la salida
r.put(1, 12, "C")
r.entry = ("L", 13)
r.exit = ("R", 13)
r.portal_required = True
r.skill = "Ritmo continuo: dash por cráneo, portal a través de un arco alto y salida lanzada a otro cráneo"
r.notes = [
    "Atraviesa el primer cráneo con dash para aterrizar en la isla central con superficie portal `P`.",
    "Apunta a la bóveda derecha `P` por encima del dintel con pinchos, abre azul en la isla y salta al portal."
]
r.time_est = 22


def sol05(s):
    yield from jump_at(s, 4.0, 1, 0.45)
    yield from T.until(s, lambda q: q.x >= 7.5, 1, 0, 2.0)
    yield from T.dash(s, 1, 0, 1)       # destruye K1
    yield from steer(s, 13.8, gnd)      # aterriza en isla central (y=4)
    yield from T.hold(s, 0, 0, 0.05)
    yield from T.fire(s, "orange", 23.5, 13.05)  # bóveda derecha
    yield from T.fire(s, "blue", 15.5, 3.95)     # suelo de la isla
    yield from jump_at(s, 14.3, 1, 0.30)
    yield from steer(s, 15.5, lambda q: q.teleports > 0, 3.0)
    yield from T.until(s, lambda q: q.y <= 6.2, 1, 0, 2.5)
    yield from T.dash(s, 1, 0, 1)       # atraviesa K2 (24.5, 5.5) hacia la salida
    yield from land(s, 1)
    yield from run_to(s, 33, 1)


r.solution = sol05


# --- SALA 06: Bastión del Puente (26x18, L:15 -> T:18) · GEMA 2 ---
r = room("06", "Bastión del Puente", "A", "Mixta en L (L→T)", 26, 18)
r.frame(top=2, right=2)
r.rect(0, 15, 4, 17, "#")
r.rect(5, 16, 15, 17, "~")          # foso de lava de entrada
r.rect(16, 15, 25, 17, "#")         # base del bastión
r.open_top(18)                      # salida vertical al techo (cols 17..20)
r.rect(15, 2, 15, 8, "W")           # muro escalable izquierdo de la chimenea (arco libre filas 9..10 hacia Gema #2)
r.rect(22, 2, 22, 14, "W")          # muro escalable derecho de la chimenea
r.rect(16, 11, 19, 11, "=")         # plataforma intermedia de descanso
r.rect(18, 6, 21, 6, "=")           # plataforma alta para salir por T:18
r.put(8, 12, "K")                   # cráneo 1 para cruzar la lava
r.put(12, 12, "K")                  # cráneo 2 hacia la base
# Alcoba de GEMA 2 arriba a la izquierda (accesible saltando/dasheando desde el muro izquierdo)
r.rect(4, 7, 8, 7, "=")
r.rect(5, 11, 10, 11, "=")          # repisa de retorno seguro hacia la base
r.put(6, 5, "G")                    # GEMA 2
r.put(1, 14, "C")
r.entry = ("L", 15)
r.exit = ("T", 18)
r.skill = "Primera sala mixta en L: sprint horizontal sobre lava con cráneos + giro vertical con wall-jumps"
r.notes = [
    "Cierra la Zona A girando el recorrido de horizontal a vertical (`L→T`) hacia los Conductos del Abismo.",
    "Gema #2: desde la plataforma intermedia (fila 11), salta y dashea a la izquierda hacia el balcón `=` (col 6, fila 5) y vuelve al pozo."
]
r.time_est = 24


def sol06(s):
    yield from jump_at(s, 4.0, 1, 0.30)
    yield from T.until(s, lambda q: q.x >= 7.0, 1, 0, 2.0)
    yield from T.dash(s, 1, 0, 1)       # K1 (8.5, 5.5)
    yield from T.until(s, lambda q: q.x >= 11.0, 1, 0, 2.0)
    yield from T.dash(s, 1, 0, 1)       # K2 (12.5, 5.5)
    yield from steer(s, 18.0, gnd)
    yield from T.wait(s, 0.06)
    yield from T.jump(s, 0, 0.55)
    yield from T.until(s, lambda q: q.vy <= 1.0, 0, 0, 1.5)
    yield from T.dash(s, 0, 1, 0)
    yield from steer(s, 19.0, lambda q: gnd(q) and feet(q) > 6.5)
    yield from T.wait(s, 0.06)
    yield from T.jump(s, 0, 0.55)
    yield from T.until(s, lambda q: q.vy <= 1.0, 0, 0, 1.5)
    yield from T.dash(s, 0, 1, 0)
    yield from steer(s, 19.5, lambda q: gnd(q) and feet(q) > 11.5)
    yield from T.wait(s, 0.06)
    yield from T.jump(s, 0, 0.60)
    yield from T.until(s, lambda q: q.vy <= 1.0, 0, 0, 1.5)
    yield from T.dash(s, 0, 1, 0)       # sube limpio por el vano T:18
    yield from T.until(s, lambda q: q.y > 18.2, 0, 0, 2.0)


r.solution = sol06
