# -*- coding: utf-8 -*-
"""ZONA C · Torreón Interior (Salas 14–20): Ascenso vertical técnico (wall-bounce, portales verticales y cráneos)."""
from plano import room, feet
from helpers import (
    gnd, air, touching, rising_done, run_to, jump_at, land, steer,
    climb, kick_up_single, wall_bounce, wavedash, hyperdash, wait_conduit_off,
)
import tas as T


# --- SALA 14: Base del Torreón (24x24, B:12 -> T:12) ---
r = room("14", "Base del Torreón", "C", "Wall-Jump + Wall-Bounce", 24, 24)
r.frame(top=2, bottom=2, left=2, right=2)
r.open_bottom_safe(12)
r.open_top(12)
r.rect(8, 2, 8, 19, "W")            # chimenea principal muro izquierdo
r.rect(16, 2, 16, 19, "W")          # chimenea principal muro derecho
r.rect(9, 17, 15, 17, "=")          # descanso 1 (y=7)
r.rect(9, 11, 14, 11, "=")          # descanso 2 (y=13)
r.rect(10, 6, 15, 6, "=")           # plataforma salida (y=18)
r.put(12, 13, "K")                  # cráneo intermedio (y=10.5) para dash vertical rápido
r.put(12, 8, "K")                   # cráneo superior (y=15.5)
r.put(14, 21, "C")
r.entry = ("B", 12)
r.exit = ("T", 12)
r.skill = "Ascenso vertical técnico: combinar wall-jumps entre muros W y dashes a través de cráneos flotantes"
r.notes = [
    "Abre el Torreón Interior (Zona C): chimenea vertical de 24 tiles con muros escalables `W` y cráneos `K` en eje vertical."
]
r.time_est = 22


def sol14(s):
    yield from steer(s, 12.5, gnd)
    yield from T.jump(s, 1, 0.55)
    yield from climb(s, 1, lambda q: feet(q) > 7.2)
    yield from steer(s, 12.5, lambda q: gnd(q) and feet(q) > 6.5)
    yield from T.wait(s, 0.06)
    yield from T.jump(s, 0, 0.55)
    yield from T.until(s, lambda q: q.y >= 8.2, 0, 0, 1.5)
    yield from T.dash(s, 0, 1, 0)       # atraviesa K1 (12.5, 10.5) y recarga dash
    yield from steer(s, 12.0, lambda q: gnd(q) and feet(q) > 12.5)
    yield from T.wait(s, 0.06)
    yield from T.jump(s, 0, 0.55)
    yield from T.until(s, lambda q: q.y >= 14.2, 0, 0, 1.5)
    yield from T.dash(s, 0, 1, 0)       # atraviesa K2 (12.5, 15.5)
    yield from steer(s, 12.5, lambda q: gnd(q) and feet(q) > 17.5)
    yield from T.wait(s, 0.06)
    yield from T.jump(s, 0, 0.55)
    yield from T.until(s, lambda q: q.vy <= 1.0, 0, 0, 1.5)
    yield from T.dash(s, 0, 1, 0)
    yield from T.until(s, lambda q: q.y > 24.2, 0, 0, 2.0)


r.solution = sol14


# --- SALA 15: Escalera de Cráneos (24x24, B:12 -> T:12) · GEMA 5 ---
r = room("15", "Escalera de Cráneos", "C", "Cadena de Cráneos Vertical", 24, 24)
r.frame(top=2, bottom=2, left=2, right=2)
r.open_bottom_safe(12)
r.open_top(12)
r.rect(6, 2, 6, 20, "W")
r.rect(18, 2, 18, 20, "W")
r.rect(7, 17, 10, 17, "=")          # repisa izquierda baja (y=7)
r.rect(14, 12, 17, 12, "=")         # repisa derecha media (y=12)
r.rect(7, 7, 13, 7, "=")            # repisa superior (y=17)
r.put(12, 14, "K")                  # cráneo 1 (diagonal ↗ hacia repisa media, y=9.5)
r.put(11, 9, "K")                   # cráneo 2 (diagonal ↖ hacia repisa alta, y=14.5)
# Alcoba de GEMA 5 arriba a la derecha (fila 5, col 16)
r.rect(15, 7, 17, 7, "=")
r.put(16, 5, "G")                   # GEMA 5
r.put(14, 21, "C")
r.entry = ("B", 12)
r.exit = ("T", 12)
r.skill = "Zig-zag vertical encadenando saltos y dashes diagonales a través de cráneos flotantes"
r.notes = [
    "Los cráneos flotantes actúan como escalones aéreos diagonales entre repisas alternadas.",
    "Gema #5: desde la repisa media derecha (fila 12), sube por el muro derecho `W` al balcón superior `=` (col 16, fila 5) y salta a la izquierda."
]
r.time_est = 25


