# -*- coding: utf-8 -*-
"""ZONA B · Torreón de Conductos (Salas 06–10): Ascensos verticales y mixtos en L/S, Wall-Bounce, cadenas verticales de Cráneos K, E/O y Vista Táctica."""
from plano import room, feet
from helpers import (
    gnd, air, touching, rising_done, run_to, jump_at, land, steer,
    climb, kick_up_single, wall_bounce, wavedash, hyperdash, wait_conduit_off, dash_skull,
)
import tas as T


# =============================================================================
# SALA 06: Chimenea de Energía (30x34, B:8 -> T:22)
# Ascenso puro en S de 34 tiles: Wall-Bounce entre Conductos E -> escalera vertical de 4 Cráneos K entre Orbes O -> D + Wall-Bounce -> T:22
# =============================================================================
r = room("06", "Chimenea de Energía", "B", "Ascenso Vertical · Wall-Bounce + 4 Cráneos K + 3 Conductos", 30, 34)
r.frame(top=2, bottom=2, left=2, right=2)
r.open_bottom_safe(8)                # entrada B:8 con sello '=' anti-bucle (cols 7..10, fila 33)
r.open_top(22)                       # salida T:22 (cols 21..24)
r.rect(12, 32, 27, 33, "~")          # lava arcana en la base derecha
# Nivel 1 (filas 23..32): Wall-Bounce en chimenea izquierda (5 tiles de ancho: cols 6..10) sorteando Conducto E1
r.rect(2, 23, 5, 31, "#")            # pilar izquierdo estrechando la chimenea a 5 tiles
r.rect(5, 23, 5, 31, "W")            # cara derecha escalable (col 5)
r.rect(11, 24, 12, 31, "#")          # pilar interior
r.rect(11, 24, 11, 31, "W")          # cara izquierda escalable (col 11)
r.add_conduit(7, 27, 9, 27, on_t=1.00, off_t=1.40, phase=0.0)
r.rect(11, 23, 15, 23, "=")          # balcón nivel 1 (y=11)
r.rect(17, 22, 19, 22, "D")          # puente D hacia la chimenea vertical derecha (y=12)
# Nivel 2 (filas 10..22): chimenea vertical de 4 Cráneos K + Conducto E2 + Orbe O1
r.rect(14, 12, 15, 19, "#")          # pared divisoria central (deja arco limpio hacia D1)
r.rect(21, 21, 27, 21, "#")          # piso bajo la chimenea de cráneos (deja cols 16..20 libres para D1)
r.rect(21, 20, 27, 20, "^")          # pinchos bajo la chimenea de cráneos
r.put(22, 18, "K")                   # K1 (22.5, 15.5)
r.put(24, 16, "K")                   # K2 (24.5, 17.5)
r.put(22, 13, "K")                   # K3 (22.5, 20.5)
r.put(24, 10, "K")                   # K4 (24.5, 23.5)
r.add_conduit(19, 14, 21, 14, on_t=1.00, off_t=1.50, phase=0.8)
r.add_orb(18, 17, 26, 17, speed=3.6, phase=0.2)
# Nivel 3 (filas 2..10): plataforma D alta + Wall-Bounce + Conducto E3 + Orbe O2 -> T:22
r.rect(16, 10, 19, 10, "=")          # descanso nivel 2 (y=24)
r.rect(10, 9, 13, 9, "D")            # losa D hacia pared W izquierda alta (y=25)
r.rect(8, 2, 8, 11, "W")             # muro W alto para Wall-Bounce final
r.rect(12, 5, 17, 5, "=")            # galería alta (y=29)
r.add_conduit(19, 4, 19, 6, on_t=1.00, off_t=1.40, phase=0.3)
r.add_orb(21, 7, 26, 7, speed=3.8, phase=0.0)
r.rect(27, 2, 27, 8, "W")            # muro W junto a salida T:22
r.put(8, 32, "C")
r.entry = ("B", 8)
r.exit = ("T", 22)
r.skill = "Ascenso en S de 34 tiles: Wall-Bounce entre Conductos E1–E3 + escalera vertical de 4 Cráneos K + Orbes O1–O2"
r.notes = [
    "Inicia Zona B (Torreón de Conductos): usa la Vista Táctica (`Tab`) para leer los 3 pisos antes de escalar.",
    "Piso 1: Wall-Bounce entre `W` sorteando `E1`. Piso 2: encadena 4 Cráneos verticales (`K1`–`K4`) sobre pinchos esquivando `O1` y `E2`. Piso 3: losa `D` + Wall-Bounce hacia `T:22`."
]
r.time_est = 55


