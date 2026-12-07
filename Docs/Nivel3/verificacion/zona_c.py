# -*- coding: utf-8 -*-
"""ZONA C · Crisol de la Inercia (Salas 11–14): Pantallas maratón mixtas (40–60 tiles), caída infinita entre portales, cadenas de 5–6 Cráneos K y checkpoints intermedios."""
from plano import room, feet
from helpers import (
    gnd, air, touching, rising_done, run_to, jump_at, land, steer,
    climb, kick_up_single, wall_bounce, wavedash, hyperdash, wait_conduit_off, dash_skull,
)
import tas as T


# =============================================================================
# SALA 11: Puente del Acelerador (60x24, R:21 -> L:21) · GEMA #7
# Maratón de 60 tiles: Wavedash oeste + 4 Cráneos K + Orbe O1 -> cañón portal (P1->P2) a través de pasillo con pinchos y E1 -> Checkpoint C -> D1/D2 + O2 + E2 -> 2.º portal + 2 Cráneos K
# =============================================================================
r = room("11", "Puente del Acelerador", "C", "Maratón 60t · 6 Cráneos + Doble Portal + E/O", 60, 24)
r.frame(top=2)
r.rect(53, 21, 59, 23, "#")          # pista Wavedash entrada R:21 (y=3)
r.rect(6, 22, 52, 23, "~")           # 47 tiles de lava arcana!
r.rect(0, 21, 5, 23, "#")            # umbral salida L:21 (y=3)
# Tramo 1 (cols 36..53): Wavedash + cadena de 4 Cráneos K sorteando Orbe O1
r.put(49, 17, "K")                   # K1 (49.5, 6.5)
r.put(45, 16, "K")                   # K2 (45.5, 7.5)
r.put(41, 17, "K")                   # K3 (41.5, 6.5)
r.put(37, 16, "K")                   # K4 (37.5, 7.5)
r.add_orb(43, 20, 43, 12, speed=3.8, phase=0.3)
# Subida al mirador del cañón (cols 30..39): '=' pasos + pilar cañón P2 en col 39 (cara -X!)
r.rect(34, 18, 37, 18, "=")          # descanso 1 (y=6, deja cols 30..33 libres para caer directo al pozo!)
r.rect(35, 15, 38, 15, "=")          # descanso 2 (y=9)
r.rect(31, 12, 34, 12, "=")          # mirador alto de tiro (y=12) — vista directa a P1 y P2!
r.rect(30, 21, 34, 23, "#")
r.rect(30, 21, 34, 21, "P")          # P1 pozo de caída 1 (x=30..35, y=3)
r.rect(39, 5, 40, 12, "#")           # torre cañón derecha
r.rect(39, 6, 39, 9, "P")            # P2 cañón horizontal mirando -X (x=39.0, y=14..18)!
# Pasillo de pinchos y Conducto E1 que se atraviesa disparado desde P2 a ~21 u/s!
r.rect(26, 2, 28, 5, "#")
r.rect(26, 6, 28, 6, "v")            # techo de pinchos (y=17..18)
r.rect(26, 13, 28, 14, "#")
r.rect(26, 12, 28, 12, "^")          # piso de pinchos (y=11..12, deja cols 29..30 despejadas para caer!)
r.add_conduit(28, 8, 28, 10, on_t=1.00, off_t=1.50, phase=0.0)
# Isla central con CHECKPOINT INTERMEDIO C (cols 20..25, fila 14 -> y=10) + desvío GEMA #7 arriba!
r.rect(20, 14, 25, 15, "#")
r.put(22, 13, "C")                   # Checkpoint intermedio (sala >10s!)
r.rect(20, 4, 20, 12, "W")           # muro W para subir al desvío experto de Gema #7
r.rect(22, 9, 24, 9, "D")            # losa D gema (y=15, deja col 21 libre para el Wall-Bounce!)
r.put(24, 6, "G")                    # GEMA #7 (24.5, 17.5) sobre el pasillo!
# Tramo 2 (cols 6..19): losas D + Orbe O2 + Conducto E2 -> 2.º portal sobre muralla final + 2 Cráneos K
r.rect(16, 14, 18, 14, "D")          # D1 (y=10)
r.add_orb(15, 17, 15, 9, speed=3.6, phase=0.5)
r.rect(12, 13, 14, 13, "D")          # D2 (y=11)
r.add_conduit(11, 10, 11, 12, on_t=1.00, off_t=1.50, phase=0.8)
r.rect(11, 21, 14, 23, "#")
r.rect(11, 21, 14, 21, "P")          # P3 pozo 2 (x=11..15, y=3)
r.rect(9, 13, 10, 21, "#")           # muralla final de obsidiana (vista limpia desde D2 a bóveda P4!)
r.rect(9, 12, 10, 12, "^")
r.rect(5, 2, 8, 2, "P")              # P4 bóveda techo final (x=5..9, y=21)
r.put(7, 14, "K")                    # K5 (7.5, 9.5)
r.put(6, 18, "K")                    # K6 (6.5, 5.5)
r.put(58, 20, "C")
r.entry = ("R", 21)
r.exit = ("L", 21)
r.portal_required = True
r.skill = "Maratón de 60 tiles: Wavedash + 4 Cráneos K → cañón portal por pasillo con pinchos y E1 → Checkpoint → D1/D2 + 2.º portal + K5–K6"
r.notes = [
    "Inicia Zona C (Crisol de la Inercia): 60 tiles sobre lava con Checkpoint intermedio en la isla central.",
    "Tramo 1: Wavedash oeste + `K1`–`K4` → sube al mirador `=` (`fila 12`), abre azul en `P1` y naranja en el cañón `P2` (`x=39`) para atravesar el túnel de pinchos y `E1`.",
    "Tramo 2: sprint sobre `D1`–`D2` evitando `O2`/`E2`, abre el 2.º par de portales sobre la muralla y remata con `K5`–`K6` hasta `L:21`.",
    "**GEMA #7 (desvío experto):** desde el Checkpoint central, escala el muro `W` izquierdo, salta a `D` y haz dash `↗` por la gema sobre el túnel antes de bajar al Checkpoint."
]
r.time_est = 72


