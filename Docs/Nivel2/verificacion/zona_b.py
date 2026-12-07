# -*- coding: utf-8 -*-
"""Zona B · Escalera Rota — orbes, burbujas, engranes, contrapesos y aplastadores (salas 08-15)."""
from plano2 import (room, feet, gnd, run_to, jump_at, land, steer, settle, rising_done, wait_phase, hop,
                    climb_out, chimney, touching)
import tas as T
import sim as S

# -----------------------------------------------------------------------------
r = room("08", "Cámara del Éter", "B", "Descanso", 24, 16)
r.legacy = "06"
r.frame(top=2)
r.rect(0, 13, 23, 15, "#")                   # piso seguro
r.rect(15, 3, 23, 12, "#")                   # bloque de salida (10 tiles)
r.put(5, 10, "o")                            # orbe de práctica sobre el piso
r.put(12, 6, "o")                            # orbe de la subida
r.put(1, 12, "C")
r.entry = ("L", 13)
r.exit = ("R", 3)
r.skill = "Orbe de Éter: recarga el dash en el aire (salto + dash ↑ → orbe → dash ↗)"
r.new = ["Orbe de Éter"]
r.notes = ["Sala de respiro: nada mata. El primer orbe flota bajo, para ver que tocarlo devuelve el dash (el gato brilla).",
           "El bloque de salida mide 10 tiles: el salto + dash ↑ solo sube 9. Atravesar el segundo orbe durante el dash ↑",
           "devuelve el dash y un dash ↗ deja arriba. Los orbes reaparecen a los 2.5 s."]
r.time_est = 15


def sol08(s):
    yield from settle(s, 5.5)
    yield from T.dash(s, 0, 1)
    yield from T.until(s, lambda q: any(e[0] == "orbe" for e in q.events), 0, 0, 2)
    yield from land(s, 0)
    yield from settle(s, 12.5)
    yield from T.jump(s, 0, 0.6)
    yield from T.until(s, rising_done, 0)
    yield from T.dash(s, 0, 1)
    yield from T.until(s, lambda q: not q.dashing and q.charges > 0, 0, 0, 1)
    yield from T.until(s, lambda q: q.vy <= 1.0, 0)
    yield from T.dash(s, 1, 1, 1)
    yield from land(s, 1)
    yield from run_to(s, 25, 1)


r.solution = sol08

# -----------------------------------------------------------------------------
r = room("10", "Escalera Rota", "B", "Agilidad", 24, 26)
r.legacy = "07"
r.frame(top=2)
r.rect(0, 23, 23, 25, "#")                   # fondo (caer no mata, pero se repite la subida)
r.rect(4, 21, 6, 21, "X")                    # escalón 1
r.put(7, 15, "o")
r.rect(11, 13, 13, 13, "X")                  # escalón 2
r.put(14, 7, "o")
r.rect(17, 7, 19, 7, "#")                    # descanso firme
r.rect(20, 3, 23, 22, "#")                   # muro de salida
r.rect(7, 22, 19, 22, "^")
r.put(1, 22, "C")
r.entry = ("L", 23)
r.exit = ("R", 3)
r.skill = "Subir 20 tiles encadenando dash ↑ → orbe → dash ↗ entre escalones que se desmoronan"
r.notes = ["Escalón suelto, orbe, escalón suelto, orbe y descanso firme; de ahí salto + dash ↗ a la cornisa.",
           "Cada orbe está donde termina el dash anterior: el ritmo es salto, dash, orbe, dash.",
           "Caer devuelve al fondo (pinchos en el centro): la subida es corta pero no perdona."]
r.time_est = 20


def sol10(s):
    yield from hop(s, 3.2, 5.4, 0.5)
    yield from up_orb_diag(s)
    yield from steer(s, 12.0, gnd, 3)
    yield from settle(s, 12.0, 1)
    yield from up_orb_diag(s)
    yield from steer(s, 18.0, gnd, 3)
    yield from settle(s, 18.0, 1)
    yield from T.jump(s, 1, 0.6)
    yield from T.until(s, rising_done, 1)
    yield from T.dash(s, 1, 1, 1)
    yield from land(s, 1)
    yield from run_to(s, 25, 1)


