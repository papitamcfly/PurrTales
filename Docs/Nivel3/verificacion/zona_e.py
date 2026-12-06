# -*- coding: utf-8 -*-
"""ZONA E · El Crisol Arcano (Salas 28–36): Maestría total combinando todas las mecánicas + checkpoints intermedios."""
from plano import room, feet
from helpers import (
    gnd, air, touching, rising_done, run_to, jump_at, land, steer,
    climb, kick_up_single, wall_bounce, wavedash, hyperdash, wait_conduit_off,
)
import tas as T


# --- SALA 28: Antesala del Crisol (26x22, B:12 -> T:14) ---
r = room("28", "Antesala del Crisol", "E", "Vertical Mixto (W+E+K+O)", 26, 22)
r.frame(top=2, bottom=2, left=2, right=2)
r.open_bottom_safe(12)
r.open_top(14)
r.rect(7, 2, 7, 18, "W")
r.rect(18, 2, 18, 18, "W")
r.rect(8, 15, 13, 15, "=")          # nivel 1 (y=7)
r.rect(12, 9, 17, 9, "=")           # nivel 2 (y=13)
r.rect(11, 5, 17, 5, "=")           # plataforma salida T:14 (y=17)
r.put(15, 12, "K")                  # cráneo diagonal ↗ hacia nivel 2 (y=9.5)
r.add_conduit(11, 17, 13, 17, on_t=1.10, off_t=1.50, phase=0.0)
r.add_orb(10, 7, 16, 7, speed=4.0, phase=0.0)    # orbe horizontal entre nivel 2 y salida
r.put(14, 19, "C")
r.entry = ("B", 12)
r.exit = ("T", 14)
r.skill = "Apertura del Crisol Arcano: conducto inferior, dash diagonal por cráneo y salto esquivando orbe hacia T:14"
r.notes = [
    "Inaugura Zona E elevando la exigencia vertical sobre el muro este de la Fortaleza."
]
r.time_est = 24


def sol28(s):
    yield from steer(s, 12.0, gnd)
    yield from wait_conduit_off(s, 0, 0.45)
    yield from T.jump(s, 0, 0.55)
    yield from T.until(s, lambda q: q.vy <= 1.0, 0, 0, 1.5)
    yield from T.dash(s, 0, 1, 0)
    yield from steer(s, 11.5, lambda q: gnd(q) and feet(q) > 6.5)
    yield from T.wait(s, 0.06)
    yield from jump_at(s, 12.2, 1, 0.50)
    yield from T.until(s, lambda q: q.x >= 13.0, 1, 0, 1.5)
    yield from T.dash(s, 1, 1, 1)       # destruye K (15.5, 9.5)
    yield from T.until(s, lambda q: not q.dashing, 1, 0, 1.0)
    yield from T.dash(s, 0, 1, 1)       # sube a nivel 2 (y=13)
    yield from steer(s, 14.5, lambda q: gnd(q) and feet(q) > 12.5)
    yield from T.wait(s, 0.06)
    yield from T.until(s, lambda q: q.orbs[0].x < 12.2, 0, 0, 4.0)
    yield from T.jump(s, 0, 0.55)
    yield from T.until(s, lambda q: q.vy <= 1.0, 0, 0, 1.5)
    yield from T.dash(s, 0, 1, 0)
    yield from steer(s, 14.5, lambda q: gnd(q) and feet(q) > 16.5)
    yield from T.wait(s, 0.06)
    yield from T.jump(s, 0, 0.55)
    yield from T.until(s, lambda q: q.vy <= 1.0, 0, 0, 1.5)
    yield from T.dash(s, 0, 1, 0)
    yield from T.until(s, lambda q: q.y > 22.2, 0, 0, 2.0)


r.solution = sol28


