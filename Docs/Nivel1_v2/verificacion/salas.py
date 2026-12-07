# -*- coding: utf-8 -*-
"""Las 24 salas del Nivel 1 con su solución verificable."""
from plano import room, feet
import tas as T
import sim as S
from marea import esperar, geiseres_libres


def gnd(s):
    return T.grounded(s)


def air(s):
    return not T.grounded(s)


def run_to(s, x, mx=1):
    if mx > 0:
        yield from T.until(s, lambda q: q.x >= x, mx, 0)
    else:
        yield from T.until(s, lambda q: q.x <= x, mx, 0)


def jump_at(s, x, mx=1, hold=0.5):
    yield from run_to(s, x, mx)
    yield from T.jump(s, mx, hold)
    yield from T.wait(s, 0.06)


def land(s, mx=None, timeout=4.0):
    yield from T.until(s, gnd, mx, 0, timeout)


def rising_done(s):
    return s.vy <= 0.5


def rebote_hecho(q):
    return any(isinstance(e, tuple) and e and e[0] == "rebote" for e in q.trace[-120:])


# =============================================================================
# ZONA A · LA ENTRADA — curva lineal, dificultad creciente
# =============================================================================

r = room("01", "Despertar", "A", "Agilidad")
r.frame(top=2)
r.rect(0, 11, 23, 13, "#")
r.rect(6, 10, 7, 10, "^")
r.rect(9, 9, 11, 10, "#")
r.rect(12, 10, 15, 10, "^")
r.rect(16, 8, 17, 10, "#")
r.rect(18, 10, 20, 10, "^")
r.rect(5, 2, 6, 2, "#").rect(13, 2, 15, 3, "#")
r.put(2, 10, "@")
r.entry = ("L", 11)
r.exit = ("R", 11)
r.skill = "Correr y salto variable sobre los primeros pinchos (sin texto)"
r.notes = ["Pinchos de 2 → escalón de 2 → hueco de 4 con subida de 1 → caída de 3 sobre pinchos.",
           "La repisa B mide solo 2 tiles: primer aterrizaje preciso."]
r.time_est = 15


def sol01(s):
    yield from jump_at(s, 4.6, 1, 0.5)
    yield from land(s, 1)
    yield from jump_at(s, 7.7, 1, 0.3)
    yield from land(s, 1)
    yield from jump_at(s, 11.6, 1, 0.5)
    yield from T.until(s, lambda q: q.x >= 16.4, 1)
    yield from T.hold(s, 0, 0, 0.01)
    yield from land(s, 0)
    yield from jump_at(s, 17.4, 1, 0.3)
    yield from land(s, 1)
    yield from run_to(s, 25, 1)


r.solution = sol01

r = room("02", "Ecos del Techo", "A", "Agilidad")
r.frame(top=2)
r.rect(0, 11, 23, 13, "#")
r.rect(3, 0, 8, 6, "#")
r.rect(3, 7, 8, 7, "v")                     # techo bajo: 3 tiles libres
r.rect(5, 10, 6, 10, "^")                   # pinchos bajo el techo → salto corto
r.rect(11, 10, 13, 10, "^")                 # 3 de pinchos antes del escalón
r.rect(14, 9, 16, 10, "#")                  # escalón de 2 tras el hueco → salto completo
r.rect(17, 10, 20, 10, "^")
r.rect(17, 0, 23, 4, "#")
r.rect(17, 5, 19, 5, "v")                   # techo de cristal sobre la bajada → salto medio
r.entry = ("L", 11)
r.exit = ("R", 11)
r.put(1, 10, "C")
r.skill = "Tres alturas de salto seguidas: corto bajo cristal, completo sobre pinchos, medio bajo cristal"
r.notes = ["Techo con pinchos a 3 tiles: el salto completo (3.06 + 0.85) choca; hay que soltar el botón.",
           "Pinchos de 3 + escalón de 2: con salto corto o medio no llegas; hay que mantener.",
           "Bajada de 4 sobre pinchos con cristal a 3.9 tiles sobre el escalón: el salto completo mata, el medio no."]
r.time_est = 20


def sol02(s):
    yield from jump_at(s, 3.9, 1, 0.08)       # salto corto/medio bajo el techo
    yield from land(s, 1)
    yield from jump_at(s, 10.4, 1, 0.6)       # salto completo sobre los pinchos al escalón
    yield from land(s, 1)
    yield from jump_at(s, 16.4, 1, 0.12)      # salto medio bajo el techo de cristal
    yield from land(s, 1)
    yield from run_to(s, 25, 1)


r.solution = sol02

r = room("03", "Primer Vuelo", "A", "Agilidad")
r.frame(top=2)
r.rect(0, 11, 5, 13, "#")
r.rect(16, 11, 23, 13, "#")
r.rect(7, 4, 14, 4, "v")                    # techo de cristal: el dash es horizontal
r.rect(7, 2, 14, 3, "#")
r.put(1, 10, "C")
r.entry = ("L", 11)
r.exit = ("R", 11)
r.skill = "Dash horizontal obligatorio (foso de 10; sin dash no se cruza)"
r.notes = ["Foso de 10 tiles: el salto solo llega a 7.4, con salto + dash se alcanzan ~11.8 (margen de 1.5 para aprender).",
           "El dash se aprende recto: saltar al borde y dashear en el punto más alto.",
           "Techo de cristal a 7 tiles: el dash hacia arriba no sirve, se aprende el dash recto."]
r.time_est = 20


def sol03(s):
    yield from jump_at(s, 4.25, 1, 0.6)
    yield from T.until(s, rising_done, 1)
    yield from T.dash(s, 1, 0, 1)
    yield from land(s, 1)
    yield from run_to(s, 25, 1)


r.solution = sol03

r = room("04", "Corriente Ascendente", "A", "Agilidad")
r.frame(top=2)
r.rect(0, 11, 6, 13, "#")
r.rect(7, 12, 15, 12, "^")
r.rect(7, 13, 15, 13, "#")
r.rect(16, 6, 23, 13, "#")                  # repisa de salida a 5 tiles
r.rect(9, 0, 11, 3, "#")
r.rect(9, 4, 11, 4, "v")                    # techo colgante
r.rect(13, 9, 14, 13, "#")                  # pilar de la ruta difícil
r.rect(13, 8, 13, 8, "^")
r.put(12, 4, "G")
r.put(1, 10, "C")
r.entry = ("L", 11)
r.exit = ("R", 6)
r.skill = "Dash diagonal hacia arriba pasando bajo un techo colgante"
r.notes = ["Ruta normal: salto + dash diagonal ↗ justo al pasar el techo colgante (ventana de ~1 tile) hasta la repisa a 5 tiles.",
           "Ruta difícil (GEMA): la gema flota pegada al cristal del techo colgante; saltar un tile antes y dashear ↗ apenas lo pasas (≈1 de cada 4 tiempos probados funciona: experta, no de cuadro perfecto)."]
r.time_est = 25


def sol04(s):
    yield from jump_at(s, 6.0, 1, 0.6)
    yield from T.until(s, lambda q: q.x >= 10.4, 1)
    yield from T.dash(s, 1, 1, 1)
    yield from land(s, 1)
    yield from run_to(s, 25, 1)


r.solution = sol04

