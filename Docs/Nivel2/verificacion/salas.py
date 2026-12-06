# -*- coding: utf-8 -*-
"""Las 20 salas del Nivel 2: La Torre (Ascenso) con sus soluciones TAS verificables."""
from plano import room, feet
import tas as T
import sim as S


# =============================================================================
# Helpers TAS reutilizables
# =============================================================================

def gnd(s):
    return T.grounded(s)


def air(s):
    return not T.grounded(s)


def touching(s):
    return s.touch_wall and not T.grounded(s)


def rising_done(s):
    return s.vy <= 0.5


def run_to(s, x, mx=1, timeout=6.0):
    if mx > 0:
        yield from T.until(s, lambda q: q.x >= x, mx, 0, timeout)
    else:
        yield from T.until(s, lambda q: q.x <= x, mx, 0, timeout)


def jump_at(s, x, mx=1, hold=0.5):
    yield from run_to(s, x, mx)
    yield from T.jump(s, mx, hold)
    yield from T.wait(s, 0.06)


def land(s, mx=None, timeout=4.0):
    yield from T.until(s, gnd, mx, 0, timeout)


def steer(s, tx, until_cond, timeout=5.0):
    t0 = s.t
    while not until_cond(s):
        if s.t - t0 > timeout:
            raise RuntimeError("timeout en steer t=%.2f pos=(%.2f,%.2f)" % (s.t, s.x, s.y))
        d = tx - s.x
        s.inp.mx = 0 if abs(d) < 0.12 else (1 if d > 0 else -1)
        s.inp.my = 0
        yield


def climb(s, first_side, stop, max_kicks=20):
    side = first_side
    for _ in range(max_kicks):
        yield from T.until(s, lambda q: touching(q) or stop(q), side, 0, 3.5)
        if stop(s):
            return
        yield from T.jump(s, -side, 0.6)
        side = -side
        yield from T.wait(s, 0.08)


def kick_up_single(s, wall_side, stop, max_kicks=12):
    for _ in range(max_kicks):
        yield from T.until(s, lambda q: touching(q) or stop(q), wall_side, 0, 3.5)
        if stop(s):
            return
        yield from T.jump(s, -wall_side, 0.6)
        yield from T.wait(s, 0.16)
        s.inp.mx = wall_side


def wall_bounce(s, wall_side, dash_delay=0.06, hold_t=0.55):
    """Dash vertical junto a una pared W seguido de jump-cancel para Wall-Bounce."""
    yield from T.dash(s, 0, 1, wall_side)
    yield from T.wait(s, dash_delay)
    yield from T.jump(s, -wall_side, hold_t)
    yield from T.wait(s, 0.04)


def wavedash(s, mx=1, jump_air_t=0.14, hold_t=0.55):
    """Salto corto → dash diagonal abajo → jump-cancel al tocar suelo (recarga dash)."""
    yield from T.jump(s, mx, 0.06)
    yield from T.wait(s, jump_air_t)
    yield from T.dash(s, mx, -1, mx)
    yield from T.until(s, lambda q: q.check_ground() or not q.dashing, mx, -1, 0.5)
    yield from T.jump(s, mx, hold_t)
    yield from T.wait(s, 0.04)


def hyperdash(s, mx=1, hold_t=0.55):
    """Desde el suelo: dash diagonal abajo + jump-cancel inmediato (impulso horizontal 25 u/s)."""
    yield from T.dash(s, mx, -1, mx)
    yield from T.jump(s, mx, hold_t)
    yield from T.wait(s, 0.04)


# =============================================================================
# ZONA A · BASE DE LA TORRE (Salas 01 - 04)
# =============================================================================

# --- SALA 01: Portón de Piedra (24x16, L:13 -> R:13) ---
r = room("01", "Portón de Piedra", "A", "Portales", 24, 16)
r.frame(top=2)
r.rect(0, 13, 23, 15, "#")
r.rect(10, 9, 13, 15, "#")          # gran portón cerrado con arco abierto arriba (filas 2..8)
r.rect(10, 8, 13, 8, "^")           # pinchos sobre el dintel del portón
r.rect(8, 12, 9, 12, "^")           # pinchos al pie del portón
r.rect(14, 12, 15, 12, "^")
r.rect(3, 13, 5, 13, "P")           # losa de portal en el suelo izquierdo
r.rect(6, 10, 8, 10, "=")           # plataforma mirador para apuntar limpiamente sobre el portón
r.rect(16, 2, 18, 2, "P")           # losa de portal en la bóveda derecha (visible por el arco)
r.put(1, 12, "@")
r.entry = ("L", 13)
r.exit = ("R", 13)
r.portal_required = True
r.skill = "Portales activos desde el inicio: apuntar por el arco del portón y caer al patio opuesto"
r.notes = [
    "El portón central bloquea el paso a pie; sube a la plataforma mirador '=' para apuntar al techo portal del patio derecho.",
    "Abre azul en el suelo izquierdo y naranja en la bóveda derecha; salta al portal azul para emerger al otro lado."
]
r.time_est = 15


def sol01(s):
    yield from jump_at(s, 4.4, 1, 0.55)
    yield from steer(s, 7.2, lambda q: gnd(q) and feet(q) > 5.5)  # sube al mirador '=' (y=6)
    yield from T.hold(s, 0, 0, 0.08)
    yield from T.fire(s, "orange", 17.5, 13.05)
    yield from T.fire(s, "blue", 4.5, 2.95)
    yield from jump_at(s, 6.4, -1, 0.15)
    yield from steer(s, 4.5, lambda q: q.teleports > 0, 3.0)
    yield from land(s, 1)
    yield from run_to(s, 25, 1)


r.solution = sol01


# --- SALA 02: Suelo Quebradizo (28x16, L:13 -> R:13) · GEMA 1 ---
r = room("02", "Suelo Quebradizo", "A", "Desmorona", 28, 16)
r.frame(top=2)
r.rect(0, 13, 5, 15, "#")
r.rect(6, 15, 22, 15, "#")
r.rect(6, 14, 22, 14, "^")
r.rect(23, 13, 27, 15, "#")
r.rect(8, 12, 10, 12, "D")          # puente desmoronable 1
r.rect(14, 11, 16, 11, "D")         # puente desmoronable 2
r.rect(20, 12, 21, 12, "D")         # puente desmoronable 3
r.rect(13, 2, 15, 3, "#")           # contrafuerte ornamental
r.rect(13, 4, 15, 4, "v")
r.put(18, 6, "G")                   # GEMA 1: sobre el abismo, exige salto + dash ↗ desde D2
r.put(1, 12, "C")
r.entry = ("L", 13)
r.exit = ("R", 13)
r.skill = "Plataformas que se desmoronan (0.50 s): ritmo continuo de saltos sobre pinchos"
r.notes = [
    "Introduce las plataformas de piedra agrietada (D): al pisarlas tiemblan 0.50 s y colapsan.",
    "GEMA 1 (ruta opcional): salta desde el borde derecho del 2.º puente D y haz dash ↗ para cogerla y caer al 3.º puente D."
]
r.time_est = 20


def sol02(s):
    yield from jump_at(s, 5.2, 1, 0.45)
    yield from steer(s, 9.2, gnd)
    yield from jump_at(s, 10.2, 1, 0.55)
    yield from steer(s, 15.2, gnd)
    yield from jump_at(s, 16.2, 1, 0.40)
    yield from steer(s, 20.6, gnd)
    yield from jump_at(s, 21.3, 1, 0.35)
    yield from land(s, 1)
    yield from run_to(s, 29, 1)


r.solution = sol02


# --- SALA 03: Primer Tiro (24x26, L:23 -> T:12) ---
r = room("03", "Primer Tiro", "A", "Ascenso / Portales", 24, 26)
r.frame(top=2, bottom=2, left=2, right=2)
r.rect(0, 19, 1, 22, ".")           # entrada por la izquierda (suelo en fila 23)
r.open_top(12)                      # salida por arriba (cols 11..14)
r.rect(2, 23, 14, 25, "#")
r.rect(15, 24, 18, 25, "P")         # pozo de entrada portal (y=2)
r.rect(19, 23, 21, 25, "#")
r.rect(12, 22, 14, 22, "^")         # pinchos antes del pozo
r.rect(6, 20, 9, 20, "=")           # andamio 1 (y=6)
r.rect(10, 17, 13, 17, "=")         # andamio 2 (y=9)
r.rect(12, 14, 15, 14, "=")         # mirador superior para disparar ambos portales (y=12)
r.rect(3, 15, 6, 15, "P")           # lanzador portal izquierdo (normal arriba, y=11)
r.rect(3, 16, 6, 16, "#")
r.rect(8, 7, 10, 7, "D")            # repisa desmoronable de remate (y=19)
r.rect(15, 2, 15, 10, "W")          # muro escalable junto a la boca de salida
r.rect(16, 2, 21, 10, "#")
r.put(2, 22, "C")
r.entry = ("L", 23)
r.exit = ("T", 12)
r.portal_required = True
r.skill = "Primer tiro vertical: fling por gravedad en portales de suelo + remate hacia salida superior"
r.notes = [
    "Sube por los andamios '=' hasta el mirador (fila 14) con línea de vista limpia hacia ambos portales.",
    "Déjate caer al portal del pozo (caída de 10 tiles) para emerger en vertical por la repisa izquierda y rematar hacia T:12."
]
r.time_est = 25


