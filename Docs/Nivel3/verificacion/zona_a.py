# -*- coding: utf-8 -*-
"""ZONA A · Puente de Obsidiana (Salas 01–05): Corredores largos sobre lava, Wavedash, cadenas de Cráneos K y primeros flings."""
from plano import room, feet
from helpers import (
    gnd, air, touching, rising_done, run_to, jump_at, land, steer,
    climb, kick_up_single, wall_bounce, wavedash, hyperdash, wait_conduit_off, dash_skull,
)
import tas as T


# =============================================================================
# SALA 01: Calzada de Obsidiana (48x20, L:17 -> R:17) · GEMA #1
# Wavedash -> cadena de 3 Cráneos K -> D + subida Wall-Bounce -> fling portal sobre portón -> Orbe O + 2 Cráneos K
# =============================================================================
r = room("01", "Calzada de Obsidiana", "A", "Wavedash + Cráneos + Wall-Bounce + Portal", 48, 20)
r.frame(top=2)
r.rect(0, 17, 7, 19, "#")            # pista inicial de Wavedash (y=3)
r.rect(8, 18, 43, 19, "~")           # mar continuo de lava arcana
r.rect(44, 17, 47, 19, "#")          # umbral salida R:17 (y=3)
# Tramo 1: cadena aérea de 3 cráneos sobre lava
r.put(12, 14, "K")                   # K1 (12.5, 5.5)
r.put(17, 12, "K")                   # K2 (17.5, 7.5)
r.put(22, 14, "K")                   # K3 (22.5, 5.5)
# Tramo 2: plataforma D + ascenso por muro W a mirador alto (para caída portal + desvío Gema #1)
r.rect(25, 15, 27, 15, "D")          # D1 (y=5)
r.rect(26, 12, 29, 12, "=")          # andamio medio (y=8)
r.rect(31, 7, 32, 17, "#")           # portón central de obsidiana
r.rect(31, 6, 32, 6, "^")
r.rect(31, 8, 31, 13, "W")           # cara oeste escalable para Wall-Bounce!
r.rect(25, 7, 29, 7, "=")            # mirador superior (y=13) — vista limpia sobre el portón!
# Desvío experto GEMA #1 (izquierda del mirador superior, sobre pinchos aéreos)
r.rect(21, 8, 23, 8, "D")            # losa D de apoyo (y=12)
r.rect(16, 9, 19, 9, "#")
r.rect(16, 8, 19, 8, "^")
r.put(19, 5, "G")                    # GEMA #1 (19.5, 14.5) sobre los pinchos aéreos!
# Superficies Portal: pozo bajo (cols 28..30, fila 17 -> y=3) y bóveda techo tras el portón (cols 35..38, fila 2 -> y=17)
r.rect(28, 17, 30, 19, "#")
r.rect(28, 17, 30, 17, "P")          # P1 pozo (x=28..31, y=3)
r.rect(35, 2, 38, 2, "P")            # P2 bóveda techo (x=35..39, y=17)
# Tramo 3: Orbe oscuro + 2 cráneos finales tras emerger del techo portal
r.add_orb(37, 15, 37, 8, speed=3.6, phase=0.4)
r.put(39, 12, "K")                   # K4 (39.5, 7.5)
r.put(42, 14, "K")                   # K5 (42.5, 5.5)
r.put(1, 16, "@")
r.entry = ("L", 17)
r.exit = ("R", 17)
r.portal_required = True
r.skill = "Arranque intenso: Wavedash + 3 Cráneos K → losa D + Wall-Bounce → caída portal sobre portón → Orbe O + 2 Cráneos K"
r.notes = [
    "Inicio sin tutoriales: ejecuta un Wavedash en la pista inicial y encadena `K1`–`K3` sobre lava hasta la losa que se desmorona (`D`).",
    "Sube al andamio `=` y realiza un Wall-Bounce en el muro `W` del portón para alcanzar el mirador alto (`fila 7`).",
    "Abre azul en el pozo (`x=29.5`) y naranja en la bóveda derecha (`x=37`), lánzate al pozo y remata con `K4`–`K5` esquivando el Orbe `O`.",
    "**GEMA #1 (desvío experto):** desde el mirador alto, salta a la losa `D` izquierda, haz dash `↖` por la gema sobre los pinchos y vuelve al mirador."
]
r.time_est = 42


