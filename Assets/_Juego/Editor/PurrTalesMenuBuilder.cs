#if UNITY_EDITOR
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace PurrTales.EditorTools
{
    /// <summary>
    /// Genera las escenas MenuPrincipal (pantalla de inicio) y Mapa (selección de nivel en la montaña),
    /// la fuente bitmap y los recursos de transición. Lo ejecuta PurrTalesMenuAutoSetup una sola vez;
    /// después las escenas son assets normales y se pueden editar a mano.
    /// Para regenerarlas: menú "Purr-tales / Reconstruir Menú y Mapa".
    /// </summary>
    public static class PurrTalesMenuBuilder
    {
        const string UiRoot = "Assets/_Juego/Art/Purr-tales/UI";
        const string KeyArtPath = UiRoot + "/MainScreen/UI_KeyArt_Fondo.png";
        const string LogoPath = UiRoot + "/MainScreen/Componentes/12_Logo.png";
        const string ButtonsPath = UiRoot + "/UI_Botones_9slice.png";
        const string PanelsPath = UiRoot + "/UI_Paneles_9slice.png";
        const string CursorPath = UiRoot + "/UI_Cursor_Pata.png";
        const string FontTexPath = UiRoot + "/UI_Fuente_5x7.png";
        const string MapPath = UiRoot + "/Mapa/UI_Mapa_Montana.png";
        const string NodesPath = UiRoot + "/Mapa/UI_Mapa_Nodos.png";
        const string MapCatPath = UiRoot + "/Mapa/UI_Mapa_Gato.png";
        const string DotsPath = UiRoot + "/Mapa/UI_Mapa_Puntos_Camino.png";
        const string TransitionPath = UiRoot + "/Pantallas/UI_Transicion_Pata.png";
        const string LoadingPath = UiRoot + "/Pantallas/UI_Pantalla_Carga.png";
        const string SelectorPath = UiRoot + "/Pantallas/UI_Selector_Nivel.png";
        const string BadgesPath = UiRoot + "/Pantallas/UI_Insignias_Niveles.png";

        static readonly string[] AllTextures =
        {
            KeyArtPath, LogoPath, ButtonsPath, PanelsPath, CursorPath, FontTexPath,
            MapPath, NodesPath, MapCatPath, DotsPath, TransitionPath, LoadingPath, SelectorPath, BadgesPath
        };

        const string SceneDir = "Assets/_Juego/Scenes";
        public const string MenuScenePath = SceneDir + "/" + LevelCatalog.MainMenuScene + ".unity";
        public const string MapScenePath = SceneDir + "/" + LevelCatalog.MapScene + ".unity";
        const string ResourcesDir = "Assets/_Juego/Resources";
        const string SceneFlowAssetPath = ResourcesDir + "/PurrTalesSceneFlow.asset";
        const string UiDataDir = "Assets/_Juego/UI";
        const string FontAssetPath = UiDataDir + "/Fuente_Pixel_5x7.asset";
        const string SpriteMatPath = "Assets/_Juego/Generated/PurrTales_SpriteUnlit.mat";

        const float PPU = 16f;
        static readonly Vector2 MenuRes = new Vector2(384f, 216f);
        static readonly Vector2 MapRes = new Vector2(320f, 180f);

        // Paleta del proyecto
        static readonly Color Dark = Hex("110523");
        static readonly Color Gold = Hex("FFF1A8");
        static readonly Color Amber = Hex("F3C53C");
        static readonly Color Lavender = Hex("DCD6E8");
        static readonly Color Dim = Hex("A49BB5");

        class Shared
        {
            public Sprite[] keyArt, logo, buttons, panels, cursor, map, nodes, mapCat, dots, transition, loading, selector, badges;
            public BitmapFont font;
            public Material spriteMat;
        }

        // =====================================================================
        // Menús del editor
        // =====================================================================

        [MenuItem("Purr-tales/Reconstruir Menú y Mapa", false, 10)]
        public static void RebuildFromMenu()
        {
            if (EditorApplication.isPlayingOrWillChangePlaymode) return;
            bool exists = File.Exists(MenuScenePath) || File.Exists(MapScenePath);
            if (exists && !EditorUtility.DisplayDialog("Purr-tales",
                    "Se regenerarán MenuPrincipal y Mapa desde cero (se pierden los cambios hechos a mano en esas dos escenas).\n\n¿Continuar?",
                    "Reconstruir", "Cancelar"))
                return;
            if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
            if (Build() && exists) EditorUtility.DisplayDialog("Purr-tales", "Menú principal y mapa regenerados.", "OK");
        }

        [MenuItem("Purr-tales/Abrir Menú Principal", false, 11)]
        public static void OpenMainMenu()
        {
            if (!File.Exists(MenuScenePath)) { Build(); return; }
            if (EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) EditorSceneManager.OpenScene(MenuScenePath);
        }

        [MenuItem("Purr-tales/Borrar Progreso Guardado", false, 30)]
        public static void ResetProgress()
        {
            if (EditorUtility.DisplayDialog("Purr-tales", "¿Borrar niveles completados y récords guardados?", "Borrar", "Cancelar"))
                GameProgress.ResetAll();
        }

        [MenuItem("Purr-tales/Reconstruir Menú y Mapa", true)]
        static bool ValidateRebuild()
        {
            return !EditorApplication.isPlaying;
        }

        // =====================================================================
        // Construcción
        // =====================================================================

        public static bool Build()
        {
            try
            {
                EditorUtility.DisplayProgressBar("Purr-tales", "Configurando sprites de UI...", 0.1f);
                EnsureFolder("Assets/_Juego", "Scenes");
                EnsureFolder("Assets/_Juego", "Resources");
                EnsureFolder("Assets/_Juego", "UI");

                foreach (string p in AllTextures)
                {
                    if (!File.Exists(p)) throw new FileNotFoundException("Falta la textura " + p);
                }
                PurrTalesArtSetup.ConfigureTextures(AllTextures);

                Shared s = LoadShared();

                EditorUtility.DisplayProgressBar("Purr-tales", "Creando transición y pantalla de carga...", 0.3f);
                CreateSceneFlowSettings(s);

                EditorUtility.DisplayProgressBar("Purr-tales", "Construyendo menú principal...", 0.5f);
                BuildMenuScene(s);

                EditorUtility.DisplayProgressBar("Purr-tales", "Construyendo mapa...", 0.75f);
                BuildMapScene(s);

                UpdateBuildSettings();
                AssetDatabase.SaveAssets();
                EditorSceneManager.OpenScene(MenuScenePath);
                Debug.Log("[PurrTales] Menú principal y mapa listos. La escena de arranque es " + MenuScenePath + ".");
                return true;
            }
            catch (Exception e)
            {
                Debug.LogError("[PurrTales] No se pudo construir el menú/mapa: " + e);
                return false;
            }
            finally
            {
                EditorUtility.ClearProgressBar();
            }
        }

        /// <summary>Regenera solo MenuPrincipal.unity (el mapa no se toca). Lo usa la integración v2 del menú.</summary>
        public static bool BuildMainMenuOnly()
        {
            try
            {
                EditorUtility.DisplayProgressBar("Purr-tales", "Construyendo menú principal...", 0.5f);
                foreach (string p in AllTextures)
                {
                    if (!File.Exists(p)) throw new FileNotFoundException("Falta la textura " + p);
                }
                PurrTalesArtSetup.ConfigureTextures(AllTextures);
                Shared s = LoadShared();
                BuildMenuScene(s);
                UpdateBuildSettings();
                AssetDatabase.SaveAssets();
                EditorSceneManager.OpenScene(MenuScenePath);
                Debug.Log("[PurrTales] Menú principal regenerado (7 botones y 5 opciones).");
                return true;
            }
            catch (Exception e)
            {
                Debug.LogError("[PurrTales] No se pudo regenerar el menú principal: " + e);
                return false;
            }
            finally
            {
                EditorUtility.ClearProgressBar();
            }
        }

        static void EnsureFolder(string parent, string name)
        {
            if (!AssetDatabase.IsValidFolder(parent + "/" + name)) AssetDatabase.CreateFolder(parent, name);
        }

        static Shared LoadShared()
        {
            var s = new Shared
            {
                keyArt = LoadSlices(KeyArtPath, 24),
                logo = LoadSlices(LogoPath, 1),
                buttons = LoadSlices(ButtonsPath, 4),
                panels = LoadSlices(PanelsPath, 1),
                cursor = LoadSlices(CursorPath, 4),
                map = LoadSlices(MapPath, 8),
                nodes = LoadSlices(NodesPath, 16),
                mapCat = LoadSlices(MapCatPath, 8),
                dots = LoadSlices(DotsPath, 2),
                transition = LoadSlices(TransitionPath, 10),
                loading = LoadSlices(LoadingPath, 12),
                selector = LoadSlices(SelectorPath, 4),
                badges = LoadSlices(BadgesPath, 6),
            };

            Sprite[] glyphs = LoadSlices(FontTexPath, 64);
            s.font = AssetDatabase.LoadAssetAtPath<BitmapFont>(FontAssetPath);
            if (s.font == null)
            {
                s.font = ScriptableObject.CreateInstance<BitmapFont>();
                AssetDatabase.CreateAsset(s.font, FontAssetPath);
            }
            s.font.glyphs = glyphs;
            s.font.cellWidth = 6;
            s.font.cellHeight = 10;
            s.font.advance = 6;
            s.font.pixelsPerUnit = PPU;
            EditorUtility.SetDirty(s.font);

            s.spriteMat = AssetDatabase.LoadAssetAtPath<Material>(SpriteMatPath);
            if (s.spriteMat == null)
            {
                Shader sh = Shader.Find("Universal Render Pipeline/2D/Sprite-Unlit-Default");
                if (sh == null) sh = Shader.Find("Sprites/Default");
                s.spriteMat = new Material(sh);
                AssetDatabase.CreateAsset(s.spriteMat, SpriteMatPath);
            }
            return s;
        }

        /// <summary>Sprites recortados de una textura, ordenados por el índice del nombre (Nombre_0, Nombre_1...).</summary>
        static Sprite[] LoadSlices(string path, int minCount)
        {
            Sprite[] sprites = AssetDatabase.LoadAllAssetsAtPath(path).OfType<Sprite>()
                .OrderBy(sp => SliceIndex(sp.name)).ToArray();
            if (sprites.Length < minCount)
                throw new Exception("La textura " + path + " tiene " + sprites.Length + " sprites (se esperaban al menos " + minCount + ").");
            return sprites;
        }

        static int SliceIndex(string spriteName)
        {
            int us = spriteName.LastIndexOf('_');
            int n;
            if (us >= 0 && int.TryParse(spriteName.Substring(us + 1), out n)) return n;
            return 0;
        }

        static void CreateSceneFlowSettings(Shared s)
        {
            var settings = AssetDatabase.LoadAssetAtPath<SceneFlowSettings>(SceneFlowAssetPath);
            if (settings == null)
            {
                settings = ScriptableObject.CreateInstance<SceneFlowSettings>();
                AssetDatabase.CreateAsset(settings, SceneFlowAssetPath);
            }
            settings.closeFrames = s.transition.Take(5).ToArray();
            settings.openFrames = s.transition.Skip(5).Take(5).ToArray();
            settings.closeDurations = new[] { 0.04f, 0.04f, 0.04f, 0.04f, 0.12f };
            settings.openDurations = new[] { 0.06f, 0.04f, 0.04f, 0.04f, 0.04f };
            settings.loadingFrames = s.loading.Take(12).ToArray();
            settings.loadingFrameDuration = 0.12f;
            EditorUtility.SetDirty(settings);
        }

        static void UpdateBuildSettings()
        {
            var list = new List<EditorBuildSettingsScene>
            {
                new EditorBuildSettingsScene(MenuScenePath, true),
                new EditorBuildSettingsScene(MapScenePath, true),
            };
            foreach (EditorBuildSettingsScene sc in EditorBuildSettings.scenes)
            {
                if (sc.path == MenuScenePath || sc.path == MapScenePath) continue;
                list.Add(sc);
            }
            EditorBuildSettings.scenes = list.ToArray();
        }

        // =====================================================================
        // Pantalla de inicio (384x216)
        // =====================================================================

        static void BuildMenuScene(Shared s)
        {
            Scene scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            Camera cam = CreateCamera(MenuRes);

            // Fondo animado (key art: cielo, montañas, torre, nieve y el gato) + logo.
            SpriteRenderer bg = NewSprite(null, "Fondo_KeyArt", s.keyArt[0], Vector3.zero, 0, s);
            Animate(bg, s.keyArt, 0.12f);
            NewSprite(null, "Logo", s.logo[0], Vector3.zero, 5, s);

            var controllerGo = new GameObject("MenuController");
            var controller = controllerGo.AddComponent<MainMenuController>();

            // ---- Menú principal (layout igual al arte de referencia 13_Menu) ----
            var mainRoot = new GameObject("Menu_Principal");
            PixelMenu main = mainRoot.AddComponent<PixelMenu>();
            // 7 botones: CONTINUAR, NUEVA PARTIDA, MAPA DE NIVELES, OPCIONES, CONTROLES, CRÉDITOS, SALIR
            string[] labels = MainMenuController.MainLabels;
            float top = MainMenuController.ButtonTopPx, step = MainMenuController.ButtonStepPx, bh = MainMenuController.ButtonHeightPx;
            var items = new MenuButtonView[labels.Length];
            for (int i = 0; i < labels.Length; i++)
                items[i] = CreateButton(mainRoot.transform, "Boton_" + labels[i], labels[i], new Rect(192, top + step * i, 104, bh), MenuRes, 10, s);
            main.items = items;
            main.cursor = CreateCursor(mainRoot.transform, MenuRes, 181, top + bh * 0.5f, s);
            main.pointerCamera = cam;

            // ---- Opciones ----
            var optRoot = new GameObject("Panel_Opciones");
            NewSliced(optRoot.transform, "Panel", s.panels[0], new Rect(176, 58, 192, 124), MenuRes, 8, s);
            NewText(optRoot.transform, "Titulo", "OPCIONES", 272, 64, PixelTextAlign.Center, Gold, 12, MenuRes, s);
            PixelMenu opt = optRoot.AddComponent<PixelMenu>();
            // PANTALLA, GENERAL, MÚSICA, EFECTOS y VOLVER: botones de 16 px cada 17 px (igual que en Play)
            opt.items = new[]
            {
                CreateButton(optRoot.transform, "Boton_Pantalla", "PANTALLA: COMPLETA", new Rect(192, 80, 160, 16), MenuRes, 10, s),
                CreateButton(optRoot.transform, "Boton_Volumen", "GENERAL: 100%", new Rect(192, 97, 160, 16), MenuRes, 10, s),
                CreateButton(optRoot.transform, "Boton_Musica", "MÚSICA: 100%", new Rect(192, 114, 160, 16), MenuRes, 10, s),
                CreateButton(optRoot.transform, "Boton_Efectos", "EFECTOS: 100%", new Rect(192, 131, 160, 16), MenuRes, 10, s),
                CreateButton(optRoot.transform, "Boton_Volver", "VOLVER", new Rect(192, 148, 160, 16), MenuRes, 10, s),
            };
            opt.cursor = CreateCursor(optRoot.transform, MenuRes, 181, 88, s);
            opt.pointerCamera = cam;
            NewText(optRoot.transform, "Ayuda", "A/D: AJUSTAR  -  ESC: VOLVER", 272, 168, PixelTextAlign.Center, Dim, 12, MenuRes, s);
            optRoot.SetActive(false);

            // ---- Créditos ----
            var credRoot = new GameObject("Panel_Creditos");
            NewSliced(credRoot.transform, "Panel", s.panels[0], new Rect(158, 50, 222, 160), MenuRes, 8, s);
            float cx = 269f;
            NewText(credRoot.transform, "Titulo", "CRÉDITOS", cx, 56, PixelTextAlign.Center, Gold, 12, MenuRes, s);
            NewText(credRoot.transform, "Desarrollo", "DESARROLLO", cx, 72, PixelTextAlign.Center, Dim, 12, MenuRes, s);
            string[] team =
            {
                "OSCAR EMILIANO ALVARADO AGUILAR",
                "GUSTAVO ANGEL CONTRERAS LOPEZ",
                "MIGUEL ANGEL SANCHEZ TAPIA",
                "ISAAC ESAU VELASQUEZ ONTIVEROS",
            };
            for (int i = 0; i < team.Length; i++)
                NewText(credRoot.transform, "Integrante_" + (i + 1), team[i], cx, 84 + 11 * i, PixelTextAlign.Center, Lavender, 12, MenuRes, s);
            NewText(credRoot.transform, "Profesor_Titulo", "PROFESOR", cx, 132, PixelTextAlign.Center, Dim, 12, MenuRes, s);
            NewText(credRoot.transform, "Profesor", "JOSÉ JAIME MARAVILLA JUÁREZ", cx, 143, PixelTextAlign.Center, Lavender, 12, MenuRes, s);
            NewText(credRoot.transform, "Universidad", "UNIVERSIDAD TECNOLÓGICA DE TORREÓN", cx, 159, PixelTextAlign.Center, Amber, 12, MenuRes, s);
            PixelMenu cred = credRoot.AddComponent<PixelMenu>();
            cred.items = new[] { CreateButton(credRoot.transform, "Boton_Volver", "VOLVER", new Rect(229, 180, 80, 20), MenuRes, 10, s) };
            cred.cursor = CreateCursor(credRoot.transform, MenuRes, 218, 190, s);
            cred.pointerCamera = cam;
            credRoot.SetActive(false);

            controller.mainMenu = main;
            controller.mainMenuRoot = mainRoot;
            controller.optionsRoot = optRoot;
            controller.optionsMenu = opt;
            controller.creditsRoot = credRoot;
            controller.creditsMenu = cred;
            controller.mapScene = LevelCatalog.MapScene;

            EditorSceneManager.MarkSceneDirty(scene);
            EditorSceneManager.SaveScene(scene, MenuScenePath);
        }

        // =====================================================================
        // Mapa (320x180, coordenadas de UI_Mapa_Montana_datos.json)
        // =====================================================================

        static readonly string[] NodeIds = { "Inicio", "Nivel1_Grutas", "Nivel2_Torre", "Nivel3_Fortaleza" };
        static readonly Vector2[] NodePx = { new Vector2(160, 149), new Vector2(120, 124), new Vector2(184, 101), new Vector2(160, 48) };

        static readonly Vector2[][] PathWaypoints =
        {
            new[] { V(160, 149), V(152, 145), V(144, 141), V(136, 137), V(128, 128), V(120, 124) },
            new[] { V(120, 124), V(128, 110), V(136, 106), V(144, 110), V(160, 110), V(176, 110), V(184, 101) },
            new[] { V(184, 101), V(176, 97), V(168, 88), V(168, 70), V(160, 56), V(160, 48) },
        };

        static readonly Vector2[][] PathDots =
        {
            new[] { V(156, 147), V(152, 145), V(148, 143), V(144, 141), V(140, 139), V(136, 137), V(132, 132), V(128, 128), V(124, 126) },
            new[] { V(124, 117), V(128, 110), V(132, 108), V(136, 106), V(140, 108), V(144, 110), V(152, 110), V(160, 110), V(168, 110), V(176, 110), V(180, 105) },
            new[] { V(180, 99), V(176, 97), V(172, 92), V(168, 88), V(168, 79), V(168, 70), V(164, 63), V(160, 56), V(160, 52) },
        };

        static void BuildMapScene(Shared s)
        {
            Scene scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            Camera cam = CreateCamera(MapRes);

            var root = new GameObject("Mapa");
            LevelMapController map = root.AddComponent<LevelMapController>();
            map.mapSizePx = MapRes;
            map.pixelsPerUnit = PPU;
            map.mapCamera = cam;

            SpriteRenderer bg = NewSprite(root.transform, "Fondo_Montana", s.map[0], Vector3.zero, 0, s);
            Animate(bg, s.map, 0.18f);

            // Caminos
            var pathsRoot = new GameObject("Caminos").transform;
            pathsRoot.SetParent(root.transform, false);
            var paths = new MapPath[PathWaypoints.Length];
            for (int p = 0; p < PathWaypoints.Length; p++)
            {
                var dots = new SpriteRenderer[PathDots[p].Length];
                for (int d = 0; d < dots.Length; d++)
                    dots[d] = NewSprite(pathsRoot, "Punto_" + p + "_" + d, s.dots[1], Px(PathDots[p][d], MapRes), 2, s);
                paths[p] = new MapPath { fromNode = p, toNode = p + 1, waypoints = PathWaypoints[p], dots = dots };
            }
            map.paths = paths;
            map.dotUnlocked = s.dots[0];
            map.dotLocked = s.dots[1];

            // Nodos
            var nodesRoot = new GameObject("Nodos").transform;
            nodesRoot.SetParent(root.transform, false);
            var nodes = new MapNode[NodeIds.Length];
            for (int i = 0; i < nodes.Length; i++)
            {
                SpriteRenderer r = NewSprite(nodesRoot, "Nodo_" + NodeIds[i], s.nodes[i == 0 ? LevelMapController.NodeStart : LevelMapController.NodeAvailable], Px(NodePx[i], MapRes), 3, s);
                nodes[i] = new MapNode { id = NodeIds[i], levelNumber = i, pixel = NodePx[i], renderer = r };
            }
            map.nodes = nodes;
            map.nodeSprites = s.nodes.Take(16).ToArray();

            // Gato
            map.cat = NewSprite(root.transform, "Gato", s.mapCat[6], Px(NodePx[1], MapRes), 10, s);
            map.catSprites = s.mapCat.Take(8).ToArray();

            // Panel de información (arriba a la izquierda, sobre el cielo)
            var panel = new GameObject("Panel_Nivel").transform;
            panel.SetParent(root.transform, false);
            NewSliced(panel, "Panel", s.panels[0], new Rect(4, 4, 140, 64), MapRes, 20, s);
            var badgeGroup = new GameObject("Insignia");
            badgeGroup.transform.SetParent(panel, false);
            SpriteRenderer badge = NewSprite(badgeGroup.transform, "Insignia_Nivel", s.badges[0], Px(V(34, 36), MapRes), 21, s);
            SpriteRenderer selector = NewSprite(badgeGroup.transform, "Selector", s.selector[0], Px(V(34, 36), MapRes), 22, s);
            Animate(selector, s.selector.Take(4).ToArray(), 0.12f);

            map.titleText = NewText(panel, "Titulo", "NIVEL 1", 66, 9, PixelTextAlign.Left, Amber, 23, MapRes, s);
            map.nameText = NewText(panel, "Nombre", "GRUTAS", 66, 20, PixelTextAlign.Left, Color.white, 23, MapRes, s);
            map.statusText = NewText(panel, "Estado", "DISPONIBLE", 66, 32, PixelTextAlign.Left, Amber, 23, MapRes, s);
            map.statLine1 = NewText(panel, "Dato_1", "", 66, 44, PixelTextAlign.Left, Dim, 23, MapRes, s);
            map.statLine2 = NewText(panel, "Dato_2", "", 66, 54, PixelTextAlign.Left, Dim, 23, MapRes, s);
            map.badge = badge;
            map.badgeSprites = s.badges.Take(6).ToArray();
            map.badgeGroup = badgeGroup;

            NewText(root.transform, "Ayuda", "A/D: MOVER  -  ENTER: JUGAR  -  ESC: MENÚ", 160, 168, PixelTextAlign.Center, Lavender, 23, MapRes, s);

            EditorSceneManager.MarkSceneDirty(scene);
            EditorSceneManager.SaveScene(scene, MapScenePath);
        }

        // =====================================================================
        // Utilidades
        // =====================================================================

        static Vector2 V(float x, float y)
        {
            return new Vector2(x, y);
        }

        /// <summary>Píxel de pantalla (origen arriba-izquierda) a mundo, con la imagen centrada en el origen.</summary>
        static Vector3 Px(Vector2 px, Vector2 res)
        {
            return new Vector3((px.x - res.x * 0.5f) / PPU, (res.y * 0.5f - px.y) / PPU, 0f);
        }

        static Camera CreateCamera(Vector2 res)
        {
            var go = new GameObject("Main Camera");
            go.tag = "MainCamera";
            var cam = go.AddComponent<Camera>();
            cam.orthographic = true;
            cam.orthographicSize = res.y / PPU * 0.5f;
            cam.clearFlags = CameraClearFlags.SolidColor;
            cam.backgroundColor = Dark;
            cam.nearClipPlane = 0.3f;
            cam.farClipPlane = 100f;
            go.transform.position = new Vector3(0f, 0f, -10f);
            go.AddComponent<AudioListener>();
            return cam;
        }

        static SpriteRenderer NewSprite(Transform parent, string name, Sprite sprite, Vector3 position, int order, Shared s)
        {
            var go = new GameObject(name);
            if (parent != null) go.transform.SetParent(parent, false);
            go.transform.position = position;
            var sr = go.AddComponent<SpriteRenderer>();
            sr.sprite = sprite;
            sr.sortingOrder = order;
            sr.sharedMaterial = s.spriteMat;
            return sr;
        }

        static SpriteRenderer NewSliced(Transform parent, string name, Sprite sprite, Rect rectPx, Vector2 res, int order, Shared s)
        {
            SpriteRenderer sr = NewSprite(parent, name, sprite, Px(rectPx.center, res), order, s);
            sr.drawMode = SpriteDrawMode.Sliced;
            sr.size = new Vector2(rectPx.width / PPU, rectPx.height / PPU);
            return sr;
        }

        static void Animate(SpriteRenderer sr, Sprite[] frames, float duration)
        {
            var anim = sr.gameObject.AddComponent<SpriteFrameAnimator>();
            anim.frames = frames;
            anim.frameDuration = duration;
            anim.loop = true;
            anim.useUnscaledTime = true;
        }

        /// <summary>Texto con la parte superior de la celda en <paramref name="topPx"/>.</summary>
        static PixelText NewText(Transform parent, string name, string text, float xPx, float topPx, PixelTextAlign align,
            Color color, int order, Vector2 res, Shared s)
        {
            var go = new GameObject(name);
            if (parent != null) go.transform.SetParent(parent, false);
            go.transform.position = Px(new Vector2(xPx, topPx + s.font.cellHeight * 0.5f), res);
            var t = go.AddComponent<PixelText>();
            t.font = s.font;
            t.text = text;
            t.color = color;
            t.alignment = align;
            t.sortingOrder = order;
            t.material = s.spriteMat;
            return t;
        }

        static MenuButtonView CreateButton(Transform parent, string name, string label, Rect rectPx, Vector2 res, int order, Shared s)
        {
            var go = new GameObject(name);
            go.transform.SetParent(parent, false);
            go.transform.position = Px(rectPx.center, res);

            SpriteRenderer bg = NewSliced(go.transform, "Fondo", s.buttons[0], rectPx, res, order, s);
            PixelText text = NewText(go.transform, "Texto", label, rectPx.center.x, rectPx.y + (rectPx.height - s.font.cellHeight) * 0.5f,
                PixelTextAlign.Center, Lavender, order + 1, res, s);

            var view = go.AddComponent<MenuButtonView>();
            view.background = bg;
            view.label = text;
            view.normalSprite = s.buttons[0];
            view.selectedSprite = s.buttons[1];
            view.pressedSprite = s.buttons[2];
            view.disabledSprite = s.buttons[3];
            view.normalTextColor = Lavender;
            view.selectedTextColor = Gold;
            view.disabledTextColor = Dim;
            return view;
        }

        static Transform CreateCursor(Transform parent, Vector2 res, float xPx, float yPx, Shared s)
        {
            SpriteRenderer sr = NewSprite(parent, "Cursor_Pata", s.cursor[0], Px(new Vector2(xPx, yPx), res), 14, s);
            Animate(sr, s.cursor.Take(4).ToArray(), 0.12f);
            return sr.transform;
        }

        static Color Hex(string hex)
        {
            Color c;
            ColorUtility.TryParseHtmlString("#" + hex, out c);
            return c;
        }
    }
}
#endif