# --- SALA 29: Forja de Portales (28x22, B:12 -> R:16) ---
r = room("29", "Forja de Portales", "E", "Portal Aéreo + E + K", 28, 22)
r.frame(top=2, bottom=2, left=2)
r.rect(26, 0, 27, 11, "#")          # salida R:16 en filas 12..15
r.rect(22, 16, 27, 21, "#")         # plataforma de salida derecha (y=6)
r.rect(16, 20, 21, 21, "~")         # lava bajo la salida
r.open_bottom_safe(12)
r.rect(4, 20, 9, 21, "#")
r.rect(5, 20, 7, 20, "P")           # portal suelo izquierdo (y=2)
r.rect(2, 8, 2, 11, "P")            # portal muro izquierdo alto mirando a la derecha (y=10..14)
r.add_conduit(11, 14, 13, 14, on_t=1.20, off_t=1.40, phase=0.0)
r.put(11, 12, "K")                  # cráneo 1 en la parábola del portal (y=9.5)
r.put(17, 12, "K")                  # cráneo 2 rematando hacia R:16 (y=9.5)
r.put(14, 19, "C")
r.entry = ("B", 12)
r.exit = ("R", 16)
r.portal_required = True
r.skill = "Lanzamiento horizontal por portales sincronizado con conducto de energía y doble cráneo en el aire"
r.notes = [
    "Abre azul en el suelo izquierdo (`x=6`) y naranja en la pared izquierda (`x=2, y=12`); dispara hacia la derecha atravesando los dos cráneos."
]
r.time_est = 24


def sol29(s):
    yield from steer(s, 12.0, gnd)
    yield from T.jump(s, -1, 0.35)
    yield from steer(s, 8.8, lambda q: gnd(q) and feet(q) > 1.8)
    yield from T.hold(s, 0, 0, 0.04)
    yield from T.fire(s, "blue", 6.5, 1.95)
    yield from T.fire(s, "orange", 2.95, 12.5)
    yield from wait_conduit_off(s, 0, 0.50)
    yield from jump_at(s, 8.0, -1, 0.50)
    yield from steer(s, 6.5, lambda q: q.teleports > 0, 3.0)
    yield from T.until(s, lambda q: q.x >= 7.8, 1, 0, 2.5)
    yield from T.dash(s, 1, 0, 1)       # K1 (11.5, 9.5)
    yield from T.until(s, lambda q: not q.dashing, 1, 0, 1.0)
    yield from T.until(s, lambda q: q.x >= 14.2, 1, 0, 2.0)
    yield from T.dash(s, 1, 0, 1)       # K2 (17.5, 9.5) y recarga dash
    yield from T.until(s, lambda q: not q.dashing, 1, 0, 1.0)
    yield from T.dash(s, 1, 0, 1)       # remate sobre la lava hacia R:16
    yield from land(s, 1)
    yield from run_to(s, 29.0, 1)


r.solution = sol29


# --- SALA 30: Crisol de Fuego (34x18, L:15 -> R:15) · GEMA 9 ---
r = room("30", "Crisol de Fuego", "E", "Maestría H + Checkpoint", 34, 18)
r.frame(top=2)
r.rect(0, 15, 4, 17, "#")
r.rect(5, 16, 28, 17, "~")
r.rect(15, 15, 18, 17, "#")         # isla central con checkpoint intermedio
r.rect(29, 15, 33, 17, "#")
r.put(8, 12, "K")
r.put(12, 12, "K")
r.put(22, 12, "K")
r.put(26, 12, "K")
r.add_conduit(9, 10, 11, 10, on_t=1.20, off_t=1.40, phase=0.0)
r.add_orb(19, 13, 19, 7, speed=4.0, phase=0.0)
r.add_conduit(23, 10, 25, 10, on_t=1.20, off_t=1.40, phase=1.3)
# GEMA 9 en balcón superior sobre el segundo foso (col 24, fila 7)
r.rect(23, 9, 25, 9, "=")
r.put(24, 7, "G")                   # GEMA 9
r.put(1, 14, "C")
r.put(16, 14, "C")                  # checkpoint intermedio
r.entry = ("L", 15)
r.exit = ("R", 15)
r.skill = "Carrera completa del Crisol: 4 cráneos, 2 conductos pulsantes y orbe vertical con checkpoint intermedio"
r.notes = [
    "Combina velocidad pura sobre lava con lecturas precisas de `E` y `O`; el checkpoint central evita fatiga.",
    "Gema #9: tras destruir Cráneo 3 esperando el conducto 2 OFF, dashea `↗` hacia el balcón `=` (col 24, fila 6) y baja a Cráneo 4."
]
r.time_est = 28


