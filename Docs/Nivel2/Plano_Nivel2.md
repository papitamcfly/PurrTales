# Nivel 2: La Torre ("Ascenso") — Plano Completo (20 salas)

Diseño verificado físicamente en `Docs/Nivel2/verificacion/` (réplica exacta de `PlayerMovement.cs`, `PlayerDash.cs`, portales, plataformas que se desmoronan `D` y armaduras animadas `A`).

- **Dimensiones totales de la torre encadenada:** `155 × 310` tiles (`X: [0, 155]`, `Y: [-16, 294]`), **0 traslapes** de `RoomZone`.
- **Portales activos desde la Sala 01** (Cascabel Arcano obtenido en el Nivel 1); las salas de 30–34 tiles están diseñadas para aprovechar la **Vista Táctica (`Tab`)**.
- **Regla anti-bucle en entradas verticales (`B`):** toda sala con entrada inferior tiene plataforma `OneWay` (`=`) sellando el umbral en la fila inferior para aterrizar de inmediato sin caer de vuelta a la sala previa.
- **10 Gemas coleccionables (`G`):** 2 por zona, todas opcionales y verificadas con ruta de ida y salida viva en `verificacion/gemas.py`.
- **Tiempo estimado 1.ª partida:** ~9 min 20 s (560 s en 20 salas).

## Leyenda

| Símbolo | Elemento | Comportamiento físico |
| --- | --- | --- |
| `#` | Piedra de torre (`Ground`) | Sólida; NO se escala |
| `W` | Muro escalable (`Wall`) | Permite Wall-Slide, Wall-Jump y Wall-Bounce |
| `P` | Superficie arcana (`PortalSurface`) | Única superficie válida para abrir portales azul/naranja |
| `=` | Plataforma One-Way | Se atraviesa desde abajo; sella las entradas verticales `B` contra bucles |
| `D` | Plataforma que se desmorona | Sólida al pisarla; tiembla `0.50 s`, colapsa y reaparece en `2.50 s` |
| `^ v < >` | Pinchos de hierro (`Hazard`) | Hitbox letal de medio tile del lado de la base |
| `A` | Armadura animada | Patrulla horizontalmente su cornisa; tocarla sin dash mata, atravesarla con dash la derrota y recarga el dash |
| `G` | Gema coleccionable | Coleccionable opcional (10 en total, 100% verificadas) |
| `C` | Checkpoint / Farol | Punto de respawn de la sala |
| `@` | Inicio | Spawn inicial del nivel (Sala 01) |
| `M` | Meta | Cúspide del Nivel 2 (Sala 20) |

## Tabla Resumen de Salas

