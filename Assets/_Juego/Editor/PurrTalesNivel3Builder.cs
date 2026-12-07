#if UNITY_EDITOR
using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Text;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.Tilemaps;
using Object = UnityEngine.Object;

namespace PurrTales.EditorTools
{
    /// <summary>
    /// Construye la escena jugable del Nivel 3 (La Fortaleza) a partir de Levels/Nivel3/Nivel3_Salas.json
    /// (20 salas, 4 zonas, 10 gemas, 0 traslapes, jefe final Villano de 3 fases en Sala 19 y rescate en Sala 20):
    ///  - Tilemaps con autotile de la Fortaleza (# obsidiana, W muro escalable cian, P superficie universal de portales,
    ///    = plataforma one-way, ^/v/</> pinchos de hierro, ~ lava arcana animada y decoración gótica).
    ///  - Colisiones fusionadas por capa (Ground, Wall, PortalSurface, OneWay, Hazard) y sellado de bordes.
    ///  - Cráneos Flotantes (K), Plataformas Quebradizas (D con CrumblingPlatform enlazadas), Orbes Oscuros (orbs[]),
    ///    Conductos de Energía (conduits[]), Jefe Final (VillainBoss + BossGate) y Hechicera (SorceressNPC).
    ///  - Fondo parallax de 4 capas de la Fortaleza (con partículas animadas), motas, Vista Táctica (tacticalMaxSize = 22)
    ///    y cierre final del juego en Sala 20.
    /// La escena queda en Assets/_Juego/Scenes/Nivel3_Fortaleza.unity y en EditorBuildSettings.
    /// </summary>
    public static partial class PurrTalesNivel3Builder
    {
        const string Root = "Assets/_Juego";
        public const string ScenePath = Root + "/Scenes/Nivel3_Fortaleza.unity";
        const string BaseScenePath = Root + "/Scenes/PurrTales_Prueba.unity";
        const string DataPath = Root + "/Levels/Nivel3/Nivel3_Salas.json";
        const string GenDir = Root + "/Generated/Nivel3";
        const string TilesDir = GenDir + "/Tiles";
        const string SpriteMatPath = Root + "/Generated/PurrTales_SpriteUnlit.mat";
        const string FontAssetPath = Root + "/UI/Fuente_Pixel_5x7.asset";

        const string N3 = Root + "/Art/Purr-tales/Nivel3_Fortaleza";
        const string N2 = Root + "/Art/Purr-tales/Nivel2_Torre";
        const string N1Anim = Root + "/Art/Purr-tales/Nivel1_Grutas/Animado";
        const string Chars = Root + "/Art/Purr-tales/Compartido/Personajes";

        const string TilesetPath = N3 + "/N3_Tileset_Fortaleza.png";
        const string TilesetRulesPath = N3 + "/N3_Tileset_Fortaleza_reglas.json";
        const string DecorPath = N3 + "/N3_Plataformas_Decoracion.png";
        const string LavaPath = N3 + "/N3_Lava_Arcana.png";
        const string SkullPath = N3 + "/N3_Craneo_Flotante.png";
        const string OrbPath = N3 + "/N3_Orbe_Oscuro.png";
        const string ConduitPath = N3 + "/N3_Conducto_Energia.png";
        const string Bg1Path = N3 + "/Fondos/N3_Fondo_1_Salon_Lejano.png";
        const string Bg2Path = N3 + "/Fondos/N3_Fondo_2_Columnas.png";
        const string Bg3Path = N3 + "/Fondos/N3_Fondo_3_Cadenas_Estandartes.png";
        const string Bg4Path = N3 + "/Fondos/N3_Fondo_4_Particulas.png";

        const string SpikesPath = N2 + "/N2_Pinchos_Hierro.png";
        const string CrumblePath = N2 + "/N2_Plataforma_Desmorona.png";
        const string PortalSurfacePath = Root + "/Art/Nuevos_Gameplay/Superficie_Portal_Universal/Superficie_Portal_Universal.png";
        const string PortalRulesPath = Root + "/Art/Nuevos_Gameplay/Superficie_Portal_Universal/Superficie_Portal_Universal_reglas.json";

        const string VillainPath = Chars + "/Villano.png";
        const string SorceressPath = Chars + "/Hechicera.png";
        // Pelea nueva del jefe y final
        const string TrueFormPath = Chars + "/Villano_Forma_Verdadera.png";
        const string SorcererPath = Chars + "/Hechicero.png";
        const string SpellsPath = N3 + "/N3_Hechizos_Jefe.png";
        const string ShieldPath = N3 + "/N3_Escudo_Jefe.png";

        const string GemPath = N1Anim + "/N1_Gema.png";
        const string LanternPath = N1Anim + "/N1_Farol_Checkpoint.png";
        const string HeartPath = N1Anim + "/N1_Corazon_Meta.png";
        const string AltarPath = N1Anim + "/N1_Altar_Meta.png";
        const string GlowPath = N1Anim + "/N1_Brillo.png";
        const string MotePath = N1Anim + "/N1_Mota.png";

        public static readonly string[] SlicedTextures =
        {
            TilesetPath, DecorPath, LavaPath, SkullPath, OrbPath, ConduitPath, Bg4Path,
            SpikesPath, CrumblePath, PortalSurfacePath, VillainPath, SorceressPath,
            GemPath, LanternPath, HeartPath, AltarPath, GlowPath, MotePath
        };

        const float OrthoSize = 6.75f;
        const float TacticalMaxSize = 22f;
        const string AutoSolids = "#WP";