def sol15(s):
    yield from steer(s, 12.0, gnd)
    yield from T.jump(s, -1, 0.55)
    yield from T.until(s, lambda q: q.vy <= 1.0, -1, 0, 1.5)
    yield from T.dash(s, -1, 1, -1)
    yield from steer(s, 9.0, lambda q: gnd(q) and feet(q) > 6.5)
    yield from T.wait(s, 0.06)
    yield from jump_at(s, 9.6, 1, 0.50)
    yield from T.until(s, lambda q: q.x >= 10.6, 1, 0, 1.5)
    yield from T.dash(s, 1, 1, 1)       # destruye K1 (12.5, 9.5) y recarga dash
    yield from T.until(s, lambda q: not q.dashing, 1, 0, 1.0)
    yield from T.dash(s, 1, 1, 1)       # usa la recarga para subir a repisa media (y=12)
    yield from steer(s, 15.5, lambda q: gnd(q) and feet(q) > 11.5)
    yield from T.wait(s, 0.06)
    yield from jump_at(s, 14.3, -1, 0.50)
    yield from T.until(s, lambda q: q.x <= 13.0, -1, 0, 1.5)
    yield from T.dash(s, -1, 1, -1)     # destruye K2 (11.5, 14.5) y recarga dash
    yield from T.until(s, lambda q: not q.dashing, -1, 0, 1.0)
    yield from T.dash(s, -1, 1, -1)     # sube a repisa superior (y=17)
    yield from steer(s, 11.5, lambda q: gnd(q) and feet(q) > 16.5)
    yield from T.wait(s, 0.06)
    yield from run_to(s, 12.2, 1)
    yield from T.jump(s, 0, 0.55)
    yield from T.until(s, lambda q: q.vy <= 1.0, 0, 0, 1.5)
    yield from T.dash(s, 0, 1, 0)
    yield from T.until(s, lambda q: q.y > 24.2, 0, 0, 2.0)


r.solution = sol15


# --- SALA 16: Bóveda de Portales (26x26, B:12 -> T:14) ---
r = room("16", "Bóveda de Portales", "C", "Portales Verticales (Tab)", 26, 26)
r.frame(top=2, bottom=2, left=2, right=2)
r.open_bottom_safe(12)
r.open_top(14)
r.rect(3, 24, 9, 25, "#")           # foso izquierdo con portal en suelo
r.rect(4, 24, 6, 24, "P")           # losa portal suelo izquierdo (y=2)
r.rect(18, 24, 23, 25, "#")         # foso derecho con portal en suelo
r.rect(19, 24, 21, 24, "P")         # losa portal suelo derecho (y=2)
r.rect(23, 6, 23, 9, "P")           # muro portal alto derecho mirando a la izquierda (y=16..20)
r.rect(2, 11, 2, 14, "P")           # muro portal medio izquierdo mirando a la derecha (y=11..15)
r.rect(11, 16, 16, 16, "=")         # plataforma intermedia central (y=10)
r.rect(11, 8, 17, 8, "=")           # plataforma alta bajo T:14 (y=18)
r.add_orb(13, 13, 19, 13, speed=4.0, phase=0.0)   # orbe barriendo el centro
r.put(14, 23, "C")
r.entry = ("B", 12)
r.exit = ("T", 14)
r.portal_required = True
r.skill = "Sala alta de 26 tiles (Vista Táctica Tab): usar la caída en el foso de portales para salir catapultado a la bóveda superior"
r.notes = [
    "Usa Vista Táctica (`Tab`) para visualizar los dos muros `P` superiores desde la base.",
    "Abre azul en el suelo izquierdo (`x=5`) y naranja en el muro superior derecho (`x=23, y=18`); salta al portal azul para catapultarte arriba."
]
r.time_est = 28


