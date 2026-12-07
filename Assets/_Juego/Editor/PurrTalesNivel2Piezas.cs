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
    /// <summary>Nivel 2: salas, tramos de tiles dinámicos, entidades del JSON, pasadizos y sistemas.</summary>
    public static partial class PurrTalesNivel2Builder
    {
        static readonly Dictionary<string, Color> ZoneColors = new Dictionary<string, Color>
        {
            { "A", new Color(1f, 0.8f, 0.5f, 1f) },
            { "B", new Color(0.62f, 0.88f, 1f, 1f) },
            { "C", new Color(0.75f, 0.9f, 1f, 1f) },
            { "D", new Color(0.78f, 0.62f, 1f, 1f) },
            { "E", new Color(0.62f, 1f, 0.78f, 1f) },
            { "F", new Color(1f, 0.66f, 0.82f, 1f) },
        };

        // Avisos de primer encuentro (uno por tipo; LevelDirector los muestra al entrar a la sala).
        static readonly Dictionary<string, string[]> Hints = new Dictionary<string, string[]>
        {
            { "rune", new[] { "RUNA DE IMPULSO", "PÍSALA Y SALES DISPARADO A 16 U/S" } },
            { "haste", new[] { "SENDA DE PRISA", "SOLO AGUANTA SI CORRES RÁPIDO - NO FRENES" } },
            { "veil", new[] { "VELO DE PRISA", "SOLO SE CRUZA A TODA VELOCIDAD (HYPERDASH, CAÑÓN, PORTAL EN CAÍDA)" } },
            { "frost", new[] { "ESCARCHA LUNAR", "NO HAY FRICCIÓN: LA VELOCIDAD SE CONSERVA" } },
            { "mirror", new[] { "ESPEJO ARCANO", "DESVÍA EL RAYO DE LA PISTOLA 90°" } },
            { "bubble", new[] { "BURBUJA DE ÉTER", "TE ATRAPA: APUNTA Y SALES DISPARADO" } },
            { "cannon", new[] { "CAÑÓN DE CAMPANA", "DISPARA AL SIGUIENTE MEDIO GOLPE EN SU DIRECCIÓN" } },
            { "echo", new[] { "BLOQUE DE ECO", "CADA DASH LO DESLIZA 3 TILES HACIA DONDE TE LANZAS" } },
            { "gong", new[] { "GONG DE PRISA", "GOLPÉALO A TODA VELOCIDAD PARA ABRIR LAS REJAS RÚNICAS" } },
            { "key", new[] { "LLAVE DE BRONCE", "TE SIGUE - LLÉVALA A LA CERRADURA" } },
            { "lowgrav", new[] { "ZONA DE LEVEDAD", "AQUÍ CAES DESPACIO" } },
            { "rush", new[] { "CAMPANILLAS FUGACES", "AL TOCAR LA PRIMERA CORRE EL TIEMPO: JÚNTALAS TODAS" } },
            { "bell", new[] { "BLOQUES DE CAMPANA", "CADA DASH CAMBIA CUÁL COLOR ES SÓLIDO" } },
            { "bellsurf", new[] { "SUPERFICIE DE CAMPANA", "SOLO ACEPTA PORTALES MIENTRAS SUENA" } },
            { "retract", new[] { "PINCHOS AL COMPÁS", "SALEN Y SE ESCONDEN CON LA CAMPANA" } },
            { "crumble", new[] { "PIEDRA FLOJA", "SE DESMORONA MEDIO SEGUNDO DESPUÉS DE PISARLA" } },
            { "orb", new[] { "ORBE DE ÉTER", "TE DEVUELVE EL DASH EN EL AIRE" } },
            { "orb2", new[] { "ORBE DOBLE", "DEJA DOS DASHES" } },
            { "spring", new[] { "RESORTE", "CAE ENCIMA Y SALES VOLANDO" } },
            { "gear", new[] { "ENGRANE ELEVADOR", "PÍSALO Y SALTA EN PLENO ARRANQUE: HEREDAS SU IMPULSO" } },
            { "crusher", new[] { "APLASTADOR", "SUS OJOS AVISAN ANTES DE CAER" } },
            { "counter", new[] { "CONTRAPESO", "PISAR UNA PLATAFORMA SUBE LA OTRA" } },
            { "pendulum", new[] { "PÉNDULO", "PASA CUANDO ESTÉ ARRIBA DEL OTRO LADO" } },
            { "saw", new[] { "SIERRA", "SIGUE SU RIEL - NO LA TOQUES" } },
            { "flame", new[] { "BRASERO", "LAS CHISPAS AVISAN LA LLAMARADA" } },
            { "crossbow", new[] { "BALLESTA", "SUS VIROTES SE CLAVAN Y SIRVEN DE ANDAMIO 2 S" } },
            { "armor", new[] { "ARMADURA ANIMADA", "SOLO CAE CON DASH POR LA ESPALDA" } },
            { "fog", new[] { "NIEBLA MALDITA", "¡SUBE! NO TE DETENGAS" } },
            { "wind", new[] { "CORRIENTE DE AIRE", "EL VIENTO TE EMPUJA" } },
            { "barrier", new[] { "BARRERA ARCANA", "CRUZARLA BORRA TUS PORTALES" } },
            { "bars", new[] { "REJAS", "NO PASAS, PERO EL RAYO SÍ" } },
        };

        // ------------------------------------------------------------------ salas y objetos fijos

        static void BuildRooms(Ctx c)
        {
            foreach (Room r in c.data.rooms)
            {
                var go = new GameObject("Sala_" + r.id + " " + r.name);
                go.layer = 2;
                go.transform.SetParent(c.roomsRoot, false);
                var box = go.AddComponent<BoxCollider2D>();
                box.isTrigger = true;
                var rect = new Rect(r.ox, r.top - r.h, r.w, r.h);
                box.offset = rect.center;
                box.size = rect.size;
                var zone = go.AddComponent<RoomZone>();
                zone.roomId = r.id;
                zone.roomName = r.optional ? r.name + " (CARA B)" : r.name;
                zone.zoneLetter = r.zone;
                zone.zoneName = r.zoneName;
                zone.kind = r.kind;
                zone.index = r.index;
                zone.bounds = rect;
                Color amb;
                zone.ambientColor = ZoneColors.TryGetValue(r.zone, out amb) ? amb : Color.white;
                r.zoneComp = zone;
                r.objects = Group(c.entities, "Sala_" + r.id);
            }
        }

        static Rect RoomRect(Room r)
        {
            return new Rect(r.ox, r.top - r.h, r.w, r.h);
        }

        static SpriteRenderer NewSprite(Ctx c, Transform parent, string name, Sprite sprite, Vector3 worldPos, int order)
        {
            var go = new GameObject(name);
            go.transform.SetParent(parent, false);
            go.transform.position = worldPos;
            var sr = go.AddComponent<SpriteRenderer>();
            sr.sprite = sprite;
            sr.sortingOrder = order;
            if (c.art.mat != null) sr.sharedMaterial = c.art.mat;
            return sr;
        }

        static SpriteRenderer NewGlow(Ctx c, Transform parent, Vector3 worldPos, Color color, Vector2 scale, float alpha, float speed)
        {
            SpriteRenderer sr = NewSprite(c, parent, "Brillo", c.art.glow, worldPos, -5);
            color.a = alpha;
            sr.color = color;
            sr.transform.localScale = new Vector3(scale.x, scale.y, 1f);
            var gp = sr.gameObject.AddComponent<GlowPulse>();
            gp.baseAlpha = alpha;
            gp.alphaAmplitude = alpha * 0.35f;
            gp.speed = speed;
            return sr;
        }

        static void Animate(SpriteRenderer sr, Sprite[] frames, float fps, bool randomStart)
        {
            var anim = sr.gameObject.AddComponent<SpriteFrameAnimator>();
            anim.frames = frames;
            anim.frameDuration = 1f / fps;
            anim.useUnscaledTime = false;
            anim.randomStartFrame = randomStart;
        }

        static void Hint(GameObject go, string key)
        {
            string[] h;
            if (!Hints.TryGetValue(key, out h)) return;
            var hint = go.AddComponent<TowerHint>();
            hint.key = "n2-" + key;
            hint.title = h[0];
            hint.body = h[1];
        }

        /// <summary>Checkpoints, meta, gemas, orbes y resortes (caracteres sueltos de las filas).</summary>
        static void BuildTileEntities(Ctx c, Room r)
        {
            Art a = c.art;
            Checkpoint entry = null;
            int entryCol = int.MaxValue, cps = 0;
            bool hintOrb = false, hintOrb2 = false, hintSpring = false;
            TowerBSideBell bsideBell = null;
            for (int row = 0; row < r.h; row++)
                for (int col = 0; col < r.w; col++)
                {
                    char ch = r.Ch(col, row);
                    Vector2Int cell = Cell(r, col, row);
                    Vector2 floor = new Vector2(cell.x + 0.5f, cell.y);
                    Vector2 center = new Vector2(cell.x + 0.5f, cell.y + 0.5f);
                    switch (ch)
                    {
                        case 'C':
                        case '@':
                        {
                            cps++;
                            Checkpoint cp = MakeCheckpoint(c, r.objects, "Farol_" + r.id + "_" + col, floor);
                            if (col < entryCol) { entryCol = col; entry = cp; }
                            if (ch == '@') c.start = cp;
                            break;
                        }
                        case 'M': MakeGoal(c, r.objects, floor); break;
                        case 'G':
                            if (r.optional) bsideBell = MakeBSideBell(c, r, center);
                            else { MakeGem(c, r.objects, center, "N2-" + r.id); c.gems++; }
                            break;
                        case 'o':
                        case 'O':
                        {
                            GameObject orb = MakeOrb(c, r.objects, center, ch == 'O' ? 2 : 1);
                            if (ch == 'O' && !hintOrb2) { hintOrb2 = true; Hint(orb, "orb2"); }
                            if (ch == 'o' && !hintOrb) { hintOrb = true; Hint(orb, "orb"); }
                            break;
                        }
                        case 'Y':
                        {
                            GameObject sp = MakeSpring(c, r.objects, cell);
                            if (!hintSpring) { hintSpring = true; Hint(sp, "spring"); }
                            break;
                        }
                    }
                }
            r.zoneComp.entryCheckpoint = entry;
            if (entry == null) c.warnings.Add("La sala " + r.id + " no tiene farol (C).");
            if (cps > 1)
                foreach (Checkpoint cp in r.objects.GetComponentsInChildren<Checkpoint>())
                    if (cp != entry && cp.activeGlow != null) cp.activeGlow.transform.localScale = Vector3.one * 4.2f;
            if (bsideBell != null)
            {
                // Si la sala tiene campanillas, el cascabel queda bloqueado hasta juntarlas.
                bool hasRush = r.ents.Any(e => Str(e, "type") == "rush");
                bsideBell.locked = hasRush;
            }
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
            // Farol de la Torre: 16×32 con pivote abajo.
            SpriteRenderer vis = NewSprite(c, go.transform, "Farol", c.art.lantern[0], (Vector3)floor, 4);
            SpriteRenderer glow = NewGlow(c, go.transform, (Vector3)(floor + new Vector2(0f, 1.5f)), ArcaneGlow, new Vector2(3f, 3f), 0.38f, 2.2f);
            glow.enabled = false;
            var cp = go.AddComponent<Checkpoint>();
            cp.respawnOffset = new Vector2(0f, 0.5f);
            cp.animRenderer = vis;
            cp.idleFrames = Pick(c.art.lantern, 0, 1, 2, 1);
            cp.activeFrames = Pick(c.art.lantern, 6, 7, 8, 9);
            cp.frameDuration = 0.15f;
            cp.activeGlow = glow;
            return cp;
        }

        static void MakeGoal(Ctx c, Transform parent, Vector2 floor)
        {
            var root = new GameObject("Meta_Campana_de_la_Azotea");
            root.transform.SetParent(parent, false);
            root.transform.position = floor;
            var bell = new GameObject("Campana");
            bell.layer = 2;
            bell.transform.SetParent(root.transform, false);
            bell.transform.position = floor + new Vector2(0f, 2.2f);
            // Campana colgada (pivote arriba): se dibuja al doble, colgando sobre el piso.
            SpriteRenderer sr = NewSprite(c, bell.transform, "Sprite", c.art.campana[0], (Vector3)(floor + new Vector2(0f, 4.6f)), 6);
            sr.transform.localScale = new Vector3(1.5f, 1.5f, 1f);
            Animate(sr, c.art.campana, 1f / 0.3f, false);
            var col = bell.AddComponent<CircleCollider2D>();
            col.isTrigger = true;
            col.radius = 1.3f;
            c.goal = bell.AddComponent<LevelGoal>();
            NewGlow(c, bell.transform, (Vector3)(floor + new Vector2(0f, 2.6f)), GoldGlow, new Vector2(7f, 7f), 0.35f, 1.4f);
            NewGlow(c, root.transform, (Vector3)(floor + new Vector2(0f, 0.6f)), ArcaneGlow, new Vector2(4f, 2f), 0.25f, 1.1f);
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
            SpriteRenderer sr = NewSprite(c, go.transform, "Sprite", c.art.gem[0], (Vector3)center, 12);
            var gem = go.AddComponent<GemPickup>();
            gem.gemId = id;
            gem.spriteRenderer = sr;
            gem.frames = c.art.gem;
            gem.glow = NewGlow(c, go.transform, (Vector3)center, PinkGlow, new Vector2(1.8f, 1.8f), 0.4f, 3f);
        }

        static TowerBSideBell MakeBSideBell(Ctx c, Room r, Vector2 center)
        {
            var go = new GameObject("Cascabel_CaraB_" + r.id);
            go.transform.SetParent(r.objects, false);
            go.transform.position = center;
            var bell = go.AddComponent<TowerBSideBell>();
            bell.bellId = "N2-B-" + r.id;
            bell.sprite = NewSprite(c, go.transform, "Sprite", c.art.bsideBell[0], (Vector3)center, 12);
            bell.frames = c.art.bsideBell;
            bell.glow = NewGlow(c, go.transform, (Vector3)center, ArcaneGlow, new Vector2(2.4f, 2.4f), 0.45f, 2.5f);
            return bell;
        }

        static GameObject MakeOrb(Ctx c, Transform parent, Vector2 center, int charges)
        {
            Sprite[] src = charges == 2 ? c.art.orb2 : c.art.orb;
            var go = new GameObject(charges == 2 ? "Orbe_Eter_Doble" : "Orbe_Eter");
            go.transform.SetParent(parent, false);
            go.transform.position = center;
            var orb = go.AddComponent<TowerOrb>();
            orb.charges = charges;
            orb.sprite = NewSprite(c, go.transform, "Sprite", src[0], (Vector3)center, 8);
            orb.floatFrames = R(src, 0, 7);
            orb.breakFrames = R(src, 8, 11);
            orb.ghost = src[12];
            orb.glow = NewGlow(c, go.transform, (Vector3)center, charges == 2 ? PinkGlow : CyanGlow, new Vector2(1.7f, 1.7f), 0.35f, 3f);
            return go;
        }

        static GameObject MakeSpring(Ctx c, Transform parent, Vector2Int cell)
        {
            var go = new GameObject("Resorte");
            go.transform.SetParent(parent, false);
            go.transform.position = new Vector3(cell.x + 0.5f, cell.y + 0.5f, 0f);
            var sp = go.AddComponent<TowerSpring>();
            sp.cell = cell;
            sp.frames = R(c.art.spring, 0, 3);
            sp.sprite = NewSprite(c, go.transform, "Sprite", c.art.spring[0], go.transform.position, 6);
            return go;
        }

        // ------------------------------------------------------------------ tramos de tiles dinámicos

        struct Run
        {
            public char ch;
            public List<Vector2Int> cells;      // en mundo
            public Rect rect;
        }

        /// <summary>Tramos contiguos de un carácter (horizontales, o verticales para puertas y velos).</summary>
        static List<Run> Runs(Room r, char ch, bool vertical)
        {
            var list = new List<Run>();
            var used = new HashSet<Vector2Int>();
            for (int row = 0; row < r.h; row++)
                for (int col = 0; col < r.w; col++)
                {
                    if (r.Ch(col, row) != ch || used.Contains(new Vector2Int(col, row))) continue;
                    var cells = new List<Vector2Int>();
                    int n = 0;
                    if (vertical) while (r.Ch(col, row + n) == ch) { used.Add(new Vector2Int(col, row + n)); cells.Add(Cell(r, col, row + n)); n++; }
                    else while (r.Ch(col + n, row) == ch) { used.Add(new Vector2Int(col + n, row)); cells.Add(Cell(r, col + n, row)); n++; }
                    float xMin = cells.Min(p => p.x), yMin = cells.Min(p => p.y);
                    float xMax = cells.Max(p => p.x) + 1, yMax = cells.Max(p => p.y) + 1;
                    list.Add(new Run { ch = ch, cells = cells, rect = Rect.MinMaxRect(xMin, yMin, xMax, yMax) });
                }
            return list;
        }

        static T RunObject<T>(Ctx c, Room r, Run run, string name, int layer, bool solid, Sprite sprite, int order, bool flipX = false)
            where T : TowerTileRun
        {
            var go = new GameObject(name + "_" + run.cells[0].x + "_" + run.cells[0].y);
            go.layer = layer;
            go.transform.SetParent(r.objects, false);
            go.transform.position = run.rect.center;
            var comp = go.AddComponent<T>();
            comp.rect = run.rect;
            if (solid)
            {
                var box = go.AddComponent<BoxCollider2D>();
                box.size = run.rect.size;
                comp.solid = box;
            }
            var tiles = new SpriteRenderer[run.cells.Count];
            for (int i = 0; i < run.cells.Count; i++)
            {
                Vector2Int p = run.cells[i];
                tiles[i] = NewSprite(c, go.transform, "Tile_" + i, sprite, new Vector3(p.x + 0.5f, p.y + 0.5f, 0f), order);
                tiles[i].flipX = flipX;
            }
            comp.tiles = tiles;
            return comp;
        }

        static void BuildTileRuns(Ctx c, Room r)
        {
            Art a = c.art;
            var specialChars = new HashSet<char>();
            var seen = new HashSet<string>();
            Action<GameObject, string> hintOnce = (go, key) => { if (seen.Add(key)) Hint(go, key); };

            foreach (char ch in "un")
                foreach (Run run in Runs(r, ch, false))
                {
                    var b = RunObject<TowerBellBlock>(c, r, run, ch == 'u' ? "Campana_Azul" : "Campana_Naranja", c.ground, true,
                        a.bellBlocks[ch == 'u' ? 0 : 2], 2);
                    b.color = ch == 'u' ? 0 : 1;
                    b.solidSprite = a.bellBlocks[ch == 'u' ? 0 : 2];
                    b.offSprite = a.bellBlocks[ch == 'u' ? 1 : 3];
                    b.flashFrames = R(a.bellBlocks, 4, 6);
                    hintOnce(b.gameObject, "bell");
                }
            foreach (Run run in Runs(r, 'p', false))
            {
                var s = RunObject<TowerBellSurface>(c, r, run, "Superficie_Campana", c.portal, true, a.portalTiles[5].m_AnimatedSprites[0], 1);
                s.onFrames = a.portalTiles[5].m_AnimatedSprites;
                s.offSprite = a.tileset[c.art.rockByMask.ContainsKey(255) ? c.art.rockByMask[255] : 0];
                hintOnce(s.gameObject, "bellsurf");
            }
            foreach (char ch in "rt")
                foreach (Run run in Runs(r, ch, false))
                {
                    var s = RunObject<TowerRetractSpikes>(c, r, run, ch == 'r' ? "Pinchos_Golpe" : "Pinchos_Contragolpe", c.hazard, false, a.retract[0], 2);
                    s.offBeat = ch == 't';
                    s.hidden = a.retract[0];
                    s.peek = a.retract[1];
                    s.outFrames = R(a.retract, 2, 3);
                    s.glint = a.retract[4];
                    var hz = s.gameObject.AddComponent<BoxCollider2D>();
                    hz.isTrigger = true;
                    hz.size = new Vector2(run.rect.width - 0.12f, 0.5f - 0.12f);
                    hz.offset = new Vector2(0f, -0.25f);
                    s.hazard = hz;
                    hintOnce(s.gameObject, "retract");
                }
            foreach (Run run in Runs(r, 'k', false))
            {
                var s = RunObject<TowerHastePath>(c, r, run, "Senda_Prisa", c.rayPass, true, a.haste[0], 1);
                s.offFrames = R(a.haste, 0, 1);
                s.onFrames = R(a.haste, 2, 5);
                hintOnce(s.gameObject, "haste");
                specialChars.Add('k');
            }
            foreach (Run run in Runs(r, 'V', true))
            {
                var s = RunObject<TowerVeil>(c, r, run, "Velo_Prisa", c.rayPass, true, a.veil[0], 3);
                s.frames = a.veil;
                hintOnce(s.gameObject, "veil");
            }
            foreach (Run run in Runs(r, 'Q', true))
            {
                var s = RunObject<TowerRuneGate>(c, r, run, "Rejas_Runicas", c.ground, true, a.runeGate[0], 2);
                s.frames = a.runeGate;
            }
            foreach (Run run in Runs(r, 'K', true))
            {
                var s = RunObject<TowerLock>(c, r, run, "Cerradura_Bronce", c.ground, true, a.lockS[0], 2);
                s.frames = a.lockS;
            }
            foreach (Run run in Runs(r, 'Z', true))
            {
                var s = RunObject<TowerBarrier>(c, r, run, "Barrera_Arcana", 0, false, null, 3);
                foreach (SpriteRenderer t in s.tiles) Object.DestroyImmediate(t.gameObject);
                s.tiles = new SpriteRenderer[0];
                hintOnce(s.gameObject, "barrier");
            }
            foreach (Run run in Runs(r, 'X', false))
            {
                var s = RunObject<TowerCrumble>(c, r, run, "Piedra_Desmorona", c.ground, true, a.crumble[0], 1);
                s.idle = R(a.crumble, 0, 1);
                s.shake = R(a.crumble, 2, 5);
                s.breakFrames = R(a.crumble, 6, 10);
                s.warn = R(a.crumble, 11, 12);
                hintOnce(s.gameObject, "crumble");
            }
            foreach (char ch in "/\\")
                foreach (Run run in Runs(r, ch, false))
                    foreach (Vector2Int p in run.cells)
                    {
                        var one = new Run { ch = ch, cells = new List<Vector2Int> { p }, rect = new Rect(p.x, p.y, 1f, 1f) };
                        var m = RunObject<TowerMirror>(c, r, one, "Espejo_Arcano", c.ground, true, a.mirror[0], 2, ch == '\\');
                        m.backslash = ch == '\\';
                        m.frames = a.mirror;
                        hintOnce(m.gameObject, "mirror");
                    }
            foreach (char ch in "()")
                foreach (Run run in Runs(r, ch, false))
                {
                    var s = RunObject<TowerRune>(c, r, run, ch == ')' ? "Runa_Impulso_Der" : "Runa_Impulso_Izq", 0, false, a.rune[0], 1, ch == '(');
                    s.dir = ch == ')' ? 1 : -1;
                    s.frames = R(a.rune, 0, 3);
                    s.activeFrames = R(a.rune, 4, 5);
                    hintOnce(s.gameObject, "rune");
                    specialChars.Add(ch);
                }
            foreach (Run run in Runs(r, 'i', false))
            {
                var fr = RunObject<TowerFrost>(c, r, run, "Escarcha_Lunar", 0, false, null, 1);
                foreach (SpriteRenderer t in fr.tiles) Object.DestroyImmediate(t.gameObject);
                fr.tiles = new SpriteRenderer[0];
            }
            if (r.rows.Any(row => row.IndexOf('i') >= 0))
            {
                specialChars.Add('i');
                var marker = new GameObject("Aviso_Escarcha");
                marker.transform.SetParent(r.objects, false);
                int row0 = Array.FindIndex(r.rows, row => row.IndexOf('i') >= 0);
                Vector2Int p = Cell(r, r.rows[row0].IndexOf('i'), row0);
                marker.transform.position = new Vector3(p.x + 0.5f, p.y + 0.5f, 0f);
                Hint(marker, "frost");
            }
            if (r.rows.Any(row => row.IndexOf('H') >= 0))
            {
                var marker = new GameObject("Aviso_Rejas");
                marker.transform.SetParent(r.objects, false);
                int row0 = Array.FindIndex(r.rows, row => row.IndexOf('H') >= 0);
                Vector2Int p = Cell(r, r.rows[row0].IndexOf('H'), row0);
                marker.transform.position = new Vector3(p.x + 0.5f, p.y + 0.5f, 0f);
                Hint(marker, "bars");
            }

            // Celdas especiales que el gato consulta bajo sus pies.
            for (int row = 0; row < r.h; row++)
                for (int col = 0; col < r.w; col++)
                {
                    char ch = r.Ch(col, row);
                    if (ch == '(' || ch == ')' || ch == 'i' || ch == 'k') c.special.Add(new KeyValuePair<Vector2Int, char>(Cell(r, col, row), ch));
                }
        }

        // ------------------------------------------------------------------ entidades del JSON

        static Vector2 P2(Dictionary<string, object> e, string k)
        {
            var l = e[k] as List<object>;
            return new Vector2(F(l[0]), F(l[1]));
        }

        static Vector2[] Pts(Dictionary<string, object> e, string k)
        {
            return ((List<object>)e[k]).Select(o => { var l = (List<object>)o; return new Vector2(F(l[0]), F(l[1])); }).ToArray();
        }

        static HashSet<string> Faces(Dictionary<string, object> e)
        {
            var s = new HashSet<string>();
            object o;
            if (e.TryGetValue("portal", out o) && o is List<object>) foreach (object f in (List<object>)o) s.Add(f as string);
            return s;
        }

        static void BuildEntities(Ctx c, Room r)
        {
            var seen = new HashSet<string>();
            var locks = r.objects.GetComponentsInChildren<TowerLock>();
            TowerRush rush = null;
            foreach (Dictionary<string, object> e in r.ents)
            {
                string type = Str(e, "type");
                GameObject go = null;
                float H = r.h;
                switch (type)
                {
                    case "rail":
                    {
                        float h = Num(e, "h", 1f), w = Num(e, "w", 3f);
                        Vector2[] pts = Pts(e, "pts").Select(p => SimToWorld(r, p.x, H - p.y - h)).ToArray();
                        var rail = MakeMover<TowerRail>(c, r, "Riel", pts[0], new Vector2(w, h), Faces(e), false);
                        rail.points = pts;
                        rail.speed = Num(e, "speed", 3f);
                        rail.pause = Num(e, "pause", 0.3f);
                        rail.loop = Num(e, "loop", 0f) > 0.5f;
                        rail.offset = Num(e, "offset", 0f);
                        rail.transform.position = (Vector3)(TowerLevel.PathPos(pts, rail.speed, rail.offset, rail.pause, rail.loop) + new Vector2(w, h) * 0.5f);
                        go = rail.gameObject;
                        break;
                    }
                    case "gear":
                    {
                        float h = Num(e, "h", 1f), w = Num(e, "w", 3f);
                        Vector2 a0 = P2(e, "a"), b0 = P2(e, "b");
                        var gear = MakeMover<TowerGear>(c, r, "Engrane_Elevador", SimToWorld(r, a0.x, H - a0.y - h), new Vector2(w, h), Faces(e), false);
                        gear.a = SimToWorld(r, a0.x, H - a0.y - h);
                        gear.b = SimToWorld(r, b0.x, H - b0.y - h);
                        Vector3 mid = (Vector3)(gear.a + new Vector2(w * 0.5f, -0.45f));
                        gear.cogRenderer = NewSprite(c, gear.transform, "Engrane", c.art.gear[3], mid, 2);
                        gear.cogFrames = R(c.art.gear, 3, 6);
                        gear.sparks = NewSprite(c, gear.transform, "Chispas", c.art.gear[7], mid + new Vector3(0f, -0.4f, 0f), 4);
                        gear.sparks.enabled = false;
                        gear.sparkFrames = R(c.art.gear, 7, 9);
                        go = gear.gameObject;
                        break;
                    }
                    case "crusher":
                    {
                        float w = Num(e, "w", 3f), h = Num(e, "h", 2f);
                        Vector2 bl = SimToWorld(r, Num(e, "c", 0f), H - Num(e, "r", 0f) - h);
                        var cr = MakeMover<TowerCrusher>(c, r, "Aplastador", bl, new Vector2(w, h), new HashSet<string>(), true);
                        cr.face = NewSprite(c, cr.transform, "Cara", c.art.crusher[0], (Vector3)(bl + new Vector2(w, h) * 0.5f), 3);
                        cr.face.transform.localScale = new Vector3(w / 2f, h / 2f, 1f);
                        cr.idle = c.art.crusher[0];
                        cr.tellFrames = R(c.art.crusher, 1, 3);
                        cr.slamFrames = R(c.art.crusher, 4, 5);
                        go = cr.gameObject;
                        break;
                    }
                    case "counter":
                    {
                        var aa = (List<object>)e["a"];
                        var bb = (List<object>)e["b"];
                        var pairGo = new GameObject("Contrapeso");
                        pairGo.transform.SetParent(r.objects, false);
                        var pair = pairGo.AddComponent<TowerCounterweight>();
                        pair.travel = Num(e, "travel", 12f);
                        pairGo.transform.position = (Vector3)SimToWorld(r, F(aa[0]), H - F(aa[1]) - 1f);
                        var pulleys = new List<SpriteRenderer>();
                        foreach (bool sideB in new[] { false, true })
                        {
                            var l = sideB ? bb : aa;
                            float w = F(l[2]);
                            Vector2 bl = SimToWorld(r, F(l[0]), H - F(l[1]) - 1f);
                            var pl = MakeMover<TowerCounterPlatform>(c, r, sideB ? "Contrapeso_B" : "Contrapeso_A", bl, new Vector2(w, 1f), new HashSet<string>(), false);
                            pl.pair = pair;
                            pl.sideB = sideB;
                            pulleys.Add(NewSprite(c, pl.transform, "Polea", c.art.spring[4], (Vector3)(bl + new Vector2(w * 0.5f, 1.5f)), 2));
                            if (sideB) pair.platformB = pl; else pair.platformA = pl;
                        }
                        pair.pulleys = pulleys.ToArray();
                        pair.pulleyFrames = R(c.art.spring, 4, 7);
                        go = pairGo;
                        break;
                    }
                    case "echo":
                    {
                        float h = Num(e, "h", 1f), w = Num(e, "w", 3f);
                        Vector2 a0 = P2(e, "a"), b0 = P2(e, "b");
                        var echo = MakeMover<TowerEchoBlock>(c, r, "Bloque_Eco", SimToWorld(r, a0.x, H - a0.y - h), new Vector2(w, h), Faces(e), false, true);
                        echo.a = SimToWorld(r, a0.x, H - a0.y - h);
                        echo.b = SimToWorld(r, b0.x, H - b0.y - h);
                        echo.stepTiles = Num(e, "step", 3f);
                        echo.startAlong = Num(e, "start", 0f);
                        go = echo.gameObject;
                        break;
                    }
                    case "pendulum": go = MakePendulum(c, r, e); break;
                    case "saw": go = MakeSaw(c, r, e); break;
                    case "flame": go = MakeBrazier(c, r, e); break;
                    case "wind": go = MakeWind(c, r, e); break;
                    case "crossbow": go = MakeCrossbow(c, r, e); break;
                    case "armor": go = MakeArmor(c, r, e); break;
                    case "fog": go = MakeFog(c, r, e); break;
                    case "bubble": go = MakeBubble(c, r, e); break;
                    case "cannon": go = MakeCannon(c, r, e); break;
                    case "gong": go = MakeGong(c, r, e); break;
                    case "key":
                    {
                        go = MakeKey(c, r, e);
                        go.GetComponent<TowerKey>().locks = locks;
                        break;
                    }
                    case "lowgrav": go = MakeLowGravity(c, r, e); break;
                    case "rush":
                    {
                        go = MakeRush(c, r, e);
                        rush = go.GetComponent<TowerRush>();
                        break;
                    }
                    default:
                        c.warnings.Add("Sala " + r.id + ": entidad desconocida '" + type + "'.");
                        break;
                }
                if (go != null && seen.Add(type)) Hint(go, type);
            }
            if (rush != null) rush.reward = r.objects.GetComponentInChildren<TowerBSideBell>(true);
            if (locks.Length > 0 && !r.ents.Any(e => Str(e, "type") == "key"))
                c.warnings.Add("La sala " + r.id + " tiene cerraduras pero no llave.");
        }

        /// <summary>Sólido móvil con visual por tiles (plataforma de engrane o 9 piezas del bloque de eco) y caras claras.</summary>
        static T MakeMover<T>(Ctx c, Room r, string name, Vector2 bottomLeft, Vector2 size, HashSet<string> faces, bool bare, bool echo = false)
            where T : TowerMover
        {
            Art a = c.art;
            var go = new GameObject(name);
            go.transform.SetParent(r.objects, false);
            go.transform.position = (Vector3)(bottomLeft + size * 0.5f);
            go.layer = faces.Count > 0 ? c.portal : c.ground;
            var box = go.AddComponent<BoxCollider2D>();
            box.size = size;
            var m = go.AddComponent<T>();
            m.size = size;
            m.portalUp = faces.Contains("up");
            m.portalDown = faces.Contains("down");
            m.portalLeft = faces.Contains("left");
            m.portalRight = faces.Contains("right");
            if (!bare)
            {
                int w = Mathf.RoundToInt(size.x), h = Mathf.RoundToInt(size.y);
                var pulses = new List<SpriteRenderer>();
                for (int y = 0; y < h; y++)
                    for (int x = 0; x < w; x++)
                    {
                        Vector3 pos = (Vector3)(bottomLeft + new Vector2(x + 0.5f, y + 0.5f));
                        Sprite s;
                        if (echo)
                        {
                            int cx = w == 1 ? 1 : (x == 0 ? 0 : (x == w - 1 ? 2 : 1));
                            int cy = h == 1 ? 1 : (y == h - 1 ? 0 : (y == 0 ? 2 : 1));
                            s = a.echo[cy * 3 + cx];
                        }
                        else s = a.gear[w == 1 ? 1 : (x == 0 ? 0 : (x == w - 1 ? 2 : 1))];
                        NewSprite(c, go.transform, "Tile_" + x + "_" + y, s, pos, 3);
                        if (echo && x == w / 2 && y == h / 2)
                        {
                            SpriteRenderer pulse = NewSprite(c, go.transform, "Pulso", a.echo[9], pos, 4);
                            Animate(pulse, R(a.echo, 9, 12), 16f, false);
                            pulse.enabled = false;
                            pulses.Add(pulse);
                        }
                    }
                m.pulseRenderers = pulses.ToArray();
            }
            // Caras con superficie clara: brillo que las recorre.
            foreach (string f in faces)
            {
                bool horizontal = f == "up" || f == "down";
                int n = Mathf.RoundToInt(horizontal ? size.x : size.y);
                for (int i = 0; i < n; i++)
                {
                    Vector2 p = f == "up" ? new Vector2(i + 0.5f, size.y - 0.15f) : f == "down" ? new Vector2(i + 0.5f, 0.15f)
                        : f == "left" ? new Vector2(0.15f, i + 0.5f) : new Vector2(size.x - 0.15f, i + 0.5f);
                    SpriteRenderer sr = NewSprite(c, go.transform, "Cara_Clara_" + f + "_" + i, a.portalTiles[5].m_AnimatedSprites[0], (Vector3)(bottomLeft + p), 4);
                    sr.transform.localScale = horizontal ? new Vector3(1f, 0.3f, 1f) : new Vector3(0.3f, 1f, 1f);
                    Animate(sr, a.portalTiles[5].m_AnimatedSprites, 1000f / 150f, false);
                    SpriteRenderer shine = NewSprite(c, go.transform, "Brillo_Claro_" + f + "_" + i, a.clearGlow[0], (Vector3)(bottomLeft + p), 5);
                    shine.color = new Color(1f, 1f, 1f, 0.7f);
                    shine.transform.localScale = sr.transform.localScale;
                    Animate(shine, a.clearGlow, 11f, true);
                }
            }
            return m;
        }

        static GameObject MakePendulum(Ctx c, Room r, Dictionary<string, object> e)
        {
            Art a = c.art;
            var go = new GameObject("Pendulo");
            go.transform.SetParent(r.objects, false);
            var p = go.AddComponent<TowerPendulum>();
            p.pivot = SimToWorld(r, Num(e, "c", 0f) + 0.5f, r.h - Num(e, "r", 0f) - 0.5f);
            go.transform.position = p.pivot;
            p.length = Num(e, "L", 7.5f);
            p.amplitude = Num(e, "amp", 60f);
            p.period = Num(e, "period", 2.4f);
            p.offset = Num(e, "offset", 0f);
            p.radius = 0.6f;
            NewSprite(c, go.transform, "Ancla", a.spring[4], (Vector3)p.pivot, 5);
            int links = Mathf.Max(2, Mathf.RoundToInt(p.length / 0.6f));
            var lt = new Transform[links];
            for (int i = 0; i < links; i++)
            {
                SpriteRenderer l = NewSprite(c, go.transform, "Eslabon_" + i, a.pendulum[4], (Vector3)p.pivot, 6);
                l.transform.localScale = new Vector3(0.5f, 0.5f, 1f);
                lt[i] = l.transform;
            }
            p.links = lt;
            var blade = new GameObject("Hoja");
            blade.transform.SetParent(go.transform, false);
            blade.transform.position = (Vector3)(p.pivot + Vector2.down * p.length);
            // La hoja tiene el pivote arriba: se sube media hoja para que su centro quede en el punto del simulador.
            p.bladeRenderer = NewSprite(c, blade.transform, "Sprite", a.pendulum[0], blade.transform.position + new Vector3(0f, 0.75f, 0f), 8);
            p.bladeFrames = R(a.pendulum, 0, 3);
            p.blade = blade.transform;
            return go;
        }

        static GameObject MakeSaw(Ctx c, Room r, Dictionary<string, object> e)
        {
            Art a = c.art;
            var go = new GameObject("Sierra");
            go.transform.SetParent(r.objects, false);
            var s = go.AddComponent<TowerSaw>();
            s.points = Pts(e, "pts").Select(p => SimToWorld(r, p.x + 0.5f, r.h - p.y - 0.5f)).ToArray();
            s.speed = Num(e, "speed", 4f);
            s.pause = Num(e, "pause", 0f);
            s.offset = Num(e, "offset", 0f);
            s.loop = Num(e, "loop", 0f) > 0.5f;
            s.radius = 0.7f;
            go.transform.position = s.points[0];
            s.sprite = NewSprite(c, go.transform, "Sprite", a.saw[0], (Vector3)s.points[0], 8);
            s.spinFrames = R(a.saw, 0, 3);
            s.sparks = NewSprite(c, go.transform, "Chispas", a.saw[4], (Vector3)s.points[0], 9);
            s.sparkFrames = R(a.saw, 4, 6);
            s.sparks.enabled = false;
            // Riel: eslabones fijos a lo largo de la ruta.
            var track = Group(r.objects, "Riel_Sierra");
            for (int i = 0; i + 1 < s.points.Length || (s.loop && i < s.points.Length); i++)
            {
                Vector2 p0 = s.points[i], p1 = s.points[(i + 1) % s.points.Length];
                int n = Mathf.Max(1, Mathf.RoundToInt(Vector2.Distance(p0, p1) / 0.5f));
                for (int k = 0; k <= n; k++)
                {
                    SpriteRenderer dot = NewSprite(c, track, "Riel", a.pendulum[4], (Vector3)Vector2.Lerp(p0, p1, k / (float)n), -1);
                    dot.transform.localScale = new Vector3(0.35f, 0.35f, 1f);
                    dot.color = new Color(0.6f, 0.55f, 0.7f, 0.8f);
                }
                if (!s.loop && i + 2 >= s.points.Length) break;
            }
            return go;
        }

        static GameObject MakeBrazier(Ctx c, Room r, Dictionary<string, object> e)
        {
            Art a = c.art;
            float col = Num(e, "c", 0f), row = Num(e, "r", 0f), len = Num(e, "len", 3f);
            string dir = Str(e, "dir");
            if (string.IsNullOrEmpty(dir)) dir = "up";
            Vector2 bc = SimToWorld(r, col + 0.5f, r.h - row - 0.5f);
            const float hw = 0.4f;
            Rect rect;
            float rot;
            Vector2 baseFace;
            switch (dir)
            {
                case "down": rect = Rect.MinMaxRect(bc.x - hw, bc.y - 0.5f - len, bc.x + hw, bc.y - 0.5f); rot = 180f; baseFace = bc + Vector2.down * 0.5f; break;
                case "right": rect = Rect.MinMaxRect(bc.x + 0.5f, bc.y - hw, bc.x + 0.5f + len, bc.y + hw); rot = -90f; baseFace = bc + Vector2.right * 0.5f; break;
                case "left": rect = Rect.MinMaxRect(bc.x - 0.5f - len, bc.y - hw, bc.x - 0.5f, bc.y + hw); rot = 90f; baseFace = bc + Vector2.left * 0.5f; break;
                default: rect = Rect.MinMaxRect(bc.x - hw, bc.y + 0.5f, bc.x + hw, bc.y + 0.5f + len); rot = 0f; baseFace = bc + Vector2.up * 0.5f; break;
            }
            var go = new GameObject("Brasero");
            go.transform.SetParent(r.objects, false);
            go.transform.position = (Vector3)baseFace;
            var b = go.AddComponent<TowerBrazier>();
            b.flameRect = rect;
            b.period = Num(e, "period", 2.4f);
            b.duty = Num(e, "duty", 1.2f);
            b.offset = Num(e, "offset", 0f);
            // El arte (16×48, pivote abajo) es una llamarada de 3 tiles hacia arriba: se rota y se estira al largo.
            b.flame = NewSprite(c, go.transform, "Llama", a.brazier[10], (Vector3)baseFace, 7);
            b.flame.transform.rotation = Quaternion.Euler(0f, 0f, rot);
            b.flame.transform.localScale = new Vector3(1f, len / 3f, 1f);
            b.flameFrames = R(a.brazier, 0, 5);
            b.warnFrames = R(a.brazier, 6, 9);
            b.offSprite = a.brazier[10];
            NewGlow(c, go.transform, (Vector3)rect.center, new Color(1f, 0.55f, 0.25f, 1f), new Vector2(2f, len * 0.7f), 0.18f, 3f);
            return go;
        }

        static Rect SimRect(Room r, Dictionary<string, object> e)
        {
            var l = (List<object>)e["rect"];
            float c0 = F(l[0]), r0 = F(l[1]), c1 = F(l[2]), r1 = F(l[3]);
            Vector2 lo = SimToWorld(r, c0, r.h - r1 - 1f), hi = SimToWorld(r, c1 + 1f, r.h - r0);
            return Rect.MinMaxRect(lo.x, lo.y, hi.x, hi.y);
        }

        static Sprite streakSprite;

        static Sprite StreakSprite()
        {
            if (streakSprite != null) return streakSprite;
            const string path = GenDir + "/Viento_Estela.png";
            if (!File.Exists(path))
            {
                var tex = new Texture2D(8, 1, TextureFormat.RGBA32, false);
                for (int x = 0; x < 8; x++) tex.SetPixel(x, 0, new Color(1f, 1f, 1f, Mathf.Sin((x + 0.5f) / 8f * Mathf.PI)));
                File.WriteAllBytes(path, tex.EncodeToPNG());
                Object.DestroyImmediate(tex);
                AssetDatabase.ImportAsset(path, ImportAssetOptions.ForceSynchronousImport);
            }
            var ti = AssetImporter.GetAtPath(path) as TextureImporter;
            if (ti != null && (ti.textureType != TextureImporterType.Sprite || ti.spritePixelsPerUnit != 16f))
            {
                ti.textureType = TextureImporterType.Sprite;
                ti.spriteImportMode = SpriteImportMode.Single;
                ti.spritePixelsPerUnit = 16f;
                ti.filterMode = FilterMode.Point;
                ti.textureCompression = TextureImporterCompression.Uncompressed;
                ti.SaveAndReimport();
            }
            streakSprite = AssetDatabase.LoadAssetAtPath<Sprite>(path);
            return streakSprite;
        }

        static GameObject MakeWind(Ctx c, Room r, Dictionary<string, object> e)
        {
            var go = new GameObject("Viento");
            go.transform.SetParent(r.objects, false);
            var w = go.AddComponent<TowerWind>();
            w.rect = SimRect(r, e);
            go.transform.position = w.rect.center;
            w.direction = new Vector2Int((int)Num(e, "dx", 0f), (int)Num(e, "dy", 0f));
            w.speed = Num(e, "speed", 10f);
            w.period = Num(e, "period", 1f);
            w.duty = Num(e, "duty", 1f);
            w.offset = Num(e, "offset", 0f);
            int n = Mathf.Clamp(Mathf.RoundToInt(w.rect.width * w.rect.height / 6f), 6, 40);
            var tr = new Transform[n];
            var srs = new SpriteRenderer[n];
            Sprite s = StreakSprite();
            for (int i = 0; i < n; i++)
            {
                srs[i] = NewSprite(c, go.transform, "Estela_" + i, s, (Vector3)w.rect.center, 5);
                srs[i].transform.localScale = new Vector3(2.5f, 1f, 1f);
                if (w.direction.y != 0) srs[i].transform.rotation = Quaternion.Euler(0f, 0f, 90f);
                tr[i] = srs[i].transform;
            }
            w.streaks = tr;
            w.streakRenderers = srs;
            return go;
        }

        static GameObject MakeCrossbow(Ctx c, Room r, Dictionary<string, object> e)
        {
            Art a = c.art;
            Vector2Int cell = Cell(r, (int)Num(e, "c", 0f), (int)Num(e, "r", 0f));
            var go = new GameObject("Ballesta");
            go.transform.SetParent(r.objects, false);
            go.transform.position = new Vector3(cell.x + 0.5f, cell.y + 0.5f, 0f);
            var cb = go.AddComponent<TowerCrossbow>();
            cb.cell = cell;
            cb.dir = Num(e, "dir", 1f) < 0f ? -1 : 1;
            cb.period = Num(e, "period", 2.4f);
            cb.offset = Num(e, "offset", 0f);
            cb.sprite = NewSprite(c, go.transform, "Sprite", a.crossbow[0], go.transform.position, 5);
            cb.sprite.flipX = cb.dir < 0;
            cb.tenseFrames = R(a.crossbow, 0, 2);
            cb.fireFrames = R(a.crossbow, 3, 4);
            cb.boltSprite = a.crossbow[5];
            cb.stuckSprite = a.crossbow[6];
            cb.material = a.mat;
            cb.roomRect = RoomRect(r);
            cb.oneWayLayer = c.oneWay;
            return go;
        }

        static GameObject MakeArmor(Ctx c, Room r, Dictionary<string, object> e)
        {
            Art a = c.art;
            float xmin = Num(e, "xmin", 0f), xmax = Num(e, "xmax", xmin), start = Num(e, "start", xmin);
            var go = new GameObject("Armadura");
            go.transform.SetParent(r.objects, false);
            var ar = go.AddComponent<TowerArmor>();
            ar.minX = r.ox + xmin + 0.5f;
            ar.maxX = r.ox + xmax + 0.5f;
            ar.startX = r.ox + start + 0.5f;
            ar.feetY = r.top - Num(e, "r", 0f);
            ar.startFacing = Num(e, "face", 1f) < 0f ? -1 : 1;
            go.transform.position = new Vector3(ar.startX, ar.feetY, 0f);
            // Armadura 24×24 con pivote abajo: se dibuja un poco más grande que la caja de 0.9×1.5.
            ar.sprite = NewSprite(c, go.transform, "Sprite", a.armor[0], go.transform.position, 8);
            ar.sprite.transform.localScale = new Vector3(1.05f, 1.05f, 1f);
            ar.patrolFrames = R(a.armor, 0, 5);
            ar.turnFrames = R(a.armor, 6, 9);
            ar.defeatFrames = R(a.armor, 10, 17);
            return go;
        }

        static Sprite fogSprite;

        static Sprite FogBodySprite()
        {
            if (fogSprite != null) return fogSprite;
            const string path = GenDir + "/Niebla_Cuerpo.png";
            if (!File.Exists(path))
            {
                var tex = new Texture2D(4, 32, TextureFormat.RGBA32, false);
                for (int y = 0; y < 32; y++)
                {
                    float k = y / 31f;                    // 1 arriba
                    Color col = Color.Lerp(new Color(0.16f, 0.05f, 0.24f, 0.96f), new Color(0.42f, 0.2f, 0.62f, 0.82f), k * k);
                    for (int x = 0; x < 4; x++) tex.SetPixel(x, y, col);
                }
                File.WriteAllBytes(path, tex.EncodeToPNG());
                Object.DestroyImmediate(tex);
                AssetDatabase.ImportAsset(path, ImportAssetOptions.ForceSynchronousImport);
            }
            var ti = AssetImporter.GetAtPath(path) as TextureImporter;
            if (ti != null && ti.spriteBorder.w < 1f)
            {
                ti.textureType = TextureImporterType.Sprite;
                ti.spriteImportMode = SpriteImportMode.Single;
                ti.spritePixelsPerUnit = 16f;
                ti.filterMode = FilterMode.Point;
                ti.textureCompression = TextureImporterCompression.Uncompressed;
                ti.spriteBorder = new Vector4(0f, 0f, 0f, 12f);
                var st = new TextureImporterSettings();
                ti.ReadTextureSettings(st);
                st.spriteMeshType = SpriteMeshType.FullRect;
                ti.SetTextureSettings(st);
                ti.SaveAndReimport();
            }
            fogSprite = AssetDatabase.LoadAssetAtPath<Sprite>(path);
            return fogSprite;
        }

        static GameObject MakeFog(Ctx c, Room r, Dictionary<string, object> e)
        {
            Art a = c.art;
            var go = new GameObject("Niebla_Maldita");
            go.transform.SetParent(r.objects, false);
            var f = go.AddComponent<TowerFog>();
            f.startY = r.top - Num(e, "row", r.h);
            f.speed = Num(e, "speed", 2.5f);
            f.delay = Num(e, "delay", 0f);
            f.bottomY = r.top - r.h - 3f;
            float cx = r.ox + r.w * 0.5f;
            go.transform.position = new Vector3(cx, f.startY, 0f);
            f.body = NewSprite(c, go.transform, "Cuerpo", FogBodySprite(), new Vector3(cx, f.startY - 1f, 0f), 14);
            f.body.drawMode = SpriteDrawMode.Sliced;
            f.body.size = new Vector2(r.w + 4f, 2f);
            f.edge = NewSprite(c, go.transform, "Borde", a.fog[0], new Vector3(cx, f.startY, 0f), 15);
            HazardUtil.SetTiled(f.edge, a.fog[0], new Vector2(r.w + 4f, 1f));
            f.edgeFrames = a.fog;
            return go;
        }

        static GameObject MakeBubble(Ctx c, Room r, Dictionary<string, object> e)
        {
            Art a = c.art;
            Vector2 p = SimToWorld(r, Num(e, "c", 0f) + 0.5f, r.h - Num(e, "r", 0f) - 0.5f);
            var go = new GameObject("Burbuja_Eter");
            go.transform.SetParent(r.objects, false);
            go.transform.position = p;
            var b = go.AddComponent<TowerBubble>();
            b.sprite = NewSprite(c, go.transform, "Sprite", a.bubble[0], (Vector3)p, 8);
            b.floatFrames = R(a.bubble, 0, 5);
            b.catchFrames = R(a.bubble, 6, 9);
            b.popFrames = R(a.bubble, 10, 13);
            b.returnFrames = R(a.bubble, 14, 16);
            b.arrow = NewSprite(c, go.transform, "Flecha", a.rune[4], (Vector3)p, 11);
            b.arrow.color = new Color(0.8f, 0.95f, 1f, 0.9f);
            b.arrow.enabled = false;
            NewGlow(c, go.transform, (Vector3)p, CyanGlow, new Vector2(2.2f, 2.2f), 0.28f, 2.4f);
            return go;
        }

        static GameObject MakeCannon(Ctx c, Room r, Dictionary<string, object> e)
        {
            Art a = c.art;
            Vector2 p = SimToWorld(r, Num(e, "c", 0f) + 0.5f, r.h - Num(e, "r", 0f) - 0.5f);
            var dl = (List<object>)e["dir"];
            var dir = new Vector2(F(dl[0]), F(dl[1]));
            var go = new GameObject("Canon_Campana");
            go.transform.SetParent(r.objects, false);
            go.transform.position = p;
            var cn = go.AddComponent<TowerCannon>();
            cn.direction = dir;
            cn.sprite = NewSprite(c, go.transform, "Sprite", a.cannon[0], (Vector3)p, 9);
            cn.sprite.transform.rotation = Quaternion.Euler(0f, 0f, Mathf.Atan2(dir.y, dir.x) * Mathf.Rad2Deg);
            cn.waitFrames = R(a.cannon, 0, 3);
            cn.chargeFrames = R(a.cannon, 4, 7);
            cn.fireFrames = R(a.cannon, 8, 11);
            NewGlow(c, go.transform, (Vector3)p, GoldGlow, new Vector2(2f, 2f), 0.22f, 2f);
            return go;
        }

        static GameObject MakeGong(Ctx c, Room r, Dictionary<string, object> e)
        {
            Art a = c.art;
            Vector2 p = SimToWorld(r, Num(e, "c", 0f) + 0.5f, r.h - Num(e, "r", 0f) - 0.25f);
            var go = new GameObject("Gong_Prisa");
            go.transform.SetParent(r.objects, false);
            go.transform.position = p;
            var g = go.AddComponent<TowerGong>();
            // 24×32 con pivote abajo: la caja del gong (1×1.5) queda centrada en p.
            g.sprite = NewSprite(c, go.transform, "Sprite", a.gong[0], (Vector3)(p + Vector2.down * 1f), 6);
            g.waitFrames = R(a.gong, 0, 1);
            g.ringFrames = R(a.gong, 2, 7);
            NewGlow(c, go.transform, (Vector3)p, GoldGlow, new Vector2(2.6f, 2.6f), 0.25f, 1.8f);
            return go;
        }

        static GameObject MakeKey(Ctx c, Room r, Dictionary<string, object> e)
        {
            Art a = c.art;
            Vector2 p = SimToWorld(r, Num(e, "c", 0f) + 0.5f, r.h - Num(e, "r", 0f) - 0.5f);
            var go = new GameObject("Llave_Bronce");
            go.transform.SetParent(r.objects, false);
            go.transform.position = p;
            var k = go.AddComponent<TowerKey>();
            k.sprite = NewSprite(c, go.transform, "Sprite", a.key[0], (Vector3)p, 11);
            k.frames = a.key;
            NewGlow(c, go.transform, (Vector3)p, GoldGlow, new Vector2(1.8f, 1.8f), 0.3f, 2.5f);
            return go;
        }

        static GameObject MakeLowGravity(Ctx c, Room r, Dictionary<string, object> e)
        {
            Art a = c.art;
            var go = new GameObject("Zona_Levedad");
            go.transform.SetParent(r.objects, false);
            var z = go.AddComponent<TowerLowGravity>();
            z.rect = SimRect(r, e);
            go.transform.position = z.rect.center;
            int n = Mathf.Clamp(Mathf.RoundToInt(z.rect.width * z.rect.height / 10f), 8, 60);
            var motes = new SpriteRenderer[n];
            for (int i = 0; i < n; i++) motes[i] = NewSprite(c, go.transform, "Mota_" + i, a.lowgrav[0], (Vector3)z.rect.center, -2);
            z.motes = motes;
            z.moteFrames = R(a.lowgrav, 0, 5);
            var border = new List<SpriteRenderer>();
            for (float x = z.rect.xMin + 0.5f; x < z.rect.xMax; x += 1f)
            {
                border.Add(NewSprite(c, go.transform, "Borde", a.lowgrav[6], new Vector3(x, z.rect.yMax - 0.5f, 0f), -2));
                border.Add(NewSprite(c, go.transform, "Borde", a.lowgrav[6], new Vector3(x, z.rect.yMin + 0.5f, 0f), -2));
            }
            for (float y = z.rect.yMin + 1.5f; y < z.rect.yMax - 1f; y += 1f)
            {
                SpriteRenderer l = NewSprite(c, go.transform, "Borde", a.lowgrav[6], new Vector3(z.rect.xMin + 0.5f, y, 0f), -2);
                l.transform.rotation = Quaternion.Euler(0f, 0f, 90f);
                SpriteRenderer rr = NewSprite(c, go.transform, "Borde", a.lowgrav[6], new Vector3(z.rect.xMax - 0.5f, y, 0f), -2);
                rr.transform.rotation = Quaternion.Euler(0f, 0f, 90f);
                border.Add(l);
                border.Add(rr);
            }
            foreach (SpriteRenderer b in border) b.color = new Color(1f, 1f, 1f, 0.5f);
            z.border = border.ToArray();
            z.borderFrames = R(a.lowgrav, 6, 9);
            return go;
        }

        static GameObject MakeRush(Ctx c, Room r, Dictionary<string, object> e)
        {
            Art a = c.art;
            var go = new GameObject("Campanillas_Fugaces");
            go.transform.SetParent(r.objects, false);
            var rush = go.AddComponent<TowerRush>();
            rush.points = Pts(e, "pts").Select(p => SimToWorld(r, p.x + 0.5f, r.h - p.y - 0.5f)).ToArray();
            rush.limit = Num(e, "limit", 3f);
            go.transform.position = rush.points[0];
            rush.bells = rush.points.Select((p, i) => NewSprite(c, go.transform, "Campanilla_" + i, a.rush[0], (Vector3)p, 9)).ToArray();
            rush.floatFrames = R(a.rush, 0, 7);
            rush.takenFrames = R(a.rush, 8, 11);
            return go;
        }

        // ------------------------------------------------------------------ pasadizos de las caras B

        static void BuildPassages(Ctx c)
        {
            List<Room> main = c.data.rooms.Where(r => !r.optional).ToList();
            foreach (Room b in c.data.rooms.Where(r => r.optional))
            {
                Room access;
                if (!c.byId.TryGetValue(b.access, out access))
                {
                    c.warnings.Add("La cara B " + b.id + " no tiene sala de acceso válida ('" + b.access + "').");
                    continue;
                }
                int ai = main.IndexOf(access);
                Room next = ai >= 0 && ai + 1 < main.Count ? main[ai + 1] : access;

                // Entrada: estandarte morado cerca de la salida de la sala de acceso, sobre piso firme.
                int f = access.exitRow;
                int col = -1;
                for (int x = access.w - 3; x >= access.w - 14 && x > 1; x--)
                {
                    char floor = access.Ch(x, f), floor2 = access.Ch(x + 1, f);
                    bool solidFloor = "#WPD".IndexOf(floor) >= 0 && "#WPD".IndexOf(floor2) >= 0;
                    bool air = access.Ch(x, f - 1) == '.' && access.Ch(x, f - 2) == '.' && access.Ch(x + 1, f - 1) == '.' && access.Ch(x + 1, f - 2) == '.';
                    if (solidFloor && air) { col = x; break; }
                }
                if (col < 0)
                {
                    c.warnings.Add("No hay piso libre para el pasadizo de la cara B " + b.id + " en la sala " + access.id + ".");
                    continue;
                }
                Vector2Int cell = Cell(access, col, f - 1);
                float floorY = cell.y;
                var go = new GameObject("Pasadizo_Secreto_" + b.id);
                go.transform.SetParent(access.objects, false);
                go.transform.position = new Vector3(cell.x + 1f, floorY + 1f, 0f);
                var pass = go.AddComponent<TowerPassage>();
                pass.area = new Rect(cell.x, floorY, 2f, 2f);
                pass.targetRoom = b.zoneComp;
                pass.pressUp = true;
                pass.hintTitle = "PASADIZO SECRETO";
                pass.hintBody = "PRESIONA ARRIBA DETRÁS DEL ESTANDARTE";
                // Estandarte morado (16×40, pivote arriba) colgado a 2.6 tiles del piso.
                pass.banner = NewSprite(c, go.transform, "Estandarte", c.art.banners["Morado"][0], new Vector3(cell.x + 1f, floorY + 2.6f, 0f), -1);
                pass.bannerFrames = c.art.banners["Morado"];
                pass.glow = NewGlow(c, go.transform, new Vector3(cell.x + 1f, floorY + 1.2f, 0f), ArcaneGlow, new Vector2(2.6f, 3.2f), 0.2f, 1.5f);

                // Salida de la cara B: hueco de la derecha, regresa a la sala siguiente.
                int ef = b.exitRow;
                int top = ef - 1;
                while (top - 1 >= 0 && "#WPD".IndexOf(b.Ch(b.w - 1, top - 1)) < 0) top--;
                Vector2Int lo = Cell(b, b.w - 1, ef - 1), hi = Cell(b, b.w - 1, top);
                var back = new GameObject("Pasadizo_Regreso_" + b.id);
                back.transform.SetParent(b.objects, false);
                back.transform.position = new Vector3(lo.x + 0.5f, (lo.y + hi.y + 1) * 0.5f, 0f);
                var ret = back.AddComponent<TowerPassage>();
                ret.area = Rect.MinMaxRect(lo.x - 0.2f, lo.y, lo.x + 1f, hi.y + 1f);
                ret.targetRoom = next.zoneComp;
                ret.pressUp = false;
                ret.glow = NewGlow(c, back.transform, back.transform.position, ArcaneGlow, new Vector2(2f, hi.y - lo.y + 2f), 0.25f, 1.5f);
                ret.banner = NewSprite(c, back.transform, "Cortina", c.art.cortina[0], new Vector3(lo.x + 0.5f, hi.y + 1f, 0f), -1);
                ret.bannerFrames = c.art.cortina;
            }
        }

        // ------------------------------------------------------------------ sistemas

        static void WireSystems(Ctx c)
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
            if (c.start == null)
            {
                Room first = c.data.rooms.First(r => !r.optional);
                c.start = first.zoneComp.entryCheckpoint;
            }
            if (c.start == null) throw new Exception("El Nivel 2 no tiene punto de inicio (@) ni faroles (C).");

            foreach (GameHUD old in systems.GetComponents<GameHUD>()) Object.DestroyImmediate(old);
            var checkpoints = GetOrAdd<CheckpointManager>(systems);
            checkpoints.initialCheckpoint = c.start;
            checkpoints.defaultSpawnPoint = c.start.transform;

            PortalManager portals = systems.GetComponent<PortalManager>();
            if (portals != null)
            {
                portals.portalSurfaceMask = 1 << c.portal;
                portals.surfaceProbeMask = (1 << c.ground) | (1 << c.wall) | (1 << c.portal) | (1 << c.hazard);
            }

            // ---- Torre: especificación y tiles especiales
            var tower = GetOrAdd<TowerLevel>(systems);
            tower.spec = ReadSpec(c.data.spec);
            tower.specialCells = c.special.Select(kv => kv.Key).ToList();
            tower.specialChars = new string(c.special.Select(kv => kv.Value).ToArray());
            tower.totalBSideBells = c.data.rooms.Count(r => r.optional && r.rows.Any(row => row.IndexOf('G') >= 0));

            // ---- Jugador
            Vector3 spawn = c.start.RespawnPosition;
            playerGo.transform.position = spawn;
            var death = playerGo.GetComponent<PlayerDeathHandler>();
            var dash = playerGo.GetComponent<PlayerDash>();
            var movement = playerGo.GetComponent<PlayerMovement>();
            var gun = playerGo.GetComponent<PortalGun>();
            var rb = playerGo.GetComponent<Rigidbody2D>();
            GetOrAdd<TowerPlayer>(playerGo);
            if (death != null)
            {
                death.killY = c.minBottom - 12f;
                death.hazardMask = 1 << c.hazard;
            }
            if (movement != null)
            {
                movement.groundMask = (1 << c.ground) | (1 << c.wall) | (1 << c.portal) | (1 << c.oneWay) | (1 << c.rayPass);
                movement.wallMask = 1 << c.wall;
            }
            if (gun != null)
            {
                gun.raycastMask = (1 << c.ground) | (1 << c.wall) | (1 << c.portal) | (1 << c.hazard);
                gun.unlocked = true;
            }
            if (rb != null) rb.position = spawn;

            // ---- Cámara por salas
            var cam = camGo.GetComponent<Camera>();
            cam.orthographic = true;
            cam.orthographicSize = OrthoSize;
            cam.clearFlags = CameraClearFlags.SolidColor;
            cam.backgroundColor = new Color(0.06f, 0.04f, 0.12f, 1f);
            foreach (CameraFollow f in camGo.GetComponents<CameraFollow>()) Object.DestroyImmediate(f);
            var roomCam = GetOrAdd<RoomCamera>(camGo);
            roomCam.target = playerGo.transform;
            roomCam.targetBody = rb;
            camGo.transform.position = new Vector3(spawn.x, spawn.y, -10f);
            if (gun != null) gun.aimCamera = cam;

            BuildBackdrop(c, camGo.transform);

            var motesGo = new GameObject("Motas_de_Luz");
            var motes = motesGo.AddComponent<AmbientMotes>();
            motes.viewCamera = cam;
            motes.frames = R(c.art.lowgrav, 0, 3);
            motes.material = c.art.mat;

            var hud = GetOrAdd<LevelHUD>(systems);
            hud.font = c.art.font;
            hud.gemIcon = c.art.gem[0];
            hud.player = death;
            hud.goal = c.goal;

            var director = GetOrAdd<LevelDirector>(systems);
            director.levelNumber = 2;
            director.totalGems = c.gems;
            director.rooms = c.data.rooms.Select(r => r.zoneComp).OrderBy(z => z.index).ToArray();
            director.player = death;
            director.playerDash = dash;
            director.portalGun = gun;
            director.roomCamera = roomCam;
            director.hud = hud;
            director.motes = motes;
            director.portalGunUnlockedAtStart = true;
            if (c.goal != null) c.goal.levelNumber = 2;
        }

        static TowerLevel.Spec ReadSpec(Dictionary<string, object> j)
        {
            var s = new TowerLevel.Spec();
            if (j == null) return s;
            foreach (var f in typeof(TowerLevel.Spec).GetFields())
            {
                object v;
                if (f.FieldType == typeof(float) && j.TryGetValue(f.Name, out v)) f.SetValue(s, F(v));
            }
            return s;
        }

        /// <summary>Un parallax de interior por zona (muro lejano, galería, primer plano, polvo y utilería animada).</summary>
        static void BuildBackdrop(Ctx c, Transform cam)
        {
            var root = new GameObject("Fondos_Interior_Torre");
            var backdrop = root.AddComponent<TowerBackdrop>();
            var zones = new List<TowerBackdrop.Zone>();
            const float scale = 1.25f;                // 320×180 a 16 PPU = 20 × 11.25 → 25 × 14.06
            foreach (string z in Zones)
            {
                var zr = new GameObject("Zona_" + z);
                zr.transform.SetParent(root.transform, false);
                var pb = zr.AddComponent<ParallaxBackground>();
                pb.cameraTransform = cam;
                Sprite[] l = c.art.interiorLayers[z];
                float width = l[0].rect.width / l[0].pixelsPerUnit * scale;
                var layers = new List<ParallaxBackground.Layer>();
                var renderers = new List<SpriteRenderer>();
                ParallaxBackground.Layer far = BgLayer(c, zr.transform, "Capa1_Muro_Lejano", new[] { l[0] }, -100, 0.15f, width, scale, renderers);
                ParallaxBackground.Layer mid = BgLayer(c, zr.transform, "Capa2_Galeria", new[] { l[1] }, -90, 0.4f, width, scale, renderers);
                ParallaxBackground.Layer near = BgLayer(c, zr.transform, "Capa3_Primer_Plano", new[] { l[2] }, -80, 0.75f, width, scale, renderers);
                ParallaxBackground.Layer dust = BgLayer(c, zr.transform, "Capa4_Polvo", c.art.polvo, -70, 0.9f, width, scale, renderers);
                layers.Add(far); layers.Add(mid); layers.Add(near); layers.Add(dust);
                AddProps(c, z, far.root, mid.root, renderers);
                pb.layers = layers.ToArray();
                zones.Add(new TowerBackdrop.Zone { letter = z, root = zr, renderers = renderers.ToArray() });
            }
            // Cielo abierto (azotea): las 4 capas originales de Fondos/.
            {
                var zr = new GameObject("Zona_SKY");
                zr.transform.SetParent(root.transform, false);
                var pb = zr.AddComponent<ParallaxBackground>();
                pb.cameraTransform = cam;
                Sprite[] l = c.art.sky;
                float sc = 180f / 16f * scale / (l[0].rect.height / l[0].pixelsPerUnit);
                float width = l[0].rect.width / l[0].pixelsPerUnit * sc;
                var renderers = new List<SpriteRenderer>();
                pb.layers = new[]
                {
                    BgLayer(c, zr.transform, "Capa1_Cielo", new[] { l[0] }, -100, 0.04f, width, sc, renderers),
                    BgLayer(c, zr.transform, "Capa2_Nubes", new[] { l[1] }, -90, 0.12f, width, sc, renderers),
                    BgLayer(c, zr.transform, "Capa3_Montanas", new[] { l[2] }, -80, 0.25f, width, sc, renderers),
                    BgLayer(c, zr.transform, "Capa4_Niebla", new[] { l[3] }, -70, 0.4f, width, sc, renderers)
                };
                zones.Add(new TowerBackdrop.Zone { letter = "SKY", root = zr, renderers = renderers.ToArray() });
            }
            backdrop.zones = zones.ToArray();
            var over = c.data.rooms.Where(r => !string.IsNullOrEmpty(r.background) && r.background != r.zone).ToList();
            backdrop.overrideRooms = over.Select(r => r.id).ToArray();
            backdrop.overrideZones = over.Select(r => r.background).ToArray();
        }

        static ParallaxBackground.Layer BgLayer(Ctx c, Transform parent, string name, Sprite[] frames, int order, float factor, float width,
            float scale, List<SpriteRenderer> renderers)
        {
            var layerGo = new GameObject(name);
            layerGo.transform.SetParent(parent, false);
            for (int k = -1; k <= 1; k++)
            {
                SpriteRenderer sr = NewSprite(c, layerGo.transform, "Copia_" + (k + 1), frames[0], Vector3.zero, order);
                sr.transform.localPosition = new Vector3(k * width, 0f, 0f);
                sr.transform.localScale = new Vector3(scale, scale, 1f);
                if (frames.Length > 1) Animate(sr, frames, 6f, false);
                renderers.Add(sr);
            }
            return new ParallaxBackground.Layer { root = layerGo.transform, factorX = factor, width = width };
        }

        /// <summary>Antorchas, estandartes y haces de luz del JSON de cada zona, dentro de cada copia de su capa.</summary>
        static void AddProps(Ctx c, string zone, Transform far, Transform mid, List<SpriteRenderer> renderers)
        {
            string path = Int + "/N2_Interior_Zona_" + zone + ".json";
            if (!File.Exists(path)) return;
            var j = MiniJson.Parse(File.ReadAllText(path)) as Dictionary<string, object>;
            if (j == null || !j.ContainsKey("utileria_animada")) return;
            foreach (object o in (List<object>)j["utileria_animada"])
            {
                var p = (Dictionary<string, object>)o;
                string piece = Str(p, "pieza");
                Sprite[] frames;
                float fps = 8f;
                int order;
                switch (piece)
                {
                    case "antorcha": frames = c.art.torch; fps = 11f; order = -85; break;
                    case "estandarte_rojo": frames = c.art.banners["Rojo"]; order = -85; break;
                    case "estandarte_azul": frames = c.art.banners["Azul"]; order = -85; break;
                    case "estandarte_morado": frames = c.art.banners["Morado"]; order = -85; break;
                    case "haz_de_luz": frames = c.art.haz; fps = 5f; order = -95; break;
                    case "cortina": frames = c.art.cortina; order = -85; break;
                    case "engrane": case "engrane_grande": frames = c.art.engrane; fps = 6f; order = -95; break;
                    case "campana": frames = c.art.campana; fps = 1f / 0.3f; order = -95; break;
                    default: continue;
                }
                float px = Num(p, "parallax", 0.4f);
                Transform layer = px < 0.3f ? far : mid;
                // Coordenadas en píxeles del panel de 320×180 (origen arriba a la izquierda), en cada una de las 3 copias.
                float lx = (Num(p, "x", 0f) - 160f) / 16f, ly = (90f - Num(p, "y", 0f)) / 16f;
                foreach (Transform copy in layer)
                {
                    SpriteRenderer sr = NewSprite(c, copy, piece, frames[0], Vector3.zero, order);
                    sr.transform.localPosition = new Vector3(lx, ly, 0f);
                    if (piece == "haz_de_luz") sr.color = new Color(1f, 1f, 1f, 0.55f);
                    Animate(sr, frames, fps, true);
                    renderers.Add(sr);
                }
            }
        }
    }
}
#endif