def sol30(s):
    yield from run_to(s, 3.6, 1)
    yield from wait_conduit_off(s, 0, 0.35)
    yield from jump_at(s, 4.0, 1, 0.30)
    yield from T.until(s, lambda q: q.x >= 6.8, 1, 0, 2.0)
    yield from T.dash(s, 1, 0, 1)       # K1
    yield from T.until(s, lambda q: not q.dashing, 1, 0, 1.0)
    yield from T.wait(s, 0.06)
    yield from T.dash(s, 1, 0, 1)       # K2
    yield from steer(s, 16.5, gnd)
    yield from T.wait(s, 0.06)
    yield from T.until(s, lambda q: (not q.conduits[1].is_active(q.t + 0.45)) and q.orbs[0].y > 9.5, 0, 0, 8.0)
    yield from jump_at(s, 17.8, 1, 0.30)
    yield from T.until(s, lambda q: q.x >= 20.4, 1, 0, 2.0)
    yield from T.dash(s, 1, 0, 1)       # K3
    yield from T.until(s, lambda q: not q.dashing, 1, 0, 1.0)
    yield from T.wait(s, 0.06)
    yield from T.dash(s, 1, 0, 1)       # K4
    yield from land(s, 1)
    yield from run_to(s, 35.0, 1)


r.solution = sol30


# --- SALA 31: Chimenea del Caos (28x24, L:18 -> T:18) ---
r = room("31", "Chimenea del Caos", "E", "Mixta en L (L→T) + P + O", 28, 24)
r.frame(top=2, right=2)
r.rect(0, 18, 4, 23, "#")           # entrada izquierda (y=6)
r.rect(5, 22, 13, 23, "~")          # foso de lava
r.rect(14, 18, 25, 23, "#")         # base de la chimenea (y=6)
r.open_top(18)                      # salida T:18
r.rect(14, 2, 14, 13, "W")          # muro escalable izquierdo
r.rect(22, 2, 22, 17, "W")          # muro escalable derecho
r.rect(15, 13, 21, 13, "=")         # nivel 1 (y=11)
r.rect(15, 7, 21, 7, "=")           # nivel 2 (y=17)
r.put(9, 15, "K")                   # cráneo sobre lava de entrada
r.add_orb(12, 16, 12, 11, speed=4.0, phase=0.0)
r.add_conduit(17, 10, 19, 10, on_t=1.10, off_t=1.50, phase=0.0)
r.add_orb(16, 3, 21, 3, speed=3.8, phase=0.0)
r.put(1, 17, "C")
r.entry = ("L", 18)
r.exit = ("T", 18)
r.skill = "Sala en L de 24 tiles: cruzar lava y orbe con cráneo, escalar entre conducto y orbe superior hacia T:18"
r.notes = [
    "Giro de alta intensidad hacia el ala alta del Crisol Arcano."
]
r.time_est = 26


