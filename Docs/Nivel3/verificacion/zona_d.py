# -*- coding: utf-8 -*-
"""ZONA D · Bastión del Villano y Rescate (Salas 15–20): Las 4 pruebas de maestría total, Boss Fight de 3 fases (Sala 19) y Rescate (Sala 20)."""
from plano import room, feet
from helpers import (
    gnd, air, touching, rising_done, run_to, jump_at, land, steer,
    climb, kick_up_single, wall_bounce, wavedash, hyperdash, wait_conduit_off, dash_skull,
)
import tas as T


# =============================================================================
# SALA 15: Bastión de la Sombra (36x38, B:16 -> T:18) · GEMA #9
# Torreón maestro de 38 tiles: 3 Cráneos K + Wall-Bounce + Doble Fling reutilizando P1 + 2E + 2O + K4..K6 -> T:18
# =============================================================================
r = room("15", "Bastión de la Sombra", "D", "Maestría Vertical 38t · Doble Fling + 6 Cráneos", 36, 38)
r.frame(top=2, bottom=2, left=2, right=2)
r.open_bottom_safe(16)               # B:16 sello '=' anti-bucle (cols 15..18, fila 37)
r.open_top(18)                       # T:18 (cols 17..20)
r.rect(2, 36, 14, 37, "~")           # lava izquierda
r.rect(25, 36, 33, 37, "~")          # lava derecha
r.rect(19, 36, 24, 37, "#")
r.rect(19, 36, 24, 36, "P")          # P1 pozo maestro central (x=19..25, y=2) — reutilizado 2 VECES!
# Tramo 1 (filas 22..36): escalera diagonal de 3 Cráneos K1..K3 + Wall-Bounce bajo E1 -> mirador 1 (y=16)
r.put(21, 32, "K")                   # K1 (21.5, 5.5)
r.put(25, 29, "K")                   # K2 (25.5, 8.5)
r.put(29, 26, "K")                   # K3 (29.5, 11.5)
r.rect(30, 26, 33, 26, "=")          # descanso este (y=12)
r.rect(33, 18, 33, 27, "W")          # muro W este
r.add_conduit(28, 22, 31, 22, on_t=1.00, off_t=1.50, phase=0.0)
r.rect(25, 21, 30, 21, "=")          # mirador 1 (y=17) — POR ENCIMA de P2 (y=14)!
# Lanzadera 1 (P2 izquierda, cols 5..8, fila 24 -> y=14, cara +Y!)
r.rect(5, 24, 8, 25, "#")
r.rect(5, 24, 8, 24, "P")            # P2 lanzadera 1 (x=5..9, y=14)
# Tramo 2 (filas 13..20): tras Fling 1 -> K4 -> puente central con Checkpoint C + Orbe O1 -> mirador 2 (y=25)
r.put(9, 17, "K")                    # K4 (9.5, 20.5)
r.rect(12, 17, 19, 17, "#")          # puente central Checkpoint (y=21)
r.put(15, 16, "C")                   # Checkpoint intermedio (>10s!)
r.add_orb(13, 14, 19, 14, speed=3.6, phase=0.0)
r.rect(19, 14, 22, 14, "=")          # mirador 2 (y=24) — POR ENCIMA de P3 (y=22)!
# Lanzadera 2 (P3 derecha, cols 28..31, fila 16 -> y=22, cara +Y!)
r.rect(28, 16, 31, 17, "#")
r.rect(28, 16, 31, 16, "P")          # P3 lanzadera 2 (x=28..32, y=22)
# Desvío experto GEMA #9 (cámara alta oeste sobre pinchos, accesible desde puente central por D + Wall-Bounce)
r.rect(5, 13, 7, 13, "D")            # D gema (y=25)
r.rect(2, 6, 2, 14, "W")             # muro W oeste alto
r.rect(7, 10, 9, 10, "#")
r.rect(7, 9, 9, 9, "^")
r.put(4, 7, "G")                     # GEMA #9 (4.5, 30.5)
# Tramo 3 (filas 2..13): tras Fling 2 (caída de 22 tiles al pozo P1!) -> E2 + K5 -> K6 + O2 -> T:18!
r.add_conduit(26, 10, 28, 10, on_t=1.00, off_t=1.50, phase=0.5)
r.put(27, 8, "K")                    # K5 (27.5, 29.5)
r.put(23, 6, "K")                    # K6 (23.5, 31.5)
r.put(19, 4, "K")                    # K7 (19.5, 33.5) directo bajo T:18 (cols 17..20)!
r.add_orb(12, 6, 17, 6, speed=3.8, phase=0.4)
r.put(16, 36, "C")
r.entry = ("B", 16)
r.exit = ("T", 18)
r.portal_required = True
r.skill = "Torreón definitivo de 38 tiles (Tab): K1–K3 + Wall-Bounce bajo E1 → Doble Fling en pozo P1 → Checkpoint + K4–K7 entre E2 y O1/O2 → T:18"
r.notes = [
    "Inicia Zona D (Bastión del Villano): el ascenso más alto del juego (`38 tiles`) exige Vista Táctica (`Tab`) y dominio total de portales y cráneos.",
    "Tramo 1: encadena `K1`–`K3` + Wall-Bounce bajo `E1` al mirador 1; Fling 1 (`P1`→`P2`) captura `K4` hacia el Checkpoint central.",
    "Tramo 2: sube a mirador 2, reubica naranja en `P3`, cae 22 tiles al mismo pozo `P1` y remata `K5`–`K7` hasta `T:18`.",
    "**GEMA #9 (desvío experto):** desde el puente central, salta al oeste sobre `D`, haz Wall-Bounce en `W` por la gema sobre los pinchos y regresa al puente."
]
r.time_est = 82


