#if UNITY_EDITOR
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.Tilemaps;
using Object = UnityEngine.Object;
using Random = System.Random;

namespace PurrTales.EditorTools
{
    /// <summary>
    /// Construye la escena jugable del Nivel 1 (Grutas) a partir de Levels/Nivel1/Nivel1_Salas.json
    /// (las 24 salas del plano v2, verificadas en el simulador):
    ///  · Tilemaps con autotile (roca, pared húmeda animada, superficie de portal animada, madera one-way,
    ///    pinchos de cristal animados, ácido animado y decoración animada).
    ///  · Colisiones por capa: Ground / Wall / PortalSurface (composite), OneWay (effector) y Hazard
    ///    (pinchos de medio tile del lado de la base, ácido al 85 %, vacío bajo los fosos).
    ///  · Salas estilo Celeste (RoomZone) con cámara por sala, respawn al entrar y checkpoints-farol.
    ///  · Murciélagos, babas, gemas, Cascabel Arcano, meta, goteras, burbujas, halos, motas y parallax.
    /// Reutiliza el Player, los portales y los sistemas de la escena de prueba (ya configurados con el arte).
    /// La escena queda en Assets/_Juego/Scenes/Nivel1_Grutas.unity y en Build Settings.
    /// </summary>
    public static partial class PurrTalesNivel1Builder
    {
        const string Root = "Assets/_Juego";
        public const string ScenePath = Root + "/Scenes/Nivel1_Grutas.unity";
        const string BaseScenePath = Root + "/Scenes/PurrTales_Prueba.unity";
        const string DataPath = Root + "/Levels/Nivel1/Nivel1_Salas.json";
        const string GenDir = Root + "/Generated/Nivel1";
        const string TilesDir = GenDir + "/Tiles";
        const string SpriteMatPath = Root + "/Generated/PurrTales_SpriteUnlit.mat";
        const string FontAssetPath = Root + "/UI/Fuente_Pixel_5x7.asset";

        const string N1 = Root + "/Art/Purr-tales/Nivel1_Grutas";
        const string AnimDir = N1 + "/Animado";
        const string TilesetPath = N1 + "/N1_Tileset_Grutas.png";
        const string TilesetRulesPath = N1 + "/N1_Tileset_Grutas_reglas.json";
        const string DecorPath = N1 + "/N1_Plataformas_Decoracion.png";
        const string BatPath = N1 + "/N1_Murcielago.png";
        const string SlimePath = N1 + "/N1_Slime.png";
        const string Bg1Path = N1 + "/Fondos/N1_Fondo_1_Lejano.png";
        const string Bg2Path = N1 + "/Fondos/N1_Fondo_2_Medio.png";
        const string Bg3Path = N1 + "/Fondos/N1_Fondo_3_Cercano.png";
        const string Bg4Path = N1 + "/Fondos/N1_Fondo_4_Particulas.png";
        const string PortalSurfacePath = Root + "/Art/Nuevos_Gameplay/Superficie_Portal_Universal/Superficie_Portal_Universal.png";
        const string PortalRulesPath = Root + "/Art/Nuevos_Gameplay/Superficie_Portal_Universal/Superficie_Portal_Universal_reglas.json";

        const string SpikesAnimPath = AnimDir + "/N1_Pinchos_Cristal_Anim.png";
        const string WetWallPath = AnimDir + "/N1_Pared_Humeda.png";
        const string AcidTopPath = AnimDir + "/N1_Acido_Superficie.png";
        const string AcidBodyPath = AnimDir + "/N1_Acido_Fondo.png";
        const string BubblesPath = AnimDir + "/N1_Acido_Burbujas.png";
        const string DecorAnimPath = AnimDir + "/N1_Decor_Animada.png";
        const string GemPath = AnimDir + "/N1_Gema.png";
        const string BellPath = AnimDir + "/N1_Cascabel.png";
        const string LanternPath = AnimDir + "/N1_Farol_Checkpoint.png";
        const string HeartPath = AnimDir + "/N1_Corazon_Meta.png";
        const string AltarPath = AnimDir + "/N1_Altar_Meta.png";
        const string DropPath = AnimDir + "/N1_Gota.png";
        const string GlowPath = AnimDir + "/N1_Brillo.png";
        const string MotePath = AnimDir + "/N1_Mota.png";

        /// <summary>Texturas que el nivel necesita importadas y recortadas (las reglas viven en PurrTalesArtSetup).</summary>
        public static readonly string[] Textures =
        {
            TilesetPath, DecorPath, BatPath, SlimePath, Bg1Path, Bg2Path, Bg3Path, Bg4Path, PortalSurfacePath,
            SpikesAnimPath, WetWallPath, AcidTopPath, AcidBodyPath, BubblesPath, DecorAnimPath, GemPath, BellPath,
            LanternPath, HeartPath, AltarPath, DropPath, GlowPath, MotePath
        };

        const float OrthoSize = 6.75f;   // 24 x 13.5 tiles visibles en 16:9 (una sala)
        const string Solids = "#WP";

        static readonly Color ZoneA = new Color(1f, 0.85f, 0.45f, 1f);
        static readonly Color ZoneB = new Color(0.5f, 0.92f, 1f, 1f);
        static readonly Color ZoneC = new Color(0.78f, 0.62f, 1f, 1f);
        static readonly Color ZoneD = new Color(1f, 0.66f, 0.38f, 1f);
        static readonly Color ZoneE = new Color(1f, 0.62f, 0.82f, 1f);
        static readonly Color CyanGlow = new Color(0.55f, 0.97f, 0.93f, 1f);
        static readonly Color AmethystGlow = new Color(0.77f, 0.54f, 0.94f, 1f);
        static readonly Color AcidGlow = new Color(0.6f, 0.95f, 0.45f, 1f);
        static readonly Color PinkGlow = new Color(0.94f, 0.44f, 0.69f, 1f);
        static readonly Color GoldGlow = new Color(1f, 0.85f, 0.45f, 1f);

        // ------------------------------------------------------------------ datos JSON

        [Serializable] class LevelData { public int level; public string title; public RoomData[] rooms; }
        [Serializable] class RoomData
        {
            public string id, name, zone, zoneName, kind;
            public int width, height, originX, originTop;
            public string[] rows;
            public ObjData[] objects;     // peligros y enemigos opcionales de la sala (ver PurrTalesNivel1Objetos.cs)
        }
        [Serializable] class TileRule { public int index; public int col; public int row; public int mask; }
        [Serializable] class TileRuleList { public TileRule[] items; }
        [Serializable] class PortalSides { public int N; public int E; public int S; public int O; }
        [Serializable] class PortalRule { public int index; public string nombre; public PortalSides lados_expuestos; }
        [Serializable] class PortalRuleList { public PortalRule[] tiles; }

        class Art
        {
            public Material mat;
            public Sprite[] tileset, decor, bat, slime, portal, spikes, wall, acidTop, acidBody, bubbles, decorAnim,
                gem, bell, lantern, heart, drop, mote, bg4;
            public Sprite altar, glow, bg1, bg2, bg3;
            public Dictionary<int, int> rockByMask = new Dictionary<int, int>();
            public Dictionary<int, int> portalBySides = new Dictionary<int, int>();
            // tiles
            public Tile[] rock;
            public AnimatedTile[] wallTiles, portalTiles;
            public AnimatedTile[,] spikeTiles;     // [dirección, variante]
            public AnimatedTile acidTopTile, acidBodyTile;
            public Tile woodLeft, woodMid, woodRight;
            public AnimatedTile[] vines, mushrooms, crystals, grass, sideVine;
            public BitmapFont font;
        }

        class Ctx
        {
            public Art art;
            public LevelData data;
            public Dictionary<Vector2Int, char> map = new Dictionary<Vector2Int, char>();
            public HashSet<Vector2Int> outside = new HashSet<Vector2Int>();
            public HashSet<Vector2Int> fill = new HashSet<Vector2Int>();    // roca solo visual alrededor de las salas (vista táctica)
            public HashSet<Vector2Int> abyss = new HashSet<Vector2Int>();   // oscuridad bajo los fosos (sin colisión)
            public int ground, wall, portal, hazard, oneWay;
            public Tilemap terrain, walls, portals, wood, spikes, acid, decorBack, decorFront;
            public Transform levelRoot, entities, fx, hazards, roomsRoot;
            public float minBottom = 0f;
            public LevelGoal goal;
            public NewArt na;
        }