def sol01(s):
    yield from run_to(s, 3.0, 1)
    yield from wavedash(s, 1, 0.12, 0.45)
    yield from dash_skull(s, 12.5, 5.5, 1, 2.3)       # K1
    yield from dash_skull(s, 17.5, 7.5, 1, 2.5)       # K2
    yield from dash_skull(s, 22.5, 5.5, 1, 2.6)       # K3 -> recarga dash!
    yield from T.dash(s, 1, 1, 1)                     # usa recarga de K3 para subir a D1 (y=5)!
    yield from steer(s, 26.2, lambda q: gnd(q) and feet(q) > 4.5)   # D1 (y=5)
    # Subir de D1 (y=5) a '=' (y=8)
    yield from T.jump(s, 1, 0.50)
    yield from steer(s, 28.0, lambda q: gnd(q) and feet(q) > 7.5)   # '=' (y=8)
    yield from T.wait(s, 0.04)
    # Wall-Bounce en W (col 31) hasta mirador '=' (y=13)
    yield from run_to(s, 29.8, 1)
    yield from T.jump(s, 1, 0.35)
    yield from T.until(s, lambda q: q.x >= 30.3 and q.vy <= 6.0, 1, 0, 1.5)
    yield from wall_bounce(s, 1, 0.06, 0.55)
    yield from steer(s, 27.8, lambda q: gnd(q) and feet(q) > 12.5)  # mirador (y=13)
    yield from T.wait(s, 0.06)
    # Dispara portales: azul al pozo (29.5, 3) y naranja a bóveda derecha (37.0, 17)
    yield from T.fire(s, "blue", 29.5, 2.95)
    yield from T.fire(s, "orange", 37.0, 17.05)
    yield from T.until(s, lambda q: q.orbs[0].y < 7.5, 0, 0, 4.0)
    # Caer del mirador (x=29.5) directo al pozo azul (evitando '=' en y=8 saliendo por x=30.3)
    yield from run_to(s, 30.2, 1)
    yield from T.until(s, lambda q: q.y < 7.6, 0, 0, 2.0)
    yield from steer(s, 29.5, lambda q: q.teleports >= 1, 3.0)
    # Emerge en techo (37.0, 17) y cae rápido hacia K4 (39.5, 7.5) -> K5 (42.5, 5.5) -> R:17
    yield from T.until(s, lambda q: q.y <= 9.5, 1, 0, 2.5)
    yield from dash_skull(s, 39.5, 7.5, 1, 2.4)       # K4
    yield from dash_skull(s, 42.5, 5.5, 1, 2.4)       # K5
    yield from land(s, 1)
    yield from run_to(s, 49.0, 1)


r.solution = sol01


