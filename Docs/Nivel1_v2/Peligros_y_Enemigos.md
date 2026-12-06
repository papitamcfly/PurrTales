# Nivel 1 · Peligros y enemigos dinámicos (v2)

Fuente de verdad: `verificacion/objetos.py` (se exporta a `Nivel1_Salas.json` como `"objects"` por sala con `verificacion/export_unity.py`).
Verificación: `python3 verificacion/verify.py` (TAS completo sin muertes) y `python3 verificacion/peligros.py` (modelos de lazo abierto de cada peligro contra el TAS). Ambos pasan en las 24 salas.

## Principios de diseño (v2)
1. Todo objeto interactúa con la ruta verificada (sobre ella o a menos de ~2 tiles al pasar). No hay enemigos decorativos.
2. Cada elemento se presenta una vez y de forma segura, y luego se combina. Las salas 01, 10 y 24 son calmas; la 01 no trae nada nuevo y la 03 es una lección pura de dash (sin gusano).
3. La **marea ácida (AcidTide)** es la firma del nivel: aparece en todas las salas con pozas de ácido desde la zona B (09, 12-23 salvo 19, 17 incluida) con tiempos distintos. Modo persecución en 08, 14 y 23; modo ciclo en el resto (puzzles de ritmo). Siempre hay un punto seguro alcanzable (fuera del rango x de la marea o por encima de su cota alta) y el aviso (`warn`) telegrafía la subida.
4. El **cristal de rebote** forma parte de la ruta en 12, 15, 16, 17 y 22 (el simulador lo modela: `sim.py`, constantes de `BounceCrystal.cs` + recarga del dash).

## Convenciones
- `x`,`y` = celda (columna, fila) desde la esquina superior izquierda; el objeto se ancla según su tipo (ver cabecera de `objetos.py`).
- Parámetro omitido = valor por defecto del script. Los relojes (mareas, géiseres, arañas) arrancan al entrar a la sala y se reinician al reaparecer (`RoomClock`).
- Todo telegrafía antes de dañar. Mareas cíclicas: inactiva `idle` -> aviso `warn` -> sube `rise` -> sostiene `hold` -> baja `fall`, con `offset`.