        // ------------------------------------------------------------------ menú

        [MenuItem("Purr-tales/Construir Nivel 1 (Grutas)", false, 20)]
        public static void RebuildFromMenu()
        {
            if (EditorApplication.isPlayingOrWillChangePlaymode)
            {
                EditorUtility.DisplayDialog("Purr-tales", "Sal del modo Play antes de construir el nivel.", "OK");
                return;
            }
            if (File.Exists(ScenePath) &&
                !EditorUtility.DisplayDialog("Purr-tales",
                    "Esto vuelve a generar " + ScenePath + " desde Levels/Nivel1/Nivel1_Salas.json.\n" +
                    "Los cambios hechos a mano en esa escena se pierden.\n\n¿Continuar?", "Construir", "Cancelar"))
                return;
            if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
            if (Build(true)) EditorSceneManager.OpenScene(ScenePath);
        }

        [MenuItem("Purr-tales/Abrir Nivel 1 (Grutas)", false, 21)]
        public static void OpenFromMenu()
        {
            if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
            if (!File.Exists(ScenePath) && !Build(true)) return;
            EditorSceneManager.OpenScene(ScenePath);
        }

        // ------------------------------------------------------------------ construcción

        public static bool Build(bool interactive)
        {
            try
            {
                EditorUtility.DisplayProgressBar("Purr-tales · Nivel 1", "Importando arte...", 0.05f);
                PurrTalesArtSetup.ConfigureTextures(Textures);
                PurrTalesArtSetup.ConfigureTextures(NewTextures);
                EnsureFolder(Root + "/Generated", "Nivel1");
                EnsureFolder(GenDir, "Tiles");

                var ctx = new Ctx();
                ctx.data = LoadData();
                ctx.art = LoadArt();
                ctx.na = LoadNewArt(ctx.art);

                EditorUtility.DisplayProgressBar("Purr-tales · Nivel 1", "Creando tiles animados...", 0.15f);
                CreateTiles(ctx.art);

                EditorUtility.DisplayProgressBar("Purr-tales · Nivel 1", "Preparando escena base...", 0.25f);
                Scene scene = OpenBaseScene();
                ctx.ground = EnsureLayer(GameLayers.Ground);
                ctx.wall = EnsureLayer(GameLayers.Wall);
                ctx.portal = EnsureLayer(GameLayers.PortalSurface);
                ctx.hazard = EnsureLayer(GameLayers.Hazard);
                ctx.oneWay = EnsureLayer(GameLayers.OneWay);

                BuildWorldMap(ctx);

                EditorUtility.DisplayProgressBar("Purr-tales · Nivel 1", "Pintando tilemaps...", 0.4f);
                CreateGrid(ctx);
                ComputeExterior(ctx);
                PaintTiles(ctx);
                PaintExterior(ctx);
                BuildColliders(ctx);

                EditorUtility.DisplayProgressBar("Purr-tales · Nivel 1", "Colisiones y peligros...", 0.55f);
                BuildHazards(ctx);

                EditorUtility.DisplayProgressBar("Purr-tales · Nivel 1", "Salas, enemigos y objetos...", 0.65f);
                Dictionary<string, RoomZone> rooms;
                Checkpoint start;
                BuildRoomsAndEntities(ctx, out rooms, out start);

                EditorUtility.DisplayProgressBar("Purr-tales · Nivel 1", "Decoración animada...", 0.75f);
                BuildDecor(ctx);

                EditorUtility.DisplayProgressBar("Purr-tales · Nivel 1", "Jugador, cámara y HUD...", 0.85f);
                WireSystems(ctx, rooms, start);

                EditorUtility.DisplayProgressBar("Purr-tales · Nivel 1", "Guardando escena...", 0.95f);
                EditorSceneManager.MarkSceneDirty(scene);
                if (!EditorSceneManager.SaveScene(scene, ScenePath))
                    throw new Exception("No se pudo guardar " + ScenePath);
                AddToBuildSettings(ScenePath);
                AssetDatabase.SaveAssets();
                Debug.Log("[PurrTales] Nivel 1 (Grutas) construido en " + ScenePath + " con " + ctx.data.rooms.Length + " salas.");
                if (interactive)
                    EditorUtility.DisplayDialog("Purr-tales", "Nivel 1 listo:\n" + ScenePath +
                        "\n\nDesde el mapa, el nodo del Nivel 1 ya abre esta escena.\nR = reintentar · Esc = volver al mapa.", "OK");
                return true;
            }
            catch (Exception e)
            {
                Debug.LogError("[PurrTales] No se pudo construir el Nivel 1: " + e);
                return false;
            }
            finally
            {
                EditorUtility.ClearProgressBar();
            }
        }

        // ------------------------------------------------------------------ carga

        static LevelData LoadData()
        {
            var ta = AssetDatabase.LoadAssetAtPath<TextAsset>(DataPath);
            string text = ta != null ? ta.text : (File.Exists(DataPath) ? File.ReadAllText(DataPath) : null);
            if (string.IsNullOrEmpty(text)) throw new Exception("Falta " + DataPath);
            LevelData d = JsonUtility.FromJson<LevelData>(text);
            if (d == null || d.rooms == null || d.rooms.Length == 0) throw new Exception("El JSON del nivel no tiene salas.");
            return d;
        }

        static Sprite[] Slices(string path, int min)
        {
            Sprite[] s = AssetDatabase.LoadAllAssetsAtPath(path).OfType<Sprite>().OrderBy(sp => SliceIndex(sp.name)).ToArray();
            if (s.Length < min) throw new Exception(path + " tiene " + s.Length + " sprites; se esperaban al menos " + min + ".");
            return s;
        }

        static Sprite Single(string path)
        {
            Sprite s = AssetDatabase.LoadAllAssetsAtPath(path).OfType<Sprite>().FirstOrDefault();
            if (s == null) throw new Exception("No hay sprite en " + path);
            return s;
        }

        static int SliceIndex(string n)
        {
            int us = n.LastIndexOf('_');
            int v;
            return us >= 0 && int.TryParse(n.Substring(us + 1), out v) ? v : 0;
        }

        static Art LoadArt()
        {
            var a = new Art();
            a.mat = AssetDatabase.LoadAssetAtPath<Material>(SpriteMatPath);
            a.tileset = Slices(TilesetPath, 48);
            a.decor = Slices(DecorPath, 8);
            a.bat = Slices(BatPath, 11);
            a.slime = Slices(SlimePath, 11);
            a.portal = Slices(PortalSurfacePath, 64);
            a.spikes = Slices(SpikesAnimPath, 24);
            a.wall = Slices(WetWallPath, 192);
            a.acidTop = Slices(AcidTopPath, 8);
            a.acidBody = Slices(AcidBodyPath, 8);
            a.bubbles = Slices(BubblesPath, 8);
            a.decorAnim = Slices(DecorAnimPath, 20);
            a.gem = Slices(GemPath, 8);
            a.bell = Slices(BellPath, 8);
            a.lantern = Slices(LanternPath, 10);
            a.heart = Slices(HeartPath, 8);
            a.drop = Slices(DropPath, 7);
            a.mote = Slices(MotePath, 4);
            a.bg4 = Slices(Bg4Path, 8);
            a.altar = Slices(AltarPath, 1)[0];
            a.glow = Single(GlowPath);
            a.bg1 = Single(Bg1Path);
            a.bg2 = Single(Bg2Path);
            a.bg3 = Single(Bg3Path);
            a.font = AssetDatabase.LoadAssetAtPath<BitmapFont>(FontAssetPath);

            string rules = File.ReadAllText(TilesetRulesPath);
            TileRuleList list = JsonUtility.FromJson<TileRuleList>("{\"items\":" + rules + "}");
            foreach (TileRule r in list.items)
                if (!a.rockByMask.ContainsKey(r.mask)) a.rockByMask[r.mask] = r.index;

            PortalRuleList pl = JsonUtility.FromJson<PortalRuleList>(File.ReadAllText(PortalRulesPath));
            foreach (PortalRule r in pl.tiles)
                a.portalBySides[SidesKey(r.lados_expuestos.N == 1, r.lados_expuestos.E == 1, r.lados_expuestos.S == 1, r.lados_expuestos.O == 1)] = r.index;
            return a;
        }