        static readonly Color WallCyanTint = new Color(0.55f, 0.92f, 1f, 1f);
        static readonly Color ZoneAColor = new Color(1f, 0.56f, 0.36f, 1f);
        static readonly Color ZoneBColor = new Color(0.76f, 0.52f, 1f, 1f);
        static readonly Color ZoneCColor = new Color(0.52f, 0.88f, 1f, 1f);
        static readonly Color ZoneDColor = new Color(0.98f, 0.42f, 0.66f, 1f);
        static readonly Color LavaGlow = new Color(1f, 0.34f, 0.24f, 1f);
        static readonly Color ArcaneGlow = new Color(0.76f, 0.38f, 1f, 1f);
        static readonly Color CyanGlow = new Color(0.55f, 0.97f, 0.93f, 1f);
        static readonly Color PinkGlow = new Color(0.95f, 0.42f, 0.68f, 1f);
        static readonly Color GoldGlow = new Color(1f, 0.88f, 0.45f, 1f);
        static readonly Color CrimsonGlow = new Color(1f, 0.28f, 0.45f, 1f);

        // ------------------------------------------------------------------ datos JSON

        class OrbSpec
        {
            public int c0, r0, c1, r1;
            public float speed, phase;
        }

        class ConduitSpec
        {
            public List<Vector2Int> cells = new List<Vector2Int>(); // (col, row)
            public float onSeconds, offSeconds, phase;
        }

        class Room
        {
            public string id, name, zone, zoneName, kind;
            public int w, h, ox, top;
            public string entrySide = "L", exitSide = "R";
            public int entryVal, exitVal;
            public string[] rows;
            public List<OrbSpec> orbs = new List<OrbSpec>();
            public List<ConduitSpec> conduits = new List<ConduitSpec>();
            public List<Vector2Int> bossPhases = new List<Vector2Int>(); // (col, row)
            public int index;
            public RoomZone zoneComp;
            public Transform objects;

            public char Ch(int col, int row)
            {
                if (row < 0 || row >= h || col < 0 || col >= w) return '.';
                string s = rows[row];
                return col < s.Length ? s[col] : '.';
            }
        }

        class Data
        {
            public int level = 3;
            public string title = "La Fortaleza";
            public bool portalGunUnlockedAtStart = true;
            public int totalGems = 10;
            public List<Room> rooms = new List<Room>();
        }

        class Art
        {
            public Material mat;
            public BitmapFont font;
            public Sprite[] tileset, decor, lava, skull, orb, conduit, spikes, crumble, portal,
                villain, sorceress, gem, lantern, heart, mote, bg4,
                trueForm, sorcerer, spells, shield;
            public Sprite altar, glow, bg1, bg2, bg3;
            public Dictionary<int, int> rockByMask = new Dictionary<int, int>();
            public Dictionary<int, int> portalBySides = new Dictionary<int, int>();

            public Tile[] rock;
            public AnimatedTile[] portalTiles;
            public Tile[] spikeTiles;
            public AnimatedTile lavaTile;
            public Tile platL, platM, platR, platSingle;
            public Tile winTop, winBot, colTop, colMid, brazier, rubble;
        }

        class Ctx
        {
            public Art art;
            public Data data;
            public Dictionary<Vector2Int, char> map = new Dictionary<Vector2Int, char>();
            public HashSet<Vector2Int> outside = new HashSet<Vector2Int>();
            public int ground, wall, portal, hazard, oneWay;
            public Tilemap terrain, walls, portals, oneWays, spikes, lava, decorBack;
            public Transform levelRoot, entities, fx, hazards, roomsRoot, colliders;
            public float minBottom;
            public LevelGoal goal;
            public Checkpoint start;
            public List<string> warnings = new List<string>();
            public int gems;
        }

        // ------------------------------------------------------------------ menú y CLI

        [MenuItem("Purr-tales/Construir Nivel 3 (Fortaleza)", false, 40)]
        public static void RebuildFromMenu()
        {
            if (EditorApplication.isPlayingOrWillChangePlaymode)
            {
                EditorUtility.DisplayDialog("Purr-tales", "Sal del modo Play antes de construir el nivel.", "OK");
                return;
            }
            if (File.Exists(ScenePath) &&
                !EditorUtility.DisplayDialog("Purr-tales",
                    "Esto vuelve a generar " + ScenePath + " desde Levels/Nivel3/Nivel3_Salas.json.\n" +
                    "Los cambios hechos a mano en esa escena se pierden.\n\n¿Continuar?", "Construir", "Cancelar"))
                return;
            if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
            if (Build(true)) EditorSceneManager.OpenScene(ScenePath);
        }

        [MenuItem("Purr-tales/Abrir Nivel 3 (Fortaleza)", false, 41)]
        public static void OpenFromMenu()
        {
            if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
            if (!File.Exists(ScenePath) && !Build(true)) return;
            EditorSceneManager.OpenScene(ScenePath);
        }

        /// <summary>Entrypoint para Unity -batchmode -quit -projectPath . -executeMethod PurrTales.EditorTools.PurrTalesNivel3Builder.BuildFromCLI</summary>
        public static void BuildFromCLI()
        {
            bool ok = Build(false);
            if (!ok)
            {
                Debug.LogError("[PurrTales] BuildFromCLI: falló la construcción de Nivel 3.");
                EditorApplication.Exit(1);
                return;
            }
            bool auditOk = AuditBuiltScene();
            if (!auditOk)
            {
                Debug.LogError("[PurrTales] BuildFromCLI: falló la auditoría de Nivel 3.");
                EditorApplication.Exit(1);
                return;
            }
            File.WriteAllText("ProjectSettings/PurrTalesSetup_Nivel3_v1.txt",
                "Nivel 3 (La Fortaleza) integrado. Borra este archivo para volver a construirlo.\n");
            Debug.Log("[PurrTales] BuildFromCLI: Nivel 3 construido y auditado con éxito.");
        }

        // ------------------------------------------------------------------ construcción

