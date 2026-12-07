# Arte generado (jefe final y final del juego)

Scripts de Python (Pillow) que dibujan las hojas nuevas. Se corren desde la raíz del proyecto:

```bash
python3 Docs/Nivel3/arte/v2/hechicero_humano.py Assets/_Juego/Art/Purr-tales/Compartido/Personajes/Hechicero.png
python3 Docs/Nivel3/arte/v2/forma_verdadera.py Assets/_Juego/Art/Purr-tales/Compartido/Personajes/Villano_Forma_Verdadera.png
python3 Docs/Nivel3/arte/hechizos.py Assets/_Juego/Art/Purr-tales/Nivel3_Fortaleza/N3_Hechizos_Jefe.png Assets/_Juego/Art/Purr-tales/Nivel3_Fortaleza/N3_Escudo_Jefe.png
```

| Hoja | Celda | Cuadros |
|---|---|---|
| `Hechicero.png` | 32×32 | 0-3 idle · 4-7 caminar · 8 salto · 9 caída · 10-13 conjurar (el gato vuelto humano: cabello negro con mechones de oreja, ojos dorados, capa morada, báculo de luna) |
| `Villano_Forma_Verdadera.png` | 48×48 | 0-3 flotando (cráneo con cuernos y corona, capa rasgada, cristales orbitando) · 4-7 conjurando · 8-9 daño · 10-13 aturdido · 14-19 derrota |
| `N3_Hechizos_Jefe.png` | 16×16 | 0-3 orbe hostil · 4-7 orbe devuelto · 8-11 meteoro · 12-15 onda de choque · 16-19 estallido |
| `N3_Escudo_Jefe.png` | 32×32 | 0-3 escudo · 4-7 escudo rompiéndose |

El constructor del Nivel 3 las recorta solo (16 px por unidad, filtro Point, sin compresión) y, al abrir el proyecto,
`PurrTalesNivel3AutoSetup` revisa que sigan así: si Unity las importó con su configuración por defecto las vuelve a recortar.

`hechicero.py` y `forma_verdadera.py` de esta carpeta son la versión anterior; la vigente está en `v2/`.