def sol03(s):
    yield from jump_at(s, 4.5, 1, 0.55)
    yield from steer(s, 7.5, gnd)       # '=' fila 20 (y=6)
    yield from jump_at(s, 8.8, 1, 0.55)
    yield from steer(s, 11.5, gnd)      # '=' fila 17 (y=9)
    yield from jump_at(s, 12.6, 1, 0.55)
    yield from steer(s, 13.8, gnd)      # '=' fila 14 (y=12)
    yield from T.hold(s, 0, 0, 0.08)
    yield from T.fire(s, "orange", 4.8, 10.95)   # P izquierdo (y=11)
    yield from T.fire(s, "blue", 17.0, 1.95)     # P pozo (y=2)
    yield from jump_at(s, 14.6, 1, 0.25)
    yield from steer(s, 17.0, lambda q: q.teleports > 0, 4.0)
    # Sale disparado hacia arriba desde (4.8, 11) con vy ~ 24 -> alcanza y ~ 20.8!
    yield from T.until(s, lambda q: feet(q) > 19.3, 1, 0, 2.5)
    yield from steer(s, 9.5, gnd)       # aterriza en D fila 7 (y=19)
    yield from jump_at(s, 10.2, 1, 0.55)
    yield from T.until(s, rising_done, 1)
    yield from T.dash(s, 1, 1, 1)
    yield from kick_up_single(s, 1, lambda q: q.y > 26.2)


r.solution = sol03


# --- SALA 04: Campanario Bajo (24x26, B:12 -> T:18) · GEMA 2 ---
r = room("04", "Campanario Bajo", "A", "Ascenso / Wall-Jump", 24, 26)
r.frame(top=2, bottom=2, left=2, right=2)
r.open_bottom_safe(12)              # entrada B:12 con '=' anti-bucle en fila 25
r.open_top(18)                      # salida T:18 (cols 17..20)
r.rect(2, 24, 10, 25, "#")
r.rect(15, 24, 21, 25, "#")
r.rect(6, 22, 8, 22, "D")           # primer escalón desmoronable
r.rect(2, 5, 2, 21, "W")            # pared izquierda de la chimenea
r.rect(8, 8, 8, 20, "W")            # pilar central escalable (hueco de 5 tiles: cols 3..7)
r.rect(9, 8, 10, 20, "#")
r.rect(8, 7, 10, 7, "^")
r.rect(3, 14, 3, 15, ">")           # pinchos alternos en chimenea
r.rect(7, 10, 7, 11, "<")
# Nicho de GEMA 2 a la derecha (tras cruzar ventana en filas 14..16 del pilar? No, mejor en la cámara derecha accesible desde arriba)
r.rect(11, 17, 14, 17, "=")         # plataforma de entrada/salida al nicho de gema
r.rect(16, 15, 19, 15, "D")         # plataforma desmoronable bajo la gema
r.rect(15, 23, 21, 23, "^")         # pinchos en el suelo derecho
r.put(19, 13, "G")                  # GEMA 2: desvío arriesgado desde la zona derecha
# Tramo superior hacia salida T:18
r.rect(5, 5, 7, 5, "=")             # salida segura de la chimenea (y=21)
r.rect(11, 6, 13, 6, "D")           # salto por desmoronable superior
r.rect(16, 6, 17, 6, "D")
r.rect(21, 2, 21, 13, "W")          # muro derecho para rematar la salida T:18
r.put(12, 24, "C")
r.entry = ("B", 12)
r.exit = ("T", 18)
r.skill = "Primera transición vertical B→T: chimenea de wall-jump con pinchos alternos y plataformas D"
r.notes = [
    "Al entrar desde abajo, el jugador atraviesa la plataforma OneWay '=' en el umbral y aterriza sin caer de vuelta.",
    "GEMA 2 (ruta opcional): desde la entrada o la zona alta, alcanza el balcón derecho sobre pinchos, coge la gema sobre D y regresa."
]
r.time_est = 30


def sol04(s):
    yield from jump_at(s, 11.4, -1, 0.55)
    yield from steer(s, 7.2, gnd)       # aterriza en D fila 22 (y=4)
    yield from jump_at(s, 6.4, -1, 0.55)
    yield from climb(s, -1, lambda q: feet(q) > 21.3)
    yield from steer(s, 6.0, gnd)       # aterriza en '=' fila 5 (y=21)
    yield from jump_at(s, 7.4, 1, 0.55)
    yield from steer(s, 12.2, gnd)      # aterriza en D fila 6 (y=20)
    yield from jump_at(s, 13.3, 1, 0.45)
    yield from steer(s, 16.8, gnd)      # aterriza en D fila 6 (y=20)
    yield from jump_at(s, 17.4, 1, 0.55)
    yield from kick_up_single(s, 1, lambda q: q.y > 26.2)


r.solution = sol04


# =============================================================================
# ZONA B · ESCALERA DE PIEDRA (Salas 05 - 08)
# =============================================================================

# --- SALA 05: Guardia de Hierro (28x16, B:4 -> R:13) ---
r = room("05", "Guardia de Hierro", "B", "Combate / Armaduras", 28, 16)
r.frame(top=2, left=2)
r.open_bottom_safe(4)               # entrada B:4 (cols 3..6)
r.rect(0, 14, 2, 15, "#")
r.rect(7, 13, 14, 15, "#")          # primera galería con Armadura 1
r.rect(15, 15, 23, 15, "#")
r.rect(15, 14, 23, 14, "^")         # foso de pinchos
r.rect(18, 12, 20, 12, "#")         # pilar elevado con Armadura 2
r.rect(24, 13, 27, 15, "#")         # salida R:13
r.put(10, 12, "A")                  # Armadura 1
r.put(19, 11, "A")                  # Armadura 2
r.put(4, 14, "C")
r.entry = ("B", 4)
r.exit = ("R", 13)
r.skill = "Armadura Animada (A): atravesarla con dash la derrota y recarga el dash en el aire"
r.notes = [
    "Introduce la Armadura Animada: patrulla horizontalmente su cornisa y mata al contacto sin dash.",
    "Atravesar la 2.ª armadura con dash en el aire recarga el dash al instante para cruzar el resto del foso."
]
r.time_est = 20


def sol05(s):
    yield from jump_at(s, 5.6, 1, 0.5)
    yield from land(s, 1)
    # Acercarse a Armadura 1 y atravesarla con dash
    yield from T.until(s, lambda q: any(a.alive and abs(a.x - q.x) < 2.6 for a in q.armors), 1, 0, 4.0)
    yield from T.dash(s, 1, 0, 0)
    yield from T.until(s, lambda q: not q.dashing and gnd(q), 0, 0, 2.0)
    # Saltar al borde del foso y atravesar Armadura 2 con dash (recarga el dash en vuelo)
    yield from jump_at(s, 14.4, 1, 0.08)
    yield from T.until(s, lambda q: q.x >= 16.5, 1, 0, 2.0)
    yield from T.dash(s, 1, 0, 1)
    yield from T.wait(s, 0.18)
    yield from T.dash(s, 1, 0, 1)
    yield from land(s, 1)
    yield from run_to(s, 29, 1)


r.solution = sol05


# --- SALA 06: Galería del Foso (32x16, L:13 -> R:13) · GEMA 3 ---
r = room("06", "Galería del Foso", "B", "Armaduras + Desmorona", 32, 16)
r.frame(top=2)
r.rect(0, 13, 4, 15, "#")
r.rect(5, 15, 26, 15, "#")
r.rect(5, 14, 26, 14, "^")
r.rect(27, 13, 31, 15, "#")
r.rect(7, 12, 9, 12, "D")           # plataforma D1
r.rect(12, 12, 15, 12, "#")         # isla con Armadura 1
r.rect(18, 11, 20, 11, "D")         # plataforma D2
r.rect(23, 12, 25, 12, "#")         # isla con Armadura 2
r.put(13, 11, "A")
r.put(24, 11, "A")
r.put(16, 6, "G")                   # GEMA 3: sobre el hueco entre isla 1 y D2
r.put(1, 12, "C")
r.entry = ("L", 13)
r.exit = ("R", 13)
r.skill = "Encadenar plataformas D con recarga de dash al derrotar Armaduras en vuelo"
r.notes = [
    "Alterna puentes que se desmoronan y caballeros patrullando sobre un foso continuo de pinchos.",
    "GEMA 3 (ruta opcional): derrota la 1.ª armadura para recargar el dash, salta y haz dash ↗ por la gema cayendo sobre D2."
]
r.time_est = 25