# =============================================================================
# SALA 02: Viaducto de los Cráneos (54x20, L:17 -> R:17)
# Cadena de 5 Cráneos K atravesando Conducto E1 -> D1 -> escalada técnica bajo E2 -> portal sobre barrera -> Orbe O + K6 + D2
# =============================================================================
r = room("02", "Viaducto de los Cráneos", "A", "Cadena de 5 Cráneos + 2 Conductos + Portal", 54, 20)
r.frame(top=2)
r.rect(0, 17, 5, 19, "#")            # entrada L:17 (y=3)
r.rect(6, 18, 49, 19, "~")           # 44 tiles de lava continua
r.rect(50, 17, 53, 19, "#")          # salida R:17 (y=3)
# 1.er tramo: cadena obligatoria de 5 cráneos sobre lava + Conducto E1
r.put(10, 14, "K")                   # K1 (10.5, 5.5)
r.put(14, 12, "K")                   # K2 (14.5, 7.5)
r.put(19, 13, "K")                   # K3 (19.5, 6.5)
r.put(23, 12, "K")                   # K4 (23.5, 7.5)
r.put(28, 13, "K")                   # K5 (28.5, 6.5)
r.add_conduit(17, 11, 17, 13, on_t=1.00, off_t=1.60, phase=0.6)
# 2.º tramo: D1 + escalera de andamios '=' sorteando Conducto E2 hasta mirador alto
r.rect(32, 15, 34, 15, "D")          # D1 (y=5)
r.rect(35, 13, 37, 13, "=")          # paso 1 (y=7)
r.rect(32, 10, 34, 10, "=")          # paso 2 (y=10)
r.add_conduit(35, 8, 37, 8, on_t=1.00, off_t=1.40, phase=0.0)
r.rect(35, 6, 38, 6, "=")            # mirador alto (y=14)
# Pozo portal + barrera de obsidiana + bóveda techo derecha
r.rect(36, 17, 38, 19, "#")
r.rect(36, 17, 38, 17, "P")          # P1 pozo (x=36..39, y=3)
r.rect(40, 7, 41, 17, "#")
r.rect(40, 6, 41, 6, "^")
r.rect(43, 2, 46, 2, "P")            # P2 bóveda techo (x=43..47, y=17)
# 3.er tramo: Orbe oscuro + K6 + D2 antes de R:17
r.add_orb(44, 15, 44, 8, speed=3.8, phase=0.2)
r.put(46, 12, "K")                   # K6 (46.5, 7.5)
r.rect(48, 15, 49, 15, "D")          # D2 (y=5)
r.put(1, 16, "C")
r.entry = ("L", 17)
r.exit = ("R", 17)
r.portal_required = True
r.skill = "44 tiles de lava: cadena de 5 Cráneos K bajo Conducto E1 → escalada sorteando E2 → portal + Orbe O + K6 + D2"
r.notes = [
    "Puente colapsado sobre 44 tiles de lava arcana: la única forma de cruzar el primer tramo es encadenar 5 Cráneos (`K1`–`K5`) atravesando `E1` en fase OFF.",
    "Sube al mirador alto esquivando el Conducto `E2`, abre portales sobre el bastión central y remata con `K6` + losa `D2` sorteando el Orbe."
]
r.time_est = 48


def sol02(s):
    yield from run_to(s, 3.8, 1)
    yield from T.until(s, lambda q: not q.conduits[0].is_active(q.t + 1.05) and not q.conduits[0].is_active(q.t + 1.45), 0, 0, 4.0)
    yield from jump_at(s, 4.8, 1, 0.45)
    yield from dash_skull(s, 10.5, 5.5, 1, 2.8)       # K1
    yield from dash_skull(s, 14.5, 7.5, 1, 3.0)       # K2
    yield from dash_skull(s, 19.5, 6.5, 1, 3.0)       # K3
    yield from dash_skull(s, 23.5, 7.5, 1, 3.0)       # K4
    yield from dash_skull(s, 28.5, 6.5, 1, 3.0)       # K5
    yield from T.dash(s, 1, 0, 1)                     # usa recarga de K5 hacia D1
    yield from steer(s, 33.0, lambda q: gnd(q) and feet(q) > 4.5)   # D1 (y=5)
    yield from T.jump(s, 1, 0.40)
    yield from steer(s, 36.2, lambda q: gnd(q) and feet(q) > 6.5)   # '=' paso 1 (y=7)
    yield from T.wait(s, 0.04)
    yield from T.jump(s, -1, 0.55)
    yield from steer(s, 33.2, lambda q: gnd(q) and feet(q) > 9.5)   # '=' paso 2 (y=10)
    yield from T.wait(s, 0.04)
    yield from wait_conduit_off(s, 1, 0.45)
    yield from T.jump(s, 1, 0.55)
    yield from T.until(s, lambda q: q.vy <= 1.5, 1, 0, 1.5)
    yield from T.dash(s, 1, 1, 1)
    yield from steer(s, 37.0, lambda q: gnd(q) and feet(q) > 13.5)  # mirador alto (y=14)
    yield from T.wait(s, 0.06)
    yield from T.fire(s, "blue", 37.5, 2.95)
    yield from T.fire(s, "orange", 45.5, 17.05)
    yield from T.until(s, lambda q: q.orbs[0].y < 7.0 and not q.conduits[1].is_active(q.t + 0.30), 0, 0, 5.0)
    # Baja desde el borde izquierdo del mirador (x=34.4) evitando '=' (fila 10 y 13) hacia pozo azul (x=37.5)
    yield from run_to(s, 34.4, -1)
    yield from T.until(s, lambda q: q.y < 13.0, -1, 0, 1.5)
    yield from steer(s, 35.5, lambda q: q.y < 9.5, 2.0)
    yield from steer(s, 38.6, lambda q: q.y < 6.5, 2.0)
    yield from steer(s, 37.5, lambda q: q.teleports >= 1, 3.0)
    # Cae desde bóveda (45.5, 17) -> K6 (46.5, 7.5) -> dash a D2 -> R:17
    yield from T.until(s, lambda q: q.y <= 9.5, 1, 0, 2.5)
    yield from dash_skull(s, 46.5, 7.5, 1, 2.8)       # K6 -> recarga dash!
    yield from T.dash(s, 1, 0, 1)                     # usa recarga de K6 hacia D2
    yield from steer(s, 48.6, lambda q: gnd(q) and feet(q) > 4.5)   # D2 (y=5)
    yield from T.jump(s, 1, 0.30)
    yield from land(s, 1)
    yield from run_to(s, 55.0, 1)