        static int SidesKey(bool n, bool e, bool s, bool w)
        {
            return (n ? 1 : 0) | (e ? 2 : 0) | (s ? 4 : 0) | (w ? 8 : 0);
        }

        // ------------------------------------------------------------------ tiles

        static void CreateTiles(Art a)
        {
            a.rock = new Tile[a.tileset.Length];
            for (int i = 0; i < a.tileset.Length; i++)
                a.rock[i] = MakeTile("Roca_" + i, a.tileset[i], Tile.ColliderType.None);

            // Pared húmeda: 4 cuadros por tile (bloques de 8 columnas en la hoja de 32x6).
            a.wallTiles = new AnimatedTile[48];
            for (int i = 0; i < 48; i++)
            {
                int col = i % 8, row = i / 8;
                var frames = new Sprite[4];
                for (int f = 0; f < 4; f++) frames[f] = a.wall[row * 32 + f * 8 + col];
                a.wallTiles[i] = MakeAnimTile("ParedHumeda_" + i, frames, 3f, Tile.ColliderType.None, 0);
            }

            // Superficie de portal: 4x4 tiles por cuadro, 4 cuadros en horizontal (150 ms).
            a.portalTiles = new AnimatedTile[16];
            for (int i = 0; i < 16; i++)
            {
                int col = i % 4, row = i / 4;
                var frames = new Sprite[4];
                for (int f = 0; f < 4; f++) frames[f] = a.portal[row * 16 + f * 4 + col];
                a.portalTiles[i] = MakeAnimTile("Portal_" + i, frames, 1000f / 150f, Tile.ColliderType.None, 0);
            }

            // Pinchos: 4 direcciones x 3 variantes desfasadas (el brillo no recorre todos a la vez).
            a.spikeTiles = new AnimatedTile[4, 3];
            for (int d = 0; d < 4; d++)
            {
                var frames = new Sprite[6];
                for (int f = 0; f < 6; f++) frames[f] = a.spikes[d * 6 + f];
                for (int v = 0; v < 3; v++)
                    a.spikeTiles[d, v] = MakeAnimTile("Pincho_" + SpikeNames[d] + "_" + v, frames, 7f, Tile.ColliderType.None, v * 2);
            }

            a.acidTopTile = MakeAnimTile("Acido_Superficie", a.acidTop, 8f, Tile.ColliderType.None, 0);
            a.acidBodyTile = MakeAnimTile("Acido_Fondo", a.acidBody, 8f, Tile.ColliderType.None, 0);

            a.woodLeft = MakeTile("Madera_Izq", a.decor[0], Tile.ColliderType.None);
            a.woodMid = MakeTile("Madera_Centro", a.decor[1], Tile.ColliderType.None);
            a.woodRight = MakeTile("Madera_Der", a.decor[3], Tile.ColliderType.None);

            a.vines = DecorVariants(a, "Enredadera", 0, 2.5f);
            a.mushrooms = DecorVariants(a, "Hongos", 1, 3f);
            a.crystals = DecorVariants(a, "Cristales", 2, 4f);
            a.grass = DecorVariants(a, "Pasto", 3, 3f);
            a.sideVine = DecorVariants(a, "EnredaderaLateral", 4, 2.5f);
        }

        static readonly string[] SpikeNames = { "Suelo", "Techo", "ParedIzq", "ParedDer" };

        static AnimatedTile[] DecorVariants(Art a, string name, int row, float fps)
        {
            var frames = new Sprite[4];
            for (int f = 0; f < 4; f++) frames[f] = a.decorAnim[row * 4 + f];
            var tiles = new AnimatedTile[2];
            for (int v = 0; v < 2; v++) tiles[v] = MakeAnimTile(name + "_" + v, frames, fps, Tile.ColliderType.None, v * 2);
            return tiles;
        }

        static Tile MakeTile(string name, Sprite sprite, Tile.ColliderType collider)
        {
            string path = TilesDir + "/" + name + ".asset";
            Tile t = AssetDatabase.LoadAssetAtPath<Tile>(path);
            if (t == null)
            {
                t = ScriptableObject.CreateInstance<Tile>();
                AssetDatabase.CreateAsset(t, path);
            }
            t.sprite = sprite;
            t.color = Color.white;
            t.colliderType = collider;
            EditorUtility.SetDirty(t);
            return t;
        }

        static AnimatedTile MakeAnimTile(string name, Sprite[] frames, float fps, Tile.ColliderType collider, int startFrame)
        {
            string path = TilesDir + "/" + name + ".asset";
            AnimatedTile t = AssetDatabase.LoadAssetAtPath<AnimatedTile>(path);
            if (t == null)
            {
                t = ScriptableObject.CreateInstance<AnimatedTile>();
                AssetDatabase.CreateAsset(t, path);
            }
            t.m_AnimatedSprites = frames;
            t.m_MinSpeed = fps;
            t.m_MaxSpeed = fps;
            t.m_AnimationStartTime = 0f;
            t.m_AnimationStartFrame = startFrame;
            t.m_TileColliderType = collider;
            EditorUtility.SetDirty(t);
            return t;
        }

        // ------------------------------------------------------------------ escena base

        static Scene OpenBaseScene()
        {
            if (!File.Exists(BaseScenePath))
            {
                Debug.Log("[PurrTales] No existe la escena de prueba; se genera para tomar de ella al jugador.");
                if (!PurrTalesSceneBuilder.Build(false)) throw new Exception("No se pudo generar la escena base.");
            }
            Scene scene = EditorSceneManager.OpenScene(BaseScenePath, OpenSceneMode.Single);
            var keep = new HashSet<string> { "GameSystems", "Player", "Main Camera" };
            foreach (GameObject go in scene.GetRootGameObjects())
                if (!keep.Contains(go.name)) Object.DestroyImmediate(go);
            if (GameObject.Find("Player") == null || GameObject.Find("GameSystems") == null)
                throw new Exception("La escena de prueba no tiene Player/GameSystems; reconstrúyela desde el menú Purr-tales.");
            return scene;
        }

        static int EnsureLayer(string name)
        {
            int idx = LayerMask.NameToLayer(name);
            if (idx >= 0) return idx;
            Object[] assets = AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/TagManager.asset");
            var tm = new SerializedObject(assets[0]);
            SerializedProperty layers = tm.FindProperty("layers");
            for (int i = 8; i < layers.arraySize; i++)
            {
                SerializedProperty sp = layers.GetArrayElementAtIndex(i);
                if (string.IsNullOrEmpty(sp.stringValue))
                {
                    sp.stringValue = name;
                    tm.ApplyModifiedPropertiesWithoutUndo();
                    AssetDatabase.SaveAssets();
                    return i;
                }
            }
            throw new Exception("No hay espacio para la layer " + name);
        }

        // ------------------------------------------------------------------ mapa del mundo

        static Vector2Int Cell(RoomData r, int col, int row)
        {
            return new Vector2Int(r.originX + col, r.originTop - 1 - row);
        }