r = room("05", "Andamios", "A", "Agilidad", 24, 28)
r.frame(top=2, bottom=2, left=3, right=2)
r.rect(0, 22, 2, 25, ".")
r.rect(3, 9, 3, 21, ">")                    # paredes de cristal: no hay que acercarse
r.rect(21, 8, 21, 23, "<")
r.rect(5, 23, 7, 23, "=")
r.rect(11, 20, 13, 20, "=")
r.rect(16, 17, 18, 17, "=")
r.rect(10, 14, 12, 14, "=")
r.rect(14, 8, 16, 8, "=")                   # último tramo: 6 arriba → salto + dash
r.rect(18, 6, 23, 7, "#")                   # repisa de salida
r.rect(22, 2, 23, 5, ".")
r.put(1, 25, "C")
r.entry = ("L", 26)
r.exit = ("R", 6)
r.skill = "Ascenso por madera: saltos de 3x3 y tramo final de 6 con salto + dash"
r.notes = ["Tablas de 3 tiles separadas 3 en vertical y 3-4 en horizontal; paredes con pinchos a los lados.",
           "Último tramo: de la tabla de la fila 14 a la de la fila 8 (6 arriba) solo con salto + dash ↑."]
r.time_est = 30


def sol05(s):
    yield from jump_at(s, 3.6, 1, 0.6)
    yield from T.until(s, lambda q: q.x >= 5.6, 1)
    yield from T.hold(s, 0, 0, 0.02)
    yield from land(s, 0)
    yield from jump_at(s, 7.4, 1, 0.6)
    yield from T.until(s, lambda q: q.x >= 11.6, 1)
    yield from T.hold(s, 0, 0, 0.02)
    yield from land(s, 0)
    yield from jump_at(s, 13.4, 1, 0.6)
    yield from T.until(s, lambda q: q.x >= 16.6, 1)
    yield from T.hold(s, 0, 0, 0.02)
    yield from land(s, 0)
    yield from jump_at(s, 16.4, -1, 0.6)
    yield from T.until(s, lambda q: q.x <= 12.2, -1)
    yield from T.hold(s, 0, 0, 0.02)
    yield from land(s, 0)
    yield from jump_at(s, 12.4, 1, 0.6)
    yield from T.until(s, rising_done, 1)
    yield from T.dash(s, 0, 1, 1)
    yield from T.until(s, lambda q: q.x >= 15.0, 0)
    yield from T.hold(s, 0, 0, 0.02)
    yield from land(s, 0)
    yield from jump_at(s, 16.2, 1, 0.6)
    yield from land(s, 1)
    yield from run_to(s, 25, 1)


r.solution = sol05


def touching(s):
    return s.touch_wall and not T.grounded(s)


def steer(s, tx, until_cond, timeout=4.0):
    """Mantiene la x cerca de tx (ajustando el stick cuadro a cuadro) hasta until_cond."""
    t0 = s.t
    while not until_cond(s):
        if s.t - t0 > timeout:
            raise RuntimeError("timeout en steer t=%.2f pos=(%.2f,%.2f)" % (s.t, s.x, s.y))
        d = tx - s.x
        s.inp.mx = 0 if abs(d) < 0.12 else (1 if d > 0 else -1)
        s.inp.my = 0
        yield


def climb(s, first_side, stop, max_kicks=20):
    """Chimenea: rebota entre dos paredes hasta que stop(s) sea verdadero."""
    side = first_side
    for _ in range(max_kicks):
        yield from T.until(s, lambda q: touching(q) or stop(q), side, 0, 3)
        if stop(s):
            return
        yield from T.jump(s, -side, 0.6)
        side = -side
        yield from T.wait(s, 0.08)


def kick_up_single(s, wall_side, stop, max_kicks=12):
    """Una sola pared: soltarse y regresar (lock de 0.15 s) hasta stop(s)."""
    for _ in range(max_kicks):
        yield from T.until(s, lambda q: touching(q) or stop(q), wall_side, 0, 3)
        if stop(s):
            return
        yield from T.jump(s, -wall_side, 0.6)
        yield from T.wait(s, 0.16)
        s.inp.mx = wall_side


def climb_out(s, side, top, max_kicks=14, land_x=None):
    """Sube una pared única y remata encima de ella (top = altura de su cima)."""
    on_top = lambda q: gnd(q) and feet(q) > top - 0.1
    for _ in range(max_kicks):
        yield from T.until(s, lambda q: touching(q) or on_top(q), side, 0, 3)
        if on_top(s):
            if land_x is not None:
                yield from steer(s, land_x, lambda q: abs(q.x - land_x) < 0.15 and abs(q.vx) < 0.3, 2)
            return
        last = feet(s) > top - 2.2
        yield from T.jump(s, -side, 0.6)
        yield from T.wait(s, 0.16)
        s.inp.mx = side
        if last:
            yield from T.until(s, lambda q: feet(q) > top + 0.05 or touching(q), side, 0, 2)
            if land_x is not None and not touching(s):
                yield from steer(s, land_x, gnd, 3)
                yield from steer(s, land_x, lambda q: abs(q.x - land_x) < 0.15 and abs(q.vx) < 0.3, 2)
                return
    raise RuntimeError("climb_out sin terminar")


# =============================================================================
# ZONA B · PAREDES HÚMEDAS — wall slide / wall jump, sube la presión
# =============================================================================

r = room("06", "La Grieta", "B", "Agilidad", 24, 28)
r.frame(top=2, bottom=2, left=2, right=2)
r.rect(0, 22, 1, 25, ".")
r.rect(22, 2, 23, 4, ".")
r.rect(7, 6, 8, 23, "W")                    # chimenea de 4 (x9-12)
r.rect(13, 6, 14, 25, "W")
r.rect(15, 6, 21, 25, "#")
r.rect(22, 2, 23, 5, ".")
r.put(3, 25, "C")
r.put(12, 4, "G")
r.entry = ("L", 26)
r.exit = ("R", 6)
r.skill = "Wall jump puro en chimenea de 4 (sin peligros)"
r.notes = ["20 tiles de chimenea con piso seguro: el jugador siente el control del rebote (~2.7 tiles por salto)."]
r.time_est = 20


def sol06(s):
    yield from run_to(s, 10.6, 1)
    yield from T.jump(s, 1, 0.6)
    yield from climb(s, 1, lambda q: feet(q) > 18.5 and touching(q) and q.x > 11)
    yield from kick_up_single(s, 1, lambda q: feet(q) > 22.3)
    yield from T.until(s, gnd, 1, 0, 3)
    yield from run_to(s, 25, 1)


r.solution = sol06

r = room("07", "Descenso Cristalino", "B", "Agilidad", 24, 28)
r.frame(top=2, bottom=2, left=2, right=2)
r.rect(0, 2, 1, 5, ".")
r.rect(2, 6, 5, 25, "#")                    # bloque de entrada
r.rect(6, 6, 7, 25, "W")                    # pozo de 6 (x8-13)
r.rect(14, 4, 15, 23, "W")
r.rect(16, 2, 21, 21, "#")
r.rect(22, 22, 23, 25, ".")
# salientes de cristal alternados (3 tiles), pinchos arriba y abajo, 4 tiles libres entre uno y otro
for x0, row in ((11, 9), (8, 16), (11, 23)):
    r.rect(x0, row, x0 + 2, row, "#")
    r.rect(x0, row - 1, x0 + 2, row - 1, "^")
    r.rect(x0, row + 1, x0 + 2, row + 1, "v")
r.put(3, 5, "C")
r.entry = ("L", 6)
r.exit = ("R", 26)
r.skill = "Descenso en zigzag entre salientes de cristal alternados, frenando con wall slide"
r.notes = ["Pozo de 6 con tres salientes de cristal de 3 tiles (pinchos arriba y abajo) alternando de pared.",
           "Entre un saliente y el siguiente quedan 5 tiles de caída: hay que cruzar al otro lado a tiempo.",
           "Las paredes son húmedas: pegarse frena (wall slide) y da tiempo de leer el siguiente cristal; el cruce se hace con un wall jump corto."]
r.time_est = 25