def sol15(s):
    # Tramo 1: K1 -> K2 -> K3 -> '=' descanso este (y=12)
    yield from run_to(s, 18.2, 1)
    yield from T.jump(s, 1, 0.45)
    yield from dash_skull(s, 21.5, 5.5, 1, 3.4, 1)    # K1
    yield from dash_skull(s, 25.5, 8.5, 1, 3.4, 1)    # K2
    yield from dash_skull(s, 29.5, 11.5, 1, 3.4, 1)   # K3 -> recarga dash!
    yield from T.dash(s, 1, 1, 1)
    yield from steer(s, 31.5, lambda q: gnd(q) and feet(q) > 11.5)   # '=' este (y=12)
    yield from T.wait(s, 0.04)
    # Wall-Bounce en W este (col 33) sorteando E1 -> mirador 1 (y=17)
    yield from wait_conduit_off(s, 0, 0.65)
    yield from run_to(s, 32.1, 1)
    yield from T.jump(s, 1, 0.40)
    yield from T.until(s, lambda q: q.x >= 32.4 and q.vy <= 5.0, 1, 0, 1.5)
    yield from wall_bounce(s, 1, 0.06, 0.55)
    yield from steer(s, 27.5, lambda q: gnd(q) and feet(q) > 16.5)   # mirador 1 (y=17)
    yield from T.wait(s, 0.06)
    # Fling 1: azul P1 (22.5, 2) y naranja P2 (7.0, 14)
    yield from T.fire(s, "blue", 22.5, 1.95)
    yield from T.fire(s, "orange", 7.0, 13.95)
    yield from run_to(s, 24.4, -1)
    yield from steer(s, 22.5, lambda q: q.teleports >= 1, 3.0)
    # Emerge de P2 (7, 14) -> K4 (9.5, 20.5) -> puente Checkpoint (y=21)
    yield from dash_skull(s, 9.5, 20.5, 0, 3.5, 1)    # K4 -> recarga dash!
    yield from T.dash(s, 1, 1, 1)
    yield from T.until(s, lambda q: not q.dashing, 1, 0, 1.0)
    yield from steer(s, 15.5, lambda q: gnd(q) and feet(q) > 20.5)   # puente central (y=21)
    yield from T.wait(s, 0.06)
    # Subir a mirador 2 (19..22, y=24) sorteando Orbe O1
    yield from T.until(s, lambda q: q.orbs[0].x < 15.5, 0, 0, 4.0)
    yield from jump_at(s, 18.2, 1, 0.45)
    yield from steer(s, 20.5, lambda q: gnd(q) and feet(q) > 23.5)   # mirador 2 (y=24)
    yield from T.wait(s, 0.06)
    # Fling 2: reubica naranja a P3 (30.0, 22), azul sigue en P1 (22.5, 2)!
    yield from T.fire(s, "orange", 30.0, 21.95)
    yield from T.until(s, lambda q: all(not q.conduits[1].is_active(q.t + dt) for dt in (1.0, 1.3, 1.6)) and q.orbs[1].pos_at(q.t + 2.2)[0] < 15.5, 0, 0, 6.0)
    # Caer del borde derecho de mirador 2 (x=23.2) directo al pozo P1 (x=22.5, y=2) — caída de 22 tiles!
    yield from run_to(s, 23.2, 1)
    yield from steer(s, 22.5, lambda q: q.teleports >= 2, 3.0)
    # Emerge de P3 (30, 22) a 24 u/s -> K5 -> K6 -> K7 -> T:18!
    yield from dash_skull(s, 27.5, 29.5, -1, 3.5, -1) # K5
    yield from dash_skull(s, 23.5, 31.5, -1, 3.5, -1) # K6
    yield from dash_skull(s, 19.5, 33.5, -1, 3.5, 0)  # K7 -> recarga dash!
    yield from T.dash(s, 0, 1, 0)                     # remate vertical directo por T:18!
    yield from steer(s, 18.8, lambda q: q.y > 38.2, 2.5)


r.solution = sol15


# =============================================================================
# SALA 16: Cámara de los Ejes (44x36, B:10 -> R:12)
# Cambio de eje vertical <-> horizontal en una misma sala: chimenea de 3 Cráneos K + Wall-Bounce -> Fling 1 este (+24 u/s) por túnel E2 -> Checkpoint -> Fling 2 este + 3 Cráneos K entre 2 Orbes O + D -> R:12
# =============================================================================
r = room("16", "Cámara de los Ejes", "D", "Cambio de Eje V↔H · Doble Cañón + 6 Cráneos", 44, 36)
r.frame(top=2, bottom=2, left=2)
r.open_bottom_safe(10)               # B:10 sello '=' anti-bucle (cols 9..12, fila 35)
r.rect(42, 0, 43, 8, "#")            # pared derecha superior (deja salida R:12 abierta en filas 9..11)
r.rect(39, 12, 43, 35, "#")          # pared derecha inferior y umbral salida R:12 (y=24)
r.rect(14, 34, 38, 35, "~")          # lava continua en toda la base (25 tiles!)
# EJE VERTICAL OESTE (cols 2..15, filas 2..35): 3 Cráneos K verticales + Wall-Bounce bajo E1 -> mirador alto (y=25)
r.put(8, 30, "K")                    # K1 (8.5, 5.5)
r.put(7, 28, "K")                    # K2 (7.5, 7.5)
r.put(8, 25, "K")                    # K3 (8.5, 10.5)
r.rect(2, 13, 2, 24, "W")            # muro W oeste
r.rect(9, 22, 12, 22, "=")           # descanso medio (y=14)
r.add_conduit(4, 17, 6, 17, on_t=1.00, off_t=1.50, phase=0.0)
r.rect(4, 12, 9, 12, "=")            # mirador alto oeste (y=24)
# Fling 1 (eje vertical -> horizontal este): pozo P1 (12..15, fila 34 -> y=2) y cañón muro oeste P2 (col 2, filas 6..9, cara +X!)
r.rect(12, 34, 15, 35, "#")
r.rect(12, 34, 15, 34, "P")          # P1 pozo oeste (x=12..16, y=2)
r.rect(2, 6, 2, 9, "P")              # P2 cañón este (x=3.0, y=26..30) — dispara a +24 u/s hacia el este!
# Pasillo aéreo superior con pinchos y Conducto E2 hacia isla central Checkpoint (cols 18..24, fila 14 -> y=22)!
r.rect(11, 2, 15, 4, "#")
r.rect(11, 5, 15, 5, "v")
r.add_conduit(14, 7, 14, 9, on_t=1.00, off_t=1.50, phase=0.6)
r.rect(18, 14, 24, 15, "#")          # isla central Checkpoint (y=22)
r.put(21, 13, "C")                   # Checkpoint intermedio!
# Fling 2 (centro -> este sobre gran mar de lava): pozo P3 (26..29, fila 34 -> y=2) y cañón muro central P4 (col 24, filas 16..19, cara +X!)
# Nota: para disparar a la cara +X de P4, mirador 2 está al ESTE de col 24 (cols 26..29, fila 14 -> y=22)!
r.rect(26, 34, 29, 35, "#")
r.rect(26, 34, 29, 34, "P")          # P3 pozo central-este (x=26..30, y=2, despejado del muro P4!)
r.rect(23, 16, 24, 20, "#")
r.rect(24, 16, 24, 19, "P")          # P4 cañón este (x=25.0, y=16..20, cara +X!)
r.rect(26, 14, 29, 14, "=")          # mirador de tiro 2 (y=22, vista directa a P3 y cara +X de P4!)
# Tramo final aéreo tras Fling 2: cadena ascendente de 3 Cráneos K4..K6 + 2 Orbes O1/O2 + D -> R:12 (y=24)!
r.put(29, 18, "K")                   # K4 (29.5, 17.5) captura salida de P4 (y=18)!
r.put(33, 16, "K")                   # K5 (33.5, 19.5)
r.put(37, 14, "K")                   # K6 (37.5, 21.5)
r.add_orb(31, 19, 31, 11, speed=3.8, phase=0.0)
r.add_orb(35, 11, 35, 19, speed=3.8, phase=0.8)
r.rect(36, 17, 38, 17, "D")          # D de rescate opcional (y=19)
r.put(10, 34, "C")
r.entry = ("B", 10)
r.exit = ("R", 12)
r.portal_required = True
r.skill = "Cambio de ejes V↔H: ascenso K1–K3 + Wall-Bounce → Fling 1 (+24 u/s) bajo E2 → Checkpoint → Fling 2 + escalera aérea K4–K6 entre 2 Orbes O → R:12"
r.notes = [
    "Cámara de cambio de eje (44×36): empieza en ascenso vertical puro (`K1`–`K3` + Wall-Bounce) y vira abruptamente a velocidad horizontal extrema.",
    "Fling 1 (`P1`→`P2`): caída de 22 tiles para salir disparado al este a `+24 u/s` bajo `E2` hasta el Checkpoint central.",
    "Fling 2 (`P3`→`P4`): caída de 20 tiles para catapultarte hacia `K4`–`K6` sorteando dos Orbes en contrafase hasta `R:12`."
]
r.time_est = 78