def sol11(s):
    # Tramo 1: Wavedash oeste + K1..K4
    yield from run_to(s, 56.5, -1)
    yield from T.until(s, lambda q: q.orbs[0].y < 7.0, 0, 0, 4.0)
    yield from wavedash(s, -1, 0.12, 0.45)
    yield from dash_skull(s, 49.5, 6.5, -1, 3.3, -1)  # K1
    yield from dash_skull(s, 45.5, 7.5, -1, 3.3, -1)  # K2
    yield from dash_skull(s, 41.5, 6.5, -1, 3.3, -1)  # K3
    yield from dash_skull(s, 37.5, 7.5, -1, 3.3, -1)  # K4 -> recarga dash!
    yield from steer(s, 35.5, lambda q: gnd(q) and feet(q) > 5.5)    # '=' descanso 1 (y=6)
    yield from T.wait(s, 0.04)
    yield from jump_at(s, 36.2, 1, 0.50)
    yield from steer(s, 36.5, lambda q: gnd(q) and feet(q) > 8.5)    # '=' descanso 2 (y=9)
    yield from T.wait(s, 0.04)
    yield from jump_at(s, 35.4, -1, 0.50)
    yield from steer(s, 32.8, lambda q: gnd(q) and feet(q) > 11.5)   # mirador alto (y=12)
    yield from T.wait(s, 0.06)
    # Abre 1.er par de portales: azul P1 (32.0, 3) y naranja cañón P2 (39.05, 16.0)
    yield from T.fire(s, "blue", 32.0, 2.95)
    yield from T.fire(s, "orange", 39.05, 16.0)
    yield from T.until(s, lambda q: all(not q.conduits[0].is_active(q.t + dt) for dt in (0.7, 1.0, 1.3, 1.6)), 0, 0, 5.0)
    # Caer desde borde izquierdo del mirador (x=30.4) directo al pozo P1 (32.0, 3)
    yield from run_to(s, 30.4, -1)
    yield from steer(s, 32.0, lambda q: q.teleports >= 1, 3.0)
    # Sale disparado hacia el oeste desde (39, 16) atravesando el pasillo de pinchos y E1 -> isla central (y=10)
    yield from T.until(s, lambda q: q.x <= 32.0, -1, 0, 2.0)
    yield from T.dash(s, -1, 0, -1)                   # mantiene altura limpia sobre los pinchos!
    yield from steer(s, 22.5, lambda q: gnd(q) and feet(q) > 9.5)    # isla Checkpoint (y=10)
    yield from T.wait(s, 0.06)
    # Tramo 2: cruzar D1 -> D2 sorteando O2 y E2 -> disparar 2.º par de portales -> pozo P3
    yield from T.until(s, lambda q: q.orbs[1].y > 11.5 and all(not q.conduits[1].is_active(q.t + dt) for dt in (0.7, 1.0, 1.3, 1.6)), 0, 0, 6.0)
    yield from jump_at(s, 20.2, -1, 0.35)
    yield from steer(s, 17.2, lambda q: gnd(q) and feet(q) > 9.5)    # D1 (y=10)
    yield from T.jump(s, -1, 0.40)
    yield from steer(s, 13.0, lambda q: gnd(q) and feet(q) > 10.5)   # D2 (y=11)
    # Desde D2 (x=13, y=11.4), abre naranja en P4 techo (7.0, 21) y salta a la izquierda de D2 para abrir azul en P3 (12.5, 3)
    yield from T.fire(s, "orange", 7.0, 21.05)
    yield from T.jump(s, -1, 0.25)
    yield from T.until(s, lambda q: q.x <= 11.4, -1, 0, 2.0)
    yield from T.fire(s, "blue", 12.5, 2.95)
    yield from steer(s, 12.5, lambda q: q.teleports >= 2, 3.0)
    # Cae desde bóveda P4 (7.0, 21) -> K5 (7.5, 9.5) -> K6 (6.5, 5.5) -> L:21!
    yield from T.until(s, lambda q: q.y <= 12.0, 0, 0, 2.5)
    yield from dash_skull(s, 7.5, 9.5, 0, 3.3, -1)    # K5
    yield from dash_skull(s, 6.5, 5.5, 0, 3.3, -1)    # K6 -> recarga dash!
    yield from T.dash(s, -1, 0, -1)
    yield from land(s, -1)
    yield from run_to(s, -1.0, -1)