def sol07(s):
    yield from run_to(s, 8.6, 1)
    yield from T.until(s, lambda q: touching(q) and feet(q) < 15.5, -1, 0, 3)   # frena en la pared izq.
    yield from T.jump(s, 1, 0.02)                                            # wall jump corto
    yield from T.until(s, lambda q: touching(q) and feet(q) < 8.6, 1, 0, 3)     # frena en la pared der.
    yield from T.jump(s, -1, 0.02)
    yield from T.until(s, gnd, -1, 0, 3)
    yield from run_to(s, 25, 1)


r.solution = sol07

r = room("08", "Pozo de Ácido", "B", "Agilidad", 24, 28)
r.frame(top=2, right=2)
r.rect(0, 22, 4, 27, "#")
r.rect(0, 18, 0, 21, ".")
r.rect(5, 9, 6, 19, "W")                    # chimenea de 5 (x7-11) sobre ácido
r.rect(12, 4, 13, 23, "W")
r.rect(5, 24, 21, 27, "~")
r.rect(6, 2, 6, 8, "#")                     # columna colgante: arriba solo queda el muro derecho
r.rect(7, 3, 7, 8, ">")
r.rect(14, 5, 21, 23, "#")
r.rect(22, 2, 23, 4, ".")
r.put(11, 7, "G")
r.put(1, 21, "C")
r.entry = ("L", 22)
r.exit = ("R", 5)
r.skill = "Chimenea de 5 sobre ácido + subida final por un solo muro (soltar y regresar)"
r.notes = ["Salto largo + dash desde la repisa a la pared derecha; chimenea de 5 sobre ácido.",
           "Últimos 5 tiles: la pared izquierda termina y aparece una columna de cristal; se sube por el muro derecho solo,",
           "soltándose y regresando (lock de 0.15 s). Separarse de más = pinchos.",
           "GEMA: flota junto al muro derecho en el tramo de pared única; hay que rebotar más amplio para tomarla."]
r.time_est = 35


def sol08(s):
    yield from jump_at(s, 4.3, 1, 0.6)
    yield from T.until(s, rising_done, 1)
    yield from T.dash(s, 1, 0, 1)
    yield from climb(s, 1, lambda q: feet(q) > 17.0)
    yield from kick_up_single(s, 1, lambda q: feet(q) > 24.3)
    yield from T.until(s, gnd, 1, 0, 3)
    yield from run_to(s, 25, 1)


r.solution = sol08

r = room("09", "Salto de Fe", "B", "Híbrido", 24, 16)
r.frame(top=2)
r.rect(0, 11, 3, 15, "#")                   # repisa de entrada
r.rect(4, 13, 23, 15, "~")
r.rect(11, 7, 12, 15, "W")                  # columna húmeda A (cima con cristal)
r.rect(11, 6, 12, 6, "^")
r.rect(17, 4, 18, 15, "W")                  # pared húmeda B
r.rect(19, 4, 23, 15, "#")
r.put(1, 10, "C")
r.entry = ("L", 11)
r.exit = ("R", 4)
r.skill = "Salto máximo a una pared, wall jump hacia atrás + dash ↗ por encima del cristal, subida por pared única"
r.notes = ["1) Salto completo de 7 tiles hasta la columna A (sin dash: guárdalo). Cae deslizando hacia el ácido: hay que decidir rápido.",
           "2) Wall jump hacia atrás y, en el aire, dash ↗ para pasar por encima del cristal de la cima de A (ventana 0.16-0.30 s después del wall jump).",
           "3) Llegar a la pared B y subirla sola (soltar y regresar) hasta la salida, 12 tiles sobre el ácido."]
r.time_est = 35


def sol09(s, delay=0.2, wait_slide=0.03):
    yield from jump_at(s, 3.6, 1, 0.6)
    yield from T.until(s, touching, 1, 0, 3)
    yield from T.wait(s, wait_slide)
    yield from T.jump(s, -1, 0.6)
    yield from T.wait(s, delay)
    yield from T.dash(s, 1, 1, 1)
    yield from T.until(s, touching, 1, 0, 3)
    yield from kick_up_single(s, 1, lambda q: feet(q) > 12.3)
    yield from T.until(s, gnd, 1, 0, 3)
    yield from run_to(s, 25, 1)


r.solution = sol09

r = room("10", "Santuario Arcano", "B", "Descanso")
r.frame(top=2)
r.rect(0, 11, 23, 13, "#")
r.rect(0, 2, 1, 6, "#")
r.rect(1, 2, 1, 4, "P")                     # pared clara alta (sale hacia la derecha)
r.rect(2, 11, 4, 11, "P")                   # piso claro
r.rect(5, 6, 9, 6, "#")                     # plataforma alta: se llega saliendo del portal
r.rect(14, 6, 23, 10, "#")                  # repisa de salida
r.rect(23, 2, 23, 5, ".")
r.put(7, 10, "O")
r.put(12, 10, "C")
r.put(8, 5, "G")
r.put(11, 8, "b")                           # murciélago de práctica: empuja, no mata
r.entry = ("L", 11)
r.exit = ("R", 6)
r.skill = "Introducción a los portales: azul en el piso, naranja en la pared, salir impulsado"
r.notes = ["Al tomar el Cascabel Arcano (O) se activa la pistola y el respawn pasa a C. Nada mata en esta sala.",
           "Murciélago de práctica (b) junto al checkpoint: tocarlo sin dash solo empuja; atravesarlo con dash lo derriba,",
           "recarga el dash y revive a los 1.6 s. Prepara a los murciélagos que sí matan en las salas 13 y 14.",
           "Azul en el piso claro de la entrada, naranja en la pared clara alta: al pisar el azul sales disparado",
           "hacia la derecha y caes en la plataforma alta; de ahí un salto a la salida.",
           "Un experto puede subir con salto + dash: es la sala de respiro, se permite."]
r.time_est = 20


def sol10(s):
    yield from run_to(s, 7.4, 1)
    yield from T.hold(s, 0, 0, 0.3)
    yield from T.fire(s, "orange", 1.9, 10.5)
    yield from T.fire(s, "blue", 3.0, 2.95)
    yield from run_to(s, 3.6, -1)
    yield from T.hold(s, 1, 0, 0.5)
    yield from T.until(s, gnd, 1, 0, 3)
    yield from jump_at(s, 9.2, 1, 0.6)
    yield from T.until(s, gnd, 1, 0, 3)
    yield from run_to(s, 25, 1)


r.solution = sol10


def no_bypass(room, scripts):
    """Comprueba que rutas sin portal (lista de soluciones alternativas) NO lleguen a la salida."""
    out = []
    for name, sc in scripts:
        s = room.make_sim()
        try:
            T.run(s, sc, 12)
        except Exception:
            pass
        out.append((name, s.exited and not s.dead))
    return out


# =============================================================================
# ZONA C · EL ABISMO DEL VIENTO — portales sobre el vacío, agilidad sobre ácido
# =============================================================================

r = room("11", "La Rendija", "C", "Puzle", 24, 16)
r.frame(top=2)
r.rect(0, 7, 2, 15, "#")                    # repisa alta de entrada
r.rect(3, 7, 3, 12, "W")                    # cara húmeda: permite volver a subir
r.rect(3, 13, 3, 15, "#")
r.rect(4, 13, 10, 15, "#")                  # piso bajo
r.rect(7, 13, 9, 13, "P")                   # piso claro (portal de entrada)
r.rect(13, 6, 16, 15, "#")                  # pilar central con cristal: no se cruza
r.rect(13, 5, 16, 5, "^")
r.rect(13, 2, 16, 3, "#")                   # roca colgante: deja la rendija (fila 4, 4 tiles de largo)
r.rect(17, 2, 23, 3, "#")                   # techo sobre la repisa lejana
r.rect(19, 3, 21, 3, "P")                   # techo claro (portal de salida)
r.rect(19, 10, 23, 15, "#")                 # repisa lejana
r.put(1, 6, "C")
r.entry = ("L", 7)
r.exit = ("R", 10)
r.skill = "Línea de visión por una rendija de 1 tile + caída al portal de piso (suelo → techo)"
r.notes = ["Puzle: desde la repisa alta se dispara el piso claro de abajo; desde el extremo izquierdo de la repisa",
           "la rendija bajo la roca colgante deja ver el techo claro del otro lado. Luego te dejas caer al portal del piso:",
           "sales por el techo lejano y caes en la repisa. El pilar con cristal y la rendija no se pueden cruzar a pie.",
           "Si caes al piso bajo sin portales, la cara húmeda (W) te deja volver a subir."]
