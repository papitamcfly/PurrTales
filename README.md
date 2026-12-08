# Purr-tales

Plataformero 2D de precisión en Unity, inspirado en Celeste, Super Meat Boy y Portal.
Integradora — Ingeniería en Desarrollo y Gestión de Software, UTT.

## Abrir el proyecto
1. Unity Hub → **Add → Add project from disk** → selecciona esta carpeta.
2. Versión de Unity: **6000.0.83f1** (cualquier Unity 6000.0.x debería funcionar).
3. Al abrirlo por primera vez se generan solas las escenas que falten (menú, mapa y los 3 niveles) y queda abierta la
   pantalla de inicio. Dale **▶ Play**. El resultado de cada integración queda en `Logs/PurrTales_Integracion_*.txt`.

## Flujo del juego
```
MenuPrincipal ─CONTINUAR─▶ nivel y sala donde te quedaste (o el mapa si terminaste un nivel)
      │ ─NUEVA PARTIDA─▶ Nivel 1 (borra el avance; pide confirmar)
      │ ─MAPA DE NIVELES─▶ Mapa ──ENTER en un nivel──▶ Nivel ──Meta──▶ Mapa (siguiente nivel desbloqueado)
      ▲                                                  │
      └────────── Pausa (ESC) → MENÚ PRINCIPAL ◀─────────┘   Pausa → VOLVER AL MAPA ──▶ Mapa
```
- **MenuPrincipal** (7 botones): CONTINUAR, NUEVA PARTIDA, MAPA DE NIVELES, OPCIONES (pantalla completa/ventana,
  volumen general, música y efectos), CONTROLES, CRÉDITOS y SALIR. Teclado, gamepad o mouse.
- **Mapa**: el gato camina por la montaña entre Inicio → Grutas → Torre → Fortaleza. A/D (o flechas) para moverse,
  Enter para entrar y Esc para volver. También se puede hacer clic en un nodo.
- **Pausa** (Esc o Start dentro de un nivel): CONTINUAR, REINTENTAR SALA, REINICIAR NIVEL, MÚSICA y EFECTOS
  (izquierda/derecha ajustan el volumen al momento), CONTROLES, VOLVER AL MAPA y MENÚ PRINCIPAL. Congela el tiempo.
- **Guardado** (PlayerPrefs): niveles completados (desbloquean el siguiente), mejores marcas (gemas, muertes y tiempo),
  la sala donde te quedaste (se guarda al entrar a cada sala) y si ya viste el final. Menú
  **Purr-tales → Borrar Progreso Guardado** para empezar de cero en el editor.
- Entre escenas se usa la transición de patita (`UI_Transicion_Pata`) y, si la carga tarda, la pantalla *Cargando*.
- **Muertes:** reaparición instantánea e infinita en el último farol, con contador de muertes (ver *Decisiones de diseño*).

### Modo demo (para la presentación)
En el menú principal, **F9** (o mantener **Select** y presionar **Start** en el control) prende o apaga el **MODO DEMO**:
desbloquea los 3 niveles en el mapa y deja la opción **IR A SALA** en la pausa también en el `.exe` final
(izquierda/derecha eligen la sala, Enter te lleva a su entrada sin contar muerte). Así se puede mostrar el Nivel 2 o el jefe
del Nivel 3 sin jugar todas las salas. Se guarda; NUEVA PARTIDA lo apaga. En el editor y en builds *Development*
**IR A SALA** siempre está disponible.

### Agregar un nivel nuevo
1. Crea la escena (por ejemplo `Assets/_Juego/Scenes/Nivel4_X.unity`) con un `LevelGoal` al final.
2. Agrégala en **File → Build Settings**.
3. Regístrala en `LevelCatalog.cs` (ya están `Nivel1_Grutas`, `Nivel2_Torre` y `Nivel3_Fortaleza`).