        static void BuildWorldMap(Ctx c)
        {
            float minBottom = float.MaxValue;
            foreach (RoomData r in c.data.rooms)
            {
                for (int row = 0; row < r.height; row++)
                    for (int col = 0; col < r.width; col++)
                        c.map[Cell(r, col, row)] = r.rows[row][col];
                minBottom = Mathf.Min(minBottom, r.originTop - r.height);
            }
            c.minBottom = minBottom;
            RemoveReplacedWood(c);
            // Roca fuera de las salas (a los lados y arriba) para que nadie salga del mundo.
            // Debajo de los fosos no se rellena: ahí está el vacío que mata.
            foreach (RoomData r in c.data.rooms)
            {
                int bottom = r.originTop - r.height;
                for (int x = r.originX - 2; x < r.originX + r.width + 2; x++)
                    for (int y = bottom; y < r.originTop + 2; y++)
                    {
                        var p = new Vector2Int(x, y);
                        if (!c.map.ContainsKey(p)) c.outside.Add(p);
                    }
            }
        }

        static char At(Ctx c, Vector2Int p)
        {
            char ch;
            if (c.map.TryGetValue(p, out ch)) return ch;
            return c.outside.Contains(p) || c.fill.Contains(p) ? '#' : '.';
        }

        static bool SolidAt(Ctx c, int x, int y)
        {
            return Solids.IndexOf(At(c, new Vector2Int(x, y))) >= 0;
        }

        // ------------------------------------------------------------------ grid y pintado

        static void CreateGrid(Ctx c)
        {
            var root = new GameObject("Nivel1_Grutas");
            c.levelRoot = root.transform;
            var grid = root.AddComponent<Grid>();
            grid.cellSize = new Vector3(1f, 1f, 0f);

            // Los tilemaps solo dibujan; las colisiones son cajas calculadas del mapa (BuildColliders).
            c.terrain = NewTilemap(c, "Terreno_Roca", c.ground, 0);
            c.walls = NewTilemap(c, "Paredes_Humedas", c.wall, 0);
            c.portals = NewTilemap(c, "Superficie_Portal", c.portal, 1);
            c.wood = NewTilemap(c, "Madera_UnSentido", c.oneWay, 1);
            c.spikes = NewTilemap(c, "Pinchos_Cristal", c.hazard, 2);
            c.decorBack = NewTilemap(c, "Decoracion", 0, 3);
            c.decorFront = NewTilemap(c, "Decoracion_Colgante", 0, 4);
            c.acid = NewTilemap(c, "Acido", c.hazard, 15);

            c.entities = Group(c.levelRoot, "Objetos");
            c.fx = Group(c.levelRoot, "Efectos");
            c.hazards = Group(c.levelRoot, "Peligros_Colisiones");
            c.hazards.gameObject.layer = c.hazard;
            c.roomsRoot = Group(c.levelRoot, "Salas");
        }

        static Tilemap NewTilemap(Ctx c, string name, int layer, int order)
        {
            var go = new GameObject(name);
            go.layer = layer;
            go.transform.SetParent(c.levelRoot, false);
            var tm = go.AddComponent<Tilemap>();
            var tr = go.AddComponent<TilemapRenderer>();
            tr.sortingOrder = order;
            tr.mode = TilemapRenderer.Mode.Chunk;
            if (c.art.mat != null) tr.sharedMaterial = c.art.mat;
            return tm;
        }

        // ------------------------------------------------------------------ colisiones sólidas

        /// <summary>
        /// Colisiones de roca, pared, superficie de portal y madera como BoxCollider2D estáticos
        /// (rectángulos fusionados del mapa). No dependen de TilemapCollider2D/CompositeCollider2D.
        /// </summary>
        static void BuildColliders(Ctx c)
        {
            Transform root = Group(c.levelRoot, "Colisiones");
            var rock = new HashSet<Vector2Int>(c.outside);
            var wall = new HashSet<Vector2Int>();
            var portal = new HashSet<Vector2Int>();
            var wood = new HashSet<Vector2Int>();
            foreach (KeyValuePair<Vector2Int, char> kv in c.map)
            {
                if (kv.Value == '#') rock.Add(kv.Key);
                else if (kv.Value == 'W') wall.Add(kv.Key);
                else if (kv.Value == 'P') portal.Add(kv.Key);
                else if (kv.Value == '=') wood.Add(kv.Key);
            }
            int n = 0;
            n += AddMergedBoxes(NewColliderHost(root, "Colision_Roca", c.ground), rock);
            n += AddMergedBoxes(NewColliderHost(root, "Colision_Pared_Humeda", c.wall), wall);
            n += AddMergedBoxes(NewColliderHost(root, "Colision_Superficie_Portal", c.portal), portal);

            GameObject woodGo = NewColliderHost(root, "Colision_Madera_UnSentido", c.oneWay);
            n += AddMergedBoxes(woodGo, wood);
            foreach (BoxCollider2D b in woodGo.GetComponents<BoxCollider2D>()) b.usedByEffector = true;
            var eff = woodGo.AddComponent<PlatformEffector2D>();
            eff.useOneWay = true;
            eff.surfaceArc = 160f;
            eff.useSideFriction = false;
            eff.useSideBounce = false;
            Debug.Log("[PurrTales] Nivel 1: " + n + " cajas de colisión sólidas.");
        }

        static GameObject NewColliderHost(Transform parent, string name, int layer)
        {
            var go = new GameObject(name);
            go.layer = layer;
            go.transform.SetParent(parent, false);
            go.isStatic = true;
            return go;
        }

        /// <summary>Fusión voraz: tramos horizontales que luego crecen hacia abajo mientras el tramo completo siga lleno.</summary>
        static int AddMergedBoxes(GameObject host, HashSet<Vector2Int> cells)
        {
            var done = new HashSet<Vector2Int>();
            int count = 0;
            foreach (Vector2Int start in cells.OrderByDescending(p => p.y).ThenBy(p => p.x))
            {
                if (done.Contains(start)) continue;
                int w = 1;
                while (cells.Contains(new Vector2Int(start.x + w, start.y)) && !done.Contains(new Vector2Int(start.x + w, start.y))) w++;
                int h = 1;
                while (true)
                {
                    int y = start.y - h;
                    bool full = true;
                    for (int x = start.x; x < start.x + w; x++)
                    {
                        var q = new Vector2Int(x, y);
                        if (!cells.Contains(q) || done.Contains(q)) { full = false; break; }
                    }
                    if (!full) break;
                    h++;
                }
                for (int yy = 0; yy < h; yy++)
                    for (int x = start.x; x < start.x + w; x++)
                        done.Add(new Vector2Int(x, start.y - yy));
                var box = host.AddComponent<BoxCollider2D>();
                box.size = new Vector2(w, h);
                box.offset = new Vector2(start.x + w * 0.5f, start.y + 1f - h * 0.5f);
                count++;
            }
            return count;
        }

        static Transform Group(Transform parent, string name)
        {
            var go = new GameObject(name);
            go.transform.SetParent(parent, false);
            return go.transform;
        }

        // ------------------------------------------------------------------ relleno exterior (vista táctica)

        const int FillSide = 26, FillUp = 16, FillDown = 18;

        /// <summary>
        /// Calcula el relleno solo visual que rodea cada sala para que la vista táctica (TAB) nunca muestre el fondo vacío:
        /// roca maciza a los lados y arriba, y oscuridad bajo los fosos. No genera colisiones: caer a un foso sigue matando.
        /// </summary>
        static void ComputeExterior(Ctx c)
        {
            c.fill.Clear();
            c.abyss.Clear();
            foreach (RoomData r in c.data.rooms)
            {
                int bottom = r.originTop - r.height;
                for (int x = r.originX - 2; x < r.originX + r.width + 2; x++)
                    for (int y = bottom - FillDown; y < bottom; y++)
                    {
                        var p = new Vector2Int(x, y);
                        if (!c.map.ContainsKey(p) && !c.outside.Contains(p)) c.abyss.Add(p);
                    }
            }
            foreach (RoomData r in c.data.rooms)
            {
                int bottom = r.originTop - r.height;
                for (int x = r.originX - FillSide; x < r.originX + r.width + FillSide; x++)
                    for (int y = bottom - FillDown; y < r.originTop + FillUp; y++)
                    {
                        var p = new Vector2Int(x, y);
                        if (c.map.ContainsKey(p) || c.outside.Contains(p) || c.abyss.Contains(p)) continue;
                        c.fill.Add(p);
                    }
            }
        }