r.time_est = 30


def sol11(s):
    yield from run_to(s, 3.6, 1)
    yield from T.hold(s, 0, 0, 0.15)
    yield from T.fire(s, "blue", 9.2, 2.95)
    yield from run_to(s, 0.8, -1)
    yield from T.hold(s, 0, 0, 0.15)
    yield from T.fire(s, "orange", 20.5, 12.05)
    yield from run_to(s, 5.0, 1)
    yield from T.until(s, lambda q: q.teleports > 0, 1, 0, 3)
    yield from T.until(s, gnd, 0, 0, 3)
    yield from run_to(s, 25, 1)


r.solution = sol11

r = room("12", "Cornisa del Viento", "C", "Puzle", 24, 24)
r.frame(top=2, right=2)
r.rect(0, 2, 2, 15, "#")                    # muro izquierdo (sobre la entrada)
r.rect(2, 13, 2, 15, "P")                   # pared clara BAJA (justo sobre el pasillo de entrada), mira a la derecha
r.rect(0, 19, 7, 23, "#")                   # piso de abajo
r.rect(4, 19, 6, 19, "P")                   # piso claro
r.rect(8, 21, 11, 23, "~")                  # ácido
r.rect(8, 23, 11, 23, "#")
r.rect(9, 20, 10, 22, "#")                  # pilar-trampolín en el foso (el cristal de rebote va encima, ver objetos.py)
r.rect(12, 9, 21, 23, "#")                  # cornisa alta (10 tiles sobre el piso)
r.rect(22, 2, 23, 8, ".")
r.put(1, 18, "C")
r.entry = ("L", 19)
r.exit = ("R", 9)
r.skill = "Lanzamiento suelo → pared baja, caída al foso sobre un cristal de rebote (marea de ácido) y dash recargado hasta la cornisa"
r.notes = ["La cornisa está 10 tiles arriba: ni salto + dash (≈9) la alcanza y su cara es roca (no se escala).",
           "Azul en la pared clara baja, naranja en el piso claro. Entras caminando (12 u/s mínimos) y sales disparado a la derecha,",
           "cayendo hacia el foso: en el centro hay un pilar con un CRISTAL DE REBOTE fuerte (22 u/s) que te lanza hacia arriba y recarga el dash;",
           "dash ↗ en lo alto y a la cornisa. La MAREA DE ÁCIDO del foso sube y baja: hay que esperar en el piso de salida a que baje antes de entrar al portal.",
           "Quedarse corto = ácido."]
r.time_est = 30


def sol12(s, dash_delay=0.0):
    yield from run_to(s, 7.0, 1)
    yield from T.hold(s, 0, 0, 0.15)
    yield from T.fire(s, "blue", 3.05, 9.5)
    yield from T.fire(s, "orange", 5.5, 4.95)
    yield from esperar(s, "12", 1.3)                 # marea: esperar a que el foso esté bajo
    yield from run_to(s, 5.5, -1)
    yield from T.until(s, lambda q: q.teleports > 0, -1, 0, 2)
    yield from T.until(s, rebote_hecho, 1, 0, 3)     # cae sobre el cristal del pilar
    yield from T.until(s, rising_done, 1, 0, 3)
    yield from T.wait(s, dash_delay)
    yield from T.dash(s, 1, 1, 1)
    yield from T.until(s, gnd, 1, 0, 4)
    yield from run_to(s, 25, 1)


r.solution = sol12

r = room("13", "Pilares del Abismo", "C", "Agilidad", 36, 14)
r.frame(top=2)
r.rect(0, 9, 3, 13, "#")
r.rect(4, 12, 33, 13, "~")
r.rect(7, 9, 7, 13, "#")                    # pilar 1 (1 tile)
r.rect(11, 7, 12, 13, "#")                  # pilar 2
r.rect(16, 8, 16, 13, "#")                  # pilar 3 (1 tile)
r.put(19, 4, "B")                           # murciélago sobre el hueco
r.rect(22, 6, 23, 13, "#")                  # pilar 4
r.rect(34, 7, 35, 13, "#")                  # repisa de salida
r.put(1, 8, "C")
r.put(21, 3, "G")
r.entry = ("L", 9)
r.exit = ("R", 7)
r.skill = "Saltos rítmicos a pilares de 1 tile sobre ácido; el murciélago obliga a gastar el dash (↗ por encima o a través: lo mata y recarga)"
r.notes = ["Pilares de 1 y 2 tiles a alturas alternadas. Entre el pilar 3 y el 4 patrulla un murciélago justo en el arco del salto completo.",
           "Ningún salto sin dash pasa (los bajos no llegan, los altos chocan con él): dash ↗ por encima o atravesándolo, que lo mata y RECARGA el dash.",
           "Del pilar 4 a la salida hay 10 tiles: obligatorio salto + dash. Quien gastó el dash en el murciélago lo tiene de vuelta."]
r.time_est = 30


def sol13(s):
    yield from esperar(s, "13", 1.9, y_max=4.5)       # marea: primer grupo (pilar 1 → pilar 2 seguro)
    yield from jump_at(s, 3.5, 1, 0.15)
    yield from steer(s, 7.5, gnd)
    yield from jump_at(s, 7.5, 1, 0.35)
    yield from steer(s, 11.9, gnd)
    yield from esperar(s, "13", 1.9, y_max=5.5)       # pilar 2 es de los altos: se espera ahí a que baje el ácido
    yield from jump_at(s, 12.6, 1, 0.15)
    yield from steer(s, 16.5, gnd)
    yield from jump_at(s, 16.5, 1, 0.6)
    yield from T.wait(s, 0.1)
    yield from T.dash(s, 1, 1, 1)
    yield from steer(s, 22.9, gnd)
    yield from jump_at(s, 23.6, 1, 0.6)
    yield from T.until(s, rising_done, 1)
    yield from T.dash(s, 1, 0, 1)
    yield from T.until(s, gnd, 1, 0, 3)
    yield from run_to(s, 37, 1)


r.solution = sol13

r = room("14", "Ascenso Nocturno", "C", "Agilidad", 24, 30)
r.frame(top=2, right=2)
r.rect(0, 26, 5, 29, "#")
r.rect(6, 27, 21, 29, "~")
r.rect(8, 14, 9, 26, "W")                   # muro húmedo 1
r.rect(8, 27, 9, 29, "~")
r.rect(15, 6, 16, 26, "W")                  # muro húmedo 2
r.rect(14, 9, 14, 10, "<")                  # cristal en la cara del muro 2
r.put(11, 7, "B")                           # murciélago junto al cristal
r.rect(17, 6, 21, 26, "#")
r.rect(22, 2, 23, 5, ".")
r.put(1, 25, "C")
r.entry = ("L", 26)
r.exit = ("R", 6)
r.skill = "Subida por paredes únicas; saltar el cristal de la pared con wall jump hacia atrás + dash ↗ (y el murciélago en medio)"
r.notes = ["Salto al muro húmedo 1 y subida por pared única hasta su cima.",
           "Salto largo al muro 2 rozando por debajo al murciélago (el arco completo pasa a medio tile de él).",
           "A media altura la cara del muro 2 tiene cristal (2 tiles): wall jump hacia atrás justo debajo y dash ↗ de vuelta",
           "a la pared por encima del cristal; el dash atraviesa al murciélago (lo mata). Luego seguir subiendo hasta la salida."]