def sol16(s):
    # Eje vertical oeste: K1 -> K2 -> K3 -> '=' medio (y=16)
    yield from run_to(s, 9.5, -1)
    yield from T.jump(s, -1, 0.45)
    yield from dash_skull(s, 8.5, 5.5, 0, 3.4, -1)    # K1
    yield from dash_skull(s, 7.5, 7.5, 0, 3.4, 1)     # K2
    yield from dash_skull(s, 8.5, 10.5, 0, 3.4, 1)    # K3 -> recarga dash!
    yield from T.dash(s, 1, 1, 1)
    yield from steer(s, 10.5, lambda q: gnd(q) and feet(q) > 13.5)   # '=' medio (y=14)
    yield from T.wait(s, 0.04)
    # Wall-Bounce en W oeste (col 2) sorteando E1 + dash ↑ recargado -> mirador alto '=' (y=24)
    yield from T.until(s, lambda q: all(not q.conduits[0].is_active(q.t + dt) for dt in (0.6, 0.9, 1.2, 1.45)), 0, 0, 5.0)
    yield from jump_at(s, 9.2, -1, 0.50)
    yield from T.until(s, lambda q: touching(q), -1, 0, 2.0)
    yield from wall_bounce(s, -1, 0.06, 0.60)
    yield from T.until(s, lambda q: q.vy <= 1.0, 1, 0, 1.5)
    yield from T.dash(s, 0, 1, 1)                     # usa recarga del Wall-Bounce para alcanzar y=24!
    yield from steer(s, 6.8, lambda q: gnd(q) and feet(q) > 23.5)    # mirador alto (y=24)
    yield from T.wait(s, 0.06)
    # Fling 1: azul P1 (14.0, 2) y naranja cañón oeste P2 (2.95, 28.0)
    yield from T.fire(s, "blue", 14.0, 1.95)
    yield from T.fire(s, "orange", 2.95, 28.0)
    yield from T.until(s, lambda q: all(not q.conduits[1].is_active(q.t + dt) for dt in (1.1, 1.4, 1.7)), 0, 0, 5.0)
    # Caer caminando desde el borde derecho del mirador alto (pasa DEBAJO de E2 en y=26..29!) hacia pozo P1 (14.0, 2)
    yield from run_to(s, 10.6, 1)
    yield from T.until(s, lambda q: q.x >= 13.4, 1, 0, 2.0)
    yield from steer(s, 14.0, lambda q: q.teleports >= 1, 3.0)
    # Teleport 1 dispara al este desde (3, 28) a +24 u/s atravesando E2 -> isla Checkpoint (y=22)
    yield from T.until(s, lambda q: q.x >= 14.5, 1, 0, 2.0)
    yield from T.dash(s, 1, 0, 1)
    yield from steer(s, 21.0, lambda q: gnd(q) and feet(q) > 21.5)   # isla Checkpoint (y=22)
    yield from T.wait(s, 0.06)
    # Saltar a mirador 2 (26..29, y=22) al este de col 24 para abrir P3 y P4
    yield from jump_at(s, 23.8, 1, 0.30)
    yield from steer(s, 27.5, lambda q: gnd(q) and feet(q) > 21.5)   # mirador 2 (y=22)
    yield from T.wait(s, 0.06)
    # Fling 2: azul P3 (28.0, 2) y naranja cañón P4 (24.95, 18.0)
    yield from T.fire(s, "blue", 28.0, 1.95)
    yield from T.fire(s, "orange", 24.95, 18.0)
    yield from T.until(s, lambda q: q.orbs[0].pos_at(q.t + 1.55)[1] > 21.5 and q.orbs[1].pos_at(q.t + 1.90)[1] < 19.5, 0, 0, 7.0)
    # Caer desde borde derecho de mirador 2 (x=30.4, despejado de P4!) hacia el pozo P3 (28.0, 2) — caída de 20 tiles!
    yield from run_to(s, 30.4, 1)
    yield from steer(s, 28.0, lambda q: q.teleports >= 2, 3.0)
    # Sale disparado al este desde (25, 18) -> K4 (29.5, 17.5) -> K5 (33.5, 19.5) -> K6 (37.5, 21.5) -> R:12 (y=24)!
    yield from dash_skull(s, 29.5, 17.5, 1, 3.5, 1)   # K4
    yield from dash_skull(s, 33.5, 19.5, 1, 3.5, 1)   # K5
    yield from dash_skull(s, 37.5, 21.5, 1, 3.5, 1)   # K6 -> recarga dash!
    yield from T.dash(s, 1, 1, 1)
    yield from land(s, 1)
    yield from run_to(s, 45.0, 1)