def sol06(s):
    # Nivel 1: escalar chimenea izquierda entre W (col 2 y col 11) sorteando E1 (y=6..7)
    yield from run_to(s, 9.8, 1)
    yield from wait_conduit_off(s, 0, 0.55)
    yield from T.jump(s, 1, 0.40)
    yield from T.until(s, lambda q: q.x >= 10.4 and q.vy <= 6.0, 1, 0, 1.5)
    yield from wall_bounce(s, 1, 0.06, 0.55)       # rebota hacia col 2 (y ~ 10)
    yield from climb(s, -1, lambda q: feet(q) > 10.6)
    yield from steer(s, 13.0, lambda q: gnd(q) and feet(q) > 10.5)   # '=' balcón (y=11)
    yield from T.wait(s, 0.06)
    # Esperar ventana limpia para subir la escalera vertical de 4 Cráneos K1..K4
    yield from T.until(s, lambda q: q.orbs[0].x < 21.0 and not q.conduits[1].is_active(q.t + 0.65) and not q.conduits[1].is_active(q.t + 0.95), 0, 0, 5.0)
    yield from jump_at(s, 15.2, 1, 0.35)
    yield from steer(s, 18.2, lambda q: gnd(q) and feet(q) > 11.5)   # D1 (y=12)
    yield from T.jump(s, 1, 0.45)
    yield from dash_skull(s, 22.5, 15.5, 1, 3.2, 1)   # K1
    yield from dash_skull(s, 24.5, 17.5, 0, 3.4, -1)  # K2
    yield from dash_skull(s, 22.5, 20.5, 0, 3.4, 1)   # K3
    yield from dash_skull(s, 24.5, 23.5, 0, 3.4, -1)  # K4 -> recarga dash!
    yield from T.dash(s, -1, 0, -1)                   # horizontal hacia '=' nivel 2 (16..19, y=24, debajo de E3!)
    yield from steer(s, 17.5, lambda q: gnd(q) and feet(q) > 23.5)
    yield from T.wait(s, 0.06)
    # Nivel 3: salto a D2 (10..13, y=25) -> Wall-Bounce en W (col 8) -> galería '=' (y=29)
    yield from jump_at(s, 16.2, -1, 0.40)
    yield from steer(s, 11.5, lambda q: gnd(q) and feet(q) > 24.5)   # D2 (y=25)
    yield from T.jump(s, -1, 0.35)
    yield from T.until(s, lambda q: q.x <= 9.6, -1, 0, 1.5)
    yield from wall_bounce(s, -1, 0.06, 0.55)
    yield from steer(s, 15.0, lambda q: gnd(q) and feet(q) > 28.5)   # galería '=' (y=29)
    yield from T.wait(s, 0.06)
    # Cruzar Conducto E3 y Orbe O2 hacia T:22
    yield from T.until(s, lambda q: all(not q.conduits[2].is_active(q.t + dt) for dt in (0.15, 0.35, 0.55, 0.75, 0.95)) and q.orbs[1].x > 23.0, 0, 0, 6.0)
    yield from jump_at(s, 17.0, 1, 0.55)
    yield from T.until(s, lambda q: q.x >= 21.5, 1, 0, 2.0)
    yield from T.dash(s, 0, 1, 0)                     # remate directo por T:22!
    yield from T.until(s, lambda q: q.y > 34.2, 0, 0, 2.5)


r.solution = sol06