def sol06(s):
    yield from jump_at(s, 4.3, 1, 0.45)
    yield from steer(s, 8.5, gnd)       # D1 (y=4)
    yield from jump_at(s, 9.4, 1, 0.04) # salto raso al nivel de Armadura 1
    yield from T.until(s, lambda q: q.x >= 11.1, 1, 0, 2.0)
    yield from T.dash(s, 1, 0, 1)       # mata Armadura 1 y recarga dash
    yield from T.wait(s, 0.16)
    yield from T.dash(s, 1, 1, 1)       # usa el dash recargado para subir a D2
    yield from steer(s, 19.2, gnd)      # aterriza en D2 (y=5)
    yield from run_to(s, 21.1, 1)       # cae hacia isla 2 al nivel de Armadura 2
    yield from T.until(s, lambda q: q.x >= 21.8, 1, 0, 2.0)
    yield from T.dash(s, 1, 0, 1)       # mata Armadura 2 y recarga dash
    yield from T.wait(s, 0.18)
    yield from T.dash(s, 1, 0, 1)
    yield from land(s, 1)
    yield from run_to(s, 33, 1)


r.solution = sol06


# --- SALA 07: Pozo de Rebote (24x28, L:25 -> T:12) ---
r = room("07", "Pozo de Rebote", "B", "Ascenso / Wall-Bounce", 24, 28)
r.frame(top=2, bottom=2, left=2, right=2)
r.rect(0, 21, 1, 24, ".")           # entrada L:25
r.open_top(12)                      # salida T:12 (cols 11..14)
r.rect(2, 25, 21, 27, "#")
r.rect(11, 24, 21, 24, "^")
# Tramo 1: pared W a la derecha (col 9, filas 17..23) -> wall-bounce hacia repisa izquierda fila 18
r.rect(9, 17, 9, 23, "W")
r.rect(10, 17, 11, 23, "#")
r.rect(9, 16, 11, 16, "^")
r.rect(2, 18, 5, 18, "#")           # repisa intermedia 1 (y=10)
# Tramo 2: pared W izquierda (col 2, filas 9..17) -> wall-bounce hacia repisa central D fila 12
r.rect(2, 9, 2, 17, "W")
r.rect(8, 12, 11, 12, "D")          # plataforma intermedia 2 (y=16)
# Tramo 3: pared W derecha (col 15, filas 6..12) -> wall-bounce hacia repisa superior '=' fila 6
r.rect(15, 6, 15, 12, "W")
r.rect(16, 6, 21, 12, "#")
r.rect(15, 5, 21, 5, "^")
r.rect(9, 6, 12, 6, "=")            # plataforma de lanzamiento a salida (y=22)
r.rect(15, 2, 15, 4, "W")           # remate final junto a la boca T:12
r.put(2, 24, "C")
r.entry = ("L", 25)
r.exit = ("T", 12)
r.skill = "Wall-Bounce en cadena: dash vertical junto a muro W + salto para ganar gran altura"
r.notes = [
    "Cada bloque vertical exige un Wall-Bounce (dash ↑ pegado a W + salto) para alcanzar la repisa superior.",
    "Si inicias el dash en el aire (≥0.05 s), el Wall-Bounce recarga el dash automáticamente."
]
r.time_est = 30


def sol07(s):
    # Tramo 1: pegarse a pared W (col 9, x=8.6) y hacer Wall-Bounce hacia repisa izquierda (fila 18, y=10)
    yield from jump_at(s, 7.6, 1, 0.35)
    yield from T.until(s, touching, 1, 0, 1.5)
    yield from wall_bounce(s, 1, 0.08, 0.55)
    yield from steer(s, 4.0, gnd)
    # Tramo 2: acercarse a pared W izquierda (col 2, x=3.4) y Wall-Bounce hacia D central (fila 12, y=16)
    yield from jump_at(s, 3.8, -1, 0.25)
    yield from T.until(s, touching, -1, 0, 1.5)
    yield from wall_bounce(s, -1, 0.08, 0.55)
    yield from steer(s, 9.5, gnd)
    # Tramo 3: saltar hacia pared W derecha (col 15, x=14.6) y Wall-Bounce hacia '=' fila 6 (y=22)
    yield from jump_at(s, 11.3, 1, 0.45)
    yield from T.until(s, touching, 1, 0, 2.0)
    yield from wall_bounce(s, 1, 0.08, 0.55)
    yield from steer(s, 11.0, gnd)
    # Salida T:12: salto + dash ↑ por la boca
    yield from jump_at(s, 12.2, 1, 0.55)
    yield from T.until(s, rising_done, 0)
    yield from T.dash(s, 0, 1, 0)
    yield from T.until(s, lambda q: q.y > 28.2, 0, 0, 2.0)


r.solution = sol07


# --- SALA 08: Escalera Rota (24x30, B:12 -> T:6) · GEMA 4 ---
r = room("08", "Escalera Rota", "B", "Ascenso / Portales + Armadura", 24, 30)
r.frame(top=2, bottom=1, left=2, right=2)
r.open_bottom_safe(12, floor_depth=1)  # entrada B:12 (cols 11..14) a ras del suelo fila 29
r.open_top(6)                       # salida T:6 (cols 5..8)
# Escalera desmoronable inferior (pasos de 3 tiles verticales desde y=1 -> y=4 -> y=7 -> y=10 -> y=13)
r.rect(7, 26, 9, 26, "D")           # y=4
r.rect(2, 23, 4, 23, "D")           # y=7
r.rect(7, 20, 9, 20, "D")           # y=10
# Puente central con Armadura (fila 17, y=13)
r.rect(11, 17, 16, 17, "#")
r.put(13, 16, "A")
# Pozo portal derecho (fila 29, y=1) -> caída desde puente (y=13 -> caída de 12 tiles!)
r.rect(17, 29, 20, 29, "P")
# Lanzador portal en repisa izquierda (fila 18, y=12, sin bloque debajo -> vista directa y sin golpe de cabeza)
r.rect(2, 18, 5, 18, "P")           # y=12
# Repisa superior hacia T:6 (y=21) y zona de GEMA 4
r.rect(8, 9, 11, 9, "=")            # plataforma de recepción tras el fling (y=21)
r.rect(5, 5, 8, 5, "=")             # repisa bajo la boca de salida (y=25)
r.rect(15, 9, 17, 9, "D")           # plataforma de apoyo para volver tras GEMA 4
r.rect(21, 3, 21, 13, "W")          # pared escalable derecha
r.put(19, 6, "G")                   # GEMA 4: desvío aéreo a la derecha del fling
r.put(12, 28, "C")
r.entry = ("B", 12)
r.exit = ("T", 6)
r.portal_required = True
r.skill = "Combinación de escalera D, Armadura en el puente y fling vertical de portales hacia T:6"
r.notes = [
    "Sube las escaleras que se desmoronan hasta el puente central (fila 17), atraviesa la Armadura y abre portales en la repisa izquierda y el pozo derecho.",
    "GEMA 4 (ruta opcional): desde la plataforma '=' (fila 9) o el pico del fling, alcanza la gema derecha con dash ↗ y regresa usando la plataforma D."
]
r.time_est = 35


def sol08(s):
    yield from jump_at(s, 12.1, -1, 0.55)
    yield from steer(s, 8.2, lambda q: gnd(q) and feet(q) > 3.5 and q.x < 9.5)   # D fila 26 (y=4)
    yield from jump_at(s, 7.2, -1, 0.55)
    yield from steer(s, 3.8, lambda q: gnd(q) and feet(q) > 6.5 and q.x < 4.5)   # D fila 23 (y=7)
    yield from jump_at(s, 4.6, 1, 0.55)
    yield from steer(s, 8.2, lambda q: gnd(q) and feet(q) > 9.5 and q.x > 7.3)   # D fila 20 (y=10)
    yield from jump_at(s, 9.2, 1, 0.55)
    yield from steer(s, 11.8, lambda q: gnd(q) and feet(q) > 12.5)               # puente central fila 17 (y=13)
    # Disparar naranja al lanzador izquierdo (3.8, 11.95) y cruzar Armadura con dash
    yield from T.hold(s, 0, 0, 0.06)
    yield from T.fire(s, "orange", 3.8, 11.95)
    yield from T.until(s, lambda q: any(a.alive and abs(a.x - q.x) < 2.2 for a in q.armors), 1, 0, 4.0)
    yield from T.dash(s, 1, 0, 1)       # mata Armadura
    yield from T.wait(s, 0.16)
    yield from steer(s, 15.8, gnd)
    yield from jump_at(s, 16.5, 1, 0.25)
    yield from T.until(s, lambda q: q.x >= 17.8, 1, 0, 2.0)
    yield from T.fire(s, "blue", 19.0, 0.95)
    yield from steer(s, 19.0, lambda q: q.teleports > 0, 4.0)
    # Fling hacia arriba desde (3.8, 12) -> alcanza y ~ 21.8!
    yield from T.until(s, lambda q: feet(q) > 21.2, 1, 0, 2.5)
    yield from steer(s, 9.5, gnd)       # aterriza en '=' fila 9 (y=21)
    yield from jump_at(s, 8.6, -1, 0.55)
    yield from T.until(s, rising_done, -1)
    yield from T.dash(s, -1, 1, -1)
    yield from steer(s, 6.8, gnd)       # aterriza en '=' fila 5 (y=25)
    yield from jump_at(s, 6.8, 0, 0.55)
    yield from T.until(s, rising_done, 0)
    yield from T.dash(s, 0, 1, 0)
    yield from T.until(s, lambda q: q.y > 30.2, 0, 0, 2.0)


