# Nivel 1: Grutas — Plano v2 (24 salas)

Plano completo (tabla, leyenda, mapas ASCII y notas): https://claude.ai/artifact/CM2JvHmHeu2MWxHBqziEvF

Esta carpeta reemplaza a `Docs/Nivel1` (plano v1); esa carpeta se puede borrar.

| Archivo | Qué es |
| --- | --- |
| `Nivel1_Plano_General.png` | Las 24 salas encadenadas (1 tile = 4 px) |
| `Nivel1_Zona_A..E.png` | Hojas por zona con el tileset real y la ruta verificada (blanco; azul/naranja = portales) |
| `salas/sala_XX.png` | Cada sala por separado |
| `Nivel1_Salas_ASCII.txt` | Mapas ASCII con números de fila/columna, listos para el Tilemap |
| `Nivel1_Salas.json` | Lo mismo en JSON (filas, entrada/salida, tipo, notas) |
| `Plano_Nivel1_v2.md` | Mapas y notas sala por sala en Markdown |
| `verificacion/` | Simulador de la física del jugador + soluciones de cada sala |

## Leyenda

`#` roca (Ground, no se escala) · `W` pared húmeda (Wall) · `P` superficie clara (PortalSurface) ·
`^ v < >` cristal (Hazard, hitbox de medio tile del lado de la base) · `~` ácido (hitbox 85 %) ·
`=` madera one-way · `C` checkpoint/respawn · `G` gema · `B` murciélago · `S` baba · `O` Cascabel Arcano · `M` meta · `@` inicio.
Fila 0 = techo; en el Tilemap con origen abajo-izquierda: `y_unity = alto - 1 - fila`.

## Volver a verificar

```
cd Docs/Nivel1_v2/verificacion
python3 verify.py        # pasa las 24 salas con su solución
python3 verify.py 17 18  # solo algunas
python3 gemas.py         # rutas de gemas difíciles
```

`sim.py` replica PlayerMovement/PlayerDash/portales con los valores de la escena. Si cambias una constante en Unity,
cámbiala también ahí y vuelve a correr `verify.py` antes de tocar el Tilemap.