r.solution = sol11


# =============================================================================
# SALA 12: Pozo de la Caída Infinita (40x36, R:8 -> B:12)
# Caída infinita entre portales P1 (suelo) <-> P2 (techo) + recolocar naranja en pleno vuelo a P3 (cañón oeste) -> 3 Cráneos K + E1 -> Checkpoint -> descenso técnico + K4/K5 -> B:12!
# =============================================================================
r = room("12", "Pozo de la Caída Infinita", "C", "Caída Infinita Portal + 5 Cráneos + Descenso B", 40, 36)
r.frame(top=2, bottom=2, left=2)
r.rect(38, 0, 39, 4, "#")            # pared derecha superior (deja entrada R:8 abierta en filas 5..7)
r.rect(38, 8, 39, 35, "#")           # pared derecha inferior
r.rect(34, 8, 39, 9, "#")            # piso entrada R:8 (y=28)
r.open_bottom_drop(12)               # salida inferior abierta B:12 (cols 11..14, filas 34..35)
# Pozo de la CAÍDA INFINITA (cols 28..33, filas 2..16):
r.rect(28, 2, 33, 2, "P")            # P2 techo del bucle infinito (x=28..34, y=33, cara -Y!)
r.rect(28, 16, 33, 17, "#")
r.rect(28, 16, 33, 16, "P")          # P1 piso del bucle infinito (x=28..34, y=20, cara +Y!)
r.rect(37, 10, 37, 13, "P")          # P3 muro cañón mirando -X (x=37.0, y=22..26) — se dispara en PLENA CAÍDA!
# Nivel superior oeste (filas 2..17): tras salir disparado a -24 u/s desde P3 -> pasillo de pinchos + E1 + K1..K3 -> isla Checkpoint!
r.rect(19, 2, 24, 5, "#")
r.rect(19, 6, 24, 6, "v")            # pinchos techo
r.rect(19, 16, 24, 16, "#")
r.rect(19, 15, 24, 15, "^")          # pinchos piso (fila 15 -> y=20..20.5)
r.add_conduit(22, 9, 22, 11, on_t=1.00, off_t=1.50, phase=0.0)
r.put(29, 11, "K")                   # K1 (29.5, 24.5) captura inercia del cañón!
r.put(24, 11, "K")                   # K2 (24.5, 24.5)
r.put(20, 11, "K")                   # K3 (20.5, 24.5)
r.put(16, 12, "K")                   # K4 (16.5, 23.5) arco balístico hacia Checkpoint!
# Isla intermedia oeste (cols 2..9, fila 16 -> y=20)
r.rect(2, 16, 9, 17, "#")
# Separador entre nivel superior e inferior (deja foso de descenso en cols 10..15)
r.rect(16, 17, 37, 18, "#")
r.rect(16, 16, 27, 16, "~")          # lava bajo el puente superior derecho
# Nivel inferior (filas 19..35): descenso sorteando Orbe O1, Conducto E2, losas D y 2 Cráneos K4/K5 sobre lava -> B:12!
r.rect(2, 34, 10, 35, "~")           # lava izquierda inferior
r.rect(15, 34, 37, 35, "~")          # lava derecha inferior
r.rect(10, 22, 13, 22, "D")          # D1 caída controlada (y=14)
r.add_orb(8, 25, 18, 25, speed=3.8, phase=0.0)
r.rect(17, 25, 20, 25, "D")          # D2 (y=11)
r.add_conduit(19, 27, 19, 29, on_t=1.00, off_t=1.50, phase=0.6)
r.put(23, 28, "K")                   # K4 (23.5, 7.5)
r.put(18, 30, "K")                   # K5 (18.5, 5.5)
r.rect(15, 31, 17, 31, "=")          # pasarela final antes de lanzarse por B:12 (y=5)
r.put(36, 7, "C")
r.entry = ("R", 8)
r.exit = ("B", 12)
r.portal_required = True
r.skill = "Caída infinita entre portales (P1↔P2) + recolocación en el aire a cañón P3 (-24 u/s) → túnel con E1 + K1–K4 → descenso con D, O1, E2, K5–K6 → B:12"
r.notes = [
    "**Maniobra firma de Portal:** abre azul en `P1` (`x=31, y=20`) y naranja en el techo `P2` (`x=31, y=33`), salta al pozo para ganar velocidad terminal en caída libre.",
    "En plena caída, recoloca naranja en el muro cañón `P3` (`x=37, y=24`) para salir disparado a `-24 u/s` por el túnel de pinchos y `E1` encadenando `K1`–`K4` hasta la cornisa oeste.",
    "Desciende a la cámara inferior por `D1`–`D2` sorteando `O1` y `E2`, encadena `K5`–`K6` sobre lava y lánzate a alta velocidad por `B:12` hacia la Sala 13."
]
r.time_est = 75