r.solution = sol16


# =============================================================================
# SALA 17: Santuario de la Precisión (56x26, L:20 -> R:20) · GEMA #10
# Maestría horizontal+vertical (56x26): Wavedash + 3 Cráneos K entre O1/E1 -> Wall-Bounce + Fling 1 por rendija de pinchos -> Checkpoint (+ Gema #10) -> D1/D2 + O2/E2 -> Fling 2 + 3 Cráneos K -> R:20
# =============================================================================
r = room("17", "Santuario de la Precisión", "D", "Maestría 56t · Doble Portal + 6 Cráneos + Gema #10", 56, 26)
r.frame(top=2)
r.rect(0, 20, 6, 25, "#")            # pista Wavedash entrada L:20 (y=6)
r.rect(7, 24, 49, 25, "~")           # 43 tiles de lava en el fondo!
r.rect(50, 20, 55, 25, "#")          # umbral salida R:20 (y=6)
# Tramo 1 (cols 7..22): Wavedash + 3 Cráneos K1..K3 entre O1 y E1 -> Wall-Bounce a mirador 1
r.put(11, 17, "K")                   # K1 (11.5, 8.5)
r.put(15, 16, "K")                   # K2 (15.5, 9.5)
r.put(19, 17, "K")                   # K3 (19.5, 8.5)
r.add_orb(13, 21, 13, 13, speed=3.8, phase=0.2)
r.add_conduit(17, 15, 17, 17, on_t=1.00, off_t=1.50, phase=0.7)
# Subida al cañón 1: pozo P1 (20..23, fila 23 -> y=3) y cañón muro P2 (col 19, filas 7..10, cara +X!)
r.rect(20, 23, 23, 25, "#")
r.rect(20, 23, 23, 23, "P")          # P1 pozo 1 (x=20..24, y=3)
r.rect(18, 6, 19, 13, "#")           # torre cañón central-oeste
r.rect(19, 7, 19, 10, "P")           # P2 cañón este (x=20.0, y=15..19, cara +X!)
r.rect(22, 16, 25, 16, "=")          # descanso 1 (y=10)
r.rect(25, 10, 25, 18, "W")          # muro W para Wall-Bounce hacia mirador 1
r.rect(21, 11, 24, 11, "=")          # mirador 1 (y=15, vista directa a P1 y cara +X de P2!)
# Rendija de pinchos que se cruza disparado desde P2 a +22 u/s -> isla central Checkpoint (cols 29..34, fila 14 -> y=12)!
r.rect(26, 2, 28, 6, "#")
r.rect(26, 7, 28, 7, "v")
r.rect(26, 13, 28, 14, "#")
r.rect(26, 12, 28, 12, "^")
r.rect(29, 14, 34, 15, "#")          # isla central Checkpoint (y=12)
r.put(31, 13, "C")                   # Checkpoint intermedio!
# Desvío experto GEMA #10 (la gema más difícil del juego: bóveda alta central con Wall-Bounce + D sobre pinchos!)
r.rect(34, 4, 34, 11, "W")           # muro W derecho para escalar hacia Gema #10 (deja filas 12..13 abiertas hacia D1!)
r.rect(29, 8, 31, 8, "D")            # losa D aérea (y=18, deja cols 32..33 libres para el Wall-Bounce!)
r.rect(28, 4, 28, 7, "#")
r.rect(28, 8, 28, 8, "v")
r.put(30, 4, "G")                    # GEMA #10 (30.5, 21.5) en lo más alto del santuario!
# Tramo 2 (cols 35..50): D1 -> D2 sorteando O2 y E2 -> Portal 2 sobre aguja de obsidiana -> K4..K6 -> R:20!
r.rect(36, 14, 38, 14, "D")          # D1 (y=12)
r.add_orb(39, 18, 39, 10, speed=3.8, phase=0.0)
r.rect(40, 14, 42, 14, "D")          # D2 (y=12)
r.add_conduit(43, 11, 43, 13, on_t=1.00, off_t=1.50, phase=0.4)
r.rect(40, 23, 43, 25, "#")
r.rect(40, 23, 43, 23, "P")          # P3 pozo 2 (x=40..44, y=3)
r.rect(44, 13, 45, 23, "#")          # aguja bloqueadora de obsidiana
r.rect(44, 12, 45, 12, "^")
r.rect(46, 2, 49, 2, "P")            # P4 bóveda techo final (x=46..50, y=23)
r.put(47, 13, "K")                   # K4 (47.5, 12.5)
r.put(48, 17, "K")                   # K5 (48.5, 8.5)
r.put(49, 19, "K")                   # K6 (49.5, 6.5)
r.put(1, 19, "C")
r.entry = ("L", 20)
r.exit = ("R", 20)
r.portal_required = True
r.skill = "Santuario 56t: Wavedash + K1–K3 entre O1/E1 → Wall-Bounce + Fling 1 por rendija de pinchos → Checkpoint → D1/D2 + O2/E2 → Portal 2 + K4–K6"
r.notes = [
    "Penúltima prueba de maestría: combina Wavedash, cadenas aéreas de cráneos, Wall-Bounce, cañón portal por rendija de pinchos y descenso de reacción con 3 cráneos.",
    "**GEMA #10 (desvío experto final):** desde el Checkpoint central, escala el muro `W` derecho por Wall-Bounce hasta la losa `D` aérea, haz dash `↑` por la 10.ª y última gema y regresa vivo al Checkpoint."
]
r.time_est = 80