def sol31(s):
    yield from run_to(s, 3.6, 1)
    yield from T.until(s, lambda q: q.orbs[0].y > 11.2, 0, 0, 4.0)
    yield from jump_at(s, 4.1, 1, 0.25)
    yield from T.until(s, lambda q: q.x >= 7.2, 1, 0, 2.0)
    yield from T.dash(s, 1, 0, 1)       # K (9.5, 8.5)
    yield from land(s, 1)
    yield from run_to(s, 18.5, 1)
    yield from T.wait(s, 0.06)
    yield from wait_conduit_off(s, 0, 0.70)
    yield from T.jump(s, 0, 0.55)
    yield from T.until(s, lambda q: q.vy <= 1.0, 0, 0, 1.5)
    yield from T.dash(s, 0, 1, 0)
    yield from steer(s, 18.5, lambda q: gnd(q) and feet(q) > 10.5)
    yield from T.wait(s, 0.06)
    yield from wait_conduit_off(s, 0, 0.70)
    yield from T.jump(s, 0, 0.55)
    yield from T.until(s, lambda q: q.y >= 13.2, 0, 0, 1.5)
    yield from T.dash(s, 0, 1, 0)
    yield from steer(s, 18.0, lambda q: gnd(q) and feet(q) > 16.5)
    yield from steer(s, 18.0, lambda q: abs(q.x - 18.0) < 0.25)
    yield from T.wait(s, 0.06)
    yield from T.until(s, lambda q: q.orbs[1].x > 19.6 and q.orbs[1].pos_at(q.t + 0.04)[0] > q.orbs[1].x, 0, 0, 6.0)
    yield from T.jump(s, 0, 0.55)
    yield from T.until(s, lambda q: q.vy <= 1.0, 0, 0, 1.5)
    yield from T.dash(s, 0, 1, 0)
    yield from T.until(s, lambda q: q.y > 24.2, 0, 0, 2.0)


r.solution = sol31


# --- SALA 32: Bóveda de Reacción (26x24, B:12 -> L:14) ---
r = room("32", "Bóveda de Reacción", "E", "Portal de Reacción (B→L)", 26, 24)
r.frame(top=2, bottom=2, right=2)
r.rect(0, 0, 1, 9, "#")             # salida L:14 en filas 10..13
r.rect(0, 14, 5, 23, "#")           # balcón salida izquierda (y=10)
r.open_bottom_safe(12)
r.rect(16, 22, 23, 23, "#")
r.rect(18, 22, 20, 22, "P")         # portal suelo derecho (y=2)
r.rect(23, 7, 23, 10, "P")          # muro portal alto derecho mirando a la izquierda (y=13..17)
r.put(15, 10, "K")                  # cráneo aéreo 1 (y=13.5)
r.put(9, 11, "K")                   # segundo cráneo hacia L:14 (y=12.5)
r.add_conduit(14, 15, 16, 15, on_t=1.10, off_t=1.50, phase=0.0)
r.put(14, 21, "C")
r.entry = ("B", 12)
r.exit = ("L", 14)
r.portal_required = True
r.skill = "Lanzamiento por portal desde el flanco derecho hacia la izquierda encadenando dos cráneos aéreos"
r.notes = [
    "Abre azul en el suelo derecho (`x=19`) y naranja en el muro superior derecho (`x=23, y=15`); sal disparado hacia la izquierda encadenando ambos cráneos."
]
r.time_est = 26


def sol32(s):
    yield from steer(s, 12.5, gnd)
    yield from T.jump(s, 1, 0.35)       # sube al piso derecho (y=2)
    yield from steer(s, 16.5, lambda q: gnd(q) and feet(q) > 1.8)
    yield from T.hold(s, 0, 0, 0.04)
    yield from T.fire(s, "blue", 19.5, 1.95)
    yield from T.fire(s, "orange", 23.05, 15.5)
    yield from jump_at(s, 17.5, 1, 0.50)
    yield from steer(s, 19.5, lambda q: q.teleports > 0, 3.0)
    yield from T.until(s, lambda q: q.x <= 18.0, -1, 0, 2.5)
    yield from T.dash(s, -1, 0, -1)     # destruye K1 (15.5, 13.5)
    yield from T.until(s, lambda q: not q.dashing, -1, 0, 1.0)
    yield from T.until(s, lambda q: q.x <= 12.2, -1, 0, 2.0)
    yield from T.dash(s, -1, 0, -1)     # destruye K2 (9.5, 12.5) hacia L:14
    yield from land(s, -1)
    yield from run_to(s, -1.0, -1)