def sol12(s):
    # 1. Abrir techo P2 (31, 33) desde el umbral, saltar hacia el pozo y disparar azul P1 (31, 20) en el aire!
    yield from run_to(s, 35.0, -1)
    yield from T.fire(s, "orange", 31.0, 33.05)
    yield from T.until(s, lambda q: all(not q.conduits[0].is_active(q.t + dt) for dt in (1.1, 1.4, 1.7, 2.0)), 0, 0, 5.0)
    yield from run_to(s, 33.4, -1)
    yield from T.until(s, lambda q: q.x <= 32.5, -1, 0, 2.0)
    yield from T.fire(s, "blue", 31.0, 19.95)
    yield from steer(s, 31.0, lambda q: q.teleports >= 1, 3.0)
    # En plena caída (y=28), recoloca naranja al muro cañón P3 (37.05, 24.5) antes de tocar P1 otra vez!
    yield from T.until(s, lambda q: q.y <= 28.5, 0, 0, 2.0)
    yield from T.fire(s, "orange", 37.05, 24.5)
    yield from steer(s, 31.0, lambda q: q.teleports >= 2, 3.0)
    # Teleport 2 dispara al oeste desde (37, 24.5) a -24 u/s! Encadena K1 -> K2 -> K3 -> K4 -> isla Checkpoint (y=20)
    yield from dash_skull(s, 29.5, 24.5, -1, 3.5, -1) # K1
    yield from dash_skull(s, 24.5, 24.5, -1, 3.5, -1) # K2
    yield from dash_skull(s, 20.5, 24.5, -1, 3.5, -1) # K3
    yield from dash_skull(s, 16.5, 23.5, -1, 3.5, -1) # K4 -> recarga dash!
    yield from T.dash(s, -1, 0, -1)
    yield from steer(s, 5.5, lambda q: gnd(q) and feet(q) > 19.5)    # isla Checkpoint (y=20)
    yield from T.wait(s, 0.06)
    # Nivel inferior: sincronizar E2 desde Checkpoint antes de bajar por D1 -> D2 -> K5 -> K6 -> '=' -> B:12
    yield from T.until(s, lambda q: all(not q.conduits[1].is_active(q.t + dt) for dt in (2.2, 2.5, 2.8)) and q.orbs[0].pos_at(q.t + 1.2)[0] > 14.5, 0, 0, 7.0)
    yield from run_to(s, 10.4, 1)
    yield from steer(s, 11.5, lambda q: gnd(q) and feet(q) > 13.5 and feet(q) < 15.0)   # D1 (y=14)
    yield from T.jump(s, 1, 0.35)
    yield from steer(s, 18.5, lambda q: gnd(q) and feet(q) > 10.5 and feet(q) < 12.0)   # D2 (y=11)
    yield from T.jump(s, 1, 0.30)
    yield from dash_skull(s, 23.5, 7.5, 1, 3.4, -1)   # K4
    yield from dash_skull(s, 18.5, 5.5, -1, 3.4, -1)  # K5 -> recarga dash!
    yield from steer(s, 16.0, lambda q: gnd(q) and feet(q) > 4.5 and feet(q) < 6.0)     # '=' final (y=5)
    yield from T.wait(s, 0.04)
    # Lanzarse por la salida inferior abierta B:12 (cols 11..14)
    yield from run_to(s, 13.0, -1)
    yield from steer(s, 12.8, lambda q: q.y < -0.2, 3.0)