        static void PaintExterior(Ctx c)
        {
            if (c.fill.Count == 0 && c.abyss.Count == 0) return;
            int idx;
            TileBase solid = c.art.rock[c.art.rockByMask.TryGetValue(255, out idx) ? idx : 0];
            Tilemap fillMap = NewTilemap(c, "Relleno_Exterior", 0, 0);
            foreach (Vector2Int p in c.fill) fillMap.SetTile(new Vector3Int(p.x, p.y, 0), c.art.rock[RockIndex(c, p)]);
            Tilemap abyssMap = NewTilemap(c, "Relleno_Abismo", 0, -1);
            abyssMap.color = new Color(0.16f, 0.12f, 0.22f, 1f);
            foreach (Vector2Int p in c.abyss) abyssMap.SetTile(new Vector3Int(p.x, p.y, 0), solid);
        }

        static void PaintTiles(Ctx c)
        {
            Art a = c.art;
            foreach (KeyValuePair<Vector2Int, char> kv in c.map)
                PaintCell(c, kv.Key, kv.Value);
            foreach (Vector2Int p in c.outside)
                PaintCell(c, p, '#');
            if (a.rock == null) throw new Exception("Faltan tiles de roca.");
        }

        static void PaintCell(Ctx c, Vector2Int p, char ch)
        {
            Art a = c.art;
            var pos = new Vector3Int(p.x, p.y, 0);
            switch (ch)
            {
                case '#':
                    c.terrain.SetTile(pos, a.rock[RockIndex(c, p)]);
                    break;
                case 'W':
                    c.walls.SetTile(pos, a.wallTiles[Mathf.Min(RockIndex(c, p), a.wallTiles.Length - 1)]);
                    break;
                case 'P':
                {
                    bool n = !SolidAt(c, p.x, p.y + 1), e = !SolidAt(c, p.x + 1, p.y), s = !SolidAt(c, p.x, p.y - 1), w = !SolidAt(c, p.x - 1, p.y);
                    int idx;
                    if (!a.portalBySides.TryGetValue(SidesKey(n, e, s, w), out idx)) idx = 5;
                    c.portals.SetTile(pos, a.portalTiles[idx]);
                    break;
                }
                case '=':
                {
                    bool l = At(c, new Vector2Int(p.x - 1, p.y)) == '=';
                    bool r = At(c, new Vector2Int(p.x + 1, p.y)) == '=';
                    c.wood.SetTile(pos, l && r ? a.woodMid : (!l ? a.woodLeft : a.woodRight));
                    break;
                }
                case '^': c.spikes.SetTile(pos, a.spikeTiles[0, Variant(p)]); break;
                case 'v': c.spikes.SetTile(pos, a.spikeTiles[1, Variant(p)]); break;
                case '>': c.spikes.SetTile(pos, a.spikeTiles[2, Variant(p)]); break;
                case '<': c.spikes.SetTile(pos, a.spikeTiles[3, Variant(p)]); break;
                case '~':
                    c.acid.SetTile(pos, At(c, new Vector2Int(p.x, p.y + 1)) == '~' ? a.acidBodyTile : a.acidTopTile);
                    break;
            }
        }

        static int Variant(Vector2Int p)
        {
            return ((p.x * 7 + p.y * 3) % 3 + 3) % 3;
        }

        /// <summary>Autotile blob-47: N=1, NE=2, E=4, SE=8, S=16, SO=32, O=64, NO=128 (diagonales solo con sus dos lados).</summary>
        static int RockIndex(Ctx c, Vector2Int p)
        {
            bool n = SolidAt(c, p.x, p.y + 1), e = SolidAt(c, p.x + 1, p.y), s = SolidAt(c, p.x, p.y - 1), w = SolidAt(c, p.x - 1, p.y);
            int mask = (n ? 1 : 0) | (e ? 4 : 0) | (s ? 16 : 0) | (w ? 64 : 0);
            if (n && e && SolidAt(c, p.x + 1, p.y + 1)) mask |= 2;
            if (s && e && SolidAt(c, p.x + 1, p.y - 1)) mask |= 8;
            if (s && w && SolidAt(c, p.x - 1, p.y - 1)) mask |= 32;
            if (n && w && SolidAt(c, p.x - 1, p.y + 1)) mask |= 128;
            int idx;
            // Interior: de vez en cuando la variante con cristal incrustado (índice 47 del tileset).
            if (mask == 255 && c.art.tileset.Length > 47 && ((p.x * 73856093) ^ (p.y * 19349663)) % 23 == 0) return 47;
            if (c.art.rockByMask.TryGetValue(mask, out idx)) return idx;
            if (c.art.rockByMask.TryGetValue(mask & 0x55, out idx)) return idx;
            return c.art.rockByMask.TryGetValue(255, out idx) ? idx : 0;
        }

        // ------------------------------------------------------------------ peligros

        static void BuildHazards(Ctx c)
        {
            const float m = 0.06f; // mismo margen que el simulador
            foreach (RoomData r in c.data.rooms)
            {
                var go = new GameObject("Peligros_" + r.id);
                go.layer = c.hazard;
                go.transform.SetParent(c.hazards, false);

                // Pinchos ^ / v: tramos horizontales; > / <: tramos verticales.
                for (int row = 0; row < r.height; row++)
                {
                    int col = 0;
                    while (col < r.width)
                    {
                        char ch = r.rows[row][col];
                        if (ch == '^' || ch == 'v' || ch == '~')
                        {
                            int start = col;
                            while (col < r.width && r.rows[row][col] == ch) col++;
                            Vector2Int a = Cell(r, start, row);
                            float x0 = a.x + m, x1 = a.x + (col - start) - m;
                            float y0, y1;
                            if (ch == '^') { y0 = a.y + m; y1 = a.y + 0.5f - m; }
                            else if (ch == 'v') { y0 = a.y + 0.5f + m; y1 = a.y + 1f - m; }
                            else
                            {
                                bool top = row == 0 || r.rows[row - 1][start] != '~';
                                y0 = a.y + (top ? m : 0f);
                                y1 = a.y + (top ? 0.85f - m : 1f);
                            }
                            AddBox(go, x0, y0, x1, y1);
                        }
                        else col++;
                    }
                }
                for (int col = 0; col < r.width; col++)
                {
                    int row = 0;
                    while (row < r.height)
                    {
                        char ch = r.rows[row][col];
                        if (ch == '>' || ch == '<')
                        {
                            int start = row;
                            while (row < r.height && r.rows[row][col] == ch) row++;
                            Vector2Int top = Cell(r, col, start);
                            float y1 = top.y + 1f - m, y0 = top.y + 1f - (row - start) + m;
                            float x0 = ch == '>' ? top.x + m : top.x + 0.5f + m;
                            float x1 = ch == '>' ? top.x + 0.5f - m : top.x + 1f - m;
                            AddBox(go, x0, y0, x1, y1);
                        }
                        else row++;
                    }
                }

                // Vacío: franja mortal bajo la sala si su última fila tiene huecos.
                string last = r.rows[r.height - 1];
                bool pit = false;
                for (int i = 0; i < last.Length; i++) if (Solids.IndexOf(last[i]) < 0) { pit = true; break; }
                if (pit)
                {
                    float bottom = r.originTop - r.height;
                    AddBox(go, r.originX, bottom - 2.5f, r.originX + r.width, bottom - 1.2f);
                }
            }
        }

        static void AddBox(GameObject go, float x0, float y0, float x1, float y1)
        {
            var b = go.AddComponent<BoxCollider2D>();
            b.isTrigger = true;
            b.offset = new Vector2((x0 + x1) * 0.5f, (y0 + y1) * 0.5f);
            b.size = new Vector2(Mathf.Max(0.05f, x1 - x0), Mathf.Max(0.05f, y1 - y0));
        }

        // ------------------------------------------------------------------ salas y objetos

        static Color ZoneColor(string zone)
        {
            switch (zone)
            {
                case "A": return ZoneA;
                case "B": return ZoneB;
                case "C": return ZoneC;
                case "D": return ZoneD;
                default: return ZoneE;
            }
        }