r.time_est = 35


def sol14(s, kick_y=15.0, d1=0.32):
    yield from jump_at(s, 5.4, 1, 0.6)
    yield from T.until(s, touching, 1, 0, 3)
    yield from kick_up_single(s, 1, lambda q: feet(q) > 16.3)
    yield from T.until(s, gnd, 1, 0, 2)
    yield from steer(s, 8.5, lambda q: abs(q.vx) < 0.5 and abs(q.x - 8.5) < 0.15, 2)
    yield from T.jump(s, 1, 0.6)
    yield from T.until(s, touching, 1, 0, 3)
    yield from kick_up_single(s, 1, lambda q: touching(q) and feet(q) > kick_y)
    yield from T.jump(s, -1, 0.6)
    yield from T.wait(s, d1)
    yield from T.dash(s, 1, 1, 1)
    yield from climb_out(s, 1, 24)
    yield from run_to(s, 25, 1)


r.solution = sol14

r = room("15", "Nido de Baba", "C", "Agilidad", 28, 16)
r.frame(top=2)
r.rect(0, 11, 3, 15, "#")
r.rect(4, 13, 27, 15, "~")
r.rect(4, 3, 18, 3, "#")                    # techo bajo con cristal: no hay arco alto
r.rect(4, 4, 18, 4, "v")
r.rect(9, 11, 9, 15, "#")                   # pilar-trampolín (cristal de rebote encima, ver objetos.py)
r.rect(15, 11, 15, 15, "#")                 # pilar de 1 tile con la baba encima
r.put(15, 10, "S")
r.rect(22, 8, 27, 15, "#")                  # repisa de salida (checkpoint)
r.put(24, 7, "C")
r.put(1, 10, "C")
r.entry = ("L", 11)
r.exit = ("R", 8)
r.skill = "Cadena cristal de rebote → baba (recarga) → dash ↗ sobre la marea de ácido"
r.notes = ["Del borde al primer pilar hay 5 tiles: se salta al CRISTAL DE REBOTE (↗ suave) y te devuelve el dash.",
           "Del pilar a la baba hay 6 tiles: caer sobre ella (rebota y recarga) y de ahí dash ↗ a la repisa 3 tiles más alta.",
           "Sin el cristal no se llega a la baba (11 tiles). Techo de cristal encima: nada de arcos altos.",
           "MAREA DE ÁCIDO (ciclo): los pilares quedan bajo el ácido cuando sube; hay que esperar en la repisa de entrada.",
           "CHECKPOINT obligatorio sobre la repisa de salida (antes de la sala larga 16)."]
r.time_est = 25


def sol15(s, hold=0.3, d2=0.1):
    yield from esperar(s, "15", 2.9, y_max=S_Y15)           # marea: pilares secos durante todo el cruce
    yield from jump_at(s, 3.8, 1, hold)
    yield from T.until(s, rebote_hecho, 1, 0, 3)
    t1 = s.t
    yield from steer(s, 15.5, lambda q: q.vy > 5 and q.t > t1 + 0.3, 3)
    yield from T.wait(s, d2)
    yield from T.dash(s, 1, 1, 1)
    yield from T.until(s, gnd, 1, 0, 3)
    yield from run_to(s, 29, 1)


S_Y15 = 4.6                                  # nivel del ácido (y mundo) bajo el cual los pilares (techo en fila 11) están secos
r.solution = sol15

r = room("16", "Travesía del Viento", "C", "Híbrido", 72, 18)
r.frame(top=2)
r.rect(0, 13, 3, 17, "#")
r.rect(4, 15, 71, 17, "~")
# --- 1ª mitad: ritmo sobre ácido
r.rect(7, 12, 8, 17, "#")                   # P1
r.rect(12, 11, 12, 17, "#")                 # P2 (1 tile)
r.rect(16, 12, 17, 17, "#")                 # P3
r.rect(21, 10, 21, 17, "#")                 # P4 (1 tile)
r.rect(25, 6, 29, 6, "v")                   # cristal colgante sobre el hueco largo
r.rect(25, 2, 29, 5, "#")
r.rect(30, 11, 31, 17, "#")                 # P5
r.rect(22, 4, 24, 4, "=")                   # andamio alto secreto
r.put(23, 3, "G")
# --- checkpoint central bajo el techo colgante
r.rect(32, 2, 39, 7, "#")
r.rect(33, 12, 38, 17, "#")
r.put(35, 11, "C")
# --- 2ª mitad: portal + dash
r.rect(43, 13, 45, 17, "#")                 # islote
r.rect(43, 13, 45, 13, "P")                 # piso claro del islote
r.rect(50, 5, 59, 17, "#")                  # acantilado (8 sobre el islote)
r.rect(52, 1, 54, 1, "P")                   # techo claro sobre el acantilado
r.rect(69, 7, 71, 17, "#")                  # repisa de salida
r.put(1, 12, "C")                            # farol de entrada: morir en la 1ª mitad regresa aquí, no al centro
r.entry = ("L", 13)
r.exit = ("R", 7)
r.skill = "1ª mitad: ritmo de saltos y salto corto + dash bajo cristal. 2ª mitad: portal piso → techo y dash final"
r.notes = ["Sala larga dividida por un CHECKPOINT al centro, bajo el techo colgante.",
           "1ª mitad: pilares de 1-2 tiles a alturas alternadas; el hueco largo (8) tiene cristal colgante: salto corto + dash.",
           "SECRETO: andamio alto sobre el pilar 4 (salto + dash ↑) con una GEMA.",
           "2ª mitad: desde el checkpoint se ve el piso claro del islote y el techo claro sobre el acantilado (8 tiles, inalcanzable).",
           "Azul al islote, naranja al techo, salto al islote: al tocarlo apareces arriba. Remate: 9 tiles de ácido con salto + dash."]
r.time_est = 60


def sol16(s):
    yield from esperar(s, "16", 1.9, y_max=5.7)        # marea: pilares 1-2 (el 2 es seguro)
    yield from jump_at(s, 3.6, 1, 0.2)
    yield from steer(s, 7.8, gnd)
    yield from jump_at(s, 8.6, 1, 0.3)
    yield from steer(s, 12.5, gnd)
    yield from esperar(s, "16", 1.9, y_max=5.7)        # pilar 2 (alto): esperar ahí
    yield from jump_at(s, 12.6, 1, 0.15)
    yield from steer(s, 16.6, gnd)
    yield from jump_at(s, 17.6, 1, 0.35)
    yield from steer(s, 21.5, gnd)
    yield from esperar(s, "16", 1.8, y_max=5.7)        # pilar 4 (alto): esperar ahí antes del dash por el cristal
    yield from jump_at(s, 21.6, 1, 0.12)
    yield from T.wait(s, 0.08)
    yield from T.dash(s, 1, 0, 1)
    yield from steer(s, 30.8, gnd)
    yield from jump_at(s, 31.6, 1, 0.3)
    yield from T.until(s, gnd, 1, 0, 3)
    yield from run_to(s, 38.0, 1)
    yield from T.hold(s, 0, 0, 0.2)
    yield from T.fire(s, "blue", 44.5, 4.95)
    yield from T.fire(s, "orange", 53.5, 16.05)
    yield from jump_at(s, 38.6, 1, 0.5)
    yield from steer(s, 44.5, lambda q: q.teleports > 0)
    yield from T.until(s, gnd, 0, 0, 3)
    yield from run_to(s, 59.6, 1)
    yield from T.jump(s, 1, 0.6)
    yield from T.until(s, rising_done, 1)
    yield from T.dash(s, 1, 0, 1)
    yield from T.until(s, gnd, 1, 0, 3)
    yield from run_to(s, 73, 1)