        public static bool Build(bool interactive)
        {
            try
            {
                EditorUtility.DisplayProgressBar("Purr-tales · Nivel 3", "Verificando arte...", 0.05f);
                ConfigureArt();
                EnsureFolder(Root + "/Generated", "Nivel3");
                EnsureFolder(GenDir, "Tiles");

                var c = new Ctx();
                c.data = LoadData();
                c.art = LoadArt();

                EditorUtility.DisplayProgressBar("Purr-tales · Nivel 3", "Creando tiles...", 0.15f);
                CreateTiles(c.art);

                EditorUtility.DisplayProgressBar("Purr-tales · Nivel 3", "Preparando escena base...", 0.22f);
                Scene scene = OpenBaseScene();
                c.ground = EnsureLayer(GameLayers.Ground);
                c.wall = EnsureLayer(GameLayers.Wall);
                c.portal = EnsureLayer(GameLayers.PortalSurface);
                c.hazard = EnsureLayer(GameLayers.Hazard);
                c.oneWay = EnsureLayer(GameLayers.OneWay);

                BuildWorldMap(c);
                CreateGrid(c);

                EditorUtility.DisplayProgressBar("Purr-tales · Nivel 3", "Pintando la Fortaleza...", 0.35f);
                PaintTiles(c);
                BuildColliders(c);
                SealEdges(c);
                BuildStaticHazards(c);

                EditorUtility.DisplayProgressBar("Purr-tales · Nivel 3", "Salas, enemigos, jefe y rescate...", 0.55f);
                BuildRoomsAndEntities(c);

                EditorUtility.DisplayProgressBar("Purr-tales · Nivel 3", "Decoración y halos...", 0.75f);
                BuildDecor(c);

                EditorUtility.DisplayProgressBar("Purr-tales · Nivel 3", "Jugador, cámara, fondos y HUD...", 0.85f);
                WireSystems(c);

                EditorUtility.DisplayProgressBar("Purr-tales · Nivel 3", "Guardando escena...", 0.95f);
                EditorSceneManager.MarkSceneDirty(scene);
                if (!EditorSceneManager.SaveScene(scene, ScenePath))
                    throw new Exception("No se pudo guardar " + ScenePath);
                AddToBuildSettings(ScenePath);
                AssetDatabase.SaveAssets();

                foreach (string w in c.warnings) Debug.LogWarning("[PurrTales] Nivel 3: " + w);
                Debug.Log("[PurrTales] Nivel 3 (Fortaleza) construido en " + ScenePath +
                    " con " + c.data.rooms.Count + " salas y " + c.gems + " gemas.");

                if (interactive)
                    EditorUtility.DisplayDialog("Purr-tales", "Nivel 3 listo:\n" + ScenePath +
                        "\n\nDesde el mapa, el nodo FORTALEZA ya abre esta escena.\nTab = vista táctica · R = reintentar · Esc = pausa.", "OK");
                return true;
            }
            catch (Exception e)
            {
                Debug.LogError("[PurrTales] No se pudo construir el Nivel 3: " + e);
                return false;
            }
            finally
            {
                EditorUtility.ClearProgressBar();
            }
        }

        // ------------------------------------------------------------------ arte y datos

        internal static void ConfigureArt()
        {
            // Asegura que las texturas recortadas estén listas con PPU=16 según PurrTalesArtSetup.
            var missing = new List<string>();
            foreach (string path in SlicedTextures)
            {
                if (!File.Exists(path)) { Debug.LogWarning("[PurrTales] Falta textura: " + path); continue; }
                if (AssetDatabase.LoadAllAssetsAtPath(path).OfType<Sprite>().Count() == 0)
                    missing.Add(path);
            }
            if (missing.Count > 0)
                PurrTalesArtSetup.ConfigureTextures(missing);

            // Hojas nuevas (pelea del jefe y final): se recortan con su propia regla si aún no tienen sus cuadros.
            var sheets = new[]
            {
                new { path = TrueFormPath, w = 48, h = 48, n = 20 },
                new { path = SorcererPath, w = 32, h = 32, n = 14 },
                new { path = SpellsPath, w = 16, h = 16, n = 20 },
                new { path = ShieldPath, w = 32, h = 32, n = 8 },
            };
            var redo = new List<string>();
            foreach (var sh in sheets)
            {
                if (!File.Exists(sh.path)) { Debug.LogWarning("[PurrTales] Falta textura: " + sh.path); continue; }
                PurrTalesArtSetup.AddSliceRule(sh.path, sh.w, sh.h, new Vector2(0.5f, 0.5f));
                if (NeedsGridSlice(sh.path, sh.n)) redo.Add(sh.path);
            }
            if (redo.Count > 0) PurrTalesArtSetup.ConfigureTextures(redo);
        }

        /// <summary>
        /// La hoja se vuelve a recortar si no tiene exactamente sus cuadros de cuadrícula o si Unity la importó
        /// con su configuración por defecto (100 px por unidad, filtro bilineal, compresión): así pasaba con
        /// Villano_Forma_Verdadera.png (36 recortes automáticos chuecos) y Hechicero.png (diminuto y borroso).
        /// </summary>
        static bool NeedsGridSlice(string path, int frames)
        {
            if (AssetDatabase.LoadAllAssetsAtPath(path).OfType<Sprite>().Count() != frames) return true;
            var ti = AssetImporter.GetAtPath(path) as TextureImporter;
            if (ti == null) return false;
            return ti.spriteImportMode != SpriteImportMode.Multiple
                || Mathf.Abs(ti.spritePixelsPerUnit - 16f) > 0.01f
                || ti.filterMode != FilterMode.Point
                || ti.textureCompression != TextureImporterCompression.Uncompressed;
        }