# =============================================================================
# SALA 07: Espiral de los Cráneos (34x36, B:10 -> T:10) · GEMA #4
# Espiral de 36 tiles: Wall-Bounce + 3 Cráneos K -> Fling vertical de 17 tiles (P1->P2) -> 3 Cráneos K verticales + E2 + O1 -> T:10
# =============================================================================
r = room("07", "Espiral de los Cráneos", "B", "Espiral 36t · 6 Cráneos + Fling Vertical + E/O", 34, 36)
r.frame(top=2, bottom=2, left=2, right=2)
r.open_bottom_safe(10)               # B:10 sello '=' (cols 9..12, fila 35)
r.open_top(10)                       # T:10 (cols 9..12)
r.rect(14, 34, 22, 35, "~")          # lava arcana central-inferior
r.rect(23, 34, 27, 35, "#")          # pozo derecho portal P1
r.rect(23, 34, 27, 34, "P")          # P1 pozo profundo (x=23..28, y=2)
# Tramo 1 (filas 16..34): subir de izquierda a derecha con 3 Cráneos K diagonales + Wall-Bounce
r.put(15, 31, "K")                   # K1 (15.5, 4.5)
r.put(19, 28, "K")                   # K2 (19.5, 7.5)
r.put(23, 25, "K")                   # K3 (23.5, 10.5)
r.rect(28, 25, 31, 25, "=")          # descanso este (y=11)
r.rect(31, 15, 31, 26, "W")          # muro W derecho para subir al mirador
r.add_conduit(26, 20, 29, 20, on_t=1.00, off_t=1.50, phase=0.0)
r.rect(25, 16, 29, 16, "=")          # mirador de tiro alto (y=20) — vista limpia a P1 (y=2) y cara superior de P2 (y=17)!
# Plataforma portal lanzadera izquierda P2 (cols 5..8, fila 19 -> y=17, cara +Y!)
r.rect(5, 19, 8, 20, "#")
r.rect(5, 19, 8, 19, "P")            # P2 lanzadera vertical (x=5..9, y=17)
# Tramo 2 (filas 2..18): tras emerger de P2 a ~24 u/s -> cadena de 3 Cráneos verticales + E2 + O1 -> T:10
r.put(8, 12, "K")                    # K4 (8.5, 23.5)
r.put(11, 9, "K")                    # K5 (11.5, 26.5)
r.put(10, 5, "K")                    # K6 (10.5, 30.5) centrado bajo T:10 (cols 9..12)!
r.rect(13, 2, 13, 5, "W")            # muro W de apoyo junto a T:10 para salida tras Gema #4!
r.add_conduit(10, 14, 12, 14, on_t=1.00, off_t=1.50, phase=0.5)
r.add_orb(4, 7, 15, 7, speed=3.6, phase=0.0)
r.rect(14, 10, 17, 10, "=")          # puente hacia desvío GEMA #4 (y=26)
# Desvío experto GEMA #4 (cámara superior derecha sobre pinchos + losa D)
r.rect(19, 9, 21, 9, "D")            # D puente (y=27)
r.rect(23, 10, 27, 10, "#")
r.rect(23, 9, 27, 9, "^")
r.put(25, 6, "G")                    # GEMA #4 (25.5, 29.5) sobre los pinchos derechos!
r.rect(28, 7, 29, 10, "#")
r.rect(28, 4, 28, 6, "W")
r.put(10, 34, "C")
r.entry = ("B", 10)
r.exit = ("T", 10)
r.portal_required = True
r.skill = "Espiral de 36 tiles (Tab): cadena diagonal K1–K3 → Wall-Bounce bajo E1 → fling vertical de 18 tiles (P1→P2) → K4–K6 entre E2 y O1"
r.notes = [
    "Una de las chimeneas más verticales de la Fortaleza (36 tiles): usa Vista Táctica (`Tab`) para ver `P1` y `P2` a la vez.",
    "Encadena `K1`–`K3` hacia el muro `W` derecho, sube al mirador `=` (`fila 16`) y abre azul en `P1` (`x=25.5, y=2`) y naranja en `P2` (`x=7, y=17`).",
    "Lánzate 18 tiles al pozo azul para volar por `P2` y encadenar `K4`–`K6` hasta `T:10`.",
    "**GEMA #4 (desvío experto):** tras destruir `K4`/`K5`, desvía al puente `=` central, salta sobre `D` y haz dash `↗` por la gema sobre los pinchos derechos antes de volver a `T:10`."
]
r.time_est = 62


def sol07(s):
    # Tramo 1: K1 -> K2 -> K3 -> descanso este '=' (y=11)
    yield from run_to(s, 12.2, 1)
    yield from T.jump(s, 1, 0.45)
    yield from dash_skull(s, 15.5, 4.5, 1, 3.2, 1)    # K1
    yield from dash_skull(s, 19.5, 7.5, 1, 3.4, 1)    # K2
    yield from dash_skull(s, 23.5, 10.5, 1, 3.4, 1)   # K3 -> recarga dash!
    yield from T.dash(s, 1, 1, 1)
    yield from steer(s, 29.2, lambda q: gnd(q) and feet(q) > 10.5)   # '=' este (y=11)
    yield from T.wait(s, 0.04)
    # Wall-Bounce en W derecho (col 31) sorteando E1 (y=15..16) hacia mirador '=' (y=20)
    yield from wait_conduit_off(s, 0, 0.70)
    yield from run_to(s, 30.1, 1)
    yield from T.jump(s, 1, 0.45)
    yield from T.until(s, lambda q: q.x >= 30.4 and q.vy <= 5.0, 1, 0, 1.5)
    yield from wall_bounce(s, 1, 0.06, 0.60)
    yield from T.until(s, lambda q: q.y >= 17.5, 1, 0, 1.5)
    yield from T.dash(s, 0, 1, -1)
    yield from steer(s, 27.0, lambda q: gnd(q) and feet(q) > 19.5)   # mirador '=' (y=20)
    yield from T.wait(s, 0.06)
    # Abre portales desde arriba (y=20.4): azul P1 (25.5, 2) y naranja P2 (7.0, 17)
    yield from T.fire(s, "blue", 25.5, 1.95)
    yield from T.fire(s, "orange", 7.0, 16.95)
    yield from T.until(s, lambda q: (not q.conduits[0].is_active(q.t + 0.35)) and q.orbs[0].x > 13.8, 0, 0, 6.0)
    # Caer desde borde izquierdo del mirador (x=24.4) directo al pozo P1 (x=25.5, y=2) — caída de 18 tiles!
    yield from run_to(s, 24.4, -1)
    yield from steer(s, 25.5, lambda q: q.teleports >= 1, 3.0)
    # Emerge por P2 (7.0, 17) a ~24 u/s -> K4 -> K5 -> K6 -> T:10!
    yield from dash_skull(s, 8.5, 23.5, 0, 3.4, 1)    # K4
    yield from dash_skull(s, 11.5, 26.5, 0, 3.4, -1)  # K5
    yield from dash_skull(s, 10.5, 30.5, 0, 3.4, 0)   # K6 -> recarga dash!
    yield from T.dash(s, 0, 1, 0)                     # remate por T:10!
    yield from T.until(s, lambda q: q.y > 36.2, 0, 0, 2.5)