        static void BuildRoomsAndEntities(Ctx c, out Dictionary<string, RoomZone> rooms, out Checkpoint start)
        {
            rooms = new Dictionary<string, RoomZone>();
            start = null;
            int index = 0;
            foreach (RoomData r in c.data.rooms)
            {
                index++;
                var go = new GameObject("Sala_" + r.id + " " + r.name);
                go.layer = 2; // Ignore Raycast
                go.transform.SetParent(c.roomsRoot, false);
                var box = go.AddComponent<BoxCollider2D>();
                box.isTrigger = true;
                var rect = new Rect(r.originX, r.originTop - r.height, r.width, r.height);
                box.offset = rect.center;
                box.size = rect.size;
                var zone = go.AddComponent<RoomZone>();
                zone.roomId = r.id;
                zone.roomName = r.name;
                zone.zoneLetter = r.zone;
                zone.zoneName = r.zoneName;
                zone.kind = r.kind;
                zone.index = index;
                zone.bounds = rect;
                zone.ambientColor = ZoneColor(r.zone);
                rooms[r.id] = zone;

                Transform roomEntities = Group(c.entities, "Sala_" + r.id);
                Checkpoint entry = null;
                int entryCol = int.MaxValue;
                int checkpointsInRoom = 0;

                for (int row = 0; row < r.height; row++)
                    for (int col = 0; col < r.width; col++)
                    {
                        char ch = r.rows[row][col];
                        Vector2Int cell = Cell(r, col, row);
                        Vector2 floor = new Vector2(cell.x + 0.5f, cell.y);
                        Vector2 center = new Vector2(cell.x + 0.5f, cell.y + 0.5f);
                        switch (ch)
                        {
                            case 'C':
                            case '@':
                            {
                                checkpointsInRoom++;
                                Checkpoint cp = MakeCheckpoint(c, roomEntities, "Farol_" + r.id + "_" + col, floor);
                                if (col < entryCol) { entryCol = col; entry = cp; }
                                if (ch == '@') start = cp;
                                break;
                            }
                            case 'B': MakeBat(c, roomEntities, center, false); break;
                            case 'b': MakeBat(c, roomEntities, center, true); break;
                            case 'S': MakeSlime(c, roomEntities, floor); break;
                            case 'G': MakeGem(c, roomEntities, center, "N1-" + r.id); break;
                            case 'O': MakeBell(c, roomEntities, center); break;
                            case 'M': MakeGoal(c, roomEntities, floor); break;
                        }
                    }
                BuildObjects(c, r, roomEntities, rect);
                zone.entryCheckpoint = entry;
                // Los checkpoints a mitad de sala (15, 16, 22) brillan más.
                if (checkpointsInRoom > 1)
                    foreach (Checkpoint cp in roomEntities.GetComponentsInChildren<Checkpoint>())
                        if (cp != entry && cp.activeGlow != null)
                            cp.activeGlow.transform.localScale = Vector3.one * 4.2f;
            }
            if (start == null)
            {
                RoomZone first = rooms.Values.OrderBy(z => z.index).First();
                start = first.entryCheckpoint;
            }
            if (start == null) throw new Exception("El nivel no tiene punto de inicio (@) ni checkpoints (C).");
        }

        static SpriteRenderer NewSprite(Ctx c, Transform parent, string name, Sprite sprite, Vector3 localPos, int order)
        {
            var go = new GameObject(name);
            go.transform.SetParent(parent, false);
            go.transform.localPosition = localPos;
            var sr = go.AddComponent<SpriteRenderer>();
            sr.sprite = sprite;
            sr.sortingOrder = order;
            if (c.art.mat != null) sr.sharedMaterial = c.art.mat;
            return sr;
        }

        static SpriteRenderer NewGlow(Ctx c, Transform parent, Vector3 localPos, Color color, Vector2 scale, float alpha, float speed)
        {
            SpriteRenderer sr = NewSprite(c, parent, "Brillo", c.art.glow, localPos, -5);
            color.a = alpha;
            sr.color = color;
            sr.transform.localScale = new Vector3(scale.x, scale.y, 1f);
            var gp = sr.gameObject.AddComponent<GlowPulse>();
            gp.baseAlpha = alpha;
            gp.alphaAmplitude = alpha * 0.35f;
            gp.speed = speed;
            return sr;
        }

        static Sprite[] Pick(Sprite[] src, params int[] idx)
        {
            var o = new Sprite[idx.Length];
            for (int i = 0; i < idx.Length; i++) o[i] = src[Mathf.Clamp(idx[i], 0, src.Length - 1)];
            return o;
        }

        static Checkpoint MakeCheckpoint(Ctx c, Transform parent, string name, Vector2 floor)
        {
            var go = new GameObject(name);
            go.layer = 2;
            go.transform.SetParent(parent, false);
            go.transform.position = floor;
            var col = go.AddComponent<BoxCollider2D>();
            col.isTrigger = true;
            col.size = new Vector2(1.2f, 2.5f);
            col.offset = new Vector2(0f, 1.25f);

            // El sprite del farol (16x32) tiene el pivote al centro: se sube 1 unidad para apoyarlo en el piso.
            SpriteRenderer vis = NewSprite(c, go.transform, "Farol", c.art.lantern[0], new Vector3(0f, 1f, 0f), 4);
            SpriteRenderer glow = NewGlow(c, go.transform, new Vector3(0f, 1.5f, 0f), CyanGlow, new Vector2(3f, 3f), 0.38f, 2.2f);
            glow.enabled = false;

            var cp = go.AddComponent<Checkpoint>();
            cp.respawnOffset = new Vector2(0f, 0.5f);
            cp.animRenderer = vis;
            cp.idleFrames = Pick(c.art.lantern, 0, 1, 2, 3);
            cp.activeFrames = Pick(c.art.lantern, 4, 5, 6, 7, 8, 9);
            cp.frameDuration = 0.12f;
            cp.activeGlow = glow;
            return cp;
        }

        static CaveBat MakeBat(Ctx c, Transform parent, Vector2 center, bool practice)
        {
            var go = new GameObject(practice ? "Murcielago_Practica" : "Murcielago");
            go.transform.SetParent(parent, false);
            go.transform.position = center;
            var col = go.AddComponent<CircleCollider2D>();
            col.isTrigger = true;
            col.radius = 0.45f;
            SpriteRenderer sr = NewSprite(c, go.transform, "Sprite", c.art.bat[0], Vector3.zero, 11);
            var bat = go.AddComponent<CaveBat>();
            bat.spriteRenderer = sr;
            bat.flyFrames = Pick(c.art.bat, 0, 1, 2, 3);
            bat.defeatFrames = Pick(c.art.bat, 7, 8, 9, 10);
            // El de práctica brilla cian (como los cristales seguros) en lugar de rojo.
            Color glowColor = practice ? new Color(0.55f, 0.95f, 1f, 1f) : new Color(0.97f, 0.53f, 0.54f, 1f);
            bat.glow = NewGlow(c, go.transform, Vector3.zero, glowColor, new Vector2(1.6f, 1.6f), 0.22f, 3f);
            bat.practice = practice;
            return bat;
        }

        static CaveSlime MakeSlime(Ctx c, Transform parent, Vector2 floor)
        {
            var go = new GameObject("Baba");
            go.transform.SetParent(parent, false);
            go.transform.position = floor;
            var col = go.AddComponent<BoxCollider2D>();
            col.isTrigger = true;
            col.size = new Vector2(0.8f, 0.6f);
            col.offset = new Vector2(0f, 0.3f);
            SpriteRenderer sr = NewSprite(c, go.transform, "Sprite", c.art.slime[0], new Vector3(0f, 0.5f, 0f), 11);
            var slime = go.AddComponent<CaveSlime>();
            slime.spriteRenderer = sr;
            slime.idleFrames = Pick(c.art.slime, 0, 1, 0, 1, 3, 4, 3, 0);
            slime.squashFrames = Pick(c.art.slime, 7, 8, 9, 10);
            NewGlow(c, go.transform, new Vector3(0f, 0.4f, 0f), AcidGlow, new Vector2(1.6f, 1.2f), 0.2f, 2f);
            return slime;
        }

