# Nivel 3: La Fortaleza ("v2 · Mixto · Máxima Dificultad + Jefe Final") — Planos Verificados (20 salas)

Planos visuales renderizados con los sprites reales del proyecto, mapas ASCII/JSON y simulación física completa del **Nivel 3: La Fortaleza (v2)** — recalibrado a **20 pantallas largas, mixtas y de máxima exigencia** por encima del Nivel 1 (post-Buff) y del Nivel 2 (La Torre).

- **Dimensiones totales de la fortaleza:** `291 × 230` tiles (`20` salas, `4` zonas `A–D`, **0 traslapes** de `RoomZone`).
- **Dificultad clímax (Salas 01–18):** TAS promedio **`11.01 s`** (`5.92 s – 16.10 s`), **18/18 salas de plataformeo** con cadenas aéreas de **4–7 Cráneos Flotantes (`K`)**, portales encadenados (`1–3` por sala, incluyendo Caída Infinita en `12` y `18`), plataformas quebradizas (`D`), Orbes Oscuros (`O`) y Conductos de Energía (`E`).
- **Recorrido mixto en 4 direcciones:** combina corredores largos (`L→R` / `R→L`), ascensos verticales (`T→B` con sello `=` anti-bucle), salas en L (`L→T`, `B→L`, `R→T`, `B→R`) y descenso de alta velocidad (`B→T` en Salas `12 → 13`).
- **Portales activos desde la Sala 01** (`portalGunUnlockedAtStart = true`).
- **10 Gemas coleccionables (`G`):** desvíos de dificultad experta en Salas `01, 03, 05, 07, 09, 10, 11, 13, 15, 17`, todas verificadas **`10/10`** (recogida + salida viva).
- **Jefe Final (Sala 19, rediseñado):** arena de `40 × 22` con 6 superficies `P` (2 pisos, 2 muros, bóveda y pilar central). El Villano tiene escudo; sus hechizos (rastreadores, meteoros, saetas) **cruzan los portales** y salen devueltos contra él. Escudo roto = aturdido = golpe con dash. Fase 1 (2 golpes), Fase 2 furioso (2) y **Forma Verdadera** (3, escudo doble, ondas de choque). La Hechicera ya no está en el Salón del Trono: espera en la `Sala 20`, donde convierte al gato en **hechicero** y termina el juego.

## Archivos entregados

- `Nivel3_Plano_General.png` — Mapa completo 2D de las 20 salas encadenadas (silueta mixta horizontal + vertical sin traslapes).
- `Nivel3_Zona_A.png` .. `Nivel3_Zona_D.png` — Hojas por zona renderizadas con `N3_Tileset_Fortaleza.png`, sprites reales y ruta TAS verificada (blanco = trayectoria, azul/naranja = portales).
- `salas/sala_01.png` .. `salas/sala_20.png` — Imagen individual de cada sala a `32 px/tile` con rejilla y coordenadas fila/columna legibles.
- `Plano_Nivel3.md` — Documento maestro: tabla resumen de las 20 salas con métricas TAS, sección dedicada de la Boss Fight (Fases 1–3) y mapas ASCII numerados con notas.
- `Nivel3_Salas_ASCII.txt` — Planos ASCII puros de las 20 salas con leyenda y ciclos de `E`/`O`.
- `Nivel3_Salas.json` / `Nivel3_Salas_Unity.json` — Exportación estructurada con `originX`, `originTop`, orbes, conductos y fases del jefe lista para el constructor de Unity en Fase 2.

## Reproducir la verificación física

```bash
python3 Docs/Nivel3/verificacion/verify.py        # 20/20 salas + Boss Fight 3/3 + 0 traslapes
python3 Docs/Nivel3/verificacion/gemas.py         # 10/10 gemas (recogida + salida viva)
python3 Docs/Nivel3/verificacion/export_unity.py  # regenera Nivel3_Salas_Unity.json
python3 Docs/Nivel3/verificacion/render_docs.py   # regenera PNGs, ASCII, JSON y Markdown
```