r.solution = sol12


# =============================================================================
# SALA 13: Crisol de los Portales (56x30, T:42 -> L:27) · GEMA #8
# Maratón gigante 56x30: entrada en caída T:42 -> Fling 1 este->centro (K1..K3 + E1) -> Checkpoint -> chimenea Wall-Bounce (+ Gema #8) -> Fling 2 centro->oeste (K4..K6 + O2 + E2 + D) -> L:27
# =============================================================================
r = room("13", "Crisol de los Portales", "C", "Maratón Mixto 56×30 · Doble Fling + 6 Cráneos + E/O", 56, 30)
r.frame(top=2, right=2)
r.open_top(42)                       # entrada vertical desde arriba T:42 (cols 41..44)
r.rect(0, 27, 5, 29, "#")            # salida izquierda L:27 (y=3)
r.rect(6, 28, 53, 29, "~")           # lava continua en toda la base (48 tiles!)
# Recepción alta tras caer por T:42 (cols 39..45, fila 9 -> y=21)
r.rect(39, 9, 45, 9, "=")            # plataforma de aterrizaje segura tras caída T:42 (y=21)
r.put(42, 8, "C")                    # Checkpoint de entrada
# Fling 1 (este -> centro): pozo P1 (47..50, fila 27 -> y=3) y cañón muro este P2 (col 53, filas 11..14 -> x=53, y=15..19)
r.rect(47, 27, 50, 29, "#")
r.rect(47, 27, 50, 27, "P")          # P1 pozo este (x=47..51, y=3)
r.rect(53, 11, 53, 14, "P")          # P2 cañón oeste (x=53.0, y=15..19)
# Tramo 1 aéreo tras Fling 1: Conducto E1 + 3 Cráneos K1..K3 en línea rápida hacia santuario central!
r.add_conduit(46, 12, 46, 14, on_t=1.00, off_t=1.50, phase=0.0)
r.put(43, 14, "K")                   # K1 (43.5, 15.5)
r.put(39, 14, "K")                   # K2 (39.5, 15.5)
r.put(35, 14, "K")                   # K3 (35.5, 15.5)
# Santuario central con CHECKPOINT INTERMEDIO C (cols 24..30, fila 17 -> y=13) + chimenea vertical Wall-Bounce!
r.rect(24, 17, 30, 18, "#")
r.put(27, 16, "C")                   # Checkpoint intermedio!
r.rect(24, 7, 24, 16, "W")           # muro W izquierdo chimenea central
r.rect(30, 7, 30, 12, "W")           # muro W derecho chimenea central (deja arco filas 13..16 abierto!)
r.add_orb(25, 12, 29, 12, speed=3.2, phase=0.0)
r.rect(25, 7, 29, 7, "=")            # mirador alto central (y=23) — vista a P3 y P4!
# Desvío experto GEMA #8 (bóveda alta derecha desde mirador central, sobre pinchos y losa D)
r.rect(31, 6, 33, 6, "D")            # D gema (y=24)
r.rect(35, 7, 37, 7, "#")
r.rect(35, 6, 37, 6, "^")
r.put(35, 3, "G")                    # GEMA #8 (35.5, 26.5) en el ápice del salto sobre pinchos!
# Fling 2 (centro -> oeste): pozo P3 (20..23, fila 27 -> y=3) y cañón pared central P4 (col 24, filas 19..22, cara -X!)
r.rect(20, 27, 23, 29, "#")
r.rect(20, 27, 23, 27, "P")          # P3 pozo central-oeste (x=20..24, y=3)
r.rect(24, 19, 25, 23, "#")          # pilar soporte bajo el santuario
r.rect(24, 19, 24, 22, "P")          # P4 cañón oeste (x=24.0, y=7..11) — cara -X visible desde mirador oeste!
r.rect(19, 14, 22, 14, "=")          # mirador de tiro 2 (y=16, al oeste de P4 con vista directa a P3 y P4!)
# Tramo 2 aéreo oeste tras Fling 2: 3 Cráneos K4..K6 + Orbe O2 + Conducto E2 + losa D -> L:27!
r.put(18, 21, "K")                   # K4 (18.5, 8.5)
r.put(14, 22, "K")                   # K5 (14.5, 7.5)
r.put(10, 22, "K")                   # K6 (10.5, 7.5)
r.add_orb(16, 25, 16, 18, speed=3.8, phase=0.4)
r.add_conduit(12, 20, 12, 22, on_t=1.00, off_t=1.50, phase=0.8)
r.rect(7, 24, 8, 24, "D")            # losa D final (y=6)
r.entry = ("T", 42)
r.exit = ("L", 27)
r.portal_required = True
r.skill = "Maratón mixto 56×30: entrada T:42 → Fling 1 + K1–K3 bajo E1 → Checkpoint + chimenea Wall-Bounce con O1 → Fling 2 + K4–K6 entre O2 y E2 → D → L:27"
r.notes = [
    "Gran cámara central del Crisol (`56×30`): aterriza desde `T:42`, abre azul en `P1` y naranja en el cañón este `P2` para cruzar el primer mar de lava con `K1`–`K3`.",
    "Desde el Checkpoint central, trepa la chimenea `W` sorteando `O1` hasta el mirador superior (`fila 7`), salta al mirador oeste (`fila 14`) y ejecuta el 2.º fling (`P3`→`P4`) con `K4`–`K6` hasta `L:27`.",
    "**GEMA #8 (desvío experto):** desde el mirador alto central (`fila 7`), salta al este sobre `D`, haz dash `↗` por la gema sobre pinchos y vuelve al mirador."
]
r.time_est = 80