def up_orb_diag(s):
    """Salto vertical, dash ↗ hasta el orbe y otro dash ↗ en el punto alto."""
    yield from T.jump(s, 0, 0.6)
    yield from T.until(s, rising_done, 0)
    yield from T.dash(s, 1, 1, 0)
    yield from T.until(s, lambda q: q.charges > 0, 0, 0, 1)
    yield from T.until(s, lambda q: not q.dashing and q.vy <= 1.0, 0, 0, 1)
    yield from T.dash(s, 1, 1, 0)
    yield from T.until(s, lambda q: not q.dashing, 0, 0, 1)


r.solution = sol10

# -----------------------------------------------------------------------------
r = room("11", "El Montacargas", "B", "Agilidad", 26, 26)
r.legacy = "08"
r.frame(top=2)
r.rect(0, 23, 25, 25, "#")
r.rect(11, 5, 25, 22, "#")                   # torre de la salida (cima a 18 tiles del piso)
r.rect(7, 23, 9, 23, ".")                    # foso del engrane (a ras de piso)
r.add("gear", a=(7, 23), b=(7, 15), w=3)
r.put(1, 22, "C")
r.entry = ("L", 23)
r.exit = ("R", 5)
r.skill = "Engrane elevador: saltar justo cuando frena para salir disparado hasta la cornisa"
r.new = ["Engrane elevador"]
r.notes = ["El engrane descansa a ras de piso; al pisarlo sale disparado 8 tiles hacia arriba (20 u/s) y frena en seco.",
           "Saltar mientras sube (o justo al frenar) suma su impulso: el salto llega 11 tiles. Quieto arriba, el salto + dash",
           "solo sube 9 y no alcanza la cornisa (10 tiles). El engrane regresa despacio para reintentar."]
r.time_est = 12


def sol11(s):
    yield from settle(s, 8.5)
    yield from T.until(s, lambda q: q.movers[0].state == "go" and q.movers[0].y > 9.6, 0, 0, 3)
    yield from T.jump(s, 1, 0.6)
    yield from T.until(s, lambda q: gnd(q) and q.x > 11.5, 1, 0, 3)
    yield from run_to(s, 27, 1)


r.solution = sol11

# -----------------------------------------------------------------------------
r = room("12", "Sala de Pesas", "B", "Puzle", 26, 22)
r.legacy = "09"
r.frame(top=2)
r.rect(0, 19, 25, 21, "#")
r.rect(3, 7, 3, 18, "W")                     # muro de enredadera: se trepa hasta la pesa izquierda
r.rect(22, 5, 25, 18, "#")                   # salida alta
r.add("counter", a=(4, 6, 3), b=(18, 16, 3), travel=12)
r.put(14, 18, "Y")
r.put(5, 3, "G")
r.put(1, 18, "C")
r.entry = ("L", 19)
r.exit = ("R", 5)
r.skill = "Contrapeso: decidir hasta dónde bajar una plataforma para que la otra quede a la altura justa"
r.new = ["Contrapeso", "Resorte"]
r.notes = ["Dos plataformas colgadas de la misma cadena: la que pisas baja (4 u/s) y la otra sube. Se quedan donde las dejas.",
           "Al entrar, la izquierda está arriba y la derecha abajo. Se trepa el muro de enredadera y se salta a la izquierda (GEMA encima).",
           "Bajarla toda deja la derecha demasiado alta; hay que saltar a medio camino para dejarla a media altura.",
           "Desde el piso, el resorte + dash ↗ llega a la plataforma derecha, y de ella un salto + dash a la salida.",
           "Si se baja de más: R reinicia la sala y las pesas vuelven a su lugar."]
r.time_est = 30