r.solution = sol32


# --- SALA 33: Puente del Crisol (34x18, R:15 -> L:15) ---
r = room("33", "Puente del Crisol", "E", "Portal + E + O + K + C", 34, 18)
r.frame(top=2)
r.rect(29, 15, 33, 17, "#")         # entrada derecha
r.rect(5, 16, 28, 17, "~")
r.rect(16, 14, 19, 17, "#")         # isla central con checkpoint + portal
r.rect(16, 14, 18, 14, "P")         # portal en la isla central (y=4)
r.rect(13, 11, 14, 17, "#")         # barrera central (arco alto abierto filas 2..9)
r.rect(13, 10, 14, 10, "^")
r.rect(8, 2, 10, 2, "P")            # bóveda portal izquierda visible por el arco alto (y=15)
r.rect(0, 15, 4, 17, "#")           # salida izquierda
r.put(24, 12, "K")                  # cráneo 1
r.put(7, 11, "K")                   # cráneo 2 tras salir del portal
r.add_orb(21, 13, 21, 7, speed=4.0, phase=0.0)
r.add_conduit(25, 10, 27, 10, on_t=1.20, off_t=1.40, phase=0.0)
r.put(32, 14, "C")
r.put(19, 13, "C")                  # checkpoint intermedio
r.entry = ("R", 15)
r.exit = ("L", 15)
r.portal_required = True
r.skill = "Carrera hacia la izquierda: conducto + cráneo + orbe hasta el checkpoint, luego portal sobre la barrera y remate con cráneo"
r.notes = [
    "Sala larga de 34 tiles con checkpoint intermedio en la isla central.",
    "Desde la isla central, apunta sobre el dintel con pinchos hacia la bóveda izquierda `P` para teletransportarte sobre el segundo foso."
]
r.time_est = 28


def sol33(s):
    yield from run_to(s, 29.8, -1)
    yield from T.until(s, lambda q: (not q.conduits[0].is_active(q.t + 0.35)) and q.orbs[0].y > 9.5, 0, 0, 8.0)
    yield from jump_at(s, 29.2, -1, 0.35)
    yield from T.until(s, lambda q: q.x <= 26.2, -1, 0, 2.0)
    yield from T.dash(s, -1, 0, -1)     # K1 (24.5, 5.5)
    yield from steer(s, 18.5, gnd)
    yield from T.wait(s, 0.06)
    yield from T.fire(s, "orange", 9.5, 15.05)   # bóveda izquierda
    yield from T.fire(s, "blue", 17.5, 3.95)     # isla central
    yield from jump_at(s, 18.3, -1, 0.30)
    yield from steer(s, 17.5, lambda q: q.teleports > 0, 3.0)
    yield from T.until(s, lambda q: q.y <= 7.2, -1, 0, 2.5)
    yield from T.dash(s, -1, 0, -1)     # K2 (7.5, 6.5) hacia salida L:15
    yield from land(s, -1)
    yield from run_to(s, -1.0, -1)


r.solution = sol33


# --- SALA 34: Pasillo de la Maestría (32x20, R:15 -> L:15) · GEMA 10 ---
r = room("34", "Pasillo de la Maestría", "E", "Todas las Mecánicas · Gema 10", 32, 20)
r.frame(top=2)
r.rect(27, 15, 31, 19, "#")
r.rect(5, 18, 26, 19, "~")
r.rect(15, 15, 18, 19, "#")         # isla central con checkpoint
r.rect(0, 15, 4, 19, "#")
r.put(23, 12, "K")
r.put(11, 12, "K")
r.put(7, 12, "K")
r.add_conduit(20, 10, 22, 10, on_t=1.10, off_t=1.50, phase=0.0)
r.add_orb(13, 13, 13, 7, speed=4.0, phase=0.0)
# Bóveda de GEMA 10 (última gema del nivel!): muro W + balcón alto (col 16, fila 7)
r.rect(19, 5, 19, 10, "W")          # libre filas 11..14 debajo para entrar limpio desde K1
r.rect(14, 9, 18, 9, "=")
r.put(16, 7, "G")                   # GEMA 10 (10/10!)
r.put(30, 14, "C")
r.put(16, 14, "C")                  # checkpoint intermedio
r.entry = ("R", 15)
r.exit = ("L", 15)
r.skill = "Prueba de maestría total en horizontal: todas las mecánicas de la Fortaleza y la décima gema coleccionable"
r.notes = [
    "Alberga la **Gema #10** (última coleccionable del juego) en la bóveda superior sobre el checkpoint central.",
    "Gema #10: desde la isla central, usa el muro escalable `W` (col 19) con wall-bounce/wall-jump para subir al balcón `=` (col 16, fila 6)."
]
r.time_est = 30