def sol16(s):
    yield from steer(s, 12.5, gnd)
    yield from T.jump(s, -1, 0.30)      # sube al escalón izquierdo (y=2)
    yield from steer(s, 9.2, lambda q: gnd(q) and feet(q) > 1.8)
    yield from T.hold(s, 0, 0, 0.04)
    yield from T.fire(s, "blue", 5.5, 1.95)       # suelo izquierdo (ahora con línea de tiro limpia!)
    yield from T.fire(s, "orange", 23.05, 18.5)   # pared alta derecha mirando a la izquierda
    yield from jump_at(s, 8.2, -1, 0.55)
    yield from steer(s, 5.5, lambda q: q.teleports > 0, 3.0)
    yield from T.wait(s, 0.06)
    yield from T.dash(s, -1, 1, -1)               # remata vuelo diagonal hasta '=' fila 8 (y=18)
    yield from steer(s, 14.5, lambda q: gnd(q) and feet(q) > 17.5)
    yield from T.wait(s, 0.06)
    yield from T.jump(s, 0, 0.55)
    yield from T.until(s, lambda q: q.vy <= 1.0, 0, 0, 1.5)
    yield from T.dash(s, 0, 1, 0)
    yield from T.until(s, lambda q: q.y > 26.2, 0, 0, 2.0)


r.solution = sol16


# --- SALA 17: Mirador del Torreón (26x22, B:12 -> R:12) ---
r = room("17", "Mirador del Torreón", "C", "Mixta (B→R) + E + W", 26, 22)
r.frame(top=2, bottom=2, left=2)
r.rect(24, 0, 25, 7, "#")           # muro derecho superior (salida R:12 en filas 8..11)
r.rect(20, 12, 25, 21, "#")         # balcón de salida derecha (y=10)
r.open_bottom_safe(12)
r.rect(7, 2, 7, 17, "W")            # muro escalable izquierdo
r.rect(16, 2, 16, 17, "W")          # muro escalable derecho
r.rect(16, 8, 16, 11, ".")          # vano abierto para salir hacia la derecha desde el tiro
r.rect(8, 15, 15, 15, "=")          # descanso 1 (y=7)
r.rect(8, 10, 15, 10, "=")          # descanso 2 (y=12)
r.add_conduit(10, 17, 12, 17, on_t=1.20, off_t=1.40, phase=0.0)
r.add_conduit(17, 11, 19, 11, on_t=1.20, off_t=1.40, phase=1.3)
r.put(14, 19, "C")
r.entry = ("B", 12)
r.exit = ("R", 12)
r.skill = "Ascenso entre conductos pulsantes + giro hacia el anexo este del torreón"
r.notes = [
    "Rompe la fatiga vertical abriendo un mirador hacia la derecha (`B→R`) con dos conductos `E` en contrafase."
]
r.time_est = 22


def sol17(s):
    yield from steer(s, 11.5, gnd)
    yield from wait_conduit_off(s, 0, 0.35)
    yield from T.jump(s, 0, 0.55)
    yield from T.until(s, lambda q: q.vy <= 1.0, 0, 0, 1.5)
    yield from T.dash(s, 0, 1, 0)
    yield from steer(s, 11.5, lambda q: gnd(q) and feet(q) > 6.5)
    yield from T.wait(s, 0.06)
    yield from T.jump(s, 0, 0.55)
    yield from T.until(s, lambda q: q.vy <= 1.0, 0, 0, 1.5)
    yield from T.dash(s, 0, 1, 0)
    yield from steer(s, 14.5, lambda q: gnd(q) and feet(q) > 11.5)
    yield from T.wait(s, 0.06)
    yield from wait_conduit_off(s, 1, 0.35)
    yield from jump_at(s, 15.2, 1, 0.35)
    yield from T.until(s, lambda q: q.x >= 17.5, 1, 0, 2.0)
    yield from T.dash(s, 1, 0, 1)       # cruza limpio hacia el balcón (x=20, y=10)
    yield from steer(s, 22.0, gnd)
    yield from run_to(s, 27.0, 1)


r.solution = sol17