r.solution = sol07


# =============================================================================
# SALA 08: Balcón de los Conductos (44x28, B:36 -> L:6)
# L-invertida hacia el oeste: ascenso por torre derecha (Wall-Bounce + E1/E2) -> cañón horizontal portal (-24 u/s) -> cadena de 4 Cráneos K + D entre 2 Orbes O -> L:6
# =============================================================================
r = room("08", "Balcón de los Conductos", "B", "Mixto en L · Cañón Portal + 4 Cráneos + 2 Orbes", 44, 28)
r.frame(top=2, bottom=2, right=2)
r.open_bottom_safe(36)               # B:36 sello '=' (cols 35..38, fila 27)
r.rect(0, 6, 4, 27, "#")             # salida izquierda alta L:6 (piso en fila 6 -> y=22)
r.rect(5, 11, 28, 27, "#")           # base inferior sólida bajo el foso oeste
r.rect(5, 10, 28, 10, "~")           # canal de lava arcana elevado bajo la pasarela oeste!
# Torre derecha (cols 29..41, filas 2..26): ascenso Wall-Bounce + 2 Conductos E
r.rect(29, 10, 30, 26, "#")          # muro oeste de la torre derecha
r.rect(30, 11, 30, 25, "W")          # cara este escalable
r.rect(41, 11, 41, 25, "W")          # muro este escalable
r.rect(31, 26, 34, 27, "#")
r.rect(31, 26, 34, 26, "P")          # P1 pozo profundo de la torre (x=31..35, y=2)
r.add_conduit(34, 21, 36, 21, on_t=1.00, off_t=1.50, phase=0.0)
r.rect(35, 18, 39, 18, "=")          # descanso medio (y=10)
r.add_conduit(31, 14, 33, 14, on_t=1.00, off_t=1.50, phase=0.8)
r.rect(31, 11, 33, 11, "=")          # descanso alto (y=17, deja cols 34..35 libres para caer directo al pozo!)
r.rect(36, 7, 39, 7, "=")            # mirador de tiro superior (y=21)
# Muro cañón este (col 41, filas 4..7, cara -X mirando al oeste!)
r.rect(41, 4, 41, 7, "P")            # P2 cañón horizontal (x=41.0, y=20..24) — dispara hacia el oeste a 24 u/s!
# Pasarela aérea oeste (x=5..28, y=18..25): 4 Cráneos K + D entre 2 Orbes Oscuros O1/O2 -> L:6!
r.put(26, 6, "K")                    # K1 (26.5, 21.5)
r.put(22, 6, "K")                    # K2 (22.5, 21.5)
r.put(18, 7, "K")                    # K3 (18.5, 20.5)
r.put(14, 6, "K")                    # K4 (14.5, 21.5)
r.rect(8, 7, 10, 7, "D")             # losa D final antes del umbral L:6 (y=21)
r.add_orb(20, 9, 20, 3, speed=3.8, phase=0.0)
r.add_orb(12, 3, 12, 9, speed=3.8, phase=0.6)
r.put(36, 26, "C")
r.entry = ("B", 36)
r.exit = ("L", 6)
r.portal_required = True
r.skill = "Giro en L al oeste: ascenso Wall-Bounce entre E1–E2 → caída de 19 tiles al cañón portal (-24 u/s) → 4 Cráneos K + D entre 2 Orbes O"
r.notes = [
    "Giro arquitectónico de la torre hacia el oeste: sube la chimenea derecha con Wall-Bounces esquivando `E1` y `E2` hasta el mirador (`fila 7`).",
    "Abre azul en el pozo de la base (`x=33, y=2`) y naranja en el muro cañón este (`x=41, y=22`): cae 19 tiles para salir disparado hacia el oeste a 24 u/s.",
    "Encadena `K1`–`K4` sobre el canal elevado de lava sorteando ambos Orbes y remata en `D` hacia la salida `L:6`."
]
r.time_est = 56