def sol17(s):
    # Tramo 1: Wavedash + K1..K3 -> '=' descanso 1 (y=10)
    yield from run_to(s, 3.0, 1)
    yield from T.until(s, lambda q: q.orbs[0].pos_at(q.t + 0.65)[1] > 10.2 and (not q.conduits[0].is_active(q.t + 0.90)) and (not q.conduits[0].is_active(q.t + 1.20)), 0, 0, 6.0)
    yield from wavedash(s, 1, 0.12, 0.45)
    yield from dash_skull(s, 11.5, 8.5, 1, 3.4, 1)    # K1
    yield from dash_skull(s, 15.5, 9.5, 1, 3.4, 1)    # K2
    yield from dash_skull(s, 19.5, 8.5, 1, 3.4, 1)    # K3 -> recarga dash!
    yield from T.dash(s, 1, 1, 1)
    yield from steer(s, 23.5, lambda q: gnd(q) and feet(q) > 9.5)    # '=' descanso 1 (y=10)
    yield from T.wait(s, 0.04)
    # Wall-Bounce en W (col 25) -> mirador 1 (21..24, y=15)
    yield from run_to(s, 24.2, 1)
    yield from T.jump(s, 1, 0.35)
    yield from T.until(s, lambda q: q.x >= 24.4 and q.vy <= 5.0, 1, 0, 1.5)
    yield from wall_bounce(s, 1, 0.06, 0.50)
    yield from steer(s, 22.5, lambda q: gnd(q) and feet(q) > 14.5)   # mirador 1 (y=15)
    yield from T.wait(s, 0.06)
    # Fling 1: azul P1 (22.0, 3) y naranja cañón este P2 (19.95, 17.0)
    yield from T.fire(s, "blue", 22.0, 2.95)
    yield from T.fire(s, "orange", 19.95, 17.0)
    # Caer del mirador 1 (por borde izquierdo x=20.4 -> evita '=' en y=10!) al pozo P1 (22.0, 3) — caída 12 tiles!
    yield from run_to(s, 20.4, -1)
    yield from T.until(s, lambda q: q.y < 9.5, 0, 0, 2.0)
    yield from steer(s, 22.0, lambda q: q.teleports >= 1, 3.0)
    # Sale disparado hacia el este por la rendija de pinchos (y=17) -> isla Checkpoint (y=12)
    yield from T.until(s, lambda q: q.x >= 25.5, 1, 0, 2.0)
    yield from T.dash(s, 1, 0, 1)
    yield from steer(s, 31.5, lambda q: gnd(q) and feet(q) > 11.5)   # isla Checkpoint (y=12)
    yield from T.wait(s, 0.06)
    # Tramo 2: D1 -> D2 sorteando O2 y E2 -> Portal 2 sobre aguja -> K4..K6 -> R:20!
    yield from T.until(s, lambda q: all(q.orbs[1].pos_at(q.t + dt)[1] < 11.2 for dt in (0.75, 0.95, 1.15)) and all(not q.conduits[1].is_active(q.t + dt) for dt in (1.0, 1.3, 1.6)), 0, 0, 7.0)
    yield from jump_at(s, 33.8, 1, 0.35)
    yield from steer(s, 37.2, lambda q: gnd(q) and feet(q) > 11.5)   # D1 (y=12)
    yield from T.jump(s, 1, 0.40)
    yield from steer(s, 41.2, lambda q: gnd(q) and feet(q) > 11.5)   # D2 (y=12)
    # Desde D2 abre naranja en bóveda P4 (47.5, 23), salta a derecha de D2 y abre azul en P3 (42.5, 3)
    yield from T.fire(s, "orange", 47.5, 23.05)
    yield from T.jump(s, 1, 0.25)
    yield from T.until(s, lambda q: q.x >= 43.2, 1, 0, 2.0)
    yield from T.fire(s, "blue", 42.5, 2.95)
    yield from steer(s, 42.5, lambda q: q.teleports >= 2, 3.0)
    # Cae desde P4 (47.5, 23) -> K4 -> K5 -> K6 -> R:20!
    yield from T.until(s, lambda q: q.y <= 15.0, 0, 0, 2.5)
    yield from dash_skull(s, 47.5, 12.5, 0, 3.4, 1)   # K4
    yield from dash_skull(s, 48.5, 8.5, 0, 3.4, 1)    # K5
    yield from dash_skull(s, 49.5, 6.5, 0, 3.4, 1)    # K6 -> recarga dash!
    yield from T.dash(s, 1, 1, 1)
    yield from land(s, 1)
    yield from run_to(s, 57.0, 1)


r.solution = sol17


# =============================================================================
# SALA 18: Antesala del Juicio (54x28, L:25 -> R:25)
# Examen final antes del Jefe (3 portales + 6 cráneos): Wavedash + K1..K3 + O1 -> Wall-Bounce bajo E1 -> Caída Infinita Portal (P1<->P2 -> P3) por túnel E2 -> Checkpoint -> D1 + Portal 3 + K4..K6 ante O2 -> Último Checkpoint Real -> R:25!
# =============================================================================
r = room("18", "Antesala del Juicio", "D", "Examen Final · 3 Portales + 6 Cráneos + 2E/2O", 54, 28)
r.frame(top=2)
r.rect(0, 25, 5, 27, "#")            # pista Wavedash entrada L:25 (y=3)
r.rect(6, 26, 48, 27, "~")           # 43 tiles de lava continua!
r.rect(49, 25, 53, 27, "#")          # alfombra real de salida R:25 con último Checkpoint pre-Boss!
# Tramo 1 (cols 6..21): Wavedash + 3 Cráneos K1..K3 sorteando O1 -> subida Wall-Bounce bajo E1
r.put(10, 22, "K")                   # K1 (10.5, 5.5)
r.put(14, 21, "K")                   # K2 (14.5, 6.5)
r.put(18, 22, "K")                   # K3 (18.5, 5.5)
r.add_orb(12, 24, 12, 16, speed=3.8, phase=0.4)
r.rect(20, 22, 22, 22, "=")          # descanso 1 (y=6)
r.rect(19, 13, 19, 20, "W")          # muro W central-oeste (deja filas 21..24 abiertas para entrar a '='!)
r.add_conduit(20, 18, 22, 18, on_t=1.00, off_t=1.50, phase=0.0)
r.rect(20, 16, 23, 16, "=")          # mirador de lanzamiento (y=12)
# Tramo 2 (cols 19..34): CAÍDA INFINITA PORTAL (P1 suelo <-> P2 techo) -> recolocar naranja a cañón P3 (+24 u/s) por túnel E2!
r.rect(23, 25, 27, 27, "#")
r.rect(23, 25, 27, 25, "P")          # P1 pozo infinito (x=23..28, y=3)
r.rect(23, 2, 27, 2, "P")            # P2 techo infinito (x=23..28, y=25)
r.rect(18, 9, 19, 12, "#")           # torre cañón
r.rect(19, 9, 19, 12, "P")           # P3 cañón este (x=20.0, y=15..19, cara +X!)
# Túnel de pinchos + Conducto E2 hacia isla Checkpoint (cols 33..37, fila 15 -> y=13)
r.rect(29, 2, 31, 7, "#")
r.rect(29, 8, 31, 8, "v")
r.rect(29, 15, 31, 16, "#")
r.rect(29, 14, 31, 14, "^")
r.add_conduit(30, 10, 30, 12, on_t=1.00, off_t=1.50, phase=0.6)
r.rect(33, 15, 37, 16, "#")          # isla central Checkpoint (y=13)
r.put(35, 14, "C")                   # Checkpoint intermedio!
# Tramo 3 (cols 38..53): D1 -> Portal 3 sobre portón real -> K4..K6 ante O2 -> Alfombra Real + Último Checkpoint!
r.rect(39, 15, 41, 15, "D")          # D1 (y=13)
r.rect(39, 25, 42, 27, "#")
r.rect(39, 25, 42, 25, "P")          # P4 pozo 3 (x=39..43, y=3)
r.rect(43, 14, 44, 25, "#")          # portón real de obsidiana
r.rect(43, 13, 44, 13, "^")
r.rect(45, 2, 48, 2, "P")            # P5 bóveda techo real (x=45..49, y=25)
r.add_orb(45, 22, 45, 14, speed=3.8, phase=0.2)
r.put(46, 15, "K")                   # K4 (46.5, 12.5)
r.put(47, 19, "K")                   # K5 (47.5, 8.5)
r.put(48, 22, "K")                   # K6 (48.5, 5.5)
r.put(51, 24, "C")                   # Último Checkpoint antes del Salón del Trono (Sala 19)!
r.put(1, 24, "C")
r.entry = ("L", 25)
r.exit = ("R", 25)
r.portal_required = True
r.skill = "Examen final (3 portales + 6 cráneos): Wavedash + K1–K3 + O1 → Wall-Bounce bajo E1 → Caída Infinita (P1↔P2→P3) por túnel E2 → Checkpoint → D1 + Portal 3 + K4–K6 ante O2"
r.notes = [
    "La prueba más completa del juego antes del Jefe Final: exige 3 teletransportes, 6 Cráneos Flotantes, Wavedash, Wall-Bounce, Caída Infinita y precisión bajo Orbes y Conductos.",
    "El último tramo culmina sobre la alfombra real con el **Checkpoint definitivo** que precede a la Sala 19 (Salón del Trono)."
]
r.time_est = 88