# --- SALA 18: Anexo de los Orbes (28x20, L:12 -> T:18) · GEMA 6 ---
r = room("18", "Anexo de los Orbes", "C", "Mixta (L→T) + O + K", 28, 20)
r.frame(top=2, right=2)
r.rect(0, 12, 4, 19, "#")           # entrada izquierda (y=8)
r.rect(5, 18, 25, 19, "~")          # lava profunda en el fondo
r.rect(14, 12, 25, 17, "#")         # plataforma principal del anexo (y=8)
r.open_top(18)                      # salida T:18
r.rect(14, 2, 14, 8, "W")           # muro escalable izquierdo de la chimenea
r.rect(22, 2, 22, 11, "W")          # muro escalable derecho de la chimenea
r.rect(15, 7, 21, 7, "=")           # plataforma alta bajo T:18 (y=13)
r.put(9, 9, "K")                    # cráneo sobre el foso de entrada (y=10.5)
r.add_orb(12, 11, 12, 6, speed=3.8, phase=0.0)   # orbe vertical (y ∈ [8.5, 13.5])
# GEMA 6 en alcoba alta izquierda (fila 6, col 7) sobre '=' (y=12)
r.rect(6, 8, 9, 8, "=")
r.put(7, 6, "G")                    # GEMA 6
r.put(1, 11, "C")
r.entry = ("L", 12)
r.exit = ("T", 18)
r.skill = "Cruce horizontal sobre lava con cráneo + orbe oscuro, seguido de wall-bounce vertical hacia la aguja"
r.notes = [
    "Conecta el mirador con la Aguja de la Inercia (`L→T`).",
    "Gema #6: desde el cráneo `K` o la plataforma alta `=` (fila 7), dashea a la izquierda hacia el balcón `=` (col 7, fila 5) y regresa."
]
r.time_est = 24


def sol18(s):
    yield from run_to(s, 3.6, 1)
    # Esperar a que el orbe esté bien arriba (y > 12.6) para cruzar por debajo con salto bajo + dash por K
    yield from T.until(s, lambda q: q.orbs[0].y > 12.6, 0, 0, 4.0)
    yield from jump_at(s, 4.1, 1, 0.20)
    yield from T.until(s, lambda q: q.x >= 7.2, 1, 0, 2.0)
    yield from T.dash(s, 1, 0, 1)       # destruye K (9.5, 9.5) y cruza bajo el orbe
    yield from steer(s, 18.0, gnd)
    yield from T.wait(s, 0.06)
    yield from T.jump(s, 0, 0.55)
    yield from T.until(s, lambda q: q.vy <= 1.0, 0, 0, 1.5)
    yield from T.dash(s, 0, 1, 0)
    yield from steer(s, 18.5, lambda q: gnd(q) and feet(q) > 12.5)
    yield from T.wait(s, 0.06)
    yield from T.jump(s, 0, 0.55)
    yield from T.until(s, lambda q: q.vy <= 1.0, 0, 0, 1.5)
    yield from T.dash(s, 0, 1, 0)
    yield from T.until(s, lambda q: q.y > 20.2, 0, 0, 2.0)


r.solution = sol18


# --- SALA 19: Aguja de la Inercia (24x26, B:12 -> T:12) ---
r = room("19", "Aguja de la Inercia", "C", "Vertical Avanzado (26t)", 24, 26)
r.frame(top=2, bottom=2, left=2, right=2)
r.open_bottom_safe(12)
r.open_top(12)
r.rect(7, 2, 7, 22, "W")
r.rect(17, 2, 17, 22, "W")
r.rect(8, 19, 13, 19, "=")          # nivel 1 (y=7)
r.rect(11, 13, 16, 13, "=")         # nivel 2 (y=13)
r.rect(8, 7, 15, 7, "=")            # nivel 3 (y=19)
r.put(14, 15, "K")                  # cráneo 1 (y=10.5)
r.put(10, 9, "K")                   # cráneo 2 (y=16.5)
r.add_conduit(11, 21, 13, 21, on_t=1.10, off_t=1.50, phase=0.0)
r.add_orb(9, 4, 15, 4, speed=3.5, phase=0.0)     # orbe superior bajo T:12
r.put(14, 23, "C")
r.entry = ("B", 12)
r.exit = ("T", 12)
r.skill = "Tiro vertical de 26 tiles: conducto inferior, cadena de cráneos diagonales y lectura del orbe en la salida superior"
r.notes = [
    "Sala insignia del Torreón Interior: ascenso fluido combinando `E`, `W`, `K` y un orbe `O` custodiando el vano `T:12`."
]
r.time_est = 28