## Controles
| Acción | Teclado / Mouse | Gamepad |
|---|---|---|
| Mover | A/D o ←/→ | Stick izq. / cruceta |
| Saltar (mantener = más alto) | Espacio | A / Sur |
| Dash en 8 direcciones | Shift (+ dirección) | RB (+ dirección) |
| Wavedash / Hyperdash | Dash diagonal hacia abajo y saltar al tocar el piso | RB diagonal abajo + A |
| Portal azul / naranja | Clic izq. / Clic der. | LT / RT |
| Apuntar | Mouse | Stick der. |
| Vista táctica (mantener) | Tab | R3 |
| Reintentar sala | R | Y / Norte |
| Pausa | Esc | Start |

La misma tabla se ve en el juego en **CONTROLES** (menú principal y pausa).

## Audio
`GameAudio` se crea solo al arrancar y persiste entre escenas. Efectos en `Assets/_Juego/Resources/Audio/SFX/<id>.wav`
(variantes `<id>__1.wav`...) y música en `Assets/_Juego/Resources/Audio/Music/<id>` (`menu`, `mapa`, `nivel1`,
`nivel2`, `nivel3`, `creditos`...). Si falta un archivo simplemente no suena. Los volúmenes general, de música y de
efectos se guardan y se aplican al momento desde Opciones o desde la pausa. `LevelAudio` y `BossAudio` ponen la música
y los sonidos propios de cada nivel y del jefe.

## Compilar el .exe
1. Al abrir el proyecto se aplica solo (una vez) la configuración del ejecutable: compañía **UTT - Equipo Purr-tales**,
   ventana redimensionable e ícono pixel art (`Art/Purr-tales/UI/Icono_PurrTales.png`). También está en
   **Purr-tales → Aplicar configuración del .exe**.
2. **File → Build Profiles / Build Settings → Windows**, revisa que estén las escenas en orden
   (MenuPrincipal primero) y compila.
3. Prueba el `.exe` fuera de Unity en una máquina sin partida guardada: resolución, pantalla completa/ventana,
   gamepad, los 3 niveles, el jefe final, el final y SALIR.

## Estructura
```
Assets/
  _Juego/
    Scripts/
      Player/    PlayerInputReader, PlayerMovement, PlayerDash, PlayerDeathHandler
      Portals/   Portal, PortalManager, PortalGun, PortalTraveler
      Systems/   CheckpointManager, Checkpoint, CameraFollow, GameHUD, LevelGoal, GameLayers,
                 SceneFlow (+Settings), LevelCatalog, GameProgress (avance y partida), AutoDestroyVFX
      Level/     LevelDirector (salas, respawn, guardado), LevelHUD, PauseMenu, RoomCamera y piezas del Nivel 1
      Torre/     piezas del Nivel 2
      Fortaleza/ piezas del Nivel 3, jefe final (VillainBoss, BossSpell, BossShockwave) y final (EndingSequence, SorcererForm)
      Audio/     GameAudio, LevelAudio, BossAudio
      UI/        MainMenuController, LevelMapController, PixelMenu, MenuButtonView, PixelText, PixelGUI,
                 BitmapFont, SpriteFrameAnimator, MenuInput
    Editor/      constructores (menú/mapa, Niveles 1-3, escena de prueba), integración de arte,
                 configuración del .exe y autosetups de primer arranque
    Scenes/      MenuPrincipal, Mapa, Nivel1_Grutas, Nivel2_Torre, Nivel3_Fortaleza, PurrTales_Prueba
    Levels/      datos de las salas (JSON) que leen los constructores
    Resources/   PurrTalesSceneFlow (transición y pantalla de carga) y Audio
    UI/          Fuente_Pixel_5x7 (fuente bitmap)
    Art/         arte del juego
Docs/
  Nivel1_v2/     plano vigente del Nivel 1 (salas, verificación y JSON)
  Nivel2/        plano del Nivel 2 (42 salas + 6 caras B), verificación y arte generado
  Nivel3/        plano del Nivel 3 (20 salas), verificación y arte del jefe y del final
```

## Menú `Purr-tales`
- **Reconstruir Menú y Mapa** / **Abrir Menú Principal**
- **Construir Nivel 1 / 2 / 3**
- **Aplicar configuración del .exe** (compañía, ventana redimensionable e ícono)
- **Integrar Arte (Sprites, Animaciones y Paletas)**: también aplica los recortes de la UI (pantalla de inicio, mapa, botones, fuente).
- **Reconstruir Escena de Prueba** / **Abrir Escena de Prueba**
- **Borrar Progreso Guardado**

