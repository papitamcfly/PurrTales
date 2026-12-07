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
    /// Construye la escena jugable del Nivel 2 (La Torre) a partir de Levels/Nivel2/Nivel2_Salas.json
    /// (42 salas + 6 caras B, verificadas en el simulador de Docs/Nivel2/verificacion):
    ///  · Tilemaps con autotile de la Torre (piedra, muro de enredadera, tablones, superficie clara, andamio,
    ///    pinchos de hierro animados, rejas, barrera arcana y escarcha).
    ///  · Colisiones por capa con cajas fusionadas; las rejas, la senda y el velo de prisa van en RayPass
    ///    (el gato choca, el rayo de la pistola pasa).
    ///  · Cada tile dinámico (campanas, superficies de campana, pinchos retráctiles, piedra que se desmorona,
    ///    rejas rúnicas, cerraduras, espejos, runas) es un tramo con su script de Scripts/Torre.
    ///  · Las entidades del JSON (riel, engrane, aplastador, contrapeso, péndulo, sierra, brasero, viento,
    ///    ballesta, armadura, niebla, burbuja, cañón, bloque de eco, gong, llave, levedad, campanillas).
    ///  · Las caras B se colocan en una franja aparte y se conectan con pasadizos secretos.
    ///  · Bordes de sala sellados salvo la entrada y la salida declaradas.
    /// La escena queda en Assets/_Juego/Scenes/Nivel2_Torre.unity y en Build Settings.
    /// </summary>
    public static partial class PurrTalesNivel2Builder
    {
        const string Root = "Assets/_Juego";
        public const string ScenePath = Root + "/Scenes/Nivel2_Torre.unity";
        const string DataPath = Root + "/Levels/Nivel2/Nivel2_Salas.json";
        const string GenDir = Root + "/Generated/Nivel2";
        const string TilesDir = GenDir + "/Tiles";
        const string SpriteMatPath = Root + "/Generated/PurrTales_SpriteUnlit.mat";
        const string FontAssetPath = Root + "/UI/Fuente_Pixel_5x7.asset";

        const string N2 = Root + "/Art/Purr-tales/Nivel2_Torre";
        const string Old = N2 + "/Piezas_v2/Existentes_v2";
        const string New = N2 + "/Piezas_v2/Nuevas";
        const string Int = N2 + "/Interior";
        const string TilesetPath = N2 + "/N2_Tileset_Torre.png";
        const string TilesetRulesPath = N2 + "/N2_Tileset_Torre_reglas.json";
        const string PortalSurfacePath = Root + "/Art/Nuevos_Gameplay/Superficie_Portal_Universal/Superficie_Portal_Universal.png";
        const string PortalRulesPath = Root + "/Art/Nuevos_Gameplay/Superficie_Portal_Universal/Superficie_Portal_Universal_reglas.json";
        const string N1Anim = Root + "/Art/Purr-tales/Nivel1_Grutas/Animado";
        const string GemPath = N1Anim + "/N1_Gema.png";
        const string GlowPath = N1Anim + "/N1_Brillo.png";

        const float OrthoSize = 6.75f;
        /// <summary>Tiles que cuentan como sólidos para el autotile de la piedra.</summary>
        const string AutoSolids = "#WPD{}()i";
        /// <summary>Las caras B se mueven a esta franja (debajo de la torre), cada una en su columna original.</summary>
        const int BSideTop = -40;

        static readonly string[] Zones = { "A", "B", "C", "D", "E", "F" };
        static readonly Color GoldGlow = new Color(1f, 0.85f, 0.45f, 1f);
        static readonly Color PinkGlow = new Color(0.94f, 0.44f, 0.69f, 1f);
        static readonly Color CyanGlow = new Color(0.55f, 0.97f, 0.93f, 1f);
        static readonly Color ArcaneGlow = new Color(0.72f, 0.5f, 1f, 1f);

        // ------------------------------------------------------------------ datos

        class Room
        {
            public string id, name, zone, zoneName, kind, access, background;
            public bool optional;
            public int w, h, ox, top;
            public string entrySide = "L", exitSide = "R";
            public int entryRow, exitRow;
            public string[] rows;
            public List<Dictionary<string, object>> ents = new List<Dictionary<string, object>>();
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
            public List<Room> rooms = new List<Room>();
            public Dictionary<string, object> spec;
        }

        class Art
        {
            public Material mat;
            public BitmapFont font;
            public Sprite[] tileset, portal, spikes, scaffold, crumble, bellBlocks, retract, bars, spring, saw, pendulum, brazier,
                crossbow, armor, crusher, gear, lantern, fog, orb, orb2, echo, bubble, rush, cannon, bsideBell, lockS, frost, mirror,
                gong, key, runeGate, rune, haste, veil, lowgrav, clearGlow, chain, gem, campana, torch, polvo, haz, cortina, engrane;
            public Sprite[] sky;                       // cielo abierto de la azotea (4 capas)
            public Dictionary<string, Sprite[]> banners = new Dictionary<string, Sprite[]>();
            public Dictionary<string, Sprite[]> interiorLayers = new Dictionary<string, Sprite[]>();   // zona -> 3 capas
            public Sprite glow;
            public Dictionary<int, int> rockByMask = new Dictionary<int, int>();
            public Dictionary<int, int> portalBySides = new Dictionary<int, int>();
            // tiles
            public Tile[] rock;
            public AnimatedTile[] portalTiles;
            public AnimatedTile[,] spikeTiles;
            public Tile scaffoldL, scaffoldM, scaffoldR, barsTile, frostL, frostM, frostR;
            public AnimatedTile barrierTile, frostShine;
        }

        class Ctx
        {
            public Art art;
            public Data data;
            public Dictionary<Vector2Int, char> map = new Dictionary<Vector2Int, char>();
            public HashSet<Vector2Int> outside = new HashSet<Vector2Int>();
            public int ground, wall, portal, hazard, oneWay, rayPass;
            public Tilemap terrain, vines, planks, portals, scaffold, spikes, bars, barrier, frost, frostShine;
            public Transform levelRoot, entities, hazards, roomsRoot, colliders;
            public float minBottom;
            public LevelGoal goal;
            public Checkpoint start;
            public Dictionary<string, Room> byId = new Dictionary<string, Room>();
            public List<string> warnings = new List<string>();
            public int gems;
            public List<KeyValuePair<Vector2Int, char>> special = new List<KeyValuePair<Vector2Int, char>>();
        }

        // ------------------------------------------------------------------ menú

        [MenuItem("Purr-tales/Construir Nivel 2 (Torre)", false, 30)]
        public static void RebuildFromMenu()
        {
            if (EditorApplication.isPlayingOrWillChangePlaymode)
            {
                EditorUtility.DisplayDialog("Purr-tales", "Sal del modo Play antes de construir el nivel.", "OK");
                return;
            }
            if (File.Exists(ScenePath) &&
                !EditorUtility.DisplayDialog("Purr-tales",
                    "Esto vuelve a generar " + ScenePath + " desde Levels/Nivel2/Nivel2_Salas.json.\n" +
                    "Los cambios hechos a mano en esa escena se pierden.\n\n¿Continuar?", "Construir", "Cancelar"))
                return;
            if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
            if (Build(true)) EditorSceneManager.OpenScene(ScenePath);
        }

        [MenuItem("Purr-tales/Abrir Nivel 2 (Torre)", false, 31)]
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
                EditorUtility.DisplayProgressBar("Purr-tales · Nivel 2", "Importando arte...", 0.05f);
                ConfigureArt();
                EnsureFolder(Root + "/Generated", "Nivel2");
                EnsureFolder(GenDir, "Tiles");

                var c = new Ctx();
                c.data = LoadData();
                c.art = LoadArt();
                foreach (Room r in c.data.rooms) c.byId[r.id] = r;

                EditorUtility.DisplayProgressBar("Purr-tales · Nivel 2", "Creando tiles...", 0.15f);
                CreateTiles(c.art);

                EditorUtility.DisplayProgressBar("Purr-tales · Nivel 2", "Preparando escena base...", 0.22f);
                Scene scene = OpenBaseScene();
                c.ground = EnsureLayer(GameLayers.Ground);
                c.wall = EnsureLayer(GameLayers.Wall);
                c.portal = EnsureLayer(GameLayers.PortalSurface);
                c.hazard = EnsureLayer(GameLayers.Hazard);
                c.oneWay = EnsureLayer(GameLayers.OneWay);
                c.rayPass = EnsureLayer(GameLayers.RayPass);

                BuildWorldMap(c);
                CreateGrid(c);

                EditorUtility.DisplayProgressBar("Purr-tales · Nivel 2", "Pintando la torre...", 0.32f);
                PaintTiles(c);
                BuildColliders(c);
                SealEdges(c);
                BuildStaticHazards(c);

                EditorUtility.DisplayProgressBar("Purr-tales · Nivel 2", "Salas y piezas...", 0.5f);
                BuildRooms(c);
                foreach (Room r in c.data.rooms)
                {
                    BuildTileRuns(c, r);
                    BuildTileEntities(c, r);
                    BuildEntities(c, r);
                    foreach (TowerPiece piece in r.objects.GetComponentsInChildren<TowerPiece>(true)) piece.roomRect = RoomRect(r);
                }
                BuildPassages(c);

                EditorUtility.DisplayProgressBar("Purr-tales · Nivel 2", "Jugador, cámara, fondos y HUD...", 0.85f);
                WireSystems(c);

                EditorUtility.DisplayProgressBar("Purr-tales · Nivel 2", "Guardando escena...", 0.95f);
                EditorSceneManager.MarkSceneDirty(scene);
                if (!EditorSceneManager.SaveScene(scene, ScenePath))
                    throw new Exception("No se pudo guardar " + ScenePath);
                AddToBuildSettings(ScenePath);
                AssetDatabase.SaveAssets();
                foreach (string w in c.warnings) Debug.LogWarning("[PurrTales] Nivel 2: " + w);
                Debug.Log("[PurrTales] Nivel 2 (Torre) construido en " + ScenePath + " con " + c.data.rooms.Count + " salas.");
                if (interactive)
                    EditorUtility.DisplayDialog("Purr-tales", "Nivel 2 listo:\n" + ScenePath +
                        "\n\nDesde el mapa, el nodo del Nivel 2 ya abre esta escena.\nR = reintentar · Esc = volver al mapa.", "OK");
                return true;
            }
            catch (Exception e)
            {
                Debug.LogError("[PurrTales] No se pudo construir el Nivel 2: " + e);
                return false;
            }
            finally
            {
                EditorUtility.ClearProgressBar();
            }
        }

        // ------------------------------------------------------------------ arte

        /// <summary>Registra el recorte de cada hoja según su *_reglas.json (cuadro y pivote) y la importa.</summary>
        static void ConfigureArt()
        {
            var paths = new List<string>();
            foreach (string dir in new[] { Old, New, Int })
            {
                if (!Directory.Exists(dir)) continue;
                foreach (string rules in Directory.GetFiles(dir, "*_reglas.json"))
                {
                    string png = rules.Replace("\\", "/").Replace("_reglas.json", ".png");
                    if (!File.Exists(png)) continue;
                    var j = MiniJson.Parse(File.ReadAllText(rules)) as Dictionary<string, object>;
                    if (j == null) continue;
                    List<object> cell = j.ContainsKey("cuadro") ? j["cuadro"] as List<object> : null;
                    List<object> piv = j.ContainsKey("pivote") ? j["pivote"] as List<object> : null;
                    Vector2 pivot = piv != null && piv.Count == 2 ? new Vector2(F(piv[0]), F(piv[1])) : new Vector2(0.5f, 0.5f);
                    if (cell != null && cell.Count == 2) PurrTalesArtSetup.AddSliceRule(png, (int)F(cell[0]), (int)F(cell[1]), pivot);
                    else PurrTalesArtSetup.AddSingleRule(png, pivot);
                    paths.Add(png);
                }
            }
            // Polvo de los fondos: 8 cuadros de 320×180.
            PurrTalesArtSetup.AddSliceRule(Int + "/N2_Int_Polvo.png", 320, 180, new Vector2(0.5f, 0.5f));
            paths.Add(Int + "/N2_Int_Polvo.png");
            PurrTalesArtSetup.AddSliceRule(TilesetPath, 16, 16, new Vector2(0.5f, 0.5f));
            paths.Add(TilesetPath);
            paths.AddRange(new[] { PortalSurfacePath, GemPath, GlowPath });
            PurrTalesArtSetup.ConfigureTextures(paths.Distinct().ToList());
        }

        static Data LoadData()
        {
            var ta = AssetDatabase.LoadAssetAtPath<TextAsset>(DataPath);
            string text = ta != null ? ta.text : (File.Exists(DataPath) ? File.ReadAllText(DataPath) : null);
            if (string.IsNullOrEmpty(text)) throw new Exception("Falta " + DataPath);
            var root = MiniJson.Parse(text) as Dictionary<string, object>;
            if (root == null || !root.ContainsKey("rooms")) throw new Exception("El JSON del Nivel 2 no tiene salas.");
            var d = new Data();
            d.spec = root.ContainsKey("spec") ? root["spec"] as Dictionary<string, object> : null;
            int index = 0;
            foreach (object o in (List<object>)root["rooms"])
            {
                var j = (Dictionary<string, object>)o;
                var r = new Room();
                r.id = Str(j, "id"); r.name = Str(j, "name"); r.zone = Str(j, "zone"); r.zoneName = Str(j, "zoneName");
                r.kind = Str(j, "kind"); r.access = Str(j, "access"); r.background = Str(j, "background");
                r.optional = j.ContainsKey("optional") && j["optional"] is bool && (bool)j["optional"];
                r.w = (int)Num(j, "width", 0); r.h = (int)Num(j, "height", 0);
                r.ox = (int)Num(j, "originX", 0); r.top = (int)Num(j, "originTop", 0);
                var entry = j.ContainsKey("entry") ? j["entry"] as List<object> : null;
                var exit = j.ContainsKey("exit") ? j["exit"] as List<object> : null;
                if (entry != null && entry.Count == 2) { r.entrySide = entry[0] as string; r.entryRow = (int)F(entry[1]); }
                if (exit != null && exit.Count == 2) { r.exitSide = exit[0] as string; r.exitRow = (int)F(exit[1]); }
                r.rows = ((List<object>)j["rows"]).Select(x => (string)x).ToArray();
                if (j.ContainsKey("entities"))
                    foreach (object e in (List<object>)j["entities"]) r.ents.Add((Dictionary<string, object>)e);
                if (r.rows.Length != r.h) throw new Exception("La sala " + r.id + " tiene " + r.rows.Length + " filas y declara " + r.h);
                // Las caras B se conectan por pasadizos: se separan del resto en una franja propia.
                if (r.optional) r.top = BSideTop;
                r.index = ++index;
                d.rooms.Add(r);
            }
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

        static Sprite[] R(Sprite[] src, int from, int to)
        {
            var o = new Sprite[to - from + 1];
            for (int i = 0; i < o.Length; i++) o[i] = src[Mathf.Clamp(from + i, 0, src.Length - 1)];
            return o;
        }

        static Art LoadArt()
        {
            var a = new Art();
            a.mat = AssetDatabase.LoadAssetAtPath<Material>(SpriteMatPath);
            a.font = AssetDatabase.LoadAssetAtPath<BitmapFont>(FontAssetPath);
            a.tileset = Slices(TilesetPath, 48);
            a.portal = Slices(PortalSurfacePath, 64);
            a.spikes = Slices(Old + "/N2_Pinchos_Hierro_v2.png", 16);
            a.scaffold = Slices(Old + "/N2_Andamio_v2.png", 6);
            a.crumble = Slices(Old + "/N2_Piedra_Desmorona_v2.png", 13);
            a.bellBlocks = Slices(Old + "/N2_Bloques_Campana.png", 7);
            a.retract = Slices(Old + "/N2_Pinchos_Retractiles.png", 5);
            a.bars = Slices(Old + "/N2_Rejas_Barrera.png", 7);
            a.spring = Slices(Old + "/N2_Resorte_Polea.png", 8);
            a.saw = Slices(Old + "/N2_Sierra.png", 7);
            a.pendulum = Slices(Old + "/N2_Pendulo_Hacha.png", 5);
            a.brazier = Slices(Old + "/N2_Brasero.png", 11);
            a.crossbow = Slices(Old + "/N2_Ballesta_Virote.png", 7);
            a.armor = Slices(Old + "/N2_Armadura_v2.png", 18);
            a.crusher = Slices(Old + "/N2_Aplastador.png", 6);
            a.gear = Slices(Old + "/N2_Engrane_Elevador.png", 10);
            a.lantern = Slices(Old + "/N2_Farol_Torre.png", 10);
            a.fog = Slices(Old + "/N2_Niebla_Maldita.png", 6);
            a.orb = Slices(Old + "/N2_Orbe_Eter.png", 13);
            a.orb2 = Slices(Old + "/N2_Orbe_Eter_Doble.png", 13);
            a.chain = Slices(Old + "/N2_Cadena_Colgante.png", 4);
            a.clearGlow = Slices(Old + "/N2_Superficie_Clara_Brillo.png", 6);
            a.echo = Slices(New + "/N2_Bloque_Eco.png", 13);
            a.bubble = Slices(New + "/N2_Burbuja_Eter.png", 17);
            a.rush = Slices(New + "/N2_Campanilla_Fugaz.png", 12);
            a.cannon = Slices(New + "/N2_Canon_Campana.png", 12);
            a.bsideBell = Slices(New + "/N2_Cascabel_CaraB.png", 8);
            a.lockS = Slices(New + "/N2_Cerradura_Bronce.png", 6);
            a.frost = Slices(New + "/N2_Escarcha_Lunar.png", 7);
            a.mirror = Slices(New + "/N2_Espejo_Arcano.png", 4);
            a.gong = Slices(New + "/N2_Gong_Prisa.png", 8);
            a.key = Slices(New + "/N2_Llave_Bronce.png", 6);
            a.runeGate = Slices(New + "/N2_Rejas_Runicas.png", 6);
            a.rune = Slices(New + "/N2_Runa_Impulso.png", 6);
            a.haste = Slices(New + "/N2_Senda_Prisa.png", 6);
            a.veil = Slices(New + "/N2_Velo_Prisa.png", 6);
            a.lowgrav = Slices(New + "/N2_Zona_Levedad.png", 10);
            a.campana = Slices(Int + "/N2_Int_Campana.png", 8);
            a.torch = Slices(Int + "/N2_Int_Antorcha.png", 6);
            a.polvo = Slices(Int + "/N2_Int_Polvo.png", 8);
            a.haz = Slices(Int + "/N2_Int_Haz_Luz.png", 4);
            a.cortina = Slices(Int + "/N2_Int_Cortina.png", 6);
            a.engrane = Slices(Int + "/N2_Int_Engrane_Grande.png", 8);
            foreach (string b in new[] { "Rojo", "Azul", "Morado" })
                a.banners[b] = Slices(Int + "/N2_Int_Estandarte_" + b + ".png", 8);
            foreach (string z in Zones)
                a.interiorLayers[z] = new[]
                {
                    Single(Int + "/N2_Int_" + z + "_1_Muro_Lejano.png"),
                    Single(Int + "/N2_Int_" + z + "_2_Galeria_Media.png"),
                    Single(Int + "/N2_Int_" + z + "_3_Primer_Plano.png")
                };
            a.sky = new[]
            {
                Single(N2 + "/Fondos/N2_Fondo_1_Cielo.png"),
                Single(N2 + "/Fondos/N2_Fondo_2_Nubes_Lejanas.png"),
                Single(N2 + "/Fondos/N2_Fondo_3_Montanas_Castillos.png"),
                Single(N2 + "/Fondos/N2_Fondo_4_Niebla_Cercana.png")
            };
            a.gem = Slices(GemPath, 8);
            a.glow = Single(GlowPath);

            foreach (object o in (List<object>)MiniJson.Parse(File.ReadAllText(TilesetRulesPath)))
            {
                var j = (Dictionary<string, object>)o;
                int mask = (int)Num(j, "mask", 0), idx = (int)Num(j, "index", 0);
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

        static int SidesKey(bool n, bool e, bool s, bool w)
        {
            return (n ? 1 : 0) | (e ? 2 : 0) | (s ? 4 : 0) | (w ? 8 : 0);
        }

        // ------------------------------------------------------------------ tiles

        static void CreateTiles(Art a)
        {
            a.rock = new Tile[a.tileset.Length];
            for (int i = 0; i < a.tileset.Length; i++) a.rock[i] = MakeTile("Piedra_" + i, a.tileset[i]);

            a.portalTiles = new AnimatedTile[16];
            for (int i = 0; i < 16; i++)
            {
                int col = i % 4, row = i / 4;
                var frames = new Sprite[4];
                for (int f = 0; f < 4; f++) frames[f] = a.portal[row * 16 + f * 4 + col];
                a.portalTiles[i] = MakeAnimTile("Portal_" + i, frames, 1000f / 150f, 0);
            }

            // Pinchos de hierro: fila = dirección (arriba, abajo, derecha, izquierda); 3 variantes desfasadas.
            a.spikeTiles = new AnimatedTile[4, 3];
            string[] names = { "Suelo", "Techo", "ParedIzq", "ParedDer" };
            for (int d = 0; d < 4; d++)
            {
                // El destello recorre las puntas de vez en cuando: cuadro quieto repetido + 3 de brillo.
                Sprite still = a.spikes[d * 4];
                var frames = new[] { still, still, still, still, still, still, a.spikes[d * 4 + 1], a.spikes[d * 4 + 2], a.spikes[d * 4 + 3] };
                for (int v = 0; v < 3; v++) a.spikeTiles[d, v] = MakeAnimTile("Hierro_" + names[d] + "_" + v, frames, 9f, v * 3);
            }

            a.scaffoldL = MakeTile("Andamio_Izq", a.scaffold[0]);
            a.scaffoldM = MakeTile("Andamio_Centro", a.scaffold[1]);
            a.scaffoldR = MakeTile("Andamio_Der", a.scaffold[2]);
            a.barsTile = MakeTile("Rejas", a.bars[0]);
            a.barrierTile = MakeAnimTile("Barrera_Arcana", R(a.bars, 1, 6), 11f, 0);
            a.frostL = MakeTile("Escarcha_Izq", a.frost[0]);
            a.frostM = MakeTile("Escarcha_Centro", a.frost[1]);
            a.frostR = MakeTile("Escarcha_Der", a.frost[2]);
            var shine = new[] { a.frost[3], a.frost[4], a.frost[5], a.frost[6] };
            a.frostShine = MakeAnimTile("Escarcha_Brillo", shine, 7f, 0);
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

        // ------------------------------------------------------------------ escena base

        static Scene OpenBaseScene()
        {
            const string basePath = Root + "/Scenes/PurrTales_Prueba.unity";
            if (!File.Exists(basePath))
            {
                Debug.Log("[PurrTales] No existe la escena de prueba; se genera para tomar de ella al jugador.");
                if (!PurrTalesSceneBuilder.Build(false)) throw new Exception("No se pudo generar la escena base.");
            }
            Scene scene = EditorSceneManager.OpenScene(basePath, OpenSceneMode.Single);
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

        static Vector2Int Cell(Room r, int col, int row)
        {
            return new Vector2Int(r.ox + col, r.top - 1 - row);
        }

        /// <summary>Convierte coordenadas del simulador (x desde la izquierda, y desde el piso de la sala) a mundo.</summary>
        static Vector2 SimToWorld(Room r, float xs, float ys)
        {
            return new Vector2(r.ox + xs, r.top - r.h + ys);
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
            // Piedra alrededor de las salas (lados y techo) para que nadie salga del mundo; debajo de los fosos no.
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
            var root = new GameObject("Nivel2_Torre");
            c.levelRoot = root.transform;
            var grid = root.AddComponent<Grid>();
            grid.cellSize = new Vector3(1f, 1f, 0f);

            c.terrain = NewTilemap(c, "Terreno_Piedra", c.ground, 0, Color.white);
            c.vines = NewTilemap(c, "Muro_Enredadera", c.wall, 0, new Color(0.62f, 0.95f, 0.66f, 1f));
            c.planks = NewTilemap(c, "Tablones", c.ground, 0, new Color(1f, 0.74f, 0.5f, 1f));
            c.portals = NewTilemap(c, "Superficie_Clara", c.portal, 1, Color.white);
            c.scaffold = NewTilemap(c, "Andamio_UnSentido", c.oneWay, 1, Color.white);
            c.frost = NewTilemap(c, "Escarcha_Lunar", c.ground, 1, Color.white);
            c.frostShine = NewTilemap(c, "Escarcha_Brillo", 0, 2, new Color(1f, 1f, 1f, 0.7f));
            c.bars = NewTilemap(c, "Rejas", c.rayPass, 2, Color.white);
            c.spikes = NewTilemap(c, "Pinchos_Hierro", c.hazard, 2, Color.white);
            c.barrier = NewTilemap(c, "Barrera_Arcana", 0, 3, new Color(1f, 1f, 1f, 0.85f));

            c.entities = Group(c.levelRoot, "Objetos");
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
                case '{':
                case '}':
                    c.terrain.SetTile(pos, a.rock[RockIndex(c, p)]);
                    break;
                case 'W': c.vines.SetTile(pos, a.rock[RockIndex(c, p)]); break;
                case 'D': c.planks.SetTile(pos, a.rock[RockIndex(c, p)]); break;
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
                    c.scaffold.SetTile(pos, l && r ? a.scaffoldM : (!l ? a.scaffoldL : a.scaffoldR));
                    break;
                }
                case 'i':
                {
                    bool l = At(c, new Vector2Int(p.x - 1, p.y)) == 'i';
                    bool r = At(c, new Vector2Int(p.x + 1, p.y)) == 'i';
                    c.frost.SetTile(pos, l && r ? a.frostM : (!l ? a.frostL : a.frostR));
                    if (((p.x * 5 + p.y * 3) % 4 + 4) % 4 == 0) c.frostShine.SetTile(pos, a.frostShine);
                    break;
                }
                case 'H': c.bars.SetTile(pos, a.barsTile); break;
                case 'Z': c.barrier.SetTile(pos, a.barrierTile); break;
                case '^': c.spikes.SetTile(pos, a.spikeTiles[0, Variant(p)]); break;
                case 'v': c.spikes.SetTile(pos, a.spikeTiles[1, Variant(p)]); break;
                case '>': c.spikes.SetTile(pos, a.spikeTiles[2, Variant(p)]); break;
                case '<': c.spikes.SetTile(pos, a.spikeTiles[3, Variant(p)]); break;
            }
        }

        static int Variant(Vector2Int p)
        {
            return ((p.x * 7 + p.y * 3) % 3 + 3) % 3;
        }

        /// <summary>Autotile blob-47: N=1, NE=2, E=4, SE=8, S=16, SO=32, O=64, NO=128.</summary>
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

        // ------------------------------------------------------------------ colisiones fijas

        static void BuildColliders(Ctx c)
        {
            var rock = new HashSet<Vector2Int>(c.outside);
            var wall = new HashSet<Vector2Int>();
            var portal = new HashSet<Vector2Int>();
            var wood = new HashSet<Vector2Int>();
            var plank = new HashSet<Vector2Int>();
            var bars = new HashSet<Vector2Int>();
            foreach (KeyValuePair<Vector2Int, char> kv in c.map)
            {
                switch (kv.Value)
                {
                    case '#': case '{': case '}': case '(': case ')': case 'i': rock.Add(kv.Key); break;
                    case 'W': wall.Add(kv.Key); break;
                    case 'P': portal.Add(kv.Key); break;
                    case '=': wood.Add(kv.Key); break;
                    case 'D': plank.Add(kv.Key); break;
                    case 'H': bars.Add(kv.Key); break;
                }
            }
            int n = 0;
            n += AddMergedBoxes(NewColliderHost(c.colliders, "Colision_Piedra", c.ground), rock);
            n += AddMergedBoxes(NewColliderHost(c.colliders, "Colision_Muro_Enredadera", c.wall), wall);
            n += AddMergedBoxes(NewColliderHost(c.colliders, "Colision_Superficie_Clara", c.portal), portal);
            GameObject plankGo = NewColliderHost(c.colliders, "Colision_Tablones", c.ground);
            plankGo.AddComponent<TowerPlank>();
            n += AddMergedBoxes(plankGo, plank);
            n += AddMergedBoxes(NewColliderHost(c.colliders, "Colision_Rejas", c.rayPass), bars);

            GameObject woodGo = NewColliderHost(c.colliders, "Colision_Andamio_UnSentido", c.oneWay);
            n += AddMergedBoxes(woodGo, wood);
            foreach (BoxCollider2D b in woodGo.GetComponents<BoxCollider2D>()) b.usedByEffector = true;
            var eff = woodGo.AddComponent<PlatformEffector2D>();
            eff.useOneWay = true;
            eff.surfaceArc = 160f;
            eff.useSideFriction = false;
            eff.useSideBounce = false;
            Debug.Log("[PurrTales] Nivel 2: " + n + " cajas de colisión fijas.");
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

        /// <summary>
        /// Sella los bordes izquierdo y derecho de cada sala salvo el hueco de la entrada y el de la salida:
        /// donde el borde da a aire de otra sala fuera de esos huecos se pone una pared invisible.
        /// </summary>
        static void SealEdges(Ctx c)
        {
            GameObject host = NewColliderHost(c.colliders, "Sellos_de_Borde", c.ground);
            const string solid = "#WPD{}()iH=QKXunp/\\";
            int seals = 0;
            foreach (Room r in c.data.rooms)
            {
                foreach (string side in new[] { "L", "R" })
                {
                    int col = side == "L" ? 0 : r.w - 1;
                    var open = new HashSet<int>();
                    foreach (var door in new[] { new KeyValuePair<string, int>(r.entrySide, r.entryRow), new KeyValuePair<string, int>(r.exitSide, r.exitRow) })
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
            }
            if (seals > 0) c.warnings.Add(seals + " tiles de borde sellados (fuera de la entrada/salida declaradas).");
        }

        static void BuildStaticHazards(Ctx c)
        {
            const float m = 0.06f;
            foreach (Room r in c.data.rooms)
            {
                var go = new GameObject("Peligros_" + r.id);
                go.layer = c.hazard;
                go.transform.SetParent(c.hazards, false);
                for (int row = 0; row < r.h; row++)
                {
                    int col = 0;
                    while (col < r.w)
                    {
                        char ch = r.Ch(col, row);
                        if (ch == '^' || ch == 'v')
                        {
                            int start = col;
                            while (col < r.w && r.Ch(col, row) == ch) col++;
                            Vector2Int a = Cell(r, start, row);
                            float x0 = a.x + m, x1 = a.x + (col - start) - m;
                            if (ch == '^') AddBox(go, x0, a.y + m, x1, a.y + 0.5f - m);
                            else AddBox(go, x0, a.y + 0.5f + m, x1, a.y + 1f - m);
                        }
                        else col++;
                    }
                }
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
                // Vacío: franja mortal bajo la sala si su última fila tiene huecos.
                string last = r.rows[r.h - 1];
                bool pit = last.Any(ch => "#WPD{}()i".IndexOf(ch) < 0);
                if (pit)
                {
                    float bottom = r.top - r.h;
                    AddBox(go, r.ox, bottom - 2.5f, r.ox + r.w, bottom - 1.2f);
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
            if (list.Any(s => s.path == path)) return;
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

        // ------------------------------------------------------------------ JSON mínimo (el JSON del nivel mezcla tipos)

        static class MiniJson
        {
            public static object Parse(string s)
            {
                int i = 0;
                object v = Value(s, ref i);
                return v;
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
                    i++;                          // :
                    d[k] = Value(s, ref i);
                    Ws(s, ref i);
                    if (s[i] == ',') { i++; continue; }
                    i++;                          // }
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
                    i++;                          // ]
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