def sol08(s):
    # Subir del umbral B:36 (y=1) al piso derecho (y=2) y hacer Wall-Bounce 1 hacia '=' medio (y=10)
    yield from jump_at(s, 38.0, 1, 0.25)
    yield from steer(s, 39.8, lambda q: gnd(q) and feet(q) > 1.5)
    yield from wait_conduit_off(s, 0, 0.50)
    yield from run_to(s, 40.1, 1)
    yield from T.jump(s, 1, 0.45)
    yield from T.until(s, lambda q: q.x >= 40.4 and q.vy <= 5.0, 1, 0, 1.5)
    yield from wall_bounce(s, 1, 0.06, 0.55)
    yield from steer(s, 37.0, lambda q: gnd(q) and feet(q) > 9.5)    # '=' medio (y=10)
    yield from T.wait(s, 0.04)
    # Wall-Bounce 2 en W izquierdo (col 30) sorteando E2 -> '=' alto (y=17)
    yield from wait_conduit_off(s, 1, 0.55)
    yield from jump_at(s, 35.0, -1, 0.45)
    yield from T.until(s, lambda q: q.x <= 31.6, -1, 0, 1.5)
    yield from wall_bounce(s, -1, 0.06, 0.60)
    yield from steer(s, 33.0, lambda q: gnd(q) and feet(q) > 16.5)   # '=' alto (y=17)
    yield from T.wait(s, 0.04)
    # Subir a mirador '=' (y=21)
    yield from jump_at(s, 33.4, 1, 0.55)
    yield from T.until(s, lambda q: q.vy <= 1.0, 1, 0, 1.5)
    yield from T.dash(s, 1, 1, 1)
    yield from steer(s, 37.5, lambda q: gnd(q) and feet(q) > 20.5)   # mirador (y=21)
    yield from T.wait(s, 0.06)
    # Abrir portales: azul P1 (33.0, 2) y naranja muro cañón este P2 (41.05, 22.0)
    yield from T.fire(s, "blue", 33.0, 1.95)
    yield from T.fire(s, "orange", 41.05, 22.0)
    # Esperar ventana libre de E1 y Orbe 1 en el instante de cruzar col 20 (~1.9s después del salto)
    yield from T.until(s, lambda q: (not q.conduits[0].is_active(q.t + 0.70)) and q.orbs[0].pos_at(q.t + 1.95)[1] < 19.6, 0, 0, 6.0)
    # Caer desde mirador por el hueco cols 34..35 (pasando debajo de E2 en y=13) directo al pozo P1 (x=33, y=2)
    yield from run_to(s, 35.4, -1)
    yield from steer(s, 35.2, lambda q: q.y < 12.2, 2.5)
    yield from steer(s, 33.0, lambda q: q.teleports >= 1, 3.0)
    # Sale disparado hacia el oeste desde (41, 22) a ~24 u/s -> K1 -> K2 -> K3 -> K4 -> D -> L:6!
    yield from dash_skull(s, 26.5, 21.5, -1, 3.4, -1) # K1
    yield from dash_skull(s, 22.5, 21.5, -1, 3.4, -1) # K2
    yield from dash_skull(s, 18.5, 20.5, -1, 3.4, -1) # K3
    yield from dash_skull(s, 14.5, 21.5, -1, 3.4, -1) # K4 -> recarga dash!
    yield from T.dash(s, -1, 1, -1)
    yield from steer(s, 9.2, lambda q: gnd(q) and feet(q) > 20.5)    # D (y=21)
    yield from T.jump(s, -1, 0.40)
    yield from T.until(s, lambda q: q.x <= 6.8, -1, 0, 2.0)
    yield from T.dash(s, -1, 0, -1)
    yield from land(s, -1)
    yield from run_to(s, -1.0, -1)


r.solution = sol08


