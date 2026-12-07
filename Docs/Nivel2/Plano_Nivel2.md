# Purr-tales · Nivel 2: La Torre — Plano (rediseño)

42 salas en 6 zonas más 6 caras B opcionales, todas verificadas en el simulador (física del gato, dash, wavedash,
hyperdash, wall bounce, portales, las piezas de la torre y los 12 elementos nuevos). Cada sala trae su mapa tile por
tile, sus entidades con parámetros y la ruta verificada: línea blanca; azul y naranja = portales; línea dorada
punteada = ruta técnica opcional; línea clara punteada = rayo que rebota en espejos.

![Plano general](Nivel2_Plano_General.png)

Camino principal verificado: 264 s de solución exacta. Metas de speedrun del nivel: **oro 356 s · plata 590 s**
(oro ≈ ruta más rápida verificada × 1.25; plata ≈ solución × 2).

## Elementos nuevos (valores del simulador, la especificación para Unity)

| Elemento | Tile / entidad | Cómo funciona |
| --- | --- | --- |
| Runa de Impulso | `( )` | piso; al pisarla la velocidad en su dirección sube a 16 u/s y se sostiene 0.45 s sin frenar (salvo que presiones al lado contrario) |
| Senda de Prisa | `k` | sólida solo si el gato va a ≥ 13 u/s en horizontal; encima no frena salvo que presiones al lado contrario |
| Velo de Prisa | `V` | sólido salvo que se cruce a ≥ 23 u/s (fling de portal, hyperdash, cañón, burbuja); el dash (22) rebota |
| Escarcha Lunar | `i` | piso sin fricción: aceleración ×0.25, frenado 3 u/s² sin input; conserva el hyperdash |
| Espejo Arcano | `/ \` | sólido; desvía el rayo de la pistola 90° alineado con la rejilla (hasta 4 rebotes) |
| Burbuja de Éter | `bubble` | atrapa 0.2 s, sale a 24 u/s sin gravedad 0.3 s en la dirección sostenida (8); recarga el dash; reaparece en 1.0 s |
| Cañón de Campana | `cannon` | dispara en el siguiente medio golpe (0.6 s, mínimo 0.12 s adentro) a 26 u/s sin gravedad 0.35 s; recarga el dash |
| Bloque de Eco | `echo` | sólido en riel; cada dash lo desliza 3 tiles a 18 u/s en la dirección del dash (si tiene componente > 0.3 en su riel) |
| Gong de Prisa + rejas rúnicas | `gong / Q` | golpearlo a ≥ 23 u/s abre las rejas Q durante 3.6 s (3 campanadas); si el gato está dentro al cerrarse, esperan |
| Llave de Bronce + cerradura | `key / K` | la llave se recoge a 1.1 tiles, sigue al gato (también por portales) y abre todas las K al tocarlas |
| Zona de Levedad | `lowgrav` | gravedad ×0.35 y caída máxima 8 u/s (el dash no cambia) |
| Campanillas Fugaces | `rush` | tocar la primera arranca el tiempo de la sala; todas a tiempo dan el premio, si no, se reinician (radio 0.6) |

## Tabla de salas

| Sala | Zona | Ritmo | Tipo | Tamaño | Exige | Gema | Checkpoints | Oro / plata | Antes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 Puente de los Estandartes | A | calentamiento | Agilidad | 32×14 | Calentamiento: salto, salto con subida y salto + dash sobre el foso grande |  | 0 | 3.0 / 8 s | 01 |
| 02 Rampa de Ladrillo Suelto | A | presentar | Agilidad | 28×16 | Primeras piedras que se desmoronan, con piso seguro abajo |  | 1 | 6.0 / 10 s | 02 |
| 03 Galería de Runas | A | presentar | Agilidad | 52×24 | Runa de Impulso y Senda de Prisa: correr a 16 u/s por la senda y saltar con impulso un foso de 13 |  | 1 | 5.5 / 9 s | nueva |
| 04 Foso de la Muralla | A | presionar | Agilidad | 34×14 | Cadena de piedras sueltas sobre el foso; después saltos cortos bajo un techo de pinchos | sí | 1 | 8.5 / 14 s | 03 |
| 05 Pasillo del Ventanal | A | presionar | Agilidad | 40×24 | Cruzar 20 tiles con la ráfaga a favor (salto + dash ↗ dentro del viento) y subir en el riel a una salida alta |  | 1 | 13.5 / 25 s | 04 |
| 06 Carrera del Portón | A | combinar | Híbrido | 50×24 | Runa → portal de pared → senda: la velocidad entra por un portal y sale por el otro |  | 1 | 7.5 / 12 s | nueva |
| 07 Patio del Portón | A | respiro | Híbrido | 30×16 | Superficie clara montada en una plataforma en riel, vista a través de las rejas | sí | 1 | 7.0 / 12 s | 05 |
| 08 Cámara del Éter | B | presentar | Descanso | 24×16 | Orbe de Éter: recarga el dash en el aire (salto + dash ↑ → orbe → dash ↗) |  | 1 | 7.0 / 11 s | 06 |
| 09 Nido de Burbujas | B | presentar | Agilidad | 30×26 | Burbuja de Éter: te atrapa, apuntas y sales disparado a 24 u/s (↑ y luego →) |  | 1 | 5.0 / 8 s | nueva |
| 10 Escalera Rota | B | presionar | Agilidad | 24×26 | Subir 20 tiles encadenando dash ↑ → orbe → dash ↗ entre escalones que se desmoronan |  | 1 | 7.5 / 12 s | 07 |
| 11 El Montacargas | B | presentar | Agilidad | 26×26 | Engrane elevador: saltar justo cuando frena para salir disparado hasta la cornisa |  | 1 | 5.0 / 9 s | 08 |
| 12 Sala de Pesas | B | respiro | Puzle | 26×22 | Contrapeso: decidir hasta dónde bajar una plataforma para que la otra quede a la altura justa | sí | 1 | 12.5 / 20 s | 09 |
| 13 Pozo de Aplastadores | B | presionar | Agilidad | 26×26 | Chimenea con muros de enredadera; dash bajo un aplastador y subirse a otro como elevador |  | 2 | 10.5 / 17 s | 10 |
| 14 Rellano | B | combinar | Híbrido | 30×30 | Portal vertical: caer al pozo y salir por la cima del pilar a toda velocidad; el engrane remata | sí | 1 | 7.0 / 11 s | 11 |
| 15 Tiro de Burbujas | B | combinar | Híbrido | 40×24 | Cadena sin piso: burbuja → portal → orbe → burbuja |  | 1 | 5.5 / 9 s | nueva |
| 16 Salón de Escarcha | C | presentar | Agilidad | 58×20 | Escuela del hyperdash: dash → en el piso + salto = 25 u/s; en la escarcha esa velocidad no se pierde |  | 1 | 5.5 / 10 s | nueva |
| 17 Galería de la Guardia | C | presentar | Agilidad | 34×14 | La Armadura: se salta por encima con techo alto; en el pasillo bajo solo queda derribarla por la espalda |  | 1 | 5.0 / 9 s | 12 |
| 18 Corredor de Péndulos | C | presionar | Agilidad | 44×14 | Sala larga al compás de la campana: péndulos y pinchos retráctiles |  | 2 | 12.5 / 20 s | 13 |
| 19 Armería | C | respiro | Puzle | 28×16 | Ver a través de la rejilla, abrir un portal en la cámara sellada y derribar a la armadura de guardia por la espalda | sí | 1 | 7.5 / 13 s | 14 |
| 20 Sala de Ballestas | C | presentar | Híbrido | 24×22 | Los virotes se clavan en los tablones y quedan 2 s como escalones; subir esquivando los que vienen |  | 1 | 9.0 / 15 s | 15 |
| 21 Molino de Sierras | C | presionar | Agilidad | 36×16 | Doble timing: subirse a plataformas en riel y saltar las sierras que cruzan su camino |  | 1 | 15.0 / 24 s | 16 |
| 22 Pasarela del Centinela | C | combinar | Híbrido | 60×18 | Cadena de dashes por la espalda de cuatro centinelas, llave de bronce y hyperdash sobre la escarcha |  | 2 | 6.5 / 10 s | nueva |
| 23 Salón del Brasero | C | combinar | Híbrido | 34×18 | Flamas al compás, armadura en el salón y dash redirigido por portal hacia arriba | sí | 2 | 19.0 / 31 s | 17 |
| 24 El Reloj | D | presentar | Puzle | 30×16 | Bloques de campana: cada dash alterna cuáles son sólidos (azules o naranjas) |  | 1 | 6.5 / 11 s | 18 |
| 25 Galería de Espejos | D | presentar | Puzle | 46×34 | Espejo Arcano (el rayo da vuelta a la esquina) y Bloque de Eco (cada dash ↑ sube el ascensor 3 tiles) |  | 2 | 10.5 / 17 s | nueva |
| 26 Foso Infinito | D | presionar | Puzle | 30×26 | El cañón infinito: caer en bucle entre el techo y el fondo, y en plena caída mover la salida a una pared alta | sí | 1 | 6.0 / 10 s | 19 |
| 27 Engranes del Reloj | D | combinar | Híbrido | 30×22 | La salida del portal va montada en un elevador rápido: entrar mientras sube suma su impulso |  | 1 | 8.5 / 14 s | 20 |
| 28 Barrera Arcana | D | respiro | Puzle | 40×16 | Dos pares de portales separados por una barrera que los borra |  | 2 | 5.5 / 10 s | 21 |
| 29 Puente Arcano | D | combinar | Híbrido | 50×30 | Fling horizontal: caer 22 tiles a un portal y salir de lado a 24 u/s, cruzar el Velo de Prisa y rematar con dash |  | 1 | 5.5 / 11 s | nueva |
| 30 El Péndulo Mayor | D | presionar | Híbrido | 30×24 | Abrir el par de portales antes de que se caiga tu piso, con el péndulo cortando la salida |  | 1 | 8.0 / 13 s | 22 |
| 31 Salida del Reloj | D | combinar | Híbrido | 40×28 | Bloques de campana sobre pinchos y doble dash: portal que redirige ↑, orbe y dash ↗ que vuelve a cambiar los bloques |  | 2 | 10.0 / 16 s | 23 |
| 32 Las Almenas | E | presentar | Agilidad | 40×19 | Wall bounce: pegado al muro, dash ↑ + salto sale disparado hacia arriba y DEVUELVE el dash |  | 1 | 14.0 / 22 s | 24 |
| 33 Ventanal del Norte | E | presionar | Agilidad | 32×24 | Corriente ascendente y ráfagas en contra; cruzar en la calma y rematar con wall bounce | sí | 1 | 15.5 / 25 s | 25 |
| 34 Cámara Ingrávida | E | presentar | Agilidad | 46×26 | Zona de Levedad (gravedad × 0.35) y Cañón de Campana (dispara en el medio golpe a 26 u/s) |  | 2 | 8.5 / 14 s | nueva |
| 35 Escalera de Virotes | E | presionar | Híbrido | 24×26 | Subir solo por virotes clavados y rematar con wall bounce en la enredadera de arriba |  | 1 | 10.0 / 16 s | 26 |
| 36 Braseros del Viento | E | presionar | Agilidad | 26×34 | Subida a resortes (+ dash) cruzando flamas horizontales y una ráfaga en contra |  | 1 | 11.0 / 18 s | 27 |
| 37 El Tiro Recto | E | combinar | Híbrido | 26×26 | Portal + wall bounce: salir disparado hacia arriba pegado a la enredadera y rebotar para rematar | sí | 1 | 5.5 / 9 s | 28 |
| 38 Campanario I | F | combinar | Híbrido largo | 50×26 | Síntesis I: piedra suelta, engrane elevador, caída al portal y tiro horizontal rematado con dash |  | 2 | 8.5 / 14 s | 29 |
| 39 El Gong Mayor | F | combinar | Híbrido | 48×28 | Gong de Prisa: golpearlo a 23 u/s o más abre las rejas rúnicas 3 campanadas; fling de portal y cañón |  | 1 | 6.5 / 10 s | nueva |
| 40 Campanario II | F | combinar | Híbrido largo | 40×26 | Síntesis II: armadura bajo el péndulo, bloques de campana y dash redirigido con el orden correcto de campanadas | sí | 2 | 11.0 / 18 s | 30 |
| 41 La Niebla Maldita | F | persecución | Persecución | 28×40 | Persecución vertical: la Niebla Maldita sube desde abajo; piedras sueltas y orbes dobles hasta la cima |  | 2 | 8.5 / 14 s | 31 |
| 42 Azotea de la Torre | F | respiro | Descanso | 32×14 | Llegada: cielo estrellado, la Hechicera y el adelanto del villano de la Fortaleza |  | 1 | 5.0 / 9 s | 32 |

### Caras B

| Sala | Zona | Se entra desde | Exige | Oro / plata |
| --- | --- | --- | --- | --- |
| AB Carrera de Campanillas | A | sala 06 | Seis campanillas fugaces sobre tres sendas de prisa: 2.6 s desde la primera, sin frenar nunca | 6.0 / 10 s |
| BB Chimenea del Éter | B | sala 15 | Chimenea de 30 tiles con paredes de pinchos: dos burbujas, un orbe doble y cuatro campanillas en 2.2 s | 5.5 / 9 s |
| CB Pista de Escarcha | C | sala 22 | Hyperdash sin perder la velocidad: escarcha, salto a 25 u/s y un centinela derribado en pleno vuelo | 7.0 / 11 s |
| DB El Reloj Roto | D | sala 31 | Periscopio de espejos, bloque de campana y superficie de campana: un portal con 1.2 s de vida | 6.0 / 10 s |
| EB Ojo del Huracán | E | sala 37 | Cañón ↑ a la levedad y vuelo largo contra las ráfagas sobre 26 tiles de pinchos | 10.0 / 16 s |
| FB Huida por el Campanario | F | sala 41 | Persecución: la niebla sube y el portal es la única salida; el cañón hace sonar el gong que abre las rejas | 8.0 / 13 s |

## Leyenda

```text
LEYENDA (1 carácter = 1 tile de 16 px = 1 unidad). Filas de arriba hacia abajo (fila 0 = techo).
  #  piedra de la torre (Ground)        W  muro de enredadera (Wall: wall slide, wall jump y wall bounce)
  P  superficie clara (PortalSurface)   p  superficie de campana (portal solo mientras suena)
  =  andamio de un sentido              H  rejas (el gato no pasa, el rayo de la pistola sí)
  ^ v < >  pinchos de hierro (hitbox de medio tile del lado de la base)
  r t  pinchos retráctiles (r fuera en el golpe de campana, t en el contragolpe; 0.6 s cada uno)
  X  piedra que se desmorona (0.5 s de temblor, vuelve a los 2.5 s)
  u n  bloques de campana azul / naranja (cada dash alterna cuál es sólido; al entrar, azul sólido)
  g j  plataformas fantasma (g en la campanada, j en la siguiente)
  Z  barrera arcana (cruzarla borra los portales)      D  tablones: ahí se clavan los virotes
  { }  ballesta que dispara a la izquierda / derecha    Y  resorte
  ( )  runa de impulso ← / → (16 u/s)                   k  senda de prisa (sólida a >= 10 u/s en horizontal)
  V  velo de prisa (se cruza a >= 23 u/s)               i  escarcha lunar (piso sin fricción)
  / \  espejo arcano (endereza el rayo 90°)            Q  rejas rúnicas (las abre el gong de prisa 3.6 s)
  K  cerradura de bronce (la abre la llave)
  o  orbe de éter   O  orbe doble   G  gema (en caras B: cascabel)   C  checkpoint   M  meta   .  aire
