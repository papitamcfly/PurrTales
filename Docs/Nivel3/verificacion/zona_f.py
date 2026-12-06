# -*- coding: utf-8 -*-
"""ZONA F · Salón del Trono y Rescate (Salas 37–40): Aproximación, Último Checkpoint, Boss Fight (3 Fases) y Rescate."""
from plano import room, feet
from helpers import (
    gnd, air, touching, rising_done, run_to, jump_at, land, steer,
    climb, kick_up_single, wall_bounce, wavedash, hyperdash, wait_conduit_off,
)
import tas as T


# --- SALA 37: Calzada del Trono (26x16, L:13 -> R:13) ---
r = room("37", "Calzada del Trono", "F", "Aproximación Dramática", 26, 16)
r.frame(top=2)
r.rect(0, 13, 5, 15, "#")
r.rect(6, 14, 19, 15, "~")          # abismo de lava bajo la calzada real
r.rect(11, 13, 14, 15, "#")         # pilar central de la calzada
r.rect(20, 13, 25, 15, "#")
r.put(8, 10, "K")                   # cráneo guardián
r.add_conduit(16, 10, 18, 10, on_t=1.20, off_t=1.40, phase=0.0)
r.add_orb(17, 12, 17, 7, speed=3.5, phase=0.0)
r.put(1, 12, "C")
r.entry = ("L", 13)
r.exit = ("R", 13)
r.skill = "Último puente de tensión antes del trono: cráneo guardián, conducto pulsante y orbe oscuro"
r.notes = [
    "Inicia Zona F a la cúspide de la Fortaleza: la música y el fondo parallax anuncian el Salón del Trono."
]
r.time_est = 18


def sol37(s):
    yield from jump_at(s, 4.8, 1, 0.35)
    yield from T.until(s, lambda q: q.x >= 6.8, 1, 0, 2.0)
    yield from T.dash(s, 1, 0, 1)       # K (8.5, 5.5)
    yield from steer(s, 12.8, gnd)
    yield from T.wait(s, 0.06)
    yield from T.until(s, lambda q: (not q.conduits[0].is_active(q.t + 0.40)) and q.orbs[0].y > 7.8, 0, 0, 8.0)
    yield from jump_at(s, 14.0, 1, 0.30)
    yield from T.until(s, lambda q: q.x >= 16.2, 1, 0, 2.0)
    yield from T.dash(s, 1, 0, 1)
    yield from land(s, 1)
    yield from run_to(s, 27.0, 1)


r.solution = sol37


# --- SALA 38: Antesala del Villano (22x16, L:13 -> R:13) ---
r = room("38", "Antesala del Villano", "F", "Último Checkpoint", 22, 16)
r.frame(top=2)
r.rect(0, 13, 21, 15, "#")          # pasillo solemne seguro
r.rect(7, 9, 9, 9, "=")             # galería ornamental superior
r.rect(12, 9, 14, 9, "=")
r.put(16, 12, "C")                  # último checkpoint antes del Jefe Final
r.entry = ("L", 13)
r.exit = ("R", 13)
r.skill = "Pausa dramática y último punto de guardado antes de cruzar el umbral del Jefe Final"
r.notes = [
    "Sala sin peligros letales diseñada para dar respiro emocional y asegurar respawn inmediato ante la Boss Fight (Sala 39)."
]
r.time_est = 8


def sol38(s):
    yield from run_to(s, 23.0, 1)


r.solution = sol38