def sol13(s):
    # Aterriza tras caer por T:42 sobre '=' (y=21)
    yield from steer(s, 42.5, lambda q: gnd(q) and feet(q) > 20.5)
    yield from T.wait(s, 0.06)
    # Fling 1: azul P1 (48.5, 3) y naranja cañón este P2 (53.05, 17.0)
    yield from T.fire(s, "blue", 48.5, 2.95)
    yield from T.fire(s, "orange", 53.05, 17.0)
    yield from T.until(s, lambda q: all(not q.conduits[0].is_active(q.t + dt) for dt in (1.1, 1.4, 1.7)), 0, 0, 5.0)
    # Lanzarse al pozo P1 (caída de 18 tiles!)
    yield from run_to(s, 46.2, 1)
    yield from steer(s, 48.5, lambda q: q.teleports >= 1, 3.0)
    # Sale disparado hacia el oeste desde (53, 17) -> K1 -> K2 -> K3 -> santuario Checkpoint (y=13)
    yield from dash_skull(s, 43.5, 15.5, -1, 3.5, -1) # K1
    yield from dash_skull(s, 39.5, 15.5, -1, 3.5, -1) # K2
    yield from dash_skull(s, 35.5, 15.5, -1, 3.5, -1) # K3 -> recarga dash!
    yield from T.dash(s, -1, 1, -1)
    yield from steer(s, 27.0, lambda q: gnd(q) and feet(q) > 12.5)   # santuario Checkpoint (y=13)
    yield from T.wait(s, 0.06)
    # Escalar chimenea W central (cols 24..30) sorteando Orbe O1 -> mirador alto (y=23)
    yield from T.until(s, lambda q: q.orbs[0].pos_at(q.t + 0.75)[0] < 26.5, 0, 0, 5.0)
    yield from jump_at(s, 25.5, -1, 0.45)
    yield from climb(s, -1, lambda q: feet(q) > 22.6)
    yield from steer(s, 27.0, lambda q: gnd(q) and feet(q) > 22.5)   # mirador alto (y=23)
    yield from T.wait(s, 0.06)
    # Saltar al mirador de tiro 2 (19..22, y=16, al oeste de P4!)
    yield from jump_at(s, 24.4, -1, 0.30)
    yield from steer(s, 20.5, lambda q: gnd(q) and feet(q) > 15.5 and feet(q) < 17.0)  # '=' (y=16)
    yield from T.wait(s, 0.06)
    # Fling 2: azul P3 (21.5, 3) y naranja cañón oeste P4 (24.05, 9.0)
    yield from T.fire(s, "blue", 21.5, 2.95)
    yield from T.fire(s, "orange", 24.05, 9.0)
    yield from T.until(s, lambda q: all(q.orbs[1].pos_at(q.t + dt)[1] < 6.8 for dt in (1.45, 1.65, 1.85)) and all(not q.conduits[1].is_active(q.t + dt) for dt in (2.0, 2.25, 2.5)), 0, 0, 8.0)
    # Caer desde borde derecho de mirador 2 (x=23.2, directo sobre P3 y lejos de K4!) — caída de 13 tiles!
    yield from run_to(s, 23.2, 1)
    yield from T.until(s, lambda q: q.y < 14.5, 0, 0, 2.0)
    yield from steer(s, 21.5, lambda q: q.teleports >= 2, 3.0)
    # Sale disparado hacia el oeste desde (24, 9) -> K4 -> K5 -> K6 -> D -> L:27!
    yield from dash_skull(s, 18.5, 8.5, -1, 3.5, -1)  # K4
    yield from dash_skull(s, 14.5, 7.5, -1, 3.5, -1)  # K5
    yield from dash_skull(s, 10.5, 7.5, -1, 3.5, -1)  # K6 -> recarga dash!
    yield from steer(s, 7.8, lambda q: gnd(q) and feet(q) > 5.5)     # D (y=6)
    yield from T.jump(s, -1, 0.35)
    yield from land(s, -1)
    yield from run_to(s, -1.0, -1)