Las piezas con recorrido van en la lista de entidades de cada sala con sus parámetros (columna, fila desde arriba):
riel, engrane, aplastador, contrapeso, péndulo, sierra, flama, viento, armadura, niebla, ballesta, burbuja, cañón,
bloque de eco, gong, llave, zona de levedad y campanillas fugaces.
Entrada/salida: (lado, fila del piso que se pisa). El constructor cierra los bordes de la sala salvo esos huecos.
```

## Zona A · Vestíbulo de Estandartes (Velocidad básica: runas, senda de prisa y portales en carrera)

![Zona A](Nivel2_Zona_A.png)

### 01 · Puente de los Estandartes

**Agilidad** · calentamiento · 32 × 14 tiles · entra por la izquierda (piso en la fila 11), sale por la derecha (fila 8) · ~12 s la primera vez

*Antes: sala 01 del plano de 32.*

**Exige:** Calentamiento: salto, salto con subida y salto + dash sobre el foso grande

![Sala 01](salas/sala_01.png)

```text
    0         1         2         3 
    01234567890123456789012345678901
 0  ################################
 1  ################################
 2  ..............###...............
 3  ..............###...............
 4  ..............###...............
 5  ..............###...............
 6  ..............vvv...............
 7  ................................
 8  .............................###
 9  .................####........###
10  .@...............####........###
11  ######....####...####........###
12  ######....####...####........###
13  ######^^^^####^^^####^^^^^^^^###
```

- Recordatorio rápido de lo que ya se sabe: foso de 4, foso de 3 con subida de 2 bajo una almena con pinchos
- (el salto completo pega en ella: hay que salir del borde y no antes) y foso de 8 que exige salto + dash.
- Banderas en las almenas: el viento todavía no sopla, solo adorna.

Verificada en el simulador: 3.2 s, 0 teletransportes, gemas 0/0. Metas: oro 3.0 s, plata 8 s.

**Ruta técnica (opcional, línea dorada):** dos hyperdash: del puente de entrada al tercer tramo y sobre el foso grande — 1.8 s.

### 02 · Rampa de Ladrillo Suelto

**Agilidad** · presentar · 28 × 16 tiles · entra por la izquierda (piso en la fila 13), sale por la derecha (fila 5) · ~12 s la primera vez

*Antes: sala 02 del plano de 32.*

**Exige:** Primeras piedras que se desmoronan, con piso seguro abajo

**Pieza nueva:** Piedra que se desmorona

![Sala 02](salas/sala_02.png)

```text
    0         1         2       
    0123456789012345678901234567
 0  ############################
 1  ############################
 2  ............................
 3  ............................
 4  ............................
 5  ......................######
 6  ......................######
 7  ...............XXX....######
 8  ......................######
 9  ..........XXX.........######
10  ......................######
11  .....XXX..............######
12  .C....................######
13  ############################
14  ############################
15  ############################
```

- Tres escalones de piedra suelta (X): al pisarlos tiemblan 0.5 s y caen; vuelven a los 2.5 s.
- Caer no mata: el piso de la sala ataja. Se aprende a no detenerse sobre la piedra suelta.

Verificada en el simulador: 4.3 s, 0 teletransportes, gemas 0/0. Metas: oro 6.0 s, plata 10 s.

### 03 · Galería de Runas

**Agilidad** · presentar · 52 × 24 tiles · entra por la izquierda (piso en la fila 12), sale por la derecha (fila 12) · ~12 s la primera vez

*Sala nueva del rediseño.*

**Exige:** Runa de Impulso y Senda de Prisa: correr a 16 u/s por la senda y saltar con impulso un foso de 13

**Pieza nueva:** Runa de Impulso, Senda de Prisa

![Sala 03](salas/sala_03.png)

```text
    0         1         2         3         4         5 
    0123456789012345678901234567890123456789012345678901
 0  ####################################################
 1  ####################################################
 2  ..........##################........................
 3  ..........##################........................
 4  ..........##################........................
 5  ..........##################........................
 6  ..........##################........................
 7  ..........##################........................
 8  ..........##################........................
 9  ..........##################........................
10  ....................................................
11  .C..................................................
12  ######))))kkkkkkkkkkkkkkkkkk##)))).............#####
13  ##########..................######.............#####
14  ############................########...........#####
15  ############................########...........#####
16  ##############..............##########.........#####
17  ##############..............##########.........#####
18  ################............############.......#####
19  ################............############.......#####
20  ##################..........##############.....#####
21  ##################..........##############.....#####
22  ####################################################
23  ####################################################
```

- Sala sin muerte: caer deja en el fondo y una escalera regresa a la repisa.
- La runa deja al gato a 16 u/s; la senda solo sostiene a quien va a 10 u/s o más y encima no frena (salvo que presiones ←).
- El techo bajo de la galería impide cruzar saltando: solo la senda lleva al pilar (18 tiles).
- Segunda runa en el pilar: el salto con 16 u/s + dash cruza el foso de 13 tiles; el salto + dash normal llega a 11.6.

Verificada en el simulador: 3.8 s, 0 teletransportes, gemas 0/0. Metas: oro 5.5 s, plata 9 s.

### 04 · Foso de la Muralla

**Agilidad** · presionar · 34 × 14 tiles · entra por la izquierda (piso en la fila 10), sale por la derecha (fila 10) · ~18 s la primera vez

*Antes: sala 03 del plano de 32.*

**Exige:** Cadena de piedras sueltas sobre el foso; después saltos cortos bajo un techo de pinchos

![Sala 04](salas/sala_04.png)

```text
    0         1         2         3   
    0123456789012345678901234567890123
 0  ##################################
 1  ##################################
 2  .......................###########
 3  .......................###########
 4  .......................###########
 5  ............G..........###########
 6  .......................vvvvvvvv...
 7  ..................................
 8  ..................................
 9  .C..........XX......###...........
10  #####..XXX......XX..###..XX.XX.###
11  #####...............###........###
12  #####...............###........###
13  #####^^^^^^^^^^^^^^^###^^^^^^^^###
```

- Primera mitad: tres tramos de piedra suelta sobre el vacío; no hay tiempo de pararse.
- Segunda mitad: techo de pinchos a 3.5 tiles del piso: el salto completo mata, hay que soltar el botón.
- GEMA secreta arriba del segundo tramo: salto + dash ↑ para tomarla y caer en el tercer tramo antes de que se desmorone.

Verificada en el simulador: 6.4 s, 0 teletransportes, gemas 1/1. Metas: oro 8.5 s, plata 14 s.

### 05 · Pasillo del Ventanal

**Agilidad** · presionar · 40 × 24 tiles · entra por la izquierda (piso en la fila 21), sale por la derecha (fila 5) · ~20 s la primera vez

*Antes: sala 04 del plano de 32.*

**Exige:** Cruzar 20 tiles con la ráfaga a favor (salto + dash ↗ dentro del viento) y subir en el riel a una salida alta

**Pieza nueva:** Ráfaga de viento, Plataforma en riel

![Sala 05](salas/sala_05.png)

```text
    0         1         2         3         
    0123456789012345678901234567890123456789
 0  ########################################
 1  ########################################
 2  ........................................
 3  ........................................
 4  ........................................
 5  .....................................###
 6  .....................................###
 7  .....................................###
 8  .....................................###
 9  .....................................###
10  .....................................###
11  .....................................###
12  .....................................###
13  .....................................###
14  .....................................###
15  .....................................###
16  .....................................###
17  ......###....................#####...###
18  ......###....................#####...###
19  ....#####....................#####...###
20  .C..#####....................#####...###
21  #########....................#####...###
22  #########....................#####...###
23  #########^^^^^^^^^^^^^^^^^^^^#####^^^###
```

Entidades: viento → en (9,2)-(28,18), 1.6 s de cada 2.4 s (desfase 0.0); riel (34,17) → (34,4) ancho 2 a 4.0 u/s

- Por los ventanales rotos entra viento hacia la derecha 1.6 s de cada 2.4 s (las banderas avisan).
- El foso mide 20 tiles y mata: sin la ráfaga no llega ni el salto + dash, ni el hyperdash, ni wavedash + dash.
- Con la ráfaga: salir del borde de la torreta B al empezar el viento y dash ↗ (cualquier momento entre 0.1 y 0.5 s).
- La salida está 12 tiles arriba de la torreta C (el salto + dash más alto llega a 9): hay que subir en el riel.
- Saltar del riel mientras sube suma su impulso: es la ruta rápida.

Verificada en el simulador: 11.6 s, 0 teletransportes, gemas 0/0. Metas: oro 13.5 s, plata 25 s.

**Ruta técnica (opcional, línea dorada):** hyperdash dentro de la ráfaga y salto desde el riel a media subida (hereda su impulso) + dash ↗ a la salida — 10.2 s.

### 06 · Carrera del Portón

**Híbrido** · combinar · 50 × 24 tiles · entra por la izquierda (piso en la fila 20), sale por la derecha (fila 10) · ~14 s la primera vez

*Sala nueva del rediseño.*

**Exige:** Runa → portal de pared → senda: la velocidad entra por un portal y sale por el otro

![Sala 06](salas/sala_06.png)

```text
    0         1         2         3         4         
    01234567890123456789012345678901234567890123456789
 0  ##################################################
 1  ##################################################
 2  ..................................................
 3  ..................................................
 4  ..................................................
 5  ..................................................
 6  ..................................................
 7  ..###.............................................
 8  ..##P.............................................
 9  ..##P.............................................
10  .....kkkkkkkkkkkkkkkkkkkkkkkkk....################
11  ..................................################
12  .................#................################
13  .................#................################
14  .................#................################
15  .................#................################
16  .................#................################
17  .................#................################
18  .................P................################
19  .C...............P................################
20  ##########)))))))#................################
21  ##################................################
22  ##################................################
23  ##################^^^^^^^^^^^^^^^^################
```

- Azul en la cara clara del portón, naranja en la atalaya de arriba (la senda deja pasar el rayo).
- Se corre por la runa (16 u/s) hacia el portón: el portal escupe al gato hacia la derecha, arriba, a la misma
- velocidad, justo sobre la senda de prisa. Sosteniendo → la senda no frena y lleva hasta la salida.
- La salida queda 10 tiles sobre el patio: sin portales no hay forma de subir. Al final de la senda, un salto
- corto sobre un foso de 4 (con la velocidad intacta llega sobrado).

Verificada en el simulador: 5.2 s, 1 teletransportes, gemas 0/0. Metas: oro 7.5 s, plata 12 s.

### 07 · Patio del Portón

**Híbrido** · respiro · 30 × 16 tiles · entra por la izquierda (piso en la fila 9), sale por la derecha (fila 5) · ~20 s la primera vez

*Antes: sala 05 del plano de 32.*

**Exige:** Superficie clara montada en una plataforma en riel, vista a través de las rejas

**Pieza nueva:** Rejas, Superficie clara móvil

![Sala 07](salas/sala_07.png)

```text
    0         1         2         
    012345678901234567890123456789
 0  ##############################
 1  ##############################
 2  .............H................
 3  .............H................
 4  .............H................
 5  .............H...........#####
 6  .............H.......G...#####
 7  .............H.......##..#####
 8  .C...........H...........#####
 9  ######PPP####H...........#####