r.solution = sol08


# =============================================================================
# ZONA C · ALMENAS DEL VIENTO (Salas 09 - 12)
# =============================================================================

# --- SALA 09: Puente de las Almenas (36x16, B:31 -> L:13) · GEMA 5 ---
r = room("09", "Puente de las Almenas", "C", "Velocidad / Wavedash", 36, 16)
r.frame(top=2, right=2)
r.open_bottom_safe(31, floor_depth=1)   # entrada B:31 (cols 30..33)
r.rect(34, 15, 35, 15, "#")
r.rect(23, 13, 29, 15, "#")             # pista de despegue para Wavedash hacia la izquierda
r.rect(6, 15, 22, 15, "#")
r.rect(6, 14, 22, 14, "^")              # gran foso almenado de 17 tiles (solo con Wavedash / cadena)
r.rect(10, 12, 12, 12, "D")             # puente quebradizo intermedio (y=4)
r.rect(0, 13, 5, 15, "#")               # salida L:13
r.rect(14, 2, 17, 4, "#")               # arco superior de las almenas
r.rect(14, 5, 17, 5, "v")
r.put(16, 8, "G")                       # GEMA 5: suspendida bajo el arco, en plena trayectoria de Wavedash
r.put(31, 14, "C")
r.entry = ("B", 31)
r.exit = ("L", 13)
r.skill = "Wavedash hacia la izquierda (25 u/s + recarga de dash) sobre un foso almenado"
r.notes = [
    "Giro arquitectónico: la torre se cruza hacia la izquierda por un puente exterior expuesto al viento.",
    "Un Wavedash desde la pista derecha lanza al gato a 25 u/s sobre el abismo con el dash recargado.",
    "GEMA 5 (ruta opcional): usa el dash recargado tras el Wavedash en diagonal ↖ para recogerla bajo el arco y caer sobre D."
]
r.time_est = 25


def sol09(s):
    yield from jump_at(s, 31.0, -1, 0.55)
    yield from steer(s, 28.0, lambda q: gnd(q) and feet(q) > 2.5)
    yield from run_to(s, 27.2, -1)
    yield from wavedash(s, -1, 0.14, 0.55)   # Wavedash izquierdo -> vx = -25, recarga dash!
    yield from T.until(s, lambda q: q.x <= 15.5, -1, 0, 2.0)
    yield from steer(s, 11.5, lambda q: gnd(q) and feet(q) > 3.5)  # aterriza en D (cols 10..12, y=4)
    yield from jump_at(s, 10.3, -1, 0.5)
    yield from land(s, -1)
    yield from run_to(s, -1.0, -1)


r.solution = sol09


# --- SALA 10: Pasarela del Centinela (32x16, R:13 -> L:13) ---
r = room("10", "Pasarela del Centinela", "C", "Armaduras + Velocidad", 32, 16)
r.frame(top=2)
r.rect(27, 13, 31, 15, "#")             # entrada R:13
r.rect(5, 15, 26, 15, "#")
r.rect(5, 14, 26, 14, "^")
r.rect(0, 13, 4, 15, "#")               # salida L:13
r.rect(21, 12, 24, 12, "#")             # pilar 1 con Armadura 1
r.rect(15, 11, 17, 11, "D")             # losa desmoronable central
r.rect(9, 12, 12, 12, "#")              # pilar 2 con Armadura 2
r.put(22, 11, "A")
r.put(10, 11, "A")
r.put(30, 12, "C")
r.entry = ("R", 13)
r.exit = ("L", 13)
r.skill = "Cadena aérea hacia la izquierda: derrotar dos Armaduras en vuelo alternando plataforma D"
r.notes = [
    "Puente exterior custodiado por dos Armaduras sobre pinchos de hierro.",
    "Atraviesa la 1.ª armadura con dash ← para recargar, remata a la losa D y repite sobre la 2.ª armadura."
]
r.time_est = 25


def sol10(s):
    yield from jump_at(s, 27.6, -1, 0.14)
    yield from T.until(s, lambda q: q.x <= 25.5, -1, 0, 2.0)
    yield from T.dash(s, -1, 0, -1)         # mata Armadura 1 y recarga dash
    yield from T.wait(s, 0.16)
    yield from T.dash(s, -1, 1, -1)         # sube hacia D central
    yield from steer(s, 16.0, gnd)          # D fila 11 (y=5)
    yield from run_to(s, 14.5, -1)          # cae raso hacia Armadura 2
    yield from T.until(s, lambda q: q.x <= 13.6, -1, 0, 2.0)
    yield from T.dash(s, -1, 0, -1)         # mata Armadura 2 y recarga dash
    yield from T.wait(s, 0.16)
    yield from T.dash(s, -1, 0, -1)
    yield from land(s, -1)
    yield from run_to(s, -1.0, -1)


r.solution = sol10


# --- SALA 11: Torreón Oeste (24x30, R:27 -> T:12) ---
r = room("11", "Torreón Oeste", "C", "Ascenso / Portales en Cadena", 24, 30)
r.frame(top=2, bottom=1, left=2, right=2)
r.rect(22, 23, 23, 26, ".")             # entrada R:27 (y=3)
r.open_top(12)                          # salida T:12 (cols 11..14)
r.rect(16, 27, 23, 29, "#")             # entrada derecha (y=3)
r.rect(3, 29, 6, 29, "P")               # pozo portal único abajo izquierda (y=1)
r.rect(7, 28, 15, 28, "^")              # pinchos centrales abajo
# Andamios de subida al 1.er mirador (y=9)
r.rect(13, 24, 16, 24, "=")             # y=6
r.rect(9, 21, 12, 21, "=")              # y=9
# Lanzador 1 derecho (y=8, tiro vertical libre hasta arriba!)
r.rect(18, 22, 21, 22, "P")             # y=8 (normal arriba)
# Balcón intermedio (y=17) -> recepción del 1.er fling y base del 2.º
r.rect(11, 13, 16, 13, "#")             # y=17
# Lanzador 2 desplazado a la izquierda (cols 7..10, fila 14, y=16 -> sin estorbar el 1.er tiro!)
r.rect(7, 14, 10, 14, "P")              # y=16 (normal arriba)
# Remate superior hacia T:12
r.rect(10, 5, 13, 5, "D")               # plataforma desmoronable a y=25
r.put(21, 26, "C")
r.entry = ("R", 27)
r.exit = ("T", 12)
r.portal_required = True
r.skill = "Doble fling vertical reutilizando el mismo pozo (recolocar portal naranja más arriba)"
r.notes = [
    "Sala de 30 tiles de altura ideal para usar la Vista Táctica (Tab) y planear ambos lanzamientos.",
    "1.º lanza azul al pozo inferior y naranja a la losa baja derecha (fila 22) para alcanzar el balcón central (fila 13).",
    "2.º recoloca solo el portal naranja en la losa alta izquierda (fila 14) y vuelve a lanzarte al mismo pozo azul para volar hasta la cima."
]
r.time_est = 35


def sol11(s):
    # Subir al mirador (fila 21, y=9)
    yield from jump_at(s, 17.2, -1, 0.55)
    yield from steer(s, 14.5, lambda q: gnd(q) and feet(q) > 5.5)
    yield from jump_at(s, 13.4, -1, 0.55)
    yield from steer(s, 10.5, lambda q: gnd(q) and feet(q) > 8.5)
    # 1.er fling: azul en pozo (4.8, 0.95), naranja en losa 1 (19.5, 7.95)
    yield from T.hold(s, 0, 0, 0.06)
    yield from T.fire(s, "blue", 4.8, 0.95)
    yield from T.fire(s, "orange", 19.5, 7.95)
    yield from jump_at(s, 9.2, -1, 0.35)
    yield from steer(s, 4.8, lambda q: q.teleports > 0, 4.0)
    # Emerge en (19.5, 8) con vy ~ 24.9 -> sube hasta y ~ 18.5!
    yield from T.until(s, lambda q: feet(q) > 17.2, -1, 0, 2.5)
    yield from steer(s, 14.0, lambda q: gnd(q) and feet(q) > 16.5)
    # 2.º fling: acercarse al borde izquierdo del balcón para vista directa, recolocar naranja en losa 2 (8.8, 15.95)
    yield from steer(s, 11.4, lambda q: gnd(q) and abs(q.x - 11.4) < 0.25)
    yield from T.hold(s, 0, 0, 0.06)
    yield from T.fire(s, "orange", 8.8, 15.95)
    yield from jump_at(s, 11.2, -1, 0.25)
    yield from steer(s, 4.8, lambda q: q.teleports > 1, 4.5)
    # Emerge en (8.8, 16) con vy ~ 24.9 -> subir recto (mx=0) antes de cruzar sobre D (y=25)!
    yield from T.until(s, lambda q: feet(q) > 25.1, 0, 0, 2.5)
    yield from steer(s, 12.0, lambda q: gnd(q) and feet(q) > 24.5)
    yield from jump_at(s, 12.2, 0, 0.55)
    yield from T.until(s, rising_done, 0)
    yield from T.dash(s, 0, 1, 0)
    yield from T.until(s, lambda q: q.y > 30.2, 0, 0, 2.0)