r.solution = sol13


# =============================================================================
# SALA 14: Corredor de la Inercia (58x26, R:23 -> T:10)
# Cierre en L de Zona C (58 tiles): Wavedash oeste -> oleada de 5 Cráneos K entre E1/E2 y O1 -> D1/D2 -> Checkpoint -> torreón oeste con Wall-Bounce + Fling vertical + K6 ante O2 -> T:10
# =============================================================================
r = room("14", "Corredor de la Inercia", "C", "Maratón en L 58t · 6 Cráneos + Wall-Bounce + Fling", 58, 26)
r.frame(top=2, left=2)
r.open_top(10)                       # salida superior oeste T:10 (cols 9..12)
r.rect(51, 23, 57, 25, "#")          # pista Wavedash entrada R:23 (y=3)
r.rect(11, 24, 50, 25, "~")          # 40 tiles de lava continua!
r.rect(2, 23, 10, 25, "#")           # base torreón oeste
# Tramo 1 horizontal (cols 22..51): oleada de 5 Cráneos K + 2 Conductos E1/E2 + Orbe O1 + D1/D2
r.put(47, 19, "K")                   # K1 (47.5, 6.5)
r.put(43, 18, "K")                   # K2 (43.5, 7.5)
r.put(39, 19, "K")                   # K3 (39.5, 6.5)
r.put(35, 18, "K")                   # K4 (35.5, 7.5)
r.put(31, 19, "K")                   # K5 (31.5, 6.5)
r.add_conduit(41, 17, 41, 19, on_t=1.00, off_t=1.60, phase=0.4)
r.add_orb(37, 22, 37, 14, speed=3.8, phase=0.0)
r.rect(26, 20, 28, 20, "D")          # D1 (y=6)
r.add_conduit(24, 17, 24, 19, on_t=1.00, off_t=1.50, phase=0.0)
r.rect(20, 19, 22, 19, "D")          # D2 (y=7)
# Santuario oeste (cols 13..18, fila 20 -> y=6)
r.rect(13, 20, 18, 21, "#")
# Torreón vertical oeste (cols 2..17, filas 2..24): Wall-Bounce + Fling vertical P1->P2 + K6 + O2 -> T:10!
r.rect(4, 23, 8, 23, "P")            # P1 pozo profundo oeste (x=4..9, y=3)
r.rect(2, 11, 2, 22, "W")            # muro W oeste para Wall-Bounce
r.rect(8, 15, 12, 15, "=")           # andamio medio (y=11)
r.rect(17, 7, 18, 17, "#")           # pared este del torreón oeste
r.rect(17, 8, 17, 16, "W")           # cara oeste escalable
r.rect(10, 10, 14, 10, "=")          # mirador alto de tiro (y=16) — POR ENCIMA de P2 (y=12)!
r.rect(13, 14, 16, 14, "P")          # P2 plataforma lanzadera vertical (x=13..17, y=12, cara +Y!)
r.put(10, 3, "K")                    # K6 (10.5, 22.5) directo bajo T:10, remate vertical inmediato!
r.add_orb(4, 5, 11, 5, speed=3.6, phase=0.0)
r.put(56, 22, "C")
r.entry = ("R", 23)
r.exit = ("T", 10)
r.portal_required = True
r.skill = "Cierre en L de Zona C (58 tiles): Wavedash + 5 Cráneos K entre E1 y O1 → D1/D2 bajo E2 → doble Wall-Bounce + Fling vertical + K6 ante O2 → T:10"
r.notes = [
    "Final maratón de Zona C: cruza 40 tiles de lava en cadena de 5 Cráneos (`K1`–`K5`) y dos losas `D` hasta la base del torreón oeste.",
    "Sube por doble Wall-Bounce al mirador alto (`fila 10`), abre azul en `P1` (`x=6.5, y=3`) y naranja en `P2` (`x=14.8, y=12`), lánzate al pozo y remata con `K6` hacia `T:10`."
]
r.time_est = 72


