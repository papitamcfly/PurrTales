# Nivel 3: La Fortaleza ("v2 · Mixto · Máxima Dificultad + Jefe Final") — Plano Completo (20 salas)

Diseño recalibrado por encima del Nivel 1 (post-Buff) y del Nivel 2 (La Torre), verificado físicamente en `Docs/Nivel3/verificacion/` (réplica exacta de `PlayerMovement.cs`, `PlayerDash.cs` con Wavedash/Hyperdash/Wall-Bounce, `PortalManager.cs`, plataformas quebradizas `D`, Lava Arcana `~`, Cráneo Flotante `K`, Orbe Oscuro `O`, Conducto de Energía `E` y Duelo contra el Villano `V` de 3 fases).

- **Dimensiones totales de la fortaleza encadenada:** `291 × 230` tiles (`X: [-13, 278]`, `Y: [-20, 210]`), **20 salas**, **4 zonas**, **0 traslapes** de `RoomZone`.
- **Densidad y exigencia máxima (Salas 01–18):** TAS promedio **`11.01 s`** (`5.92 s – 16.10 s`), **18/18 salas de plataformeo** con cadenas aéreas obligatorias de **4 a 7 Cráneos Flotantes (`K`)** y portales encadenados (incluyendo Caída Infinita en `12` y `18`).
- **Encadenamiento real en 4 direcciones:** combina corredores horizontales largos (`L→R` / `R→L`), ascensos técnicos (`T→B` con sello `=` anti-bucle en toda entrada `B`), salas mixtas en L (`L→T`, `B→L`, `R→T`, `B→R`) y descenso acelerador (`R→B→T→L` en Salas `12 → 13`).
- **Portales activos desde la Sala 01** (`portalGunUnlockedAtStart = true`). Las salas altas (`28–38` tiles) aprovechan la **Vista Táctica (`Tab`)**.
- **10 Gemas coleccionables (`G`):** repartidas en desvíos expertos en Salas `01, 03, 05, 07, 09, 10, 11, 13, 15, 17`, todas verificadas `10/10` (recogida + salida viva) en `verificacion/gemas.py`.
- **Tiempo estimado 1.ª partida:** ~22 min 27 s (1347 s en 20 salas, incluyendo la Boss Fight).

## Leyenda y Sprites Reales del Proyecto (PPU = 16)

| Símbolo | Elemento | Sprite real | Comportamiento físico |
| --- | --- | --- | --- |
| `#` | Obsidiana / Fortaleza (`Ground`) | `N3_Tileset_Fortaleza.png` | Sólida; NO se escala (variante interior con runa brillante) |
| `W` | Muro escalable (`Wall`) | `N3_Tileset_Fortaleza.png` (tinte cian) | Permite Wall-Slide, Wall-Jump y Wall-Bounce |
| `P` | Superficie arcana (`PortalSurface`) | `Superficie_Portal_Universal.png` | Única superficie válida para abrir portales azul/naranja |
| `=` | Plataforma One-Way | `N3_Plataformas_Decoracion.png` | Se atraviesa desde abajo; sella las entradas `B` contra bucles |
| `D` | Plataforma que se desmorona | `N2_Plataforma_Desmorona.png` | Sólida al pisarla; tiembla `0.50 s`, colapsa y reaparece en `2.50 s` |
| `~` | Lava arcana (`Hazard`) | `N3_Lava_Arcana.png` (16×32, 8 fr.) | Letal al contacto; cubre fosos y bordes de la arena |
| `^ v < >` | Pinchos de hierro (`Hazard`) | `N2_Pinchos_Hierro.png` (64×16) | Hitbox letal de medio tile en muros/techos/dinteles |
| `K` | Cráneo flotante | `N3_Craneo_Flotante.png` (11 fr.) | Tocarlo sin dash mata; atravesarlo con dash lo destruye y recarga dash |
| `O` | Orbe oscuro | `N3_Orbe_Oscuro.png` (8 fr.) | Proyectil móvil en patrulla lineal; siempre letal (incluso con dash) |
| `E` | Conducto de energía | `N3_Conducto_Energia.png` (48×16, 8 fr.) | Haz de energía de 3 tiles; letal en fase ON, seguro en fase OFF |
| `V` | Villano (Jefe Final) | `Villano.png` (32×32, 21 fr.) | Jefe de 3 fases en Sala 19; 3 golpes con portal + dash + combo `K` |
| `H` | Hechicera | `Hechicera.png` (32×32, 10 fr.) | Cautiva al fondo/arriba en Sala 19; liberada en Sala 20 |
| `G` | Gema coleccionable | `N1_Gema.png` | 10 coleccionables opcionales expertos (`10/10` verificadas) |
| `C` | Checkpoint / Farol | `N1_Farol_Checkpoint.png` | Punto de respawn (checkpoint intermedio solo en salas >10 s TAS) |
| `@` / `M` | Inicio / Meta Final | `UI_Mapa_Gato.png` / `N1_Corazon_Meta.png` | Inicio del nivel (Sala 01) y cierre final (Sala 20) |

## Tabla Resumen de las 20 Salas