r.solution = sol02


# =============================================================================
# SALA 03: Foso del Impulso (48x22, L:19 -> R:19) · GEMA #2
# Fling gravitatorio horizontal (caída 12 tiles) -> 3 Cráneos K -> D + Conducto E -> 2.º portal + K4
# =============================================================================
r = room("03", "Foso del Impulso", "A", "Doble Portal + Fling + 4 Cráneos + Desmorona", 48, 22)
r.frame(top=2)
r.rect(0, 19, 6, 21, "#")            # piso entrada L:19 (y=3)
r.rect(7, 20, 42, 21, "~")           # lava arcana continua
r.rect(43, 19, 47, 21, "#")          # piso salida R:19 (y=3)
# Escalera de andamios (3 tiles entre cada uno) hacia el mirador de caída (y=15)
r.rect(2, 16, 5, 16, "=")            # y=6
r.rect(6, 13, 9, 13, "=")            # y=9
r.rect(2, 10, 5, 10, "=")            # y=12
r.rect(6, 7, 9, 7, "=")              # mirador alto (y=15)
r.rect(7, 19, 10, 21, "#")
r.rect(7, 19, 10, 19, "P")           # P1 pozo de caída (x=7..11, y=3)
# Muro cañón izquierdo mirando +X (x=2.0, y=13..17)
r.rect(0, 2, 1, 13, "#")
r.rect(1, 5, 1, 8, "P")              # P2 cañón horizontal (x=2.0, y=13..17)
# Cadena de 3 cráneos tras el cañón + techo de pinchos + GEMA #2 arriba
r.put(15, 9, "K")                    # K1 (15.5, 12.5)
r.put(19, 10, "K")                   # K2 (19.5, 11.5)
r.put(24, 11, "K")                   # K3 (24.5, 10.5)
r.rect(18, 2, 22, 3, "#")
r.rect(18, 4, 22, 4, "v")
r.put(26, 7, "G")                    # GEMA #2 (26.5, 14.5) — dash ↑ tras K3 y aterrizar en D!
r.rect(28, 13, 32, 13, "D")          # losa D (y=9)
r.add_conduit(33, 10, 33, 12, on_t=1.00, off_t=1.50, phase=0.5)
# 2.ª barrera de obsidiana con pozo portal P3 y bóveda P4
r.rect(36, 9, 37, 19, "#")
r.rect(36, 8, 37, 8, "^")
r.rect(33, 19, 35, 21, "#")
r.rect(33, 19, 35, 19, "P")          # P3 pozo 2 (x=33..36, y=3)
r.rect(39, 2, 42, 2, "P")            # P4 bóveda salida (x=39..43, y=19)
r.put(41, 14, "K")                   # K4 (41.5, 7.5)
r.put(1, 18, "C")
r.entry = ("L", 19)
r.exit = ("R", 19)
r.portal_required = True
r.skill = "Doble portal: fling gravitatorio de 12 tiles → cadena de 3 Cráneos K → D + Conducto E → 2.º portal + K4"
r.notes = [
    "Escala los andamios `=` al mirador (`fila 7`), abre azul en el pozo inferior (`x=9`) y naranja en el muro izquierdo (`x=2, y=15`) para salir disparado a >20 u/s.",
    "Encadena `K1`–`K3` sobre lava hacia la losa `D`, sincroniza el Conducto `E` y reabre el 2.º par de portales para superar el bastión final.",
    "**GEMA #2 (desvío experto):** tras destruir `K3` (dash recargado), haz dash `↑` para coger la gema en el techo y cae con precisión sobre la losa `D`."
]
r.time_est = 50


