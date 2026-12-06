# Nivel 2: La Torre ("Ascenso") — Planos Verificados (20 salas)

Planos visuales, mapas ASCII/JSON y simulación física completa del **Nivel 2: La Torre** listos para revisión antes de construir la escena en Unity (Fase 2).

- **Dimensiones totales de la torre:** `155 × 310` tiles (`20` salas, `5` zonas, **0 traslapes** de `RoomZone`).
- **10 Gemas coleccionables (`G`):** 2 por zona, todas verificadas (recoger gema + llegar vivo a la salida).
- **Portales activos desde la Sala 01** y regla anti-bucle (`=`) en toda entrada vertical `B`.

| Archivo | Qué es |
| --- | --- |
| `Nivel2_Plano_General.png` | Las 20 salas encadenadas en 2D (`155 × 310` tiles, 1 tile = 6 px) |
| `Nivel2_Zona_A..E.png` | Hojas por zona con el tileset real de la Torre y la ruta TAS verificada encima |
| `salas/sala_01..20.png` | Cada sala individual con rejilla y coordenadas `(col, fila)` legibles |
| `Plano_Nivel2.md` | Documento maestro: tabla resumen, leyenda, mapas ASCII numerados y notas de diseño |
| `Nivel2_Salas_ASCII.txt` | Mapas ASCII con numeración de filas y columnas, listos para Tilemap |
| `Nivel2_Salas.json` | Datos completos de las 20 salas en JSON (formato compatible con Nivel 1 + `originX`/`originTop`) |
| `Nivel2_Salas_Unity.json` | Exportación directa al esquema del constructor de Unity (`export_unity.py`) |
| `verificacion/` | Simulador físico (`sim.py`), generador de planos (`plano.py`, `render_docs.py`) y pruebas (`verify.py`, `gemas.py`) |

## Leyenda

`#` piedra de torre (`Ground`, no se escala) · `W` muro escalable (`Wall`, wall-jump / wall-bounce) ·
`P` superficie arcana (`PortalSurface`) · `=` plataforma one-way (y sello anti-bucle en entradas `B`) ·
`D` plataforma que se desmorona (tiembla `0.50 s`, colapsa y reaparece en `2.50 s`) ·
`^ v < >` pinchos de hierro (hitbox de medio tile del lado de la base) ·
`A` armadura animada (patrulla horizontalmente; tocar sin dash mata, atravesar con dash derrota y recarga dash) ·
`G` gema · `C` checkpoint · `@` inicio · `M` meta · `.` aire.

Fila 0 = techo; en el Tilemap con origen abajo-izquierda: `y_unity = alto - 1 - fila`.

## Volver a verificar y regenerar

```bash
cd Docs/Nivel2/verificacion
python3 verify.py          # verifica las 20 salas y 0 traslapes 2D
python3 gemas.py           # verifica las 10 rutas de gemas opcionales
python3 render_docs.py     # regenera todos los PNG, ASCII, JSON y Markdown
python3 export_unity.py    # genera Nivel2_Salas_Unity.json listo para Fase 2
```