# =============================================================================
# SALA 09: Torreón de la Vista Táctica (34x36, R:33 -> T:16) · GEMA #5
# Doble fling vertical de 36 tiles reutilizando el mismo pozo azul P1 + 3 Cráneos K + 2 Conductos E + 2 Orbes O + Checkpoint intermedio C
# =============================================================================
r = room("09", "Torreón de la Vista Táctica", "B", "Doble Fling Vertical 36t + 3 Cráneos + E/O", 34, 36)
r.frame(top=2, bottom=2, left=2)
r.rect(32, 0, 33, 29, "#")           # pared derecha (deja entrada R:33 abierta en filas 30..32)
r.rect(28, 33, 33, 35, "#")          # piso entrada R:33 (y=3)
r.open_top(16)                       # salida T:16 (cols 15..18)
r.rect(2, 34, 15, 35, "~")           # lava izquierda
r.rect(23, 34, 27, 35, "~")          # lava derecha
r.rect(16, 34, 22, 35, "#")
r.rect(16, 34, 22, 34, "P")          # P1 pozo maestro central (x=16..23, y=2) — se usa 2 VECES!
# Nivel 1 (filas 21..33): escalar por lado derecho (D + Wall-Bounce bajo E1) hasta mirador 1 (y=15)
r.rect(23, 30, 25, 30, "D")          # D1 (y=6)
r.rect(28, 28, 31, 28, "=")          # apoyo derecho (y=8)
r.rect(31, 18, 31, 28, "W")          # muro W derecho
r.add_conduit(26, 24, 29, 24, on_t=1.00, off_t=1.50, phase=0.0)
r.rect(24, 21, 29, 21, "=")          # mirador 1 (y=15) — POR ENCIMA de P2 (y=13)!
# Plataforma portal lanzadera 1 (P2 izquierda, cols 5..8, fila 23 -> y=13, cara +Y!)
r.rect(5, 23, 8, 24, "#")
r.rect(5, 23, 8, 23, "P")            # P2 lanzadera 1 (x=5..9, y=13)
# Nivel 2 (filas 11..20): K1 tras Fling 1 -> puente central con Checkpoint intermedio C + Orbe O1 -> mirador 2 (y=24)
r.put(9, 15, "K")                    # K1 (9.5, 20.5)
r.rect(12, 16, 20, 16, "#")          # gran plataforma central intermedia (y=20) — descanso + checkpoint!
r.put(15, 15, "C")                   # Checkpoint intermedio (sala >10s!)
r.add_orb(13, 13, 19, 13, speed=3.6, phase=0.0)
r.rect(20, 13, 23, 13, "=")          # mirador 2 (y=23) — POR ENCIMA de P3 (y=22)!
# Plataforma portal lanzadera 2 (P3 derecha, cols 26..29, fila 14 -> y=22, cara +Y!)
r.rect(26, 14, 29, 15, "#")
r.rect(26, 14, 29, 14, "P")          # P3 lanzadera 2 (x=26..30, y=22)
# Nivel 3 (filas 2..11): tras Fling 2 (caída de 22 tiles al pozo P1!) -> K2 -> K3 -> K4 esquivando E2 y O2 -> T:16!
r.add_conduit(23, 9, 25, 9, on_t=1.00, off_t=1.50, phase=0.6)
r.put(25, 7, "K")                    # K2 (25.5, 28.5)
r.put(21, 5, "K")                    # K3 (21.5, 30.5)
r.put(17, 4, "K")                    # K4 (17.5, 31.5) directo bajo T:16!
r.add_orb(12, 5, 16, 5, speed=3.6, phase=0.9)
# Desvío experto GEMA #5 (cámara oeste alta sobre pinchos, accesible desde plataforma central nivel 2)
r.rect(4, 11, 6, 11, "D")            # D gema (y=25)
r.rect(2, 6, 2, 12, "W")             # muro W oeste alto
r.put(4, 5, "G")                     # GEMA #5 (4.5, 30.5)
r.rect(7, 8, 9, 8, "#")
r.rect(7, 7, 9, 7, "^")
r.put(30, 32, "C")
r.entry = ("R", 33)
r.exit = ("T", 16)
r.portal_required = True
r.skill = "Torreón de 36 tiles (Tab): doble fling reutilizando el mismo pozo azul P1 + Wall-Bounce + 3 Cráneos K + E1/E2 + O1/O2"
r.notes = [
    "Torre de 36 tiles diseñada para la Vista Táctica (`Tab`): reutiliza el pozo central `P1` en dos lanzamientos progresivos.",
    "**Fling 1:** sube a mirador 1 (`fila 21`), abre azul en `P1` y naranja en `P2`, sal disparado y captura `K1` hasta el puente central (Checkpoint `C`).",
    "**Fling 2:** sube a mirador 2 (`fila 12`), reubica naranja en `P3` (`x=28, y=22`) y cae 22 tiles al mismo pozo `P1` para volar hasta `K2`–`K3` y `T:16`.",
    "**GEMA #5 (desvío experto):** desde el puente central, salta al oeste sobre `D`, haz Wall-Bounce en `W` por la gema sobre pinchos y regresa al puente."
]
r.time_est = 70