def sol18(s):
    # Tramo 1: Wavedash + K1..K3 -> '=' descanso 1 (y=6)
    yield from run_to(s, 2.5, 1)
    yield from T.until(s, lambda q: q.orbs[0].pos_at(q.t + 0.65)[1] > 8.2, 0, 0, 4.0)
    yield from wavedash(s, 1, 0.12, 0.45)
    yield from dash_skull(s, 10.5, 5.5, 1, 3.4, 1)    # K1
    yield from dash_skull(s, 14.5, 6.5, 1, 3.4, 1)    # K2
    yield from dash_skull(s, 18.5, 5.5, 1, 3.4, 1)    # K3 -> recarga dash!
    yield from T.dash(s, 1, 1, 1)
    yield from steer(s, 21.2, lambda q: gnd(q) and feet(q) > 5.5)    # '=' descanso 1 (y=6)
    yield from T.wait(s, 0.04)
    # Wall-Bounce en W (col 19) sorteando E1 -> mirador '=' (y=12)
    yield from wait_conduit_off(s, 0, 0.70)
    yield from T.jump(s, -1, 0.45)
    yield from T.until(s, lambda q: touching(q) and q.y >= 8.0, -1, 0, 1.5)
    yield from wall_bounce(s, -1, 0.06, 0.55)
    yield from steer(s, 22.0, lambda q: gnd(q) and feet(q) > 11.5)   # mirador '=' (y=12)
    yield from T.wait(s, 0.06)
    # Tramo 2: CAÍDA INFINITA PORTAL (P1 suelo 25.5,3 <-> P2 techo 25.5,25) -> reubicar naranja a cañón P3 (19.95, 17.5)!
    yield from T.fire(s, "blue", 25.5, 2.95)
    yield from T.fire(s, "orange", 25.5, 25.05)
    yield from T.until(s, lambda q: all(not q.conduits[1].is_active(q.t + dt) for dt in (1.7, 2.0, 2.3, 2.6)), 0, 0, 6.0)
    # Saltar al pozo P1 -> Teleport 1 emerge en techo P2 (25.5, 25) cayendo 22 tiles!
    yield from run_to(s, 24.4, 1)
    yield from steer(s, 25.5, lambda q: q.teleports >= 1, 3.0)
    # En plena caída (y=17), reubica naranja al cañón P3 (19.95, 17.5)!
    yield from T.until(s, lambda q: q.y <= 18.0, 0, 0, 2.0)
    yield from T.fire(s, "orange", 19.95, 17.5)
    yield from steer(s, 25.5, lambda q: q.teleports >= 2, 3.0)
    # Teleport 2 dispara al este desde (20, 17.5) a +24 u/s a través del túnel con E2 -> isla Checkpoint (y=13)
    yield from T.until(s, lambda q: q.x >= 28.5, 1, 0, 2.0)
    yield from T.dash(s, 1, 0, 1)
    yield from steer(s, 35.0, lambda q: gnd(q) and feet(q) > 12.5)   # isla Checkpoint (y=13)
    yield from T.wait(s, 0.06)
    # Tramo 3: D1 -> Portal 3 sobre portón real -> K4..K6 -> Alfombra real R:25!
    yield from jump_at(s, 37.2, 1, 0.35)
    yield from steer(s, 40.2, lambda q: gnd(q) and feet(q) > 12.5)   # D1 (y=13)
    yield from T.fire(s, "orange", 47.0, 25.05)
    yield from T.jump(s, 1, 0.25)
    yield from T.until(s, lambda q: q.x >= 42.3, 1, 0, 2.0)
    yield from T.fire(s, "blue", 42.2, 2.95)
    yield from steer(s, 42.2, lambda q: q.teleports >= 3, 3.0)
    # Cae desde bóveda real P5 (47, 25) -> K4 -> K5 -> K6 -> alfombra real R:25!
    yield from T.until(s, lambda q: q.y <= 15.0, 0, 0, 2.5)
    yield from dash_skull(s, 46.5, 12.5, 0, 3.4, 1)   # K4
    yield from dash_skull(s, 47.5, 8.5, 0, 3.4, 1)    # K5
    yield from dash_skull(s, 48.5, 5.5, 0, 3.4, 1)    # K6 -> recarga dash!
    yield from T.dash(s, 1, 0, 1)
    yield from land(s, 1)
    yield from run_to(s, 55.0, 1)