# --- SALA 39: Salón del Trono · Duelo Final (36x20, L:17 -> R:17) · BOSS FIGHT ---
r = room("39", "Salón del Trono (Jefe)", "F", "Boss Fight · 3 Fases", 36, 20)
r.frame(top=2)
# Suelo de la arena con fosos de lava en los bordes (cols 3..5 y 30..32)
r.rect(0, 17, 2, 19, "#")           # umbral entrada izquierda (y=3)
r.rect(3, 18, 5, 19, "~")           # lava borde izquierdo
r.rect(6, 17, 29, 19, "#")          # gran piso de obsidiana del Salón del Trono (y=3)
r.rect(30, 18, 32, 19, "~")         # lava borde derecho
r.rect(33, 17, 35, 19, "#")         # umbral salida derecha (se desbloquea al derrotar al Villano!)
# Muros altos laterales (dejan entrada L:17 y salida R:17 abiertas en filas 13..16)
r.rect(0, 2, 1, 12, "#")
r.rect(34, 2, 35, 12, "#")
# Superficies PortalSurface (P) estratégicas en PISO, MUROS y TECHO
r.rect(9, 17, 11, 17, "P")          # P piso oeste (x=9..12, y=3)
r.rect(24, 17, 26, 17, "P")         # P piso este (x=24..27, y=3)
r.rect(1, 6, 1, 9, "P")             # P muro oeste mirando a la derecha (x=2.0, y=10..14)
r.rect(34, 6, 34, 9, "P")           # P muro este mirando a la izquierda (x=34.0, y=10..14)
r.rect(16, 2, 19, 2, "P")           # P bóveda techo central mirando hacia abajo (x=16..20, y=17)
# Plataformas tácticas OneWay (=) en dos niveles
r.rect(8, 12, 13, 12, "=")          # nivel medio oeste (y=8)
r.rect(15, 13, 20, 13, "=")         # estrado central (y=7)
r.rect(22, 12, 27, 12, "=")         # nivel medio este (y=8)
r.rect(9, 7, 12, 7, "=")            # galería alta oeste (y=13)
r.rect(23, 7, 26, 7, "=")           # galería alta este (y=13)
# Hechicera cautiva visible al fondo / arriba del trono (col 22, fila 4, despejada del portal de techo)
r.put(22, 4, "H")
# Villano (V) en su posición inicial de Fase 1 (col 27, fila 9 -> x=27.5, y=10.5)
r.put(27, 9, "V")
# 3 puntos de vulnerabilidad del Jefe (Fases 1, 2 y 3) verificados físicamente:
#   Fase 1: (27, 9)  -> (27.5, 10.5) flanco aéreo este (portal muro este + dash ←)
#   Fase 2: (17, 6)  -> (17.5, 13.5) bóveda central alta (portal techo + dash ↓)
#   Fase 3: (8, 9)   -> (8.5, 10.5)  flanco aéreo oeste (portal muro oeste + dash →)
r.boss_phases = [(27, 9), (17, 6), (8, 9)]
# Peligros del combate: Conductos de Energía (E) pulsantes y Orbes Oscuros (O)
r.add_conduit(16, 15, 18, 15, on_t=1.20, off_t=1.60, phase=0.0)   # conducto bajo central
r.add_conduit(22, 15, 24, 15, on_t=1.20, off_t=1.60, phase=1.4)   # conducto bajo este
r.add_orb(13, 10, 21, 10, speed=4.0, phase=0.0)                   # orbe barriendo el centro
r.add_orb(11, 15, 15, 15, speed=3.2, phase=0.6)                   # orbe bajo oeste
r.put(6, 16, "C")
r.entry = ("L", 17)
r.exit = ("R", 17)
r.portal_required = True
r.skill = "Jefe Final (3 fases): usar las 5 superficies PortalSurface + dash aéreo para golpear al Villano 3 veces esquivando O y E"
r.notes = [
    "Arena de 36×20 tiles con la Hechicera cautiva (`H`) suspendida en la bóveda central, fosos de lava en los bordes y 5 superficies `P`.",
    "**Fase 1 (HP 3→2):** Villano en `(27, 9)` (flanco este). Abre portal azul en piso oeste (`x=10.5`) y naranja en muro este (`x=34`), sal disparado a la izquierda y golpea con dash `←`.",
    "**Fase 2 (HP 2→1):** Villano se teletransporta (`Casteo_Portal`) a `(17, 6)` (bóveda central). Abre naranja en techo central (`x=18, y=17`) y azul en piso este (`x=25.5`), cae desde el techo y golpea con dash `↓`.",
    "**Fase 3 (HP 1→0):** Villano huye a `(8, 9)` (flanco oeste). Abre naranja en muro oeste (`x=2`) y azul en piso este (`x=25.5`), sal catapultado a la derecha y remata con dash `→` (`Derrota`).",
    "Al conectar el 3.er golpe, el Villano cae derrotado y se desbloquea el paso hacia la Sala 40 (Rescate de la Hechicera)."
]
r.time_est = 90