def sol09(s):
    # Nivel 1: D1 -> '=' apoyo -> Wall-Bounce en W derecho sorteando E1 -> mirador 1 (y=15)
    yield from jump_at(s, 28.2, -1, 0.45)
    yield from steer(s, 24.5, lambda q: gnd(q) and feet(q) > 5.5)    # D1 (y=6)
    yield from T.jump(s, 1, 0.45)
    yield from steer(s, 29.5, lambda q: gnd(q) and feet(q) > 7.5)    # '=' apoyo (y=8)
    yield from T.wait(s, 0.04)
    yield from wait_conduit_off(s, 0, 0.65)
    yield from run_to(s, 30.2, 1)
    yield from T.jump(s, 1, 0.40)
    yield from T.until(s, lambda q: q.x >= 30.4 and q.vy <= 5.0, 1, 0, 1.5)
    yield from wall_bounce(s, 1, 0.06, 0.60)
    yield from steer(s, 26.5, lambda q: gnd(q) and feet(q) > 14.5)   # mirador 1 (y=15)
    yield from T.wait(s, 0.06)
    # Fling 1: azul P1 (21.2, 2) y naranja P2 (7.0, 13)
    yield from T.fire(s, "blue", 21.2, 1.95)
    yield from T.fire(s, "orange", 7.0, 12.95)
    yield from run_to(s, 23.4, -1)
    yield from steer(s, 21.2, lambda q: q.teleports >= 1, 3.0)
    # Emerge de P2 (7, 13) hacia arriba -> K1 (9.5, 20.5) -> puente central (y=20)
    yield from dash_skull(s, 9.5, 20.5, 0, 3.4, 1)    # K1 -> recarga dash!
    yield from T.dash(s, 1, 0, 1)
    yield from steer(s, 15.5, lambda q: gnd(q) and feet(q) > 19.5)   # puente central (y=20, Checkpoint!)
    yield from T.wait(s, 0.06)
    # Sube a mirador 2 (20..23, y=23) esquivando Orbe O1
    yield from T.until(s, lambda q: q.orbs[0].x < 15.0, 0, 0, 4.0)
    yield from jump_at(s, 18.8, 1, 0.45)
    yield from steer(s, 21.5, lambda q: gnd(q) and feet(q) > 22.5)   # mirador 2 (y=23)
    yield from T.wait(s, 0.06)
    # Fling 2: reubica SOLO naranja a P3 (28.0, 22) — azul sigue en P1 (16, 2)!
    yield from T.fire(s, "orange", 28.0, 21.95)
    yield from T.until(s, lambda q: (not q.conduits[1].is_active(q.t + 1.15)) and (not q.conduits[1].is_active(q.t + 1.45)) and q.orbs[1].pos_at(q.t + 2.25)[0] < 13.5, 0, 0, 6.0)
    # Caer desde borde derecho de mirador 2 (x=24.4) con dash ← en caída hacia pozo P1 (x=21.2, y=2) — caída de 22 tiles!
    yield from run_to(s, 24.4, 1)
    yield from T.until(s, lambda q: q.y < 19.5, -1, 0, 2.0)
    yield from T.dash(s, -1, 0, -1)                   # acerca al eje del pozo P1 antes de caer a 24 u/s!
    yield from steer(s, 21.2, lambda q: q.teleports >= 2, 3.0)
    # Emerge de P3 (28, 22) a 24 u/s -> K2 (25.5, 28.5) -> K3 (21.5, 30.5) -> K4 (17.5, 31.5) -> T:16!
    yield from dash_skull(s, 25.5, 28.5, -1, 3.5, -1) # K2
    yield from dash_skull(s, 21.5, 30.5, -1, 3.5, -1) # K3
    yield from dash_skull(s, 17.5, 31.5, -1, 3.5, 0)  # K4 -> recarga dash!
    yield from T.dash(s, 0, 1, 0)                     # remate vertical directo por T:16!
    yield from steer(s, 17.0, lambda q: q.y > 36.2, 2.5)


r.solution = sol09


# =============================================================================
# SALA 10: Aguja de la Bóveda (38x32, B:19 -> L:10) · GEMA #6
# Clímax de Zona B: escalera vertical de 4 Cráneos K entre E1/E2 -> Wall-Bounce -> cañón portal oeste -> K5 + D entre O1/O2 y E3 -> L:10
# =============================================================================
r = room("10", "Aguja de la Bóveda", "B", "Clímax Torreón · 5 Cráneos + Cañón Portal + 3E/2O", 38, 32)
r.frame(top=2, bottom=2, right=2)
r.open_bottom_safe(19)               # B:19 sello '=' (cols 18..21, fila 31)
r.rect(0, 10, 4, 31, "#")            # umbral salida alta izquierda L:10 (y=22)
r.rect(5, 14, 16, 31, "#")           # base oeste bajo el foso de lava elevado
r.rect(5, 13, 16, 13, "~")           # lava elevada bajo el tramo final
r.rect(23, 30, 35, 31, "~")          # lava en el piso derecho
# Chimenea vertical derecha (cols 22..35, filas 10..30): 4 Cráneos K + 2 Conductos E1/E2
r.put(24, 27, "K")                   # K1 (24.5, 4.5)
r.put(27, 24, "K")                   # K2 (27.5, 7.5)
r.put(26, 21, "K")                   # K3 (26.5, 10.5)
r.put(28, 19, "K")                   # K4 (28.5, 12.5)
r.add_conduit(26, 22, 28, 22, on_t=1.00, off_t=1.50, phase=0.0)
r.add_conduit(27, 15, 29, 15, on_t=1.00, off_t=1.50, phase=0.8)
# Plataforma intermedia con pozo portal P1 (cols 20..24, fila 17 -> y=15) dejando cols 25..34 libres para K1..K4!
r.rect(20, 17, 24, 18, "#")
r.rect(20, 17, 23, 17, "P")          # P1 pozo elevado (x=20..24, y=15)
r.rect(35, 10, 35, 19, "W")          # muro W derecho para Wall-Bounce
r.rect(30, 17, 34, 17, "=")          # descanso derecho (y=15)
r.rect(24, 9, 28, 9, "=")            # mirador alto de tiro (y=23) — 8 tiles arriba de P1!
# Cañón portal este (col 35, filas 5..8, cara -X mirando al oeste!)
r.rect(35, 5, 35, 8, "P")            # P2 cañón horizontal (x=35.0, y=23..27)
# Desvío experto GEMA #6 (nicho alto derecho ENCIMA del haz del cañón, accesible desde mirador '='!)
r.rect(28, 5, 30, 5, "D")            # D gema alta (y=27, deja despejado el tiro del cañón en y=24..25!)
r.put(32, 3, "G")                    # GEMA #6 (32.5, 28.5)
# Tramo aéreo oeste tras el cañón: K5 -> K6 + D + Conducto E3 + 2 Orbes O1/O2 -> L:10!
r.put(26, 7, "K")                    # K5 (26.5, 24.5) captura inercia del cañón!
r.put(20, 9, "K")                    # K6 (20.5, 22.5)
r.add_conduit(17, 7, 17, 9, on_t=1.00, off_t=1.50, phase=0.3)
r.rect(12, 10, 14, 10, "D")          # losa D final (y=22)
r.add_orb(15, 12, 15, 5, speed=3.8, phase=0.0)
r.add_orb(8, 5, 8, 12, speed=3.8, phase=0.7)
r.put(19, 30, "C")
r.entry = ("B", 19)
r.exit = ("L", 10)
r.portal_required = True
r.skill = "Clímax de Zona B: escalera vertical de 4 Cráneos K entre E1/E2 → Wall-Bounce → cañón portal oeste → K5 + D entre E3 y 2 Orbes O"
r.notes = [
    "Prueba final del Torreón de Conductos: combina una escalera aérea de 4 Cráneos verticales entre haces pulsantes y un cañón portal horizontal hacia Zona C.",
    "Tras subir con `K1`–`K4` y Wall-Bounce al mirador alto (`fila 9`), abre azul en `P1` (`x=25, y=15`) y naranja en el muro cañón este (`x=35, y=25`).",
    "Lánzate al pozo para volar sobre la lava oeste atravesando `K5`, `E3` y los 2 Orbes hasta `L:10`.",
    "**GEMA #6 (desvío experto):** desde el mirador alto, salta a la losa `D` derecha, recoge la gema con dash `↗` en el techo y vuelve al mirador."
]
r.time_est = 62


