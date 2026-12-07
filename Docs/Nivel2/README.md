# Nivel 2 · La Torre — plano rediseñado

42 salas en 6 zonas más 6 caras B opcionales, dibujadas tile por tile y verificadas en el simulador. El rediseño junta
el plano de 32 salas (todas siguen, renumeradas) con ideas de la propuesta de 20 (armaduras derribadas en el aire,
wavedash sobre almenas, el fling horizontal del Puente Arcano, flings verticales) y suma 10 salas nuevas, 6 caras B
y 12 elementos nuevos con la velocidad y los portales como protagonistas.

| Archivo | Qué es |
| --- | --- |
| `Plano_Nivel2.md` | El plano completo: elementos nuevos, tabla de salas con ritmo y metas de tiempo, leyenda y, por sala, mapa ASCII, entidades, notas y render con la ruta verificada. |
| `Nivel2_Plano_General.png` | Las 42 salas encadenadas (la torre sube de izquierda a derecha) y las caras B encima de la sala por la que se entra (borde punteado). |
| `Nivel2_Zona_A.png` … `F.png`, `Nivel2_Caras_B.png` | Hoja por zona y hoja de caras B, con el arte de la Torre y los fondos de interior. |
| `salas/sala_XX.png` | Cada sala con la ruta verificada (blanca; azul y naranja = portales), la ruta técnica opcional (dorada punteada) y el rayo que rebota en espejos (claro punteado). |
| `Nivel2_Salas_ASCII.txt` / `Nivel2_Salas.json` | El mismo plano en texto y en datos (con metas de tiempo, caras B e id anterior). |
| `verificacion/` | Simulador, salas y pruebas (ver abajo). |
| `arte/` | Generador del arte nuevo y hojas de contacto (`arte/previas/`). |

Los datos que leerá el constructor de Unity están en `Assets/_Juego/Levels/Nivel2/Nivel2_Salas.json` (formato del
Nivel 1 con `originX/originTop`, lista `entities`, `optional/access` para caras B, `goals` con las metas oro y plata,
`background` de cada sala y un bloque `spec` con todos los valores de abajo).

## Cómo volver a verificar o cambiar una sala

```
cd Docs/Nivel2/verificacion
python3 prueba_piezas.py    # pruebas de cada uno de los 12 elementos nuevos
python3 verify2.py          # las 48 salas (y las rutas técnicas): cada solución llega viva a la salida
python3 verify2.py C 22     # solo la zona C y la sala 22
python3 bypass2.py          # quita la mecánica de cada sala y comprueba que ya no se pasa; barrido de hyperdash en los puzles
python3 busca.py            # buscador de rutas: quita cada pieza de ayuda y prueba si la sala se pasa igual (2 núcleos, lento)
python3 busca.py 36 41      # solo esas salas
python3 uso.py              # cada pieza se usa en la solución y cada peligro amenaza el camino (< 3 tiles)
python3 ver.py 36 "resortes" # dibuja la sala y, si existe, la ruta que se pasa sin esa pieza
python3 dbg.py 25           # dibuja la ruta en ASCII y la línea de tiempo de una sala
python3 export3.py          # regenera los PNG, el ASCII, el markdown y el JSON de Unity
cd ../arte && python3 genera_arte_torre.py   # regenera el arte de Nivel2_Torre/Interior y Nivel2_Torre/Piezas_v2
```

Las salas están en `zona_a.py` … `zona_f.py` y `caras_b.py` (mapa con `rect`/`put`, entidades con `add`, la solución y,
si la hay, `r.fast` = ruta técnica). Requiere Python 3 y Pillow. `sim3.py` (12 elementos nuevos) se monta sobre
`sim2.py` (piezas de la torre) y `sim.py` (física del gato).

**Bordes de sala:** el simulador solo acepta salir por el hueco declarado (`salida`); el constructor de Unity tiene que
cerrar los bordes izquierdo y derecho de cada sala salvo los huecos de entrada y salida.

## Diseño: reglas del rediseño