r.solution = sol16


# =============================================================================
# ZONA D · OJOS ARCANOS — portales como herramienta de inercia
# =============================================================================

r = room("17", "Ojos Gemelos", "D", "Híbrido", 28, 20)
r.frame(top=2)
r.rect(0, 7, 4, 19, "#")                    # repisa alta de entrada
r.rect(5, 17, 15, 19, "#")                  # fondo del pozo
r.rect(5, 17, 7, 17, "P")                   # piso claro A (caída)
r.rect(10, 17, 12, 17, "P")                 # piso claro B (impulso)
r.rect(8, 17, 9, 17, "~")                   # ácido entre las placas: caer ahí reinicia
r.rect(13, 17, 15, 17, "~")
r.rect(8, 2, 9, 9, "#")                     # roca colgante entre A y B
r.rect(16, 7, 17, 19, "#")                  # muro de cristal (11 tiles)
r.rect(16, 6, 17, 6, "^")
r.rect(18, 17, 27, 19, "#")                 # foso de salida (los cristales de rebote van aquí, ver objetos.py)
r.rect(24, 12, 27, 16, "#")                 # repisa de salida elevada (top en la fila 12): hay que rebotar para subir
r.put(1, 6, "C")
r.entry = ("L", 7)
r.exit = ("R", 12)
r.skill = "Piso → piso = impulso VERTICAL puro; en la cima, dash ↗ para pasar el muro de cristal y caída al foso con dos cristales de rebote que te suben a la salida"
r.notes = ["El muro de cristal mide 11 tiles: ni salto + dash desde el piso (≈9) ni saltar desde la repisa (la roca colgante",
           "obliga a pasar bajo y=9) lo superan.",
           "Azul en A, naranja en B (se apunta saltando desde el borde de la repisa). Te dejas caer a A (10 tiles):",
           "sales por B disparado hacia ARRIBA (piso→piso no da avance horizontal) y en la cima, dash ↗ (recargado) por encima del cristal.",
           "Del otro lado caes al FOSO de salida: dos CRISTALES DE REBOTE (↗ suave y ↑ fuerte) encadenados te suben a la repisa elevada (fila 12).",
           "MAREA DE ÁCIDO (ciclo) sobre el primer foso: hay que esperar en la repisa a que baje antes de tirarte al portal."]
r.time_est = 30


def sol17(s, dd=0.0, sx=21.5):
    yield from run_to(s, 4.4, 1)
    yield from T.hold(s, 0, 0, 0.1)
    yield from T.jump(s, 0, 0.6)
    yield from T.wait(s, 0.2)
    yield from T.fire(s, "blue", 6.5, 2.95)
    yield from T.fire(s, "orange", 11.5, 2.95)
    yield from T.until(s, gnd, 0, 0, 2)
    yield from esperar(s, "17", 1.4)                 # marea: foso libre durante la caída y el impulso
    yield from T.hold(s, 1, 0, 0.12)
    yield from T.until(s, lambda q: q.teleports > 0, 0, 0, 3)
    yield from T.until(s, rising_done, 0, 0, 3)
    yield from T.wait(s, dd)
    yield from T.dash(s, 1, 1, 1)
    yield from steer(s, sx, rebote_hecho, 4)        # caer al foso sobre el primer cristal (↗), luego el segundo (↑)
    yield from T.until(s, lambda q: q.vy < 3, 1, 0, 3)
    yield from T.until(s, gnd, 1, 0, 4)
    yield from run_to(s, 29, 1)


r.solution = sol17

r = room("18", "Mirada Lejana", "D", "Puzle", 32, 16)
r.frame(top=2)
r.rect(0, 11, 5, 15, "#")
r.rect(2, 11, 4, 11, "P")                   # piso claro de entrada
r.rect(6, 13, 31, 15, "~")
r.rect(17, 1, 25, 1, "P")                   # franja de techo claro sobre el lago
r.rect(19, 10, 19, 15, "#")                 # pilar a (1 tile)
r.rect(23, 9, 23, 15, "#")                  # pilar b (1 tile)
r.put(21, 6, "B")
r.rect(29, 9, 31, 15, "#")
r.put(1, 10, "C")
r.put(26, 4, "G")
r.entry = ("L", 11)
r.exit = ("R", 9)
r.skill = "Piso → techo con PUNTERÍA: el portal del techo decide dónde caes (pilares de 1 tile); murciélago entre pilares"
r.notes = ["La franja de techo claro mide 9 tiles; debajo solo hay dos pilares de 1 tile sobre el ácido.",
           "El portal del techo se abre donde apuntas: hay que ponerlo justo encima del pilar a (caes en vertical).",
           "Del pilar a al b (1 tile más alto): el murciélago tapa el arco → salto corto + dash ↗ que lo atraviesa (lo mata).",
           "Del pilar b a la salida: salto completo de 5 tiles."]
r.time_est = 30


def sol18(s, hop=0.1, dd=0.1, dy=1):
    yield from run_to(s, 5.3, 1)
    yield from T.hold(s, 0, 0, 0.15)
    yield from T.fire(s, "blue", 3.5, 4.95)
    yield from T.fire(s, "orange", 19.5, 14.05)
    yield from esperar(s, "18", 2.7, y_max=5.2)         # marea: los pilares quedan bajo el ácido; se espera en la repisa de entrada
    yield from T.until(s, lambda q: q.teleports > 0, -1, 0, 2)
    yield from steer(s, 19.5, gnd)
    yield from T.hold(s, 0, 0, 0.1)
    yield from T.jump(s, 1, hop)
    yield from T.wait(s, dd)
    yield from T.dash(s, 1, dy, 1)
    yield from steer(s, 23.5, gnd)
    yield from jump_at(s, 23.6, 1, 0.6)
    yield from T.until(s, gnd, 1, 0, 3)
    yield from run_to(s, 33, 1)


r.solution = sol18

r = room("19", "Caída Libre", "D", "Puzle", 24, 26)
r.frame(top=2, right=2)
r.rect(0, 2, 1, 20, "#")                    # muro izquierdo (sobre la entrada)
r.rect(1, 4, 1, 6, "P")                     # pared clara alta (mira a la derecha)
r.rect(0, 23, 8, 25, "#")                   # piso izquierdo
r.rect(6, 23, 8, 23, "P")                   # piso claro al fondo del carril de caída
r.rect(4, 10, 8, 10, "#")                   # techo bajo sobre la percha: no se salta el divisor
r.rect(2, 21, 4, 21, "=")                   # andamios de subida (fuera del carril x6-8)
r.rect(3, 19, 5, 19, "=")
r.rect(2, 17, 4, 17, "=")
r.rect(3, 15, 5, 15, "=")
r.rect(3, 13, 5, 13, "=")                   # percha (10 tiles sobre el portal)
r.rect(9, 9, 10, 25, "#")                   # divisor central
r.rect(9, 8, 10, 8, "^")
r.rect(11, 23, 23, 25, "#")                 # sección derecha
r.rect(22, 21, 23, 22, ".")
r.put(4, 22, "C")
r.entry = ("L", 23)
r.exit = ("R", 23)
r.skill = "Puzle de inercia: ganar velocidad cayendo 10 tiles y salir por una pared alta por encima del divisor"
r.notes = ["El divisor central (14 tiles) separa la sala. Andamios de madera llevan a una percha bajo un techo bajo",
           "(desde ahí no se puede saltar el divisor). El carril de caída (x6-8) está LIMPIO: nada de madera en medio.",
           "Azul en la pared clara alta (2-3 tiles por encima del cristal del divisor), naranja en el piso claro del carril.",
           "Te dejas caer desde la percha: entras a ~24 u/s y sales disparado a la derecha, por encima del divisor."]