10  ##############...........#####
11  ##############...........#####
12  ##############...........#####
13  ##############...........#####
14  ##############...........#####
15  ##############^^^^^^^^^^^#####
```

Entidades: riel (15,13) → (15,6) ancho 4 a 3.0 u/s con superficie clara up

- Las rejas cierran el patio: el gato no pasa, pero el rayo sí.
- Detrás sube y baja una plataforma con superficie clara arriba: cuando va baja se le puede disparar desde el patio.
- Portal azul en el piso claro del patio y naranja en la plataforma: el portal viaja con ella.
- Al pisar el azul sales hacia arriba desde la plataforma; hay que caer a un lado del portal (si no, te regresa al patio) y la plataforma te sube a la salida.
- GEMA en la cornisa del medio, de paso entre la plataforma y la salida.

Verificada en el simulador: 5.1 s, 1 teletransportes, gemas 1/1. Metas: oro 7.0 s, plata 12 s.

## Zona B · Escalera Rota (Orbes, burbujas y engranes: subir sin tocar el piso)

![Zona B](Nivel2_Zona_B.png)

### 08 · Cámara del Éter

**Descanso** · presentar · 24 × 16 tiles · entra por la izquierda (piso en la fila 13), sale por la derecha (fila 3) · ~15 s la primera vez

*Antes: sala 06 del plano de 32.*

**Exige:** Orbe de Éter: recarga el dash en el aire (salto + dash ↑ → orbe → dash ↗)

**Pieza nueva:** Orbe de Éter

![Sala 08](salas/sala_08.png)

```text
    0         1         2   
    012345678901234567890123
 0  ########################
 1  ########################
 2  ........................
 3  ...............#########
 4  ...............#########
 5  ...............#########
 6  ............o..#########
 7  ...............#########
 8  ...............#########
 9  ...............#########
10  .....o.........#########
11  ...............#########
12  .C.............#########
13  ########################
14  ########################
15  ########################
```

- Sala de respiro: nada mata. El primer orbe flota bajo, para ver que tocarlo devuelve el dash (el gato brilla).
- El bloque de salida mide 10 tiles: el salto + dash ↑ solo sube 9. Atravesar el segundo orbe durante el dash ↑
- devuelve el dash y un dash ↗ deja arriba. Los orbes reaparecen a los 2.5 s.

Verificada en el simulador: 4.9 s, 0 teletransportes, gemas 0/0. Metas: oro 7.0 s, plata 11 s.

### 09 · Nido de Burbujas

**Agilidad** · presentar · 30 × 26 tiles · entra por la izquierda (piso en la fila 23), sale por la derecha (fila 9) · ~10 s la primera vez

*Sala nueva del rediseño.*

**Exige:** Burbuja de Éter: te atrapa, apuntas y sales disparado a 24 u/s (↑ y luego →)

**Pieza nueva:** Burbuja de Éter

![Sala 09](salas/sala_09.png)

```text
    0         1         2         
    012345678901234567890123456789
 0  ##############################
 1  ##############################
 2  ##############################
 3  ##############################
 4  ##############################
 5  ##############################
 6  ..............................
 7  ..............................
 8  ..............................
 9  ..............################
10  ..............################
11  ..............################
12  ..............################
13  ..............################
14  ..............################
15  ..............################
16  ..............################
17  ..............################
18  ..............################
19  ..............################
20  ..............################
21  ..............################
22  .C............################
23  ##############################
24  ##############################
25  ##############################
```

Entidades: burbuja de éter en (5,21); burbuja de éter en (5,7)

- Sala sin muerte. La primera burbuja flota a ras del piso: un salto corto y te atrapa 0.2 s.
- Mientras estás adentro, la dirección que sostengas es la del disparo (8 direcciones); sale a 24 u/s sin gravedad
- durante 0.3 s y conserva la velocidad. ↑ lleva a la segunda burbuja; desde ahí → cruza sobre la cornisa.
- La cornisa está 14 tiles sobre el piso: ni el salto + dash ↑ (9) alcanza. Las burbujas reaparecen en 1 s.

Verificada en el simulador: 3.4 s, 0 teletransportes, gemas 0/0. Metas: oro 5.0 s, plata 8 s.

### 10 · Escalera Rota

**Agilidad** · presionar · 24 × 26 tiles · entra por la izquierda (piso en la fila 23), sale por la derecha (fila 3) · ~20 s la primera vez

*Antes: sala 07 del plano de 32.*

**Exige:** Subir 20 tiles encadenando dash ↑ → orbe → dash ↗ entre escalones que se desmoronan

![Sala 10](salas/sala_10.png)

```text
    0         1         2   
    012345678901234567890123
 0  ########################
 1  ########################
 2  ........................
 3  ....................####
 4  ....................####
 5  ....................####
 6  ....................####
 7  ..............o..#######
 8  ....................####
 9  ....................####
10  ....................####
11  ....................####
12  ....................####
13  ...........XXX......####
14  ....................####
15  .......o............####
16  ....................####
17  ....................####
18  ....................####
19  ....................####
20  ....................####
21  ....XXX.............####
22  .C.....^^^^^^^^^^^^^####
23  ########################
24  ########################
25  ########################
```

- Escalón suelto, orbe, escalón suelto, orbe y descanso firme; de ahí salto + dash ↗ a la cornisa.
- Cada orbe está donde termina el dash anterior: el ritmo es salto, dash, orbe, dash.
- Caer devuelve al fondo (pinchos en el centro): la subida es corta pero no perdona.

Verificada en el simulador: 5.3 s, 0 teletransportes, gemas 0/0. Metas: oro 7.5 s, plata 12 s.

### 11 · El Montacargas

**Agilidad** · presentar · 26 × 26 tiles · entra por la izquierda (piso en la fila 23), sale por la derecha (fila 5) · ~12 s la primera vez

*Antes: sala 08 del plano de 32.*

**Exige:** Engrane elevador: saltar justo cuando frena para salir disparado hasta la cornisa

**Pieza nueva:** Engrane elevador

![Sala 11](salas/sala_11.png)

```text
    0         1         2     
    01234567890123456789012345
 0  ##########################
 1  ##########################
 2  ..........................
 3  ..........................
 4  ..........................
 5  ...........###############
 6  ...........###############
 7  ...........###############
 8  ...........###############
 9  ...........###############
10  ...........###############
11  ...........###############
12  ...........###############
13  ...........###############
14  ...........###############
15  ...........###############
16  ...........###############
17  ...........###############
18  ...........###############
19  ...........###############
20  ...........###############
21  ...........###############
22  .C.........###############
23  #######...################
24  ##########################
25  ##########################
```

Entidades: engrane (7,23) → (7,15) ancho 3

- El engrane descansa a ras de piso; al pisarlo sale disparado 8 tiles hacia arriba (20 u/s) y frena en seco.
- Saltar mientras sube (o justo al frenar) suma su impulso: el salto llega 11 tiles. Quieto arriba, el salto + dash
- solo sube 9 y no alcanza la cornisa (10 tiles). El engrane regresa despacio para reintentar.

Verificada en el simulador: 3.5 s, 0 teletransportes, gemas 0/0. Metas: oro 5.0 s, plata 9 s.

### 12 · Sala de Pesas

**Puzle** · respiro · 26 × 22 tiles · entra por la izquierda (piso en la fila 19), sale por la derecha (fila 5) · ~30 s la primera vez

*Antes: sala 09 del plano de 32.*

**Exige:** Contrapeso: decidir hasta dónde bajar una plataforma para que la otra quede a la altura justa

**Pieza nueva:** Contrapeso, Resorte

![Sala 12](salas/sala_12.png)

```text
    0         1         2     
    01234567890123456789012345
 0  ##########################
 1  ##########################
 2  ..........................
 3  .....G....................
 4  ..........................
 5  ......................####
 6  ......................####
 7  ...W..................####
 8  ...W..................####
 9  ...W..................####
10  ...W..................####
11  ...W..................####
12  ...W..................####
13  ...W..................####
14  ...W..................####
15  ...W..................####
16  ...W..................####
17  ...W..................####
18  .C.W..........Y.......####
19  ##########################
20  ##########################
21  ##########################
```

Entidades: contrapeso A(4,6) B(18,16) recorrido 12

- Dos plataformas colgadas de la misma cadena: la que pisas baja (4 u/s) y la otra sube. Se quedan donde las dejas.
- Al entrar, la izquierda está arriba y la derecha abajo. Se trepa el muro de enredadera y se salta a la izquierda (GEMA encima).
- Bajarla toda deja la derecha demasiado alta; hay que saltar a medio camino para dejarla a media altura.
- Desde el piso, el resorte + dash ↗ llega a la plataforma derecha, y de ella un salto + dash a la salida.
- Si se baja de más: R reinicia la sala y las pesas vuelven a su lugar.

Verificada en el simulador: 9.4 s, 0 teletransportes, gemas 1/1. Metas: oro 12.5 s, plata 20 s.

### 13 · Pozo de Aplastadores

**Agilidad** · presionar · 26 × 26 tiles · entra por la izquierda (piso en la fila 23), sale por la derecha (fila 5) · ~25 s la primera vez

*Antes: sala 10 del plano de 32.*

**Exige:** Chimenea con muros de enredadera; dash bajo un aplastador y subirse a otro como elevador

**Pieza nueva:** Aplastador

![Sala 13](salas/sala_13.png)

```text
    0         1         2     
    01234567890123456789012345
 0  ##########################
 1  ##########################
 2  ####################......
 3  ####################......
 4  ####################......
 5  ###########............###
 6  ###########............###
 7  ###########............###
 8  ###########............###
 9  ###########............###
10  .......................###
11  ............C..........###
12  .....W....W###############
13  .....W....W###############
14  .....W....W###############
15  .....W....W###############
16  .....W....W###############
17  .....W....W###############
18  .....W....W###############
19  .....W....W###############
20  .....W....W###############
21  .....W....W###############
22  .C.........###############
23  ##########################
24  ##########################
25  ##########################
```

Entidades: aplastador en (14,7) de 3x2; aplastador en (20,5) de 3x2

- Chimenea de 4 tiles entre dos muros W hasta el pasillo de arriba (checkpoint a media sala).
- En el pasillo, el primer aplastador cae en cuanto pasas por debajo: corriendo no da tiempo, con dash sí.
- El segundo aplastador es el elevador: se le hace caer, se espera a que toque el piso, se sube encima
- y al regresar a su lugar deja al gato en la salida.

Verificada en el simulador: 7.9 s, 0 teletransportes, gemas 0/0. Metas: oro 10.5 s, plata 17 s.

### 14 · Rellano

**Híbrido** · combinar · 30 × 30 tiles · entra por la izquierda (piso en la fila 20), sale por la derecha (fila 3) · ~22 s la primera vez

*Antes: sala 11 del plano de 32.*

**Exige:** Portal vertical: caer al pozo y salir por la cima del pilar a toda velocidad; el engrane remata

![Sala 14](salas/sala_14.png)

```text
    0         1         2         
    012345678901234567890123456789
 0  ##############################
 1  ##############################
 2  ..............................
 3  ...........................###
 4  ...........................###
 5  ...........................###
 6  ...........................###
 7  ...........................###
 8  ...........................###
 9  ...........................###
10  ...........................###
11  ...........................###
12  ...........................###
13  ...........................###
14  ...........................###
15  ..................######...###
16  ..................######...###
17  ...........................###
18  ............G..............###
19  .C.........................###
20  #####......................###
21  #####......................###
22  #####......................###
23  #####......................###
24  #####......................###
25  #####......................###
26  #####.........PP...........###
27  #####.........##...........###
28  ######PPPP######...........###
29  ################^^^^^^^^^^^###
```

Entidades: engrane (24,15) → (24,3) ancho 3

- Naranja en la cima clara del pilar desde la repisa; el piso claro del pozo no se ve desde arriba: se salta
- al pozo y se dispara el azul en plena caída.
- La caída de 8 tiles llega al portal a 24 u/s: sale por el pilar y sube ~9.5 tiles; con el dash ↗ alcanza el
- rellano (11 sobre el pilar). Sin el portal no hay forma: ni la repisa ni el pozo llegan al rellano.
- El engrane del rellano sube 12 tiles hasta la salida: el salto + dash no llega.
- GEMA en el aire, a la izquierda del vuelo: tomarla y regresar al rellano con el dash ↗.

Verificada en el simulador: 4.9 s, 1 teletransportes, gemas 1/1. Metas: oro 7.0 s, plata 11 s.

### 15 · Tiro de Burbujas

**Híbrido** · combinar · 40 × 24 tiles · entra por la izquierda (piso en la fila 16), sale por la derecha (fila 5) · ~16 s la primera vez

*Sala nueva del rediseño.*

**Exige:** Cadena sin piso: burbuja → portal → orbe → burbuja

![Sala 15](salas/sala_15.png)

```text
    0         1         2         3         
    0123456789012345678901234567890123456789
 0  ########################################
 1  ########################################
 2  ....................#...................
 3  ....................#...................
 4  ....................#...................
 5  ....................#................###
 6  ....................#................###
 7  ....................#.........o......###
 8  ....................#................###
 9  ....................#................###