def sol03(s):
    # Escala los 4 andamios '=' (3 tiles cada salto) hasta mirador alto (y=15)
    yield from jump_at(s, 3.0, 1, 0.50)
    yield from steer(s, 3.8, lambda q: gnd(q) and feet(q) > 5.5)    # y=6
    yield from T.wait(s, 0.04)
    yield from jump_at(s, 4.8, 1, 0.50)
    yield from steer(s, 7.2, lambda q: gnd(q) and feet(q) > 8.5)    # y=9
    yield from T.wait(s, 0.04)
    yield from jump_at(s, 6.2, -1, 0.50)
    yield from steer(s, 4.0, lambda q: gnd(q) and feet(q) > 11.5)   # y=12
    yield from T.wait(s, 0.04)
    yield from jump_at(s, 5.0, 1, 0.50)
    yield from steer(s, 7.5, lambda q: gnd(q) and feet(q) > 14.5)   # mirador y=15
    yield from T.wait(s, 0.04)
    # 1.er par de portales: azul en pozo (9, 3), naranja en muro izquierdo (2, 15)
    yield from T.fire(s, "blue", 9.0, 2.95)
    yield from T.fire(s, "orange", 1.95, 15.0)
    # Dejarse caer del mirador (por fuera de '=' en col 10.6) hacia el pozo azul (x=9) -> caída 12 tiles!
    yield from run_to(s, 10.6, 1)
    yield from T.until(s, lambda q: q.y < 8.6, 0, 0, 2.5)
    yield from steer(s, 9.0, lambda q: q.teleports >= 1, 3.0)
    # Sale disparado hacia la derecha -> K1 -> K2 -> K3 -> D (y=9)
    yield from dash_skull(s, 15.5, 12.5, 1, 3.0)      # K1
    yield from dash_skull(s, 19.5, 11.5, 1, 3.0)      # K2
    yield from dash_skull(s, 24.5, 10.5, 1, 3.0)      # K3
    yield from T.dash(s, 1, 0, 1)                     # usa recarga de K3 hacia D
    yield from steer(s, 30.5, lambda q: gnd(q) and feet(q) > 8.5)   # D (y=9)
    # Reabre portales para 2.º salto: P4 techo (41, 19) desde D, luego salta más allá del borde de D para abrir P3 pozo (34.5, 3)
    yield from T.fire(s, "orange", 41.0, 19.05)
    yield from T.jump(s, 1, 0.25)
    yield from T.until(s, lambda q: q.x >= 33.4, 1, 0, 2.0)
    yield from T.fire(s, "blue", 34.5, 2.95)
    yield from steer(s, 34.5, lambda q: q.teleports >= 2, 3.0)
    # Cae desde bóveda derecha (41, 19) -> K4 (41.5, 7.5) -> dash a R:19
    yield from T.until(s, lambda q: q.y <= 9.5, 0, 0, 2.5)
    yield from dash_skull(s, 41.5, 7.5, 1, 2.8)       # K4 -> recarga dash!
    yield from T.dash(s, 1, 0, 1)                     # usa recarga de K4 hacia piso derecho
    yield from land(s, 1)
    yield from run_to(s, 49.0, 1)


r.solution = sol03


