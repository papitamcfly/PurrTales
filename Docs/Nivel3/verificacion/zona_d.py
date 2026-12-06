# -*- coding: utf-8 -*-
"""ZONA D · Galería de la Inercia (Salas 21–27): Máxima velocidad, cañones de portales, wavedashes y caída B→T."""
from plano import room, feet
from helpers import (
    gnd, air, touching, rising_done, run_to, jump_at, land, steer,
    climb, kick_up_single, wall_bounce, wavedash, hyperdash, wait_conduit_off,
)
import tas as T


# --- SALA 21: Pista de Obsidiana (34x16, L:13 -> R:13) ---
r = room("21", "Pista de Obsidiana", "D", "Velocidad · Hyperdash + K", 34, 16)
r.frame(top=2)
r.rect(0, 13, 5, 15, "#")
r.rect(6, 14, 28, 15, "~")
r.rect(14, 13, 19, 15, "#")         # isla central para encadenar segundo wavedash
r.rect(29, 13, 33, 15, "#")
r.put(10, 10, "K")                  # cráneo 1
r.put(24, 10, "K")                  # cráneo 2
r.put(1, 12, "C")
r.entry = ("L", 13)
r.exit = ("R", 13)
r.skill = "Velocidad pura: encadenar Hyperdash/Wavedash y dashes por cráneos flotantes sobre dos grandes fosos de lava"
r.notes = [
    "Inaugura la Galería de la Inercia a 188 tiles de altura: pista abierta pensada para cruzar a 25 u/s sin frenar."
]
r.time_est = 18


def sol21(s):
    yield from run_to(s, 2.2, 1)
    yield from wavedash(s, 1, 0.14, 0.45)  # wavedash recarga el dash!
    yield from T.until(s, lambda q: q.x >= 8.2, 1, 0, 2.0)
    yield from T.dash(s, 1, 0, 1)          # destruye K1 (10.5, 5.5) a toda velocidad
    yield from land(s, 1)
    yield from steer(s, 15.0, lambda q: abs(q.x - 15.0) < 0.25)
    yield from T.wait(s, 0.06)
    yield from wavedash(s, 1, 0.10, 0.55)
    yield from T.until(s, lambda q: q.x >= 22.0, 1, 0, 2.0)
    yield from T.dash(s, 1, 0, 1)          # destruye K2 (24.5, 5.5)
    yield from land(s, 1)
    yield from run_to(s, 35.0, 1)


r.solution = sol21


# --- SALA 22: Cañón Gravitatorio (32x20, L:13 -> R:13) · GEMA 7 ---
r = room("22", "Cañón Gravitatorio", "D", "Cañón de Portales", 32, 20)
r.frame(top=2)
r.rect(0, 13, 5, 19, "#")           # entrada izquierda alta (y=7)
r.rect(6, 18, 25, 19, "~")          # gran abismo de lava abajo
r.rect(7, 18, 10, 19, "#")          # foso acelerador de caída libre (11 tiles de caída!)
r.rect(8, 18, 10, 18, "P")          # portal azul en el fondo del foso (y=2)
r.rect(0, 2, 0, 8, "#")
r.rect(1, 5, 1, 8, "P")             # muro portal de salida mirando a la derecha (y=11..15)
r.rect(1, 2, 1, 4, "#")
r.rect(26, 13, 31, 19, "#")         # cornisa de salida derecha (y=7)
r.put(15, 10, "K")                  # cráneo aéreo en la parábola del cañón (y=9.5)
r.put(21, 10, "K")                  # segundo cráneo de remate (y=9.5)
r.put(14, 5, "G")                   # GEMA 7: sobre el arco balístico del cañón!
r.put(1, 12, "C")
r.entry = ("L", 13)
r.exit = ("R", 13)
r.portal_required = True
r.skill = "Caída profunda en portal para convertir gravedad en disparo horizontal de máxima velocidad (>22 u/s)"
r.notes = [
    "Abre azul en el pozo profundo (x=9, y=2) y naranja en el muro superior izquierdo (x=1, y=13); salta al pozo para salir como proyectil.",
    "Gema #7: tras salir disparado del portal naranja a >20 u/s, haz un dash diagonal ↗ hacia la gema (col 14, fila 5) y cae sobre `K`."
]
r.time_est = 24