def sol34(s):
    yield from run_to(s, 27.6, -1)
    yield from wait_conduit_off(s, 0, 0.40)
    yield from jump_at(s, 27.2, -1, 0.35)
    yield from T.until(s, lambda q: q.x <= 25.0, -1, 0, 2.0)
    yield from T.dash(s, -1, 0, -1)     # K1 (23.5, 7.5)
    yield from steer(s, 16.5, gnd)
    yield from T.wait(s, 0.06)
    yield from T.until(s, lambda q: q.orbs[0].y > 11.2, 0, 0, 4.0)
    yield from jump_at(s, 15.2, -1, 0.30)
    yield from T.until(s, lambda q: q.x <= 13.0, -1, 0, 2.0)
    yield from T.dash(s, -1, 0, -1)     # K2 (11.5, 7.5)
    yield from T.until(s, lambda q: not q.dashing, -1, 0, 1.0)
    yield from T.wait(s, 0.06)
    yield from T.dash(s, -1, 0, -1)     # K3 (7.5, 7.5)
    yield from land(s, -1)
    yield from run_to(s, -1.0, -1)


r.solution = sol34


# --- SALA 35: Torre del Juicio (28x24, R:18 -> T:12) ---
r = room("35", "Torre del Juicio", "E", "Mixta (R→T) + W + E + K", 28, 24)
r.frame(top=2, left=2)
r.rect(23, 18, 27, 23, "#")         # entrada derecha (y=6)
r.rect(16, 22, 22, 23, "~")
r.rect(2, 18, 15, 23, "#")          # base de la torre del juicio (y=6)
r.open_top(12)                      # salida T:12
r.rect(8, 2, 8, 17, "W")
r.rect(16, 2, 16, 13, "W")
r.rect(9, 13, 15, 13, "=")          # nivel 1 (y=11)
r.rect(9, 7, 15, 7, "=")            # nivel 2 (y=17)
r.put(19, 15, "K")                  # cráneo sobre lava de entrada
r.add_conduit(11, 10, 13, 10, on_t=1.10, off_t=1.50, phase=0.0)
r.add_orb(10, 3, 15, 3, speed=4.0, phase=0.0)
r.put(26, 17, "C")
r.entry = ("R", 18)
r.exit = ("T", 12)
r.skill = "Giro vertical R→T: cruce sobre lava con cráneo y ascenso final entre conducto y orbe superior"
r.notes = [
    "Penúltima prueba del Crisol Arcano antes de la cúspide de la Fortaleza."
]
r.time_est = 26