def sol10(s):
    # Escalera vertical de 4 Cráneos K1..K4 sorteando E1 y E2
    yield from run_to(s, 21.2, 1)
    yield from T.until(s, lambda q: (not q.conduits[0].is_active(q.t + 0.55)) and (not q.conduits[1].is_active(q.t + 1.05)), 0, 0, 5.0)
    yield from T.jump(s, 1, 0.45)
    yield from dash_skull(s, 24.5, 4.5, 1, 3.3, 1)    # K1
    yield from dash_skull(s, 27.5, 7.5, 0, 3.4, -1)   # K2
    yield from dash_skull(s, 26.5, 10.5, 0, 3.4, 1)   # K3
    yield from dash_skull(s, 28.5, 12.5, 0, 3.4, 1)   # K4 -> recarga dash!
    yield from T.dash(s, 1, 1, 1)
    yield from steer(s, 32.0, lambda q: gnd(q) and feet(q) > 14.5)   # descanso derecho '=' (y=15)
    yield from T.wait(s, 0.04)
    # Wall-Bounce en W derecho (col 35) -> mirador alto '=' (y=23)
    yield from run_to(s, 34.0, 1)
    yield from T.jump(s, 1, 0.35)
    yield from T.until(s, lambda q: q.x >= 34.4 and q.vy <= 5.0, 1, 0, 1.5)
    yield from wall_bounce(s, 1, 0.06, 0.55)
    yield from steer(s, 26.5, lambda q: gnd(q) and feet(q) > 22.5)   # mirador alto (y=23)
    yield from T.wait(s, 0.06)
    # Abre portales: azul P1 (22.0, 15) y naranja cañón este P2 (35.05, 25.0)
    yield from T.fire(s, "blue", 22.0, 14.95)
    yield from T.fire(s, "orange", 35.05, 25.0)
    yield from T.until(s, lambda q: (not q.conduits[2].is_active(q.t + 1.40)) and q.orbs[0].y > 23.5, 0, 0, 6.0)
    # Caer del mirador (por borde izquierdo x=23.4) al pozo P1 (22.0, 15)
    yield from run_to(s, 23.4, -1)
    yield from steer(s, 22.0, lambda q: q.teleports >= 1, 3.0)
    # Sale disparado hacia el oeste desde (35, 25) -> K5 (26.5, 24.5) -> K6 (20.5, 22.5) -> D (11, 22) -> L:10!
    yield from dash_skull(s, 26.5, 24.5, -1, 3.5, -1) # K5 -> recarga dash!
    yield from dash_skull(s, 20.5, 22.5, -1, 3.5, -1) # K6 -> recarga dash!
    yield from T.dash(s, -1, 1, -1)                   # cruza Conducto E3 hacia D (12..14, y=22)
    yield from steer(s, 13.2, lambda q: gnd(q) and feet(q) > 21.5)   # D (y=22)
    yield from T.jump(s, -1, 0.45)
    yield from T.until(s, lambda q: q.x <= 9.2, -1, 0, 2.0)
    yield from T.dash(s, -1, 0, -1)
    yield from land(s, -1)
    yield from run_to(s, -1.0, -1)


r.solution = sol10