10  ....................#................###
11  ....................#................###
12  ....................P................###
13  ....................P................###
14  ....................P................###
15  .C..................P................###
16  ######..............H................###
17  ######..............H................###
18  ######..............H.....PPP........###
19  ######..............H.....###........###
20  ######..............H.....###........###
21  ######..............H.....###........###
22  ######..............H.....###........###
23  ######^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^###
```

Entidades: burbuja de éter en (12,14); burbuja de éter en (34,7)

- Desde la repisa se ve todo: azul en la cara clara del muro y naranja en la cima del pilar, entre las rejas.
- La primera burbuja dispara → a 24 u/s directo al portal azul: el gato sale por el pilar hacia arriba a la misma
- velocidad. En lo alto, dash → por el orbe (recarga) y otro dash → a la segunda burbuja, que lanza ↗ a la salida.
- El muro llega del techo a las rejas: la única puerta es el portal. Nada de esto toca el piso.

Verificada en el simulador: 3.9 s, 1 teletransportes, gemas 0/0. Metas: oro 5.5 s, plata 9 s.

## Zona C · Galerías de Guardia (Ritmo, armaduras, llave y la escuela del hyperdash)

![Zona C](Nivel2_Zona_C.png)

### 16 · Salón de Escarcha

**Agilidad** · presentar · 58 × 20 tiles · entra por la izquierda (piso en la fila 8), sale por la derecha (fila 8) · ~14 s la primera vez

*Sala nueva del rediseño.*

**Exige:** Escuela del hyperdash: dash → en el piso + salto = 25 u/s; en la escarcha esa velocidad no se pierde

**Pieza nueva:** Escarcha Lunar, Hyperdash (enseñado)

![Sala 16](salas/sala_16.png)

```text
    0         1         2         3         4         5       
    0123456789012345678901234567890123456789012345678901234567
 0  ##########################################################
 1  ##########################################################
 2  ..........................................................
 3  ..........................................................
 4  ..........................................................
 5  ..........................................................
 6  ..........................................................
 7  .C........................................................
 8  ###iiiiiiiiii...............iiiiiiii..............########
 9  #############...............########..............########
10  ###############.............########..............########
11  ###############.............########..............########
12  #################...........##########............########
13  #################...........##########............########
14  ###################.........############..........########
15  ###################.........############..........########
16  #####################.......##############........########
17  #####################.......##############........########
18  ##########################################################
19  ##########################################################
```

- Sala sin muerte: el fondo está 10 tiles abajo y una escalera regresa. Aviso en pantalla la primera vez:
- «DASH → EN EL PISO Y SALTA: HYPERDASH».
- Foso 1 (15 tiles): el salto + dash normal llega a 11.6; el hyperdash (dash → pegado al piso y salto al instante)
- sale a 25 u/s y cruza. Foso 2 (14 tiles): la escarcha del descanso conserva los 25 u/s mientras sostengas →,
- y un salto normal con esa velocidad cruza. Frenar o soltar la dirección en la escarcha y ya no alcanza.

Verificada en el simulador: 4.0 s, 0 teletransportes, gemas 0/0. Metas: oro 5.5 s, plata 10 s.

### 17 · Galería de la Guardia

**Agilidad** · presentar · 34 × 14 tiles · entra por la izquierda (piso en la fila 11), sale por la derecha (fila 11) · ~18 s la primera vez

*Antes: sala 12 del plano de 32.*

**Exige:** La Armadura: se salta por encima con techo alto; en el pasillo bajo solo queda derribarla por la espalda

**Pieza nueva:** Armadura

![Sala 17](salas/sala_17.png)

```text
    0         1         2         3   
    0123456789012345678901234567890123
 0  ##################################
 1  ##################################
 2  ..............##############......
 3  ..............##############......
 4  ..............##############......
 5  ..............##############......
 6  ..............##############......
 7  ..............##############......
 8  ..............##############......
 9  ..................................
10  .C................................
11  ##################################
12  ##################################
13  ##################################
```

Entidades: armadura patrullando columnas 5-11; armadura patrullando columnas 15-26

- Primera armadura en un salón de techo alto: tocarla de frente o por arriba mata, pero se puede saltar por encima.
- Aviso de primer encuentro: DASH POR LA ESPALDA: LA DERRIBAS Y RECUPERAS EL DASH.
- La segunda patrulla un pasillo de 2 tiles de alto: no se puede saltar. Se espera a que dé la vuelta,
- se la sigue y se le hace dash por la espalda antes de que llegue al final y gire (0.4 s de aviso).

Verificada en el simulador: 3.6 s, 0 teletransportes, gemas 0/0. Metas: oro 5.0 s, plata 9 s.

### 18 · Corredor de Péndulos

**Agilidad** · presionar · 44 × 14 tiles · entra por la izquierda (piso en la fila 11), sale por la derecha (fila 11) · ~25 s la primera vez

*Antes: sala 13 del plano de 32.*

**Exige:** Sala larga al compás de la campana: péndulos y pinchos retráctiles

**Pieza nueva:** Péndulo, Pinchos retráctiles, Reloj de la torre

![Sala 18](salas/sala_18.png)

```text
    0         1         2         3         4   
    01234567890123456789012345678901234567890123
 0  ############################################
 1  ############################################
 2  ...............#############................
 3  ...............#############................
 4  ...............#############................
 5  ...............#############................
 6  ...............#############................
 7  ...............#############................
 8  ...............#############................
 9  ............................................
10  .C..............rrrr.tttt...C...............
11  ############################################
12  ############################################
13  ############################################
```

Entidades: péndulo colgado en (7,2), cadena 7.5, ±60°, desfase 0.0 s; péndulo colgado en (31,2), cadena 7.5, ±60°, desfase 0.0 s; péndulo colgado en (39,2), cadena 7.5, ±60°, desfase 1.2 s

- Un péndulo solo para leer su vaivén (2.4 s ida y vuelta, dos campanadas); se pasa justo detrás de la hoja.
- Bajo un techo de 2 tiles, dos tiras de 4 pinchos retráctiles alternados: la primera se esconde en el
- contragolpe y la segunda en el golpe. Se cruza la primera, se espera en el tile del medio y se cruza la segunda.
- Checkpoint a mitad de sala. Al final, dos péndulos a contratiempo separados por 8 tiles: entre ellos se espera medio vaivén.

Verificada en el simulador: 9.4 s, 0 teletransportes, gemas 0/0. Metas: oro 12.5 s, plata 20 s.

### 19 · Armería

**Puzle** · respiro · 28 × 16 tiles · entra por la izquierda (piso en la fila 7), sale por la derecha (fila 13) · ~20 s la primera vez

*Antes: sala 14 del plano de 32.*

**Exige:** Ver a través de la rejilla, abrir un portal en la cámara sellada y derribar a la armadura de guardia por la espalda

![Sala 19](salas/sala_19.png)

```text
    0         1         2       
    0123456789012345678901234567
 0  ############################
 1  ############################
 2  ............................
 3  ............................
 4  ............................
 5  ............................
 6  .C..........................
 7  ###HHH####PPP###############
 8  ###HHH######################
 9  ###HHH######################
10  #G......####################
11  #...........................
12  #...........................
13  ###PPP######################
14  ############################
15  ############################
```

Entidades: armadura de guardia en la columna 12 mirando a la derecha

- La salida está en el pasillo de abajo, sellado: solo se entra por portal.
- Parado sobre la rejilla se ve el piso claro de la cámara: naranja ahí, azul en el piso claro de la armería.
- Al pisar el azul el gato sale en la cámara; hay que caer a un lado del portal (si no, regresa).
- La armadura de guardia mira hacia la salida y tapa el pasillo de 2 tiles: dash por la espalda y listo.
- GEMA en la esquina alta de la cámara; para volver hay que saltar por encima del portal (pisarlo regresa a la armería).

Verificada en el simulador: 5.6 s, 1 teletransportes, gemas 1/1. Metas: oro 7.5 s, plata 13 s.

### 20 · Sala de Ballestas

**Híbrido** · presentar · 24 × 22 tiles · entra por la izquierda (piso en la fila 19), sale por la derecha (fila 5) · ~22 s la primera vez

*Antes: sala 15 del plano de 32.*

**Exige:** Los virotes se clavan en los tablones y quedan 2 s como escalones; subir esquivando los que vienen

**Pieza nueva:** Ballesta

![Sala 20](salas/sala_20.png)

```text
    0         1         2   
    012345678901234567890123
 0  ########################
 1  ########################
 2  ###.....................
 3  ###.....................
 4  ###.....................
 5  ###................#####
 6  ##}................DDDDD
 7  ###................DDDDD
 8  ###................DDDDD
 9  ##}................DDDDD
10  ###................DDDDD
11  ###................DDDDD
12  ##}................DDDDD
13  ###................DDDDD
14  ###................DDDDD
15  ##}................DDDDD
16  ...................DDDDD
17  ...................DDDDD
18  .C............#####DDDDD
19  ########################
20  ########################
21  ########################
```

Entidades: ballesta (2,15) cada 2.4 s, desfase 0.0 s; ballesta (2,12) cada 2.4 s, desfase -0.6 s; ballesta (2,9) cada 2.4 s, desfase -1.2 s; ballesta (2,6) cada 2.4 s, desfase -1.8 s

- Cuatro ballestas a 3 tiles de distancia disparan en escalera (cada una 0.6 s después de la de abajo).
- Cada virote cruza la sala en 1.1 s, se clava en los tablones y sirve de escalón de un solo sentido 2 s.
- Se sube de escalón en escalón: esperar a que el de arriba se clave antes de saltar, porque el que vuela mata.
- La cuerda de cada ballesta se tensa 0.4 s antes del disparo.

Verificada en el simulador: 6.6 s, 0 teletransportes, gemas 0/0. Metas: oro 9.0 s, plata 15 s.

### 21 · Molino de Sierras

**Agilidad** · presionar · 36 × 16 tiles · entra por la izquierda (piso en la fila 10), sale por la derecha (fila 10) · ~25 s la primera vez

*Antes: sala 16 del plano de 32.*

**Exige:** Doble timing: subirse a plataformas en riel y saltar las sierras que cruzan su camino

**Pieza nueva:** Sierra en riel

![Sala 21](salas/sala_21.png)

```text
    0         1         2         3     
    012345678901234567890123456789012345
 0  ####################################
 1  ####################################
 2  ....................................
 3  ....................................
 4  ....................................
 5  ....................................
 6  ....................................
 7  ....................................
 8  ....................................
 9  .C..................................
10  ####..............................##
11  ####..............................##
12  ####..............................##
13  ####..............................##
14  ####..............................##
15  ####^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^##
```

Entidades: riel (4,10) → (9,10) ancho 3 a 3.0 u/s; riel (15,10) → (20,10) ancho 3 a 3.0 u/s; riel (25,10) → (30,10) ancho 3 a 3.0 u/s; sierra (13,4) ↔ (13,13) a 4.8 u/s, desfase 0.0 s; sierra (24,4) ↔ (24,13) a 4.8 u/s, desfase 2.0 s

- Tres plataformas en riel van y vienen sobre los pinchos, a contratiempo: cuando una llega a su extremo,
- la siguiente llega al suyo y queda un hueco de 3 tiles. En cada hueco sube y baja una sierra.
- Doble timing: saltar cuando las plataformas se juntan Y la sierra está lejos de la franja del salto.
- Las sierras giran siempre y sacan chispas del riel: se ven venir.

Verificada en el simulador: 11.4 s, 0 teletransportes, gemas 0/0. Metas: oro 15.0 s, plata 24 s.

### 22 · Pasarela del Centinela

**Híbrido** · combinar · 60 × 18 tiles · entra por la izquierda (piso en la fila 10), sale por la derecha (fila 10) · ~16 s la primera vez

*Sala nueva del rediseño.*

**Exige:** Cadena de dashes por la espalda de cuatro centinelas, llave de bronce y hyperdash sobre la escarcha

**Pieza nueva:** Llave de Bronce y cerradura

![Sala 22](salas/sala_22.png)

```text
    0         1         2         3         4         5         
    012345678901234567890123456789012345678901234567890123456789
 0  ############################################################
 1  ############################################################
 2  ........###############.............................K.......
 3  ........###############.............................K.......
 4  ........###############.............................K.......
 5  ........###############.............................K.......
 6  ........###############.............................K.......
 7  ........vvvvvvvvvvvvvvv.............................K.......
 8  ....................................................K.......
 9  .C..................................................K.......