        static void MakeGem(Ctx c, Transform parent, Vector2 center, string id)
        {
            var go = new GameObject("Gema_" + id);
            go.layer = 2;
            go.transform.SetParent(parent, false);
            go.transform.position = center;
            var col = go.AddComponent<CircleCollider2D>();
            col.isTrigger = true;
            col.radius = 0.4f;
            SpriteRenderer sr = NewSprite(c, go.transform, "Sprite", c.art.gem[0], Vector3.zero, 12);
            var gem = go.AddComponent<GemPickup>();
            gem.gemId = id;
            gem.spriteRenderer = sr;
            gem.frames = c.art.gem;
            gem.glow = NewGlow(c, go.transform, Vector3.zero, PinkGlow, new Vector2(1.8f, 1.8f), 0.4f, 3f);
        }

        static void MakeBell(Ctx c, Transform parent, Vector2 center)
        {
            var go = new GameObject("Cascabel_Arcano");
            go.layer = 2;
            go.transform.SetParent(parent, false);
            go.transform.position = center;
            var col = go.AddComponent<CircleCollider2D>();
            col.isTrigger = true;
            col.radius = 0.55f;
            SpriteRenderer sr = NewSprite(c, go.transform, "Sprite", c.art.bell[0], Vector3.zero, 12);
            var bell = go.AddComponent<ArcaneBellPickup>();
            bell.spriteRenderer = sr;
            bell.frames = c.art.bell;
            bell.glow = NewGlow(c, go.transform, Vector3.zero, GoldGlow, new Vector2(2.4f, 2.4f), 0.45f, 2.5f);
        }

        static void MakeGoal(Ctx c, Transform parent, Vector2 floor)
        {
            var root = new GameObject("Meta_Corazon_de_la_Gruta");
            root.transform.SetParent(parent, false);
            root.transform.position = floor;
            // Altar 32x16 (pivote al centro): media unidad arriba del piso.
            NewSprite(c, root.transform, "Altar", c.art.altar, new Vector3(0f, 0.5f, 0f), 4);

            var heart = new GameObject("Corazon");
            heart.layer = 2;
            heart.transform.SetParent(root.transform, false);
            heart.transform.localPosition = new Vector3(0f, 2.2f, 0f);
            SpriteRenderer sr = NewSprite(c, heart.transform, "Sprite", c.art.heart[0], Vector3.zero, 12);
            var anim = sr.gameObject.AddComponent<SpriteFrameAnimator>();
            anim.frames = c.art.heart;
            anim.frameDuration = 0.11f;
            anim.useUnscaledTime = false;
            var col = heart.AddComponent<CircleCollider2D>();
            col.isTrigger = true;
            col.radius = 1.1f;
            c.goal = heart.AddComponent<LevelGoal>();
            NewGlow(c, heart.transform, Vector3.zero, PinkGlow, new Vector2(6f, 6f), 0.35f, 1.4f);
            NewGlow(c, root.transform, new Vector3(0f, 0.6f, 0f), CyanGlow, new Vector2(4f, 2f), 0.25f, 1.1f);
        }

        // ------------------------------------------------------------------ decoración

        static void BuildDecor(Ctx c)
        {
            Art a = c.art;
            foreach (RoomData r in c.data.rooms)
            {
                var rnd = new Random(1000 + int.Parse(r.id));
                Transform roomFx = Group(c.fx, "Sala_" + r.id);
                for (int row = 0; row < r.height; row++)
                    for (int col = 0; col < r.width; col++)
                    {
                        char ch = r.rows[row][col];
                        Vector2Int p = Cell(r, col, row);
                        var pos = new Vector3Int(p.x, p.y, 0);
                        bool air = ch == '.' || ch == 'C' || ch == '@' || ch == 'G';
                        char below = At(c, new Vector2Int(p.x, p.y - 1));
                        char above = At(c, new Vector2Int(p.x, p.y + 1));
                        char left = At(c, new Vector2Int(p.x - 1, p.y));
                        char right = At(c, new Vector2Int(p.x + 1, p.y));

                        if (air && below == '#')
                        {
                            double roll = rnd.NextDouble();
                            if (roll < 0.2) c.decorBack.SetTile(pos, a.grass[rnd.Next(2)]);
                            else if (roll < 0.26) c.decorBack.SetTile(pos, a.mushrooms[rnd.Next(2)]);
                            else if (roll < 0.31)
                            {
                                c.decorBack.SetTile(pos, a.crystals[rnd.Next(2)]);
                                NewGlow(c, roomFx, new Vector3(p.x + 0.5f, p.y + 0.35f, 0f), CyanGlow, new Vector2(1.8f, 1.2f), 0.22f, 1.8f);
                            }
                        }
                        if (ch == '.' && above == '#')
                        {
                            double roll = rnd.NextDouble();
                            if (roll < 0.14) c.decorFront.SetTile(pos, a.vines[rnd.Next(2)]);
                            else if (roll < 0.19) MakeDrip(c, roomFx, p);
                        }
                        if (ch == '.' && left == 'W' && rnd.NextDouble() < 0.4)
                            c.decorBack.SetTile(pos, a.sideVine[rnd.Next(2)]);
                        else if (ch == '.' && right == 'W' && rnd.NextDouble() < 0.4)
                        {
                            c.decorBack.SetTile(pos, a.sideVine[rnd.Next(2)]);
                            c.decorBack.SetTransformMatrix(pos, Matrix4x4.Scale(new Vector3(-1f, 1f, 1f)));
                        }
                        if (ch == '~' && above != '~' && rnd.NextDouble() < 0.3)
                            MakeBubbles(c, roomFx, p);
                    }

                // Halos sobre el ácido y alrededor de los tramos de cristal.
                for (int row = 0; row < r.height; row++)
                {
                    int col = 0;
                    while (col < r.width)
                    {
                        char ch = r.rows[row][col];
                        bool topAcid = ch == '~' && (row == 0 || r.rows[row - 1][col] != '~');
                        bool spike = ch == '^' || ch == 'v';
                        if (!topAcid && !spike) { col++; continue; }
                        int start = col;
                        while (col < r.width && r.rows[row][col] == ch && (ch != '~' || row == 0 || r.rows[row - 1][col] != '~')) col++;
                        int len = col - start;
                        Vector2Int a0 = Cell(r, start, row);
                        float cx = a0.x + len * 0.5f;
                        if (topAcid)
                            NewGlow(c, roomFx, new Vector3(cx, a0.y + 1.1f, 0f), AcidGlow, new Vector2(len * 1.15f + 1f, 1.6f), 0.2f, 1.2f).sortingOrder = 16;
                        else
                            NewGlow(c, roomFx, new Vector3(cx, a0.y + 0.5f, 0f), ch == 'v' ? AmethystGlow : CyanGlow, new Vector2(len * 1.1f + 0.8f, 1.4f), 0.18f, 2f);
                    }
                }
                for (int col = 0; col < r.width; col++)
                {
                    int row = 0;
                    while (row < r.height)
                    {
                        char ch = r.rows[row][col];
                        if (ch != '>' && ch != '<') { row++; continue; }
                        int start = row;
                        while (row < r.height && r.rows[row][col] == ch) row++;
                        Vector2Int top = Cell(r, col, start);
                        float len = row - start;
                        NewGlow(c, roomFx, new Vector3(top.x + 0.5f, top.y + 1f - len * 0.5f, 0f), CyanGlow, new Vector2(1.4f, len * 1.1f + 0.8f), 0.18f, 2f);
                    }
                }
            }
        }