def sol22(s):
    yield from run_to(s, 5.5, 1)
    yield from T.hold(s, 0, 0, 0.04)
    yield from T.fire(s, "blue", 9.5, 1.95)
    yield from T.fire(s, "orange", 1.95, 13.5)
    yield from jump_at(s, 5.6, 1, 0.40)
    yield from steer(s, 9.5, lambda q: q.teleports > 0, 4.0)
    yield from T.until(s, lambda q: q.x >= 12.2, 1, 0, 2.5)
    yield from T.dash(s, 1, 0, 1)       # destruye K1 (15.5, 9.5)
    yield from T.until(s, lambda q: not q.dashing, 1, 0, 1.0)
    yield from T.until(s, lambda q: q.x >= 18.8, 1, 0, 2.0)
    yield from T.dash(s, 1, 0, 1)       # destruye K2 (21.5, 9.5)
    yield from land(s, 1)
    yield from run_to(s, 33.0, 1)


r.solution = sol22


# --- SALA 23: Túnel de Rayos (34x18, L:13 -> R:13) ---
r = room("23", "Túnel de Rayos", "D", "Velocidad + E + O + C", 34, 18)
r.frame(top=2)
r.rect(0, 13, 5, 17, "#")
r.rect(6, 16, 27, 17, "~")
r.rect(15, 13, 19, 17, "#")         # isla central con checkpoint intermedio!
r.rect(28, 13, 33, 17, "#")
r.add_conduit(8, 11, 10, 11, on_t=1.20, off_t=1.40, phase=0.0)
r.add_orb(13, 12, 13, 6, speed=4.0, phase=0.0)   # y ∈ [5.5, 11.5]
r.add_conduit(21, 11, 23, 11, on_t=1.20, off_t=1.40, phase=1.3)
r.add_orb(26, 12, 26, 6, speed=4.0, phase=0.8)
r.put(10, 12, "K")
r.put(23, 12, "K")
r.put(1, 12, "C")
r.put(17, 12, "C")                  # checkpoint intermedio en sala larga
r.entry = ("L", 13)
r.exit = ("R", 13)
r.skill = "Corredor de alta velocidad con conductos pulsantes, orbes verticales y checkpoint central"
r.notes = [
    "Sala larga de 34 tiles dividida por un checkpoint intermedio `C` en la isla central.",
    "Coordina las ventanas OFF de los conductos con la subida de los orbes para cruzar en dos ráfagas limpias."
]
r.time_est = 25


def sol23(s):
    yield from run_to(s, 4.4, 1)
    yield from T.until(s, lambda q: (not q.conduits[0].is_active(q.t + 0.35)) and q.orbs[0].y > 10.2, 0, 0, 8.0)
    yield from jump_at(s, 4.9, 1, 0.20)
    yield from T.until(s, lambda q: q.x >= 8.2, 1, 0, 2.0)
    yield from T.dash(s, 1, 0, 1)       # K1 (10.5, 5.5)
    yield from steer(s, 17.5, gnd)
    yield from T.wait(s, 0.06)
    yield from T.until(s, lambda q: (not q.conduits[1].is_active(q.t + 0.35)) and q.orbs[1].y > 10.2, 0, 0, 8.0)
    yield from jump_at(s, 18.6, 1, 0.20)
    yield from T.until(s, lambda q: q.x >= 21.2, 1, 0, 2.0)
    yield from T.dash(s, 1, 0, 1)       # K2 (23.5, 5.5)
    yield from land(s, 1)
    yield from run_to(s, 35.0, 1)


r.solution = sol23


# --- SALA 24: Pozo Acelerador (26x22, L:6 -> B:14) ---
r = room("24", "Pozo Acelerador", "D", "Descenso Rápido (L→B)", 26, 22)
r.frame(top=2, bottom=2, right=2)
r.rect(0, 6, 6, 21, "#")            # plataforma alta de entrada izquierda (fila 6 -> y=16)
r.rect(7, 10, 11, 21, "#")          # muro guía izquierdo del pozo
r.rect(18, 6, 25, 21, "#")          # muro guía derecho del pozo
r.open_bottom_drop(14)              # salida vertical por abajo B:14 (cols 13..16) hacia Sala 25!
r.add_orb(13, 14, 17, 14, speed=3.5, phase=0.0)   # orbe cruzando el tiro de caída
r.add_conduit(13, 18, 15, 18, on_t=1.10, off_t=1.50, phase=0.0)  # compuerta de energía antes de caer a Sala 25
r.put(1, 5, "C")
r.entry = ("L", 6)
r.exit = ("B", 14)
r.skill = "Transición real B→T: lanzarse en picada por un pozo vertical esquivando orbe y conducto hacia la cámara inferior"
r.notes = [
    "Introduce el descenso vertical `L→B` enlazado directamente a la entrada superior `T` de la Sala 25.",
    "Observa el conducto inferior antes de dejarte caer para atravesar el pozo en caída libre hacia la Cámara de Rebote."
]
r.time_est = 18