## Capas
| Layer | Uso |
|---|---|
| `Ground` | Suelo. Al tocarlo se recarga el dash. |
| `Wall` | Paredes con wall slide / wall jump. |
| `PortalSurface` | Superficies claras donde se pueden abrir portales. |
| `Hazard` | Trampas: muerte y reaparición instantánea. |

Para niveles con **Tilemap**: pon cada Tilemap en la layer que corresponda, con `TilemapCollider2D` y `CompositeCollider2D`. El movimiento, el wall jump y los portales funcionan igual.

## Nivel de prueba
1. **Grutas**: correr y saltar pinchos.
2. **Vacío**: foso sin fondo y pinchos.
3. **Chimenea**: sube con wall jump entre las dos paredes oscuras.
4. **Hueco de dash**: 9 u, salto + Shift.
5. **Sala de portales**:
   - Portal azul en el piso claro y naranja en el techo claro: caída infinita que acumula velocidad.
   - En plena caída, mueve el naranja al **muro claro** (a media altura o más) y sales disparado sobre el foso de pinchos.
   - O muévelo al **piso claro del fondo** y sales disparado hacia arriba, hasta la repisa de la **Meta**.

## Nivel 1: Grutas (jugable)
La escena `Assets/_Juego/Scenes/Nivel1_Grutas.unity` se genera sola la primera vez que abres el proyecto con este parche
(o con **Purr-tales → Construir Nivel 1 (Grutas)**) a partir de `Assets/_Juego/Levels/Nivel1/Nivel1_Salas.json`.
Queda en Build Settings, así que el nodo **Grutas** del mapa ya la abre.

- **24 salas** estilo Celeste: la cámara se queda dentro de cada sala y se desliza al cruzar a la siguiente; al entrar a una sala
  el respawn pasa a su farol. Checkpoints extra a mitad de las salas 15, 16 y 22.
- **R** (o Y/Norte en gamepad) reinicia la sala en cualquier momento. **Esc** abre la pausa.
- **Vista táctica:** mantén **Tab** (o R3 en el control) y la cámara se aleja hasta mostrar la sala completa, con lo de fuera
  oscurecido. Sirve para planear y para apuntar portales a superficies que no caben en la pantalla; el juego no se pausa.
  Se ajusta en `Main Camera → RoomCamera → Vista táctica` (tamaño máximo, margen, velocidad).
- La pistola de portales está guardada hasta tomar el **Cascabel Arcano** (sala 10).
- **Murciélago**: tocarlo mata; atravesarlo con el dash lo derrota y recarga el dash. **Baba**: caerle encima rebota y recarga.
- En la sala 10 hay un **murciélago de práctica** (brillo cian): tocarlo sin dash solo te empuja y revive solo a los 1.6 s,
  para practicar antes de los que sí matan (salas 13 y 14). La primera vez que aparece cada enemigo sale un aviso corto
  (se apagan con `LevelDirector → Show Encounter Hints`). En el JSON se marca con `b`.
- **10 gemas**; la meta (Corazón de la Gruta, sala 24) guarda gemas, tiempo y muertes y regresa al mapa.
- Arte animado: pinchos de cristal con destello (los del techo son de amatista), ácido con burbujas y halo,
  pared húmeda azul con gotas, superficie de portal, enredaderas, hongos y cristales que se mueven, goteras,
  faroles de checkpoint, motas de luz con el color de cada zona y fondo parallax de 4 capas.
- Para probar una sala suelta: en la pausa usa **IR A SALA**, o en `GameSystems → LevelDirector → Start Room Id`
  escribe el número (por ejemplo `17`).
- Para cambiar el diseño: edita `Docs/Nivel1_v2/verificacion/salas.py`, corre `python3 verify.py`, exporta con
  `python3 export_unity.py` y vuelve a construir la escena desde el menú.

El plano (tabla, mapas ASCII, notas y la verificación de cada sala) está en `Docs/Nivel1_v2/`.