r.time_est = 35


def sol19(s):
    yield from run_to(s, 5.0, 1)
    yield from T.hold(s, 0, 0, 0.15)
    yield from T.fire(s, "blue", 2.05, 20.5)
    yield from T.fire(s, "orange", 7.5, 2.95)
    yield from steer(s, 3.4, lambda q: abs(q.x - 3.4) < 0.15 and abs(q.vx) < 0.5)
    for target in (5, 7, 9, 11, 13):
        yield from T.jump(s, 0, 0.6)
        yield from T.until(s, lambda q: q.vy < 0 and feet(q) > target + 0.2, 0, 0, 2)
        yield from T.until(s, gnd, 0, 0, 2)
    # géiseres de la sección derecha: se espera en la percha a que los tres chorros estén apagados cuando el vuelo pase sobre ellos
    yield from esperar(s, "19", 0.1, libre=geiseres_libres("19", [(0, 1.62), (1, 1.74), (2, 1.9)], 0.12))
    s.marca = s.t
    yield from run_to(s, 6.2, 1)
    yield from T.until(s, lambda q: q.teleports > 0, 0.3, 0, 3)
    yield from T.until(s, gnd, 1, 0, 3)
    yield from run_to(s, 25, 1)


r.solution = sol19

r = room("20", "Embestida Arcana", "D", "Híbrido", 28, 18)
r.frame(top=2)
r.rect(0, 15, 17, 17, "#")                  # piso
r.rect(0, 9, 3, 14, "#")                    # bloque izquierdo
r.rect(3, 12, 3, 14, "P")                   # su cara derecha es clara (mira a la derecha)
r.rect(14, 15, 16, 15, "P")                 # piso claro (sale hacia ARRIBA)
r.rect(18, 15, 27, 17, "~")
r.rect(19, 5, 27, 6, "#")                   # cornisa alta (10 tiles sobre el piso)
r.rect(19, 7, 25, 7, "v")                   # su panza tiene cristal
r.rect(26, 7, 27, 17, "#")                  # muro derecho bajo la cornisa
r.put(9, 14, "C")
r.put(14, 3, "G")
r.entry = ("L", 9)
r.spawn_override = (0.6, 9.45)
r.exit = ("R", 5)
r.skill = "Dash contra la pared clara → el dash se REDIRIGE por el piso claro hacia arriba sin perder velocidad (22)"
r.notes = ["La cornisa está 10 tiles arriba del piso: salto + dash ↑ (≈9) no llega, y no hay paredes húmedas.",
           "Naranja en la cara clara del bloque, azul en el piso claro junto al ácido.",
           "Caminando hacia la pared sales a 12 u/s (subes ≈2 tiles). Pegado a ella y DASHEANDO, el dash se redirige:",
           "sales del piso hacia arriba a 22 u/s con el resto del dash y subes ≈11; arriba, el dash recargado te mete a la cornisa."]
r.time_est = 30


def sol20(s, dd=0.0):
    yield from T.until(s, gnd, 1, 0, 2)
    yield from run_to(s, 8.0, 1)
    yield from T.hold(s, 0, 0, 0.2)
    yield from T.fire(s, "orange", 3.95, 4.5)
    yield from T.fire(s, "blue", 15.5, 2.95)
    yield from steer(s, 5.5, lambda q: abs(q.x - 5.5) < 0.15 and abs(q.vx) < 0.3, 3)
    yield from esperar(s, "20", 1.0)                  # marea: el piso junto al portal azul se inunda; esperar a que baje
    yield from T.dash(s, -1, 0, 0)
    yield from T.until(s, lambda q: q.teleports > 0, 0, 0, 1)
    yield from T.until(s, rising_done, 0, 0, 3)
    yield from T.wait(s, dd)
    yield from T.dash(s, 1, 0, 1)
    yield from T.until(s, gnd, 1, 0, 3)
    yield from run_to(s, 29, 1)


r.solution = sol20

r = room("21", "Pilar Blanco", "D", "Híbrido", 32, 16)
r.frame(top=2)
r.rect(0, 9, 4, 15, "#")
r.rect(5, 13, 31, 15, "~")
r.rect(12, 6, 14, 15, "#")                  # pilar blanco ancho (3)
r.rect(12, 8, 12, 10, "P")                  # su cara izquierda es clara
r.rect(12, 5, 14, 5, "^")                   # cima de cristal: no se pisa
r.rect(26, 6, 31, 15, "#")                  # repisa derecha (6 de ancho)
r.rect(27, 1, 29, 1, "P")                   # techo claro sobre la repisa
r.put(1, 8, "C")
r.entry = ("L", 9)
r.exit = ("R", 6)
r.skill = "Disparo a mitad de vuelo: el techo lejano solo se ve desde lo alto del salto; entrar a la pared clara del pilar"
r.notes = ["Desde la repisa, el pilar tapa el techo claro lejano; solo se ve en lo alto del salto sobre el ácido.",
           "Azul a la cara clara del pilar (desde la repisa), salto hacia él y, en el aire, naranja al techo lejano.",
           "Entras de frente a la pared clara y caes por el techo sobre la repisa derecha. Si no disparas a tiempo: ácido.",
           "La cima del pilar es cristal: no sirve de escalón."]
r.time_est = 25


def sol21(s, fire_t=0.3):
    yield from run_to(s, 4.4, 1)
    yield from T.hold(s, 0, 0, 0.15)
    yield from T.fire(s, "blue", 12.05, 6.5)
    # marea + géiseres: esperar a que el ácido esté bajo y a que los chorros estén apagados cuando el arco pase sobre ellos
    yield from esperar(s, "21", 1.3, y_max=6.0, libre=geiseres_libres("21", [(0, 0.45), (1, 0.8)], 0.1))
    yield from run_to(s, 4.6, 1)
    yield from T.jump(s, 1, 0.6)
    yield from T.wait(s, fire_t)
    yield from T.fire(s, "orange", 28.5, 14.05)
    yield from T.until(s, lambda q: q.teleports > 0, 1, 0, 2)
    yield from T.until(s, gnd, 0, 0, 3)
    yield from run_to(s, 33, 1)


r.solution = sol21


# =============================================================================
# ZONA E · EL CORAZÓN DE LA GRUTA — maestría
# =============================================================================

r = room("22", "Corazón de Cristal", "E", "Híbrido", 64, 22)
r.frame(top=2)
r.rect(0, 17, 4, 21, "#")
r.rect(2, 17, 4, 17, "P")                   # piso claro de entrada
r.rect(5, 19, 63, 21, "~")
r.rect(8, 11, 9, 21, "W")                   # columna húmeda (mirador)
r.rect(14, 12, 16, 21, "#")                 # muro bajo de cristal: tapa la vista desde la entrada
r.rect(14, 11, 16, 11, "^")
r.rect(26, 12, 33, 21, "#")                 # bloque central (checkpoint)
r.put(29, 11, "C")
r.rect(24, 2, 35, 5, "#")                   # roca colgante sobre el bloque
r.rect(28, 5, 30, 5, "P")                   # techo claro
# --- 2ª mitad: los cuatro pilares
r.rect(37, 14, 37, 21, "#")                 # F1 (1 tile, más bajo)
r.rect(41, 9, 42, 21, "W")                  # F2: pilar húmedo alto (se escala)
r.rect(55, 14, 57, 21, "#")                 # F3: pilar con cima clara
r.rect(55, 14, 57, 14, "P")
r.rect(60, 4, 63, 21, "#")                  # repisa de salida (inalcanzable a pie)
r.rect(60, 1, 62, 1, "P")                   # techo claro sobre la salida
r.put(1, 16, "C")
r.put(37, 9, "G")
r.entry = ("L", 17)
r.exit = ("R", 4)
r.skill = "1ª mitad: subir al mirador húmedo para ver el techo claro (piso → techo). 2ª mitad: pilar bajo, pilar húmedo, salto + dash y portal rápido"
r.notes = ["1ª mitad (puzle-híbrido): desde la entrada el muro de cristal tapa el techo claro sobre el bloque central.",
           "Hay que saltar a la columna húmeda, subirla y desde su cima disparar al techo claro (ángulo hacia el bloque).",
           "Volver a la entrada y pisar el piso claro: caes sobre el bloque central (CHECKPOINT).",
           "2ª mitad: F1 pilar bajo de 1 tile → F2 pilar húmedo (escalar 5 tiles) → desde su cima se ven la cima clara de F3",
           "y el techo claro de la salida: disparar ambos, salto + dash hasta F3 (12 tiles) y al pisarlo apareces sobre la salida."]