r.solution = sol11


# --- SALA 12: Atalaya del Viento (24x28, B:12 -> T:18) · GEMA 6 ---
r = room("12", "Atalaya del Viento", "C", "Ascenso / Wall-Bounce + Armadura", 24, 28)
r.frame(top=2, bottom=1, left=2, right=2)
r.open_bottom_safe(12, floor_depth=1)   # entrada B:12 (cols 11..14)
r.open_top(18)                          # salida T:18 (cols 17..20)
# Tramo 1: pilar W central-izquierdo (col 8, filas 19..25)
r.rect(8, 20, 8, 25, "W")
r.rect(7, 20, 7, 25, "#")
r.rect(7, 19, 8, 19, "^")
r.rect(15, 22, 18, 22, "D")             # escalón D derecho (y=6)
r.rect(21, 15, 21, 22, "W")             # muro W derecho para Wall-Bounce hacia balcón central
# Balcón central con Armadura (fila 14, y=14)
r.rect(8, 14, 16, 14, "#")
r.put(10, 13, "A")                      # inicia en el lado izquierdo del balcón
# Nicho de GEMA 6 a la izquierda (accesible con dash desde balcón tras matar Armadura)
r.rect(2, 6, 2, 15, "W")                # muro W izquierdo para volver
r.rect(3, 12, 5, 12, "D")               # apoyo desmoronable del nicho de gema (y=16)
r.put(4, 9, "G")                        # GEMA 6
# Tramo superior hacia salida T:18
r.rect(18, 11, 20, 11, "D")             # plataforma D derecha (y=17)
r.rect(21, 2, 21, 11, "W")              # muro W de remate junto a la salida T:18
r.rect(14, 5, 16, 5, "=")               # plataforma de lanzamiento (y=23)
r.put(12, 26, "C")
r.entry = ("B", 12)
r.exit = ("T", 18)
r.skill = "Wall-Bounce + derrota de Armadura en altura + plataforma D hacia la cima del torreón"
r.notes = [
    "Rebota en el muro W derecho para subir al balcón central, derrota a la Armadura con dash y encadena un 2.º Wall-Bounce.",
    "GEMA 6 (ruta opcional): tras derrotar la Armadura (dash recargado), salta al nicho izquierdo D, coge la gema con dash ↑ y vuelve por el muro W."
]
r.time_est = 30


def sol12(s):
    # Subir a D derecha (fila 22, y=6) mediante salto + dash ↗
    yield from jump_at(s, 13.8, 1, 0.55)
    yield from T.until(s, rising_done, 1)
    yield from T.dash(s, 1, 1, 1)
    yield from steer(s, 17.0, lambda q: gnd(q) and feet(q) > 5.5)
    # Wall-Bounce en muro W derecho (col 21) -> balcón central (fila 14, y=14)
    yield from jump_at(s, 18.4, 1, 0.45)
    yield from T.until(s, touching, 1, 0, 2.0)
    yield from wall_bounce(s, 1, 0.08, 0.55)
    yield from T.until(s, lambda q: q.x <= 17.6 and feet(q) <= 15.2, -1, 0, 2.0)
    yield from T.dash(s, -1, 0, -1)         # mata Armadura en vuelo con el dash recargado por Wall-Bounce!
    yield from T.until(s, lambda q: not q.dashing and gnd(q), 0, 0, 2.0)
    # Saltar a D derecha (fila 11, y=17)
    yield from jump_at(s, 15.8, 1, 0.55)
    yield from steer(s, 19.2, lambda q: gnd(q) and feet(q) > 16.5)
    # Wall-Bounce en muro W derecho (col 21) hacia '=' fila 5 (y=23)
    yield from jump_at(s, 20.1, 1, 0.35)
    yield from T.until(s, touching, 1, 0, 1.5)
    yield from wall_bounce(s, 1, 0.08, 0.55)
    yield from steer(s, 15.5, lambda q: gnd(q) and feet(q) > 22.5)
    # Salida T:18
    yield from jump_at(s, 16.4, 1, 0.55)
    yield from T.until(s, rising_done, 1)
    yield from T.dash(s, 1, 1, 1)
    yield from T.until(s, lambda q: q.y > 28.2, 0, 0, 2.0)


r.solution = sol12


# =============================================================================
# ZONA D · AGUJA ARCANA (Salas 13 - 16)
# =============================================================================

# --- SALA 13: Puente Arcano (34x18, B:4 -> R:15) ---
r = room("13", "Puente Arcano", "D", "Portales / Fling Horizontal", 34, 18)
r.frame(top=2, left=2)
r.open_bottom_safe(4, floor_depth=1)    # entrada B:4 (cols 3..6)
r.rect(0, 17, 2, 17, "#")
r.rect(7, 17, 9, 17, "#")
# Andamios de subida al mirador izquierdo (y=10)
r.rect(6, 14, 8, 14, "=")               # y=4
r.rect(3, 11, 5, 11, "=")               # y=7
r.rect(6, 8, 9, 8, "=")                 # y=10
# Pozo portal en suelo (fila 17, y=1) -> caída de 9 tiles (vy ~ 24!)
r.rect(10, 17, 13, 17, "P")
# Pared portal en muro izquierdo alto (col 2, filas 3..6, normal (1,0) -> y=12..15!)
r.rect(2, 3, 2, 6, "P")
r.rect(14, 17, 26, 17, "#")
r.rect(14, 16, 26, 16, "^")             # abismo de 13 tiles de pinchos de hierro
r.rect(17, 13, 20, 13, "D")             # piedra intermedia de apoyo tras el fling (y=5)
r.rect(27, 15, 33, 17, "#")             # salida R:15 (y=3)
r.put(4, 16, "C")
r.entry = ("B", 4)
r.exit = ("R", 15)
r.portal_required = True
r.skill = "Fling horizontal de gran velocidad (caída vertical → disparo horizontal a 24 u/s)"
r.notes = [
    "Sube por los andamios '=', coloca naranja en el muro izquierdo alto (col 2) y azul en el pozo inferior (fila 17).",
    "Al caer al pozo azul emerges horizontalmente desde el muro izquierdo a 24 u/s, aterrizando en la piedra D antes de rematar a la salida."
]
r.time_est = 25


def sol13(s):
    yield from jump_at(s, 5.2, 1, 0.55)
    yield from steer(s, 7.2, lambda q: gnd(q) and feet(q) > 3.5)
    yield from jump_at(s, 6.2, -1, 0.55)
    yield from steer(s, 4.2, lambda q: gnd(q) and feet(q) > 6.5)
    yield from jump_at(s, 5.2, 1, 0.55)
    yield from steer(s, 7.8, lambda q: gnd(q) and feet(q) > 9.5)
    yield from T.hold(s, 0, 0, 0.06)
    yield from T.fire(s, "orange", 2.95, 13.5)    # muro P izquierdo alto (normal +1,0)
    yield from T.fire(s, "blue", 11.8, 0.95)      # pozo P inferior (normal 0,+1)
    yield from jump_at(s, 9.2, 1, 0.25)
    yield from steer(s, 11.8, lambda q: q.teleports > 0, 4.0)
    # Sale disparado hacia la derecha desde (3, 13.5) a vx = +24.9 -> cae sobre D (cols 17..20, y=5)!
    yield from T.until(s, lambda q: q.x >= 16.5, 1, 0, 2.5)
    yield from T.dash(s, 1, 0, 1)
    yield from land(s, 1)
    yield from run_to(s, 35.0, 1)


r.solution = sol13