        static Data LoadData()
        {
            var ta = AssetDatabase.LoadAssetAtPath<TextAsset>(DataPath);
            string text = ta != null ? ta.text : (File.Exists(DataPath) ? File.ReadAllText(DataPath) : null);
            if (string.IsNullOrEmpty(text)) throw new Exception("Falta " + DataPath);

            var root = MiniJson.Parse(text) as Dictionary<string, object>;
            if (root == null || !root.ContainsKey("rooms")) throw new Exception("El JSON del Nivel 3 no tiene salas.");

            var d = new Data();
            d.level = (int)Num(root, "level", 3);
            d.title = Str(root, "title");
            d.portalGunUnlockedAtStart = !root.ContainsKey("portalGunUnlockedAtStart") || !(root["portalGunUnlockedAtStart"] is bool) || (bool)root["portalGunUnlockedAtStart"];
            d.totalGems = (int)Num(root, "totalGems", 10);

            int index = 0;
            foreach (object o in (List<object>)root["rooms"])
            {
                var j = (Dictionary<string, object>)o;
                var r = new Room();
                r.id = Str(j, "id");
                r.name = Str(j, "name");
                r.zone = Str(j, "zone");
                r.zoneName = Str(j, "zoneName");
                r.kind = Str(j, "kind");
                r.w = (int)Num(j, "width", 0);
                r.h = (int)Num(j, "height", 0);
                r.ox = (int)Num(j, "originX", 0);
                r.top = (int)Num(j, "originTop", 0);

                var entry = j.ContainsKey("entry") ? j["entry"] as List<object> : null;
                var exit = j.ContainsKey("exit") ? j["exit"] as List<object> : null;
                if (entry != null && entry.Count == 2) { r.entrySide = entry[0] as string; r.entryVal = (int)F(entry[1]); }
                if (exit != null && exit.Count == 2) { r.exitSide = exit[0] as string; r.exitVal = (int)F(exit[1]); }

                r.rows = ((List<object>)j["rows"]).Select(x => (string)x).ToArray();
                if (r.rows.Length != r.h) throw new Exception("La sala " + r.id + " tiene " + r.rows.Length + " filas y declara " + r.h);

                if (j.ContainsKey("orbs") && j["orbs"] is List<object>)
                {
                    foreach (object eo in (List<object>)j["orbs"])
                    {
                        var od = (Dictionary<string, object>)eo;
                        r.orbs.Add(new OrbSpec
                        {
                            c0 = (int)Num(od, "c0", 0),
                            r0 = (int)Num(od, "r0", 0),
                            c1 = (int)Num(od, "c1", 0),
                            r1 = (int)Num(od, "r1", 0),
                            speed = Num(od, "speed", 3.5f),
                            phase = Num(od, "phase", 0f)
                        });
                    }
                }

                if (j.ContainsKey("conduits") && j["conduits"] is List<object>)
                {
                    foreach (object ec in (List<object>)j["conduits"])
                    {
                        var cd = (Dictionary<string, object>)ec;
                        var spec = new ConduitSpec
                        {
                            onSeconds = Num(cd, "onSeconds", 1.2f),
                            offSeconds = Num(cd, "offSeconds", 1.5f),
                            phase = Num(cd, "phase", 0f)
                        };
                        if (cd.ContainsKey("cells") && cd["cells"] is List<object>)
                        {
                            foreach (object cellObj in (List<object>)cd["cells"])
                            {
                                var pair = cellObj as List<object>;
                                if (pair != null && pair.Count >= 2)
                                    spec.cells.Add(new Vector2Int((int)F(pair[0]), (int)F(pair[1])));
                            }
                        }
                        if (spec.cells.Count > 0) r.conduits.Add(spec);
                    }
                }

                if (j.ContainsKey("bossPhases") && j["bossPhases"] is List<object>)
                {
                    foreach (object bp in (List<object>)j["bossPhases"])
                    {
                        var pair = bp as List<object>;
                        if (pair != null && pair.Count >= 2)
                            r.bossPhases.Add(new Vector2Int((int)F(pair[0]), (int)F(pair[1])));
                    }
                }

                r.index = ++index;
                d.rooms.Add(r);
            }
            return d;
        }

        static Art LoadArt()
        {
            var a = new Art();
            a.mat = AssetDatabase.LoadAssetAtPath<Material>(SpriteMatPath);
            a.font = AssetDatabase.LoadAssetAtPath<BitmapFont>(FontAssetPath);

            a.tileset = Slices(TilesetPath, 48);
            a.decor = Slices(DecorPath, 16);
            a.lava = Slices(LavaPath, 8);
            a.skull = Slices(SkullPath, 11);
            a.orb = Slices(OrbPath, 8);
            a.conduit = Slices(ConduitPath, 8);
            a.spikes = Slices(SpikesPath, 4);
            a.crumble = Slices(CrumblePath, 8);
            a.portal = Slices(PortalSurfacePath, 64);
            a.villain = Slices(VillainPath, 21);
            a.sorceress = Slices(SorceressPath, 10);
            a.trueForm = Slices(TrueFormPath, 20);
            a.sorcerer = Slices(SorcererPath, 14);
            a.spells = Slices(SpellsPath, 20);
            a.shield = Slices(ShieldPath, 8);

            a.gem = Slices(GemPath, 8);
            a.lantern = Slices(LanternPath, 10);
            a.heart = Slices(HeartPath, 8);
            a.altar = Slices(AltarPath, 1)[0];
            a.glow = Single(GlowPath);
            a.mote = Slices(MotePath, 4);

            a.bg1 = Single(Bg1Path);
            a.bg2 = Single(Bg2Path);
            a.bg3 = Single(Bg3Path);
            a.bg4 = Slices(Bg4Path, 8);

            foreach (object o in (List<object>)MiniJson.Parse(File.ReadAllText(TilesetRulesPath)))
            {
                var j = (Dictionary<string, object>)o;
                int mask = (int)Num(j, "mask", 0);
                int idx = (int)Num(j, "index", 0);
                if (!a.rockByMask.ContainsKey(mask)) a.rockByMask[mask] = idx;
            }
            var pr = (Dictionary<string, object>)MiniJson.Parse(File.ReadAllText(PortalRulesPath));
            foreach (object o in (List<object>)pr["tiles"])
            {
                var j = (Dictionary<string, object>)o;
                var s = (Dictionary<string, object>)j["lados_expuestos"];
                a.portalBySides[SidesKey(Num(s, "N", 0) == 1, Num(s, "E", 0) == 1, Num(s, "S", 0) == 1, Num(s, "O", 0) == 1)] = (int)Num(j, "index", 0);
            }
            return a;
        }