def sol24(s):
    yield from run_to(s, 5.4, 1)
    # Esperar ventana segura del orbe a la derecha y conducto OFF antes de lanzarse al pozo
    yield from T.until(s, lambda q: (not q.conduits[0].is_active(q.t + 0.90)) and q.orbs[0].x > 16.5, 0, 0, 8.0)
    yield from jump_at(s, 5.8, 1, 0.35)
    yield from steer(s, 13.6, lambda q: q.y < -0.1, 4.0)


r.solution = sol24


# --- SALA 25: Cámara de Rebote (28x20, T:14 -> R:16) ---
r = room("25", "Cámara de Rebote", "D", "Entrada T→R + Portal Fling", 28, 20)
r.frame(top=2, bottom=2, left=2)
r.open_top(14)                      # entrada vertical T:14 desde Sala 24!
r.rect(26, 0, 27, 11, "#")          # muro derecho superior (salida R:16 en filas 12..15)
r.rect(22, 16, 27, 19, "#")         # plataforma salida derecha (y=4)
r.rect(17, 18, 21, 19, "~")         # foso de lava antes de la salida
r.rect(12, 18, 16, 19, "#")         # foso de aterrizaje seguro bajo T:14
r.rect(13, 18, 15, 18, "P")         # superficie portal en el fondo (y=2)
r.rect(2, 10, 2, 13, "P")           # superficie portal en muro izquierdo mirando a la derecha (y=6..10)
r.rect(6, 15, 10, 15, "=")          # plataforma de apoyo izquierda
r.add_orb(19, 15, 19, 10, speed=3.5, phase=0.0)
r.put(10, 14, "C")
r.entry = ("T", 14)
r.exit = ("R", 16)
r.portal_required = True
r.skill = "Recibir la caída desde Sala 24 en un portal del suelo para salir catapultado hacia la derecha sobre la lava"
r.notes = [
    "Continúa la caída desde `B:14` de la Sala 24; la losa portal `P` bajo el vano `T:14` convierte la caída en impulso horizontal.",
    "También puedes aterrizar en la losa, abrir ambos portales con calma y saltar al azul para dispararte hacia `R:16`."
]
r.time_est = 20


def sol25(s):
    yield from steer(s, 14.5, gnd)
    yield from T.hold(s, 0, 0, 0.04)
    yield from T.fire(s, "orange", 2.95, 8.5)     # muro izquierdo mirando a la derecha
    yield from T.fire(s, "blue", 14.5, 1.95)      # suelo bajo T:14
    yield from T.until(s, lambda q: q.orbs[0].y > 8.5, 0, 0, 4.0)
    yield from T.jump(s, 0, 0.55)
    yield from steer(s, 14.5, lambda q: q.teleports > 0, 3.0)
    yield from T.until(s, lambda q: q.x >= 14.0, 1, 0, 2.5)
    yield from T.dash(s, 1, 1, 1)                 # diagonal ↗ limpio sobre la lava hacia salida R:16
    yield from land(s, 1)
    yield from run_to(s, 29.0, 1)


r.solution = sol25


# --- SALA 26: Galería del Relámpago (34x18, L:15 -> R:15) · GEMA 8 ---
r = room("26", "Galería del Relámpago", "D", "Wavedash + 3 Cráneos + C", 34, 18)
r.frame(top=2)
r.rect(0, 15, 4, 17, "#")
r.rect(5, 16, 28, 17, "~")
r.rect(15, 15, 18, 17, "#")         # isla central con checkpoint intermedio
r.rect(29, 15, 33, 17, "#")
r.put(8, 12, "K")                   # cráneo 1
r.put(12, 12, "K")                  # cráneo 2
r.put(22, 12, "K")                  # cráneo 3
r.put(26, 12, "K")                  # cráneo 4
r.add_orb(19, 13, 19, 8, speed=4.0, phase=0.0)
# GEMA 8 sobre el segundo par de cráneos (col 24, fila 7)
r.rect(23, 9, 25, 9, "=")
r.put(24, 7, "G")                   # GEMA 8
r.put(1, 14, "C")
r.put(16, 14, "C")                  # checkpoint intermedio
r.entry = ("L", 15)
r.exit = ("R", 15)
r.skill = "Cuatro cráneos flotantes encadenados a toda velocidad sobre un abismo de 24 tiles de lava"
r.notes = [
    "Checkpoint intermedio en la isla central divide dos cadenas de cráneos `K` de alta adrenalina.",
    "Gema #8: tras destruir Cráneo 3, usa la recarga para dashear `↗` al balcón superior `=` (col 24, fila 7) y cae a Cráneo 4."
]
r.time_est = 25