| Sala | Nombre | Zona | Dim. | Dir. | TAS | Portales | Cráneos (`K`) | `O` / `E` | Gema | `C` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `01` | Calzada de Obsidiana | A · Puente de Obsidiana | `48×20` | `L→R` | `8.72 s` | `1` | `5/5` | `1 / 0` | Sí (#1) | — |
| `02` | Viaducto de los Cráneos | A · Puente de Obsidiana | `54×20` | `L→R` | `9.26 s` | `1` | `6/6` | `1 / 2` | — | 1 |
| `03` | Foso del Impulso | A · Puente de Obsidiana | `48×22` | `L→R` | `7.50 s` | `2` | `4/4` | `0 / 1` | Sí (#2) | 1 |
| `04` | Galería de Magma | A · Puente de Obsidiana | `56×20` | `L→R` | `5.92 s` | `1` | `6/6` | `2 / 2` | — | 1 |
| `05` | Bastión de Acceso | A · Puente de Obsidiana | `42×28` | `L→T` | `10.30 s` | `1` | `5/5` | `1 / 1` | Sí (#3) | 1 |
| `06` | Chimenea de Energía | B · Torreón de Conductos | `30×34` | `B→T` | `13.86 s` | `0` | `4/4` | `2 / 3` | — | 1 |
| `07` | Espiral de los Cráneos | B · Torreón de Conductos | `34×36` | `B→T` | `11.32 s` | `1` | `6/6` | `1 / 2` | Sí (#4) | 1 |
| `08` | Balcón de los Conductos | B · Torreón de Conductos | `44×28` | `B→L` | `15.04 s` | `1` | `4/4` | `2 / 2` | — | 1 |
| `09` | Torreón de la Vista Táctica | B · Torreón de Conductos | `34×36` | `R→T` | `11.08 s` | `2` | `4/4` | `2 / 2` | Sí (#5) | 2 |
| `10` | Aguja de la Bóveda | B · Torreón de Conductos | `38×32` | `B→L` | `8.22 s` | `1` | `6/6` | `2 / 3` | Sí (#6) | 1 |
| `11` | Puente del Acelerador | C · Crisol de la Inercia | `60×24` | `R→L` | `13.20 s` | `2` | `6/6` | `2 / 2` | Sí (#7) | 2 |
| `12` | Pozo de la Caída Infinita | C · Crisol de la Inercia | `40×36` | `R→B` | `9.50 s` | `2` | `6/6` | `1 / 2` | — | 1 |
| `13` | Crisol de los Portales | C · Crisol de la Inercia | `56×30` | `T→L` | `11.90 s` | `2` | `6/6` | `2 / 2` | Sí (#8) | 2 |
| `14` | Corredor de la Inercia | C · Crisol de la Inercia | `58×26` | `R→T` | `8.76 s` | `1` | `6/6` | `2 / 2` | — | 1 |
| `15` | Bastión de la Sombra | D · Bastión del Villano y Rescate | `36×38` | `B→T` | `10.46 s` | `2` | `7/7` | `2 / 2` | Sí (#9) | 2 |
| `16` | Cámara de los Ejes | D · Bastión del Villano y Rescate | `44×36` | `B→R` | `15.28 s` | `2` | `6/6` | `2 / 2` | — | 2 |
| `17` | Santuario de la Precisión | D · Bastión del Villano y Rescate | `56×26` | `L→R` | `16.10 s` | `2` | `6/6` | `2 / 2` | Sí (#10) | 2 |
| `18` | Antesala del Juicio | D · Bastión del Villano y Rescate | `54×28` | `L→R` | `11.76 s` | `3` | `6/6` | `2 / 2` | — | 3 |
| `19` | Salón del Trono (Jefe) | D · Bastión del Villano y Rescate | `40×22` | `L→R` | `4.72 s` | `0` | `0/2` | `1 / 0` | — | 1 |
| `20` | Cámara del Rescate | D · Bastión del Villano y Rescate | `26×18` | `L→M` | `2.42 s` | `0` | `—` | `0 / 0` | — | — |

## Diseño de la Boss Fight — Sala 19: Salón del Trono (`40 × 22` tiles)

La **Sala 19** es el clímax definitivo de *Purr-tales*. Combina portales, dash aéreo, combos de recarga con **Cráneos Flotantes (`K1`, `K2`)**, plataformas quebradizas (`D`), **2 Orbes Oscuros (`O1`, `O2`)** y **2 Conductos de Energía (`E1`, `E2`)** en una arena monumental con **5 superficies `PortalSurface` (`P`)** y la **Hechicera cautiva (`H`)** suspendida en la bóveda (`col 25, fila 4`).

### Anatomía de la Arena (`40 × 22`)
- **Piso principal de obsidiana:** columnas `6..33` (fila `19`, `y = 3`).
- **Fosos de lava laterales:** columnas `3..5` y `34..36` (castigan el mal posicionamiento en los bordes).
- **5 Superficies de Portales (`P`):**
  1. `P1` Piso Oeste (`cols 9..12`, fila `19`) — lanzadera hacia muro este o techo.
  2. `P2` Piso Este (`cols 27..30`, fila `19`) — lanzadera hacia bóveda techo o muro oeste.
  3. `P3` Muro Oeste (`col 1`, filas `7..10`, normal `+X`) — cañón horizontal hacia `K2` y Fase 3.
  4. `P4` Muro Este (`col 38`, filas `7..10`, normal `-X`) — cañón horizontal hacia Fase 1.
  5. `P5` Bóveda Techo (`cols 18..21`, fila `2`, normal `-Y`) — picada directa sobre Fase 2 y `K1`.
- **Plataformas tácticas:** nivel medio `=` (`9..14` y `25..30`, fila `14`), estrado central `=` (`17..22`, fila `15`, no bloquea líneas de tiro) y galerías altas quebradizas `D` (`10..13` y `26..29`, fila `7`).

### Las 3 Fases del Villano (`Villano.png` — 21 frames de 32×32)

| Fase | HP | Posición del Villano | Peligros y Cráneos (`K`, `O`, `E`) | Estrategia Portal + Dash + Cráneo (verificada) |
| --- | --- | --- | --- | --- |
| **Fase 1** | `3 → 2` | Flanco aéreo Este `(col 31, fila 10)` · `(31.5, 11.5)` | `O1` barre el centro (`14..24, fila 12`, `v=4.0 u/s`) + `E1` bajo central (`on 1.2s / off 1.6s`). | Abre **Azul** en `P1` Piso Oeste (`x=10.5`) y **Naranja** en `P4` Muro Este (`x=38, y=13`); cae al azul, sal disparado a la izquierda y ejecuta **Dash `←`** (**Golpe 1**). |
| **Fase 2** | `2 → 1` | Bóveda Central Alta `(col 19, fila 6)` · `(19.5, 15.5)` | Se suma **Cráneo `K1`** `(19, 10)` debajo del jefe + `E2` en contrafase (`1.4s`) + `O2` bajo oeste (`12..16, fila 17`). | Espera a que `O1` pase a la izquierda (`x < 16`). Abre **Azul** en `P2` Piso Este (`x=28.5`) y **Naranja** en `P5` Techo (`x=19.5, y=19`); cae con **Dash `↓`** (**Golpe 2**), encadena **Dash `↓` sobre `K1`** (recarga extra) y escapa con **Dash `→`** a `=` este. |
| **Fase 3** | `1 → 0` | Flanco aéreo Oeste `(col 11, fila 9)` · `(11.5, 12.5)` | **Cráneo escudo `K2`** `(7, 9)` bloquea el frente + `O1`/`O2` y `E1`/`E2` activos en simultáneo. | Abre **Azul** en `P2` Piso Este (`x=28.5`) y **Naranja** en `P3` Muro Oeste (`x=2, y=13`); sal catapultado a la derecha, atraviesa **`K2` con Dash `→`** (recarga instantánea) y encadena **Dash `→`** directo al Villano (**Golpe 3 = Derrota**). |

### Derrota y Secuencia de Rescate (Sala 20)
1. **Ventana de vulnerabilidad (`Dano`, fr. 12–15):** Al conectar cada golpe con dash, el Villano otorga `0.50 s` de invulnerabilidad, **recarga instantáneamente el dash del jugador** y se teletransporta (`Casteo_Portal`, fr. 8–11) a la siguiente fase.
2. **Derrota (`Derrota`, fr. 16–20):** Tras el 3.er golpe se desbloquea el portón oriental (`R:19`) cruzando sobre `=` y el foso de lava derecho.
3. **Sala 20 · Cámara del Rescate (`26 × 18`):** Cierre ceremonial sin peligros donde la **Hechicera liberada (`H`, `Hechicera.png` fr. 6–9)** recibe al gato junto al altar final (`M`).

## Zona A · Puente de Obsidiana

Inicio intenso sin tutoriales: corredores largos de `42–56` tiles sobre lava arcana (`~`) exigiendo **Wavedash**, cadenas obligatorias de **4–6 Cráneos Flotantes (`K`)**, plataformas quebradizas (`D`), Wall-Bounce y primeros flings por portales hasta el Bastión de Acceso (`L→T`). **Gemas #1 (01), #2 (03) y #3 (05).**

Hoja visual con tileset real y ruta TAS verificada: `Nivel3_Zona_A.png`.

### 01 · Calzada de Obsidiana

**Wavedash + Cráneos + Wall-Bounce + Portal** · 48 × 20 tiles · origen 2D `(0, 0)` · entrada: izquierda, piso en fila 17 · salida: derecha, piso en fila 17 · ~42 s *(TAS 8.72 s, portales: 1, K: 5/5)*

**Exige:** Arranque intenso: Wavedash + 3 Cráneos K → losa D + Wall-Bounce → caída portal sobre portón → Orbe O + 2 Cráneos K

```text
     0         1         2         3         4       
     012345678901234567890123456789012345678901234567
  0  ################################################
  1  ################################################
  2  ...................................PPPP.........
  3  ................................................
  4  ................................................
  5  ...................G............................
  6  ...............................^^...............
  7  .........................=====.##...............
  8  ................^^^^.DDD.......W#...............
  9  ................####...........W#...............
 10  ...............................W#...............
 11  ...............................W#...............
 12  .................K........====.W#......K........
 13  ...............................W#...............
 14  ............K.........K........##.........K.....
 15  .........................DDD...##....O..........
 16  .@.............................##...............
 17  ########....................PPP##...........####
 18  ########~~~~~~~~~~~~~~~~~~~~###~~~~~~~~~~~~~####
 19  ########~~~~~~~~~~~~~~~~~~~~###~~~~~~~~~~~~~####
```

- Inicio sin tutoriales: ejecuta un Wavedash en la pista inicial y encadena `K1`–`K3` sobre lava hasta la losa que se desmorona (`D`).
- Sube al andamio `=` y realiza un Wall-Bounce en el muro `W` del portón para alcanzar el mirador alto (`fila 7`).
- Abre azul en el pozo (`x=29.5`) y naranja en la bóveda derecha (`x=37`), lánzate al pozo y remata con `K4`–`K5` esquivando el Orbe `O`.
- **GEMA #1 (desvío experto):** desde el mirador alto, salta a la losa `D` izquierda, haz dash `↖` por la gema sobre los pinchos y vuelve al mirador.

### 02 · Viaducto de los Cráneos

**Cadena de 5 Cráneos + 2 Conductos + Portal** · 54 × 20 tiles · origen 2D `(48, 0)` · entrada: izquierda, piso en fila 17 · salida: derecha, piso en fila 17 · ~48 s *(TAS 9.26 s, portales: 1, K: 6/6)*

**Exige:** 44 tiles de lava: cadena de 5 Cráneos K bajo Conducto E1 → escalada sorteando E2 → portal + Orbe O + K6 + D2

```text
     0         1         2         3         4         5   
     012345678901234567890123456789012345678901234567890123
  0  ######################################################
  1  ######################################################
  2  ...........................................PPPP.......
  3  ......................................................
  4  ......................................................
  5  ......................................................
  6  ...................................====.^^............
  7  ........................................##............
  8  ...................................EEE..##............
  9  ........................................##............
 10  ................................===.....##............
 11  .................E......................##............
 12  ..............K..E.....K................##....K.......
 13  .................E.K........K......===..##............
 14  ..........K.............................##............
 15  ................................DDD.....##..O...DD....
 16  .C......................................##............
 17  ######..............................PPP.##........####
 18  ######~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~###~~~~~~~~~~~####
 19  ######~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~###~~~~~~~~~~~####
```

- Puente colapsado sobre 44 tiles de lava arcana: la única forma de cruzar el primer tramo es encadenar 5 Cráneos (`K1`–`K5`) atravesando `E1` en fase OFF.
- Sube al mirador alto esquivando el Conducto `E2`, abre portales sobre el bastión central y remata con `K6` + losa `D2` sorteando el Orbe.

### 03 · Foso del Impulso

**Doble Portal + Fling + 4 Cráneos + Desmorona** · 48 × 22 tiles · origen 2D `(102, 2)` · entrada: izquierda, piso en fila 19 · salida: derecha, piso en fila 19 · ~50 s *(TAS 7.50 s, portales: 2, K: 4/4)*

**Exige:** Doble portal: fling gravitatorio de 12 tiles → cadena de 3 Cráneos K → D + Conducto E → 2.º portal + K4

```text
     0         1         2         3         4       
     012345678901234567890123456789012345678901234567
  0  ################################################
  1  ################################################
  2  ##................#####................PPPP.....
  3  ##................#####.........................
  4  ##................vvvvv.........................
  5  #P..............................................
  6  #P..............................................
  7  #P....====................G.....................
  8  #P..................................^^..........
  9  ##.............K....................##..........
 10  ##====.............K.............E..##..........
 11  ##......................K........E..##..........
 12  ##...............................E..##..........
 13  ##....====..................DDDDD...##..........
 14  ....................................##...K......
 15  ....................................##..........
 16  ..====..............................##..........
 17  ....................................##..........
 18  .C..................................##..........
 19  #######PPPP......................PPP##.....#####
 20  ###########~~~~~~~~~~~~~~~~~~~~~~###~~~~~~~#####
 21  ###########~~~~~~~~~~~~~~~~~~~~~~###~~~~~~~#####
```

- Escala los andamios `=` al mirador (`fila 7`), abre azul en el pozo inferior (`x=9`) y naranja en el muro izquierdo (`x=2, y=15`) para salir disparado a >20 u/s.
- Encadena `K1`–`K3` sobre lava hacia la losa `D`, sincroniza el Conducto `E` y reabre el 2.º par de portales para superar el bastión final.
- **GEMA #2 (desvío experto):** tras destruir `K3` (dash recargado), haz dash `↑` para coger la gema en el techo y cae con precisión sobre la losa `D`.

### 04 · Galería de Magma

**Maratón Velocidad + 6 Cráneos + E/O + Portal** · 56 × 20 tiles · origen 2D `(150, 0)` · entrada: izquierda, piso en fila 17 · salida: derecha, piso en fila 17 · ~55 s *(TAS 5.92 s, portales: 1, K: 6/6)*

**Exige:** Corredor maratón de 56 tiles: Wavedash + 4 Cráneos K entre 2 Orbes O + losas D bajo 2 Conductos E + portal y 2 Cráneos K

```text
     0         1         2         3         4         5     
     01234567890123456789012345678901234567890123456789012345
  0  ########################################################
  1  ########################################################
  2  ................................................PPPP....
  3  ........................................................
  4  ........................................................
  5  ........................................................
  6  ........................................................
  7  ........................................................
  8  ........................O...............................
  9  .............................................^^.........
 10  ........................................E....##.........
 11  ..................................E.....E....##..K......
 12  ................K.................E.....E===.##.........
 13  ............K........K....K.......E.DDD......##.........
 14  ..............................DDD............##....K....
 15  ...............O.............................##.........
 16  .C.......................................PPP.##.........
 17  ########.................................###.##.....####
 18  ########~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~###~~~~~~~~####
 19  ########~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~###~~~~~~~~####
```

- La galería más larga de Zona A (56 tiles sobre lava): concatena tres pruebas seguidas sin pausa.
- Fase 1: Wavedash + 4 Cráneos entre 2 Orbes. Fase 2: sprint sobre 2 losas `D` entre Conductos alternos. Fase 3: salto portal + remate aéreo `K5`–`K6`.

### 05 · Bastión de Acceso

**Mixto en L · 5 Cráneos + Wall-Bounce + Fling** · 42 × 28 tiles · origen 2D `(206, 8)` · entrada: izquierda, piso en fila 25 · salida: arriba (col 34) · ~58 s *(TAS 10.30 s, portales: 1, K: 5/5)*

**Exige:** Cierre en L de Zona A: Wavedash + 3 Cráneos K + Orbe O → doble Wall-Bounce → fling vertical de 14 tiles + 2 Cráneos K → T:34

```text
     0         1         2         3         4 
     012345678901234567890123456789012345678901
  0  #################################....#####
  1  #################################....#####
  2  ##...................................W####
  3  ##................................K..W####
  4  ##...................................W####
  5  ##...................................W####
  6  ##..........##W......................W####
  7  ##..........##W....................K.W####
  8  ##..........##W..G...................W####
  9  ##..........##W.................EEE..W####
 10  ##..........##W......................W####
 11  ##..........##W......DDDD....=====...#####
 12  ##..........###~~~~~......W.............##
 13  ########################.#W............W##
 14  ########################.#W............W##
 15  .........................#W........PPPPW##
 16  .........................#W............W##
 17  .........................#W............W##
 18  .........................#W...=======..W##
 19  .........................#W............W##
 20  ................K........#W............W##
 21  .........................#W............W##
 22  ...........K.........K.................W##
 23  .......................................W##
 24  .C................O....................W##
 25  #######...................##PPPP##########
 26  #######~~~~~~~~~~~~~~~~~~~################
 27  #######~~~~~~~~~~~~~~~~~~~################
```

- Cruza el puente horizontal con Wavedash + `K1`–`K3` sorteando el Orbe, y asciende el torreón con dos Wall-Bounces hasta el mirador alto (`fila 11`, `y=17`).
- Desde arriba, abre azul en el pozo (`x=30, y=3`) y naranja en la cara superior de `P2` (`x=36.5, y=13`).
- Déjate caer 14 tiles al pozo azul para emerger en vertical a máxima velocidad y encadenar `K4` → `K5` esquivando `E` hasta `T:34`.
- **GEMA #3 (desvío experto):** desde el mirador alto (`y=17`), cruza por la losa `D` hacia la izquierda, recoge la gema sobre lava con dash y regresa al torreón.

## Zona B · Torreón de Conductos

Ascenso técnico vertical y mixto en L/S (`28–36` tiles de alto, **Vista Táctica `Tab`**) combinando escaleras verticales de Cráneos (`K`), Wall-Bounce entre Conductos (`E`) y Orbes (`O`), cañones horizontales y doble fling reutilizando el mismo pozo (`09`). **Gemas #4 (07), #5 (09) y #6 (10).**

Hoja visual con tileset real y ruta TAS verificada: `Nivel3_Zona_B.png`.

### 06 · Chimenea de Energía

**Ascenso Vertical · Wall-Bounce + 4 Cráneos K + 3 Conductos** · 30 × 34 tiles · origen 2D `(232, 42)` · entrada: abajo (col 8, sello `=` anti-bucle) · salida: arriba (col 22) · ~55 s *(TAS 13.86 s, portales: 0, K: 4/4)*

**Exige:** Ascenso en S de 34 tiles: Wall-Bounce entre Conductos E1–E3 + escalera vertical de 4 Cráneos K + Orbes O1–O2

```text
     0         1         2         
     012345678901234567890123456789
  0  #####################....#####
  1  #####################....#####
  2  ##......W..................W##
  3  ##......W..................W##
  4  ##......W..........E.......W##
  5  ##......W...======.E.......W##
  6  ##......W..........E.......W##
  7  ##......W............O.....W##
  8  ##......W..................W##
  9  ##......W.DDDD..............##
 10  ##......W.......====....K...##
 11  ##......W...................##
 12  ##............##............##
 13  ##............##......K.....##
 14  ##............##...EEE......##
 15  ##............##............##
 16  ##............##........K...##
 17  ##............##..O.........##
 18  ##............##......K.....##
 19  ##............##............##
 20  ##...................^^^^^^^##
 21  ##...................#########
 22  ##...............DDD........##
 23  #####W.....=====............##
 24  #####W.....W#...............##
 25  #####W.....W#...............##
 26  #####W.....W#...............##
 27  #####W.EEE.W#...............##
 28  #####W.....W#...............##
 29  #####W.....W#...............##
 30  #####W.....W#...............##
 31  #####W.....W#...............##
 32  #######.C..#~~~~~~~~~~~~~~~~##
 33  #######====#~~~~~~~~~~~~~~~~##
```

- Inicia Zona B (Torreón de Conductos): usa la Vista Táctica (`Tab`) para leer los 3 pisos antes de escalar.
- Piso 1: Wall-Bounce entre `W` sorteando `E1`. Piso 2: encadena 4 Cráneos verticales (`K1`–`K4`) sobre pinchos esquivando `O1` y `E2`. Piso 3: losa `D` + Wall-Bounce hacia `T:22`.

### 07 · Espiral de los Cráneos

**Espiral 36t · 6 Cráneos + Fling Vertical + E/O** · 34 × 36 tiles · origen 2D `(244, 78)` · entrada: abajo (col 10, sello `=` anti-bucle) · salida: arriba (col 10) · ~62 s *(TAS 11.32 s, portales: 1, K: 6/6)*

**Exige:** Espiral de 36 tiles (Tab): cadena diagonal K1–K3 → Wall-Bounce bajo E1 → fling vertical de 18 tiles (P1→P2) → K4–K6 entre E2 y O1

```text
     0         1         2         3   
     0123456789012345678901234567890123
  0  #########....#####################
  1  #########....#####################
  2  ##...........W..................##
  3  ##...........W..................##
  4  ##...........W..............W...##
  5  ##........K..W..............W...##
  6  ##.......................G..W...##
  7  ##..O.......................##..##
  8  ##..........................##..##
  9  ##.........K.......DDD.^^^^^##..##
 10  ##............====.....#######..##
 11  ##..............................##
 12  ##......K.......................##
 13  ##..............................##
 14  ##........EEE...................##
 15  ##.............................W##
 16  ##.......................=====.W##
 17  ##.............................W##
 18  ##.............................W##
 19  ##...PPPP......................W##
 20  ##...####.................EEEE.W##
 21  ##.............................W##
 22  ##.............................W##
 23  ##.............................W##
 24  ##.............................W##
 25  ##.....................K....===W##
 26  ##.............................W##
 27  ##..............................##
 28  ##.................K............##
 29  ##..............................##
 30  ##..............................##
 31  ##.............K................##
 32  ##..............................##
 33  ##..............................##
 34  #########.C..#~~~~~~~~~PPPPP######
 35  #########====#~~~~~~~~~###########
```

- Una de las chimeneas más verticales de la Fortaleza (36 tiles): usa Vista Táctica (`Tab`) para ver `P1` y `P2` a la vez.
- Encadena `K1`–`K3` hacia el muro `W` derecho, sube al mirador `=` (`fila 16`) y abre azul en `P1` (`x=25.5, y=2`) y naranja en `P2` (`x=7, y=17`).
- Lánzate 18 tiles al pozo azul para volar por `P2` y encadenar `K4`–`K6` hasta `T:10`.
- **GEMA #4 (desvío experto):** tras destruir `K4`/`K5`, desvía al puente `=` central, salta sobre `D` y haz dash `↗` por la gema sobre los pinchos derechos antes de volver a `T:10`.

### 08 · Balcón de los Conductos

**Mixto en L · Cañón Portal + 4 Cráneos + 2 Orbes** · 44 × 28 tiles · origen 2D `(218, 106)` · entrada: abajo (col 36, sello `=` anti-bucle) · salida: izquierda, piso en fila 6 · ~56 s *(TAS 15.04 s, portales: 1, K: 4/4)*

**Exige:** Giro en L al oeste: ascenso Wall-Bounce entre E1–E2 → caída de 19 tiles al cañón portal (-24 u/s) → 4 Cráneos K + D entre 2 Orbes O

```text
     0         1         2         3         4   
     01234567890123456789012345678901234567890123
  0  ############################################
  1  ############################################
  2  ..........................................##
  3  ............O.............................##
  4  .........................................P##
  5  .........................................P##
  6  #####.........K.......K...K..............P##
  7  #####...DDD.......K.................====.P##
  8  #####.....................................##
  9  #####...............O.....................##
 10  #####~~~~~~~~~~~~~~~~~~~~~~~~##...........##
 11  ##############################W===.......W##
 12  ##############################W..........W##
 13  ##############################W..........W##
 14  ##############################WEEE.......W##
 15  ##############################W..........W##
 16  ##############################W..........W##
 17  ##############################W..........W##
 18  ##############################W....=====.W##
 19  ##############################W..........W##
 20  ##############################W..........W##
 21  ##############################W...EEE....W##
 22  ##############################W..........W##
 23  ##############################W..........W##
 24  ##############################W..........W##
 25  ##############################W..........W##
 26  ###############################PPPP.C..#####
 27  ###################################====#####
```

- Giro arquitectónico de la torre hacia el oeste: sube la chimenea derecha con Wall-Bounces esquivando `E1` y `E2` hasta el mirador (`fila 7`).
- Abre azul en el pozo de la base (`x=33, y=2`) y naranja en el muro cañón este (`x=41, y=22`): cae 19 tiles para salir disparado hacia el oeste a 24 u/s.
- Encadena `K1`–`K4` sobre el canal elevado de lava sorteando ambos Orbes y remata en `D` hacia la salida `L:6`.

### 09 · Torreón de la Vista Táctica

**Doble Fling Vertical 36t + 3 Cráneos + E/O** · 34 × 36 tiles · origen 2D `(184, 133)` · entrada: derecha, piso en fila 33 · salida: arriba (col 16) · ~70 s *(TAS 11.08 s, portales: 2, K: 4/4)*

**Exige:** Torreón de 36 tiles (Tab): doble fling reutilizando el mismo pozo azul P1 + Wall-Bounce + 3 Cráneos K + E1/E2 + O1/O2

```text
     0         1         2         3   
     0123456789012345678901234567890123
  0  ###############....###############
  1  ###############....###############
  2  ##..............................##
  3  ##..............................##
  4  ##...............K..............##
  5  ##..G.......O........K..........##
  6  ##W.............................##
  7  ##W....^^^...............K......##
  8  ##W....###......................##
  9  ##W....................EEE......##
 10  ##W.............................##
 11  ##W.DDD.........................##
 12  ##W.............................##
 13  ##...........O......====........##
 14  ##........................PPPP..##
 15  ##.......K.....C..........####..##
 16  ##..........#########...........##
 17  ##..............................##
 18  ##.............................W##
 19  ##.............................W##
 20  ##.............................W##
 21  ##......................======.W##
 22  ##.............................W##
 23  ##...PPPP......................W##
 24  ##...####.................EEEE.W##
 25  ##.............................W##
 26  ##.............................W##
 27  ##.............................W##
 28  ##..........................===W##
 29  ##..............................##
 30  ##.....................DDD........
 31  ##................................
 32  ##............................C...
 33  ##..........................######
 34  ##~~~~~~~~~~~~~~PPPPPPP~~~~~######
 35  ##~~~~~~~~~~~~~~#######~~~~~######
```

- Torre de 36 tiles diseñada para la Vista Táctica (`Tab`): reutiliza el pozo central `P1` en dos lanzamientos progresivos.
- **Fling 1:** sube a mirador 1 (`fila 21`), abre azul en `P1` y naranja en `P2`, sal disparado y captura `K1` hasta el puente central (Checkpoint `C`).
- **Fling 2:** sube a mirador 2 (`fila 12`), reubica naranja en `P3` (`x=28, y=22`) y cae 22 tiles al mismo pozo `P1` para volar hasta `K2`–`K3` y `T:16`.
- **GEMA #5 (desvío experto):** desde el puente central, salta al oeste sobre `D`, haz Wall-Bounce en `W` por la gema sobre pinchos y regresa al puente.

### 10 · Aguja de la Bóveda

**Clímax Torreón · 5 Cráneos + Cañón Portal + 3E/2O** · 38 × 32 tiles · origen 2D `(181, 165)` · entrada: abajo (col 19, sello `=` anti-bucle) · salida: izquierda, piso en fila 10 · ~62 s *(TAS 8.22 s, portales: 1, K: 6/6)*

**Exige:** Clímax de Zona B: escalera vertical de 4 Cráneos K entre E1/E2 → Wall-Bounce → cañón portal oeste → K5 + D entre E3 y 2 Orbes O

```text
     0         1         2         3       
     01234567890123456789012345678901234567
  0  ######################################
  1  ######################################
  2  ....................................##
  3  ................................G...##
  4  ....................................##
  5  ........O...................DDD....P##
  6  ...................................P##
  7  .................E........K........P##
  8  .................E.................P##
  9  .................E..K...=====.......##
 10  #####.......DDD....................W##
 11  #####..............................W##
 12  #####..........O...................W##
 13  #####~~~~~~~~~~~~..................W##
 14  #################..................W##
 15  #################..........EEE.....W##
 16  #################..................W##
 17  #################...PPPP#.....=====W##
 18  #################...#####..........W##
 19  #################...........K......W##
 20  #################...................##
 21  #################.........K.........##
 22  #################.........EEE.......##
 23  #################...................##
 24  #################..........K........##
 25  #################...................##
 26  #################...................##
 27  #################.......K...........##
 28  #################...................##
 29  #################...................##
 30  ##################.C..#~~~~~~~~~~~~~##
 31  ##################====#~~~~~~~~~~~~~##
```

- Prueba final del Torreón de Conductos: combina una escalera aérea de 4 Cráneos verticales entre haces pulsantes y un cañón portal horizontal hacia Zona C.
- Tras subir con `K1`–`K4` y Wall-Bounce al mirador alto (`fila 9`), abre azul en `P1` (`x=25, y=15`) y naranja en el muro cañón este (`x=35, y=25`).
- Lánzate al pozo para volar sobre la lava oeste atravesando `K5`, `E3` y los 2 Orbes hasta `L:10`.
- **GEMA #6 (desvío experto):** desde el mirador alto, salta a la losa `D` derecha, recoge la gema con dash `↗` en el techo y vuelve al mirador.

## Zona C · Crisol de la Inercia

Pantallas maratón mixtas (`40–60` tiles de ancho o `30–36` de alto): **Caída Infinita entre portales** con recolocación en pleno vuelo (`12`), transición en caída libre `B→T` (`12→13`), doble fling con 6 Cráneos (`11`, `13`) y corredor final de 58 tiles (`14`). Checkpoints intermedios solo en salas >10 s (`11`, `13`). **Gemas #7 (11) y #8 (13).**

Hoja visual con tileset real y ruta TAS verificada: `Nivel3_Zona_C.png`.

### 11 · Puente del Acelerador

**Maratón 60t · 6 Cráneos + Doble Portal + E/O** · 60 × 24 tiles · origen 2D `(121, 176)` · entrada: derecha, piso en fila 21 · salida: izquierda, piso en fila 21 · ~72 s *(TAS 13.20 s, portales: 2, K: 6/6)*

**Exige:** Maratón de 60 tiles: Wavedash + 4 Cráneos K → cañón portal por pasillo con pinchos y E1 → Checkpoint → D1/D2 + 2.º portal + K5–K6

```text
     0         1         2         3         4         5         
     012345678901234567890123456789012345678901234567890123456789
  0  ############################################################
  1  ############################################################
  2  .....PPPP.................###...............................
  3  ..........................###...............................
  4  ....................W.....###...............................
  5  ....................W.....###..........##...................
  6  ....................W...G.vvv..........P#...................
  7  ....................W..................P#...................
  8  ....................W.......E..........P#...................
  9  ....................W.DDD...E..........P#...................
 10  ...........E........W.......E..........##...................
 11  ...........E........W..................##...................
 12  .........^^E........W.....^^^..====....##...................
 13  .........##.DDD.......C...###...............................
 14  .......K.##.....DDD.#########...............................
 15  .........##.........######.........====.....................
 16  .........##..........................K.......K..............
 17  .........##....O.........................K.......K..........
 18  ......K..##.......................====......................
 19  .........##.................................................
 20  .........##................................O..............C.
 21  ######...##PPPP...............PPPPP..................#######
 22  ######~~~~~####~~~~~~~~~~~~~~~#####~~~~~~~~~~~~~~~~~~#######
 23  ######~~~~~####~~~~~~~~~~~~~~~#####~~~~~~~~~~~~~~~~~~#######
```

- Inicia Zona C (Crisol de la Inercia): 60 tiles sobre lava con Checkpoint intermedio en la isla central.
- Tramo 1: Wavedash oeste + `K1`–`K4` → sube al mirador `=` (`fila 12`), abre azul en `P1` y naranja en el cañón `P2` (`x=39`) para atravesar el túnel de pinchos y `E1`.
- Tramo 2: sprint sobre `D1`–`D2` evitando `O2`/`E2`, abre el 2.º par de portales sobre la muralla y remata con `K5`–`K6` hasta `L:21`.
- **GEMA #7 (desvío experto):** desde el Checkpoint central, escala el muro `W` izquierdo, salta a `D` y haz dash `↗` por la gema sobre el túnel antes de bajar al Checkpoint.

### 12 · Pozo de la Caída Infinita

**Caída Infinita Portal + 5 Cráneos + Descenso B** · 40 × 36 tiles · origen 2D `(81, 163)` · entrada: derecha, piso en fila 8 · salida: abajo (col 12, sello `=` anti-bucle) · ~75 s *(TAS 9.50 s, portales: 2, K: 6/6)*

**Exige:** Caída infinita entre portales (P1↔P2) + recolocación en el aire a cañón P3 (-24 u/s) → túnel con E1 + K1–K4 → descenso con D, O1, E2, K5–K6 → B:12

```text
     0         1         2         3         
     0123456789012345678901234567890123456789
  0  ########################################
  1  ########################################
  2  ##.................######...PPPPPP....##
  3  ##.................######.............##
  4  ##.................######.............##
  5  ##.................######...............
  6  ##.................vvvvvv...............
  7  ##..................................C...
  8  ##................................######
  9  ##....................E...........######
 10  ##....................E..............P##
 11  ##..................K.E.K....K.......P##
 12  ##..............K....................P##
 13  ##...................................P##
 14  ##....................................##
 15  ##.................^^^^^^.............##
 16  ##########......~~~~~~~~~~~~PPPPPP....##
 17  ##########......########################
 18  ##..............########################
 19  ##....................................##
 20  ##....................................##
 21  ##....................................##
 22  ##........DDDD........................##
 23  ##....................................##
 24  ##....................................##
 25  ##......O........DDDD.................##
 26  ##....................................##
 27  ##.................E..................##
 28  ##.................E...K..............##
 29  ##.................E..................##
 30  ##................K...................##
 31  ##.............===....................##
 32  ##....................................##
 33  ##....................................##
 34  ##~~~~~~~~~....~~~~~~~~~~~~~~~~~~~~~~~##
 35  ##~~~~~~~~~....~~~~~~~~~~~~~~~~~~~~~~~##
```

- **Maniobra firma de Portal:** abre azul en `P1` (`x=31, y=20`) y naranja en el techo `P2` (`x=31, y=33`), salta al pozo para ganar velocidad terminal en caída libre.
- En plena caída, recoloca naranja en el muro cañón `P3` (`x=37, y=24`) para salir disparado a `-24 u/s` por el túnel de pinchos y `E1` encadenando `K1`–`K4` hasta la cornisa oeste.
- Desciende a la cámara inferior por `D1`–`D2` sorteando `O1` y `E2`, encadena `K5`–`K6` sobre lava y lánzate a alta velocidad por `B:12` hacia la Sala 13.

### 13 · Crisol de los Portales

**Maratón Mixto 56×30 · Doble Fling + 6 Cráneos + E/O** · 56 × 30 tiles · origen 2D `(51, 127)` · entrada: arriba (col 42) · salida: izquierda, piso en fila 27 · ~80 s *(TAS 11.90 s, portales: 2, K: 6/6)*

**Exige:** Maratón mixto 56×30: entrada T:42 → Fling 1 + K1–K3 bajo E1 → Checkpoint + chimenea Wall-Bounce con O1 → Fling 2 + K4–K6 entre O2 y E2 → D → L:27

```text
     0         1         2         3         4         5     
     01234567890123456789012345678901234567890123456789012345
  0  #########################################....###########
  1  #########################################....###########
  2  ......................................................##
  3  ...................................G..................##
  4  ......................................................##
  5  ......................................................##
  6  ...............................DDD.^^^................##
  7  ........................W=====W....###................##
  8  ........................W.....W...........C...........##
  9  ........................W.....W........=======........##
 10  ........................W.....W.......................##
 11  ........................W.....W......................P##
 12  ........................WO....W...............E......P##
 13  ........................W.....................E......P##
 14  ...................====.W..........K...K...K..E......P##
 15  ........................W.............................##
 16  ........................W..C..........................##
 17  ........................#######.......................##
 18  ........................#######.......................##
 19  ........................P#............................##
 20  ............E...........P#............................##
 21  ............E.....K.....P#............................##
 22  ..........K.E.K.........P#............................##
 23  ........................##............................##
 24  .......DD.............................................##
 25  ................O.....................................##
 26  ......................................................##
 27  ######..............PPPP.......................PPPP...##
 28  ######~~~~~~~~~~~~~~####~~~~~~~~~~~~~~~~~~~~~~~####~~~##
 29  ######~~~~~~~~~~~~~~####~~~~~~~~~~~~~~~~~~~~~~~####~~~##
```

- Gran cámara central del Crisol (`56×30`): aterriza desde `T:42`, abre azul en `P1` y naranja en el cañón este `P2` para cruzar el primer mar de lava con `K1`–`K3`.
- Desde el Checkpoint central, trepa la chimenea `W` sorteando `O1` hasta el mirador superior (`fila 7`), salta al mirador oeste (`fila 14`) y ejecuta el 2.º fling (`P3`→`P4`) con `K4`–`K6` hasta `L:27`.
- **GEMA #8 (desvío experto):** desde el mirador alto central (`fila 7`), salta al este sobre `D`, haz dash `↗` por la gema sobre pinchos y vuelve al mirador.

### 14 · Corredor de la Inercia

**Maratón en L 58t · 6 Cráneos + Wall-Bounce + Fling** · 58 × 26 tiles · origen 2D `(-7, 123)` · entrada: derecha, piso en fila 23 · salida: arriba (col 10) · ~72 s *(TAS 8.76 s, portales: 1, K: 6/6)*

**Exige:** Cierre en L de Zona C (58 tiles): Wavedash + 5 Cráneos K entre E1 y O1 → D1/D2 bajo E2 → doble Wall-Bounce + Fling vertical + K6 ante O2 → T:10

```text
     0         1         2         3         4         5       
     0123456789012345678901234567890123456789012345678901234567
  0  #########....#############################################
  1  #########....#############################################
  2  ##........................................................
  3  ##........K...............................................
  4  ##........................................................
  5  ##..O.....................................................
  6  ##........................................................
  7  ##...............##.......................................
  8  ##...............W#.......................................
  9  ##...............W#.......................................
 10  ##........=====..W#.......................................
 11  ##W..............W#.......................................
 12  ##W..............W#.......................................
 13  ##W..............W#.......................................
 14  ##W..........PPPPW#.......................................
 15  ##W.....=====....W#.......................................
 16  ##W..............W#.......................................
 17  ##W..............##.....E................E................
 18  ##W.....................E..........K.....E.K..............
 19  ##W.................DDD.E......K.......K.E.....K..........
 20  ##W..........######.......DDD.............................
 21  ##W..........######.......................................
 22  ##W..................................O..................C.
 23  ####PPPPP##........................................#######
 24  ###########~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~#######
 25  ###########~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~#######
```

- Final maratón de Zona C: cruza 40 tiles de lava en cadena de 5 Cráneos (`K1`–`K5`) y dos losas `D` hasta la base del torreón oeste.
- Sube por doble Wall-Bounce al mirador alto (`fila 10`), abre azul en `P1` (`x=6.5, y=3`) y naranja en `P2` (`x=14.8, y=12`), lánzate al pozo y remata con `K6` hacia `T:10`.

## Zona D · Bastión del Villano y Rescate

Clímax absoluto: las 4 pruebas más exigentes del juego (`15–18`, hasta `38` tiles de alto, `3` portales encadenados, cambios de eje `V↔H` y `6–7` Cráneos por sala), el **Duelo de 3 Fases contra el Villano (`19`, `40×22`)** con combos de `K`/`O`/`E` y la **Cámara del Rescate (`20`)**. **Gemas #9 (15) y #10 (17).**

Hoja visual con tileset real y ruta TAS verificada: `Nivel3_Zona_D.png`.

### 15 · Bastión de la Sombra

**Maestría Vertical 38t · Doble Fling + 6 Cráneos** · 36 × 38 tiles · origen 2D `(-13, 161)` · entrada: abajo (col 16, sello `=` anti-bucle) · salida: arriba (col 18) · ~82 s *(TAS 10.46 s, portales: 2, K: 7/7)*

**Exige:** Torreón definitivo de 38 tiles (Tab): K1–K3 + Wall-Bounce bajo E1 → Doble Fling en pozo P1 → Checkpoint + K4–K7 entre E2 y O1/O2 → T:18

```text
     0         1         2         3     
     012345678901234567890123456789012345
  0  #################....###############
  1  #################....###############
  2  ##................................##
  3  ##................................##
  4  ##.................K..............##
  5  ##................................##
  6  ##W.........O..........K..........##
  7  ##W.G.............................##
  8  ##W........................K......##
  9  ##W....^^^........................##
 10  ##W....###................EEE.....##
 11  ##W...............................##
 12  ##W...............................##
 13  ##W..DDD..........................##
 14  ##W..........O.....====...........##
 15  ##................................##
 16  ##.............C............PPPP..##
 17  ##.......K..########........####..##
 18  ##...............................W##
 19  ##...............................W##
 20  ##...............................W##
 21  ##.......................======..W##
 22  ##..........................EEEE.W##
 23  ##...............................W##
 24  ##...PPPP........................W##
 25  ##...####........................W##
 26  ##...........................K===W##
 27  ##...............................W##
 28  ##................................##
 29  ##.......................K........##
 30  ##................................##
 31  ##................................##
 32  ##...................K............##
 33  ##................................##
 34  ##................................##
 35  ##................................##
 36  ##~~~~~~~~~~~~~.C..PPPPPP~~~~~~~~~##
 37  ##~~~~~~~~~~~~~====######~~~~~~~~~##
```

- Inicia Zona D (Bastión del Villano): el ascenso más alto del juego (`38 tiles`) exige Vista Táctica (`Tab`) y dominio total de portales y cráneos.
- Tramo 1: encadena `K1`–`K3` + Wall-Bounce bajo `E1` al mirador 1; Fling 1 (`P1`→`P2`) captura `K4` hacia el Checkpoint central.
- Tramo 2: sube a mirador 2, reubica naranja en `P3`, cae 22 tiles al mismo pozo `P1` y remata `K5`–`K7` hasta `T:18`.
- **GEMA #9 (desvío experto):** desde el puente central, salta al oeste sobre `D`, haz Wall-Bounce en `W` por la gema sobre los pinchos y regresa al puente.

### 16 · Cámara de los Ejes

**Cambio de Eje V↔H · Doble Cañón + 6 Cráneos** · 44 × 36 tiles · origen 2D `(-5, 197)` · entrada: abajo (col 10, sello `=` anti-bucle) · salida: derecha, piso en fila 12 · ~78 s *(TAS 15.28 s, portales: 2, K: 6/6)*

**Exige:** Cambio de ejes V↔H: ascenso K1–K3 + Wall-Bounce → Fling 1 (+24 u/s) bajo E2 → Checkpoint → Fling 2 + escalera aérea K4–K6 entre 2 Orbes O → R:12

```text
     0         1         2         3         4   
     01234567890123456789012345678901234567890123
  0  ############################################
  1  ############################################
  2  ##.........#####..........................##
  3  ##.........#####..........................##
  4  ##.........#####..........................##
  5  ##.........vvvvv..........................##
  6  ##P.......................................##
  7  ##P...........E...........................##
  8  ##P...........E...........................##
  9  ##P...........E.............................
 10  ##..........................................
 11  ##.................................O........
 12  ##..======.............................#####
 13  ##W..................C.................#####
 14  ##W...............#######.====.......K.#####
 15  ##W...............#######..............#####
 16  ##W....................#P........K.....#####
 17  ##W.EEE................#P...........DDD#####
 18  ##W....................#P....K.........#####
 19  ##W....................#P......O.......#####
 20  ##W....................##..............#####
 21  ##W....................................#####
 22  ##W......====..........................#####
 23  ##W....................................#####
 24  ##W....................................#####
 25  ##......K..............................#####
 26  ##.....................................#####
 27  ##.....................................#####
 28  ##.....K...............................#####
 29  ##.....................................#####
 30  ##......K..............................#####
 31  ##.....................................#####
 32  ##.....................................#####
 33  ##.....................................#####
 34  #########.C.PPPP~~~~~~~~~~PPPP~~~~~~~~~#####
 35  #########===####~~~~~~~~~~####~~~~~~~~~#####
```

- Cámara de cambio de eje (44×36): empieza en ascenso vertical puro (`K1`–`K3` + Wall-Bounce) y vira abruptamente a velocidad horizontal extrema.
- Fling 1 (`P1`→`P2`): caída de 22 tiles para salir disparado al este a `+24 u/s` bajo `E2` hasta el Checkpoint central.
- Fling 2 (`P3`→`P4`): caída de 20 tiles para catapultarte hacia `K4`–`K6` sorteando dos Orbes en contrafase hasta `R:12`.

### 17 · Santuario de la Precisión

**Maestría 56t · Doble Portal + 6 Cráneos + Gema #10** · 56 × 26 tiles · origen 2D `(39, 205)` · entrada: izquierda, piso en fila 20 · salida: derecha, piso en fila 20 · ~80 s *(TAS 16.10 s, portales: 2, K: 6/6)*

**Exige:** Santuario 56t: Wavedash + K1–K3 entre O1/E1 → Wall-Bounce + Fling 1 por rendija de pinchos → Checkpoint → D1/D2 + O2/E2 → Portal 2 + K4–K6

```text
     0         1         2         3         4         5     
     01234567890123456789012345678901234567890123456789012345
  0  ########################################################
  1  ########################################################
  2  ..........................###.................PPPP......
  3  ..........................###...........................
  4  ..........................###.G...W.....................
  5  ..........................###.....W.....................
  6  ..................##......###.....W.....................
  7  ..................#P......vv#.....W.....................
  8  ..................#P........vDDD..W.....................
  9  ..................#P..............W.....................
 10  ..................#P.....W........W.....................
 11  ..................##.====W........W........E............
 12  ..................##.....W^^^..............E^^..........
 13  ..................##.....W###..C...........E##.K........
 14  .........................W#########.DDD.DDD.##..........
 15  .................E.......W...######.........##..........
 16  ...............K.E....===W..................##..........
 17  ...........K.....E.K.....W..................##..K.......
 18  .........................W.............O....##..........
 19  .C..........................................##...K......
 20  #######.....................................##....######
 21  #######......O..............................##....######
 22  #######.....................................##....######
 23  #######.............PPPP................PPPP##....######
 24  #######~~~~~~~~~~~~~####~~~~~~~~~~~~~~~~####~~~~~~######
 25  #######~~~~~~~~~~~~~####~~~~~~~~~~~~~~~~####~~~~~~######
```

- Penúltima prueba de maestría: combina Wavedash, cadenas aéreas de cráneos, Wall-Bounce, cañón portal por rendija de pinchos y descenso de reacción con 3 cráneos.
- **GEMA #10 (desvío experto final):** desde el Checkpoint central, escala el muro `W` derecho por Wall-Bounce hasta la losa `D` aérea, haz dash `↑` por la 10.ª y última gema y regresa vivo al Checkpoint.

### 18 · Antesala del Juicio

**Examen Final · 3 Portales + 6 Cráneos + 2E/2O** · 54 × 28 tiles · origen 2D `(95, 210)` · entrada: izquierda, piso en fila 25 · salida: derecha, piso en fila 25 · ~88 s *(TAS 11.76 s, portales: 3, K: 6/6)*

**Exige:** Examen final (3 portales + 6 cráneos): Wavedash + K1–K3 + O1 → Wall-Bounce bajo E1 → Caída Infinita (P1↔P2→P3) por túnel E2 → Checkpoint → D1 + Portal 3 + K4–K6 ante O2

```text
     0         1         2         3         4         5   
     012345678901234567890123456789012345678901234567890123
  0  ######################################################
  1  ######################################################
  2  .......................PPPPP.###.............PPPP.....
  3  .............................###......................
  4  .............................###......................
  5  .............................###......................
  6  .............................###......................
  7  .............................###......................
  8  .............................vvv......................
  9  ..................#P..................................
 10  ..................#P..........E.......................
 11  ..................#P..........E.......................
 12  ..................#P..........E.......................
 13  ...................W.......................^^.........
 14  ...................W.........^^^...C.......##.........
 15  ...................W.........###.#####.DDD.##.K.......
 16  ...................W====.....###.#####.....##.........
 17  ...................W.......................##.........
 18  ...................WEEE....................##.........
 19  ...................W.......................##..K......
 20  ...................W.......................##.........
 21  ..............K............................##.........
 22  ..........K.......K.===....................##O..K.....
 23  ...........................................##.........
 24  .C..........O..............................##......C..
 25  ######.................PPPPP...........PPPP##....#####
 26  ######~~~~~~~~~~~~~~~~~#####~~~~~~~~~~~####~~~~~~#####
 27  ######~~~~~~~~~~~~~~~~~#####~~~~~~~~~~~####~~~~~~#####
```

- La prueba más completa del juego antes del Jefe Final: exige 3 teletransportes, 6 Cráneos Flotantes, Wavedash, Wall-Bounce, Caída Infinita y precisión bajo Orbes y Conductos.
- El último tramo culmina sobre la alfombra real con el **Checkpoint definitivo** que precede a la Sala 19 (Salón del Trono).

### 19 · Salón del Trono (Jefe)

**Jefe Final · 3 fases (hechizos por portales + Forma Verdadera)** · 40 × 22 tiles · origen 2D `(149, 204)` · entrada: izquierda, piso en fila 19 · salida: derecha, piso en fila 19 · ~150 s *(TAS 4.72 s, portales: 0, K: 0/2, boss: 0/5 golpes)*

**Exige:** Jefe Final: devolverle sus hechizos con portales (rompen su escudo), dash al aturdirse; 3 fases y Forma Verdadera

```text
     0         1         2         3         
     0123456789012345678901234567890123456789
  0  ########################################
  1  ########################################
  2  ##...............PPPPPP...............##
  3  ##....................................##
  4  ##....................................##
  5  #P....................................P#
  6  #P....................................P#
  7  #P............................V.......P#
  8  #P....................................P#
  9  #P.......K......========......K.......P#
 10  #P....................................P#
 11  #P..........O.........................P#
 12  ##=====..........................=====##
 13  ##....................................##
 14  ##.......=====............=====.......##
 15  ........................................
 16  ........................................
 17  ...................PP...................
 18  ......C............PP...................
 19  ###...###PPPP##############PPPP###...###
 20  ###~~~############################~~~###
 21  ###~~~############################~~~###
```

- Arena de `40×22` con fosos de lava en los bordes, pilar central y 6 superficies `P` (2 pisos, 2 muros, bóveda y pilar).
- El Villano siempre tiene **escudo** (tocarlo mata). Sus hechizos **cruzan los portales**: el que sale por un portal queda **devuelto** (dorado), lo persigue y le rompe el escudo.
- Con el escudo roto queda **aturdido** unos segundos cerca del piso: **dash** a través de él = golpe. Los cráneos `K` recargan el dash.
- **Fase 1 (2 golpes):** se teletransporta entre sus 5 puntos; orbes rastreadores (cébalos contra un portal en un muro o el pilar) y lluvia de meteoros (caen en un portal de piso).
- **Fase 2 (2 golpes):** furioso y más rápido, abanicos de saetas; se activa el Orbe Oscuro.
- **Fase 3 (3 golpes): Forma Verdadera.** Vuela en ocho, golpea el piso (ondas de choque que hay que saltar), ráfagas en círculo y lluvia; su escudo aguanta **dos** hechizos devueltos.
- Morir repite solo la fase en curso. Al caer se abre el portón oriental (`R:19`) hacia la Sala 20, donde espera la Hechicera.

### 20 · Cámara del Rescate

**Rescate + Meta Final (M)** · 26 × 18 tiles · origen 2D `(189, 200)` · entrada: izquierda, piso en fila 15 · salida: meta final (`M`) · ~12 s *(TAS 2.42 s, portales: 0, K: 0/0)*

**Exige:** Cierre triunfal: liberar a la Hechicera (H) y tocar el Corazón/Altar final (M)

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
  7  ........................##
  8  ...............=======..##
  9  ........................##
 10  ........................##
 11  ........................##
 12  ................H...M...##
 13  .............#############
 14  .........#################
 15  ##########################
 16  ##########################
 17  ##########################
```

- Sala de cierre dramático sin peligros letales tras derrotar al Villano en el Salón del Trono.
- La Hechicera (`H`) se muestra libre sobre el altar ceremonial junto a la meta final (`M`), completando *Purr-tales*.