| Sala | Nombre | Zona | Dimensiones | Dirección | Mecánica principal | Tiempo est. | Gema |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `01` | Portón de Piedra | A · Base de la Torre | `24×16` | `L→R` | Portales | ~15 s | No |
| `02` | Suelo Quebradizo | A · Base de la Torre | `28×16` | `L→R` | Desmorona | ~20 s | Sí (#1) |
| `03` | Primer Tiro | A · Base de la Torre | `24×26` | `L→T` | Ascenso / Portales | ~25 s | No |
| `04` | Campanario Bajo | A · Base de la Torre | `24×26` | `B→T` | Ascenso / Wall-Jump | ~30 s | Sí (#2) |
| `05` | Guardia de Hierro | B · Escalera de Piedra | `28×16` | `B→R` | Combate / Armaduras | ~20 s | No |
| `06` | Galería del Foso | B · Escalera de Piedra | `32×16` | `L→R` | Armaduras + Desmorona | ~25 s | Sí (#3) |
| `07` | Pozo de Rebote | B · Escalera de Piedra | `24×28` | `L→T` | Ascenso / Wall-Bounce | ~30 s | No |
| `08` | Escalera Rota | B · Escalera de Piedra | `24×30` | `B→T` | Ascenso / Portales + Armadura | ~35 s | Sí (#4) |
| `09` | Puente de las Almenas | C · Almenas del Viento | `36×16` | `B→L` | Velocidad / Wavedash | ~25 s | Sí (#5) |
| `10` | Pasarela del Centinela | C · Almenas del Viento | `32×16` | `R→L` | Armaduras + Velocidad | ~25 s | No |
| `11` | Torreón Oeste | C · Almenas del Viento | `24×30` | `R→T` | Ascenso / Portales en Cadena | ~35 s | No |
| `12` | Atalaya del Viento | C · Almenas del Viento | `24×28` | `B→T` | Ascenso / Wall-Bounce + Armadura | ~30 s | Sí (#6) |
| `13` | Puente Arcano | D · Aguja Arcana | `34×18` | `B→R` | Portales / Fling Horizontal | ~25 s | No |
| `14` | Corredor del Relámpago | D · Aguja Arcana | `36×16` | `L→R` | Wavedash + Armaduras | ~25 s | Sí (#7) |
| `15` | Chimenea de Portales | D · Aguja Arcana | `24×32` | `L→T` | Ascenso / Doble Fling | ~35 s | No |
| `16` | Cámara de los Caballeros | D · Aguja Arcana | `26×28` | `B→T` | Ascenso / Armaduras + Wall-Bounce | ~35 s | Sí (#8) |
| `17` | Espiral de Piedra | E · La Cima | `26×30` | `B→T` | Ascenso / Mixto | ~40 s | Sí (#9) |
| `18` | Puente de las Nubes | E · La Cima | `36×18` | `B→L` | Clímax Horizontal | ~30 s | No |
| `19` | Último Ascenso | E · La Cima | `26×34` | `R→T` | Clímax Vertical | ~45 s | Sí (#10) |
| `20` | La Cima de la Torre | E · La Cima | `26×18` | `B→M` | Meta | ~10 s | No |

## Zona A · Base de la Torre

Calentamiento con portales activos desde el minuto cero, introducción a las plataformas que se desmoronan (`D`) y primera transición vertical `L→T→B→T`.

Hoja visual con tileset real y ruta TAS verificada: `Nivel2_Zona_A.png`.

### 01 · Portón de Piedra

**Portales** · 24 × 16 tiles · origen 2D `(0, 0)` · entrada: izquierda, piso en fila 13 · salida: derecha, piso en fila 13 · ~15 s *(TAS 2.88 s, portales: 1)*

**Exige:** Portales activos desde el inicio: apuntar por el arco del portón y caer al patio opuesto

```text
     0         1         2   
     012345678901234567890123
  0  ########################
  1  ########################
  2  ................PPP.....
  3  ........................
  4  ........................
  5  ........................
  6  ........................
  7  ........................
  8  ..........^^^^..........
  9  ..........####..........
 10  ......===.####..........
 11  ..........####..........
 12  .@......^^####^^........
 13  ###PPP##################
 14  ########################
 15  ########################
```

- El portón central bloquea el paso a pie; sube a la plataforma mirador '=' para apuntar al techo portal del patio derecho.
- Abre azul en el suelo izquierdo y naranja en la bóveda derecha; salta al portal azul para emerger al otro lado.

### 02 · Suelo Quebradizo

**Desmorona** · 28 × 16 tiles · origen 2D `(24, 0)` · entrada: izquierda, piso en fila 13 · salida: derecha, piso en fila 13 · ~20 s *(TAS 4.14 s, portales: 0)*

**Exige:** Plataformas que se desmoronan (0.50 s): ritmo continuo de saltos sobre pinchos

```text
     0         1         2       
     0123456789012345678901234567
  0  ############################
  1  ############################
  2  .............###............
  3  .............###............
  4  .............vvv............
  5  ............................
  6  ..................G.........
  7  ............................
  8  ............................
  9  ............................
 10  ............................
 11  ..............DDD...........
 12  .C......DDD.........DD......
 13  ######.................#####
 14  ######^^^^^^^^^^^^^^^^^#####
 15  ############################
```

- Introduce las plataformas de piedra agrietada (D): al pisarlas tiemblan 0.50 s y colapsan.
- GEMA 1 (ruta opcional): salta desde el borde derecho del 2.º puente D y haz dash ↗ para cogerla y caer al 3.º puente D.

### 03 · Primer Tiro

**Ascenso / Portales** · 24 × 26 tiles · origen 2D `(52, 10)` · entrada: izquierda, piso en fila 23 · salida: arriba (col 12) · ~25 s *(TAS 5.60 s, portales: 1)*

**Exige:** Primer tiro vertical: fling por gravedad en portales de suelo + remate hacia salida superior

```text
     0         1         2   
     012345678901234567890123
  0  ###########....#########
  1  ###########....#########
  2  ##.............W########
  3  ##.............W########
  4  ##.............W########
  5  ##.............W########
  6  ##.............W########
  7  ##......DDD....W########
  8  ##.............W########
  9  ##.............W########
 10  ##.............W########
 11  ##....................##
 12  ##....................##
 13  ##....................##
 14  ##..........====......##
 15  ##.PPPP...............##
 16  ##.####...............##
 17  ##........====........##
 18  ##....................##
 19  ......................##
 20  ......====............##
 21  ......................##
 22  ..C.........^^^.......##
 23  ###############....#####
 24  ###############PPPP#####
 25  ###############PPPP#####
```

- Sube por los andamios '=' hasta el mirador (fila 14) con línea de vista limpia hacia ambos portales.
- Déjate caer al portal del pozo (caída de 10 tiles) para emerger en vertical por la repisa izquierda y rematar hacia T:12.

### 04 · Campanario Bajo

**Ascenso / Wall-Jump** · 24 × 26 tiles · origen 2D `(52, 36)` · entrada: abajo (col 12, sello `=` anti-bucle) · salida: arriba (col 18) · ~30 s *(TAS 6.44 s, portales: 0)*

**Exige:** Primera transición vertical B→T: chimenea de wall-jump con pinchos alternos y plataformas D

```text
     0         1         2   
     012345678901234567890123
  0  #################....###
  1  #################....###
  2  ##...................W##
  3  ##...................W##
  4  ##...................W##
  5  ##W..===.............W##
  6  ##W........DDD..DD...W##
  7  ##W.....^^^..........W##
  8  ##W.....W##..........W##
  9  ##W.....W##..........W##
 10  ##W....<W##..........W##
 11  ##W....<W##..........W##
 12  ##W.....W##..........W##
 13  ##W.....W##........G.W##
 14  ##W>....W##...........##
 15  ##W>....W##.....DDDD..##
 16  ##W.....W##...........##
 17  ##W.....W##====.......##
 18  ##W.....W##...........##
 19  ##W.....W##...........##
 20  ##W.....W##...........##
 21  ##W...................##
 22  ##....DDD.............##
 23  ##.............^^^^^^^##
 24  ###########.C..#########
 25  ###########====#########
```

- Al entrar desde abajo, el jugador atraviesa la plataforma OneWay '=' en el umbral y aterriza sin caer de vuelta.
- GEMA 2 (ruta opcional): desde la entrada o la zona alta, alcanza el balcón derecho sobre pinchos, coge la gema sobre D y regresa.

## Zona B · Escalera de Piedra

Introducción a la Armadura Animada (`A`) y al Wall-Bounce vertical; galerías horizontales que alternan ritmo antes de trepar el torreón este.

Hoja visual con tileset real y ruta TAS verificada: `Nivel2_Zona_B.png`.

### 05 · Guardia de Hierro

**Combate / Armaduras** · 28 × 16 tiles · origen 2D `(66, 52)` · entrada: abajo (col 4, sello `=` anti-bucle) · salida: derecha, piso en fila 13 · ~20 s *(TAS 2.02 s, portales: 0)*

**Exige:** Armadura Animada (A): atravesarla con dash la derrota y recarga el dash en el aire

```text
     0         1         2       
     0123456789012345678901234567
  0  ############################
  1  ############################
  2  ##..........................
  3  ##..........................
  4  ##..........................
  5  ##..........................
  6  ##..........................
  7  ##..........................
  8  ##..........................
  9  ##..........................
 10  ##..........................
 11  ##.................A........
 12  ##........A.......###.......
 13  ##.....########.........####
 14  ###.C..########^^^^^^^^^####
 15  ###====#####################
```

- Introduce la Armadura Animada: patrulla horizontalmente su cornisa y mata al contacto sin dash.
- Atravesar la 2.ª armadura con dash en el aire recarga el dash al instante para cruzar el resto del foso.

### 06 · Galería del Foso

**Armaduras + Desmorona** · 32 × 16 tiles · origen 2D `(94, 52)` · entrada: izquierda, piso en fila 13 · salida: derecha, piso en fila 13 · ~25 s *(TAS 3.50 s, portales: 0)*

**Exige:** Encadenar plataformas D con recarga de dash al derrotar Armaduras en vuelo

```text
     0         1         2         3 
     01234567890123456789012345678901
  0  ################################
  1  ################################
  2  ................................
  3  ................................
  4  ................................
  5  ................................
  6  ................G...............
  7  ................................
  8  ................................
  9  ................................
 10  ................................
 11  .............A....DDD...A.......
 12  .C.....DDD..####.......###......
 13  #####......................#####
 14  #####^^^^^^^^^^^^^^^^^^^^^^#####
 15  ################################
```

- Alterna puentes que se desmoronan y caballeros patrullando sobre un foso continuo de pinchos.
- GEMA 3 (ruta opcional): derrota la 1.ª armadura para recargar el dash, salta y haz dash ↗ por la gema cayendo sobre D2.

### 07 · Pozo de Rebote

**Ascenso / Wall-Bounce** · 24 × 28 tiles · origen 2D `(126, 64)` · entrada: izquierda, piso en fila 25 · salida: arriba (col 12) · ~30 s *(TAS 5.28 s, portales: 0)*

**Exige:** Wall-Bounce en cadena: dash vertical junto a muro W + salto para ganar gran altura

```text
     0         1         2   
     012345678901234567890123
  0  ###########....#########
  1  ###########....#########
  2  ##.............W......##
  3  ##.............W......##
  4  ##.............W......##
  5  ##.............^^^^^^^##
  6  ##.......====..W########
  7  ##.............W########
  8  ##.............W########
  9  ##W............W########
 10  ##W............W########
 11  ##W............W########
 12  ##W.....DDDD...W########
 13  ##W...................##
 14  ##W...................##
 15  ##W...................##
 16  ##W......^^^..........##
 17  ##W......W##..........##
 18  ######...W##..........##
 19  ##.......W##..........##
 20  ##.......W##..........##
 21  .........W##..........##
 22  .........W##..........##
 23  .........W##..........##
 24  ..C........^^^^^^^^^^^##
 25  ########################
 26  ########################
 27  ########################
```

- Cada bloque vertical exige un Wall-Bounce (dash ↑ pegado a W + salto) para alcanzar la repisa superior.
- Si inicias el dash en el aire (≥0.05 s), el Wall-Bounce recarga el dash automáticamente.

### 08 · Escalera Rota

**Ascenso / Portales + Armadura** · 24 × 30 tiles · origen 2D `(126, 94)` · entrada: abajo (col 12, sello `=` anti-bucle) · salida: arriba (col 6) · ~35 s *(TAS 7.30 s, portales: 1)*

**Exige:** Combinación de escalera D, Armadura en el puente y fling vertical de portales hacia T:6

```text
     0         1         2   
     012345678901234567890123
  0  #####....###############
  1  #####....###############
  2  ##....................##
  3  ##...................W##
  4  ##...................W##
  5  ##...====............W##
  6  ##.................G.W##
  7  ##...................W##
  8  ##...................W##
  9  ##......====...DDD...W##
 10  ##...................W##
 11  ##...................W##
 12  ##...................W##
 13  ##...................W##
 14  ##....................##
 15  ##....................##
 16  ##...........A........##
 17  ##.........######.....##
 18  ##PPPP................##
 19  ##....................##
 20  ##.....DDD............##
 21  ##....................##
 22  ##....................##
 23  ##DDD.................##
 24  ##....................##
 25  ##....................##
 26  ##.....DDD............##
 27  ##....................##
 28  ##..........C.........##
 29  ###########====##PPPP###
```

- Sube las escaleras que se desmoronan hasta el puente central (fila 17), atraviesa la Armadura y abre portales en la repisa izquierda y el pozo derecho.
- GEMA 4 (ruta opcional): desde la plataforma '=' (fila 9) o el pico del fling, alcanza la gema derecha con dash ↗ y regresa usando la plataforma D.

## Zona C · Almenas del Viento

Giro arquitectónico hacia la izquierda por puentes exteriores expuestos (Wavedash + cadenas de Armaduras) y doble fling vertical en el Torreón Oeste.

Hoja visual con tileset real y ruta TAS verificada: `Nivel2_Zona_C.png`.

### 09 · Puente de las Almenas

**Velocidad / Wavedash** · 36 × 16 tiles · origen 2D `(101, 110)` · entrada: abajo (col 31, sello `=` anti-bucle) · salida: izquierda, piso en fila 13 · ~25 s *(TAS 2.52 s, portales: 0)*

**Exige:** Wavedash hacia la izquierda (25 u/s + recarga de dash) sobre un foso almenado

```text
     0         1         2         3     
     012345678901234567890123456789012345
  0  ####################################
  1  ####################################
  2  ..............####................##
  3  ..............####................##
  4  ..............####................##
  5  ..............vvvv................##
  6  ..................................##
  7  ..................................##
  8  ................G.................##
  9  ..................................##
 10  ..................................##
 11  ..................................##
 12  ..........DDD.....................##
 13  ######.................#######....##
 14  ######^^^^^^^^^^^^^^^^^#######.C..##
 15  ##############################====##
```

- Giro arquitectónico: la torre se cruza hacia la izquierda por un puente exterior expuesto al viento.
- Un Wavedash desde la pista derecha lanza al gato a 25 u/s sobre el abismo con el dash recargado.
- GEMA 5 (ruta opcional): usa el dash recargado tras el Wavedash en diagonal ↖ para recogerla bajo el arco y caer sobre D.

### 10 · Pasarela del Centinela

**Armaduras + Velocidad** · 32 × 16 tiles · origen 2D `(69, 110)` · entrada: derecha, piso en fila 13 · salida: izquierda, piso en fila 13 · ~25 s *(TAS 3.00 s, portales: 0)*

**Exige:** Cadena aérea hacia la izquierda: derrotar dos Armaduras en vuelo alternando plataforma D

```text
     0         1         2         3 
     01234567890123456789012345678901
  0  ################################
  1  ################################
  2  ................................
  3  ................................
  4  ................................
  5  ................................
  6  ................................
  7  ................................
  8  ................................
  9  ................................
 10  ................................
 11  ..........A....DDD....A.........
 12  .........####........####.....C.
 13  #####......................#####
 14  #####^^^^^^^^^^^^^^^^^^^^^^#####
 15  ################################
```

- Puente exterior custodiado por dos Armaduras sobre pinchos de hierro.
- Atraviesa la 1.ª armadura con dash ← para recargar, remata a la losa D y repite sobre la 2.ª armadura.

### 11 · Torreón Oeste

**Ascenso / Portales en Cadena** · 24 × 30 tiles · origen 2D `(45, 124)` · entrada: derecha, piso en fila 27 · salida: arriba (col 12) · ~35 s *(TAS 7.78 s, portales: 2)*

**Exige:** Doble fling vertical reutilizando el mismo pozo (recolocar portal naranja más arriba)

```text
     0         1         2   
     012345678901234567890123
  0  ###########....#########
  1  ###########....#########
  2  ##....................##
  3  ##....................##
  4  ##....................##
  5  ##........DDDD........##
  6  ##....................##
  7  ##....................##
  8  ##....................##
  9  ##....................##
 10  ##....................##
 11  ##....................##
 12  ##....................##
 13  ##.........######.....##
 14  ##.....PPPP...........##
 15  ##....................##
 16  ##....................##
 17  ##....................##
 18  ##....................##
 19  ##....................##
 20  ##....................##
 21  ##.......====.........##
 22  ##................PPPP##
 23  ##......................
 24  ##...........====.......
 25  ##......................
 26  ##...................C..
 27  ##..............########
 28  ##.....^^^^^^^^^########
 29  ###PPPP#################
```

- Sala de 30 tiles de altura ideal para usar la Vista Táctica (Tab) y planear ambos lanzamientos.
- 1.º lanza azul al pozo inferior y naranja a la losa baja derecha (fila 22) para alcanzar el balcón central (fila 13).
- 2.º recoloca solo el portal naranja en la losa alta izquierda (fila 14) y vuelve a lanzarte al mismo pozo azul para volar hasta la cima.

### 12 · Atalaya del Viento

**Ascenso / Wall-Bounce + Armadura** · 24 × 28 tiles · origen 2D `(45, 152)` · entrada: abajo (col 12, sello `=` anti-bucle) · salida: arriba (col 18) · ~30 s *(TAS 5.16 s, portales: 0)*

**Exige:** Wall-Bounce + derrota de Armadura en altura + plataforma D hacia la cima del torreón

```text
     0         1         2   
     012345678901234567890123
  0  #################....###
  1  #################....###
  2  ##...................W##
  3  ##...................W##
  4  ##...................W##
  5  ##............===....W##
  6  ##W..................W##
  7  ##W..................W##
  8  ##W..................W##
  9  ##W.G................W##
 10  ##W..................W##
 11  ##W...............DDDW##
 12  ##WDDD................##
 13  ##W.......A...........##
 14  ##W.....#########.....##
 15  ##W..................W##
 16  ##...................W##
 17  ##...................W##
 18  ##...................W##
 19  ##.....^^............W##
 20  ##.....#W............W##
 21  ##.....#W............W##
 22  ##.....#W......DDDD..W##
 23  ##.....#W.............##
 24  ##.....#W.............##
 25  ##.....#W.............##
 26  ##..........C.........##
 27  ###########====#########
```

- Rebota en el muro W derecho para subir al balcón central, derrota a la Armadura con dash y encadena un 2.º Wall-Bounce.
- GEMA 6 (ruta opcional): tras derrotar la Armadura (dash recargado), salta al nicho izquierdo D, coge la gema con dash ↑ y vuelve por el muro W.

## Zona D · Aguja Arcana

Regreso a la derecha por el Puente Arcano (fling horizontal de 24 u/s) y el Corredor del Relámpago, seguido de la Chimenea de Portales (32 tiles) y la Cámara de los Caballeros.

Hoja visual con tileset real y ruta TAS verificada: `Nivel2_Zona_D.png`.

### 13 · Puente Arcano

**Portales / Fling Horizontal** · 34 × 18 tiles · origen 2D `(59, 170)` · entrada: abajo (col 4, sello `=` anti-bucle) · salida: derecha, piso en fila 15 · ~25 s *(TAS 4.80 s, portales: 1)*

**Exige:** Fling horizontal de gran velocidad (caída vertical → disparo horizontal a 24 u/s)

```text
     0         1         2         3   
     0123456789012345678901234567890123
  0  ##################################
  1  ##################################
  2  ##................................
  3  ##P...............................
  4  ##P...............................
  5  ##P...............................
  6  ##P...............................
  7  ##................................
  8  ##....====........................
  9  ##................................
 10  ##................................
 11  ##.===............................
 12  ##................................
 13  ##...............DDDD.............
 14  ##....===.........................
 15  ##.........................#######
 16  ##..C.........^^^^^^^^^^^^^#######
 17  ###====###PPPP####################
```

- Sube por los andamios '=', coloca naranja en el muro izquierdo alto (col 2) y azul en el pozo inferior (fila 17).
- Al caer al pozo azul emerges horizontalmente desde el muro izquierdo a 24 u/s, aterrizando en la piedra D antes de rematar a la salida.

### 14 · Corredor del Relámpago

**Wavedash + Armaduras** · 36 × 16 tiles · origen 2D `(93, 168)` · entrada: izquierda, piso en fila 13 · salida: derecha, piso en fila 13 · ~25 s *(TAS 3.12 s, portales: 0)*

**Exige:** Wavedash derecho + cadena de Armaduras + plataforma D a máxima velocidad

```text
     0         1         2         3     
     012345678901234567890123456789012345
  0  ####################################
  1  ####################################
  2  ....................................
  3  ....................................
  4  ....................................
  5  .....................G..............
  6  ....................................
  7  ....................................
  8  ....................................
  9  ....................................
 10  ....................................
 11  ...............A....DDD...A.........
 12  .C............####.......####.......
 13  ########......................######
 14  ########^^^^^^^^^^^^^^^^^^^^^^######
 15  ####################################
```

- Ejecuta un Wavedash en la pista inicial para volar directamente hacia la 1.ª Armadura con el dash listo.
- GEMA 7 (ruta opcional): derrota la 1.ª Armadura, usa el dash recargado en diagonal ↗ para coger la gema sobre D antes de encadenar la 2.ª Armadura.

### 15 · Chimenea de Portales

**Ascenso / Doble Fling** · 24 × 32 tiles · origen 2D `(129, 184)` · entrada: izquierda, piso en fila 29 · salida: arriba (col 12) · ~35 s *(TAS 7.56 s, portales: 2)*

**Exige:** Chimenea de 32 tiles (Vista Táctica Tab): dos flings verticales encadenados al techo

```text
     0         1         2   
     012345678901234567890123
  0  ###########....#########
  1  ###########....#########
  2  ##....................##
  3  ##....................##
  4  ##....................##
  5  ##....................##
  6  ##........DDDD........##
  7  ##....................##
  8  ##....................##
  9  ##....................##
 10  ##....................##
 11  ##....................##
 12  ##....................##
 13  ##....................##
 14  ##.........######.....##
 15  ##.....PPPP...........##
 16  ##....................##
 17  ##....................##
 18  ##....................##
 19  ##....................##
 20  ##....................##
 21  ##....................##
 22  ##....................##
 23  ##........====........##
 24  ##PPPP................##
 25  ......................##
 26  ......====............##
 27  ......................##
 28  ..C.........^^^.......##
 29  ###############.......##
 30  ###############.......##
 31  ################PPPP####
```

- La chimenea más alta de la Aguja Arcana: usa la Vista Táctica (Tab) para ubicar las dos losas de lanzamiento.
- Sube al mirador, abre azul en el pozo derecho y naranja en la losa baja (fila 24), llega a la terraza central y repite subiendo naranja a la fila 15.

### 16 · Cámara de los Caballeros

**Ascenso / Armaduras + Wall-Bounce** · 26 × 28 tiles · origen 2D `(129, 212)` · entrada: abajo (col 12, sello `=` anti-bucle) · salida: arriba (col 13) · ~35 s *(TAS 6.30 s, portales: 0)*

**Exige:** Tres niveles verticales custodiados por Armaduras, enlazados por plataformas D y Wall-Bounce

```text
     0         1         2     
     01234567890123456789012345
  0  ############....##########
  1  ############....##########
  2  ##......................##
  3  ##......................##
  4  ##W.....................##
  5  ##W.....................##
  6  ##W.......=======.......##
  7  ##W.....................##
  8  ##W.....................##
  9  ##W.....................##
 10  ##W.....................##
 11  ##W.....................##
 12  ##W..DDD................##
 13  ##W....................W##
 14  ##W.G........A.........W##
 15  ##W.......##########...W##
 16  ##W....................W##
 17  ##..DDD................W##
 18  ##.....................W##
 19  ##.....................W##
 20  ##.....................W##
 21  ##.................DDD.W##
 22  ##.....................W##
 23  ##.......A..............##
 24  ##....##########........##
 25  ##......................##
 26  ##..........C...........##
 27  ###########====###########
```

- Derrota la Armadura de cada planta para recargar el dash y subir por el muro W opuesto mediante Wall-Bounce.
- GEMA 8 (ruta opcional): tras derrotar la 2.ª Armadura en la planta media, baja al nicho izquierdo D (fila 17), recoge la gema y sube por el muro W izquierdo.

## Zona E · La Cima

Ascenso final sobre las nubes combinando todas las mecánicas (Espiral de Piedra, Puente de las Nubes y el Último Ascenso de 34 tiles) hasta el altar abierto de La Cima (`M`).

Hoja visual con tileset real y ruta TAS verificada: `Nivel2_Zona_E.png`.

### 17 · Espiral de Piedra

**Ascenso / Mixto** · 26 × 30 tiles · origen 2D `(129, 242)` · entrada: abajo (col 13, sello `=` anti-bucle) · salida: arriba (col 13) · ~40 s *(TAS 8.44 s, portales: 1)*

**Exige:** Ascenso espiral mixto: Wall-Bounce + Armadura + fling vertical de portales + plataformas D

```text
     0         1         2     
     01234567890123456789012345
  0  ############....##########
  1  ############....##########
  2  ##......................##
  3  ##......................##
  4  ##.....................W##
  5  ##.....................W##
  6  ##..........====.......W##
  7  ##.....................W##
  8  ##.....................W##
  9  ##..................G..W##
 10  ##......DDDD...........W##
 11  ##.....................W##
 12  ##.................DDD.W##
 13  ##.....................W##
 14  ##.....................W##
 15  ##......................##
 16  ##......................##
 17  ##......................##
 18  ##........A............W##
 19  ##.......#########.....W##
 20  ##.PPPP................W##
 21  ##.....................W##
 22  ##.....................W##
 23  ##.....................W##
 24  ##.....................W##
 25  ##.....................W##
 26  ##...............DDD...W##
 27  ##.....................W##
 28  ##...........C..........##
 29  ############====####PPP###
```

- Combina todas las mecánicas verticales en una sola espiral: Wall-Bounce derecho, derrota de Armadura y fling desde el pozo.
- GEMA 9 (ruta opcional): desde la plataforma '=' superior, salta a la cornisa D derecha, recoge la gema y regresa con Wall-Bounce en el muro W.

### 18 · Puente de las Nubes

**Clímax Horizontal** · 36 × 18 tiles · origen 2D `(111, 260)` · entrada: abajo (col 31, sello `=` anti-bucle) · salida: izquierda, piso en fila 15 · ~30 s *(TAS 3.64 s, portales: 1)*

**Exige:** Clímax horizontal: Wavedash izquierdo → dash contra Armadura → portal sobre el portón nublado

```text
     0         1         2         3     
     012345678901234567890123456789012345
  0  ####################################
  1  ####################################
  2  ..PPP.............................##
  3  ..................................##
  4  ..................................##
  5  ..................................##
  6  ..................................##
  7  ..................................##
  8  ..................................##
  9  ..................................##
 10  ......^^^.........................##
 11  ......###.........................##
 12  ......###.........................##
 13  ......###.PPPP...A................##
 14  ......###.####..####..............##
 15  #########...............######....##
 16  #########^^^^^^^^^^^^^^^######.C..##
 17  ##############################====##
```

- Puente aéreo entre las nubes que une la Aguja Arcana con la corona central de la Torre.
- Wavedash desde la pista derecha, atraviesa a la Armadura en vuelo para aterrizar en la losa portal y teletranspórtate sobre el portón final.

### 19 · Último Ascenso

**Clímax Vertical** · 26 × 34 tiles · origen 2D `(85, 276)` · entrada: derecha, piso en fila 31 · salida: arriba (col 13) · ~45 s *(TAS 10.86 s, portales: 1)*

**Exige:** Prueba final de 34 tiles (Vista Táctica Tab): D + Wall-Bounce + Armadura + gran fling vertical + Wall-Bounce

```text
     0         1         2     
     01234567890123456789012345
  0  ############....##########
  1  ############....##########
  2  ##.....................W##
  3  ##.....................W##
  4  ##W....................W##
  5  ##W.........====.......W##
  6  ##W....................W##
  7  ##W..G.................W##
  8  ##W....................W##
  9  ##W................DDD.W##
 10  ##W.DDD................W##
 11  ##W....................W##
 12  ##W........######.......##
 13  ##......................##
 14  ##......................##
 15  ##......................##
 16  ##W.....................##
 17  ##W.....................##
 18  ##W.....................##
 19  ##W.....................##
 20  ##W..........A..........##
 21  ##W......#########......##
 22  ##W................PPPP.##
 23  ##W.....................##
 24  ##W.....................##
 25  ##W.....DDD.............##
 26  ##W.....................##
 27  ##........................
 28  ##............DDD.........
 29  ##........................
 30  ##.....................C..
 31  ##.................#######
 32  ##.....^^^^^^^^^^^^#######
 33  ###PPPP###################
```

- La sala más alta de Purr-tales (34 tiles): reúne cada mecánica aprendida en el ascenso a la Torre.
- Fase 1: escala por D y Wall-Bounce izquierdo al balcón central. Fase 2: derrota a la Armadura y ejecuta un fling de 12 tiles desde el pozo azul.
- GEMA 10 (ruta opcional): desde el balcón superior (fila 12), haz salto + dash ↖ a la cornisa D izquierda, coge la 10.ª gema y regresa con el dash/muro W.

### 20 · La Cima de la Torre

**Meta** · 26 × 18 tiles · origen 2D `(85, 294)` · entrada: abajo (col 13, sello `=` anti-bucle) · salida: meta (`M`) · ~10 s *(TAS 2.76 s, portales: 0)*

**Exige:** Cima panorámica bajo las estrellas: escalinata triunfal hacia la Meta (M)

```text
     0         1         2     
     01234567890123456789012345
  0  #........................#
  1  #........................#
  2  #........................#
  3  #........................#
  4  #........................#
  5  #........................#
  6  #........................#
  7  #............M...........#
  8  #.........######.........#
  9  #........................#
 10  #........................#
 11  #........========........#
 12  #........................#
 13  #........................#
 14  #####====........====#####
 15  #####................#####
 16  #####........C.......#####
 17  ############====##########
```

- Remate abierto al cielo nocturno por encima de las nubes: sin peligros, solo el ascenso ceremonial al altar.
- Al tocar la Meta (M) en la cúspide se completa el Nivel 2: La Torre.
