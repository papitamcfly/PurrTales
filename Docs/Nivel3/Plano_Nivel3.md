# Nivel 3: La Fortaleza ("Mixto · Máxima Velocidad + Jefe Final") — Plano Completo (40 salas)

Diseño verificado físicamente en `Docs/Nivel3/verificacion/` (réplica exacta de `PlayerMovement.cs`, `PlayerDash.cs` con Wavedash/Hyperdash/Wall-Bounce, `PortalManager.cs`, más las mecánicas exclusivas de La Fortaleza: Lava Arcana `~`, Cráneo Flotante `K`, Orbe Oscuro `O`, Conducto de Energía `E` y Duelo contra el Villano `V` de 3 fases).

- **Dimensiones totales de la fortaleza encadenada:** `354 × 274` tiles (`X: [0, 354]`, `Y: [-16, 258]`), **40 salas**, **0 traslapes** de `RoomZone`.
- **Encadenamiento real en 4 direcciones:** combina transiciones horizontales `R→L` / `L→R`, ascensos `T→B` (todos con sello `=` anti-bucle) y descenso de alta velocidad `B→T` (Salas `24 → 25`).
- **Portales activos desde la Sala 01** (`portalGunUnlockedAtStart = true`). Las salas amplias (26–36 tiles) aprovechan la **Vista Táctica (`Tab`)**.
- **10 Gemas coleccionables (`G`):** 2 por zona (Zonas A–E), todas verificadas `10/10` con ruta de recogida y salida viva en `verificacion/gemas.py`.
- **Tiempo estimado 1.ª partida:** ~15 min 55 s (955 s en 40 salas, incluyendo la Boss Fight).

## Leyenda y Sprites Reales del Proyecto (PPU = 16)

| Símbolo | Elemento | Sprite real | Comportamiento físico |
| --- | --- | --- | --- |
| `#` | Obsidiana / Fortaleza (`Ground`) | `N3_Tileset_Fortaleza.png` | Sólida; NO se escala (variante interior con runa brillante) |
| `W` | Muro escalable (`Wall`) | `N3_Tileset_Fortaleza.png` (tinte cian) | Permite Wall-Slide, Wall-Jump y Wall-Bounce |
| `P` | Superficie arcana (`PortalSurface`) | `Superficie_Portal_Universal.png` | Única superficie válida para abrir portales azul/naranja |
| `=` | Plataforma One-Way | `N3_Plataformas_Decoracion.png` | Se atraviesa desde abajo; sella las entradas `B` contra bucles |
| `~` | Lava arcana (`Hazard`) | `N3_Lava_Arcana.png` (16×32, 8 fr.) | Letal al contacto; cubre fosos y bordes de la arena |
| `^ v < >` | Pinchos de hierro (`Hazard`) | `N2_Pinchos_Hierro.png` (64×16) | Hitbox letal de medio tile en muros/techos/dinteles |
| `K` | Cráneo flotante | `N3_Craneo_Flotante.png` (11 fr.) | Tocarlo sin dash mata; atravesarlo con dash lo destruye y recarga dash |
| `O` | Orbe oscuro | `N3_Orbe_Oscuro.png` (8 fr.) | Proyectil móvil en patrulla lineal; siempre letal (incluso con dash) |
| `E` | Conducto de energía | `N3_Conducto_Energia.png` (48×16, 8 fr.) | Haz de energía de 3 tiles; letal en fase ON, seguro en fase OFF |
| `V` | Villano (Jefe Final) | `Villano.png` (32×32, 21 fr.) | Jefe de 3 fases en Sala 39; golpear con dash tras portales 3 veces |
| `H` | Hechicera | `Hechicera.png` (32×32, 10 fr.) | Cautiva al fondo/arriba en Sala 39; liberada en Sala 40 |
| `G` | Gema coleccionable | `N1_Gema.png` | 10 coleccionables opcionales (2 por zona A–E, `10/10` verificadas) |
| `C` | Checkpoint / Farol | `N1_Farol_Checkpoint.png` | Punto de respawn (incluye checkpoints intermedios en salas largas) |
| `@` / `M` | Inicio / Meta Final | `UI_Mapa_Gato.png` / `N1_Corazon_Meta.png` | Inicio del nivel (Sala 01) y cierre final (Sala 40) |

## Tabla Resumen de las 40 Salas