# =============================================================================
# SALA 04: Galería de Magma (56x20, L:17 -> R:17)
# Maratón de 56 tiles: Wavedash -> 4 Cráneos K entre 2 Orbes O -> losas D bajo 2 Conductos E -> portal sobre torre + 2 Cráneos K
# =============================================================================
r = room("04", "Galería de Magma", "A", "Maratón Velocidad + 6 Cráneos + E/O + Portal", 56, 20)
r.frame(top=2)
r.rect(0, 17, 7, 19, "#")            # pista Wavedash (y=3)
r.rect(8, 18, 51, 19, "~")           # 44 tiles de lava arcana!
r.rect(52, 17, 55, 19, "#")          # salida R:17 (y=3)
# 1.er tramo: 4 cráneos entre 2 Orbes Oscuros
r.put(12, 13, "K")                   # K1 (12.5, 6.5)
r.put(16, 12, "K")                   # K2 (16.5, 7.5)
r.put(21, 13, "K")                   # K3 (21.5, 6.5)
r.put(26, 13, "K")                   # K4 (26.5, 6.5)
r.add_orb(15, 15, 15, 7, speed=4.0, phase=0.2)
r.add_orb(24, 8, 24, 15, speed=4.0, phase=0.8)
# 2.º tramo: 2 losas D + 2 Conductos pulsantes E en contrafase
r.rect(30, 14, 32, 14, "D")          # D1 (y=6)
r.add_conduit(34, 11, 34, 13, on_t=1.00, off_t=1.40, phase=1.1)
r.rect(36, 13, 38, 13, "D")          # D2 (y=7)
r.add_conduit(40, 10, 40, 12, on_t=1.00, off_t=1.40, phase=0.2)
# 3.er tramo: pedestal + mirador '=' para disparar sobre la torre de obsidiana
r.rect(41, 16, 43, 19, "#")
r.rect(41, 16, 43, 16, "P")          # P1 pozo (x=41..44, y=4)
r.rect(41, 12, 43, 12, "=")          # mirador de tiro (y=8)
r.rect(45, 10, 46, 17, "#")          # torre central bloqueando el paso
r.rect(45, 9, 46, 9, "^")
r.rect(48, 2, 51, 2, "P")            # P2 bóveda techo (x=48..52, y=17)
r.put(49, 11, "K")                   # K5 (49.5, 8.5)
r.put(51, 14, "K")                   # K6 (51.5, 5.5)
r.put(1, 16, "C")
r.entry = ("L", 17)
r.exit = ("R", 17)
r.portal_required = True
r.skill = "Corredor maratón de 56 tiles: Wavedash + 4 Cráneos K entre 2 Orbes O + losas D bajo 2 Conductos E + portal y 2 Cráneos K"
r.notes = [
    "La galería más larga de Zona A (56 tiles sobre lava): concatena tres pruebas seguidas sin pausa.",
    "Fase 1: Wavedash + 4 Cráneos entre 2 Orbes. Fase 2: sprint sobre 2 losas `D` entre Conductos alternos. Fase 3: salto portal + remate aéreo `K5`–`K6`."
]
r.time_est = 55


def sol04(s):
    yield from run_to(s, 3.0, 1)
    yield from T.until(s, lambda q: q.orbs[0].y > 9.5, 0, 0, 4.0)
    yield from wavedash(s, 1, 0.12, 0.45)
    yield from dash_skull(s, 12.5, 6.5, 1, 2.8)       # K1
    yield from dash_skull(s, 16.5, 7.5, 1, 3.0)       # K2
    yield from dash_skull(s, 21.5, 6.5, 1, 3.0)       # K3
    yield from dash_skull(s, 26.5, 6.5, 1, 3.0)       # K4
    yield from T.dash(s, 1, 0, 1)                     # usa recarga de K4 hacia D1
    yield from steer(s, 31.2, lambda q: gnd(q) and feet(q) > 5.5)   # D1 (y=6)
    yield from T.jump(s, 1, 0.45)
    yield from steer(s, 37.0, lambda q: gnd(q) and feet(q) > 6.5)   # D2 (y=7)
    yield from T.jump(s, 1, 0.45)
    yield from steer(s, 42.2, lambda q: gnd(q) and feet(q) > 7.5)   # mirador '=' (y=8)
    yield from T.wait(s, 0.04)
    # Desde mirador (42.2, 8.4) vista limpia a pozo P1 (42.5, 4) y bóveda P2 (49.5, 17)!
    yield from T.fire(s, "blue", 42.5, 3.95)
    yield from T.fire(s, "orange", 49.5, 17.05)
    yield from run_to(s, 44.3, 1)
    yield from T.until(s, lambda q: q.y < 7.5, 0, 0, 2.0)
    yield from steer(s, 42.5, lambda q: q.teleports >= 1, 3.0)
    # Cae desde bóveda (49.5, 17) -> K5 (49.5, 8.5) -> K6 (51.5, 5.5) -> R:17
    yield from T.until(s, lambda q: q.y <= 10.5, 0, 0, 2.5)
    yield from dash_skull(s, 49.5, 8.5, 1, 2.4)       # K5
    yield from dash_skull(s, 51.5, 5.5, 1, 2.4)       # K6
    yield from land(s, 1)
    yield from run_to(s, 57.0, 1)