def sol39(s):
    # Entrar saltando el foso de lava izquierdo hacia el piso de la arena
    yield from jump_at(s, 2.2, 1, 0.35)
    yield from steer(s, 7.2, gnd)
    yield from T.wait(s, 0.06)

    # ---- FASE 1: Golpe al Villano en (27.5, 10.5) vía Portal Piso Oeste -> Muro Este + Dash ← ----
    yield from T.fire(s, "blue", 10.5, 2.95)       # piso oeste (x=10.5, y=3)
    yield from T.fire(s, "orange", 34.05, 12.0)    # muro este mirando a la izquierda (x=34, y=12)
    yield from jump_at(s, 8.8, 1, 0.45)
    yield from steer(s, 10.5, lambda q: q.teleports >= 1, 3.0)
    yield from T.until(s, lambda q: q.x <= 30.2, -1, 0, 2.0)
    yield from T.dash(s, -1, 0, -1)                # GOLPE 1 a Villano (27.5, 10.5)!
    yield from steer(s, 27.5, gnd)                 # aterriza seguro en piso este (o '=' este)
    yield from T.wait(s, 0.10)

    # Bajar al piso este limpio (si aterrizó en '=' fila 12 y=8, caminar a x=28.2 para bajar a y=3)
    if feet(s) > 5.0:
        yield from run_to(s, 28.4, 1)
        yield from land(s, 0)
    yield from T.wait(s, 0.06)

    # ---- FASE 2: Golpe al Villano en (17.5, 13.5) vía Portal Piso Este -> Techo Central + Dash ↓ ----
    yield from T.fire(s, "blue", 25.5, 2.95)       # piso este (x=25.5, y=3)
    yield from T.fire(s, "orange", 17.5, 17.05)    # techo central mirando abajo (x=17.5, y=17)
    yield from T.until(s, lambda q: q.orbs[0].x < 14.5, 0, 0, 5.0)
    yield from jump_at(s, 27.2, -1, 0.45)
    yield from steer(s, 25.5, lambda q: q.teleports >= 2, 3.0)
    yield from T.until(s, lambda q: q.y <= 15.6, 0, 0, 2.0)
    yield from T.dash(s, 0, -1, 1)                 # GOLPE 2 a Villano (17.5, 13.5)!
    yield from T.until(s, lambda q: not q.dashing, 1, 0, 1.0)
    yield from T.dash(s, 1, 0, 1)                  # usa la recarga del golpe para volar directo a '=' este (y=8)!
    yield from steer(s, 25.5, lambda q: gnd(q) and feet(q) > 7.5)
    yield from run_to(s, 28.4, 1)
    yield from land(s, 0)
    yield from T.wait(s, 0.06)

    # ---- FASE 3: Golpe final al Villano en (8.5, 10.5) vía Portal Piso Este -> Muro Oeste + Dash → ----
    yield from T.fire(s, "blue", 25.5, 2.95)       # piso este (x=25.5, y=3)
    yield from T.fire(s, "orange", 1.95, 12.0)     # muro oeste mirando a la derecha (x=2, y=12)
    yield from jump_at(s, 27.2, -1, 0.45)
    yield from steer(s, 25.5, lambda q: q.teleports >= 3, 3.0)
    yield from T.until(s, lambda q: q.x >= 5.6, 1, 0, 2.0)
    yield from T.dash(s, 1, 0, 1)                  # GOLPE 3 a Villano (8.5, 10.5) -> DERROTA!
    yield from steer(s, 10.0, gnd)                 # aterriza seguro tras victoria
    yield from T.wait(s, 0.10)

    # Cruzar la arena hacia la salida desbloqueada R:17 (saltando sobre el orbe/conductos por las plataformas '=')
    if feet(s) < 5.0:
        yield from T.jump(s, 1, 0.55)
        yield from T.until(s, lambda q: q.vy <= 1.0, 1, 0, 1.5)
        yield from T.dash(s, 0, 1, 1)
        yield from steer(s, 11.5, lambda q: gnd(q) and feet(q) > 7.5)
        yield from T.wait(s, 0.06)
    # Correr por las plataformas altas ('=' oeste -> estrado central -> '=' este -> salto final sobre lava derecha)
    yield from T.until(s, lambda q: q.orbs[0].x > 19.0, 0, 0, 4.0)
    yield from jump_at(s, 13.0, 1, 0.35)
    yield from steer(s, 18.0, lambda q: gnd(q) and feet(q) > 6.5)
    yield from T.until(s, lambda q: q.orbs[0].x < 16.0, 0, 0, 4.0)
    yield from jump_at(s, 19.6, 1, 0.40)
    yield from steer(s, 25.5, lambda q: gnd(q) and feet(q) > 7.5)
    yield from T.wait(s, 0.06)
    yield from jump_at(s, 27.0, 1, 0.45)
    yield from T.until(s, lambda q: q.x >= 30.5, 1, 0, 2.0)
    yield from T.dash(s, 1, 0, 1)                  # cruza el foso de lava derecho hacia R:17
    yield from land(s, 1)
    yield from run_to(s, 37.0, 1)


r.solution = sol39


# --- SALA 40: Cámara del Rescate (26x16, L:13 -> M) ---
r = room("40", "Cámara del Rescate", "F", "Rescate + Meta Final (M)", 26, 16)
r.frame(top=2, right=2)
r.rect(0, 13, 25, 15, "#")          # piso solemne de la cámara del rescate
r.rect(10, 12, 23, 12, "#")         # primer escalón del altar
r.rect(14, 11, 23, 11, "#")         # segundo escalón del altar
r.rect(16, 7, 20, 7, "=")           # dosel ceremonial
r.put(16, 10, "H")                  # Hechicera liberada agradeciendo al gato!
r.put(20, 10, "M")                  # Meta final del Nivel 3 y del juego
r.entry = ("L", 13)
r.exit = ("M", 0)
r.skill = "Cierre triunfal: liberar a la Hechicera y tocar el Corazón/Altar final (M)"
r.notes = [
    "Sala de cierre sin enemigos tras derrotar al Villano.",
    "La Hechicera (`H`) se muestra libre sobre el altar junto a la meta final (`M`), completando Purr-tales."
]
r.time_est = 12


def sol40(s):
    yield from jump_at(s, 8.8, 1, 0.30)
    yield from land(s, 1)
    yield from jump_at(s, 12.8, 1, 0.30)
    yield from land(s, 1)
    yield from run_to(s, 20.5, 1)


r.solution = sol40
