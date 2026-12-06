# Nivel 3: La Fortaleza ("Mixto · Máxima Velocidad + Jefe Final") — Planos Verificados (40 salas)

Planos visuales renderizados con los sprites reales del proyecto, mapas ASCII/JSON y simulación física completa del **Nivel 3: La Fortaleza** listos para revisión antes de construir `Nivel3_Fortaleza.unity` (Fase 2).

- **Dimensiones totales de la fortaleza:** `354 × 274` tiles (`40` salas, `6` zonas, **0 traslapes** de `RoomZone`).
- **Recorrido mixto en 4 direcciones:** combina corredores horizontales de alta velocidad (`L→R` / `R→L`), ascensos verticales técnicos (`T→B` con sello `=` anti-bucle) y descenso acelerador (`B→T` en Salas `24 → 25`).
- **Portales activos desde la Sala 01** (`portalGunUnlockedAtStart = true`).
- **10 Gemas coleccionables (`G`):** 2 por cada Zona A–E (`03, 06, 09, 12, 15, 18, 22, 26, 30, 34`), todas verificadas `10/10` (recogida + salida viva).
- **Boss Fight verificada (Sala 39):** arena de `36 × 20` tiles con 3 fases de combate usando portales + dash, esquivando `N3_Orbe_Oscuro` y `N3_Conducto_Energia`, culminando en el rescate de la Hechicera (`Sala 40`).

## Archivos entregados

- `Nivel3_Plano_General.png` — Mapa completo 2D de las 40 salas encadenadas (silueta mixta horizontal + vertical sin traslapes).
- `Nivel3_Zona_A.png` .. `Nivel3_Zona_F.png` — Hojas por zona renderizadas con `N3_Tileset_Fortaleza.png`, sprites reales y ruta TAS verificada (blanco = trayectoria, azul/naranja = portales).
- `salas/sala_01.png` .. `salas/sala_40.png` — Imagen individual de cada sala a `32 px/tile` con rejilla y coordenadas fila/columna legibles.
- `Plano_Nivel3.md` — Documento maestro: tabla resumen de las 40 salas, sección dedicada de la Boss Fight (Fases 1–3) y mapas ASCII numerados con notas.
- `Nivel3_Salas_ASCII.txt` — Planos ASCII puros de las 40 salas con leyenda y ciclos de `E`/`O`.
- `Nivel3_Salas.json` / `Nivel3_Salas_Unity.json` — Exportación estructurada con `originX`, `originTop`, orbes, conductos y fases del jefe lista para el constructor de Unity en Fase 2.

## Reproducir la verificación física

```bash
python3 Docs/Nivel3/verificacion/verify.py        # 40/40 salas + Boss Fight 3/3 + 0 traslapes
python3 Docs/Nivel3/verificacion/gemas.py         # 10/10 gemas (recogida + salida viva)
python3 Docs/Nivel3/verificacion/export_unity.py  # regenera Nivel3_Salas_Unity.json
python3 Docs/Nivel3/verificacion/render_docs.py   # regenera PNGs, ASCII, JSON y Markdown
```