10  ########...................C....................############
11  ########..#..#..#..#...###iiiiiiii..............############
12  ########..#..#..#..#...###########..............############
13  ########..#..#..#..#...###########..............############
14  ########..#..#..#..#...###########..............############
15  ########..#..#..#..#...###########..............############
16  ########..#..#..#..#...###########..............############
17  ########^^^^^^^^^^^^^^^###########^^^^^^^^^^^^^^############
```

Entidades: armadura de guardia en la columna 10 mirando a la derecha; armadura de guardia en la columna 13 mirando a la derecha; armadura de guardia en la columna 16 mirando a la derecha; armadura de guardia en la columna 19 mirando a la derecha; llave de bronce en (29,10)

- La pasarela tiene techo de pinchos a 2 tiles: no se salta. Los cuatro centinelas miran hacia la salida, así que
- el gato llega por su espalda: cada dash que atraviesa a uno lo derriba y devuelve el dash. Cuatro dashes seguidos
- sin tocar el piso: los centinelas están a 3 tiles y cada dash mide 3.5 (idea de la propuesta de 20 salas).
- En el rellano flota la Llave de Bronce: se pega al gato. La cerradura de la salida se abre al llegar con ella.
- El último foso mide 14 tiles: hyperdash desde la escarcha (salto + dash normal llega a 11.6).

Verificada en el simulador: 4.4 s, 0 teletransportes, gemas 0/0. Metas: oro 6.5 s, plata 10 s.

### 23 · Salón del Brasero

**Híbrido** · combinar · 34 × 18 tiles · entra por la izquierda (piso en la fila 15), sale por la derecha (fila 4) · ~28 s la primera vez

*Antes: sala 17 del plano de 32.*

**Exige:** Flamas al compás, armadura en el salón y dash redirigido por portal hacia arriba

**Pieza nueva:** Brasero

![Sala 23](salas/sala_23.png)

```text
    0         1         2         3   
    0123456789012345678901234567890123
 0  ##################################
 1  ##################################
 2  ..................................
 3  ..................................
 4  ..............................####
 5  ..............................####
 6  ..............................####
 7  ..............................####
 8  ...................G..........####
 9  ..............................####
10  ..............................####
11  ..............................####
12  ..............................####
13  ..............................P###
14  .C...........C................P###
15  ##########################PP######
16  ##################################
17  ##################################
```

Entidades: brasero (4,15) hacia arriba, 4 tiles, desfase 0.0 s; brasero (7,15) hacia arriba, 4 tiles, desfase 1.2 s; brasero (10,15) hacia arriba, 4 tiles, desfase 0.0 s; armadura patrullando columnas 15-23

- Tres braseros escupen flamas de 4 tiles: el del medio a contratiempo. Se cruza de hueco en hueco con la campana.
- Checkpoint. En el salón patrulla una armadura (se salta o se derriba por la espalda).
- GEMA sobre la armadura: salto + dash ↑ en el momento justo, y caer por detrás de ella.
- La salida está 11 tiles arriba. Parado entre el piso claro y el bloque: naranja en la cara clara del bloque,
- azul en el piso claro a sus espaldas. Dash → hacia la cara: el portal lo convierte en un dash ↑ a 22 u/s
- y devuelve el dash para rematar ↗ hasta la cima. (Si se dispara antes de cruzar el piso claro, se cae en él.)

Verificada en el simulador: 14.5 s, 1 teletransportes, gemas 1/1. Metas: oro 19.0 s, plata 31 s.

## Zona D · Reloj del Abismo (Portales a fondo: espejos, eco, velo, inercia y reloj)

![Zona D](Nivel2_Zona_D.png)

### 24 · El Reloj

**Puzle** · presentar · 30 × 16 tiles · entra por la izquierda (piso en la fila 13), sale por la derecha (fila 4) · ~20 s la primera vez

*Antes: sala 18 del plano de 32.*

**Exige:** Bloques de campana: cada dash alterna cuáles son sólidos (azules o naranjas)

**Pieza nueva:** Bloques de campana

![Sala 24](salas/sala_24.png)

```text
    0         1         2         
    012345678901234567890123456789
 0  ##############################
 1  ##############################
 2  .......u....n.................
 3  .......u....n.................
 4  .......u....n.............####
 5  .......u....n.............####
 6  .......u....n.............####
 7  .......u....n........nnn..####
 8  .......u....n.............####
 9  .......u....n.............####
10  .......u....n...uuu.......####
11  .......u....n.............####
12  .C.....u....n.............####
13  ##############################
14  ##############################
15  ##############################
```

- Sala sin peligros para aprender la regla: al entrar los azules son sólidos y los naranjas son un contorno punteado.
- Cada dash hace sonar la campana y los cambia. Un dash atraviesa el muro azul (al empezar el dash ya se apagó);
- detrás, el naranja quedó sólido: otro dash para pasarlo.
- La subida: parado en el escalón azul se salta hacia el naranja (apagado) y en el aire un dash ↗ lo enciende
- justo a tiempo para caer encima; el azul de abajo desaparece. Si un bloque se enciende con el gato adentro,
- espera a que salga.

Verificada en el simulador: 4.7 s, 0 teletransportes, gemas 0/0. Metas: oro 6.5 s, plata 11 s.

### 25 · Galería de Espejos

**Puzle** · presentar · 46 × 34 tiles · entra por la izquierda (piso en la fila 30), sale por la derecha (fila 4) · ~22 s la primera vez

*Sala nueva del rediseño.*

**Exige:** Espejo Arcano (el rayo da vuelta a la esquina) y Bloque de Eco (cada dash ↑ sube el ascensor 3 tiles)

**Pieza nueva:** Espejo Arcano, Bloque de Eco

![Sala 25](salas/sala_25.png)

```text
    0         1         2         3         4     
    0123456789012345678901234567890123456789012345
 0  ##############################################
 1  ##############################################
 2  ..............................................
 3  ..............................................
 4  .....................................#########
 5  .....................................#########
 6  .....................................#########
 7  .....................................#########
 8  .....................................#########
 9  .....................................#########
10  .....................................#########
11  .....................................#########
12  .....................................#########
13  .....................................#########
14  ........../................\.........#########
15  .....................................#########
16  .....................................#########
17  .....................................#########
18  .......................C.............#########
19  ......................####PPP#####...#########
20  ......................############...#########
21  ......................############...#########
22  ......................############...#########
23  ......................############...#########
24  ......................############...#########
25  ......................############...#########
26  ......................############...#########
27  ......................############...#########
28  ......................############...#########
29  .C....................############...#########
30  ######PPP#########################...#########
31  ##################################...#########
32  ##################################...#########
33  ##################################^^^#########
```

Entidades: bloque de eco 3x1 en riel (34,19) → (34,10), 3 tiles por dash

- Mitad 1, sin muerte: la cima de la galería tiene piso claro, pero desde el patio no se ve.
- Disparar hacia el espejo del techo: el rayo sale derecho hacia el otro espejo y baja sobre la galería.
- Azul en el piso claro del patio; al dejarse caer en él se sale por la galería.
- Mitad 2: un Bloque de Eco hace de ascensor. Cada dash del gato lo desliza 3 tiles en la dirección del dash
- (si tiene componente en su riel): parado encima, dash ↑ y se cae de nuevo sobre él, 3 tiles más arriba.
- Tres dashes ↑ y desde ahí salto + dash ↗ a la salida (15 tiles sobre la galería; sin el eco no se llega).

Verificada en el simulador: 8.0 s, 1 teletransportes, gemas 0/0. Metas: oro 10.5 s, plata 17 s.

### 26 · Foso Infinito

**Puzle** · presionar · 30 × 26 tiles · entra por la izquierda (piso en la fila 20), sale por la derecha (fila 12) · ~25 s la primera vez

*Antes: sala 19 del plano de 32.*

**Exige:** El cañón infinito: caer en bucle entre el techo y el fondo, y en plena caída mover la salida a una pared alta

![Sala 26](salas/sala_26.png)

```text
    0         1         2         
    012345678901234567890123456789
 0  ##############################
 1  ##############################
 2  .....####.....................
 3  .....PPPP......G..............
 4  ....#.........................
 5  ....#.........................
 6  ....P.........................
 7  ....P.........................
 8  ....#.........................
 9  ....#.........................
10  ....#.........................
11  ....#.........................
12  ....#....##.............######
13  ....#....##.............######
14  ....#....##.............######
15  ....#....##.............######
16  ....#....##.............######
17  ....#....##.............######
18  .........##.............######
19  .C.......##.............######
20  ####.....##.............######
21  ####.....##.............######
22  ####.....##.............######
23  ####.....##.............######
24  #####PPPP#..............######
25  ##########.^^^^^^^^^^^^^######
```

- Azul en el fondo claro del foso, naranja en el techo claro: al caer en el fondo sales por el techo, otra vez
- hacia abajo, y cada vuelta más rápido hasta 24 u/s.
- En plena caída se dispara el naranja a la cara clara alta del muro izquierdo: la siguiente vez que entras
- por el fondo sales disparado hacia la derecha a 24 u/s, por encima del muro derecho del foso.
- El tiro horizontal pierde altura rápido (lección del Nivel 1): la salida está más abajo que la cara clara
- y el portal devuelve el dash para rematar con dash → o ↗. GEMA en lo alto del vuelo (dash ↗ temprano).

Verificada en el simulador: 4.1 s, 3 teletransportes, gemas 1/1. Metas: oro 6.0 s, plata 10 s.

### 27 · Engranes del Reloj

**Híbrido** · combinar · 30 × 22 tiles · entra por la izquierda (piso en la fila 19), sale por la derecha (fila 3) · ~22 s la primera vez

*Antes: sala 20 del plano de 32.*

**Exige:** La salida del portal va montada en un elevador rápido: entrar mientras sube suma su impulso

![Sala 27](salas/sala_27.png)

```text
    0         1         2         
    012345678901234567890123456789
 0  ##############################
 1  ##############################
 2  ........#.....................
 3  ........#............#########
 4  ........#............#########
 5  ........#............#########
 6  ........#............#########
 7  ........#............#########
 8  ........#............#########
 9  ........#............#########
10  ........#............#########
11  ........#............#########
12  ........#............#########
13  ........#............#########
14  ........#............#########
15  ........H............#########
16  ......##H............#########
17  ......##H............#########
18  .C....##H............#########
19  ###PPP####.......#############
20  ##########.......#############
21  ##########^^^^^^^#############
```

Entidades: riel (12,19) → (12,10) ancho 3 a 8.0 u/s con superficie clara up

- Detrás de las rejas, un elevador de engranes sube y baja rápido (8 u/s) con superficie clara arriba.
- Azul en el piso claro de partida; desde el escalón, naranja en el elevador entre las rejas cuando va abajo.
- Al pisar el azul sales por el elevador hacia arriba: si va subiendo, su velocidad se suma y el salto llega a
- la cornisa de la salida (16 tiles); si va bajando o quieto, no alcanza ni con el dash.
- El portal viaja con el elevador: se dispara una vez y se espera el momento de pisar el azul.

Verificada en el simulador: 6.1 s, 1 teletransportes, gemas 0/0. Metas: oro 8.5 s, plata 14 s.

### 28 · Barrera Arcana

**Puzle** · respiro · 40 × 16 tiles · entra por la izquierda (piso en la fila 7), sale por la derecha (fila 4) · ~30 s la primera vez

*Antes: sala 21 del plano de 32.*

**Exige:** Dos pares de portales separados por una barrera que los borra

**Pieza nueva:** Barrera arcana

![Sala 28](salas/sala_28.png)

```text
    0         1         2         3         
    0123456789012345678901234567890123456789
 0  ########################################
 1  ########################################
 2  ..................Z.............H.......
 3  ..................Z..C..........H.......
 4  .................#######........H....###
 5  .................#######........H....###
 6  .C...............#######........H....###
 7  ####.............#######........H....###
 8  ####..........PP.#######........H....###
 9  ####..........##.#######........H.PP.###
10  ####..........##.#######........H.##.###
11  ####..........##.#######........H.##.###
12  ####..........##.#######........H.##.###
13  #########PPP#################PPP#.##.###
14  #################################^^^^###
15  ########################################
```

- Primera mitad: desde la repisa, azul en el piso claro y naranja en la cima del pilar; al caer 6 tiles al azul
- se sale por el pilar a casi 24 u/s y se aterriza en el umbral (12 tiles arriba).
- En el umbral cuelga la barrera arcana: cruzarla borra los dos portales (checkpoint justo después).
- Segunda mitad: el pilar claro está detrás de rejas. Naranja ahí entre los barrotes, saltar al vacío y
- disparar el azul al piso claro de abajo en plena caída: se sale por el pilar hasta la salida.
- Sin portales, la repisa queda 12 tiles lejos del umbral y las rejas cierran el paso al final.

Verificada en el simulador: 4.0 s, 2 teletransportes, gemas 0/0. Metas: oro 5.5 s, plata 10 s.

### 29 · Puente Arcano

**Híbrido** · combinar · 50 × 30 tiles · entra por la izquierda (piso en la fila 6), sale por la derecha (fila 18) · ~16 s la primera vez

*Sala nueva del rediseño.*

**Exige:** Fling horizontal: caer 22 tiles a un portal y salir de lado a 24 u/s, cruzar el Velo de Prisa y rematar con dash

**Pieza nueva:** Velo de Prisa

![Sala 29](salas/sala_29.png)

```text
    0         1         2         3         4         
    01234567890123456789012345678901234567890123456789
 0  ##################################################
 1  ##################################################
 2  .............V....................................
 3  .............V....................................
 4  .............V....................................
 5  .C...........V....................................
 6  ######.......V....................................
 7  ######.......V....................................
 8  #####P.......V....................................
 9  #####P.......V....................................