## Colocación por sala
| Sala | Objetos | Qué introduce / por qué está ahí | Tiempos / parámetros |
|---|---|---|---|
| 01 | nada | calma, sin novedades | |
| 02 | 2 estalactitas (9,2) y (15,2) | caen sobre el aterrizaje entre pinchos | tiemblan 0.4 s; rango 5 / 1.1 |
| 03 | nada | lección pura de dash (sin gusano) | |
| 04 | estalactita (3,2) + gusano (5,10) | estalactita sobre la carrerilla; gusano antes del despegue | gusano retumba 0.45 s, muerde 1 s, rango 2.2 |
| 05 | 3 plataformas frágiles + baba (5,25) | frágiles en la escalada; baba patrulla abajo | se agrietan 0.45 s, vuelven a 2 s; baba rango 2.5 |
| 06 | 2 escarabajos en las paredes de la chimenea | enemigo de pared (presenta la superficie) | vel 1.2, rango 6 |
| 07 | araña emboscada (12,11) + araña yo-yo (10,18) | en los puntos de cruce | yo-yo idle 1.4 s, offset 1.2 |
| 08 | **marea persecución** + escarabajo pared superior | primera marea (persecución) | x5 w9, 24 -> 9.5, vel 2.6, retardo 0.4, aviso 1 |
| 09 | **marea cíclica suave** | presenta el ciclo con calma | x4 w15, 13 -> 8.8; idle 1.8, aviso 1.2, sube 0.7, sostiene 2, baja 2.5 |
| 10 | nada | descanso | |
| 11 | murciélago patrulla lento (6,10) | cruza la caída; presenta al murciélago | vel 1.5, dx 5 |
| 12 | **cristal de rebote** (9,19) vel 22 + **marea** | primer cristal en la ruta: lanza sobre la marea | x8 w4, 21 -> 15.2; idle 1.4, offset 1.4 |
| 13 | **marea** + murciélago swoop (8,2) | combina marea y picado | x4 w30, 12 -> 7.6; idle 2.2 |
| 14 | **marea persecución** + escarabajo en pared 1 (7,17) | escalada contra la marea | x6 w16, 27 -> 8, vel 2.2; escarabajo vel 1.6 rango 3 |
| 15 | **cristal** (9,10) upright vel 13 + baba (15,10) + **marea** | cadena cristal -> baba (recarga dash) | x4 w18, 13 -> 9.4; offset 4.2 |
| 16 | **marea** x2 + muro rompible (x25) + **cristal** (37,13) + roca + escarabajo + murciélago | mitad con marea, dash por el muro, roca desde atrás | mareas 15 -> 11.4 y 19 -> 11; roca vel 9 |
| 17 | 2 **cristales** (21,16), (23,16) + **marea** | cristales en el foso | x5 w11, 17 -> 12.5 |
| 18 | **marea** (+ murciélago existente) | marea y murciélago | x7 w22, 13 -> 8.4 |
| 19 | 3 géiseres rítmicos (16,22), (19,22), (21,22) | en la ruta, desfases 0/0.5/1.0 s | idle 1.8, aviso 0.5, chorro 1.2 |
| 20 | **marea** + muro rompible (x17) + gusano (22,4) | dash por el cristal y gusano en el aterrizaje | x11 w17, 15 -> 10.5 |
| 21 | 2 géiseres (7,14), (10,14) + **marea** + baba saltarina (26,5) | géiseres alcanzan el arco | marea x6 w19, 13 -> 8; baba salta cada 1.8 s |
| 22 | 2 **mareas** + **cristal** (37,13) vel 19 + escarabajo + murciélago orbital | sala combinada | cristal lanza a la cima de F2; murciélago radio 1.5 |
| 23 | **marea persecución final** | prueba final | x5 w7, 24 -> 8, vel 2.6 |
| 24 | nada | santuario, calma | |

Salas con marea: 08 (persecución), 09, 12, 13, 15, 16 (x2), 17, 18, 20, 21, 22 (x2) en ciclo; 14 y 23 en persecución. Salas con cristal de rebote en la ruta: 12, 15, 16, 17, 22.

## Cambios de geometría y TAS
- Se añadió soporte de rebote a `sim.py` (`BOUNCE_*`, `Sim(..., bounces=)`) y a `plano.py`; la marea se modela en `marea.py` (`esperar`, `geiseres_libres`), usada también por `peligros.py`.
- TAS reescritos en 12, 15, 17 y 22 (usan cristales); en 13, 16, 18, 19, 20 y 21 se añadieron esperas (`marea.esperar`) para pasar con la marea o el géiser en fase segura. El cambio de fila de salida en 17 desplaza el desfase de 18.
- Las filas ASCII no se tocaron salvo los ajustes mínimos de 12, 15, 17 y 22 indicados arriba.

## Separaciones mínimas (peligros.py)
Marea: 09 5.07, 12 0.42, 13 0.87, 15 1.70, 16 0.67, 17 5.61, 18 1.04, 20 2.03, 21 1.12, 22 1.39/2.27, 23 2.36, 08 4.55, 14 7.58 (las persecuciones no alcanzan al TAS, solo presionan). Escarabajos 0.50-0.70, murciélagos 0.45-0.71, arañas 0.34/0.69, gusanos 1.02 / 0.59, estalactitas 1.12-1.52. En 15 la baba (0.02) es contacto intencional: el jugador rebota en ella.

## Límites de la verificación
- No se pudo compilar en Unity: no se tocó ningún script C# de runtime (solo `MarkerPath`/`SessionKey` v2 en `PurrTalesNivel1PeligrosAutoSetup.cs`, para que Unity reconstruya).
- Los modelos de `peligros.py` replican la lógica pero no son el motor real; son de lazo abierto (el TAS no reacciona).