r.solution = sol18


# =============================================================================
# SALA 19: Salón del Trono · Duelo Final (40x22, L:19 -> R:19) · BOSS FIGHT 3 FASES
# Arena épica 40x22: 5 superficies P + plataformas D y '=' + fosos de lava + 2 Orbes O + 2 Conductos E + 2 Cráneos K de combo en Fases 2 y 3 + Hechicera cautiva H arriba!
# =============================================================================
r = room("19", "Salón del Trono (Jefe)", "D", "Boss Fight · 3 Fases (Portales + K + E/O)", 40, 22)
r.frame(top=2)
# Suelo de la arena con fosos de lava laterales (cols 3..5 y 34..36)
r.rect(0, 19, 2, 21, "#")            # umbral entrada L:19 (y=3)
r.rect(3, 20, 5, 21, "~")            # foso de lava oeste
r.rect(6, 19, 33, 21, "#")           # gran piso de obsidiana del Salón del Trono (y=3)
r.rect(34, 20, 36, 21, "~")          # foso de lava este
r.rect(37, 19, 39, 21, "#")          # umbral salida R:19 (se desbloquea al derrotar al Villano!)
# Muros laterales altos (dejan entrada L:19 y salida R:19 abiertas en filas 15..18)
r.rect(0, 2, 1, 14, "#")
r.rect(38, 2, 39, 14, "#")
# 5 Superficies PortalSurface (P) en PISO, MUROS y BÓVEDA TECHO
r.rect(9, 19, 12, 19, "P")           # P1 piso oeste (x=9..13, y=3)
r.rect(27, 19, 30, 19, "P")          # P2 piso este (x=27..31, y=3)
r.rect(1, 7, 1, 10, "P")             # P3 muro oeste mirando +X (x=2.0, y=11..15)
r.rect(38, 7, 38, 10, "P")           # P4 muro este mirando -X (x=38.0, y=11..15)
r.rect(18, 2, 21, 2, "P")            # P5 bóveda techo central mirando -Y (x=18..22, y=19)
# Plataformas tácticas OneWay (=) y que se desmoronan (D) en dos alturas (líneas de vista 100% limpias a las 5 P!)
r.rect(9, 14, 14, 14, "=")           # nivel medio oeste (y=8)
r.rect(17, 15, 22, 15, "=")          # estrado central OneWay (y=7, no bloquea tiros de portal!)
r.rect(25, 14, 30, 14, "=")          # nivel medio este (y=8)
r.rect(10, 7, 13, 7, "D")            # galería alta oeste quebradiza D (y=15, despejada sobre Fase 3!)
r.rect(26, 7, 29, 7, "D")            # galería alta este quebradiza D (y=15)
# Hechicera cautiva (H) suspendida en lo alto del fondo animando al gato (col 25, fila 4)
r.put(25, 4, "H")
# Villano (V) en Fase 1: flanco aéreo este (col 31, fila 10 -> 31.5, 11.5)
r.put(31, 10, "V")
# 3 Fases de vulnerabilidad del Jefe (verificadas físicamente):
#   Fase 1: (31, 10) -> (31.5, 11.5) flanco aéreo este (portal piso oeste -> muro este + dash ←)
#   Fase 2: (19, 6)  -> (19.5, 15.5) bóveda central alta (portal techo + dash ↓ sobre V + combo dash a K1!)
#   Fase 3: (11, 9)  -> (11.5, 12.5) flanco aéreo oeste (portal muro oeste + dash → por K2 -> dash → golpe final a V!)
r.boss_phases = [(31, 10), (19, 6), (11, 9)]
# Cráneos Flotantes de combo (K1 en Fase 2 para escapar tras golpear arriba; K2 en Fase 3 para encadenar dash antes del golpe final!)
r.put(19, 10, "K")                   # K1 (19.5, 11.5) debajo de Fase 2 — recarga extra para huir sobre O1!
r.put(7, 9, "K")                     # K2 (7.5, 12.5) escudo aéreo en Fase 3 — hay que atravesarlo con dash antes de golpear a V!
# Peligros del combate: 2 Conductos de Energía (E) en contrafase y 2 Orbes Oscuros (O)
r.add_conduit(18, 17, 20, 17, on_t=1.20, off_t=1.60, phase=0.0)   # E1 bajo central
r.add_conduit(24, 17, 26, 17, on_t=1.20, off_t=1.60, phase=1.4)   # E2 bajo este
r.add_orb(14, 12, 24, 12, speed=4.0, phase=0.0)                   # O1 barre el centro medio
r.add_orb(12, 17, 16, 17, speed=3.4, phase=0.6)                   # O2 barre la zona baja oeste
r.put(6, 18, "C")
r.entry = ("L", 19)
r.exit = ("R", 19)
r.portal_required = True
r.skill = "Jefe Final (3 fases · 40×22): 5 superficies PortalSurface + dash aéreo + combo con Cráneos K1/K2 esquivando 2 Orbes O, 2 Conductos E y losa D"
r.notes = [
    "Arena monumental de `40×22` tiles con la **Hechicera cautiva (`H`)** arriba del trono, fosos de lava en los bordes, estrado quebradizo `D` y 5 superficies `P`.",
    "**Fase 1 (HP 3→2):** Villano en `(31, 10)`. Abre Azul en `P1` (piso oeste) y Naranja en `P4` (muro este), sal disparado a la izquierda y ejecuta **Dash `←`** (**Golpe 1**).",
    "**Fase 2 (HP 2→1):** Villano se teletransporta a `(19, 6)` (bóveda central). Abre Azul en `P2` (piso este) y Naranja en `P5` (techo), cae en picada con **Dash `↓`** (**Golpe 2**), encadena el **Cráneo `K1`** debajo para recargar y escapa sobre `O1`.",
    "**Fase 3 (HP 1→0):** Villano huye a `(11, 10)` tras el Cráneo escudo `K2`. Abre Azul en `P2` y Naranja en `P3` (muro oeste), sal catapultado a la derecha, atraviesa **`K2` con Dash `→`** y encadena inmediatamente **Dash `→`** contra el Villano (**Golpe 3 = Derrota**)!",
    "Al derrotar al Villano se desbloquea el portón oriental (`R:19`) rumbo a la **Sala 20 (Cámara del Rescate)**."
]
r.time_est = 105