        // ------------------------------------------------------------------ tiles

        static void CreateTiles(Art a)
        {
            a.rock = new Tile[a.tileset.Length];
            for (int i = 0; i < a.tileset.Length; i++)
                a.rock[i] = MakeTile("Fortaleza_" + i, a.tileset[i]);

            a.portalTiles = new AnimatedTile[16];
            for (int i = 0; i < 16; i++)
            {
                int col = i % 4, row = i / 4;
                var frames = new Sprite[4];
                for (int f = 0; f < 4; f++) frames[f] = a.portal[row * 16 + f * 4 + col];
                a.portalTiles[i] = MakeAnimTile("Portal_" + i, frames, 1000f / 150f, 0);
            }

            string[] spikeNames = { "Suelo", "Techo", "ParedIzq", "ParedDer" };
            a.spikeTiles = new Tile[4];
            for (int d = 0; d < 4; d++)
                a.spikeTiles[d] = MakeTile("Pincho_" + spikeNames[d], a.spikes[d]);

            a.lavaTile = MakeAnimTile("Lava_Arcana", a.lava, 8f, 0);

            a.platL = MakeTile("Plataforma_Izq", a.decor[0]);
            a.platM = MakeTile("Plataforma_Centro", a.decor[1]);
            a.platR = MakeTile("Plataforma_Der", a.decor[2]);
            a.platSingle = MakeTile("Plataforma_Unica", a.decor[3]);

            a.winTop = MakeTile("Decor_Ventana_Sup", a.decor[4]);
            a.winBot = MakeTile("Decor_Ventana_Inf", a.decor[12]);
            a.colTop = MakeTile("Decor_Columna_Sup", a.decor[5]);
            a.colMid = MakeTile("Decor_Columna_Cuerpo", a.decor[13]);
            a.brazier = MakeTile("Decor_Brasero", a.decor[6]);
            a.rubble = MakeTile("Decor_Escombro", a.decor[8]);
        }

        static Tile MakeTile(string name, Sprite sprite)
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
            t.colliderType = Tile.ColliderType.None;
            EditorUtility.SetDirty(t);
            return t;
        }