r.time_est = 75


def sol22(s):
    yield from run_to(s, 4.4, 1)
    yield from T.hold(s, 0, 0, 0.15)
    yield from T.jump(s, 0, 0.6)
    yield from T.wait(s, 0.15)
    yield from T.fire(s, "blue", 3.0, 4.95)
    yield from T.until(s, gnd, 0, 0, 2)
    yield from esperar(s, "22", 1.3, y_max=4.2, idx=0)  # marea A (1ª mitad): foso libre hasta la cima del mirador
    yield from jump_at(s, 4.5, 1, 0.6)
    yield from climb_out(s, 1, 11, land_x=9.0)
    yield from steer(s, 9.3, lambda q: abs(q.x - 9.3) < 0.15 and abs(q.vx) < 0.3, 2)
    yield from T.fire(s, "orange", 29.0, 15.95)
    yield from esperar(s, "22", 1.4, y_max=6.5, idx=0)  # en la cima (a salvo) se espera a que baje para tirarse al portal
    yield from run_to(s, 8.2, -1)
    yield from T.jump(s, -1, 0.6)
    yield from steer(s, 3.0, lambda q: q.teleports > 0, 3)
    yield from T.until(s, gnd, 0, 0, 3)
    yield from esperar(s, "22", 1.4, y_max=7.2, idx=1)  # marea B (2ª mitad): desde el bloque central (a salvo)
    yield from run_to(s, 33.6, 1)
    yield from T.jump(s, 1, 0.3)
    yield from steer(s, 37.5, rebote_hecho)            # F1: el cristal de rebote lo lanza hacia arriba
    yield from steer(s, 41.6, gnd, 3)                  # y se cae sobre F2 (cima húmeda)
    yield from steer(s, 42.3, lambda q: abs(q.x - 42.3) < 0.15 and abs(q.vx) < 0.3, 2)
    yield from T.fire(s, "blue", 56.0, 7.95)
    yield from T.fire(s, "orange", 61.0, 20.05)
    yield from esperar(s, "22", 1.6, y_max=7.2, idx=1)  # F2 es la repisa segura: esperar a que baje para el último salto
    yield from run_to(s, 42.6, 1)
    yield from T.jump(s, 1, 0.6)
    yield from T.until(s, rising_done, 1)
    yield from T.dash(s, 1, 0, 1)
    yield from steer(s, 56.0, lambda q: q.teleports > 1, 3)
    yield from T.until(s, gnd, 0, 0, 3)
    yield from run_to(s, 65, 1)


r.solution = sol22

r = room("23", "La Prueba", "E", "Híbrido", 32, 26)
r.frame(top=2)
r.rect(0, 23, 4, 25, "#")
r.rect(5, 24, 31, 25, "~")
r.rect(5, 6, 6, 17, "W")                    # chimenea de 4 sobre ácido (se entra por debajo)
r.rect(11, 6, 11, 23, "W")
r.rect(12, 6, 12, 22, "#")                  # cara derecha de roca (no frena la caída)
r.rect(13, 23, 15, 23, "P")                 # piso claro al fondo del pozo
r.rect(13, 20, 13, 22, ">")                 # cristales en la pared izquierda del pozo: si no abriste el portal, no te quedas atorado
r.rect(12, 23, 12, 25, "#")
r.rect(13, 24, 15, 25, "#")
r.rect(16, 14, 16, 25, "#")                 # pared del pozo (baja, no tapa la vista)
r.rect(20, 18, 22, 25, "#")                 # pilar derecho (3 de ancho)
r.rect(20, 18, 22, 18, "P")                 # su cima es clara
r.rect(26, 5, 31, 25, "#")                  # salida alta
r.put(1, 22, "C")
r.put(8, 8, "G")
r.entry = ("L", 23)
r.exit = ("R", 5)
r.skill = "Prueba final: chimenea sobre ácido → salto al pozo disparando DOS portales en el aire → impulso vertical → dash recargado"
r.notes = ["1) Se entra a la chimenea por debajo de la columna izquierda (salto largo a la pared derecha) y se suben 15 tiles de wall jumps sobre ácido.",
           "2) Desde la cima te lanzas al pozo de la derecha y, CAYENDO, disparas azul al piso claro del fondo y naranja a la cima",
           "   clara del pilar derecho (desde arriba no se ven: la roca tapa el ángulo).",
           "3) Entras al fondo a ~24 u/s y sales disparado HACIA ARRIBA por el pilar; en lo alto, dash ↗ recargado a la salida.",
           "La salida está 13 tiles arriba del pilar y 13 tiles a la derecha de la chimenea: solo se llega así."]
r.time_est = 60


def sol23(s, f1=0.12, f2=0.2, dd=0.0):
    yield from jump_at(s, 4.4, 1, 0.6)
    yield from kick_up_single(s, 1, lambda q: touching(q) and feet(q) > 9.5)
    yield from climb(s, 1, lambda q: feet(q) > 15.5 and touching(q) and q.x > 9)
    yield from climb_out(s, 1, 20, land_x=12.0)
    yield from steer(s, 12.0, lambda q: abs(q.x - 12.0) < 0.15 and abs(q.vx) < 0.3, 2)
    yield from T.jump(s, 1, 0.3)
    yield from T.until(s, lambda q: q.x > 13.2, 1, 0, 2)
    s.inp.mx = 0
    yield from T.wait(s, f1)
    yield from T.fire(s, "blue", s.x, 2.95)
    yield from T.wait(s, f2)
    yield from T.fire(s, "orange", 21.5, 7.95)
    yield from steer(s, 14.5, lambda q: q.teleports > 0, 3)
    yield from T.until(s, rising_done, 0, 0, 3)
    yield from T.wait(s, dd)
    yield from T.dash(s, 1, 1, 1)
    yield from T.until(s, gnd, 1, 0, 3)
    yield from run_to(s, 33, 1)


r.solution = sol23

r = room("24", "Santuario del Cascabel", "E", "Descanso", 24, 14)
r.frame(top=2)
r.rect(0, 11, 23, 13, "#")
r.rect(5, 10, 6, 10, "=")
r.rect(17, 10, 18, 10, "=")
r.put(12, 10, "M")                          # meta
r.put(2, 10, "C")
r.entry = ("L", 11)
r.exit = None
r.skill = "Ninguna: sala de recompensa"
r.notes = ["Sala serena: sin peligros, cristales de decoración y luz suave. Al centro, el altar con la meta (LevelGoal).",
           "Al tocarla: pantalla de Nivel Completado con gemas x/10, tiempo y muertes."]
r.time_est = 10


def sol24(s):
    yield from run_to(s, 12.5, 1)


r.solution = sol24