# --- SALA 14: Corredor del Relámpago (36x16, L:13 -> R:13) · GEMA 7 ---
r = room("14", "Corredor del Relámpago", "D", "Wavedash + Armaduras", 36, 16)
r.frame(top=2)
r.rect(0, 13, 7, 15, "#")               # pista de Wavedash derecha
r.rect(8, 15, 29, 15, "#")
r.rect(8, 14, 29, 14, "^")
r.rect(30, 13, 35, 15, "#")             # salida R:13
r.rect(14, 12, 17, 12, "#")             # isla 1 con Armadura 1
r.rect(20, 11, 22, 11, "D")             # plataforma D central
r.rect(25, 12, 28, 12, "#")             # isla 2 con Armadura 2
r.put(15, 11, "A")
r.put(26, 11, "A")
r.put(21, 5, "G")                       # GEMA 7: ventana alta sobre D (exige salto + dash ↗)
r.put(1, 12, "C")
r.entry = ("L", 13)
r.exit = ("R", 13)
r.skill = "Wavedash derecho + cadena de Armaduras + plataforma D a máxima velocidad"
r.notes = [
    "Ejecuta un Wavedash en la pista inicial para volar directamente hacia la 1.ª Armadura con el dash listo.",
    "GEMA 7 (ruta opcional): derrota la 1.ª Armadura, usa el dash recargado en diagonal ↗ para coger la gema sobre D antes de encadenar la 2.ª Armadura."
]
r.time_est = 25


def sol14(s):
    yield from run_to(s, 3.2, 1)
    yield from wavedash(s, 1, 0.14, 0.45)   # Wavedash derecho (vx = +25, recarga dash)
    yield from T.until(s, lambda q: q.x >= 13.0 and feet(q) <= 5.5, 1, 0, 2.0)
    yield from T.dash(s, 1, 0, 1)           # mata Armadura 1 y recarga dash
    yield from T.wait(s, 0.16)
    yield from T.dash(s, 1, 1, 1)           # dash recargado hacia D (cols 20..22, y=5)
    yield from steer(s, 21.2, gnd)          # aterriza en D (fila 11, y=5)
    yield from run_to(s, 23.0, 1)           # cae raso hacia Armadura 2
    yield from T.until(s, lambda q: q.x >= 24.4, 1, 0, 2.0)
    yield from T.dash(s, 1, 0, 1)           # mata Armadura 2 y recarga dash
    yield from T.wait(s, 0.16)
    yield from T.dash(s, 1, 0, 1)
    yield from land(s, 1)
    yield from run_to(s, 37.0, 1)


r.solution = sol14


# --- SALA 15: Chimenea de Portales (24x32, L:29 -> T:12) ---
r = room("15", "Chimenea de Portales", "D", "Ascenso / Doble Fling", 24, 32)
r.frame(top=2, bottom=1, left=2, right=2)
r.rect(0, 25, 1, 28, ".")               # entrada L:29 (y=3)
r.open_top(12)                          # salida T:12 (cols 11..14)
r.rect(2, 29, 14, 31, "#")              # suelo izquierdo (y=3)
r.rect(16, 31, 19, 31, "P")             # pozo azul abajo derecha (y=1)
r.rect(12, 28, 14, 28, "^")
# Andamios de subida al 1.er mirador (y=9)
r.rect(6, 26, 9, 26, "=")               # y=6
r.rect(10, 23, 13, 23, "=")             # y=9
# Lanzador 1 izquierdo (cols 2..5, fila 24, y=8 -> tiro vertical totalmente despejado!)
r.rect(2, 24, 5, 24, "P")
# Terraza central de recepción (y=18)
r.rect(11, 14, 16, 14, "#")
# Lanzador 2 desplazado (cols 7..10, fila 15, y=17 -> vista directa desde terraza y sin tapar tiro 1!)
r.rect(7, 15, 10, 15, "P")
# Plataforma de remate superior (y=26) y salida T:12
r.rect(10, 6, 13, 6, "D")
r.put(2, 28, "C")
r.entry = ("L", 29)
r.exit = ("T", 12)
r.portal_required = True
r.skill = "Chimenea de 32 tiles (Vista Táctica Tab): dos flings verticales encadenados al techo"
r.notes = [
    "La chimenea más alta de la Aguja Arcana: usa la Vista Táctica (Tab) para ubicar las dos losas de lanzamiento.",
    "Sube al mirador, abre azul en el pozo derecho y naranja en la losa baja (fila 24), llega a la terraza central y repite subiendo naranja a la fila 15."
]
r.time_est = 35


def sol15(s):
    yield from jump_at(s, 4.6, 1, 0.55)
    yield from steer(s, 7.5, lambda q: gnd(q) and feet(q) > 5.5)
    yield from jump_at(s, 8.8, 1, 0.55)
    yield from steer(s, 11.5, lambda q: gnd(q) and feet(q) > 8.5)
    yield from T.hold(s, 0, 0, 0.06)
    yield from T.fire(s, "orange", 3.8, 7.95)
    yield from T.fire(s, "blue", 17.8, 0.95)
    yield from jump_at(s, 13.2, 1, 0.30)
    yield from steer(s, 17.8, lambda q: q.teleports > 0, 4.0)
    # 1.er fling desde (3.8, 8) -> sube a y ~ 18.5!
    yield from T.until(s, lambda q: feet(q) > 18.0, 1, 0, 2.5)
    yield from T.dash(s, 1, 0, 1)
    yield from steer(s, 13.5, lambda q: gnd(q) and feet(q) > 17.5)
    # 2.º fling: acercarse al borde izquierdo de la terraza para vista directa a losa 2 (8.8, 16.95)
    yield from steer(s, 11.4, lambda q: gnd(q) and abs(q.x - 11.4) < 0.25)
    yield from T.hold(s, 0, 0, 0.06)
    yield from T.fire(s, "orange", 8.8, 16.95)
    yield from jump_at(s, 16.2, 1, 0.25)
    yield from steer(s, 17.8, lambda q: q.teleports > 1, 4.5)
    # 2.º fling desde (8.8, 17) -> subir recto (mx=0) hasta superar D (y=26)!
    yield from T.until(s, lambda q: feet(q) > 26.1, 0, 0, 2.5)
    yield from steer(s, 11.8, lambda q: gnd(q) and feet(q) > 25.5)
    yield from jump_at(s, 12.2, 0, 0.55)
    yield from T.until(s, rising_done, 0)
    yield from T.dash(s, 0, 1, 0)
    yield from T.until(s, lambda q: q.y > 32.2, 0, 0, 2.0)


r.solution = sol15


# --- SALA 16: Cámara de los Caballeros (26x28, B:12 -> T:13) · GEMA 8 ---
r = room("16", "Cámara de los Caballeros", "D", "Ascenso / Armaduras + Wall-Bounce", 26, 28)
r.frame(top=2, bottom=1, left=2, right=2)
r.open_bottom_safe(12, floor_depth=1)   # entrada B:12 (cols 11..14)
r.open_top(13)                          # salida T:13 (cols 12..15)
# Nivel 1 (y=4): puente con Armadura 1
r.rect(6, 24, 15, 24, "#")
r.put(9, 23, "A")
# Escalón D derecho y muro W derecho para Wall-Bounce a Nivel 2
r.rect(19, 21, 21, 21, "D")             # y=7
r.rect(23, 13, 23, 22, "W")             # muro W derecho
# Nivel 2 (y=13): puente con Armadura 2
r.rect(10, 15, 19, 15, "#")
r.put(13, 14, "A")
# Nicho izquierdo de GEMA 8 + escalón D izquierdo y muro W izquierdo para Wall-Bounce a Nivel 3
r.rect(4, 17, 6, 17, "D")               # apoyo para GEMA 8 (y=11)
r.put(4, 14, "G")                       # GEMA 8
r.rect(5, 12, 7, 12, "D")               # escalón D izquierdo hacia Nivel 3 (y=16)
r.rect(2, 4, 2, 16, "W")                # muro W izquierdo
# Nivel 3 (y=22): corona bajo salida T:13
r.rect(10, 6, 16, 6, "=")               # y=22
r.put(12, 26, "C")
r.entry = ("B", 12)
r.exit = ("T", 13)
r.skill = "Tres niveles verticales custodiados por Armaduras, enlazados por plataformas D y Wall-Bounce"
r.notes = [
    "Derrota la Armadura de cada planta para recargar el dash y subir por el muro W opuesto mediante Wall-Bounce.",
    "GEMA 8 (ruta opcional): tras derrotar la 2.ª Armadura en la planta media, baja al nicho izquierdo D (fila 17), recoge la gema y sube por el muro W izquierdo."
]
r.time_est = 35


