# -*- coding: utf-8 -*-
"""
Peligros y enemigos dinámicos del Nivel 1 (fuente de verdad). export_unity.py los escribe como "objects" en
Assets/_Juego/Levels/Nivel1/Nivel1_Salas.json y peligros.py los verifica contra las soluciones del simulador.

Coordenadas en tiles de la sala (columna x, fila y; fila 0 = techo), igual que el ASCII.
Anclas por tipo (el constructor del nivel las convierte a mundo):
  Bat, BounceCrystal, Crumbling, BreakableCrystal  -> centro de la celda (x, y)
  Slime, Beetle, Worm, Geyser                       -> piso de la celda (x, y)  (base abajo al centro)
  Stalactite, Spider                                -> borde superior de la celda (x, y), al centro (anclaje al techo)
  Boulder                                           -> CENTRO de la roca en tiles continuos (x, y)
  AcidTide                                          -> x = columna izquierda, w = ancho, low/high/floor = filas (línea de superficie)
Un parámetro omitido usa el valor por defecto del script de Unity. Ver Docs/Nivel1_v2/Peligros_y_Enemigos.md.
"""

OBJETOS = {
    # ---------------------------------------------------------------- Zona A · La Entrada
    "01": [],                                                                          # sala 1: nada nuevo
    "02": [
        {"type": "Stalactite", "x": 9, "y": 2, "n": 5, "range": 5.0, "warn": 0.4},      # sobre el primer aterrizaje: cae justo cuando llegas
        {"type": "Stalactite", "x": 15, "y": 2, "n": 4, "range": 1.1, "warn": 0.4},     # sobre el escalón: cae tras tu salto
    ],
    "03": [],                                                                          # lección pura de dash
    "04": [
        {"type": "Stalactite", "x": 3, "y": 2, "n": 6, "range": 3.0, "warn": 0.3},      # sobre la carrerilla: cae a tus talones
        {"type": "Worm", "x": 5, "y": 10, "range": 2.2, "warn": 0.45, "hold": 1.0, "interval": 1.5},   # primer gusano, junto al despegue
    ],
    "05": [
        {"type": "Crumbling", "x": 11, "y": 20, "n": 3, "warn": 0.45, "hold": 2.0},
        {"type": "Crumbling", "x": 16, "y": 17, "n": 3, "warn": 0.45, "hold": 2.0},
        {"type": "Crumbling", "x": 10, "y": 14, "n": 3, "warn": 0.45, "hold": 2.0},
        {"type": "Slime", "x": 5, "y": 25, "pattern": "patrol", "speed": 1.0, "range": 2.5},
    ],
    # ---------------------------------------------------------------- Zona B · Paredes Húmedas
    "06": [
        {"type": "Beetle", "x": 9, "y": 15, "surface": "left", "dir": "down", "range": 6, "speed": 1.2},    # pared izquierda de la chimenea
        {"type": "Beetle", "x": 12, "y": 12, "surface": "right", "dir": "up", "range": 6, "speed": 1.2},    # pared derecha
    ],
    "07": [
        {"type": "Spider", "x": 12, "y": 11, "mode": "ambush", "n": 5, "range": 4.0},                        # cruce 1, bajo el saliente alto
        {"type": "Spider", "x": 10, "y": 18, "mode": "yoyo", "n": 8, "idle": 1.4, "offset": 1.2},           # cruce 2, bajo el saliente medio
    ],
    "08": [
        {"type": "AcidTide", "mode": "chase", "x": 5, "w": 9, "low": 24, "high": 9.5, "floor": 28,
         "speed": 2.6, "delay": 0.4, "warn": 1.0},
        {"type": "Beetle", "x": 11, "y": 8, "surface": "right", "dir": "up", "range": 3, "speed": 1.6},      # único muro superior
    ],
    "09": [
        {"type": "AcidTide", "mode": "cycle", "x": 4, "w": 15, "low": 13, "high": 8.8, "floor": 16,
         "idle": 1.8, "warn": 1.2, "rise": 0.7, "hold": 2.0, "fall": 2.5, "offset": 0.0},   # marea suave: primera presentación
    ],
    "11": [
        {"type": "Bat", "x": 6, "y": 10, "pattern": "patrol", "dx": 5, "dy": 0, "speed": 1.5, "interval": 0.4},  # patrulla lenta sobre la caída
    ],
    # ---------------------------------------------------------------- Zona C · El Abismo del Viento
    "12": [
        {"type": "BounceCrystal", "x": 9, "y": 19, "dir": "up", "speed": 22},                  # sobre el pilar del foso: rebote fuerte + dash
        {"type": "AcidTide", "mode": "cycle", "x": 8, "w": 4, "low": 21, "high": 15.2, "floor": 23,
         "idle": 1.4, "warn": 1.0, "rise": 0.5, "hold": 1.8, "fall": 1.6, "offset": 1.4},
    ],
    "13": [
        {"type": "AcidTide", "mode": "cycle", "x": 4, "w": 30, "low": 12, "high": 7.6, "floor": 14,
         "idle": 2.2, "warn": 1.0, "rise": 0.4, "hold": 1.4, "fall": 1.5, "offset": 0.8},
        {"type": "Bat", "x": 8, "y": 2, "pattern": "swoop", "range": 5.5, "angle": 35, "warn": 0.35, "speed": 14, "interval": 1.5},
    ],
    "14": [
        {"type": "AcidTide", "mode": "chase", "x": 6, "w": 16, "low": 27, "high": 8, "floor": 30,
         "speed": 2.2, "delay": 0.5, "warn": 1.0},                                         # persecución: sube bajo la escalada
        {"type": "Beetle", "x": 7, "y": 17, "surface": "right", "dir": "up", "range": 3, "speed": 1.6},   # en la pared 1 de la escalada
    ],
    "15": [
        {"type": "BounceCrystal", "x": 9, "y": 10, "dir": "upright", "speed": 13},             # sobre el primer pilar: hop suave hacia la baba
        {"type": "Slime", "x": 15, "y": 10},                                                  # baba estática: rebote que recarga el dash
        {"type": "AcidTide", "mode": "cycle", "x": 4, "w": 18, "low": 13, "high": 9.4, "floor": 16,
         "idle": 2.2, "warn": 1.0, "rise": 0.5, "hold": 1.6, "fall": 1.8, "offset": 4.2},
    ],
    "16": [
        {"type": "AcidTide", "mode": "cycle", "x": 4, "w": 28, "low": 15, "high": 11.4, "floor": 18,
         "idle": 1.6, "warn": 1.0, "rise": 0.4, "hold": 1.2, "fall": 1.4, "offset": 0.4},
        {"type": "BreakableCrystal", "x": 25, "y": 7}, {"type": "BreakableCrystal", "x": 25, "y": 8},
        {"type": "BreakableCrystal", "x": 25, "y": 9}, {"type": "BreakableCrystal", "x": 25, "y": 10},
        {"type": "BreakableCrystal", "x": 25, "y": 11}, {"type": "BreakableCrystal", "x": 25, "y": 12},
        {"type": "BreakableCrystal", "x": 25, "y": 13}, {"type": "BreakableCrystal", "x": 25, "y": 14},
        {"type": "Boulder", "x": 51.5, "y": 4, "dir": "right", "speed": 9.0, "warn": 0.35, "trigger": [50, 1, 60, 5]},   # a tu espalda en el acantilado: corre
    ],
    # ---------------------------------------------------------------- Zona D · Ojos Arcanos
    "17": [
        {"type": "BounceCrystal", "x": 21, "y": 16, "dir": "upright", "speed": 15},           # foso de salida: primer cristal (↗ suave)
        {"type": "BounceCrystal", "x": 23, "y": 16, "dir": "up", "speed": 21},                # segundo cristal (↑ fuerte) hacia la repisa
        {"type": "AcidTide", "mode": "cycle", "x": 5, "w": 11, "low": 17, "high": 12.5, "floor": 19,
         "idle": 1.8, "warn": 1.0, "rise": 0.5, "hold": 1.6, "fall": 1.8, "offset": 2.0},
    ],
    "18": [
        {"type": "AcidTide", "mode": "cycle", "x": 6, "w": 23, "low": 13, "high": 8.4, "floor": 16,
         "idle": 2.0, "warn": 1.0, "rise": 0.5, "hold": 1.8, "fall": 1.8, "offset": -0.4},
    ],
    "19": [
        # tres chorros sobre la rampa de caída del vuelo (sección derecha), ritmo desfasado: esperar en la percha a que se apaguen
        {"type": "Geyser", "x": 16, "y": 22, "n": 10, "idle": 1.8, "warn": 0.5, "hold": 1.2, "offset": 0.0},
        {"type": "Geyser", "x": 19, "y": 22, "n": 8, "idle": 1.8, "warn": 0.5, "hold": 1.2, "offset": 0.5},
        {"type": "Geyser", "x": 21, "y": 22, "n": 5, "idle": 1.8, "warn": 0.5, "hold": 1.2, "offset": 1.0},
    ],
    "20": [
        {"type": "AcidTide", "mode": "cycle", "x": 11, "w": 17, "low": 15, "high": 10.5, "floor": 18,
         "idle": 2.4, "warn": 1.0, "rise": 0.5, "hold": 1.6, "fall": 1.6, "offset": 3.6},
        {"type": "BreakableCrystal", "x": 17, "y": 2}, {"type": "BreakableCrystal", "x": 17, "y": 3},
        {"type": "BreakableCrystal", "x": 17, "y": 4}, {"type": "BreakableCrystal", "x": 17, "y": 5},
        {"type": "BreakableCrystal", "x": 17, "y": 6},
        {"type": "Worm", "x": 22, "y": 4, "range": 3.0, "warn": 0.45, "hold": 1.0, "interval": 1.5},    # emboscada en el aterrizaje de la cornisa
    ],
    "21": [
        {"type": "AcidTide", "mode": "cycle", "x": 5, "w": 21, "low": 13, "high": 8.0, "floor": 16,
         "idle": 2.0, "warn": 1.0, "rise": 0.5, "hold": 1.5, "fall": 1.7, "offset": 0.6},
        {"type": "Geyser", "x": 7, "y": 14, "n": 9, "idle": 1.8, "warn": 0.5, "hold": 1.0, "offset": 0.0},     # el chorro alcanza el arco del salto
        {"type": "Geyser", "x": 10, "y": 14, "n": 9, "idle": 1.8, "warn": 0.5, "hold": 1.0, "offset": 1.4},
        {"type": "Slime", "x": 26, "y": 5, "pattern": "hopper", "range": 2, "interval": 1.8, "warn": 0.3},
    ],
    "22": [
        {"type": "AcidTide", "mode": "cycle", "x": 5, "w": 21, "low": 19, "high": 13, "floor": 22,
         "idle": 1.6, "warn": 1.0, "rise": 0.4, "hold": 1.4, "fall": 1.4, "offset": 5.0},
        {"type": "AcidTide", "mode": "cycle", "x": 34, "w": 26, "low": 19, "high": 11, "floor": 22,
         "idle": 1.4, "warn": 1.0, "rise": 0.4, "hold": 1.4, "fall": 1.4, "offset": 2.4},
        {"type": "BounceCrystal", "x": 37, "y": 13, "dir": "up", "speed": 19},                # sobre F1: lanza a la cima húmeda de F2
        {"type": "Beetle", "x": 29, "y": 11, "surface": "floor", "dir": "left", "range": 5, "speed": 1.6},   # sobre el bloque central
        {"type": "Bat", "x": 45, "y": 6, "pattern": "circle", "radius": 1.5, "speed": 1.2, "angle": 90},     # entre F2 y F3
    ],
    "23": [
        {"type": "AcidTide", "mode": "chase", "x": 5, "w": 7, "low": 24, "high": 8, "floor": 26,
         "speed": 2.6, "delay": 0.5, "warn": 1.0},
    ],
}