| Sala | Nombre | Zona | Dim. | Dir. | Mecánica principal | Gemas | Checkpoints | Tiempo est. |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `01` | Portón de Obsidiana | A · Puente de Obsidiana | `26×16` | `L→R` | Portales + Lava | — | — | ~15 s |
| `02` | Puente en Llamas | A · Puente de Obsidiana | `30×16` | `L→R` | Wavedash + Lava | — | 1 | ~14 s |
| `03` | Cráneos del Puente | A · Puente de Obsidiana | `30×16` | `L→R` | Cráneos (K) | Sí (#1) | 1 | ~18 s |
| `04` | Cañón de Obsidiana | A · Puente de Obsidiana | `32×16` | `L→R` | Fling Horizontal + K | — | 1 | ~20 s |
| `05` | Arcos de Magma | A · Puente de Obsidiana | `32×16` | `L→R` | Velocidad + Portal + K | — | 1 | ~22 s |
| `06` | Bastión del Puente | A · Puente de Obsidiana | `26×18` | `L→T` | Mixta en L (L→T) | Sí (#2) | 1 | ~24 s |
| `07` | Pozo de Energía | B · Conductos del Abismo | `24×20` | `B→L` | Intro Conducto (E) | — | 1 | ~20 s |
| `08` | Galería de Conductos | B · Conductos del Abismo | `30×16` | `R→L` | Velocidad + Conductos (E) | — | 1 | ~20 s |
| `09` | Orbes del Abismo | B · Conductos del Abismo | `28×16` | `R→L` | Intro Orbe Oscuro (O) | Sí (#3) | 1 | ~22 s |
| `10` | Cámara de Compuertas | B · Conductos del Abismo | `26×22` | `R→T` | Mixta en L (R→T) | — | 1 | ~25 s |
| `11` | Chimenea Eléctrica | B · Conductos del Abismo | `24×20` | `B→L` | Vertical + Conductos (E) + K | — | 1 | ~22 s |
| `12` | Corredor del Vacío | B · Conductos del Abismo | `32×16` | `R→L` | Velocidad + O + E + K | Sí (#4) | 1 | ~24 s |
| `13` | Compuerta del Torreón | B · Conductos del Abismo | `26×18` | `R→T` | Mixta (R→T) + C | — | 2 | ~22 s |
| `14` | Base del Torreón | C · Torreón Interior | `24×24` | `B→T` | Wall-Jump + Wall-Bounce | — | 1 | ~22 s |
| `15` | Escalera de Cráneos | C · Torreón Interior | `24×24` | `B→T` | Cadena de Cráneos Vertical | Sí (#5) | 1 | ~25 s |
| `16` | Bóveda de Portales | C · Torreón Interior | `26×26` | `B→T` | Portales Verticales (Tab) | — | 1 | ~28 s |
| `17` | Mirador del Torreón | C · Torreón Interior | `26×22` | `B→R` | Mixta (B→R) + E + W | — | 1 | ~22 s |
| `18` | Anexo de los Orbes | C · Torreón Interior | `28×20` | `L→T` | Mixta (L→T) + O + K | Sí (#6) | 1 | ~24 s |
| `19` | Aguja de la Inercia | C · Torreón Interior | `24×26` | `B→T` | Vertical Avanzado (26t) | — | 1 | ~28 s |
| `20` | Corona del Torreón | C · Torreón Interior | `26×22` | `B→R` | Cima + Transición (B→R) | — | 2 | ~18 s |
| `21` | Pista de Obsidiana | D · Galería de la Inercia | `34×16` | `L→R` | Velocidad · Hyperdash + K | — | 1 | ~18 s |
| `22` | Cañón Gravitatorio | D · Galería de la Inercia | `32×20` | `L→R` | Cañón de Portales | Sí (#7) | 1 | ~24 s |
| `23` | Túnel de Rayos | D · Galería de la Inercia | `34×18` | `L→R` | Velocidad + E + O + C | — | 2 | ~25 s |
| `24` | Pozo Acelerador | D · Galería de la Inercia | `26×22` | `L→B` | Descenso Rápido (L→B) | — | 1 | ~18 s |
| `25` | Cámara de Rebote | D · Galería de la Inercia | `28×20` | `T→R` | Entrada T→R + Portal Fling | — | 1 | ~20 s |
| `26` | Galería del Relámpago | D · Galería de la Inercia | `34×18` | `L→R` | Wavedash + 3 Cráneos + C | Sí (#8) | 2 | ~25 s |
| `27` | Estación de Impulso | D · Galería de la Inercia | `30×20` | `L→T` | Catapulta Vertical (L→T) | — | 2 | ~22 s |
| `28` | Antesala del Crisol | E · El Crisol Arcano | `26×22` | `B→T` | Vertical Mixto (W+E+K+O) | — | 1 | ~24 s |
| `29` | Forja de Portales | E · El Crisol Arcano | `28×22` | `B→R` | Portal Aéreo + E + K | — | 1 | ~24 s |
| `30` | Crisol de Fuego | E · El Crisol Arcano | `34×18` | `L→R` | Maestría H + Checkpoint | Sí (#9) | 2 | ~28 s |
| `31` | Chimenea del Caos | E · El Crisol Arcano | `28×24` | `L→T` | Mixta en L (L→T) + P + O | — | 1 | ~26 s |
| `32` | Bóveda de Reacción | E · El Crisol Arcano | `26×24` | `B→L` | Portal de Reacción (B→L) | — | 1 | ~26 s |
| `33` | Puente del Crisol | E · El Crisol Arcano | `34×18` | `R→L` | Portal + E + O + K + C | — | 2 | ~28 s |
| `34` | Pasillo de la Maestría | E · El Crisol Arcano | `32×20` | `R→L` | Todas las Mecánicas · Gema 10 | Sí (#10) | 2 | ~30 s |
| `35` | Torre del Juicio | E · El Crisol Arcano | `28×24` | `R→T` | Mixta (R→T) + W + E + K | — | 1 | ~26 s |
| `36` | Prueba Final del Crisol | E · El Crisol Arcano | `26×24` | `B→R` | Ascenso Portal + K (B→R) | — | 1 | ~28 s |
| `37` | Calzada del Trono | F · Salón del Trono y Rescate | `26×16` | `L→R` | Aproximación Dramática | — | 1 | ~18 s |
| `38` | Antesala del Villano | F · Salón del Trono y Rescate | `22×16` | `L→R` | Último Checkpoint | — | 1 | ~8 s |
| `39` | Salón del Trono (Jefe) | F · Salón del Trono y Rescate | `36×20` | `L→R` | Boss Fight · 3 Fases | — | 1 | ~90 s |
| `40` | Cámara del Rescate | F · Salón del Trono y Rescate | `26×16` | `L→M` | Rescate + Meta Final (M) | — | — | ~12 s |

## Diseño de la Boss Fight — Sala 39: Salón del Trono (`36 × 20` tiles)

La **Sala 39** es el clímax de *Purr-tales*. Combina toda la maestría de portales, dash aéreo y lectura de peligros en una arena amplia con **5 superficies `PortalSurface` (`P`)** estratégicas, plataformas `OneWay` (`=`) en dos alturas, fosos de lava arcana (`~`) en los bordes y la **Hechicera cautiva (`H`)** suspendida en lo alto del fondo (`col 22, fila 4`) animando al jugador (`Idle_Cautiva` / `Pidiendo_Ayuda`).

### Anatomía de la Arena
- **Piso principal de obsidiana:** columnas `6..29` (fila `17`, `y = 3`).
- **Fosos de lava laterales:** columnas `3..5` y `30..32` (castigan el mal posicionamiento en los bordes).
- **5 Superficies de Portales (`P`):**
  1. `P` Piso Oeste (`cols 9..11`, fila `17`) — lanzadera hacia muro este o techo.
  2. `P` Piso Este (`cols 24..26`, fila `17`) — lanzadera hacia techo central o muro oeste.
  3. `P` Muro Oeste (`col 1`, filas `6..9`, normal `+X`) — cañón horizontal hacia el flanco oeste/centro.
  4. `P` Muro Este (`col 34`, filas `6..9`, normal `-X`) — cañón horizontal hacia el flanco este/centro.
  5. `P` Bóveda Techo (`cols 16..19`, fila `2`, normal `-Y`) — caída en picada directa sobre el centro.
- **Plataformas `OneWay` (`=`):** dos plataformas medias (`8..13` y `22..27`, fila `12`), estrado central (`15..20`, fila `13`) y dos galerías altas (`9..12` y `23..26`, fila `7`) para esquivar y reposicionarse.

### Las 3 Fases del Villano (`Villano.png` — 21 frames de 32×32)

| Fase | HP | Posición del Villano | Animaciones usadas | Patrón de ataque (`O` + `E`) | Estrategia Portal + Dash (verificada) |
| --- | --- | --- | --- | --- | --- |
| **Fase 1** | `3 → 2` | Flanco aéreo Este `(col 27, fila 9)` · `(27.5, 10.5)` | `Idle_Flotando` (fr. 0–7) → `Casteo_Portal` (fr. 8–11) → `Dano` (fr. 12–15) | **Orbe Oscuro `O1`** barre el centro (`cols 13..21, fila 10`, `v=4.0 u/s`) + **Conducto `E1`** pulsa bajo el centro (`on 1.2s / off 1.6s`). | Abre **Azul** en `P` Piso Oeste (`x=10.5`) y **Naranja** en `P` Muro Este (`x=34, y=12`); cae al azul, sal lanzado a la izquierda y ejecuta **Dash `←`** directo al Villano (**Golpe 1**). |
| **Fase 2** | `2 → 1` | Bóveda Central Alta `(col 17, fila 6)` · `(17.5, 13.5)` | `Casteo_Portal` (teletransporte) → `Idle_Flotando` → `Dano` | Se activan **Conducto `E2`** (flanco bajo este, en contrafase `1.4s`) y **Orbe Oscuro `O2`** en la zona baja oeste (`cols 11..15, fila 15`, `v=3.2 u/s`), manteniendo `O1` en el centro. | Espera a que `O1` pase a la izquierda (`x < 14.5`). Abre **Azul** en `P` Piso Este (`x=25.5`) y **Naranja** en `P` Techo Central (`x=17.5, y=17`); cae desde el techo y ejecuta **Dash `↓`** sobre el Villano (**Golpe 2**), usando la recarga de dash para escapar a la derecha (`→`). |
| **Fase 3** | `1 → 0` | Flanco aéreo Oeste `(col 8, fila 9)` · `(8.5, 10.5)` | `Casteo_Portal` rápido → `Idle_Flotando` → `Dano` → `Derrota` (fr. 16–20) | Todos los peligros activos simultáneamente (`E1`, `E2` alternados + `O1`, `O2` cruzando la arena), presionando el piso central. | Desde el piso este, abre **Azul** en `P` Piso Este (`x=25.5`) y **Naranja** en `P` Muro Oeste (`x=2, y=12`); entra al azul, sal disparado a la derecha y remata con **Dash `→`** directo al Villano (**Golpe 3 = Derrota**). |

### Ventana de Vulnerabilidad, Derrota y Secuencia de Rescate (Sala 40)
1. **Ventana de vulnerabilidad (`Dano`, fr. 12–15):** Al conectar cada golpe con dash, el Villano reproduce su flash blanco de daño, otorga `0.50 s` de invulnerabilidad, **recarga instantáneamente el dash del jugador** para permitir una salida limpia en el aire y se teletransporta (`Casteo_Portal`, fr. 8–11) a la posición de la siguiente fase.
2. **Derrota (`Derrota`, fr. 16–20):** Tras el 3.er golpe, el Villano se desintegra en partículas arcanas, se apagan los conductos/orbes, se rompe la prisión de la Hechicera y **se desbloquea el portón oriental (`R:17`)**.
3. **Sala 40 · Cámara del Rescate (`26 × 16`):** El jugador cruza el foso de lava derecho hacia la sala final sin peligros, asciende la escalinata ceremonial donde la **Hechicera liberada (`H`, `Hechicera.png` fr. 6–9)** lo recibe junto al altar y toca la **Meta Final (`M`)** para completar *Purr-tales*.

## Zona A · Puente de Obsidiana

Entrada horizontal de alta velocidad sobre lava arcana (`~`), portales activos desde la Sala 01, introducción a los Cráneos Flotantes (`K`) y giro vertical en L (`06`). **Gemas #1 (03) y #2 (06).**

Hoja visual con tileset real y ruta TAS verificada: `Nivel3_Zona_A.png`.

### 01 · Portón de Obsidiana

**Portales + Lava** · 26 × 16 tiles · origen 2D `(0, 0)` · entrada: izquierda, piso en fila 13 · salida: derecha, piso en fila 13 · ~15 s *(TAS 3.10 s, portales: 1)*

**Exige:** Portales activos desde el inicio: saltar sobre lava arcana y cruzar el portón de obsidiana

```text
     0         1         2     
     01234567890123456789012345
  0  ##########################
  1  ##########################
  2  .................PPP......
  3  ..........................
  4  ..........................
  5  ..........................
  6  ..........................
  7  ..........................
  8  ..........................
  9  ...........^^^^...........
 10  .......===.####...........
 11  ...........####...........
 12  .@.........####...........
 13  ###PPP#....####....#######
 14  #######~~~~####~~~~#######
 15  #######~~~~####~~~~#######
```

- Presenta la lava arcana (`~`) bajo el puente y exige portales desde la primera sala.
- Sube al mirador `=`, abre naranja en la bóveda derecha y azul en el suelo izquierdo, y cae para cruzar.

### 02 · Puente en Llamas

**Wavedash + Lava** · 30 × 16 tiles · origen 2D `(26, 0)` · entrada: izquierda, piso en fila 13 · salida: derecha, piso en fila 13 · ~14 s *(TAS 1.76 s, portales: 0)*

**Exige:** Wavedash / Hyperdash y dash aéreo a máxima velocidad sobre fosos de lava arcana

```text
     0         1         2         
     012345678901234567890123456789
  0  ##############################
  1  ##############################
  2  ..............................
  3  ..............................
  4  ..............................
  5  ..............................
  6  ..............................
  7  ..............................
  8  ..............................
  9  ..............................
 10  ...................===........
 11  ..............................
 12  .C............................
 13  ######......####........######
 14  ######~~~~~~####~~~~~~~~######
 15  ######~~~~~~####~~~~~~~~######
```

- Dos tramos amplios sobre lava (6 y 8 tiles) diseñados para encadenar Wavedash o salto + dash.
- La plataforma `=` ofrece margen visual si el jugador llega un poco bajo al segundo salto.

### 03 · Cráneos del Puente

**Cráneos (K)** · 30 × 16 tiles · origen 2D `(56, 0)` · entrada: izquierda, piso en fila 13 · salida: derecha, piso en fila 13 · ~18 s *(TAS 2.46 s, portales: 0)*

**Exige:** Introducción al Cráneo Flotante (K): atravesarlo con dash lo destruye y recarga el dash en el aire

```text
     0         1         2         
     012345678901234567890123456789
  0  ##############################
  1  ##############################
  2  ..............................
  3  ..............................
  4  ..............................
  5  ...................G..........
  6  ..............................
  7  ..............................
  8  ..............................
  9  ...................K..........
 10  .........K............K.......
 11  ..............................
 12  .C...........###..............
 13  #####........###.........#####
 14  #####~~~~~~~~###~~~~~~~~~#####
 15  #####~~~~~~~~###~~~~~~~~~#####
```

- Cráneo 1 enseña la recarga de dash sobre un foso corto; Cráneos 2 y 3 piden encadenar dos dashes seguidos.
- Gema #1: tras destruir Cráneo 2 con dash, usa la recarga para dashear hacia arriba (↑) a la gema y cae con dash a Cráneo 3.

### 04 · Cañón de Obsidiana

**Fling Horizontal + K** · 32 × 16 tiles · origen 2D `(86, 0)` · entrada: izquierda, piso en fila 13 · salida: derecha, piso en fila 13 · ~20 s *(TAS 3.76 s, portales: 1)*

**Exige:** Fling horizontal por portales combinado con cadena de cráneos flotantes sobre un lago de lava

```text
     0         1         2         3 
     01234567890123456789012345678901
  0  ################################
  1  ################################
  2  ##..............................
  3  ##..............................
  4  ##..............................
  5  #P..............................
  6  #P..............................
  7  #P..............................
  8  #P..............................
  9  #..........K....................
 10  .................K.....K........
 11  ................................
 12  .C..............................
 13  ######.PPP.................#####
 14  ######~###~~~~~~~~~~~~~~~~~#####
 15  ######~###~~~~~~~~~~~~~~~~~#####
```

- Abre azul en la losa del suelo (x=8) y naranja en el muro superior izquierdo (x=1, mirando a la derecha).
- Salta alto hacia el portal azul para salir disparado en horizontal y encadena los 3 cráneos flotantes.

### 05 · Arcos de Magma

**Velocidad + Portal + K** · 32 × 16 tiles · origen 2D `(118, 0)` · entrada: izquierda, piso en fila 13 · salida: derecha, piso en fila 13 · ~22 s *(TAS 2.24 s, portales: 1)*

**Exige:** Ritmo continuo: dash por cráneo, portal a través de un arco alto y salida lanzada a otro cráneo

```text
     0         1         2         3 
     01234567890123456789012345678901
  0  ################################
  1  ################################
  2  ......................PPP.......
  3  ................................
  4  ................................
  5  ................................
  6  ................................
  7  ................................
  8  ................................
  9  ..................^^............
 10  .........K........##....K.......
 11  ..................##............
 12  .C...........#PPP.##............
 13  #####........####.##.......#####
 14  #####~~~~~~~~####~##~~~~~~~#####
 15  #####~~~~~~~~####~##~~~~~~~#####
```

- Atraviesa el primer cráneo con dash para aterrizar en la isla central con superficie portal `P`.
- Apunta a la bóveda derecha `P` por encima del dintel con pinchos, abre azul en la isla y salta al portal.

### 06 · Bastión del Puente

**Mixta en L (L→T)** · 26 × 18 tiles · origen 2D `(150, 2)` · entrada: izquierda, piso en fila 15 · salida: arriba (col 18) · ~24 s *(TAS 5.08 s, portales: 0)*

**Exige:** Primera sala mixta en L: sprint horizontal sobre lava con cráneos + giro vertical con wall-jumps

```text
     0         1         2     
     01234567890123456789012345
  0  #################....#####
  1  #################....#####
  2  ...............W......W.##
  3  ...............W......W.##
  4  ...............W......W.##
  5  ......G........W......W.##
  6  ...............W..====W.##
  7  ....=====......W......W.##
  8  ...............W......W.##
  9  ......................W.##
 10  ......................W.##
 11  .....======.....====..W.##
 12  ........K...K.........W.##
 13  ......................W.##
 14  .C....................W.##
 15  #####...........##########
 16  #####~~~~~~~~~~~##########
 17  #####~~~~~~~~~~~##########
```

- Cierra la Zona A girando el recorrido de horizontal a vertical (`L→T`) hacia los Conductos del Abismo.
- Gema #2: desde la plataforma intermedia (fila 11), salta y dashea a la izquierda hacia el balcón `=` (col 6, fila 5) y vuelve al pozo.

## Zona B · Conductos del Abismo

Recorrido mixto horizontal/vertical hacia el ala oeste; introduce los Conductos de Energía pulsantes (`E`) y los Orbes Oscuros (`O`). **Gemas #3 (09) y #4 (12).**

Hoja visual con tileset real y ruta TAS verificada: `Nivel3_Zona_B.png`.

### 07 · Pozo de Energía

**Intro Conducto (E)** · 24 × 20 tiles · origen 2D `(156, 22)` · entrada: abajo (col 12, sello `=` anti-bucle) · salida: izquierda, piso en fila 15 · ~20 s *(TAS 4.02 s, portales: 0)*

**Exige:** Introducción al Conducto de Energía (E): leer el ciclo ON/OFF (1.20s / 1.40s) al subir y girar a la izquierda

```text
     0         1         2   
     012345678901234567890123
  0  ########################
  1  ########################
  2  ##....................##
  3  ##....................##
  4  ##....................##
  5  ##....................##
  6  ##....................##
  7  ##....................##
  8  ##....................##
  9  ##....................##
 10  ##....=====...........##
 11  ......................##
 12  ......................##
 13  ......EEE.............##
 14  ..........======......##
 15  ######................##
 16  ######.....EEE........##
 17  ######........C.......##
 18  ###########....#########
 19  ###########====#########
```

- Entrada vertical `B:12` sellada con `=` anti-bucle; el jugador aterriza seguro y observa los haces de energía.
- Los dos conductos `E` (3 tiles de ancho c/u) pulsan en contrafase: espera la ventana OFF para saltar y cruzar a la izquierda.

### 08 · Galería de Conductos

**Velocidad + Conductos (E)** · 30 × 16 tiles · origen 2D `(126, 20)` · entrada: derecha, piso en fila 13 · salida: izquierda, piso en fila 13 · ~20 s *(TAS 4.68 s, portales: 0)*

**Exige:** Carrera hacia la izquierda sincronizando saltos y dashes con los ciclos de 3 conductos de energía

```text
     0         1         2         
     012345678901234567890123456789
  0  ##############################
  1  ##############################
  2  ..............................
  3  ..............................
  4  ..............................
  5  ..............................
  6  ..............................
  7  ..............................
  8  ..............................
  9  ......EEE.....EEE....EEE......
 10  ..............................
 11  ...............K..............
 12  ..........###.....###.......C.
 13  #####.....###.....###....#####
 14  #####~~~~~###~~~~~###~~~~#####
 15  #####~~~~~###~~~~~###~~~~#####
```

- Tres conductos de 3 tiles alternan su fase sobre el río de lava; puedes esperar el pulso o pasar por debajo usando el cráneo `K`.

### 09 · Orbes del Abismo

**Intro Orbe Oscuro (O)** · 28 × 16 tiles · origen 2D `(98, 20)` · entrada: derecha, piso en fila 13 · salida: izquierda, piso en fila 13 · ~22 s *(TAS 3.10 s, portales: 0)*

**Exige:** Introducción al Orbe Oscuro (O): proyectil móvil letal incluso durante el dash; leer ventanas de paso

```text
     0         1         2       
     0123456789012345678901234567
  0  ############################
  1  ############################
  2  ............................
  3  ............................
  4  .............O..............
  5  ...............G............
  6  ............................
  7  ..............====..........
  8  ............................
  9  ............................
 10  .........O..........O.......
 11  ............................
 12  ..............####........C.
 13  #####.........####.....#####
 14  #####~~~~~~~~~####~~~~~#####
 15  #####~~~~~~~~~####~~~~~#####
```

- Los Orbes Oscuros (`O`) NO pueden destruirse con dash: esquívalos leyendo su patrulla vertical/horizontal.
- Gema #3: sube a la plataforma alta `=` central (fila 7), esquiva el orbe superior y salta hacia la salida izquierda.

### 10 · Cámara de Compuertas

**Mixta en L (R→T)** · 26 × 22 tiles · origen 2D `(72, 26)` · entrada: derecha, piso en fila 19 · salida: arriba (col 12) · ~25 s *(TAS 4.52 s, portales: 1)*

**Exige:** Transición R→T: sortear orbe y lava, abrir portales para subir al tiro central y cruzar el conducto superior

```text
     0         1         2     
     01234567890123456789012345
  0  ###########....###########
  1  ###########....###########
  2  ##.......W......W.......##
  3  ##.......W......W.......##
  4  ##.......W......W.......##
  5  ##W......W.EEE.........P##
  6  ##W......W.............P##
  7  ##W......W.............P##
  8  ##W......W======.......P##
  9  ##W.....................##
 10  ##W.....................##
 11  ##W.....................##
 12  ##W.....................##
 13  ##......................##
 14  ##........======........##
 15  ##........................
 16  ##........................
 17  ##...............O........
 18  ##......................C.
 19  ###PPP#...#PPP......######
 20  #######~~~####~~~~~~######
 21  #######~~~####~~~~~~######
```

- Combina orbe oscuro en la entrada con ascenso por portales/wall-jump y un conducto pulsante bajo el vano `T:12`.

### 11 · Chimenea Eléctrica

**Vertical + Conductos (E) + K** · 24 × 20 tiles · origen 2D `(72, 46)` · entrada: abajo (col 12, sello `=` anti-bucle) · salida: izquierda, piso en fila 16 · ~22 s *(TAS 4.10 s, portales: 0)*

**Exige:** Ascenso corto entre conductos alternados + caída controlada y dash por cráneo hacia la salida izquierda

```text
     0         1         2   
     012345678901234567890123
  0  ########################
  1  ########################
  2  ##.......W......W.....##
  3  ##.......W......W.....##
  4  ##.......W......W.....##
  5  ##.......W......W.....##
  6  ##.......W.=====W.....##
  7  ##.......W......W.....##
  8  ##.......W.EEE..W.....##
  9  ##.......W......W.....##
 10  ##..............W.....##
 11  ##..............W.....##
 12  .......K........W.....##
 13  ..........======W.....##
 14  .....EEE........W.....##
 15  ................W.....##
 16  #####......EEE..W.....##
 17  #####.........C.W.....##
 18  ###########....#########
 19  ###########====#########
```

- El jugador sube desde `B:12`, sortea el conducto bajo hacia la repisa central y gira a la izquierda atravesando `K`.

### 12 · Corredor del Vacío

**Velocidad + O + E + K** · 32 × 16 tiles · origen 2D `(40, 43)` · entrada: derecha, piso en fila 13 · salida: izquierda, piso en fila 13 · ~24 s *(TAS 3.24 s, portales: 0)*

**Exige:** Combinación de alta velocidad hacia la izquierda: cráneos flotantes, orbe oscuro vertical y conducto pulsante

```text
     0         1         2         3 
     01234567890123456789012345678901
  0  ################################
  1  ################################
  2  ................................
  3  ................................
  4  .................G..............
  5  ................................
  6  ................===.............
  7  ............EEE.................
  8  ................................
  9  .......K...K....................
 10  .......................K........
 11  ....................O...........
 12  ...............####...........C.
 13  #####..........####........#####
 14  #####~~~~~~~~~~####~~~~~~~~#####
 15  #####~~~~~~~~~~####~~~~~~~~#####
```

- Combina todas las mecánicas de Zona B en un sprint fluido hacia la izquierda.
- Gema #4: desde la isla central, salta + dash vertical (↑) hacia el balcón `=` (fila 6) para recoger la gema.

### 13 · Compuerta del Torreón

**Mixta (R→T) + C** · 26 × 18 tiles · origen 2D `(14, 45)` · entrada: derecha, piso en fila 15 · salida: arriba (col 10) · ~22 s *(TAS 7.96 s, portales: 0)*

**Exige:** Cierre de Zona B: cruzar el foso custodiado por un orbe y escalar el pórtico hacia el Torreón Interior

```text
     0         1         2     
     01234567890123456789012345
  0  #########....#############
  1  #########....#############
  2  ##....W......W............
  3  ##....W......W............
  4  ##....W......W............
  5  ##....W......W............
  6  ##....W======W............
  7  ##....W.EEE..W............
  8  ##....W......W............
  9  ##....W......W............
 10  ##....W......W............
 11  ##....W======W............
 12  ##........................
 13  ##...............O........
 14  ##..C...................C.
 15  #############........#####
 16  #############~~~~~~~~#####
 17  #############~~~~~~~~#####
```

- Marca la entrada a Zona C con un segundo checkpoint al pie del tiro vertical `T:10`.

## Zona C · Torreón Interior

Ascenso vertical técnico de 144 tiles por el Torreón Interior encadenando muros escalables `W`, cráneos aéreos `K`, portales de largo alcance (`Tab`) y un anexo lateral anti-fatiga (`17–18`). **Gemas #5 (15) y #6 (18).**

Hoja visual con tileset real y ruta TAS verificada: `Nivel3_Zona_C.png`.

### 14 · Base del Torreón

**Wall-Jump + Wall-Bounce** · 24 × 24 tiles · origen 2D `(12, 69)` · entrada: abajo (col 12, sello `=` anti-bucle) · salida: arriba (col 12) · ~22 s *(TAS 3.38 s, portales: 0)*

**Exige:** Ascenso vertical técnico: combinar wall-jumps entre muros W y dashes a través de cráneos flotantes

```text
     0         1         2   
     012345678901234567890123
  0  ###########....#########
  1  ###########....#########
  2  ##......W.......W.....##
  3  ##......W.......W.....##
  4  ##......W.......W.....##
  5  ##......W.......W.....##
  6  ##......W.======W.....##
  7  ##......W.......W.....##
  8  ##......W...K...W.....##
  9  ##......W.......W.....##
 10  ##......W.......W.....##
 11  ##......W======.W.....##
 12  ##......W.......W.....##
 13  ##......W...K...W.....##
 14  ##......W.......W.....##
 15  ##......W.......W.....##
 16  ##......W.......W.....##
 17  ##......W=======W.....##
 18  ##......W.......W.....##
 19  ##......W.......W.....##
 20  ##....................##
 21  ##............C.......##
 22  ###########....#########
 23  ###########====#########
```

- Abre el Torreón Interior (Zona C): chimenea vertical de 24 tiles con muros escalables `W` y cráneos `K` en eje vertical.

### 15 · Escalera de Cráneos

**Cadena de Cráneos Vertical** · 24 × 24 tiles · origen 2D `(12, 93)` · entrada: abajo (col 12, sello `=` anti-bucle) · salida: arriba (col 12) · ~25 s *(TAS 4.20 s, portales: 0)*

**Exige:** Zig-zag vertical encadenando saltos y dashes diagonales a través de cráneos flotantes

```text
     0         1         2   
     012345678901234567890123
  0  ###########....#########
  1  ###########....#########
  2  ##....W...........W...##
  3  ##....W...........W...##
  4  ##....W...........W...##
  5  ##....W.........G.W...##
  6  ##....W...........W...##
  7  ##....W=======.===W...##
  8  ##....W...........W...##
  9  ##....W....K......W...##
 10  ##....W...........W...##
 11  ##....W...........W...##
 12  ##....W.......====W...##
 13  ##....W...........W...##
 14  ##....W.....K.....W...##
 15  ##....W...........W...##
 16  ##....W...........W...##
 17  ##....W====.......W...##
 18  ##....W...........W...##
 19  ##....W...........W...##
 20  ##....W...........W...##
 21  ##............C.......##
 22  ###########....#########
 23  ###########====#########
```

- Los cráneos flotantes actúan como escalones aéreos diagonales entre repisas alternadas.
- Gema #5: desde la repisa media derecha (fila 12), sube por el muro derecho `W` al balcón superior `=` (col 16, fila 5) y salta a la izquierda.

### 16 · Bóveda de Portales

**Portales Verticales (Tab)** · 26 × 26 tiles · origen 2D `(12, 119)` · entrada: abajo (col 12, sello `=` anti-bucle) · salida: arriba (col 14) · ~28 s *(TAS 3.38 s, portales: 1)*

**Exige:** Sala alta de 26 tiles (Vista Táctica Tab): usar la caída en el foso de portales para salir catapultado a la bóveda superior

```text
     0         1         2     
     01234567890123456789012345
  0  #############....#########
  1  #############....#########
  2  ##......................##
  3  ##......................##
  4  ##......................##
  5  ##......................##
  6  ##.....................P##
  7  ##.....................P##
  8  ##.........=======.....P##
  9  ##.....................P##
 10  ##......................##
 11  ##P.....................##
 12  ##P.....................##
 13  ##P..........O..........##
 14  ##P.....................##
 15  ##......................##
 16  ##.........======.......##
 17  ##......................##
 18  ##......................##
 19  ##......................##
 20  ##......................##
 21  ##......................##
 22  ##......................##
 23  ##............C.........##
 24  ####PPP####....####PPP####
 25  ###########====###########
```

- Usa Vista Táctica (`Tab`) para visualizar los dos muros `P` superiores desde la base.
- Abre azul en el suelo izquierdo (`x=5`) y naranja en el muro superior derecho (`x=23, y=18`); salta al portal azul para catapultarte arriba.

### 17 · Mirador del Torreón

**Mixta (B→R) + E + W** · 26 × 22 tiles · origen 2D `(14, 141)` · entrada: abajo (col 12, sello `=` anti-bucle) · salida: derecha, piso en fila 12 · ~22 s *(TAS 6.54 s, portales: 0)*

**Exige:** Ascenso entre conductos pulsantes + giro hacia el anexo este del torreón

```text
     0         1         2     
     01234567890123456789012345
  0  ##########################
  1  ##########################
  2  ##.....W........W.......##
  3  ##.....W........W.......##
  4  ##.....W........W.......##
  5  ##.....W........W.......##
  6  ##.....W........W.......##
  7  ##.....W........W.......##
  8  ##.....W..................
  9  ##.....W..................
 10  ##.....W========..........
 11  ##.....W.........EEE......
 12  ##.....W........W...######
 13  ##.....W........W...######
 14  ##.....W........W...######
 15  ##.....W========W...######
 16  ##.....W........W...######
 17  ##.....W..EEE...W...######
 18  ##..................######
 19  ##............C.....######
 20  ###########....###########
 21  ###########====###########
```

- Rompe la fatiga vertical abriendo un mirador hacia la derecha (`B→R`) con dos conductos `E` en contrafase.

### 18 · Anexo de los Orbes

**Mixta (L→T) + O + K** · 28 × 20 tiles · origen 2D `(40, 141)` · entrada: izquierda, piso en fila 12 · salida: arriba (col 18) · ~24 s *(TAS 4.12 s, portales: 0)*

**Exige:** Cruce horizontal sobre lava con cráneo + orbe oscuro, seguido de wall-bounce vertical hacia la aguja

```text
     0         1         2       
     0123456789012345678901234567
  0  #################....#######
  1  #################....#######
  2  ..............W.......W...##
  3  ..............W.......W...##
  4  ..............W.......W...##
  5  ..............W.......W...##
  6  .......G......W.......W...##
  7  ..............W=======W...##
  8  ......====....W.......W...##
  9  .........K............W...##
 10  ......................W...##
 11  .C..........O.........W...##
 12  #####.........##############
 13  #####.........##############
 14  #####.........##############
 15  #####.........##############
 16  #####.........##############
 17  #####.........##############
 18  #####~~~~~~~~~~~~~~~~~~~~~##
 19  #####~~~~~~~~~~~~~~~~~~~~~##
```

- Conecta el mirador con la Aguja de la Inercia (`L→T`).
- Gema #6: desde el cráneo `K` o la plataforma alta `=` (fila 7), dashea a la izquierda hacia el balcón `=` (col 7, fila 5) y regresa.

### 19 · Aguja de la Inercia

**Vertical Avanzado (26t)** · 24 × 26 tiles · origen 2D `(46, 167)` · entrada: abajo (col 12, sello `=` anti-bucle) · salida: arriba (col 12) · ~28 s *(TAS 5.58 s, portales: 0)*

**Exige:** Tiro vertical de 26 tiles: conducto inferior, cadena de cráneos diagonales y lectura del orbe en la salida superior

```text
     0         1         2   
     012345678901234567890123
  0  ###########....#########
  1  ###########....#########
  2  ##.....W.........W....##
  3  ##.....W.........W....##
  4  ##.....W.O.......W....##
  5  ##.....W.........W....##
  6  ##.....W.........W....##
  7  ##.....W========.W....##
  8  ##.....W.........W....##
  9  ##.....W..K......W....##
 10  ##.....W.........W....##
 11  ##.....W.........W....##
 12  ##.....W.........W....##
 13  ##.....W...======W....##
 14  ##.....W.........W....##
 15  ##.....W......K..W....##
 16  ##.....W.........W....##
 17  ##.....W.........W....##
 18  ##.....W.........W....##
 19  ##.....W======...W....##
 20  ##.....W.........W....##
 21  ##.....W...EEE...W....##
 22  ##.....W.........W....##
 23  ##............C.......##
 24  ###########....#########
 25  ###########====#########
```

- Sala insignia del Torreón Interior: ascenso fluido combinando `E`, `W`, `K` y un orbe `O` custodiando el vano `T:12`.

### 20 · Corona del Torreón

**Cima + Transición (B→R)** · 26 × 22 tiles · origen 2D `(46, 189)` · entrada: abajo (col 12, sello `=` anti-bucle) · salida: derecha, piso en fila 14 · ~18 s *(TAS 2.90 s, portales: 1)*

**Exige:** Cierre de Zona C: portal rápido hacia la galería aérea y respiro con checkpoint antes de Zona D

```text
     0         1         2     
     01234567890123456789012345
  0  ##########################
  1  ##########################
  2  ##..............###.....##
  3  ##..............###.....##
  4  ##..............PPP.....##
  5  ##......................##
  6  ##......................##
  7  ##......................##
  8  ##......................##
  9  ##......................##
 10  ##........................
 11  ##........................
 12  ##........................
 13  ##....................C...
 14  ##................########
 15  ##......=========.########
 16  ##................########
 17  ##................########
 18  ##................########
 19  ##............C...########
 20  ####PPP####....###########
 21  ###########====###########
```

- Corona el Torreón Interior a 189 tiles sobre el puente inicial; lanza al jugador hacia la Galería de la Inercia.

## Zona D · Galería de la Inercia

Velocidad pura por la galería superior de la Fortaleza: wavedashes/hyperdashes sobre lava, cañón gravitatorio de portales (`22`), descenso real `B→T` (`24→25`) y cadenas de 4 cráneos (`26`). **Gemas #7 (22) y #8 (26).**

Hoja visual con tileset real y ruta TAS verificada: `Nivel3_Zona_D.png`.

### 21 · Pista de Obsidiana

**Velocidad · Hyperdash + K** · 34 × 16 tiles · origen 2D `(72, 188)` · entrada: izquierda, piso en fila 13 · salida: derecha, piso en fila 13 · ~18 s *(TAS 2.72 s, portales: 0)*

**Exige:** Velocidad pura: encadenar Hyperdash/Wavedash y dashes por cráneos flotantes sobre dos grandes fosos de lava

```text
     0         1         2         3   
     0123456789012345678901234567890123
  0  ##################################
  1  ##################################
  2  ..................................
  3  ..................................
  4  ..................................
  5  ..................................
  6  ..................................
  7  ..................................
  8  ..................................
  9  ..................................
 10  ..........K.............K.........
 11  ..................................
 12  .C................................
 13  ######........######.........#####
 14  ######~~~~~~~~######~~~~~~~~~#####
 15  ######~~~~~~~~######~~~~~~~~~#####
```

- Inaugura la Galería de la Inercia a 188 tiles de altura: pista abierta pensada para cruzar a 25 u/s sin frenar.

### 22 · Cañón Gravitatorio

**Cañón de Portales** · 32 × 20 tiles · origen 2D `(106, 188)` · entrada: izquierda, piso en fila 13 · salida: derecha, piso en fila 13 · ~24 s *(TAS 3.02 s, portales: 1)*

**Exige:** Caída profunda en portal para convertir gravedad en disparo horizontal de máxima velocidad (>22 u/s)

```text
     0         1         2         3 
     01234567890123456789012345678901
  0  ################################
  1  ################################
  2  ##..............................
  3  ##..............................
  4  ##..............................
  5  #P............G.................
  6  #P..............................
  7  #P..............................
  8  #P..............................
  9  ................................
 10  ...............K.....K..........
 11  ................................
 12  .C..............................
 13  ######....................######
 14  ######....................######
 15  ######....................######
 16  ######....................######
 17  ######....................######
 18  ######~#PPP~~~~~~~~~~~~~~~######
 19  ######~####~~~~~~~~~~~~~~~######
```

- Abre azul en el pozo profundo (x=9, y=2) y naranja en el muro superior izquierdo (x=1, y=13); salta al pozo para salir como proyectil.
- Gema #7: tras salir disparado del portal naranja a >20 u/s, haz un dash diagonal ↗ hacia la gema (col 14, fila 5) y cae sobre `K`.

### 23 · Túnel de Rayos

**Velocidad + E + O + C** · 34 × 18 tiles · origen 2D `(138, 188)` · entrada: izquierda, piso en fila 13 · salida: derecha, piso en fila 13 · ~25 s *(TAS 5.14 s, portales: 0)*

**Exige:** Corredor de alta velocidad con conductos pulsantes, orbes verticales y checkpoint central

```text
     0         1         2         3   
     0123456789012345678901234567890123
  0  ##################################
  1  ##################################
  2  ..................................
  3  ..................................
  4  ..................................
  5  ..................................
  6  ..................................
  7  ..................................
  8  ..................................
  9  ..................................
 10  ..................................
 11  ........EEE..........EEE..........
 12  .C........K..O...C.....K..O.......
 13  ######.........#####........######
 14  ######.........#####........######
 15  ######.........#####........######
 16  ######~~~~~~~~~#####~~~~~~~~######
 17  ######~~~~~~~~~#####~~~~~~~~######
```

- Sala larga de 34 tiles dividida por un checkpoint intermedio `C` en la isla central.
- Coordina las ventanas OFF de los conductos con la subida de los orbes para cruzar en dos ráfagas limpias.

### 24 · Pozo Acelerador

**Descenso Rápido (L→B)** · 26 × 22 tiles · origen 2D `(172, 181)` · entrada: izquierda, piso en fila 6 · salida: abajo (col 14, sello `=` anti-bucle) · ~18 s *(TAS 2.36 s, portales: 0)*

**Exige:** Transición real B→T: lanzarse en picada por un pozo vertical esquivando orbe y conducto hacia la cámara inferior

```text
     0         1         2     
     01234567890123456789012345
  0  ##########################
  1  ##########################
  2  ........................##
  3  ........................##
  4  ........................##
  5  .C......................##
  6  #######...........########
  7  #######...........########
  8  #######...........########
  9  #######...........########
 10  ############......########
 11  ############......########
 12  ############......########
 13  ############......########
 14  ############.O....########
 15  ############......########
 16  ############......########
 17  ############......########
 18  ############.EEE..########
 19  ############......########
 20  #############....#########
 21  #############....#########
```

- Introduce el descenso vertical `L→B` enlazado directamente a la entrada superior `T` de la Sala 25.
- Observa el conducto inferior antes de dejarte caer para atravesar el pozo en caída libre hacia la Cámara de Rebote.

### 25 · Cámara de Rebote

**Entrada T→R + Portal Fling** · 28 × 20 tiles · origen 2D `(172, 159)` · entrada: arriba (col 14) · salida: derecha, piso en fila 16 · ~20 s *(TAS 3.40 s, portales: 1)*

**Exige:** Recibir la caída desde Sala 24 en un portal del suelo para salir catapultado hacia la derecha sobre la lava

```text
     0         1         2       
     0123456789012345678901234567
  0  #############....###########
  1  #############....###########
  2  ##........................##
  3  ##........................##
  4  ##........................##
  5  ##........................##
  6  ##........................##
  7  ##........................##
  8  ##........................##
  9  ##........................##
 10  ##P.......................##
 11  ##P.......................##
 12  ##P.........................
 13  ##P.........................
 14  ##........C.................
 15  ##....=====........O........
 16  ##....................######
 17  ##....................######
 18  #############PPP#~~~~~######
 19  #################~~~~~######
```

- Continúa la caída desde `B:14` de la Sala 24; la losa portal `P` bajo el vano `T:14` convierte la caída en impulso horizontal.
- También puedes aterrizar en la losa, abrir ambos portales con calma y saltar al azul para dispararte hacia `R:16`.

### 26 · Galería del Relámpago

**Wavedash + 3 Cráneos + C** · 34 × 18 tiles · origen 2D `(200, 158)` · entrada: izquierda, piso en fila 15 · salida: derecha, piso en fila 15 · ~25 s *(TAS 5.06 s, portales: 0)*

**Exige:** Cuatro cráneos flotantes encadenados a toda velocidad sobre un abismo de 24 tiles de lava

```text
     0         1         2         3   
     0123456789012345678901234567890123
  0  ##################################
  1  ##################################
  2  ..................................
  3  ..................................
  4  ..................................
  5  ..................................
  6  ..................................
  7  ........................G.........
  8  ..................................
  9  .......................===........
 10  ..................................
 11  ..................................
 12  ........K...K.........K...K.......
 13  ...................O..............
 14  .C..............C.................
 15  #####..........####..........#####
 16  #####~~~~~~~~~~####~~~~~~~~~~#####
 17  #####~~~~~~~~~~####~~~~~~~~~~#####
```

- Checkpoint intermedio en la isla central divide dos cadenas de cráneos `K` de alta adrenalina.
- Gema #8: tras destruir Cráneo 3, usa la recarga para dashear `↗` al balcón superior `=` (col 24, fila 7) y cae a Cráneo 4.

### 27 · Estación de Impulso

**Catapulta Vertical (L→T)** · 30 × 20 tiles · origen 2D `(234, 158)` · entrada: izquierda, piso en fila 15 · salida: arriba (col 20) · ~22 s *(TAS 8.46 s, portales: 0)*

**Exige:** Cierre de Zona D: salto por cráneo y ascenso vertical hacia El Crisol Arcano

```text
     0         1         2         
     012345678901234567890123456789
  0  ###################....#######
  1  ###################....#######
  2  ................W.......W...##
  3  ................W.......W...##
  4  ................W.......W...##
  5  ................W.......W...##
  6  ................W=======W...##
  7  ................W.......W...##
  8  ................W..EEE..W...##
  9  ................W.......W...##
 10  ................W.......W...##
 11  .................=======W...##
 12  ..........K.............W...##
 13  ........................W...##
 14  .C................C.....W...##
 15  #######........###############
 16  #######........###############
 17  #######........###############
 18  #######~~~~~~~~###############
 19  #######~~~~~~~~###############
```

- Sirve como estación de transición entre la Galería de la Inercia y El Crisol Arcano (Zona E).

## Zona E · El Crisol Arcano

Maestría total en 9 salas combinando todas las mecánicas (portales aéreos, `~`, `K`, `O`, `E`, `W`) con checkpoints intermedios en las salas largas (`30`, `33`, `34`). **Gemas #9 (30) y #10 (34).**

Hoja visual con tileset real y ruta TAS verificada: `Nivel3_Zona_E.png`.

### 28 · Antesala del Crisol

**Vertical Mixto (W+E+K+O)** · 26 × 22 tiles · origen 2D `(242, 180)` · entrada: abajo (col 12, sello `=` anti-bucle) · salida: arriba (col 14) · ~24 s *(TAS 6.46 s, portales: 0)*

**Exige:** Apertura del Crisol Arcano: conducto inferior, dash diagonal por cráneo y salto esquivando orbe hacia T:14

```text
     0         1         2     
     01234567890123456789012345
  0  #############....#########
  1  #############....#########
  2  ##.....W..........W.....##
  3  ##.....W..........W.....##
  4  ##.....W..........W.....##
  5  ##.....W...=======W.....##
  6  ##.....W..........W.....##
  7  ##.....W..O.......W.....##
  8  ##.....W..........W.....##
  9  ##.....W....======W.....##
 10  ##.....W..........W.....##
 11  ##.....W..........W.....##
 12  ##.....W.......K..W.....##
 13  ##.....W..........W.....##
 14  ##.....W..........W.....##
 15  ##.....W======....W.....##
 16  ##.....W..........W.....##
 17  ##.....W...EEE....W.....##
 18  ##.....W..........W.....##
 19  ##............C.........##
 20  ###########....###########
 21  ###########====###########
```

- Inaugura Zona E elevando la exigencia vertical sobre el muro este de la Fortaleza.

### 29 · Forja de Portales

**Portal Aéreo + E + K** · 28 × 22 tiles · origen 2D `(244, 202)` · entrada: abajo (col 12, sello `=` anti-bucle) · salida: derecha, piso en fila 16 · ~24 s *(TAS 3.86 s, portales: 1)*

**Exige:** Lanzamiento horizontal por portales sincronizado con conducto de energía y doble cráneo en el aire

```text
     0         1         2       
     0123456789012345678901234567
  0  ############################
  1  ############################
  2  ##........................##
  3  ##........................##
  4  ##........................##
  5  ##........................##
  6  ##........................##
  7  ##........................##
  8  ##P.......................##
  9  ##P.......................##
 10  ##P.......................##
 11  ##P.......................##
 12  ##.........K.....K..........
 13  ##..........................
 14  ##.........EEE..............
 15  ##..........................
 16  ##....................######
 17  ##....................######
 18  ##....................######
 19  ##............C.......######
 20  #####PPP###....#~~~~~~######
 21  ###########====#~~~~~~######
```

- Abre azul en el suelo izquierdo (`x=6`) y naranja en la pared izquierda (`x=2, y=12`); dispara hacia la derecha atravesando los dos cráneos.

### 30 · Crisol de Fuego

**Maestría H + Checkpoint** · 34 × 18 tiles · origen 2D `(272, 201)` · entrada: izquierda, piso en fila 15 · salida: derecha, piso en fila 15 · ~28 s *(TAS 6.14 s, portales: 0)*

**Exige:** Carrera completa del Crisol: 4 cráneos, 2 conductos pulsantes y orbe vertical con checkpoint intermedio

```text
     0         1         2         3   
     0123456789012345678901234567890123
  0  ##################################
  1  ##################################
  2  ..................................
  3  ..................................
  4  ..................................
  5  ..................................
  6  ..................................
  7  ........................G.........
  8  ..................................
  9  .......................===........
 10  .........EEE...........EEE........
 11  ..................................
 12  ........K...K.........K...K.......
 13  ...................O..............
 14  .C..............C.................
 15  #####..........####..........#####
 16  #####~~~~~~~~~~####~~~~~~~~~~#####
 17  #####~~~~~~~~~~####~~~~~~~~~~#####
```

- Combina velocidad pura sobre lava con lecturas precisas de `E` y `O`; el checkpoint central evita fatiga.
- Gema #9: tras destruir Cráneo 3 esperando el conducto 2 OFF, dashea `↗` hacia el balcón `=` (col 24, fila 6) y baja a Cráneo 4.

### 31 · Chimenea del Caos

**Mixta en L (L→T) + P + O** · 28 × 24 tiles · origen 2D `(306, 204)` · entrada: izquierda, piso en fila 18 · salida: arriba (col 18) · ~26 s *(TAS 9.34 s, portales: 0)*

**Exige:** Sala en L de 24 tiles: cruzar lava y orbe con cráneo, escalar entre conducto y orbe superior hacia T:18

```text
     0         1         2       
     0123456789012345678901234567
  0  #################....#######
  1  #################....#######
  2  ..............W.......W...##
  3  ..............W.O.....W...##
  4  ..............W.......W...##
  5  ..............W.......W...##
  6  ..............W.......W...##
  7  ..............W=======W...##
  8  ..............W.......W...##
  9  ..............W.......W...##
 10  ..............W..EEE..W...##
 11  ..............W.......W...##
 12  ..............W.......W...##
 13  ..............W=======W...##
 14  ......................W...##
 15  .........K............W...##
 16  ............O.........W...##
 17  .C....................W...##
 18  #####.........##############
 19  #####.........##############
 20  #####.........##############
 21  #####.........##############
 22  #####~~~~~~~~~##############
 23  #####~~~~~~~~~##############
```

- Giro de alta intensidad hacia el ala alta del Crisol Arcano.

### 32 · Bóveda de Reacción

**Portal de Reacción (B→L)** · 26 × 24 tiles · origen 2D `(312, 228)` · entrada: abajo (col 12, sello `=` anti-bucle) · salida: izquierda, piso en fila 14 · ~26 s *(TAS 3.48 s, portales: 1)*

**Exige:** Lanzamiento por portal desde el flanco derecho hacia la izquierda encadenando dos cráneos aéreos

```text
     0         1         2     
     01234567890123456789012345
  0  ##########################
  1  ##########################
  2  ##......................##
  3  ##......................##
  4  ##......................##
  5  ##......................##
  6  ##......................##
  7  ##.....................P##
  8  ##.....................P##
  9  ##.....................P##
 10  ...............K.......P##
 11  .........K..............##
 12  ........................##
 13  ........................##
 14  ######..................##
 15  ######........EEE.......##
 16  ######..................##
 17  ######..................##
 18  ######..................##
 19  ######..................##
 20  ######..................##
 21  ######........C.........##
 22  ###########....###PPP#####
 23  ###########====###########
```

- Abre azul en el suelo derecho (`x=19`) y naranja en el muro superior derecho (`x=23, y=15`); sal disparado hacia la izquierda encadenando ambos cráneos.

### 33 · Puente del Crisol

**Portal + E + O + K + C** · 34 × 18 tiles · origen 2D `(278, 229)` · entrada: derecha, piso en fila 15 · salida: izquierda, piso en fila 15 · ~28 s *(TAS 3.20 s, portales: 1)*

**Exige:** Carrera hacia la izquierda: conducto + cráneo + orbe hasta el checkpoint, luego portal sobre la barrera y remate con cráneo

```text
     0         1         2         3   
     0123456789012345678901234567890123
  0  ##################################
  1  ##################################
  2  ........PPP.......................
  3  ..................................
  4  ..................................
  5  ..................................
  6  ..................................
  7  ..................................
  8  ..................................
  9  ..................................
 10  .............^^..........EEE......
 11  .......K.....##...................
 12  .............##.........K.........
 13  .............##....C.O............
 14  .............##.PPP#............C.
 15  #####........##.####.........#####
 16  #####~~~~~~~~##~####~~~~~~~~~#####
 17  #####~~~~~~~~##~####~~~~~~~~~#####
```

- Sala larga de 34 tiles con checkpoint intermedio en la isla central.
- Desde la isla central, apunta sobre el dintel con pinchos hacia la bóveda izquierda `P` para teletransportarte sobre el segundo foso.

### 34 · Pasillo de la Maestría

**Todas las Mecánicas · Gema 10** · 32 × 20 tiles · origen 2D `(246, 229)` · entrada: derecha, piso en fila 15 · salida: izquierda, piso en fila 15 · ~30 s *(TAS 5.58 s, portales: 0)*

**Exige:** Prueba de maestría total en horizontal: todas las mecánicas de la Fortaleza y la décima gema coleccionable

```text
     0         1         2         3 
     01234567890123456789012345678901
  0  ################################
  1  ################################
  2  ................................
  3  ................................
  4  ................................
  5  ...................W............
  6  ...................W............
  7  ................G..W............
  8  ...................W............
  9  ..............=====W............
 10  ...................WEEE.........
 11  ................................
 12  .......K...K...........K........
 13  .............O..................
 14  ................C.............C.
 15  #####..........####........#####
 16  #####..........####........#####
 17  #####..........####........#####
 18  #####~~~~~~~~~~####~~~~~~~~#####
 19  #####~~~~~~~~~~####~~~~~~~~#####
```

- Alberga la **Gema #10** (última coleccionable del juego) en la bóveda superior sobre el checkpoint central.
- Gema #10: desde la isla central, usa el muro escalable `W` (col 19) con wall-bounce/wall-jump para subir al balcón `=` (col 16, fila 6).

### 35 · Torre del Juicio

**Mixta (R→T) + W + E + K** · 28 × 24 tiles · origen 2D `(218, 232)` · entrada: derecha, piso en fila 18 · salida: arriba (col 12) · ~26 s *(TAS 8.88 s, portales: 0)*

**Exige:** Giro vertical R→T: cruce sobre lava con cráneo y ascenso final entre conducto y orbe superior

```text
     0         1         2       
     0123456789012345678901234567
  0  ###########....#############
  1  ###########....#############
  2  ##......W.......W...........
  3  ##......W.O.....W...........
  4  ##......W.......W...........
  5  ##......W.......W...........
  6  ##......W.......W...........
  7  ##......W=======W...........
  8  ##......W.......W...........
  9  ##......W.......W...........
 10  ##......W..EEE..W...........
 11  ##......W.......W...........
 12  ##......W.......W...........
 13  ##......W=======W...........
 14  ##......W...................
 15  ##......W..........K........
 16  ##......W...................
 17  ##......W.................C.
 18  ################.......#####
 19  ################.......#####
 20  ################.......#####
 21  ################.......#####
 22  ################~~~~~~~#####
 23  ################~~~~~~~#####
```

- Penúltima prueba del Crisol Arcano antes de la cúspide de la Fortaleza.

### 36 · Prueba Final del Crisol

**Ascenso Portal + K (B→R)** · 26 × 24 tiles · origen 2D `(218, 256)` · entrada: abajo (col 12, sello `=` anti-bucle) · salida: derecha, piso en fila 15 · ~28 s *(TAS 4.18 s, portales: 1)*

**Exige:** Gran cierre del Crisol Arcano: portal lanzador + doble cráneo sorteando un orbe hacia el Salón del Trono

```text
     0         1         2     
     01234567890123456789012345
  0  ##########################
  1  ##########################
  2  ##......................##
  3  ##......................##
  4  ##......................##
  5  ##......................##
  6  ##......................##
  7  ##P.....................##
  8  ##P.....................##
  9  ##P.....................##
 10  ##P.......K.............##
 11  ##..............K.........
 12  ##........................
 13  ##........................
 14  ##........................
 15  ##............O.....######
 16  ##..................######
 17  ##..................######
 18  ##..................######
 19  ##..................######
 20  ##..................######
 21  ##............C.....######
 22  #####PPP###....~~~~~######
 23  ###########====~~~~~######
```

- Última sala de plataformas intensas antes de la Zona F (Salón del Trono y Duelo contra el Villano).

## Zona F · Salón del Trono y Rescate

Clímax final en la cúspide de la Fortaleza: Calzada del Trono (`37`), Antesala con último checkpoint (`38`), Duelo de 3 fases contra el Villano (`39`) y Cámara del Rescate de la Hechicera (`40`).

Hoja visual con tileset real y ruta TAS verificada: `Nivel3_Zona_F.png`.

### 37 · Calzada del Trono

**Aproximación Dramática** · 26 × 16 tiles · origen 2D `(244, 254)` · entrada: izquierda, piso en fila 13 · salida: derecha, piso en fila 13 · ~18 s *(TAS 2.50 s, portales: 0)*

**Exige:** Último puente de tensión antes del trono: cráneo guardián, conducto pulsante y orbe oscuro

```text
     0         1         2     
     01234567890123456789012345
  0  ##########################
  1  ##########################
  2  ..........................
  3  ..........................
  4  ..........................
  5  ..........................
  6  ..........................
  7  ..........................
  8  ..........................
  9  ..........................
 10  ........K.......EEE.......
 11  ..........................
 12  .C...............O........
 13  ######.....####.....######
 14  ######~~~~~####~~~~~######
 15  ######~~~~~####~~~~~######
```

- Inicia Zona F a la cúspide de la Fortaleza: la música y el fondo parallax anuncian el Salón del Trono.

### 38 · Antesala del Villano

**Último Checkpoint** · 22 × 16 tiles · origen 2D `(270, 254)` · entrada: izquierda, piso en fila 13 · salida: derecha, piso en fila 13 · ~8 s *(TAS 2.44 s, portales: 0)*

**Exige:** Pausa dramática y último punto de guardado antes de cruzar el umbral del Jefe Final

```text
     0         1         2 
     0123456789012345678901
  0  ######################
  1  ######################
  2  ......................
  3  ......................
  4  ......................
  5  ......................
  6  ......................
  7  ......................
  8  ......................
  9  .......===..===.......
 10  ......................
 11  ......................
 12  ................C.....
 13  ######################
 14  ######################
 15  ######################
```

- Sala sin peligros letales diseñada para dar respiro emocional y asegurar respawn inmediato ante la Boss Fight (Sala 39).

### 39 · Salón del Trono (Jefe)

**Boss Fight · 3 Fases** · 36 × 20 tiles · origen 2D `(292, 258)` · entrada: izquierda, piso en fila 17 · salida: derecha, piso en fila 17 · ~90 s *(TAS 13.96 s, portales: 3, boss: 3/3 golpes)*

**Exige:** Jefe Final (3 fases): usar las 5 superficies PortalSurface + dash aéreo para golpear al Villano 3 veces esquivando O y E

```text
     0         1         2         3     
     012345678901234567890123456789012345
  0  ####################################
  1  ####################################
  2  ##..............PPPP..............##
  3  ##................................##
  4  ##....................H...........##
  5  ##................................##
  6  #P................................P#
  7  #P.......====..........====.......P#
  8  #P................................P#
  9  #P.........................V......P#
 10  ##...........O....................##
 11  ##................................##
 12  ##......======........======......##
 13  ...............======...............
 14  ....................................
 15  ...........O....EEE...EEE...........
 16  ......C.............................
 17  ###...###PPP############PPP###...###
 18  ###~~~########################~~~###
 19  ###~~~########################~~~###
```

- Arena de 36×20 tiles con la Hechicera cautiva (`H`) suspendida en la bóveda central, fosos de lava en los bordes y 5 superficies `P`.
- **Fase 1 (HP 3→2):** Villano en `(27, 9)` (flanco este). Abre portal azul en piso oeste (`x=10.5`) y naranja en muro este (`x=34`), sal disparado a la izquierda y golpea con dash `←`.
- **Fase 2 (HP 2→1):** Villano se teletransporta (`Casteo_Portal`) a `(17, 6)` (bóveda central). Abre naranja en techo central (`x=18, y=17`) y azul en piso este (`x=25.5`), cae desde el techo y golpea con dash `↓`.
- **Fase 3 (HP 1→0):** Villano huye a `(8, 9)` (flanco oeste). Abre naranja en muro oeste (`x=2`) y azul en piso este (`x=25.5`), sal catapultado a la derecha y remata con dash `→` (`Derrota`).
- Al conectar el 3.er golpe, el Villano cae derrotado y se desbloquea el paso hacia la Sala 40 (Rescate de la Hechicera).

### 40 · Cámara del Rescate

**Rescate + Meta Final (M)** · 26 × 16 tiles · origen 2D `(328, 254)` · entrada: izquierda, piso en fila 13 · salida: meta final (`M`) · ~12 s *(TAS 2.42 s, portales: 0)*

**Exige:** Cierre triunfal: liberar a la Hechicera y tocar el Corazón/Altar final (M)

```text
     0         1         2     
     01234567890123456789012345
  0  ##########################
  1  ##########################
  2  ........................##
  3  ........................##
  4  ........................##
  5  ........................##
  6  ........................##
  7  ................=====...##
  8  ........................##
  9  ........................##
 10  ................H...M...##
 11  ..............############
 12  ..........################
 13  ##########################
 14  ##########################
 15  ##########################
```

- Sala de cierre sin enemigos tras derrotar al Villano.
- La Hechicera (`H`) se muestra libre sobre el altar junto a la meta final (`M`), completando Purr-tales.