r.solution = sol04


# =============================================================================
# SALA 05: Bastión de Acceso (42x28, L:25 -> T:34) · GEMA #3
# Sala en L: Wavedash + 3 Cráneos K + Orbe O -> Wall-Bounce -> Fling vertical de 13 tiles por P1->P2 + 2 Cráneos K verticales + Conducto E -> T:34
# =============================================================================
r = room("05", "Bastión de Acceso", "A", "Mixto en L · 5 Cráneos + Wall-Bounce + Fling", 42, 28)
r.frame(top=2, right=2)
r.open_top(34)                       # salida superior T:34 (cols 33..36)
r.rect(0, 25, 6, 27, "#")            # pista horizontal L:25 (y=3)
r.rect(7, 26, 25, 27, "~")           # foso de lava
r.rect(26, 25, 41, 27, "#")          # base sólida del torreón (y=3)
# Techo divisorio del tramo horizontal (separa galería secreta de Gema #3 arriba)
r.rect(0, 13, 23, 14, "#")
r.rect(0, 2, 1, 12, "#")
# Puente horizontal: 3 Cráneos K + Orbe O
r.put(11, 22, "K")                   # K1 (11.5, 5.5)
r.put(16, 20, "K")                   # K2 (16.5, 7.5)
r.put(21, 22, "K")                   # K3 (21.5, 5.5)
r.add_orb(18, 24, 18, 17, speed=3.8, phase=0.5)
# Torreón vertical derecho (cols 26..39, filas 2..24):
r.rect(39, 13, 39, 24, "W")          # muro W derecho para Wall-Bounce
r.rect(30, 18, 36, 18, "=")          # andamio medio (y=10)
r.rect(25, 13, 25, 21, "#")          # soporte sólido tras muro W izquierdo
r.rect(26, 12, 26, 21, "W")          # muro W izquierdo para 2.º Wall-Bounce
r.rect(29, 11, 33, 11, "=")          # mirador de tiro (y=17) — POR ENCIMA de P2 (y=13)!
# Portales de lanzamiento vertical: P1 pozo en fila 25 (y=3) y P2 losa en fila 15 (y=13, cara +Y!)
r.rect(28, 25, 31, 25, "P")          # P1 pozo (x=28..32, y=3)
r.rect(35, 15, 38, 15, "P")          # P2 lanzadera vertical (x=35..39, y=13) — cara superior libre!
# Parte superior del torreón: Conducto E + 2 cráneos verticales hacia T:34
r.add_conduit(32, 9, 34, 9, on_t=1.00, off_t=1.40, phase=0.0)
r.put(35, 7, "K")                    # K4 (35.5, 20.5)
r.put(34, 3, "K")                    # K5 (34.5, 24.5)
r.rect(37, 2, 39, 11, "#")
r.rect(37, 2, 37, 10, "W")
# Desvío experto GEMA #3: galería alta izquierda (cols 14..24, filas 6..12) accesible desde mirador '=' (y=17)!
r.rect(21, 11, 24, 11, "D")          # losa D puente hacia la gema (y=17)
r.rect(15, 12, 19, 12, "~")          # lava en el suelo de la galería secreta
r.put(17, 8, "G")                    # GEMA #3 (17.5, 19.5)
r.rect(12, 6, 14, 12, "#")
r.rect(14, 6, 14, 11, "W")           # muro W de retorno tras coger Gema #3 sobre lava!
r.put(1, 24, "C")
r.entry = ("L", 25)
r.exit = ("T", 34)
r.portal_required = True
r.skill = "Cierre en L de Zona A: Wavedash + 3 Cráneos K + Orbe O → doble Wall-Bounce → fling vertical de 14 tiles + 2 Cráneos K → T:34"
r.notes = [
    "Cruza el puente horizontal con Wavedash + `K1`–`K3` sorteando el Orbe, y asciende el torreón con dos Wall-Bounces hasta el mirador alto (`fila 11`, `y=17`).",
    "Desde arriba, abre azul en el pozo (`x=30, y=3`) y naranja en la cara superior de `P2` (`x=36.5, y=13`).",
    "Déjate caer 14 tiles al pozo azul para emerger en vertical a máxima velocidad y encadenar `K4` → `K5` esquivando `E` hasta `T:34`.",
    "**GEMA #3 (desvío experto):** desde el mirador alto (`y=17`), cruza por la losa `D` hacia la izquierda, recoge la gema sobre lava con dash y regresa al torreón."
]
r.time_est = 58