def sol19(s):
    # Entrar saltando el foso de lava oeste hacia el piso de la arena
    yield from jump_at(s, 2.2, 1, 0.35)
    yield from steer(s, 7.2, gnd)
    yield from T.wait(s, 0.06)

    # ---- FASE 1: Golpe 1 al Villano (31.5, 11.5) vía Portal P1 Piso Oeste -> P4 Muro Este + Dash ← ----
    yield from T.fire(s, "blue", 10.5, 2.95)          # P1 piso oeste (y=3)
    yield from T.fire(s, "orange", 38.05, 13.0)       # P4 muro este mirando -X (x=38, y=13)
    yield from jump_at(s, 8.8, 1, 0.45)
    yield from steer(s, 10.5, lambda q: q.teleports >= 1, 3.0)
    yield from T.until(s, lambda q: q.x <= 34.2, -1, 0, 2.0)
    yield from T.dash(s, -1, 0, -1)                   # GOLPE 1 a Villano (31.5, 11.5)!
    yield from steer(s, 31.5, gnd)                    # aterriza seguro en lado este
    yield from T.wait(s, 0.08)
    if feet(s) > 5.0:
        yield from run_to(s, 31.5, 1)
        yield from land(s, 0)
    yield from T.wait(s, 0.06)

    # ---- FASE 2: Golpe 2 al Villano (19.5, 15.5) vía Portal P2 Piso Este -> P5 Techo Central + Dash ↓ + combo K1! ----
    yield from T.fire(s, "blue", 28.5, 2.95)          # P2 piso este (y=3)
    yield from T.fire(s, "orange", 19.5, 19.05)       # P5 techo central mirando -Y (x=19.5, y=19)
    yield from T.until(s, lambda q: q.orbs[0].x < 16.0, 0, 0, 5.0)
    yield from jump_at(s, 30.8, -1, 0.45)
    yield from steer(s, 28.5, lambda q: q.teleports >= 2, 3.0)
    yield from T.until(s, lambda q: q.y <= 17.5, 0, 0, 2.0)
    yield from T.dash(s, 0, -1, 0)                    # GOLPE 2 a Villano (19.5, 15.5)! -> recarga dash!
    yield from T.until(s, lambda q: not q.dashing, 0, 0, 1.0)
    yield from T.dash(s, 0, -1, 1)                    # COMBO Cráneo K1 (19.5, 11.5)! -> recarga dash!
    yield from T.until(s, lambda q: not q.dashing, 1, 0, 1.0)
    yield from T.dash(s, 1, 0, 1)                     # escapa a la derecha hacia '=' este (y=8)!
    yield from steer(s, 28.5, lambda q: gnd(q) and feet(q) > 7.5)
    yield from run_to(s, 31.5, 1)
    yield from land(s, 0)
    yield from T.wait(s, 0.06)

    # ---- FASE 3: Golpe 3 al Villano (11.5, 12.5) vía Portal P2 -> P3 Muro Oeste + combo K2 (7.5, 12.5) + Dash →! ----
    yield from T.fire(s, "blue", 28.5, 2.95)          # P2 piso este
    yield from T.fire(s, "orange", 1.95, 13.0)        # P3 muro oeste mirando +X (x=2, y=13)
    yield from jump_at(s, 30.8, -1, 0.45)
    yield from steer(s, 28.5, lambda q: q.teleports >= 3, 3.0)
    yield from dash_skull(s, 7.5, 12.5, 1, 3.3, 1)    # atraviesa Cráneo escudo K2 -> recarga dash!
    yield from T.dash(s, 1, 0, 1)                     # GOLPE 3 FINAL a Villano (11.5, 12.5) -> DERROTA!!
    yield from steer(s, 11.5, lambda q: gnd(q) and feet(q) > 7.5)    # aterriza triunfante en '=' oeste (y=8)!
    yield from T.wait(s, 0.08)

    # Cruzar la arena por plataformas '=' -> estrado central -> '=' este -> salto + dash sobre lava derecha a R:19!
    yield from T.until(s, lambda q: all(q.orbs[0].pos_at(q.t + dt)[0] > 21.8 for dt in (0.15, 0.45, 0.75)), 0, 0, 6.0)
    yield from jump_at(s, 14.0, 1, 0.35)
    yield from steer(s, 19.5, lambda q: gnd(q) and feet(q) > 6.5)    # estrado central (y=7)
    yield from T.until(s, lambda q: q.orbs[0].x < 17.5, 0, 0, 5.0)
    yield from T.jump(s, 1, 0.45)
    yield from steer(s, 28.0, lambda q: gnd(q) and feet(q) > 7.5)    # '=' este (y=8)
    yield from T.wait(s, 0.06)
    yield from jump_at(s, 30.2, 1, 0.45)
    yield from T.until(s, lambda q: q.x >= 34.0, 1, 0, 2.0)
    yield from T.dash(s, 1, 0, 1)                     # cruza foso de lava derecho hacia R:19!
    yield from land(s, 1)
    yield from run_to(s, 41.0, 1)


r.solution = sol19


# =============================================================================
# SALA 20: Cámara del Rescate (26x18, L:15 -> M)
# Cierre dramático final: escalinata ceremonial hacia la Hechicera liberada (H) y la Meta Final (M)
# =============================================================================
r = room("20", "Cámara del Rescate", "D", "Rescate + Meta Final (M)", 26, 18)
r.frame(top=2, right=2)
r.rect(0, 15, 25, 17, "#")           # piso solemne de la cámara (y=3)
r.rect(9, 14, 23, 14, "#")           # 1.er escalón del altar
r.rect(13, 13, 23, 13, "#")          # 2.º escalón del altar
r.rect(15, 8, 21, 8, "=")            # dosel ceremonial
r.put(16, 12, "H")                   # Hechicera liberada agradeciendo al gato!
r.put(20, 12, "M")                   # Meta final del Nivel 3 y de Purr-tales!
r.entry = ("L", 15)
r.exit = ("M", 0)
r.skill = "Cierre triunfal: liberar a la Hechicera (H) y tocar el Corazón/Altar final (M)"
r.notes = [
    "Sala de cierre dramático sin peligros letales tras derrotar al Villano en el Salón del Trono.",
    "La Hechicera (`H`) se muestra libre sobre el altar ceremonial junto a la meta final (`M`), completando *Purr-tales*."
]
r.time_est = 12


def sol20(s):
    yield from jump_at(s, 7.8, 1, 0.30)
    yield from land(s, 1)
    yield from jump_at(s, 11.8, 1, 0.30)
    yield from land(s, 1)
    yield from run_to(s, 20.5, 1)


r.solution = sol20