def sol16(s):
    # Subir a Nivel 1 (y=4) rodeando por la derecha (x=16.6 libre de techo)
    yield from jump_at(s, 16.5, 1, 0.55)
    yield from steer(s, 14.8, lambda q: gnd(q) and feet(q) > 3.5)
    yield from T.until(s, lambda q: any(a.alive and abs(a.x - q.x) < 2.2 for a in q.armors), -1, 0, 4.0)
    yield from T.dash(s, -1, 0, 0)         # mata Armadura 1
    yield from T.until(s, lambda q: not q.dashing and gnd(q), 0, 0, 2.0)
    # Saltar a D derecha (fila 21, y=7)
    yield from jump_at(s, 15.2, 1, 0.55)
    yield from steer(s, 20.0, lambda q: gnd(q) and feet(q) > 6.5)
    # Wall-Bounce en muro W derecho (col 23) -> Nivel 2 (fila 15, y=13)
    yield from jump_at(s, 21.5, 1, 0.45)
    yield from T.until(s, touching, 1, 0, 2.0)
    yield from wall_bounce(s, 1, 0.08, 0.55)
    yield from T.until(s, lambda q: q.x <= 20.6 and feet(q) <= 14.3, -1, 0, 2.0)
    yield from T.dash(s, -1, 0, -1)         # mata Armadura 2 en vuelo con el dash recargado por Wall-Bounce!
    yield from T.until(s, lambda q: not q.dashing and gnd(q), 0, 0, 2.0)
    # Saltar a D izquierda (fila 12, y=16)
    yield from jump_at(s, 10.4, -1, 0.55)
    yield from steer(s, 6.2, lambda q: gnd(q) and feet(q) > 15.5)
    # Wall-Bounce en muro W izquierdo (col 2) -> Nivel 3 '=' (fila 6, y=22)
    yield from jump_at(s, 5.1, -1, 0.45)
    yield from T.until(s, touching, -1, 0, 2.0)
    yield from wall_bounce(s, -1, 0.08, 0.55)
    yield from steer(s, 13.5, lambda q: gnd(q) and feet(q) > 21.5)
    # Salida T:13
    yield from jump_at(s, 13.5, 0, 0.55)
    yield from T.until(s, rising_done, 0)
    yield from T.dash(s, 0, 1, 0)
    yield from T.until(s, lambda q: q.y > 28.2, 0, 0, 2.0)


r.solution = sol16


# =============================================================================
# ZONA E · LA CIMA (Salas 17 - 20)
# =============================================================================

# --- SALA 17: Espiral de Piedra (26x30, B:13 -> T:13) · GEMA 9 ---
r = room("17", "Espiral de Piedra", "E", "Ascenso / Mixto", 26, 30)
r.frame(top=2, bottom=1, left=2, right=2)
r.open_bottom_safe(13, floor_depth=1)   # entrada B:13 (cols 12..15)
r.open_top(13)                          # salida T:13 (cols 12..15)
# Tramo 1: D derecha + Wall-Bounce derecho hacia balcón central con Armadura (y=11)
r.rect(17, 26, 19, 26, "D")             # y=4
r.rect(23, 18, 23, 27, "W")             # muro W derecho inferior
r.rect(9, 19, 17, 19, "#")              # balcón central (y=11)
r.put(10, 18, "A")                      # Armadura patrullando el balcón
# Tramo 2: Fling vertical de portales (pozo azul abajo derecha -> lanzador naranja izquierda)
r.rect(20, 29, 22, 29, "P")             # pozo azul abajo derecha (despejado bajo el balcón, y=1)
r.rect(3, 20, 6, 20, "P")               # lanzador naranja izquierda (y=10, vista directa desde y=11!)
# Tramo 3: recepción alta D + zona opcional GEMA 9 + salida T:13
r.rect(8, 10, 11, 10, "D")              # plataforma D tras el fling (y=20)
r.rect(12, 6, 15, 6, "=")               # plataforma bajo salida T:13 (y=24)
r.rect(19, 12, 21, 12, "D")             # cornisa D para GEMA 9 (y=18)
r.rect(23, 4, 23, 14, "W")              # muro W derecho superior para volver tras GEMA 9
r.put(20, 9, "G")                       # GEMA 9
r.put(13, 28, "C")
r.entry = ("B", 13)
r.exit = ("T", 13)
r.portal_required = True
r.skill = "Ascenso espiral mixto: Wall-Bounce + Armadura + fling vertical de portales + plataformas D"
r.notes = [
    "Combina todas las mecánicas verticales en una sola espiral: Wall-Bounce derecho, derrota de Armadura y fling desde el pozo.",
    "GEMA 9 (ruta opcional): desde la plataforma '=' superior, salta a la cornisa D derecha, recoge la gema y regresa con Wall-Bounce en el muro W."
]
r.time_est = 40


def sol17(s):
    # Subir a D derecha (fila 26, y=4)
    yield from jump_at(s, 15.2, 1, 0.55)
    yield from steer(s, 18.4, lambda q: gnd(q) and feet(q) > 3.5)
    # Wall-Bounce en muro W derecho (col 23) -> balcón central (fila 19, y=11)
    yield from jump_at(s, 19.6, 1, 0.45)
    yield from T.until(s, touching, 1, 0, 2.0)
    yield from wall_bounce(s, 1, 0.08, 0.55)
    yield from steer(s, 17.0, lambda q: gnd(q) and feet(q) > 10.5)
    yield from T.until(s, lambda q: any(a.alive and abs(a.x - q.x) < 2.2 for a in q.armors), -1, 0, 4.0)
    yield from T.dash(s, -1, 0, -1)         # mata Armadura
    yield from T.until(s, lambda q: not q.dashing and gnd(q), 0, 0, 2.0)
    # Abrir naranja en lanzador izquierdo (4.8, 9.95) y saltar al pozo azul derecho (21.4, 0.95)
    yield from steer(s, 10.2, lambda q: gnd(q) and abs(q.x - 10.2) < 0.25)
    yield from T.hold(s, 0, 0, 0.06)
    yield from T.fire(s, "orange", 4.8, 9.95)
    yield from jump_at(s, 17.3, 1, 0.25)
    yield from T.until(s, lambda q: q.x >= 20.0, 1, 0, 2.0)
    yield from T.fire(s, "blue", 21.4, 0.95)
    yield from steer(s, 21.4, lambda q: q.teleports > 0, 4.0)
    # Fling desde (4.8, 10) -> dash ↗ en el ápice hacia D (y=20)!
    yield from T.until(s, lambda q: q.vy <= 4.0 and feet(q) > 18.0, 0, 0, 2.5)
    yield from T.dash(s, 1, 1, 1)
    yield from steer(s, 9.8, lambda q: gnd(q) and feet(q) > 19.5)
    # Subir de D (y=20) a '=' (y=24) con salto + dash ↗
    yield from jump_at(s, 10.8, 1, 0.55)
    yield from T.until(s, rising_done, 1)
    yield from T.dash(s, 1, 1, 1)
    yield from steer(s, 13.5, lambda q: gnd(q) and feet(q) > 23.5)
    # Salida T:13
    yield from jump_at(s, 13.5, 0, 0.55)
    yield from T.until(s, rising_done, 0)
    yield from T.dash(s, 0, 1, 0)
    yield from T.until(s, lambda q: q.y > 30.2, 0, 0, 2.0)


r.solution = sol17


# --- SALA 18: Puente de las Nubes (36x18, B:31 -> L:15) ---
r = room("18", "Puente de las Nubes", "E", "Clímax Horizontal", 36, 18)
r.frame(top=2, right=2)
r.open_bottom_safe(31, floor_depth=1)   # entrada B:31 (cols 30..33)
r.rect(34, 17, 35, 17, "#")
r.rect(24, 15, 29, 17, "#")             # pista de Wavedash hacia la izquierda (y=3)
r.rect(0, 17, 23, 17, "#")
r.rect(9, 16, 23, 16, "^")              # foso de pinchos de hierro
# Isla central con Armadura (y=4)
r.rect(16, 14, 19, 14, "#")
r.put(17, 13, "A")
# Plataforma de portales antes del portón final (y=5)
r.rect(10, 13, 13, 13, "P")             # losa portal (y=5)
r.rect(10, 14, 13, 14, "#")
# Portón final con pinchos (bloquea paso a pie; arco abierto arriba para portal)
r.rect(6, 11, 8, 17, "#")
r.rect(6, 10, 8, 10, "^")
# Losa portal en la bóveda izquierda tras el portón (cols 2..4, fila 2 -> y=15)
r.rect(2, 2, 4, 2, "P")
# Terraza de salida L:15 (y=3)
r.rect(0, 15, 5, 17, "#")
r.put(31, 16, "C")
r.entry = ("B", 31)
r.exit = ("L", 15)
r.portal_required = True
r.skill = "Clímax horizontal: Wavedash izquierdo → dash contra Armadura → portal sobre el portón nublado"
r.notes = [
    "Puente aéreo entre las nubes que une la Aguja Arcana con la corona central de la Torre.",
    "Wavedash desde la pista derecha, atraviesa a la Armadura en vuelo para aterrizar en la losa portal y teletranspórtate sobre el portón final."
]
r.time_est = 30