        static AnimatedTile MakeAnimTile(string name, Sprite[] frames, float fps, int startFrame)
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
            t.m_TileColliderType = Tile.ColliderType.None;
            EditorUtility.SetDirty(t);
            return t;
        }

        // ------------------------------------------------------------------ escena base y mapa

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
                throw new Exception("La escena base no tiene Player/GameSystems; reconstrúyela desde el menú Purr-tales.");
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

        static Vector2Int Cell(Room r, int col, int row)
        {
            return new Vector2Int(r.ox + col, r.top - 1 - row);
        }

        static Vector2 CellCenter(Room r, int col, int row)
        {
            Vector2Int c = Cell(r, col, row);
            return new Vector2(c.x + 0.5f, c.y + 0.5f);
        }

        static Vector2 CellFloor(Room r, int col, int row)
        {
            Vector2Int c = Cell(r, col, row);
            return new Vector2(c.x + 0.5f, c.y);
        }

        static Rect RoomRect(Room r)
        {
            return new Rect(r.ox, r.top - r.h, r.w, r.h);
        }

        static void BuildWorldMap(Ctx c)
        {
            float minBottom = float.MaxValue;
            foreach (Room r in c.data.rooms)
            {
                for (int row = 0; row < r.h; row++)
                    for (int col = 0; col < r.w; col++)
                    {
                        Vector2Int p = Cell(r, col, row);
                        if (c.map.ContainsKey(p)) c.warnings.Add("La sala " + r.id + " se encima con otra en " + p);
                        c.map[p] = r.Ch(col, row);
                    }
                minBottom = Mathf.Min(minBottom, r.top - r.h);
            }
            c.minBottom = minBottom;

            // Obsidiana alrededor de las salas (lados y techo) para que nadie escape del mundo;
            // debajo de fosos / salidas B no se rellena.
            foreach (Room r in c.data.rooms)
            {
                int bottom = r.top - r.h;
                for (int x = r.ox - 2; x < r.ox + r.w + 2; x++)
                    for (int y = bottom; y < r.top + 2; y++)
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
            return c.outside.Contains(p) ? '#' : '.';
        }

        static bool SolidAt(Ctx c, int x, int y)
        {
            return AutoSolids.IndexOf(At(c, new Vector2Int(x, y))) >= 0;
        }

        // ------------------------------------------------------------------ grid y pintado

        static void CreateGrid(Ctx c)
        {
            var root = new GameObject("Nivel3_Fortaleza");
            c.levelRoot = root.transform;
            var grid = root.AddComponent<Grid>();
            grid.cellSize = new Vector3(1f, 1f, 0f);

            c.decorBack = NewTilemap(c, "Decoracion_Fondo", 0, -2, Color.white);
            c.terrain = NewTilemap(c, "Terreno_Fortaleza", c.ground, 0, Color.white);
            c.walls = NewTilemap(c, "Muro_Escalable", c.wall, 0, WallCyanTint);
            c.portals = NewTilemap(c, "Superficie_Portal", c.portal, 1, Color.white);
            c.oneWays = NewTilemap(c, "Plataformas_UnSentido", c.oneWay, 1, Color.white);
            c.spikes = NewTilemap(c, "Pinchos_Hierro", c.hazard, 2, Color.white);
            c.lava = NewTilemap(c, "Lava_Arcana", c.hazard, 15, Color.white);

            c.entities = Group(c.levelRoot, "Objetos");
            c.fx = Group(c.levelRoot, "Efectos");
            c.hazards = Group(c.levelRoot, "Peligros_Colisiones");
            c.hazards.gameObject.layer = c.hazard;
            c.roomsRoot = Group(c.levelRoot, "Salas");
            c.colliders = Group(c.levelRoot, "Colisiones");
        }

        static Tilemap NewTilemap(Ctx c, string name, int layer, int order, Color tint)
        {
            var go = new GameObject(name);
            go.layer = layer;
            go.transform.SetParent(c.levelRoot, false);
            var tm = go.AddComponent<Tilemap>();
            tm.color = tint;
            var tr = go.AddComponent<TilemapRenderer>();
            tr.sortingOrder = order;
            tr.mode = TilemapRenderer.Mode.Chunk;
            if (c.art.mat != null) tr.sharedMaterial = c.art.mat;
            return tm;
        }

        static void PaintTiles(Ctx c)
        {
            foreach (KeyValuePair<Vector2Int, char> kv in c.map) PaintCell(c, kv.Key, kv.Value);
            foreach (Vector2Int p in c.outside) PaintCell(c, p, '#');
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
                    c.walls.SetTile(pos, a.rock[RockIndex(c, p)]);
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
                    Tile t = l && r ? a.platM : (!l && !r ? a.platSingle : (!l ? a.platL : a.platR));
                    c.oneWays.SetTile(pos, t);
                    break;
                }
                case '^': c.spikes.SetTile(pos, a.spikeTiles[0]); break;
                case 'v': c.spikes.SetTile(pos, a.spikeTiles[1]); break;
                case '>': c.spikes.SetTile(pos, a.spikeTiles[2]); break;
                case '<': c.spikes.SetTile(pos, a.spikeTiles[3]); break;
                case '~':
                {
                    // N3_Lava_Arcana tiene sprites de 16x32 (1 tile de ancho x 2 tiles de alto):
                    // se pinta en la fila superior de cada columna de lava y se ajusta a 2 tiles o 1 tile de profundidad.
                    bool aboveLava = At(c, new Vector2Int(p.x, p.y + 1)) == '~';
                    if (aboveLava) break;
                    bool belowLava = At(c, new Vector2Int(p.x, p.y - 1)) == '~';
                    c.lava.SetTile(pos, a.lavaTile);
                    Matrix4x4 mtx = belowLava
                        ? Matrix4x4.TRS(new Vector3(0f, -0.5f, 0f), Quaternion.identity, Vector3.one)
                        : Matrix4x4.TRS(Vector3.zero, Quaternion.identity, new Vector3(1f, 0.5f, 1f));
                    c.lava.SetTransformMatrix(pos, mtx);
                    break;
                }
            }
        }

        static int RockIndex(Ctx c, Vector2Int p)
        {
            bool n = SolidAt(c, p.x, p.y + 1), e = SolidAt(c, p.x + 1, p.y), s = SolidAt(c, p.x, p.y - 1), w = SolidAt(c, p.x - 1, p.y);
            int mask = (n ? 1 : 0) | (e ? 4 : 0) | (s ? 16 : 0) | (w ? 64 : 0);
            if (n && e && SolidAt(c, p.x + 1, p.y + 1)) mask |= 2;
            if (s && e && SolidAt(c, p.x + 1, p.y - 1)) mask |= 8;
            if (s && w && SolidAt(c, p.x - 1, p.y - 1)) mask |= 32;
            if (n && w && SolidAt(c, p.x - 1, p.y + 1)) mask |= 128;
            int idx;
            if (mask == 255 && c.art.tileset.Length > 47 && ((p.x * 73856093) ^ (p.y * 19349663)) % 19 == 0) return 47;
            if (c.art.rockByMask.TryGetValue(mask, out idx)) return idx;
            if (c.art.rockByMask.TryGetValue(mask & 0x55, out idx)) return idx;
            return c.art.rockByMask.TryGetValue(255, out idx) ? idx : 0;
        }

        // ------------------------------------------------------------------ colisiones fijas y peligros estáticos

        static void BuildColliders(Ctx c)
        {
            var rock = new HashSet<Vector2Int>(c.outside);
            var wall = new HashSet<Vector2Int>();
            var portal = new HashSet<Vector2Int>();
            var oneWay = new HashSet<Vector2Int>();

            foreach (KeyValuePair<Vector2Int, char> kv in c.map)
            {
                switch (kv.Value)
                {
                    case '#': rock.Add(kv.Key); break;
                    case 'W': wall.Add(kv.Key); break;
                    case 'P': portal.Add(kv.Key); break;
                    case '=': oneWay.Add(kv.Key); break;
                }
            }

            int n = 0;
            n += AddMergedBoxes(NewColliderHost(c.colliders, "Colision_Obsidiana", c.ground), rock);
            n += AddMergedBoxes(NewColliderHost(c.colliders, "Colision_Muro_Escalable", c.wall), wall);
            n += AddMergedBoxes(NewColliderHost(c.colliders, "Colision_Superficie_Portal", c.portal), portal);

            GameObject oneWayGo = NewColliderHost(c.colliders, "Colision_Plataformas_UnSentido", c.oneWay);
            n += AddMergedBoxes(oneWayGo, oneWay);
            foreach (BoxCollider2D b in oneWayGo.GetComponents<BoxCollider2D>()) b.usedByEffector = true;
            var eff = oneWayGo.AddComponent<PlatformEffector2D>();
            eff.useOneWay = true;
            eff.surfaceArc = 160f;
            eff.useSideFriction = false;
            eff.useSideBounce = false;

            Debug.Log("[PurrTales] Nivel 3: " + n + " cajas de colisión fijas.");
        }

        static GameObject NewColliderHost(Transform parent, string name, int layer)
        {
            var go = new GameObject(name);
            go.layer = layer;
            go.transform.SetParent(parent, false);
            go.isStatic = true;
            return go;
        }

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

        /// <summary>Sella bordes L/R/T/B de cada sala que den a aire de otra sala fuera de entry/exit declarados.</summary>
        static void SealEdges(Ctx c)
        {
            GameObject host = NewColliderHost(c.colliders, "Sellos_de_Borde", c.ground);
            const string solid = "#WP=";
            int seals = 0;

            foreach (Room r in c.data.rooms)
            {
                // L / R
                foreach (string side in new[] { "L", "R" })
                {
                    int col = side == "L" ? 0 : r.w - 1;
                    var open = new HashSet<int>();
                    foreach (var door in new[] { new KeyValuePair<string, int>(r.entrySide, r.entryVal), new KeyValuePair<string, int>(r.exitSide, r.exitVal) })
                    {
                        if (door.Key != side) continue;
                        for (int row = door.Value - 1; row >= 0 && solid.IndexOf(r.Ch(col, row)) < 0; row--) open.Add(row);
                    }
                    int nx = side == "L" ? r.ox - 1 : r.ox + r.w;
                    for (int row = 0; row < r.h; row++)
                    {
                        if (solid.IndexOf(r.Ch(col, row)) >= 0 || open.Contains(row)) continue;
                        var q = new Vector2Int(nx, r.top - 1 - row);
                        char nch;
                        if (!c.map.TryGetValue(q, out nch) || solid.IndexOf(nch) >= 0) continue;
                        var box = host.AddComponent<BoxCollider2D>();
                        box.size = new Vector2(0.2f, 1f);
                        box.offset = new Vector2(side == "L" ? r.ox : r.ox + r.w, q.y + 0.5f);
                        seals++;
                    }
                }

                // T / B
                foreach (string side in new[] { "T", "B" })
                {
                    int row = side == "T" ? 0 : r.h - 1;
                    var open = new HashSet<int>();
                    foreach (var door in new[] { new KeyValuePair<string, int>(r.entrySide, r.entryVal), new KeyValuePair<string, int>(r.exitSide, r.exitVal) })
                    {
                        if (door.Key != side) continue;
                        for (int col = door.Value; col >= 0 && "#WP".IndexOf(r.Ch(col, row)) < 0; col--) open.Add(col);
                        for (int col = door.Value; col < r.w && "#WP".IndexOf(r.Ch(col, row)) < 0; col++) open.Add(col);
                    }
                    int ny = side == "T" ? r.top : r.top - r.h - 1;
                    for (int col = 0; col < r.w; col++)
                    {
                        if ("#WP~".IndexOf(r.Ch(col, row)) >= 0 || open.Contains(col)) continue;
                        var q = new Vector2Int(r.ox + col, ny);
                        char nch;
                        if (!c.map.TryGetValue(q, out nch) || "#WP~".IndexOf(nch) >= 0) continue;
                        var box = host.AddComponent<BoxCollider2D>();
                        box.size = new Vector2(1f, 0.2f);
                        box.offset = new Vector2(q.x + 0.5f, side == "T" ? r.top : r.top - r.h);
                        seals++;
                    }
                }
            }
            if (seals > 0) c.warnings.Add(seals + " tiles de borde sellados fuera de entrada/salida.");
        }

        static void BuildStaticHazards(Ctx c)
        {
            const float m = 0.06f;
            foreach (Room r in c.data.rooms)
            {
                var go = new GameObject("Peligros_" + r.id);
                go.layer = c.hazard;
                go.transform.SetParent(c.hazards, false);

                // Pinchos ^ / v y Lava Arcana ~: tramos horizontales fusionados.
                for (int row = 0; row < r.h; row++)
                {
                    int col = 0;
                    while (col < r.w)
                    {
                        char ch = r.Ch(col, row);
                        if (ch == '^' || ch == 'v' || ch == '~')
                        {
                            int start = col;
                            while (col < r.w && r.Ch(col, row) == ch) col++;
                            Vector2Int a = Cell(r, start, row);
                            float x0 = a.x + m, x1 = a.x + (col - start) - m;
                            float y0, y1;
                            if (ch == '^') { y0 = a.y + m; y1 = a.y + 0.5f - m; }
                            else if (ch == 'v') { y0 = a.y + 0.5f + m; y1 = a.y + 1f - m; }
                            else
                            {
                                bool top = row == 0 || r.Ch(start, row - 1) != '~';
                                y0 = a.y + (top ? m : 0f);
                                y1 = a.y + (top ? 0.85f - m : 1f);
                            }
                            AddBox(go, x0, y0, x1, y1);
                        }
                        else col++;
                    }
                }

                // Pinchos laterales > / <: tramos verticales fusionados.
                for (int col = 0; col < r.w; col++)
                {
                    int row = 0;
                    while (row < r.h)
                    {
                        char ch = r.Ch(col, row);
                        if (ch == '>' || ch == '<')
                        {
                            int start = row;
                            while (row < r.h && r.Ch(col, row) == ch) row++;
                            Vector2Int top = Cell(r, col, start);
                            float y1 = top.y + 1f - m, y0 = top.y + 1f - (row - start) + m;
                            float x0 = ch == '>' ? top.x + m : top.x + 0.5f + m;
                            float x1 = ch == '>' ? top.x + 0.5f - m : top.x + 1f - m;
                            AddBox(go, x0, y0, x1, y1);
                        }
                        else row++;
                    }
                }

                // Vacío: solo bajo columnas abiertas de la última fila que NO conectan con otra sala debajo
                // (respeta entradas B y salidas B como Sala 12 -> Sala 13).
                int bottom = r.top - r.h;
                int cCol = 0;
                while (cCol < r.w)
                {
                    char ch = r.Ch(cCol, r.h - 1);
                    bool openVoid = "#WP=~".IndexOf(ch) < 0 && !c.map.ContainsKey(new Vector2Int(r.ox + cCol, bottom - 1));
                    if (!openVoid) { cCol++; continue; }
                    int sCol = cCol;
                    while (cCol < r.w && "#WP=~".IndexOf(r.Ch(cCol, r.h - 1)) < 0 &&
                           !c.map.ContainsKey(new Vector2Int(r.ox + cCol, bottom - 1)))
                        cCol++;
                    AddBox(go, r.ox + sCol, bottom - 2.5f, r.ox + cCol, bottom - 1.2f);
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

        // ------------------------------------------------------------------ utilidades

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

        static Sprite[] Range(Sprite[] src, int from, int to)
        {
            var o = new Sprite[to - from + 1];
            for (int i = 0; i < o.Length; i++) o[i] = src[Mathf.Clamp(from + i, 0, src.Length - 1)];
            return o;
        }

        static int SidesKey(bool n, bool e, bool s, bool w)
        {
            return (n ? 1 : 0) | (e ? 2 : 0) | (s ? 4 : 0) | (w ? 8 : 0);
        }

        static Transform Group(Transform parent, string name)
        {
            var go = new GameObject(name);
            go.transform.SetParent(parent, false);
            return go.transform;
        }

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
            for (int i = 0; i < list.Count; i++)
            {
                if (list[i].path == path)
                {
                    if (!list[i].enabled)
                    {
                        list[i] = new EditorBuildSettingsScene(path, true);
                        EditorBuildSettings.scenes = list.ToArray();
                    }
                    return;
                }
            }
            list.Add(new EditorBuildSettingsScene(path, true));
            EditorBuildSettings.scenes = list.ToArray();
        }

        static string Str(Dictionary<string, object> j, string k)
        {
            object o;
            return j.TryGetValue(k, out o) && o != null ? o.ToString() : "";
        }

        static float Num(Dictionary<string, object> j, string k, float def)
        {
            object o;
            if (!j.TryGetValue(k, out o) || o == null) return def;
            return F(o);
        }

        static float F(object o)
        {
            if (o is double) return (float)(double)o;
            if (o is long) return (long)o;
            if (o is int) return (int)o;
            if (o is bool) return (bool)o ? 1f : 0f;
            float v;
            return o != null && float.TryParse(o.ToString(), NumberStyles.Float, CultureInfo.InvariantCulture, out v) ? v : 0f;
        }

        // ------------------------------------------------------------------ JSON mínimo

        static class MiniJson
        {
            public static object Parse(string s)
            {
                int i = 0;
                return Value(s, ref i);
            }

            static void Ws(string s, ref int i)
            {
                while (i < s.Length && char.IsWhiteSpace(s[i])) i++;
            }

            static object Value(string s, ref int i)
            {
                Ws(s, ref i);
                if (i >= s.Length) throw new Exception("JSON incompleto");
                char ch = s[i];
                if (ch == '{') return Obj(s, ref i);
                if (ch == '[') return Arr(s, ref i);
                if (ch == '"') return Text(s, ref i);
                if (s.Length - i >= 4 && string.CompareOrdinal(s, i, "true", 0, 4) == 0) { i += 4; return true; }
                if (s.Length - i >= 5 && string.CompareOrdinal(s, i, "false", 0, 5) == 0) { i += 5; return false; }
                if (s.Length - i >= 4 && string.CompareOrdinal(s, i, "null", 0, 4) == 0) { i += 4; return null; }
                int st = i;
                while (i < s.Length && "+-0123456789.eE".IndexOf(s[i]) >= 0) i++;
                return double.Parse(s.Substring(st, i - st), NumberStyles.Float, CultureInfo.InvariantCulture);
            }

            static Dictionary<string, object> Obj(string s, ref int i)
            {
                var d = new Dictionary<string, object>();
                i++;
                Ws(s, ref i);
                if (s[i] == '}') { i++; return d; }
                while (true)
                {
                    Ws(s, ref i);
                    string k = Text(s, ref i);
                    Ws(s, ref i);
                    i++;
                    d[k] = Value(s, ref i);
                    Ws(s, ref i);
                    if (s[i] == ',') { i++; continue; }
                    i++;
                    return d;
                }
            }

            static List<object> Arr(string s, ref int i)
            {
                var l = new List<object>();
                i++;
                Ws(s, ref i);
                if (s[i] == ']') { i++; return l; }
                while (true)
                {
                    l.Add(Value(s, ref i));
                    Ws(s, ref i);
                    if (s[i] == ',') { i++; continue; }
                    i++;
                    return l;
                }
            }

            static string Text(string s, ref int i)
            {
                var sb = new StringBuilder();
                i++;
                while (i < s.Length)
                {
                    char ch = s[i++];
                    if (ch == '"') return sb.ToString();
                    if (ch != '\\') { sb.Append(ch); continue; }
                    char e = s[i++];
                    switch (e)
                    {
                        case 'n': sb.Append('\n'); break;
                        case 't': sb.Append('\t'); break;
                        case 'r': sb.Append('\r'); break;
                        case 'b': sb.Append('\b'); break;
                        case 'f': sb.Append('\f'); break;
                        case 'u': sb.Append((char)Convert.ToInt32(s.Substring(i, 4), 16)); i += 4; break;
                        default: sb.Append(e); break;
                    }
                }
                return sb.ToString();
            }
        }
    }
}
#endif