        static void MakeDrip(Ctx c, Transform parent, Vector2Int p)
        {
            // Distancia de caída: hasta el primer sólido / peligro / madera hacia abajo.
            int d = 0;
            while (d < 40)
            {
                char ch = At(c, new Vector2Int(p.x, p.y - d));
                if (ch != '.' && ch != 'C' && ch != 'G' && ch != 'B' && ch != 'b' && ch != '@') break;
                d++;
            }
            if (d < 3 || d >= 40) return;
            var go = new GameObject("Gotera");
            go.transform.SetParent(parent, false);
            go.transform.position = new Vector3(p.x + 0.5f, p.y + 1f, 0f);
            SpriteRenderer sr = NewSprite(c, go.transform, "Gota", c.art.drop[0], new Vector3(0f, -0.5f, 0f), 6);
            var drip = go.AddComponent<DripEmitter>();
            drip.dropRenderer = sr;
            drip.frames = c.art.drop;
            drip.fallDistance = d - 1f;
        }

        static void MakeBubbles(Ctx c, Transform parent, Vector2Int p)
        {
            SpriteRenderer sr = NewSprite(c, parent, "Burbujas", c.art.bubbles[0], new Vector3(p.x + 0.5f, p.y + 0.9f, 0f), 16);
            var anim = sr.gameObject.AddComponent<RandomOneShotAnim>();
            anim.frames = c.art.bubbles;
            anim.frameDuration = 0.09f;
            anim.interval = new Vector2(1.2f, 4f);
            anim.jitterX = 0.3f;
        }

        // ------------------------------------------------------------------ jugador, cámara, HUD

        static void WireSystems(Ctx c, Dictionary<string, RoomZone> rooms, Checkpoint start)
        {
            GameObject systems = GameObject.Find("GameSystems");
            GameObject playerGo = GameObject.Find("Player");
            GameObject camGo = GameObject.Find("Main Camera");
            if (camGo == null)
            {
                camGo = new GameObject("Main Camera");
                camGo.tag = "MainCamera";
                camGo.AddComponent<Camera>();
                camGo.AddComponent<AudioListener>();
            }

            foreach (GameHUD old in systems.GetComponents<GameHUD>()) Object.DestroyImmediate(old);
            var checkpoints = GetOrAdd<CheckpointManager>(systems);
            checkpoints.initialCheckpoint = start;
            checkpoints.defaultSpawnPoint = start.transform;

            PortalManager portals = systems.GetComponent<PortalManager>();
            if (portals != null)
            {
                portals.portalSurfaceMask = 1 << c.portal;
                portals.surfaceProbeMask = (1 << c.ground) | (1 << c.wall) | (1 << c.portal) | (1 << c.hazard);
            }

            // ---- Jugador
            Vector3 spawn = start.RespawnPosition;
            playerGo.transform.position = spawn;
            var death = playerGo.GetComponent<PlayerDeathHandler>();
            var dash = playerGo.GetComponent<PlayerDash>();
            var movement = playerGo.GetComponent<PlayerMovement>();
            var gun = playerGo.GetComponent<PortalGun>();
            var rb = playerGo.GetComponent<Rigidbody2D>();
            if (death != null)
            {
                death.killY = c.minBottom - 12f;
                death.hazardMask = 1 << c.hazard;
            }
            if (movement != null)
            {
                movement.groundMask = (1 << c.ground) | (1 << c.wall) | (1 << c.portal) | (1 << c.oneWay);
                movement.wallMask = 1 << c.wall;
            }
            if (gun != null)
            {
                gun.raycastMask = (1 << c.ground) | (1 << c.wall) | (1 << c.portal) | (1 << c.hazard);
                gun.unlocked = false;
            }
            if (rb != null) rb.position = spawn;

            // ---- Cámara por salas
            var cam = camGo.GetComponent<Camera>();
            cam.orthographic = true;
            cam.orthographicSize = OrthoSize;
            cam.clearFlags = CameraClearFlags.SolidColor;
            cam.backgroundColor = new Color(0.067f, 0.02f, 0.137f, 1f);
            foreach (CameraFollow f in camGo.GetComponents<CameraFollow>()) Object.DestroyImmediate(f);
            var roomCam = GetOrAdd<RoomCamera>(camGo);
            roomCam.target = playerGo.transform;
            roomCam.targetBody = rb;
            camGo.transform.position = new Vector3(spawn.x, spawn.y, -10f);
            if (gun != null) gun.aimCamera = cam;

            // ---- Fondo parallax (3 capas + partículas animadas)
            BuildBackground(c, camGo.transform);

            // ---- Motas de luz
            var motesGo = new GameObject("Motas_de_Luz");
            var motes = motesGo.AddComponent<AmbientMotes>();
            motes.viewCamera = cam;
            motes.frames = c.art.mote;
            motes.material = c.art.mat;

            // ---- HUD y director
            var hud = GetOrAdd<LevelHUD>(systems);
            hud.font = c.art.font;
            hud.gemIcon = c.art.gem[0];
            hud.player = death;
            hud.goal = c.goal;

            var director = GetOrAdd<LevelDirector>(systems);
            director.levelNumber = 1;
            director.totalGems = c.data.rooms.Sum(r => r.rows.Sum(row => row.Count(ch => ch == 'G')));
            director.rooms = rooms.Values.OrderBy(z => z.index).ToArray();
            director.player = death;
            director.playerDash = dash;
            director.portalGun = gun;
            director.roomCamera = roomCam;
            director.hud = hud;
            director.motes = motes;
            director.portalGunUnlockedAtStart = false;
        }

        static void BuildBackground(Ctx c, Transform cam)
        {
            var root = new GameObject("Fondo_Parallax");
            var pb = root.AddComponent<ParallaxBackground>();
            pb.cameraTransform = cam;
            const float scale = 1.25f;                       // 320x180 a 16 PPU = 20 x 11.25 -> 25 x 14.06
            float width = c.art.bg1.rect.width / c.art.bg1.pixelsPerUnit * scale;
            var layers = new List<ParallaxBackground.Layer>();
            layers.Add(BgLayer(c, root.transform, "Capa1_Lejana", new[] { c.art.bg1 }, -100, 0.04f, width, scale));
            layers.Add(BgLayer(c, root.transform, "Capa2_Media", new[] { c.art.bg2 }, -90, 0.12f, width, scale));
            layers.Add(BgLayer(c, root.transform, "Capa3_Cercana", new[] { c.art.bg3 }, -80, 0.25f, width, scale));
            layers.Add(BgLayer(c, root.transform, "Capa4_Particulas", c.art.bg4, -70, 0.4f, width, scale));
            pb.layers = layers.ToArray();
        }

        static ParallaxBackground.Layer BgLayer(Ctx c, Transform parent, string name, Sprite[] frames, int order, float factor, float width, float scale)
        {
            var layerGo = new GameObject(name);
            layerGo.transform.SetParent(parent, false);
            for (int k = -1; k <= 1; k++)
            {
                SpriteRenderer sr = NewSprite(c, layerGo.transform, "Copia_" + (k + 1), frames[0], new Vector3(k * width, 0f, 0f), order);
                sr.transform.localScale = new Vector3(scale, scale, 1f);
                if (frames.Length > 1)
                {
                    var anim = sr.gameObject.AddComponent<SpriteFrameAnimator>();
                    anim.frames = frames;
                    anim.frameDuration = 0.14f;
                    anim.useUnscaledTime = false;
                }
            }
            var layer = new ParallaxBackground.Layer();
            layer.root = layerGo.transform;
            layer.factorX = factor;
            layer.width = width;
            return layer;
        }

        // ------------------------------------------------------------------ utilidades

        static T GetOrAdd<T>(GameObject go) where T : Component
        {
            T comp = go.GetComponent<T>();
            return comp != null ? comp : go.AddComponent<T>();
        }

        static void EnsureFolder(string parent, string name)
        {
            if (!AssetDatabase.IsValidFolder(parent + "/" + name)) AssetDatabase.CreateFolder(parent, name);
        }

        static void AddToBuildSettings(string path)
        {
            var list = new List<EditorBuildSettingsScene>(EditorBuildSettings.scenes);
            if (list.Any(s => s.path == path)) return;
            list.Add(new EditorBuildSettingsScene(path, true));
            EditorBuildSettings.scenes = list.ToArray();
        }
    }
}
#endif