## Nivel 2: La Torre (plano rediseñado)
El plano está en `Docs/Nivel2/` (`Plano_Nivel2.md`, renders por sala y por zona, hoja de caras B y plano general):
42 salas en 6 zonas más 6 caras B opcionales, con la velocidad y los portales como protagonistas. Cada sala se verificó
en un simulador que reproduce la física del gato (wavedash, hyperdash y wall bounce incluidos), todas las piezas de la
torre y 12 elementos nuevos: runa de impulso, senda y velo de prisa, escarcha lunar, espejo arcano, burbuja de éter,
cañón de campana, bloque de eco, gong de prisa con rejas rúnicas, llave de bronce, zona de levedad y campanillas fugaces.
Los datos para el constructor de Unity están en `Assets/_Juego/Levels/Nivel2/Nivel2_Salas.json` (con entidades, caras B,
metas de tiempo y la especificación de valores). La escena jugable es `Assets/_Juego/Scenes/Nivel2_Torre.unity`: se construye
sola al abrir el proyecto (o con **Purr-tales / Construir Nivel 2 (Torre)**) y queda en Build Settings, así que el nodo
**Torre** del mapa ya la abre. Las piezas viven en `Assets/_Juego/Scripts/Torre/`. Los valores de cada pieza
están en `Docs/Nivel2/README.md`. El arte nuevo (fondos de interior por zona, versión v2 de las piezas existentes y los
elementos nuevos, cada PNG con su `_reglas.json`) está en `Assets/_Juego/Art/Purr-tales/Nivel2_Torre/Interior` y
`Nivel2_Torre/Piezas_v2`, y se regenera con `Docs/Nivel2/arte/genera_arte_torre.py`.

| Capa | Uso |
|---|---|
| `OneWay` | Andamios de madera: se pisan desde arriba y se atraviesan desde abajo; el rayo del portal pasa por ellos. |
| `RayPass` | Rejas, senda de prisa y velo de prisa de la Torre: el gato choca con ellos y el rayo del portal los atraviesa. |

## Nivel 3: La Fortaleza y el final
La escena `Assets/_Juego/Scenes/Nivel3_Fortaleza.unity` se construye sola (o con **Purr-tales / Construir Nivel 3**) a partir
de `Assets/_Juego/Levels/Nivel3/Nivel3_Salas.json`; el plano está en `Docs/Nivel3/`. 20 salas en 4 zonas con cráneos que
recargan el dash, orbes oscuros, conductos de energía y plataformas que se desmoronan.

- **Jefe final (Sala 19, El Villano):** tiene un escudo que mata al tocarlo. Sus hechizos (orbes rastreadores, lluvia de
  meteoros, abanicos y ráfagas de saetas) **cruzan los portales**: el que sale por un portal queda devuelto, lo persigue y le
  rompe el escudo. Con el escudo roto queda aturdido unos segundos: atravesarlo con dash es un golpe.
  Fase 1 (2 golpes), Fase 2 furioso (2) y **Forma Verdadera** (3 golpes, escudo doble, ondas de choque que hay que saltar).
  Morir repite solo la fase en curso.
- **Final (Sala 20):** la Hechicera espera junto al altar. Al llegar con ella lanza su hechizo, el gato se convierte en
  **hechicero** (se puede seguir caminando con la nueva forma) y aparece la tarjeta de **FIN** con gemas, muertes, tiempo y
  créditos. Enter / Y regresa al menú principal y el juego queda marcado como terminado.

## Decisiones de diseño
- **Sin vidas ni Game Over.** En la planeación se dejó como opcional un sistema de vidas. El juego final usa reaparición
  instantánea e infinita en el último farol más un contador de muertes, como Celeste y Super Meat Boy. Con más de 90 salas
  técnicas, caras B y un jefe de 3 fases, perder el avance al acabarse las vidas solo agregaría frustración artificial: en
  las pruebas de juego la dificultad de precisión funciona con reintentos inmediatos (menos de 0.2 s), y el reto de maestría
  lo dan el contador de muertes, las mejores marcas y las gemas de cada nivel.
