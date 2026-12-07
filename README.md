# Purr-tales

Plataformero 2D de precisión en Unity, inspirado en Celeste, Super Meat Boy y Portal.
Integradora — Ingeniería en Desarrollo y Gestión de Software, UTT.

## Abrir el proyecto
1. Unity Hub → **Add → Add project from disk** → selecciona esta carpeta.
2. Versión de Unity: **6000.0.83f1** (cualquier Unity 6000.0.x debería funcionar).
3. Al abrirlo por primera vez se generan solas las escenas **MenuPrincipal** y **Mapa** y queda abierta la pantalla de inicio. Dale **▶ Play**.

## Flujo del juego
```
MenuPrincipal ──JUGAR──▶ Mapa ──ENTER en un nivel──▶ Nivel ──Meta──▶ Mapa (siguiente nivel desbloqueado)
      ▲                    │                           │
      └──────ESC───────────┘                           └──ESC──▶ Mapa
```
- **MenuPrincipal**: JUGAR, OPCIONES (pantalla completa, volumen), CRÉDITOS, SALIR. Teclado, gamepad o mouse.
- **Mapa**: el gato camina por la montaña entre Inicio → Grutas → Torre → Fortaleza. A/D (o flechas) para moverse, Enter para entrar y Esc para volver. También se puede hacer clic en un nodo.
- Los niveles se desbloquean en orden y el progreso se guarda en PlayerPrefs (menú **Purr-tales → Borrar Progreso Guardado** para reiniciarlo).
- Mientras no exista `Nivel1_Grutas`, el mapa abre `PurrTales_Prueba` como Nivel 1.
- Entre escenas se usa la transición de patita (`UI_Transicion_Pata`) y, si la carga tarda, la pantalla *Cargando*.

### Agregar un nivel nuevo
1. Crea la escena (por ejemplo `Assets/_Juego/Scenes/Nivel1_Grutas.unity`) con un `LevelGoal` al final.
2. Agrégala en **File → Build Settings**.
3. Revisa que el nombre coincida con `LevelCatalog.cs` (ya están registrados `Nivel1_Grutas`, `Nivel2_Torre` y `Nivel3_Fortaleza`).

## Controles
| Acción | Teclado / Mouse | Gamepad |
|---|---|---|
| Mover | A/D o ←/→ | Stick izq. |
| Saltar (mantener = más alto) | Espacio | A / Sur |
| Dash en 8 direcciones | Shift (+ dirección) | RB |
| Portal azul / naranja | Clic izq. / Clic der. | LT / RT (apuntar con stick der.) |

## Estructura
```
Assets/
  _Juego/
    Scripts/
      Player/    PlayerInputReader, PlayerMovement, PlayerDash, PlayerDeathHandler
      Portals/   Portal, PortalManager, PortalGun, PortalTraveler
      Systems/   CheckpointManager, Checkpoint, CameraFollow, GameHUD, LevelGoal, GameLayers,
                 SceneFlow (+Settings), LevelCatalog, GameProgress, AutoDestroyVFX
      UI/        MainMenuController, LevelMapController, PixelMenu, MenuButtonView, PixelText,
                 BitmapFont, SpriteFrameAnimator, MenuInput
    Editor/      PurrTalesMenuBuilder (menú y mapa), PurrTalesArtSetup (integración de arte),
                 PurrTalesSceneBuilder (escena de prueba), autosetups de primer arranque
    Scenes/      MenuPrincipal, Mapa, PurrTales_Prueba
    Resources/   PurrTalesSceneFlow (transición y pantalla de carga)
    UI/          Fuente_Pixel_5x7 (fuente bitmap)
    Art/         arte del juego (UI/MainScreen = pantalla de inicio)
Docs/
  Nivel1/        plano del Nivel 1: imágenes por sala y capítulo, ASCII y JSON
```

## Menú `Purr-tales`
- **Reconstruir Menú y Mapa** / **Abrir Menú Principal**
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
- **R** (o Y/Norte en gamepad) reinicia la sala en cualquier momento. **Esc** vuelve al mapa.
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
- Para probar una sala suelta: en `GameSystems → LevelDirector → Start Room Id` escribe el número (por ejemplo `17`).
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