10  ######.......V....................................
11  ######.......V....................................
12  ######....#..V....................................
13  ######....#..V....................................
14  ######....#..V....................................
15  ######....#..V....................................
16  ######....#..V....................................
17  ######....#..V....................................
18  ######....#..V..............######################
19  ######....#..V..............######################
20  ######....#..V..............######################
21  ######....#..V..............######################
22  ######....#..V..............######################
23  ######....#..V..............######################
24  ######....#..V..............######################
25  ######....#..V..............######################
26  ######....#..V..............######################
27  ######....#..V..............######################
28  ######PPPP#..V..............######################
29  ###########^^^^^^^^^^^^^^^^^######################
```

- El Velo de Prisa es una cortina de luz que solo se cruza a 23 u/s o más; el dash (22) rebota en él.
- Se baja al pozo y, cayendo, naranja en la cara clara de la pared y azul en el fondo: tras 22 tiles de caída
- (24 u/s) el portal escupe al gato hacia la derecha a toda velocidad. Cruza el velo, y el dash que devuelve el
- portal (velocidad conservada, sin gravedad) estira el vuelo sobre el foso de 17 tiles: el dash tarde corta la caída (idea del «Puente Arcano»).
- Ruta rápida: un hyperdash desde la repisa alta también llega al velo a más de 23 u/s.

Verificada en el simulador: 5.0 s, 1 teletransportes, gemas 0/0. Metas: oro 5.5 s, plata 11 s.

**Ruta técnica (opcional, línea dorada):** hyperdash desde la repisa alta: cruza el velo a 25 u/s sin usar los portales — 3.7 s.

### 30 · El Péndulo Mayor

**Híbrido** · presionar · 30 × 24 tiles · entra por la izquierda (piso en la fila 8), sale por la derecha (fila 4) · ~22 s la primera vez

*Antes: sala 22 del plano de 32.*

**Exige:** Abrir el par de portales antes de que se caiga tu piso, con el péndulo cortando la salida

![Sala 30](salas/sala_30.png)

```text
    0         1         2         
    012345678901234567890123456789
 0  ##############################
 1  ##############################
 2  ..............................
 3  ..............................
 4  .........................#####
 5  .........................#####
 6  .........................#####
 7  .C.......................#####
 8  ########XXX^^............#####
 9  ########...HH............#####
10  ########...HH............#####
11  ########...HH............#####
12  ########...##............#####
13  ########...##............#####
14  ########...##............#####
15  ########...##............#####
16  ########...##............#####
17  ########...##............#####
18  ########...##......PP....#####
19  ########...##......##....#####
20  ########...##......##....#####
21  ########...##......##....#####
22  ########PPP##......##....#####
23  #############^^^^^^##^^^^#####
```

Entidades: péndulo colgado en (21,2), cadena 7.0, ±55°, desfase 0.0 s

- La piedra suelta es la tapa del tiro: es la única entrada al fondo claro (si no se desmoronara, no habría
- forma de bajar). Al caer, dos disparos en plena caída: naranja al pilar claro entre las rejas (solo se ve
- desde dentro del tiro) y azul al fondo claro (14 tiles → 24 u/s).
- Se sale por el pilar a 24 u/s, ~10 tiles; el dash ↑ en la cima remata a la salida (14 sobre el pilar).
- El gran péndulo barre el aire sobre el pilar: hay que pisar la piedra en el compás correcto.

Verificada en el simulador: 5.9 s, 1 teletransportes, gemas 0/0. Metas: oro 8.0 s, plata 13 s.

### 31 · Salida del Reloj

**Híbrido** · combinar · 40 × 28 tiles · entra por la izquierda (piso en la fila 13), sale por la derecha (fila 8) · ~28 s la primera vez

*Antes: sala 23 del plano de 32.*

**Exige:** Bloques de campana sobre pinchos y doble dash: portal que redirige ↑, orbe y dash ↗ que vuelve a cambiar los bloques

![Sala 31](salas/sala_31.png)

```text
    0         1         2         3         
    0123456789012345678901234567890123456789
 0  ########################################
 1  ########################################
 2  ...##################...##..............
 3  ...##################...##..............
 4  ...##################...##..............
 5  ...##################...##..............
 6  ...##################...##..............
 7  ...##################...##..............
 8  ........................##........######
 9  ........................##........######
10  ........................##....o...######
11  ............uuu.........##........######
12  .C...nnn................##........######
13  ###.....................##........######
14  ###.....................##........######
15  ###.....................##........######
16  ###...............................######
17  ###...................C...........######
18  ###..................###..........######
19  ###..................###........^^######
20  ###..................###........P#######
21  ###..................###........P#######
22  ###..................###.uuuu...########
23  ###..................###........########
24  ###..................###........########
25  ###..................#####PP############
26  ###..................###################
27  ###^^^^^^^^^^^^^^^^^^###################
```

- Primera mitad sobre 18 tiles de pinchos: saltar hacia la plataforma naranja apagada y encenderla con un dash
- en el aire; luego lo mismo hacia la azul (cada dash cambia cuál está encendida: no se puede saltar una).
- Checkpoint en el descanso, que queda bajo: la salida está 10 tiles más arriba.
- Segunda mitad: naranja en la cara clara (a media altura), azul en el piso claro. Salto + dash → a la cara: hace
- sonar la campana (el techo azul se apaga) y el portal lo convierte en un dash ↑ que pasa por donde estaba el
- techo. El portal devuelve el dash: ↗ en la cima hasta el orbe, y con el dash del orbe otro ↗ hasta la salida.
- Sin el orbe el vuelo + un dash se queda 2 tiles corto.

Verificada en el simulador: 7.3 s, 1 teletransportes, gemas 0/0. Metas: oro 10.0 s, plata 16 s.

## Zona E · Muros del Viento (Wall bounce, viento, levedad y cañones)

![Zona E](Nivel2_Zona_E.png)

### 32 · Las Almenas

**Agilidad** · presentar · 40 × 19 tiles · entra por la izquierda (piso en la fila 16), sale por la derecha (fila 5) · ~15 s la primera vez

*Antes: sala 24 del plano de 32.*

**Exige:** Wall bounce: pegado al muro, dash ↑ + salto sale disparado hacia arriba y DEVUELVE el dash

**Pieza nueva:** Wall bounce (técnica)

![Sala 32](salas/sala_32.png)

```text
    0         1         2         3         
    0123456789012345678901234567890123456789
 0  ########################################
 1  ########################################
 2  ........................................
 3  ........................................
 4  ........................................
 5  ....................###........#########
 6  .........###........###........#########
 7  .........###........###........#########
 8  .........###........###........#########
 9  .........###........###........#########
10  .........###........###........#########
11  .........###........###........#########
12  .........###........###........#########
13  .........###........###........#########
14  .........W##........W##........W########
15  .C.......W##........W##........W########
16  ########################################
17  ########################################
18  ########################################
```

- Aviso de primer encuentro: PEGADO AL MURO, DASH ↑ Y SALTA: REBOTAS ALTÍSIMO Y RECUPERAS EL DASH.
- Tres almenas de piedra lisa con solo un pie de enredadera (2 tiles) abajo. Toda la sala cabe en pantalla.
- Salto + dash o salto de muro + dash llegan ~9-10 tiles: se quedan cortos de cada cima (10-11 tiles).
- Wall bounce desde la enredadera (+4.6) y el dash que devuelve (+6) pasan por encima.
- Piso seguro entre almenas: caer no mata, se vuelve a intentar.

Verificada en el simulador: 10.4 s, 0 teletransportes, gemas 0/0. Metas: oro 14.0 s, plata 22 s.

### 33 · Ventanal del Norte

**Agilidad** · presionar · 32 × 24 tiles · entra por la izquierda (piso en la fila 21), sale por la derecha (fila 5) · ~25 s la primera vez

*Antes: sala 25 del plano de 32.*

**Exige:** Corriente ascendente y ráfagas en contra; cruzar en la calma y rematar con wall bounce

![Sala 33](salas/sala_33.png)

```text
    0         1         2         3 
    01234567890123456789012345678901
 0  ################################
 1  ################################
 2  ................................
 3  ................................
 4  ................................
 5  .......................#########
 6  .......................#########
 7  ......................W#########
 8  ......................W#########
 9  .......G..####........W#########
10  ..........####........W#########
11  ..........####........W#########
12  ..........####........W#########
13  ..........####........W#########
14  ..........####........W#########
15  ..........####........W#########
16  ..........####........W#########
17  ..........####........##########
18  ..........####........##########
19  ..........####........##########
20  .C........####^^^^^^^^##########
21  ######....######################
22  ######....######################
23  ######^^^^######################
```

Entidades: viento ↑ en (6,6)-(9,22), siempre; viento ← en (14,4)-(20,9), 1.2 s de cada 2.4 s (desfase 0.0)

- Una corriente de aire sube por el hueco del ventanal: el gato flota hasta arriba (siempre sopla).
- Arriba de la columna, el viento del ventanal sopla en contra 1.2 s de cada 2.4 s: se cruza en la calma.
- Del otro lado, un muro de enredadera: trepar hasta su borde, wall bounce y dash ↗ hasta la salida.
- GEMA dentro de la corriente: hay que desviarse hacia ella mientras se sube.

Verificada en el simulador: 11.7 s, 0 teletransportes, gemas 1/1. Metas: oro 15.5 s, plata 25 s.

### 34 · Cámara Ingrávida

**Agilidad** · presentar · 46 × 26 tiles · entra por la izquierda (piso en la fila 22), sale por la derecha (fila 5) · ~14 s la primera vez

*Sala nueva del rediseño.*

**Exige:** Zona de Levedad (gravedad × 0.35) y Cañón de Campana (dispara en el medio golpe a 26 u/s)

**Pieza nueva:** Zona de Levedad, Cañón de Campana

![Sala 34](salas/sala_34.png)

```text
    0         1         2         3         4     
    0123456789012345678901234567890123456789012345
 0  ##############################################
 1  ##############################################
 2  ..............................................
 3  ..............................................
 4  ..............................................
 5  ........................................######
 6  ........................................######
 7  ........................................######
 8  ........................................######
 9  ........................................######
10  ........................................######
11  .....................C..................######
12  ....................########............######
13  ....................########............######
14  ....................########............######
15  ....................########............######
16  ....................########............######
17  ....................########............######
18  ....................########............######
19  ....................########............######
20  ....................########............######
21  .C..................########............######
22  ##########..........########............######
23  ##########..........########............######
24  ##########..........########............######
25  ##########^^^^^^^^^^########^^^^^^^^^^^^######
```

Entidades: zona de levedad (6,2)-(24,21); cañón de campana en (26,11) disparando ↗

- Mitad 1: el aire brilla con motas que suben despacio; ahí la gravedad es un tercio y la caída máxima 8 u/s.
- El salto sube 9 tiles y flota: con un dash ↗ en lo alto se llega a la repisa, 10 tiles arriba y 10 a la derecha.
- Mitad 2: el Cañón de Campana se carga al entrar y dispara en el siguiente medio golpe del reloj (0.6 s) a 26 u/s
- en su dirección (↗). El tiro pega en el techo y planea hasta la salida, 7 tiles arriba y 13 a la derecha.
- Sin levedad no se sube a la repisa; sin cañón no se llega a la salida.

Verificada en el simulador: 6.2 s, 0 teletransportes, gemas 0/0. Metas: oro 8.5 s, plata 14 s.

### 35 · Escalera de Virotes

**Híbrido** · presionar · 24 × 26 tiles · entra por la izquierda (piso en la fila 23), sale por la derecha (fila 6) · ~22 s la primera vez

*Antes: sala 26 del plano de 32.*

**Exige:** Subir solo por virotes clavados y rematar con wall bounce en la enredadera de arriba

![Sala 35](salas/sala_35.png)

```text
    0         1         2   
    012345678901234567890123
 0  ########################
 1  ########################
 2  ###.....................
 3  ###.....................
 4  ###.....................
 5  ###.....................
 6  ###................#####
 7  ###................W####
 8  ###................W####
 9  ###................W####
10  ###................W####
11  ###................W####
12  ###................DDDDD
13  ##}................DDDDD
14  ###................DDDDD
15  ###................DDDDD
16  ##}................DDDDD
17  ###................DDDDD
18  ###................DDDDD
19  ##}................DDDDD
20  ...................DDDDD
21  ...................DDDDD
22  .C............#####DDDDD
23  ########################
24  ########################
25  ########################
```

Entidades: ballesta (2,19) cada 2.4 s, desfase 0.0 s; ballesta (2,16) cada 2.4 s, desfase -0.6 s; ballesta (2,13) cada 2.4 s, desfase -1.2 s

- Tres ballestas arman una escalera de virotes en los tablones (como en la sala 15, pero sin piso intermedio).
- Desde el tercer virote se salta a la enredadera: wall bounce y el dash que devuelve llevan a la salida,
- 17 tiles sobre el piso. Las ballestas siguen disparando mientras se sube: cuidado al cruzar sus líneas.

Verificada en el simulador: 7.3 s, 0 teletransportes, gemas 0/0. Metas: oro 10.0 s, plata 16 s.

### 36 · Braseros del Viento

**Agilidad** · presionar · 26 × 34 tiles · entra por la izquierda (piso en la fila 31), sale por la derecha (fila 11) · ~18 s la primera vez

*Antes: sala 27 del plano de 32.*

**Exige:** Subida a resortes (+ dash) cruzando flamas horizontales y una ráfaga en contra

![Sala 36](salas/sala_36.png)

```text
    0         1         2     
    01234567890123456789012345
 0  ##########################
 1  ##########################
 2  #.........................
 3  #.........................
 4  #.........................
 5  #.........................
 6  #.........................
 7  #.........................
 8  #.........................
 9  #.........................