def sol12(s):
    yield from run_to(s, 2.0, 1)
    yield from T.jump(s, 1, 0.6)
    for _ in range(14):
        yield from T.until(s, lambda q: touching(q) or (gnd(q) and feet(q) > 14.9), 1, 0, 3)
        if gnd(s) and feet(s) > 14.9:
            break
        last = feet(s) > 12.8
        yield from T.jump(s, -1, 0.6)
        yield from T.wait(s, 0.16)
        s.inp.mx = 1
        if last:
            yield from T.until(s, lambda q: feet(q) > 15.1 or touching(q), 1, 0, 2)
            if not touching(s):
                break
    yield from settle(s, 3.5, 2)
    yield from T.jump(s, 1, 0.5)
    yield from steer(s, 5.4, lambda q: gnd(q) and q.riding is not None, 2)
    yield from T.jump(s, 0, 0.6)
    yield from T.until(s, lambda q: q.gems[0][2], 0, 0, 1.5)
    yield from steer(s, 5.4, lambda q: gnd(q) and q.riding is not None, 2)
    yield from T.until(s, lambda q: q.movers[1].y + 1 >= 10.6, 0, 0, 6)
    yield from T.jump(s, 1, 0.3)
    yield from steer(s, 12.0, gnd, 3)
    yield from settle(s, 12.8)
    yield from run_to(s, 14.4, 1)
    s.inp.mx = 0
    yield from T.until(s, lambda q: any(e[0] == "resorte" for e in q.events), 0, 0, 2)
    yield from T.until(s, lambda q: q.vy < 0.5, 0, 0, 2)
    yield from T.dash(s, 1, 1, 1)
    yield from steer(s, 20.2, gnd, 3)
    yield from T.jump(s, 1, 0.6)
    yield from T.until(s, rising_done, 1)
    yield from T.dash(s, 0, 1, 1)
    yield from T.until(s, lambda q: gnd(q) and q.x > 22.2, 1, 0, 3)
    yield from run_to(s, 27, 1)


r.solution = sol12

# -----------------------------------------------------------------------------
r = room("13", "Pozo de Aplastadores", "B", "Agilidad", 26, 26)
r.legacy = "10"
r.frame(top=2)
r.rect(0, 23, 25, 25, "#")
r.rect(5, 12, 5, 21, "W")                    # chimenea: muro izquierdo
r.rect(10, 12, 10, 21, "W")                  # chimenea: muro derecho
r.rect(11, 12, 25, 22, "#")                  # bloque bajo el pasillo
r.rect(0, 2, 10, 9, "#")                     # techo sobre la chimenea
r.rect(11, 2, 19, 4, "#")                    # techo del pasillo (abierto sobre el elevador)
r.rect(23, 5, 25, 11, "#")                   # muro de la salida (su cima es la salida)
r.add("crusher", c=14, r=7, w=3, h=2)        # aplastador del pasillo
r.add("crusher", c=20, r=5, w=3, h=2)        # aplastador elevador
r.put(12, 11, "C")
r.put(1, 22, "C")
r.entry = ("L", 23)
r.exit = ("R", 5)
r.skill = "Chimenea con muros de enredadera; dash bajo un aplastador y subirse a otro como elevador"
r.new = ["Aplastador"]
r.notes = ["Chimenea de 4 tiles entre dos muros W hasta el pasillo de arriba (checkpoint a media sala).",
           "En el pasillo, el primer aplastador cae en cuanto pasas por debajo: corriendo no da tiempo, con dash sí.",
           "El segundo aplastador es el elevador: se le hace caer, se espera a que toque el piso, se sube encima",
           "y al regresar a su lugar deja al gato en la salida."]
r.time_est = 25


def sol13(s):
    yield from run_to(s, 7.6, 1)
    yield from T.jump(s, 1, 0.6)
    yield from chimney(s, 1, lambda q: feet(q) > 13.6)
    yield from steer(s, 12.4, gnd, 2)
    yield from settle(s, 12.0)
    yield from run_to(s, 12.6, 1)
    yield from T.dash(s, 1, 0, 1)
    yield from T.until(s, lambda q: not q.dashing, 1)
    yield from settle(s, 18.2)
    yield from T.until(s, lambda q: q.movers[1].state in ("tell", "fall"), 1, 0, 3)
    yield from settle(s, 17.6)
    yield from T.until(s, lambda q: q.movers[1].state == "wait", 0, 0, 3)
    yield from T.jump(s, 1, 0.5)
    yield from steer(s, 20.5, lambda q: gnd(q) and q.riding is not None, 2)
    yield from T.until(s, lambda q: q.movers[1].state == "idle", 0, 0, 8)
    yield from run_to(s, 27, 1)