def sol19(s):
    yield from steer(s, 12.0, gnd)
    yield from wait_conduit_off(s, 0, 0.35)
    yield from T.jump(s, 0, 0.55)
    yield from T.until(s, lambda q: q.vy <= 1.0, 0, 0, 1.5)
    yield from T.dash(s, 0, 1, 0)
    yield from steer(s, 11.5, lambda q: gnd(q) and feet(q) > 6.5)
    yield from T.wait(s, 0.06)
    yield from jump_at(s, 12.0, 1, 0.50)
    yield from T.until(s, lambda q: q.x >= 12.6, 1, 0, 1.5)
    yield from T.dash(s, 1, 1, 1)       # destruye K1 (14.5, 10.5)
    yield from T.until(s, lambda q: not q.dashing, 1, 0, 1.0)
    yield from T.dash(s, 0, 1, 1)       # usa la recarga para subir a nivel 2 (y=13)
    yield from steer(s, 13.0, lambda q: gnd(q) and feet(q) > 12.5)
    yield from T.wait(s, 0.06)
    yield from jump_at(s, 12.0, -1, 0.50)
    yield from T.until(s, lambda q: q.x <= 11.4, -1, 0, 1.5)
    yield from T.dash(s, -1, 1, -1)     # destruye K2 (10.5, 16.5)
    yield from T.until(s, lambda q: not q.dashing, -1, 0, 1.0)
    yield from T.dash(s, 0, 1, -1)      # usa la recarga para subir a nivel 3 (y=19)
    yield from steer(s, 12.5, lambda q: gnd(q) and feet(q) > 18.5)
    yield from T.wait(s, 0.06)
    yield from T.until(s, lambda q: q.orbs[0].x > 14.0, 0, 0, 4.0)
    yield from T.jump(s, 0, 0.55)
    yield from T.until(s, lambda q: q.vy <= 1.0, 0, 0, 1.5)
    yield from T.dash(s, 0, 1, 0)
    yield from T.until(s, lambda q: q.y > 26.2, 0, 0, 2.0)


r.solution = sol19


# --- SALA 20: Corona del Torreón (26x22, B:12 -> R:14) ---
r = room("20", "Corona del Torreón", "C", "Cima + Transición (B→R)", 26, 22)
r.frame(top=2, bottom=2, left=2)
r.rect(24, 0, 25, 9, "#")           # salida R:14 en filas 10..13
r.rect(18, 14, 25, 21, "#")         # plataforma de salida hacia Zona D (y=8)
r.open_bottom_safe(12)
r.rect(8, 15, 16, 15, "=")          # plataforma intermedia (y=7)
r.rect(4, 20, 7, 21, "#")
r.rect(4, 20, 6, 20, "P")           # portal suelo izquierdo (y=2, al ras del suelo)
r.rect(16, 4, 18, 4, "P")           # portal bóveda alta derecha (y=17)
r.rect(16, 2, 18, 3, "#")
r.put(14, 19, "C")
r.put(22, 13, "C")                  # checkpoint al entrar a la Galería de la Inercia (Zona D)
r.entry = ("B", 12)
r.exit = ("R", 14)
r.portal_required = True
r.skill = "Cierre de Zona C: portal rápido hacia la galería aérea y respiro con checkpoint antes de Zona D"
r.notes = [
    "Corona el Torreón Interior a 189 tiles sobre el puente inicial; lanza al jugador hacia la Galería de la Inercia."
]
r.time_est = 18


def sol20(s):
    yield from steer(s, 12.0, gnd)
    yield from T.jump(s, -1, 0.35)      # sube al piso izquierdo (y=2)
    yield from steer(s, 8.8, lambda q: gnd(q) and feet(q) > 1.8)
    yield from T.hold(s, 0, 0, 0.04)
    yield from T.fire(s, "blue", 5.5, 1.95)
    yield from T.fire(s, "orange", 17.5, 17.05)
    yield from jump_at(s, 8.0, -1, 0.45)
    yield from steer(s, 5.5, lambda q: q.teleports > 0, 3.0)
    yield from steer(s, 21.0, gnd)
    yield from run_to(s, 27.0, 1)


r.solution = sol20