- Ritmo por zona: **presentar** (sala sin muerte o con piso seguro) → **presionar** → **combinar** → **respiro** (puzle tranquilo).
- La técnica avanzada (hyperdash/wavedash, wall bounce) se enseña en una sala segura (16 Salón de Escarcha, 32 Muro Alto),
  se usa como herramienta (22, cara C) y deja **rutas técnicas** verificadas en salas de agilidad (01, 05, 29, 39).
  Las salas de **puzle** no tienen atajos: `bypass2.py` barre hyperdash + dash desde cada punto del piso sin portales.
- **Cada pieza tiene que hacer falta.** `busca.py` prueba la sala con movimientos básicos (caminar, saltar, salto + dash
  en 6 direcciones y 3 momentos, dash en la cima del vuelo, salto de pared, apuntar burbuja) sin cada pieza de ayuda
  (orbes, resortes, rieles, engranes, contrapesos, eco, viento, levedad, burbujas, cañones, runas, senda, escarcha,
  piedra suelta, bloques de campana). Si sale sin ella con lo básico, la sala se rediseña. Se permite que la salte
  solo un hyperdash/wavedash (ruta de speedrun). El viento en contra y los bloques de campana que estorban son
  obstáculos, no ayudas. Las salas de portal no las resuelve el buscador sin disparar: eso prueba que el portal hace
  falta; lo que viene después del tiro (orbe tras el portal, engrane del rellano) se prueba desde ese punto.
- El portal **devuelve el dash** al salir: un orbe después del tiro solo hace falta si el remate pide dos dashes.
- Checkpoints agresivos: toda sala con dos fases tiene farol a la mitad.
- Metas de speedrun por sala: oro ≈ ruta más rápida verificada × 1.25; plata ≈ solución × 2 (en `Plano_Nivel2.md`).

## Valores que deben respetar los scripts de Unity

El simulador (`sim2.py` + `sim3.py`) es la especificación: si en Unity cambia un número, hay que cambiarlo aquí y
volver a verificar.

### Piezas de la torre (sin cambios)

| Pieza | Valores |
| --- | --- |
| Reloj de la torre | campanada 1.2 s, medio golpe 0.6 s; todo lo rítmico usa este reloj global (no se reinicia al morir) |
| Técnica (ya existe en PlayerDash) | hyperdash/wavedash 25 u/s × salto 0.85; wall bounce: 11.25 u/s hacia fuera, salto × 1.2; recarga si el dash empezó en el aire (≥ 0.05 s) |
| Orbe de Éter | radio 0.5, recarga 1 dash (el doble deja 2), solo se gasta si hace falta, reaparece a los 2.5 s |
| Piedra que se desmorona | se activa al pararse encima; tramo horizontal entero; tiembla 0.5 s, desaparece 2.5 s, vuelve si el gato no está adentro |
| Resorte | 18 u/s hacia arriba (lateral 14 / 7), cancela el dash y lo recarga |
| Plataforma en riel | ruta de ida y vuelta con pausa en los extremos; la posición depende solo del reloj |
| Engrane elevador | 0.1 s tras pisarlo sale a 20 u/s, pausa 0.4 s, vuelve a 3 u/s; se reinicia al morir |
| Impulso de plataforma | al saltar se suma su velocidad (máx. 14 u/s por eje); se conserva 0.12 s después de frenar |
| Aplastador | aviso 0.25 s, cae 24 u/s, espera 0.6 s, sube 2 u/s; empuja y aplasta contra la piedra |
| Contrapeso | 4 u/s; pisar A la baja y sube B hasta el recorrido; pisar B lo regresa; se quedan donde se dejan |
| Péndulo | hoja de radio 0.6, ida y vuelta 2.4 s, ángulo = amplitud × sen(2π·t/2.4 + desfase) |
| Sierra | radio 0.7, ruta de ida y vuelta |
| Pinchos retráctiles | `r` fuera la primera mitad de cada campanada, `t` la segunda |
| Brasero | flama de 0.8 de ancho, 1.2 s encendida / 1.2 s apagada (con desfase) |
| Viento | 10 u/s; horizontal mueve al gato, ascendente lo acelera hasta +7 u/s |
| Ballesta / virote | cada 2.4 s, 14 u/s; clavado en W o tablones `D` queda 2 s como andamio de 0.8 tiles |
| Bloques de campana | cada dash alterna; el que se enciende con el gato adentro espera a que salga |
| Superficie de campana `p` | portal solo mientras suena (1.2 s / 1.2 s); al apagarse cierra su portal |
| Superficie móvil | el portal viaja con la plataforma; al salir por él se suma la velocidad de la plataforma hacia afuera |
| Barrera arcana `Z` | tocarla borra los dos portales |
| Rejas `H` | sólidas para el gato, transparentes para el rayo |
| Armadura | 0.9 × 1.5, 1.5 u/s, gira con 0.4 s de aviso; mata de frente y por arriba; dash por la espalda la derriba y recarga |
| Niebla Maldita | sube 2.5 u/s tras el retraso de la sala; se reinicia en cada checkpoint |