10  #.........................
11  #.............############
12  #.............############
13  #.............############
14  #.............############
15  #.............############
16  #.............############
17  #.............############
18  #.............############
19  #.............############
20  #........Y....############
21  #....######...############
22  #.............############
23  #.............############
24  #.............############
25  #.............############
26  #.............############
27  ..............############
28  ..............############
29  ..............############
30  .C.Y..........############
31  ##########################
32  ##########################
33  ##########################
```

Entidades: brasero (0,25) hacia la derecha, 12 tiles, desfase 0.0 s; brasero (13,15) hacia la izquierda, 9 tiles, desfase 1.2 s; viento ← en (14,3)-(25,10), 1.2 s de cada 2.4 s (desfase 0.6)

- Dos escalones de 10 tiles: el salto + dash no llega (≈9), el resorte + dash sí (≈11).
- Una flama sale de la pared izquierda y cruza el vuelo del primer resorte; otra, a contratiempo, sale de la
- torre y cruza el vuelo del segundo. Arriba de la torre sopla una ráfaga en contra en el medio compás.

Verificada en el simulador: 8.2 s, 0 teletransportes, gemas 0/0. Metas: oro 11.0 s, plata 18 s.

### 37 · El Tiro Recto

**Híbrido** · combinar · 26 × 26 tiles · entra por la izquierda (piso en la fila 12), sale por la derecha (fila 6) · ~22 s la primera vez

*Antes: sala 28 del plano de 32.*

**Exige:** Portal + wall bounce: salir disparado hacia arriba pegado a la enredadera y rebotar para rematar

![Sala 37](salas/sala_37.png)

```text
    0         1         2     
    01234567890123456789012345
 0  ##########################
 1  ##########################
 2  ..........H...............
 3  ..........H...............
 4  ..........H.....G.........
 5  ..........H...............
 6  ..........H........#######
 7  ..........H.......W#######
 8  ..........H.......W#######
 9  ..........H.......W#######
10  ..........H.......W#######
11  .C........H.......W#######
12  #####.....H.......W#######
13  #####.....H.......W#######
14  #####.....H.......W#######
15  #####.....H.......W#######
16  #####.....H.......W#######
17  #####.....H.......W#######
18  #####.....H.......W#######
19  #####.....H.......W#######
20  #####.....H.......W#######
21  #####.....H.......########
22  #####.....H.......########
23  #####.....H.......########
24  ######PPP####PPP##........
25  ##################........
```

- Detrás de las rejas, un piso claro al pie de un muro de enredadera de 15 tiles. Desde la repisa no se ve:
- se salta al pozo y en plena caída se disparan los dos (naranja entre los barrotes, azul al fondo claro).
- 12 tiles de caída = 24 u/s de salida hacia arriba.
- Subiendo junto a la enredadera: pegarse, wall bounce y el dash ↗ que devuelve llegan a la salida (18 tiles).
- GEMA en lo alto, en el arco del dash final.

Verificada en el simulador: 4.0 s, 1 teletransportes, gemas 1/1. Metas: oro 5.5 s, plata 9 s.

## Zona F · Campanario (Síntesis, gong, persecución y la azotea)

![Zona F](Nivel2_Zona_F.png)

### 38 · Campanario I

**Híbrido largo** · combinar · 50 × 26 tiles · entra por la izquierda (piso en la fila 16), sale por la derecha (fila 11) · ~30 s la primera vez

*Antes: sala 29 del plano de 32.*

**Exige:** Síntesis I: piedra suelta, engrane elevador, caída al portal y tiro horizontal rematado con dash

![Sala 38](salas/sala_38.png)

```text
    0         1         2         3         4         
    01234567890123456789012345678901234567890123456789
 0  ##################################################
 1  ##################################################
 2  ..................................................
 3  ........................C.........................
 4  ......................#####.......................
 5  ......................#####.......................
 6  ......................####P.......................
 7  ......................####P.......................
 8  ......................#####.......................
 9  ......................#####.......................
10  ......................#####.......................
11  ......................#####...................####
12  ......................#####...................####
13  ......................#####...................####
14  ......................#####...................####
15  .C....................#####...................####
16  ####.......XX.........#####...................####
17  ####..................#####...................####
18  ####..................#####...................####
19  ####..................#####...................####
20  ####..................#####...................####
21  ####..................#####...................####
22  ####..................#####...................####
23  ####..................#####...................####
24  ####..................######PPP#..............####
25  ####^^^^^^^^^^^^^^^^..##########^^^^^^^^^^^^^^####
```

Entidades: engrane (19,15) → (19,4) ancho 3

- Una piedra suelta a medio vacío es el único apoyo hasta el engrane (16 tiles de pinchos).
- El engrane sube 11 tiles hasta la cima del campanario intermedio (checkpoint): el salto + dash no llega.
- De ahí, salto al pozo de la derecha: en plena caída azul al fondo claro y naranja en la cara clara del
- campanario (mira a la derecha). 20 tiles de caída: se sale de la pared a 24 u/s hacia la derecha.
- La salida está 19 tiles más allá: dejándose caer del campanario no se alcanza; el tiro sí, rematado con
- el dash ↗ que devuelve el portal.

Verificada en el simulador: 6.3 s, 1 teletransportes, gemas 0/0. Metas: oro 8.5 s, plata 14 s.

### 39 · El Gong Mayor

**Híbrido** · combinar · 48 × 28 tiles · entra por la izquierda (piso en la fila 6), sale por la derecha (fila 15) · ~16 s la primera vez

*Sala nueva del rediseño.*

**Exige:** Gong de Prisa: golpearlo a 23 u/s o más abre las rejas rúnicas 3 campanadas; fling de portal y cañón

**Pieza nueva:** Gong de Prisa y rejas rúnicas

![Sala 39](salas/sala_39.png)

```text
    0         1         2         3         4       
    012345678901234567890123456789012345678901234567
 0  ################################################
 1  ################################################
 2  ..............................Q.................
 3  ..............................Q.................
 4  ..............................Q.................
 5  .C............................Q.................
 6  ######........................Q.................
 7  ######........................Q.................
 8  ######........................Q.................
 9  #####P........................Q.................
10  #####P........................Q.................
11  ######........................Q.................
12  ######........................Q.................
13  ######......###########.......Q.................
14  ######....#.###########.......Q.................
15  ######....#.###########.......Q.......##########
16  ######....#.###########.......Q.......##########
17  ######....#.###########.......Q.......##########
18  ######....#.###########.......Q.......##########
19  ######....#.###########.......Q.......##########
20  ######....#.###########.......Q.......##########
21  ######....#.###########.......Q.......##########
22  ######....#.###########.......Q.......##########
23  ######....#.###########.......Q.......##########
24  ######....#.###########.......Q.......##########
25  ######....#.###########.......Q.......##########
26  ######PPPP#.###########.......Q.......##########
27  ###########.###########^^^^^^^^^^^^^^^##########
```

Entidades: gong de prisa en (13,11); cañón de campana en (22,12) disparando →

- El Gong de Prisa cuelga a la salida del pozo: solo suena si se le pega a 23 u/s o más (el dash no basta).
- Bajando por el pozo: naranja en la cara clara de la pared, azul en el fondo. El fling sale a 24 u/s, golpea el
- gong y las rejas rúnicas se abren durante 3 campanadas (3.6 s; tic-tac en la última). Van de techo a pinchos.
- El Cañón de Campana dispara → en el siguiente medio golpe entre las rejas abiertas; la salida está 15 tiles
- más allá (el salto + dash no llega): el cañón recarga el dash y un dash ↗ al final del vuelo remata.
- Ruta rápida: saltar el pozo y un hyperdash ← en la galería también hace sonar el gong.

Verificada en el simulador: 4.4 s, 1 teletransportes, gemas 0/0. Metas: oro 6.5 s, plata 10 s.

**Ruta técnica (opcional, línea dorada):** saltar el pozo y hacer sonar el gong con un hyperdash ← desde la galería — 5.6 s.

### 40 · Campanario II

**Híbrido largo** · combinar · 40 × 26 tiles · entra por la izquierda (piso en la fila 23), sale por la derecha (fila 6) · ~32 s la primera vez

*Antes: sala 30 del plano de 32.*

**Exige:** Síntesis II: armadura bajo el péndulo, bloques de campana y dash redirigido con el orden correcto de campanadas

![Sala 40](salas/sala_40.png)

```text
    0         1         2         3         
    0123456789012345678901234567890123456789
 0  ########################################
 1  ########################################
 2  ###################.u...................
 3  ###################.u...................
 4  ###################.u...................
 5  ###################.u...................
 6  ...............####.u...........########
 7  ...............####.u...........########
 8  ...............####.u.........o.########
 9  ...............####.u...........########
10  ...............####.u...........########
11  ...............####.u...........########
12  ...............####.u...........########
13  .........G.....####.u...........########
14  ...............####.u...........########
15  ...............####.u...........########
16  ...............####.u...........########
17  ....................u...........########
18  ....................u.........^^########
19  ....................u.........##########
20  ....................u....nnnn.##########
21  ....................u.........P#########
22  .C...............C..u.........P#########
23  ##########################PP############
24  ########################################
25  ########################################
```

Entidades: armadura patrullando columnas 4-13; péndulo colgado en (9,6), cadena 15.6, ±35°, desfase 0.0 s

- Salón con una armadura que patrulla bajo un péndulo gigante: hay que seguirla y derribarla por la espalda
- cuando la hoja va del otro lado. GEMA arriba del péndulo: salto + dash ↑ justo detrás de la hoja.
- Checkpoint. El muro azul se cruza con un dash: esa campanada enciende el techo naranja sobre el piso claro.
- Naranja en la cara clara, azul en el piso claro. El dash → hacia la cara apaga el techo naranja (segunda
- campanada) y el portal lo convierte en dash ↑. El portal devuelve el dash: ↗ en la cima hasta el orbe y,
- con el dash del orbe, otro ↗ a la salida (17 tiles sobre el piso: sin el orbe no llega).
- Si se hace un dash de más antes, el techo queda encendido y el tiro choca: hay que contar las campanadas.
- El techo naranja está bajo y la cima del pilar tiene pinchos: no sirven de escalón hacia la salida.

Verificada en el simulador: 8.4 s, 1 teletransportes, gemas 1/1. Metas: oro 11.0 s, plata 18 s.

### 41 · La Niebla Maldita

**Persecución** · persecución · 28 × 40 tiles · entra por la izquierda (piso en la fila 37), sale por la derecha (fila 5) · ~22 s la primera vez

*Antes: sala 31 del plano de 32.*

**Exige:** Persecución vertical: la Niebla Maldita sube desde abajo; piedras sueltas y orbes dobles hasta la cima

**Pieza nueva:** Niebla Maldita, Orbe doble

![Sala 41](salas/sala_41.png)

```text
    0         1         2       
    0123456789012345678901234567
 0  ############################
 1  ############################
 2  ............................
 3  ............................
 4  ............................
 5  .......................#####
 6  .......................#####
 7  .......................#####
 8  .......................#####
 9  .......................#####
10  .......................#####
11  ..................O....#####
12  .......................#####
13  .......................#####
14  .......................#####
15  ..............XXX......#####
16  .......................#####
17  .......................#####
18  .......................#####
19  .......................#####
20  .......................#####
21  ..................O....#####
22  .......................#####
23  .......................#####
24  .....................C.#####
25  ....................########
26  ....................########
27  ....................########
28  ................XXX.########
29  ....................########
30  ....................########
31  ...........XXX......########
32  ....................########
33  ....................########
34  ......XXX...........########
35  ....................########
36  .C..................########
37  ############################
38  ############################
39  ############################
```

Entidades: niebla desde abajo a 3.5 u/s tras 1.0 s

- La niebla morada empieza a subir un segundo después de entrar (3.5 u/s) y tocarla mata.
- Tres piedras sueltas en escalera hasta el descanso (checkpoint: la niebla vuelve a empezar desde abajo).
- Cada tramo siguiente sube 10 tiles: el salto + dash (≈9) no alcanza; el orbe doble deja DOS dashes y sí.
- Salto ← al orbe doble, dos dash ↑ y a la cuarta piedra suelta; salto al segundo orbe doble, dash ↑ y
- dash ↗ a la cornisa de salida.

Verificada en el simulador: 6.4 s, 0 teletransportes, gemas 0/0. Metas: oro 8.5 s, plata 14 s.

### 42 · Azotea de la Torre

**Descanso** · respiro · 32 × 14 tiles · entra por la izquierda (piso en la fila 11), sale por la derecha (fila 11) · ~15 s la primera vez

*Antes: sala 32 del plano de 32.*

**Exige:** Llegada: cielo estrellado, la Hechicera y el adelanto del villano de la Fortaleza

![Sala 42](salas/sala_42.png)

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
10  .C......==................M.....
11  ################################
12  ################################
13  ################################
```