def sol14(s):
    # Tramo 1: Wavedash oeste + K1..K5 sorteando E1 y O1
    yield from run_to(s, 54.5, -1)
    yield from T.until(s, lambda q: (not q.conduits[0].is_active(q.t + 1.05)) and q.orbs[0].pos_at(q.t + 1.35)[1] > 9.5, 0, 0, 6.0)
    yield from wavedash(s, -1, 0.12, 0.45)
    yield from dash_skull(s, 47.5, 6.5, -1, 3.4, -1)  # K1
    yield from dash_skull(s, 43.5, 7.5, -1, 3.4, -1)  # K2
    yield from dash_skull(s, 39.5, 6.5, -1, 3.4, -1)  # K3
    yield from dash_skull(s, 35.5, 7.5, -1, 3.4, -1)  # K4
    yield from dash_skull(s, 31.5, 6.5, -1, 3.4, -1)  # K5 -> recarga dash!
    yield from T.dash(s, -1, 0, -1)
    yield from steer(s, 27.2, lambda q: gnd(q) and feet(q) > 5.5)    # D1 (y=6)
    yield from T.jump(s, -1, 0.45)
    yield from steer(s, 21.2, lambda q: gnd(q) and feet(q) > 6.5)    # D2 (y=7)
    yield from T.jump(s, -1, 0.35)
    yield from steer(s, 15.5, lambda q: gnd(q) and feet(q) > 5.5)    # santuario Checkpoint (y=6)
    yield from T.wait(s, 0.06)
    # Subir torreón oeste: salto al andamio '=' (y=11) -> Wall-Bounce en W derecho (col 17) -> mirador '=' (y=16)
    yield from jump_at(s, 13.8, -1, 0.55)
    yield from T.until(s, lambda q: q.vy <= 1.0, -1, 0, 1.5)
    yield from T.dash(s, -1, 1, -1)
    yield from steer(s, 10.5, lambda q: gnd(q) and feet(q) > 10.5)   # '=' medio (y=11)
    yield from T.wait(s, 0.04)
    yield from jump_at(s, 12.2, 1, 0.45)
    yield from T.until(s, lambda q: q.x >= 16.0, 1, 0, 1.5)
    yield from wall_bounce(s, 1, 0.06, 0.30)
    yield from steer(s, 12.0, lambda q: gnd(q) and feet(q) > 15.5)   # mirador alto (y=16)
    yield from T.wait(s, 0.06)
    # Abrir portales desde arriba (y=16.4): azul P1 (6.5, 3) y naranja P2 (14.8, 12)
    yield from T.fire(s, "blue", 6.5, 2.95)
    yield from T.fire(s, "orange", 14.8, 11.95)
    yield from T.until(s, lambda q: q.orbs[1].pos_at(q.t + 1.55)[0] < 8.0, 0, 0, 5.0)
    # Caer desde borde izquierdo del mirador (x=9.4 -> pasa izquierda de '=' en y=11!) directo a P1 (6.5, 3) — caída 13 tiles!
    yield from run_to(s, 9.4, -1)
    yield from T.until(s, lambda q: q.y < 10.5, -1, 0, 2.0)
    yield from steer(s, 6.5, lambda q: q.teleports >= 1, 3.0)
    # Emerge de P2 (14.8, 12) hacia arriba a ~22 u/s -> K6 (10.5, 22.5) -> dash ↑ hacia T:10!
    yield from T.until(s, lambda q: q.y >= 19.0, -1, 0, 2.0)
    yield from dash_skull(s, 10.5, 22.5, -1, 3.6, 0)  # K6 -> recarga dash!
    yield from T.dash(s, 0, 1, 0)                     # remate directo por T:10 (cols 9..12)!
    yield from steer(s, 10.8, lambda q: q.y > 26.2, 2.5)


r.solution = sol14