def sol35(s):
    yield from jump_at(s, 23.2, -1, 0.30)
    yield from T.until(s, lambda q: q.x <= 21.0, -1, 0, 2.0)
    yield from T.dash(s, -1, 0, -1)     # K (19.5, 8.5)
    yield from land(s, -1)
    yield from run_to(s, 12.5, -1)
    yield from T.wait(s, 0.06)
    yield from wait_conduit_off(s, 0, 1.15)
    yield from T.jump(s, 0, 0.55)
    yield from T.until(s, lambda q: q.vy <= 1.0, 0, 0, 1.5)
    yield from T.dash(s, 0, 1, 0)
    yield from steer(s, 12.5, lambda q: gnd(q) and feet(q) > 10.5)
    yield from T.wait(s, 0.06)
    yield from wait_conduit_off(s, 0, 1.15)
    yield from T.jump(s, 0, 0.55)
    yield from T.until(s, lambda q: q.y >= 13.2, 0, 0, 1.5)
    yield from T.dash(s, 0, 1, 0)
    yield from steer(s, 12.0, lambda q: gnd(q) and feet(q) > 16.5)
    yield from steer(s, 12.0, lambda q: abs(q.x - 12.0) < 0.25)
    yield from T.wait(s, 0.06)
    yield from T.until(s, lambda q: q.orbs[0].x > 13.5 and q.orbs[0].pos_at(q.t + 0.04)[0] > q.orbs[0].x, 0, 0, 6.0)
    yield from T.jump(s, 0, 0.55)
    yield from T.until(s, lambda q: q.vy <= 1.0, 0, 0, 1.5)
    yield from T.dash(s, 0, 1, 0)
    yield from T.until(s, lambda q: q.y > 24.2, 0, 0, 2.0)


r.solution = sol35


# --- SALA 36: Prueba Final del Crisol (26x24, B:12 -> R:15) ---
r = room("36", "Prueba Final del Crisol", "E", "Ascenso Portal + K (B→R)", 26, 24)
r.frame(top=2, bottom=2, left=2)
r.rect(24, 0, 25, 10, "#")          # salida R:15 en filas 11..14 (y=9..13)
r.rect(20, 15, 25, 23, "#")         # umbral hacia Zona F (y=9)
r.rect(15, 22, 19, 23, "~")         # lava derecha
r.open_bottom_safe(12)
r.rect(4, 22, 9, 23, "#")
r.rect(5, 22, 7, 22, "P")           # portal suelo izquierdo (y=2)
r.rect(2, 7, 2, 10, "P")            # muro portal alto izquierdo mirando a la derecha (y=13..17)
r.put(10, 10, "K")                  # cráneo 1 (y=13.5)
r.put(16, 11, "K")                  # cráneo 2 hacia el umbral de Zona F (y=12.5)
r.add_orb(14, 15, 14, 8, speed=4.0, phase=0.0)
r.put(14, 21, "C")
r.entry = ("B", 12)
r.exit = ("R", 15)
r.portal_required = True
r.skill = "Gran cierre del Crisol Arcano: portal lanzador + doble cráneo sorteando un orbe hacia el Salón del Trono"
r.notes = [
    "Última sala de plataformas intensas antes de la Zona F (Salón del Trono y Duelo contra el Villano)."
]
r.time_est = 28


def sol36(s):
    yield from steer(s, 12.0, gnd)
    yield from T.jump(s, -1, 0.35)
    yield from steer(s, 8.8, lambda q: gnd(q) and feet(q) > 1.8)
    yield from T.hold(s, 0, 0, 0.04)
    yield from T.fire(s, "blue", 6.5, 1.95)
    yield from T.fire(s, "orange", 2.95, 15.5)
    yield from T.until(s, lambda q: q.orbs[0].y > 14.5, 0, 0, 4.0)
    yield from jump_at(s, 8.0, -1, 0.50)
    yield from steer(s, 6.5, lambda q: q.teleports > 0, 3.0)
    yield from T.until(s, lambda q: q.x >= 8.0, 1, 0, 2.5)
    yield from T.dash(s, 1, 0, 1)       # K1 (10.5, 13.5) sobre el orbe
    yield from T.until(s, lambda q: not q.dashing, 1, 0, 1.0)
    yield from T.until(s, lambda q: q.x >= 13.5, 1, 0, 2.0)
    yield from T.dash(s, 1, 0, 1)       # K2 (16.5, 12.5) hacia umbral Zona F
    yield from land(s, 1)
    yield from run_to(s, 27.0, 1)


r.solution = sol36