def sol26(s):
    yield from jump_at(s, 4.0, 1, 0.30)
    yield from T.until(s, lambda q: q.x >= 6.8, 1, 0, 2.0)
    yield from T.dash(s, 1, 0, 1)       # K1 (8.5, 5.5)
    yield from T.until(s, lambda q: not q.dashing, 1, 0, 1.0)
    yield from T.wait(s, 0.06)
    yield from T.dash(s, 1, 0, 1)       # K2 (12.5, 5.5)
    yield from steer(s, 16.5, gnd)
    yield from T.wait(s, 0.06)
    yield from T.until(s, lambda q: q.orbs[0].y > 8.8, 0, 0, 4.0)
    yield from jump_at(s, 17.8, 1, 0.30)
    yield from T.until(s, lambda q: q.x >= 20.4, 1, 0, 2.0)
    yield from T.dash(s, 1, 0, 1)       # K3 (22.5, 5.5)
    yield from T.until(s, lambda q: not q.dashing, 1, 0, 1.0)
    yield from T.wait(s, 0.06)
    yield from T.dash(s, 1, 0, 1)       # K4 (26.5, 5.5)
    yield from land(s, 1)
    yield from run_to(s, 35.0, 1)


r.solution = sol26


# --- SALA 27: Estación de Impulso (30x20, L:15 -> T:20) ---
r = room("27", "Estación de Impulso", "D", "Catapulta Vertical (L→T)", 30, 20)
r.frame(top=2, right=2)
r.rect(0, 15, 6, 19, "#")
r.rect(7, 18, 14, 19, "~")
r.rect(15, 15, 27, 19, "#")         # base de la estación de lanzamiento
r.open_top(20)                      # salida T:20 hacia Zona E (El Crisol Arcano)
r.rect(16, 2, 16, 10, "W")          # muro escalable izquierdo
r.rect(24, 2, 24, 14, "W")          # muro escalable derecho
r.rect(17, 11, 23, 11, "=")         # plataforma 1 (y=9)
r.rect(17, 6, 23, 6, "=")           # plataforma 2 (y=14)
r.put(10, 12, "K")
r.add_conduit(19, 8, 21, 8, on_t=1.20, off_t=1.40, phase=0.0)
r.put(1, 14, "C")
r.put(18, 14, "C")                  # checkpoint antes de subir al Crisol Arcano
r.entry = ("L", 15)
r.exit = ("T", 20)
r.skill = "Cierre de Zona D: salto por cráneo y ascenso vertical hacia El Crisol Arcano"
r.notes = [
    "Sirve como estación de transición entre la Galería de la Inercia y El Crisol Arcano (Zona E)."
]
r.time_est = 22


def sol27(s):
    yield from jump_at(s, 5.6, 1, 0.35)
    yield from T.until(s, lambda q: q.x >= 8.5, 1, 0, 2.0)
    yield from T.dash(s, 1, 0, 1)       # K (10.5, 7.5)
    yield from land(s, 1)
    yield from run_to(s, 20.5, 1)
    yield from T.wait(s, 0.06)
    yield from wait_conduit_off(s, 0, 0.75)
    yield from T.jump(s, 0, 0.55)
    yield from T.until(s, lambda q: q.vy <= 1.0, 0, 0, 1.5)
    yield from T.dash(s, 0, 1, 0)
    yield from steer(s, 20.5, lambda q: gnd(q) and feet(q) > 8.5)
    yield from T.wait(s, 0.06)
    yield from wait_conduit_off(s, 0, 0.45)
    yield from T.jump(s, 0, 0.55)
    yield from T.until(s, lambda q: q.vy <= 1.0, 0, 0, 1.5)
    yield from T.dash(s, 0, 1, 0)
    yield from steer(s, 20.5, lambda q: gnd(q) and feet(q) > 13.5)
    yield from T.wait(s, 0.06)
    yield from T.jump(s, 0, 0.55)
    yield from T.until(s, lambda q: q.vy <= 1.0, 0, 0, 1.5)
    yield from T.dash(s, 0, 1, 0)
    yield from T.until(s, lambda q: q.y > 20.2, 0, 0, 2.0)


r.solution = sol27