- Nada mata. La azotea bajo el cielo estrellado: la campana mayor deja de sonar.
- La Hechicera espera junto a la meta; escena corta y adelanto del villano de la Fortaleza (Nivel 3).
- Al tocar la meta se guardan gemas, tiempo y muertes y se vuelve al mapa.

Verificada en el simulador: 3.5 s, 0 teletransportes, gemas 0/0. Metas: oro 5.0 s, plata 9 s.

## Caras B

![Caras B](Nivel2_Caras_B.png)

### AB · Carrera de Campanillas  *(cara B)*

**Cara B · velocidad** · cara B · 58 × 16 tiles · entra por la izquierda (piso en la fila 10), sale por la derecha (fila 8) · ~10 s la primera vez

**Acceso:** pasadizo secreto en la sala 06. Premio: cascabel de la zona A.

**Exige:** Seis campanillas fugaces sobre tres sendas de prisa: 2.6 s desde la primera, sin frenar nunca

![Sala AB](salas/sala_AB.png)

```text
    0         1         2         3         4         5       
    0123456789012345678901234567890123456789012345678901234567
 0  ##########################################################
 1  ##########################################################
 2  ..........................................................
 3  ..........................................................
 4  ..........................................................
 5  ..........................................................
 6  ..........................................................
 7  ....................................................G.....
 8  ......................................))kkkkkkkkkk########
 9  .C................................................########
10  ##))))kkkkkkkkkkkk))))kkkkkkkkkkkk................########
11  ######............####............................########
12  ######............####............................########
13  ######............####............................########
14  ######............####............................########
15  ######^^^^^^^^^^^^####^^^^^^^^^^^^^^^^^^^^^^^^^^^^########
```

Entidades: 6 campanillas fugaces en 2.6 s: (9,9) → (15,9) → (26,9) → (32,9) → (42,7) → (46,7)

- Se entra por un pasadizo detrás de los estandartes de la sala 06.
- Todo es senda de prisa sobre pinchos: frenar es caer. Las runas devuelven los 16 u/s entre senda y senda.
- Al final de la senda 2, salto CORTO a la senda 3 (dos tiles más arriba) para caer en su runa de entrada:
- el salto largo pasa por encima de la runa y aterriza en la senda ya sin velocidad.
- Las campanillas van a ras de la senda: tocar la primera arranca 2.6 s; si no se juntan todas, se reinician.
- Premio: el cascabel de la zona A.

Verificada en el simulador: 4.0 s, 0 teletransportes, gemas 1/1, campanillas completas. Metas: oro 6.0 s, plata 10 s.

### BB · Chimenea del Éter  *(cara B)*

**Cara B · sin piso** · cara B · 24 × 40 tiles · entra por la izquierda (piso en la fila 36), sale por la derecha (fila 6) · ~8 s la primera vez

**Acceso:** pasadizo secreto en la sala 15. Premio: cascabel de la zona B.

**Exige:** Chimenea de 30 tiles con paredes de pinchos: dos burbujas, un orbe doble y cuatro campanillas en 2.2 s

![Sala BB](salas/sala_BB.png)

```text
    0         1         2   
    012345678901234567890123
 0  ########################
 1  ########################
 2  #>......................
 3  #>.................G....
 4  #>......................
 5  #>......................
 6  #>...............#######
 7  #>...................<##
 8  #>...................<##
 9  #>...................<##
10  #>...................<##
11  #>...................<##
12  #>............O......<##
13  #>...................<##
14  #>...................<##
15  #>...................<##
16  #>...................<##
17  #>...................<##
18  #>...................<##
19  #>...................<##
20  #>...................<##
21  #>...................<##
22  #>...................<##
23  #>...................<##
24  #>...................<##
25  #>...................<##
26  #>...................<##
27  #>...................<##
28  #>...................<##
29  #>...................<##
30  #>...................<##
31  #>...................<##
32  #>...................<##
33  #>...................<##
34  #>...................<##
35  #>C..................<##
36  ######...............<##
37  ######...............<##
38  ######...............<##
39  ######^^^^^^^^^^^^^^^^##
```

Entidades: burbuja de éter en (8,34); burbuja de éter en (8,19); 4 campanillas fugaces en 2.2 s: (8,27) → (11,15) → (15,11) → (15,5)

- Se entra por la rejilla rota del techo de la sala 15.
- Burbuja ↑ hasta la segunda burbuja, que dispara ↗; en el aire, el orbe doble deja dos dashes: ↑ y ↗ hasta
- la cornisa. Las paredes son de pinchos: apuntar mal la burbuja es morir.
- Premio: el cascabel de la zona B.

Verificada en el simulador: 3.7 s, 0 teletransportes, gemas 1/1, campanillas completas. Metas: oro 5.5 s, plata 9 s.

### CB · Pista de Escarcha  *(cara B)*

**Cara B · técnica** · cara B · 66 × 18 tiles · entra por la izquierda (piso en la fila 10), sale por la derecha (fila 10) · ~8 s la primera vez

**Acceso:** pasadizo secreto en la sala 22. Premio: cascabel de la zona C.

**Exige:** Hyperdash sin perder la velocidad: escarcha, salto a 25 u/s y un centinela derribado en pleno vuelo

![Sala CB](salas/sala_CB.png)

```text
    0         1         2         3         4         5         6     
    012345678901234567890123456789012345678901234567890123456789012345
 0  ##################################################################
 1  ##################################################################
 2  ..................................................................
 3  ..................................................................
 4  ..................................................................
 5  ..................................................................
 6  ...............................................G..................
 7  ..................................................................
 8  ............................................#.....................
 9  .C..........................................#.....................
10  iiiiiiiiiii...............iiiiiiii..........#.......##############
11  ###########...............########..........#.......##############
12  ###########...............########..........#.......##############
13  ###########...............########..........#.......##############
14  ###########...............########..........#.......##############
15  ###########...............########..........#.......##############
16  ###########...............########..........#.......##############
17  ###########^^^^^^^^^^^^^^^########^^^^^^^^^^#^^^^^^^##############
```

Entidades: armadura de guardia en la columna 44 mirando a la derecha; 4 campanillas fugaces en 2.0 s: (15,7) → (22,7) → (37,6) → (50,7)

- Se entra por la armería vacía detrás de la cerradura de la sala 22.
- Hyperdash desde la pista; en la escarcha del descanso no se frena; salto a 25 u/s.
- A mitad del foso largo hay un centinela de espaldas en un pilar: el dash que lo derriba devuelve el dash
- para el último tramo. Cuatro campanillas en 2 s marcan la línea.
- Premio: el cascabel de la zona C.

Verificada en el simulador: 4.9 s, 0 teletransportes, gemas 1/1, campanillas completas. Metas: oro 7.0 s, plata 11 s.

### DB · El Reloj Roto  *(cara B)*

**Cara B · puzle** · cara B · 40 × 24 tiles · entra por la izquierda (piso en la fila 20), sale por la derecha (fila 9) · ~18 s la primera vez

**Acceso:** pasadizo secreto en la sala 31. Premio: cascabel de la zona D.

**Exige:** Periscopio de espejos, bloque de campana y superficie de campana: un portal con 1.2 s de vida

![Sala DB](salas/sala_DB.png)

```text
    0         1         2         3         
    0123456789012345678901234567890123456789
 0  ########################################
 1  ########################################
 2  ....................u...................
 3  ....................u...................
 4  ........../.........u..........\........
 5  ....................u.............G.....
 6  ....................u...................
 7  ....................u...................
 8  ....................u...................
 9  ........................######ppp#######
10  ........................################
11  ........................################
12  ........................################
13  ........................################
14  ........................################
15  ........................################
16  ........................################
17  ........................################
18  ........................################
19  .C......................################
20  ####PPP###########......################
21  ##################......################
22  ##################......################
23  ##################^^^^^^################
```

- Se entra por la esfera rota del reloj de la sala 31.
- El rayo del periscopio choca con un muro de campana azul: un dash cualquiera lo apaga (y enciende los naranjas).
- La cima de la galería es superficie de campana: solo acepta portal mientras suena (1.2 s de cada 2.4 s) y al
- callarse cierra el portal. Hay que disparar el naranja por el periscopio al inicio de la campanada, el azul
- al piso claro y dejarse caer antes de que se calle.
- Premio: el cascabel de la zona D.

Verificada en el simulador: 4.3 s, 1 teletransportes, gemas 1/1. Metas: oro 6.0 s, plata 10 s.

### EB · Ojo del Huracán  *(cara B)*

**Cara B · aire** · cara B · 48 × 30 tiles · entra por la izquierda (piso en la fila 26), sale por la derecha (fila 14) · ~10 s la primera vez

**Acceso:** pasadizo secreto en la sala 37. Premio: cascabel de la zona E.

**Exige:** Cañón ↑ a la levedad y vuelo largo contra las ráfagas sobre 26 tiles de pinchos

![Sala EB](salas/sala_EB.png)

```text
    0         1         2         3         4       
    012345678901234567890123456789012345678901234567
 0  ################################################
 1  ################################################
 2  ................................................
 3  ................................................
 4  ................................................
 5  ................................................
 6  ................................................
 7  ................................................
 8  ................................................
 9  ...............................G................
10  ................................................
11  ................................................
12  ................................................
13  ................................................
14  ..................................##############
15  .................................<##############
16  .................................<##############
17  .................................<##############
18  .................................<##############
19  .................................<##############
20  .................................<##############
21  .................................<##############
22  .................................<##############
23  .................................<##############
24  .................................<##############
25  .C...............................<##############
26  ########.........................<##############
27  ########.........................<##############
28  ########.........................<##############
29  ########^^^^^^^^^^^^^^^^^^^^^^^^^^##############
```

Entidades: cañón de campana en (5,25) disparando ↑; zona de levedad (0,2)-(33,13); viento ← en (8,3)-(33,12), 1.2 s de cada 2.4 s (desfase 1.2); 5 campanillas fugaces en 3.6 s: (5,14) → (9,4) → (15,5) → (24,3) → (28,6)

- Se entra por la ventana rota de la sala 37.
- Del piso no se alcanza la zona de levedad (empieza 12 tiles arriba): el cañón dispara ↑ y deja al gato flotando
- bajo la bóveda. Sin la levedad no hay forma de cruzar los 26 tiles de pinchos: con ella el gato planea → y el
- dash ↗ (recargado por el cañón) se estira muchísimo. Las ráfagas en contra (6 u/s, medio compás sí y medio no)
- lo frenan. La pared de la salida tiene pinchos: hay que llegar por encima.
- Cinco campanillas en 3.6 s a lo largo del vuelo. Premio: el cascabel de la zona E.

Verificada en el simulador: 7.3 s, 0 teletransportes, gemas 1/1, campanillas completas. Metas: oro 10.0 s, plata 16 s.

### FB · Huida por el Campanario  *(cara B)*

**Cara B · persecución** · cara B · 28 × 40 tiles · entra por la izquierda (piso en la fila 36), sale por la derecha (fila 11) · ~12 s la primera vez

**Acceso:** pasadizo secreto en la sala 41. Premio: cascabel de la zona F.

**Exige:** Persecución: la niebla sube y el portal es la única salida; el cañón hace sonar el gong que abre las rejas

![Sala FB](salas/sala_FB.png)

```text
    0         1         2       
    0123456789012345678901234567
 0  ############################
 1  ############################
 2  .........................Q..
 3  .........................Q..
 4  .........................Q..
 5  ##.......................Q..
 6  ##.......................Q..
 7  #P.......................Q..
 8  #P.......................Q..
 9  ##.......................Q..
10  ##...................G...Q..
11  ##....######################
12  ##....######################
13  ............................
14  ............................
15  ............................
16  ............................
17  ............................
18  ............................
19  ............................
20  ............................
21  ............................
22  ............................
23  ............................
24  ............................
25  ............................
26  ............................
27  ..##PPP##...................
28  ............................
29  ............................
30  ............=====...........
31  ............................
32  ............................
33  ........=====...............
34  ............................
35  .C..........................
36  ############################
37  ############################
38  ############################
39  ############################
```

Entidades: cañón de campana en (18,10) disparando →; gong de prisa en (22,10); niebla desde abajo a 2.5 u/s tras 1.5 s

- Se entra por la trampilla del techo de la sala 41.
- La niebla sube a 2.5 u/s. Dos andamios llevan a una repisa con piso claro, pero el balcón está 16 tiles más
- arriba: azul en el piso de la repisa, naranja en la cara clara de arriba a la izquierda (se ve por el hueco
- junto al balcón) y dejarse caer al azul. El portal escupe al gato sobre el balcón, lejos de la niebla.
- El cañón del balcón dispara → en el medio golpe a 26 u/s: suena el gong y las rejas se abren al paso.
- Premio: el cascabel de la zona F.

Verificada en el simulador: 5.8 s, 1 teletransportes, gemas 1/1. Metas: oro 8.0 s, plata 13 s.