### Elementos nuevos del rediseño

| Elemento | Tile / entidad | Valores | Aviso visual |
| --- | --- | --- | --- |
| Runa de Impulso | `(` `)` | al pisarla, la velocidad en su dirección sube a 16 u/s y se sostiene 0.45 s sin frenar en el piso, salvo que presiones al lado contrario (no quita el control) | flechas que se deslizan; destello cian al activarse |
| Senda de Prisa | `k` | sólida solo si \|vx\| ≥ 10 u/s; encima no hay frenado de sobrevelocidad salvo que presiones al lado contrario; el rayo la atraviesa | contorno punteado cuando vas lento, cristal de luz cuando vas rápido |
| Velo de Prisa | `V` | sólido salvo que se cruce a ≥ 23 u/s (fling de portal, hyperdash, cañón, burbuja); el dash normal (22) rebota; el rayo lo atraviesa | cortina de luz ondulante |
| Escarcha Lunar | `i` | piso sin fricción: aceleración × 0.25, frenado 3 u/s² sin input, sin frenado de sobrevelocidad | brillo que corre por la superficie |
| Espejo Arcano | `/` `\` | sólido; el rayo que lo toca sale a 90° alineado con la rejilla (hasta 4 rebotes); no acepta portal | destello que recorre el cristal |
| Burbuja de Éter | `bubble` | radio 0.6; atrapa 0.2 s (la dirección sostenida es la del disparo, 8 direcciones); sale a 24 u/s sin gravedad 0.3 s y conserva la velocidad; recarga el dash; reaparece en 1 s; chocar termina el vuelo; los portales lo redirigen | burbuja que respira; se aprieta al atrapar y estalla al disparar |
| Cañón de Campana | `cannon` | atrapa y dispara en el siguiente medio golpe (0.6 s, mínimo 0.12 s adentro) a 26 u/s en su dirección fija, sin gravedad 0.35 s; recarga el dash; listo otra vez 0.6 s después de salir | la campana trasera se enciende al compás antes del disparo |
| Bloque de Eco | `echo` | sólido en un riel; cada dash del gato lo desliza 3 tiles a 18 u/s en la dirección del dash (si la componente sobre el riel es > 0.3); topa en los extremos; puede llevar superficie clara | runa de ondas y pulso al deslizarse |
| Gong de Prisa + rejas rúnicas | `gong` + `Q` | golpearlo de lado a ≥ 23 u/s (rapidez horizontal) abre todas las `Q` 3.6 s (3 campanadas); si el gato está dentro al cerrarse, esperan a que salga | brilla esperando; al sonar suelta ondas; las rejas hacen tic-tac en la última campanada |
| Llave de Bronce + cerradura | `key` + `K` | se recoge a 1.1 tiles; sigue al gato (también por portales); abre todas las `K` de la sala al tocarlas; al morir vuelve a su sitio | llave flotando; la cerradura brilla y se hunde |
| Zona de Levedad | `lowgrav` | gravedad × 0.35 y caída máxima 8 u/s; el dash no cambia (el salto sube ~9 tiles) | motas moradas que suben despacio y borde punteado |
| Campanillas Fugaces | `rush` | radio 0.6; tocar la primera arranca el tiempo (`limit`); todas a tiempo dan el premio; si no, se reinician | campanillas que se mecen y una línea punteada que marca el orden |

Las plataformas fantasma (`g`/`j`) siguen en el simulador pero el plano no las usa: quedan de reserva.

## Arte

`arte/genera_arte_torre.py` escribe en `Assets/_Juego/Art/Purr-tales/Nivel2_Torre/`:

- `Interior/`: fondos de **interior** por zona (`N2_Int_<zona>_1_Muro_Lejano`, `_2_Galeria_Media`, `_3_Primer_Plano`,
  320 × 180, se repiten en horizontal, parallax 0.15 / 0.4 / 0.75), polvo flotando (8 cuadros), utilería animada
  (antorcha, engrane grande, campana, haz de luz, cortina, estandartes) y `N2_Interior_Zona_<zona>.json` con dónde va cada
  pieza animada. La azotea (sala 42) conserva el cielo abierto de `Fondos/`.
- `Piezas_v2/Existentes_v2/`: armadura (18 cuadros), pinchos con destello, piedra que se desmorona (13), andamio, cadena,
  brillo de superficie clara, orbes, engrane elevador, sierra, péndulo, brasero, pinchos retráctiles, ballesta y virote,
  bloques de campana, resorte y polea, rejas y barrera, aplastador, niebla y farol de checkpoint.
- `Piezas_v2/Nuevas/`: el arte de los 12 elementos nuevos y el cascabel de cara B.

Cada PNG lleva su `_reglas.json` (tamaño y número de cuadros, orden, duraciones, etiquetas, pivote, 16 px por unidad,
filtro Point). El índice de todo está en `Nivel2_Torre/N2_Arte_v2_indice.json`. Los originales no se tocaron.

## Archivos de la propuesta de 20 salas

Si en el proyecto quedaron de la propuesta anterior, ya no los usa nada (se pueden borrar o guardar aparte):
`Docs/Nivel2/Nivel2_Salas_Unity.json` y `Docs/Nivel2/verificacion/{plano.py, salas.py, verify.py, gemas.py,
render_docs.py, export_unity.py}`.

## Implementación en Unity

- **Escena:** `Assets/_Juego/Scenes/Nivel2_Torre.unity`. La genera `Editor/PurrTalesNivel2Builder.cs` (+ `PurrTalesNivel2Piezas.cs`)
  leyendo `Levels/Nivel2/Nivel2_Salas.json`. `PurrTalesNivel2AutoSetup` la construye sola la primera vez que se abre el
  proyecto (marca `ProjectSettings/PurrTalesSetup_Nivel2_v1.txt`, reporte en `Logs/PurrTales_Integracion_Nivel2.txt`).
  Para reconstruirla: menú **Purr-tales / Construir Nivel 2 (Torre)**.
- **Piezas:** `Scripts/Torre/`. `TowerLevel` (en GameSystems) guarda el bloque `spec` del JSON, el reloj de sala (vuelve a 0
  al entrar a una sala o reaparecer, como en el simulador) y el estado de campanas, gong y cascabeles. `TowerPlayer` (en el
  gato) aplica runas, senda de prisa, escarcha, levedad, viento y aplastamiento. Los tiles dinámicos son tramos
  (`TowerTiles.cs`), los sólidos móviles están en `TowerMovers.cs`, los peligros en `TowerHazards.cs` y lo demás en
  `TowerPickups.cs`.
- **Capa nueva `RayPass`:** rejas `H`, senda `k` y velo `V`. El gato choca con ellas y el rayo de la pistola las atraviesa.
- **Ganchos en el gato y los portales:** `PlayerMovement` (gravedad/caída por zona, piso resbaloso, viento ascendente,
  atrapar/lanzar e impulso heredado de plataformas), `PlayerDash` (evento `DashStarted`, orbe doble), `PortalGun`
  (rebote en espejos), `PortalManager`/`Portal` (superficies que filtran caras o momentos, portales pegados a plataformas
  móviles y empuje al salir). Fuera de la Torre todo queda neutro.
- **Caras B:** se colocan en una franja propia debajo de la torre. Se entra por un estandarte morado cerca de la salida de
  la sala de acceso (parado ahí, presiona arriba). La salida de la cara B lleva a la sala siguiente. Si la cara B tiene
  campanillas, su cascabel se libera al juntarlas a tiempo.
- **Bordes:** el constructor rellena de piedra alrededor de cada sala y pone paredes invisibles donde un borde diera a aire
  de otra sala fuera de la entrada o la salida declaradas. Con el plano actual no hace falta ninguna.