r.solution = sol13

# -----------------------------------------------------------------------------
r = room("14", "Rellano", "B", "Híbrido", 30, 22)
r.legacy = "11"
r.frame(top=2)
r.rect(0, 8, 4, 21, "#")                     # repisa de entrada (alta)
r.rect(5, 20, 13, 21, "#")                   # fondo del pozo
r.rect(6, 20, 9, 20, "P")                    # piso claro del pozo
r.rect(14, 12, 15, 21, "#")                  # pilar
r.rect(14, 12, 15, 12, "P")                  # cima clara del pilar
r.rect(16, 21, 26, 21, "^")
r.rect(18, 7, 23, 8, "#")                    # rellano intermedio
r.add("gear", a=(24, 7), b=(24, 3), w=3)
r.rect(27, 3, 29, 21, "#")                   # salida
r.put(17, 5, "o")
r.put(13, 3, "G")
r.put(1, 7, "C")
r.entry = ("L", 8)
r.exit = ("R", 3)
r.skill = "Portal vertical: caer al pozo y salir por la cima del pilar a toda velocidad; orbe y engrane para rematar"
r.notes = ["Naranja en la cima clara del pilar desde la repisa; el piso claro del pozo no se ve desde arriba: se salta al pozo y se dispara el azul en plena caída.",
           "Desde la repisa alta el gato cae 12 tiles y llega al portal a 24 u/s: sale por el pilar con la misma velocidad",
           "y sube casi 10 tiles hasta el rellano. Sin el portal, el pilar y el rellano quedan fuera de alcance.",
           "El engrane del rellano sube hasta la salida (ya sin prisa: aquí solo es elevador).",
           "GEMA en el aire, sobre el pozo: al salir disparado hay que irse a la izquierda para tomarla; el regreso",
           "al rellano ya no alcanza sin el dash ↗. El orbe sobre el hueco devuelve el dash a quien ya lo gastó."]
r.time_est = 25


def sol14(s):
    yield from settle(s, 4.4)
    yield from T.fire(s, "orange", 14.9, 9.9)
    yield from run_to(s, 5.0, 1)
    yield from steer(s, 7.8, lambda q: q.y < 11.0, 2)
    yield from T.fire(s, "blue", 7.8, 1.9)
    yield from steer(s, 7.8, lambda q: q.teleports > 0, 3)
    yield from steer(s, 13.4, lambda q: q.gems[0][2], 1.5)
    yield from T.until(s, lambda q: q.x > 15.0, 1, 0, 1.5)
    yield from T.dash(s, 1, 1, 1)
    yield from steer(s, 20.5, gnd, 3)
    yield from settle(s, 25.4)
    yield from T.until(s, lambda q: q.movers[0].state == "pause", 0, 0, 3)
    yield from run_to(s, 31, 1)


r.solution = sol14

# =============================================================================
# Salas nuevas del rediseño
# =============================================================================
r = room("09", "Nido de Burbujas", "B", "Agilidad", 30, 26)
r.beat = "presentar"
r.frame(top=2)
r.rect(0, 23, 29, 25, "#")                   # piso seguro
r.rect(0, 2, 29, 5, "#")                     # bóveda baja
r.rect(14, 9, 29, 22, "#")                   # cornisa de salida (14 sobre el piso)
r.add("bubble", c=5, r=21)
r.add("bubble", c=5, r=7)
r.put(1, 22, "C")
r.entry = ("L", 23)
r.exit = ("R", 9)
r.skill = "Burbuja de Éter: te atrapa, apuntas y sales disparado a 24 u/s (↑ y luego →)"
r.new = ["Burbuja de Éter"]
r.notes = ["Sala sin muerte. La primera burbuja flota a ras del piso: un salto corto y te atrapa 0.2 s.",
           "Mientras estás adentro, la dirección que sostengas es la del disparo (8 direcciones); sale a 24 u/s sin gravedad",
           "durante 0.3 s y conserva la velocidad. ↑ lleva a la segunda burbuja; desde ahí → cruza sobre la cornisa.",
           "La cornisa está 14 tiles sobre el piso: ni el salto + dash ↑ (9) alcanza. Las burbujas reaparecen en 1 s."]