def sol05(s):
    # Tramo horizontal (espera breve para que Orbe O1 baje y deje paso limpio)
    yield from run_to(s, 2.6, 1)
    yield from T.until(s, lambda q: q.orbs[0].y < 5.2, 0, 0, 4.0)
    yield from wavedash(s, 1, 0.12, 0.45)
    yield from dash_skull(s, 11.5, 5.5, 1, 2.8)       # K1
    yield from dash_skull(s, 16.5, 7.5, 1, 3.0)       # K2
    yield from dash_skull(s, 21.5, 5.5, 1, 3.0)       # K3 -> recarga dash!
    yield from T.dash(s, 1, 0, 1)                     # usa recarga de K3 hacia la base del torreón
    yield from steer(s, 34.0, gnd)           # base torreón (y=3)
    # Wall-Bounce 1 en W derecho (col 39) -> '=' medio (y=10)
    yield from run_to(s, 37.8, 1)
    yield from T.jump(s, 1, 0.35)
    yield from T.until(s, lambda q: q.x >= 38.4 and q.vy <= 4.0, 1, 0, 1.5)
    yield from wall_bounce(s, 1, 0.06, 0.55)
    yield from steer(s, 33.8, lambda q: gnd(q) and feet(q) > 9.5)   # '=' (y=10)
    yield from T.wait(s, 0.04)
    # Wall-Bounce 2 en W izquierdo (col 26) -> mirador '=' (y=17)
    yield from run_to(s, 30.2, -1)
    yield from T.jump(s, -1, 0.45)
    yield from T.until(s, lambda q: q.x <= 27.6, -1, 0, 1.5)
    yield from wall_bounce(s, -1, 0.06, 0.55)
    yield from steer(s, 31.2, lambda q: gnd(q) and feet(q) > 16.5)  # mirador (y=17)
    yield from T.wait(s, 0.04)
    # Abrir portales desde arriba (y=17.4): ambos caras +Y!
    yield from T.fire(s, "blue", 30.0, 2.95)
    yield from T.fire(s, "orange", 36.5, 12.95)
    yield from wait_conduit_off(s, 0, 0.65)
    # Caer desde el borde izquierdo del mirador (x=28.4) evitando '=' (y=10) hacia pozo azul (x=30, y=3)
    yield from run_to(s, 28.4, -1)
    yield from T.until(s, lambda q: q.y < 9.5, 0, 0, 2.5)
    yield from steer(s, 30.0, lambda q: q.teleports >= 1, 3.0)
    # Emerge de P2 (36.5, 13) hacia arriba a ~23 u/s -> K4 (35.5, 20.5) -> K5 (34.5, 24.5) -> T:34!
    yield from T.until(s, lambda q: q.y >= 18.8, -1, 0, 2.0)
    yield from dash_skull(s, 35.5, 20.5, 0, 3.2, -1)  # K4
    yield from dash_skull(s, 34.5, 24.5, 0, 3.2, 0)   # K5 -> recarga dash!
    yield from T.dash(s, 0, 1, 0)                     # usa recarga de K5 para salir por T:34!
    yield from T.until(s, lambda q: q.y > 28.2, 0, 0, 2.5)


r.solution = sol05