def sol18(s):
    yield from jump_at(s, 31.0, -1, 0.55)
    yield from steer(s, 28.0, lambda q: gnd(q) and feet(q) > 2.5)
    yield from run_to(s, 27.2, -1)
    yield from wavedash(s, -1, 0.14, 0.45)  # Wavedash izquierdo (vx = -25, recarga dash)
    yield from T.until(s, lambda q: q.x <= 20.5 and feet(q) <= 5.5, -1, 0, 2.0)
    yield from T.dash(s, -1, 0, -1)         # mata Armadura y recarga dash
    yield from T.wait(s, 0.16)
    yield from T.dash(s, -1, 1, -1)         # sube a la plataforma portal (cols 10..13, y=5)
    yield from steer(s, 11.8, lambda q: gnd(q) and feet(q) > 4.5)
    # Disparar naranja al techo izquierdo (3.5, 15.05) por encima del portón y azul al suelo bajo los pies
    yield from T.hold(s, 0, 0, 0.06)
    yield from T.fire(s, "orange", 3.5, 15.05)
    yield from jump_at(s, 12.6, -1, 0.20)
    yield from T.wait(s, 0.08)
    yield from T.fire(s, "blue", 11.5, 4.95)
    yield from steer(s, 11.5, lambda q: q.teleports > 0, 3.0)
    yield from land(s, -1)
    yield from run_to(s, -1.0, -1)


r.solution = sol18


# --- SALA 19: Último Ascenso (26x34, R:31 -> T:13) · GEMA 10 ---
r = room("19", "Último Ascenso", "E", "Clímax Vertical", 26, 34)
r.frame(top=2, bottom=1, left=2, right=2)
r.rect(24, 27, 25, 30, ".")             # entrada R:31 (y=3)
r.open_top(13)                          # salida T:13 (cols 12..15)
r.rect(19, 31, 25, 33, "#")             # entrada derecha (y=3)
r.rect(3, 33, 6, 33, "P")               # pozo portal profundo abajo izquierda (y=1)
r.rect(7, 32, 18, 32, "^")              # pinchos cubriendo la base
# Fase 1: subida por D + Wall-Bounce izquierdo al balcón central con Armadura (y=13)
r.rect(14, 28, 16, 28, "D")             # y=6
r.rect(8, 25, 10, 25, "D")              # y=9
r.rect(2, 16, 2, 26, "W")               # muro W izquierdo inferior
r.rect(9, 21, 17, 21, "#")              # balcón central con Armadura (y=13)
r.put(13, 20, "A")
# Fase 2: lanzador portal derecho (y=12, vista directa desde balcón y=13!) -> fling de 12 tiles hasta y=22.5!
r.rect(19, 22, 22, 22, "P")             # y=12 (normal arriba)
# Fase 3: balcón superior (y=22) + nicho GEMA 10 a la izquierda + Wall-Bounce derecho a la cima!
r.rect(11, 12, 16, 12, "#")             # balcón superior (y=22)
r.rect(4, 10, 6, 10, "D")               # cornisa D para GEMA 10 (y=24)
r.rect(2, 4, 2, 12, "W")                # muro W izquierdo superior
r.put(5, 7, "G")                        # GEMA 10 (la última gema de la Torre!)
r.rect(19, 9, 21, 9, "D")               # plataforma D derecha (y=25)
r.rect(23, 2, 23, 11, "W")              # muro W derecho superior
r.rect(12, 5, 15, 5, "=")               # corona final bajo salida T:13 (y=29)
r.put(23, 30, "C")
r.entry = ("R", 31)
r.exit = ("T", 13)
r.portal_required = True
r.skill = "Prueba final de 34 tiles (Vista Táctica Tab): D + Wall-Bounce + Armadura + gran fling vertical + Wall-Bounce"
r.notes = [
    "La sala más alta de Purr-tales (34 tiles): reúne cada mecánica aprendida en el ascenso a la Torre.",
    "Fase 1: escala por D y Wall-Bounce izquierdo al balcón central. Fase 2: derrota a la Armadura y ejecuta un fling de 12 tiles desde el pozo azul.",
    "GEMA 10 (ruta opcional): desde el balcón superior (fila 12), haz salto + dash ↖ a la cornisa D izquierda, coge la 10.ª gema y regresa con el dash/muro W."
]
r.time_est = 45


def sol19(s):
    # Fase 1: subir por D1 (y=6) y D2 (y=9)
    yield from jump_at(s, 19.4, -1, 0.55)
    yield from steer(s, 15.2, lambda q: gnd(q) and feet(q) > 5.5)
    yield from jump_at(s, 14.2, -1, 0.55)
    yield from steer(s, 9.2, lambda q: gnd(q) and feet(q) > 8.5)
    # Wall-Bounce en muro W izquierdo (col 2) -> balcón central (fila 21, y=13)
    yield from jump_at(s, 8.2, -1, 0.45)
    yield from T.until(s, touching, -1, 0, 2.0)
    yield from wall_bounce(s, -1, 0.08, 0.55)
    yield from steer(s, 9.8, lambda q: gnd(q) and feet(q) > 12.5)
    yield from T.until(s, lambda q: any(a.alive and abs(a.x - q.x) < 2.2 for a in q.armors), 1, 0, 4.0)
    yield from T.dash(s, 1, 0, 1)           # mata Armadura
    yield from T.until(s, lambda q: not q.dashing and gnd(q), 0, 0, 2.0)
    # Fase 2: abrir naranja en losa derecha (21.0, 11.95) desde el borde derecho del balcón y saltar al pozo azul
    yield from steer(s, 17.4, lambda q: gnd(q) and abs(q.x - 17.4) < 0.25)
    yield from T.hold(s, 0, 0, 0.06)
    yield from T.fire(s, "orange", 21.0, 11.95)
    yield from jump_at(s, 9.5, -1, 0.25)
    yield from T.until(s, lambda q: q.x <= 6.5, -1, 0, 2.0)
    yield from T.fire(s, "blue", 4.8, 0.95)
    yield from steer(s, 4.8, lambda q: q.teleports > 0, 4.0)
    # Fling desde (21.0, 12) -> dash ↖ en el ápice hacia el balcón superior (y=22)!
    yield from T.until(s, lambda q: q.vy <= 4.0 and feet(q) > 20.0, 0, 0, 2.5)
    yield from T.dash(s, -1, 1, -1)
    yield from steer(s, 14.0, lambda q: gnd(q) and feet(q) > 21.5)
    # Fase 3: saltar a D derecha (fila 9, y=25) -> Wall-Bounce derecho -> '=' (fila 5, y=29)
    yield from jump_at(s, 15.8, 1, 0.55)
    yield from steer(s, 20.2, lambda q: gnd(q) and feet(q) > 24.5)
    yield from jump_at(s, 21.4, 1, 0.45)
    yield from T.until(s, touching, 1, 0, 2.0)
    yield from wall_bounce(s, 1, 0.08, 0.55)
    yield from T.until(s, rising_done, -1, 0, 2.0)
    yield from T.dash(s, -1, 0, -1)         # remate aéreo con dash recargado hacia '=' (fila 5, y=29)
    yield from steer(s, 13.8, lambda q: gnd(q) and feet(q) > 28.5)
    # Salida T:13
    yield from jump_at(s, 13.5, 0, 0.55)
    yield from T.until(s, rising_done, 0)
    yield from T.dash(s, 0, 1, 0)
    yield from T.until(s, lambda q: q.y > 34.2, 0, 0, 2.0)


r.solution = sol19


# --- SALA 20: La Cima de la Torre (26x18, B:13 -> M) ---
r = room("20", "La Cima de la Torre", "E", "Meta", 26, 18)
r.frame(top=0, bottom=1, left=1, right=1)
r.open_bottom_safe(13, floor_depth=1)   # entrada B:13 (cols 12..15)
# Almenas laterales decorativas abiertas al cielo estrellado
r.rect(1, 0, 1, 5, ".")
r.rect(24, 0, 24, 5, ".")
r.rect(1, 14, 4, 16, "#")
r.rect(21, 14, 24, 16, "#")
# Escalinata ceremonial ascendente hacia el altar central de la cima
r.rect(5, 14, 8, 14, "=")               # peldaño izquierdo 1 (y=4)
r.rect(17, 14, 20, 14, "=")             # peldaño derecho 1 (y=4)
r.rect(9, 11, 16, 11, "=")              # peldaño central (y=7)
r.rect(10, 8, 15, 8, "#")               # altar de la cima (y=10)
r.put(13, 7, "M")                       # META en la cúspide de la Torre!
r.put(13, 16, "C")
r.entry = ("B", 13)
r.exit = ("M", 0)
r.skill = "Cima panorámica bajo las estrellas: escalinata triunfal hacia la Meta (M)"
r.notes = [
    "Remate abierto al cielo nocturno por encima de las nubes: sin peligros, solo el ascenso ceremonial al altar.",
    "Al tocar la Meta (M) en la cúspide se completa el Nivel 2: La Torre."
]
r.time_est = 10


def sol20(s):
    yield from jump_at(s, 11.4, -1, 0.55)
    yield from steer(s, 7.0, lambda q: gnd(q) and feet(q) > 3.5)
    yield from jump_at(s, 8.2, 1, 0.55)
    yield from steer(s, 12.5, lambda q: gnd(q) and feet(q) > 6.5)
    yield from jump_at(s, 9.5, -1, 0.55)
    yield from steer(s, 12.8, lambda q: q.exited or (gnd(q) and feet(q) > 9.5))
    yield from run_to(s, 13.5, 1)


r.solution = sol20