r.time_est = 10


def sol09(s):
    yield from settle(s, 4.2)
    yield from T.jump(s, 1, 0.2)
    yield from T.until(s, lambda q: q.captured is not None, 1, 0, 1)
    yield from T.until(s, lambda q: q.captured is None, 0, 1, 1)
    yield from T.until(s, lambda q: q.captured is not None, 0, 1, 2)
    yield from T.until(s, lambda q: q.captured is None, 1, 0, 1)
    yield from T.until(s, lambda q: gnd(q) and q.x > 14.5, 1, 0, 3)
    yield from run_to(s, 31, 1)


r.solution = sol09

# -----------------------------------------------------------------------------
r = room("15", "Tiro de Burbujas", "B", "Híbrido", 40, 24)
r.beat = "combinar"
r.frame(top=2)
r.rect(0, 16, 5, 23, "#")                    # repisa de entrada
r.rect(6, 23, 36, 23, "^")                   # foso de pinchos
r.rect(20, 2, 20, 11, "#")                   # muro del campanil
r.rect(20, 12, 20, 15, "P")                  # cara clara (mira a la izquierda)
r.rect(20, 16, 20, 22, "H")                  # rejas: el rayo pasa
r.rect(26, 18, 28, 22, "#")                  # pilar con la cima clara
r.rect(26, 18, 28, 18, "P")
r.rect(37, 5, 39, 23, "#")                   # salida
r.add("bubble", c=12, r=14)
r.add("bubble", c=34, r=7)
r.put(30, 7, "o")
r.put(1, 15, "C")
r.entry = ("L", 16)
r.exit = ("R", 5)
r.skill = "Cadena sin piso: burbuja → portal → orbe → burbuja"
r.notes = ["Desde la repisa se ve todo: azul en la cara clara del muro y naranja en la cima del pilar, entre las rejas.",
           "La primera burbuja dispara → a 24 u/s directo al portal azul: el gato sale por el pilar hacia arriba a la misma",
           "velocidad. En lo alto, dash → por el orbe (recarga) y otro dash → a la segunda burbuja, que lanza ↗ a la salida.",
           "El muro llega del techo a las rejas: la única puerta es el portal. Nada de esto toca el piso."]
r.time_est = 16


def sol15(s):
    yield from settle(s, 4.5)
    yield from T.fire(s, "blue", 19.95, 10.0)
    yield from T.fire(s, "orange", 28.5, 5.9)
    yield from run_to(s, 5.5, 1)
    yield from T.jump(s, 1, 0.6)
    yield from T.until(s, lambda q: q.captured is not None, 1, 0, 1)
    yield from T.until(s, lambda q: q.captured is None, 1, 0, 1)
    yield from T.until(s, lambda q: q.teleports > 0, 0, 0, 2)
    yield from T.until(s, lambda q: q.vy < 0.5, 0, 0, 2)
    yield from T.dash(s, 1, 0, 0)
    yield from T.until(s, lambda q: any(e[0] == "orbe" for e in q.events), 0, 0, 1)
    yield from T.until(s, lambda q: not q.dashing, 0, 0, 1)
    yield from T.dash(s, 1, 0, 0)
    yield from T.until(s, lambda q: q.captured is not None, 0, 0, 1)
    yield from T.until(s, lambda q: q.captured is None, 1, 1, 1)
    yield from T.until(s, lambda q: gnd(q) and q.x > 37.2, 1, 0, 3)
    yield from run_to(s, 41, 1)


r.solution = sol15
