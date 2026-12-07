#if UNITY_EDITOR
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;

namespace PurrTales.EditorTools
{
    /// <summary>
    /// Parte del constructor del Nivel 1 que crea los peligros y enemigos dinámicos a partir de la lista opcional
    /// "objects" de cada sala en Nivel1_Salas.json:
    ///   { "type": "AcidTide|Crumbling|Stalactite|Spider|BreakableCrystal|Geyser|BounceCrystal|Boulder|Beetle|Worm|Bat|Slime",
    ///     "x": col, "y": fila, ...parámetros }
    /// Coordenadas en tiles dentro de la sala (fila 0 = techo). Un parámetro en 0 u omitido usa el valor por defecto del script.
    /// El arte nuevo vive en Art/Purr-tales/Nivel1_Grutas/Nuevos; si falta un archivo se avisa y se usa un marcador de posición.
    /// </summary>
    public static partial class PurrTalesNivel1Builder
    {
        const string NewArtDir = N1 + "/Nuevos";

        static string NewPath(string name) { return NewArtDir + "/" + name + ".png"; }

        public static readonly string[] NewTextures =
        {
            NewArtDir + "/N1_Plataforma_Fragil.png", NewArtDir + "/N1_Estalactita.png", NewArtDir + "/N1_Arana.png",
            NewArtDir + "/N1_Arana_Hilo.png", NewArtDir + "/N1_Cristal_Rompible.png", NewArtDir + "/N1_Geiser_Base.png",
            NewArtDir + "/N1_Geiser_Chorro.png", NewArtDir + "/N1_Geiser_Tope.png", NewArtDir + "/N1_Cristal_Rebote.png",
            NewArtDir + "/N1_Roca_Rodante.png", NewArtDir + "/N1_Acido_Alerta.png", NewArtDir + "/N1_Murcielago_Ataque.png",
            NewArtDir + "/N1_Proyectil_Baba.png", NewArtDir + "/N1_Escarabajo.png", NewArtDir + "/N1_Gusano.png"
        };

        /// <summary>Datos de un objeto de sala (JsonUtility: los campos ausentes quedan en 0 y se usa el valor por defecto).</summary>
        [Serializable]
        class ObjData
        {
            public string type, mode, pattern, dir, surface;
            public float x, y, w, n, low, high, floor;
            public float idle, warn, rise, hold, fall, offset, speed, delay, climb;
            public float dx, dy, radius, range, interval, endX, angle;
            public float[] trigger;      // x0, y0, x1, y1 (tiles de la sala): zona que activa el objeto
            public float[] path;         // x0, y0, x1, y1, ... (tiles) para recorridos de murciélagos
            public bool practice;
        }

        /// <summary>Arte de los peligros nuevos (con marcador de posición si el archivo no existe).</summary>
        class NewArt
        {
            public Sprite[] crumble, stalactite, spider, spiderThread, crystal, geyserBase, geyserColumn, geyserTop,
                bounce, boulder, acidWarn, batAttack, projectile, beetle, worm;
        }

        // ------------------------------------------------------------------ arte

        static Sprite[] Repeat(Sprite s, int n)
        {
            var o = new Sprite[n];
            for (int i = 0; i < n; i++) o[i] = s;
            return o;
        }

        static Sprite[] PadTo(Sprite[] src, int n)
        {
            if (src.Length >= n) return src;
            var o = new Sprite[n];
            for (int i = 0; i < n; i++) o[i] = src[Mathf.Min(i, src.Length - 1)];
            return o;
        }

        static Sprite[] TrySlices(string path, int expected, Sprite[] placeholder)
        {
            Sprite[] s = File.Exists(path)
                ? AssetDatabase.LoadAllAssetsAtPath(path).OfType<Sprite>().OrderBy(sp => SliceIndex(sp.name)).ToArray()
                : new Sprite[0];
            if (s.Length == 0)
            {
                Debug.LogWarning("[PurrTales] Falta el arte " + path + " (o no se pudo recortar): se usa un marcador de posición.");
                return PadTo(placeholder, expected);
            }
            if (s.Length < expected)
            {
                Debug.LogWarning("[PurrTales] " + path + " tiene " + s.Length + " cuadros y se esperaban " + expected + ": se repite el último.");
                return PadTo(s, expected);
            }
            return s;
        }

        static NewArt LoadNewArt(Art a)
        {
            var n = new NewArt();
            n.crumble = TrySlices(NewPath("N1_Plataforma_Fragil"), 8, Repeat(a.decor[1], 8));
            n.stalactite = TrySlices(NewPath("N1_Estalactita"), 8, Repeat(a.spikes[6], 8));
            n.spider = TrySlices(NewPath("N1_Arana"), 12, Pick(a.bat, 0, 1, 2, 3, 0, 1, 2, 3, 7, 8, 9, 10));
            n.spiderThread = TrySlices(NewPath("N1_Arana_Hilo"), 1, Repeat(a.drop[3], 1));
            n.crystal = TrySlices(NewPath("N1_Cristal_Rompible"), 10, Pick(a.decorAnim, 8, 9, 10, 11, 8, 9, 10, 11, 8, 9));
            n.geyserBase = TrySlices(NewPath("N1_Geiser_Base"), 6, Pick(a.acidTop, 0, 1, 2, 3, 4, 5));
            n.geyserColumn = TrySlices(NewPath("N1_Geiser_Chorro"), 4, Pick(a.acidBody, 0, 1, 2, 3));
            n.geyserTop = TrySlices(NewPath("N1_Geiser_Tope"), 4, Pick(a.acidTop, 0, 1, 2, 3));
            n.bounce = TrySlices(NewPath("N1_Cristal_Rebote"), 8, a.gem);
            n.boulder = TrySlices(NewPath("N1_Roca_Rodante"), 12, Pick(a.heart, 0, 1, 2, 3, 4, 5, 6, 7, 0, 1, 2, 3));
            n.acidWarn = TrySlices(NewPath("N1_Acido_Alerta"), 4, Pick(a.acidTop, 0, 1, 2, 3));
            n.batAttack = TrySlices(NewPath("N1_Murcielago_Ataque"), 4, Pick(a.bat, 0, 1, 2, 3));
            n.projectile = TrySlices(NewPath("N1_Proyectil_Baba"), 7, Pick(a.mote, 0, 1, 2, 3, 0, 1, 2));
            n.beetle = TrySlices(NewPath("N1_Escarabajo"), 8, Pick(a.slime, 0, 1, 3, 4, 7, 8, 9, 10));
            n.worm = TrySlices(NewPath("N1_Gusano"), 10, Repeat(a.slime[0], 10));
            return n;
        }

        /// <summary>Sprite escalado para ocupar wantW x wantH unidades (útil cuando se usa un marcador de otro tamaño).</summary>
        static SpriteRenderer NewSpriteSized(Ctx c, Transform parent, string name, Sprite sprite, Vector3 localPos, int order, float wantW, float wantH)
        {
            SpriteRenderer sr = NewSprite(c, parent, name, sprite, localPos, order);
            float sw = sprite.rect.width / sprite.pixelsPerUnit;
            float sh = sprite.rect.height / sprite.pixelsPerUnit;
            if (sw > 0f && sh > 0f) sr.transform.localScale = new Vector3(wantW / sw, wantH / sh, 1f);
            return sr;
        }

        // ------------------------------------------------------------------ utilidades de coordenadas

        /// <summary>Esquina superior izquierda de la celda (x, y) de la sala, en mundo.</summary>
        static Vector2 CellTL(RoomData r, float x, float y)
        {
            return new Vector2(r.originX + x, r.originTop - y);
        }

        static float D(float v, float def)
        {
            return Mathf.Approximately(v, 0f) ? def : v;
        }

        static bool Is(string s, string value)
        {
            return string.Equals(s, value, StringComparison.OrdinalIgnoreCase);
        }

        static Rect CellRect(RoomData r, float[] t, Rect fallback)
        {
            if (t == null || t.Length < 4) return fallback;
            float x0 = r.originX + t[0], x1 = r.originX + t[2];
            float top = r.originTop - t[1], bottom = r.originTop - t[3];
            return new Rect(x0, bottom, x1 - x0, top - bottom);
        }

        /// <summary>Dirección en mundo (y hacia arriba) desde un nombre: up, down, left, right, upright...</summary>
        static Vector2 DirVec(string s, Vector2 def)
        {
            if (string.IsNullOrEmpty(s)) return def;
            switch (s.ToLowerInvariant())
            {
                case "up": return Vector2.up;
                case "down": return Vector2.down;
                case "left": return Vector2.left;
                case "right": return Vector2.right;
                case "upright": return new Vector2(1f, 1f).normalized;
                case "upleft": return new Vector2(-1f, 1f).normalized;
                case "downright": return new Vector2(1f, -1f).normalized;
                case "downleft": return new Vector2(-1f, -1f).normalized;
            }
            return def;
        }

        static char CharAt(RoomData r, float x, float y)
        {
            int col = Mathf.FloorToInt(x), row = Mathf.FloorToInt(y);
            if (row < 0 || row >= r.height || col < 0 || col >= r.width) return '.';
            return r.rows[row][col];
        }

        /// <summary>Las losas frágiles puestas sobre madera ('=') reemplazan a esa madera (no se pinta ni colisiona).</summary>
        static void RemoveReplacedWood(Ctx c)
        {
            foreach (RoomData r in c.data.rooms)
            {
                if (r.objects == null) continue;
                foreach (ObjData o in r.objects)
                {
                    if (o == null || !Is(o.type, "Crumbling")) continue;
                    int count = Mathf.Max(1, Mathf.RoundToInt(o.n));
                    for (int i = 0; i < count; i++)
                    {
                        int col = Mathf.FloorToInt(o.x) + i, row = Mathf.FloorToInt(o.y);
                        if (row < 0 || row >= r.height || col < 0 || col >= r.width) continue;
                        Vector2Int cell = Cell(r, col, row);
                        char ch;
                        if (c.map.TryGetValue(cell, out ch) && ch == '=') c.map[cell] = '.';
                    }
                }
            }
        }

        // ------------------------------------------------------------------ creación

        static void BuildObjects(Ctx c, RoomData r, Transform parent, Rect roomRect)
        {
            if (r.objects == null || r.objects.Length == 0) return;
            Transform group = Group(parent, "Peligros_Dinamicos");
            foreach (ObjData o in r.objects)
            {
                if (o == null) continue;
                try
                {
                    string t = (o.type ?? "").ToLowerInvariant();
                    switch (t)
                    {
                        case "acidtide": MakeTide(c, group, r, o, roomRect); break;
                        case "crumbling": MakeCrumbling(c, group, r, o); break;
                        case "stalactite": MakeStalactite(c, group, r, o, roomRect); break;
                        case "spider": MakeSpider(c, group, r, o, roomRect); break;
                        case "breakablecrystal": MakeBreakable(c, group, r, o); break;
                        case "geyser": MakeGeyser(c, group, r, o, roomRect); break;
                        case "bouncecrystal": MakeBounce(c, group, r, o); break;
                        case "boulder": MakeBoulder(c, group, r, o, roomRect); break;
                        case "beetle": MakeBeetle(c, group, r, o, roomRect); break;
                        case "worm": MakeWorm(c, group, r, o, roomRect); break;
                        case "bat": MakeBatObject(c, group, r, o, roomRect); break;
                        case "slime": MakeSlimeObject(c, group, r, o, roomRect); break;
                        default: Debug.LogWarning("[PurrTales] Sala " + r.id + ": tipo de objeto desconocido '" + o.type + "'."); break;
                    }
                }
                catch (Exception e)
                {
                    Debug.LogError("[PurrTales] Sala " + r.id + ": no se pudo crear el objeto '" + o.type + "' en (" + o.x + ", " + o.y + "): " + e);
                }
            }
        }

        static void MakeTide(Ctx c, Transform parent, RoomData r, ObjData o, Rect roomRect)
        {
            NewArt n = c.na;
            var go = new GameObject(Is(o.mode, "chase") ? "Marea_Acida_Persecucion" : "Marea_Acida");
            go.transform.SetParent(parent, false);
            float width = o.w > 0f ? o.w : r.width - o.x;
            float bottomRow = o.floor > 0f ? o.floor : r.height;
            go.transform.position = new Vector3(r.originX + o.x, roomRect.center.y, 0f);

            var tide = go.AddComponent<AcidTide>();
            tide.mode = Is(o.mode, "chase") ? AcidTide.TideMode.Chase : AcidTide.TideMode.Cycle;
            tide.relativeY = false;
            tide.width = width;
            tide.lowY = r.originTop - o.low;
            tide.highY = r.originTop - o.high;
            tide.floorY = r.originTop - bottomRow;
            tide.idleTime = D(o.idle, 3f);
            tide.warnTime = D(o.warn, 1f);
            tide.riseTime = D(o.rise, 0.6f);
            tide.holdTime = D(o.hold, 2f);
            tide.fallTime = D(o.fall, 2.5f);
            tide.startOffset = o.offset;
            tide.chaseSpeed = D(o.speed, 0.5f);
            tide.chaseDelay = D(o.delay, 0.5f);
            tide.clock.activeRect = CellRect(r, o.trigger, roomRect);

            // Mismos tiles y orden que el ácido estático (15): la marea lo cubre exacto en reposo y sube pareja.
            // Se divide en tramos por columna para dibujar solo en el aire de la fosa (los pilares y paredes quedan delante).
            tide.hideAtLow = false;
            int floorRow = Mathf.RoundToInt(bottomRow);
            int colStart = Mathf.RoundToInt(o.x), colCount = Mathf.RoundToInt(width);
            var runList = new List<Vector4>();
            int runFrom = -1; int runBase = 0, runTop = 0;
            for (int col = colStart; col <= colStart + colCount; col++)
            {
                int airBottom = -1, airTop = -1;
                if (col < colStart + colCount)
                {
                    int rr = floorRow - 1;
                    while (rr >= 0 && TideSolid(r, col, rr)) rr--;
                    if (rr >= 0)
                    {
                        int tt = rr;
                        while (tt - 1 >= 0 && !TideSolid(r, col, tt - 1)) tt--;
                        airBottom = rr; airTop = tt;
                    }
                }
                bool same = runFrom >= 0 && airBottom == runBase && airTop == runTop;
                if (!same)
                {
                    if (runFrom >= 0 && runBase >= 0)
                        runList.Add(new Vector4(r.originX + runFrom, col - runFrom, r.originTop - (runBase + 1), r.originTop - runTop));
                    runFrom = col; runBase = airBottom; runTop = airTop;
                }
            }
            var tops = new SpriteRenderer[runList.Count];
            var bodies = new SpriteRenderer[runList.Count];
            for (int i = 0; i < runList.Count; i++)
            {
                SpriteRenderer rb = NewSprite(c, go.transform, "Cuerpo_" + i, c.art.acidBody[0], Vector3.zero, 16);
                SpriteRenderer rt = NewSprite(c, go.transform, "Superficie_" + i, c.art.acidTop[0], Vector3.zero, 17);
                rb.drawMode = SpriteDrawMode.Tiled; rb.tileMode = SpriteTileMode.Continuous; rb.size = new Vector2(runList[i].y, 1f);
                rt.drawMode = SpriteDrawMode.Tiled; rt.tileMode = SpriteTileMode.Continuous; rt.size = new Vector2(runList[i].y, 1f);
                bodies[i] = rb; tops[i] = rt;
            }
            tide.runs = runList.ToArray();
            tide.runTops = tops;
            tide.runBodies = bodies;

            var bubbleRoot = new GameObject("Burbujas").transform;
            bubbleRoot.SetParent(go.transform, false);
            int count = Mathf.Max(2, Mathf.RoundToInt(width / 3f));
            var anims = new RandomOneShotAnim[count];
            for (int i = 0; i < count; i++)
            {
                SpriteRenderer b = NewSprite(c, bubbleRoot, "Burbuja", c.art.bubbles[0], new Vector3((i + 0.5f) * width / count, 0.9f, 0f), 18);
                var anim = b.gameObject.AddComponent<RandomOneShotAnim>();
                anim.frames = c.art.bubbles;
                anim.frameDuration = 0.09f;
                anim.interval = tide.bubbleInterval;
                anim.jitterX = 0.6f;
                anims[i] = anim;
            }

            tide.surfaceRenderer = null;
            tide.bodyRenderer = null;
            tide.glow = null;                 // sin rectángulo de brillo: el aviso son las burbujas y el temblor
            tide.surfaceFrames = c.art.acidTop;
            tide.bodyFrames = c.art.acidBody;
            tide.warnFrames = null;           // textura original del ácido también durante el aviso
            tide.bubbleRoot = bubbleRoot;
            tide.bubbles = anims;
        }

        /// <summary>Celda que corta la marea: terreno, pared, superficie de portal, madera o cristales.</summary>
        static bool TideSolid(RoomData r, int col, int row)
        {
            if (row < 0 || row >= r.rows.Length || col < 0 || col >= r.rows[row].Length) return true;
            return "#WP=^v<>".IndexOf(r.rows[row][col]) >= 0;
        }

        static void MakeCrumbling(Ctx c, Transform parent, RoomData r, ObjData o)
        {
            NewArt n = c.na;
            int count = Mathf.Max(1, Mathf.RoundToInt(o.n));
            var group = new List<CrumblingPlatform>();
            for (int i = 0; i < count; i++)
            {
                float cx = o.x + i;
                bool oneWay = CharAt(r, cx, o.y) == '=';
                Vector2 p = CellTL(r, cx, o.y) + new Vector2(0.5f, -0.5f);
                var go = new GameObject("Plataforma_Fragil");
                go.layer = oneWay ? c.oneWay : c.ground;
                go.transform.SetParent(parent, false);
                go.transform.position = p;
                var box = go.AddComponent<BoxCollider2D>();
                box.size = Vector2.one;
                if (oneWay)
                {
                    box.usedByEffector = true;
                    var eff = go.AddComponent<PlatformEffector2D>();
                    eff.useOneWay = true;
                    eff.surfaceArc = 160f;
                    eff.useSideFriction = false;
                    eff.useSideBounce = false;
                }
                SpriteRenderer sr = NewSprite(c, go.transform, "Sprite", n.crumble[0], Vector3.zero, 4);
                var cp = go.AddComponent<CrumblingPlatform>();
                cp.spriteRenderer = sr;
                cp.frames = n.crumble;
                cp.crackTime = D(o.warn, 0.35f);
                cp.respawnTime = D(o.hold, 2f);
                cp.oneWay = oneWay;
                group.Add(cp);
            }
            foreach (CrumblingPlatform cp in group) cp.linked = group.ToArray();
        }

        static void MakeStalactite(Ctx c, Transform parent, RoomData r, ObjData o, Rect roomRect)
        {
            NewArt n = c.na;
            float len = D(o.n, 2f);
            var go = new GameObject("Estalactita");
            go.transform.SetParent(parent, false);
            go.transform.position = CellTL(r, o.x, o.y) + new Vector2(0.5f, 0f);
            SpriteRenderer sr = NewSpriteSized(c, go.transform, "Sprite", n.stalactite[0], new Vector3(0f, -len * 0.5f, 0f), 5, 1f, len);
            var st = go.AddComponent<FallingStalactite>();
            st.spriteRenderer = sr;
            st.frames = n.stalactite;
            st.length = len;
            st.triggerHalfWidth = D(o.range, 1.1f);
            st.shakeTime = D(o.warn, 0.4f);
            st.activeRect = CellRect(r, o.trigger, roomRect);
        }

        static void MakeSpider(Ctx c, Transform parent, RoomData r, ObjData o, Rect roomRect)
        {
            NewArt n = c.na;
            var go = new GameObject("Arana");
            go.transform.SetParent(parent, false);
            go.transform.position = CellTL(r, o.x, o.y) + new Vector2(0.5f, 0f);
            var circle = go.AddComponent<CircleCollider2D>();
            circle.isTrigger = true;
            circle.radius = 0.38f;
            SpriteRenderer thread = NewSprite(c, go.transform, "Hilo", n.spiderThread[0], new Vector3(0f, -0.3f, 0f), 10);
            thread.drawMode = SpriteDrawMode.Tiled; thread.tileMode = SpriteTileMode.Continuous; thread.size = new Vector2(1f, 0.6f);
            SpriteRenderer body = NewSprite(c, go.transform, "Cuerpo", n.spider[0], new Vector3(0f, -1.1f, 0f), 11);

            var sp = go.AddComponent<CaveSpider>();
            sp.mode = Is(o.mode, "yoyo") ? CaveSpider.SpiderMode.YoYo : CaveSpider.SpiderMode.Ambush;
            sp.bodyRenderer = body;
            sp.threadRenderer = thread;
            sp.threadSprite = n.spiderThread[0];
            sp.idleFrames = HazardUtil.Range(n.spider, 0, 4);
            sp.attackFrames = HazardUtil.Range(n.spider, 4, 2);
            sp.climbFrames = HazardUtil.Range(n.spider, 6, 2);
            sp.deathFrames = HazardUtil.Range(n.spider, 8, 4);
            sp.maxLength = D(o.n, 5f);
            sp.idleTime = D(o.idle, 1.4f);
            sp.startOffset = o.offset;
            sp.triggerHalfWidth = D(o.range, 1.3f);
            sp.telegraphTime = D(o.warn, 0.3f);
            sp.dropSpeed = D(o.speed, 16f);
            sp.climbSpeed = D(o.climb, 2.4f);
            sp.pauseTime = D(o.hold, 0.5f);
            sp.clock.activeRect = CellRect(r, o.trigger, roomRect);
        }

        static void MakeBreakable(Ctx c, Transform parent, RoomData r, ObjData o)
        {
            NewArt n = c.na;
            var go = new GameObject("Cristal_Rompible");
            go.layer = c.ground;
            go.transform.SetParent(parent, false);
            go.transform.position = CellTL(r, o.x, o.y) + new Vector2(0.5f, -0.5f);
            var box = go.AddComponent<BoxCollider2D>();
            box.size = Vector2.one;
            SpriteRenderer sr = NewSprite(c, go.transform, "Sprite", n.crystal[0], Vector3.zero, 6);
            var bc = go.AddComponent<BreakableCrystal>();
            bc.spriteRenderer = sr;
            bc.idleFrames = HazardUtil.Range(n.crystal, 0, 4);
            bc.shatterFrames = HazardUtil.Range(n.crystal, 4, 6);
            NewGlow(c, go.transform, Vector3.zero, CyanGlow, new Vector2(1.8f, 1.8f), 0.2f, 2.4f);
        }

        static void MakeGeyser(Ctx c, Transform parent, RoomData r, ObjData o, Rect roomRect)
        {
            NewArt n = c.na;
            var go = new GameObject("Geiser_Acido");
            go.transform.SetParent(parent, false);
            go.transform.position = CellTL(r, o.x, o.y) + new Vector2(0.5f, -1f);
            SpriteRenderer b = NewSprite(c, go.transform, "Base", n.geyserBase[0], new Vector3(0f, 0.5f, 0f), 6);
            SpriteRenderer col = NewSprite(c, go.transform, "Chorro", n.geyserColumn[0], new Vector3(0f, 1f, 0f), 7);
            SpriteRenderer top = NewSprite(c, go.transform, "Tope", n.geyserTop[0], new Vector3(0f, 3.5f, 0f), 8);
            col.drawMode = SpriteDrawMode.Tiled; col.tileMode = SpriteTileMode.Continuous; col.size = new Vector2(1f, 1f);
            col.enabled = false;
            top.enabled = false;
            NewGlow(c, go.transform, new Vector3(0f, 0.5f, 0f), AcidGlow, new Vector2(1.8f, 1.2f), 0.2f, 2f);

            var g = go.AddComponent<AcidGeyser>();
            g.baseRenderer = b;
            g.columnRenderer = col;
            g.topRenderer = top;
            g.baseIdleFrames = HazardUtil.Range(n.geyserBase, 0, 4);
            g.baseWarnFrames = HazardUtil.Range(n.geyserBase, 4, 2);
            g.columnFrames = n.geyserColumn;
            g.topFrames = n.geyserTop;
            g.columnHeight = D(o.n, 4f);
            g.idleTime = D(o.idle, 2f);
            g.warnTime = D(o.warn, 0.5f);
            g.eruptTime = D(o.hold, 1.1f);
            g.startOffset = o.offset;
            g.clock.activeRect = CellRect(r, o.trigger, roomRect);
        }

        static void MakeBounce(Ctx c, Transform parent, RoomData r, ObjData o)
        {
            NewArt n = c.na;
            var go = new GameObject("Cristal_Rebote");
            go.transform.SetParent(parent, false);
            go.transform.position = CellTL(r, o.x, o.y) + new Vector2(0.5f, -0.5f);
            var box = go.AddComponent<BoxCollider2D>();
            box.isTrigger = true;
            box.size = new Vector2(0.9f, 0.9f);
            SpriteRenderer sr = NewSprite(c, go.transform, "Sprite", n.bounce[0], Vector3.zero, 6);
            var bc = go.AddComponent<BounceCrystal>();
            bc.spriteRenderer = sr;
            bc.idleFrames = HazardUtil.Range(n.bounce, 0, 4);
            bc.bounceFrames = HazardUtil.Range(n.bounce, 4, 4);
            bc.launchSpeed = D(o.speed, 17f);
            bc.direction = BounceDir(o.dir);
            NewGlow(c, go.transform, Vector3.zero, CyanGlow, new Vector2(1.8f, 1.8f), 0.25f, 2.6f);
        }

        static BounceCrystal.BounceDirection BounceDir(string s)
        {
            if (string.IsNullOrEmpty(s)) return BounceCrystal.BounceDirection.Up;
            switch (s.ToLowerInvariant())
            {
                case "upright": return BounceCrystal.BounceDirection.UpRight;
                case "right": return BounceCrystal.BounceDirection.Right;
                case "downright": return BounceCrystal.BounceDirection.DownRight;
                case "down": return BounceCrystal.BounceDirection.Down;
                case "downleft": return BounceCrystal.BounceDirection.DownLeft;
                case "left": return BounceCrystal.BounceDirection.Left;
                case "upleft": return BounceCrystal.BounceDirection.UpLeft;
            }
            return BounceCrystal.BounceDirection.Up;
        }

        static void MakeBoulder(Ctx c, Transform parent, RoomData r, ObjData o, Rect roomRect)
        {
            NewArt n = c.na;
            var go = new GameObject("Roca_Rodante");
            go.transform.SetParent(parent, false);
            go.transform.position = CellTL(r, o.x, o.y);       // x, y = CENTRO de la roca (tiles continuos)
            SpriteRenderer sr = NewSpriteSized(c, go.transform, "Sprite", n.boulder[0], Vector3.zero, 8, 2f, 2f);
            var b = go.AddComponent<RollingBoulder>();
            b.spriteRenderer = sr;
            b.rollFrames = HazardUtil.Range(n.boulder, 0, 8);
            b.shatterFrames = HazardUtil.Range(n.boulder, 8, 4);
            b.radius = 1f;
            b.direction = Is(o.dir, "left") ? -1 : 1;
            b.speed = D(o.speed, 6.5f);
            b.rumbleTime = D(o.warn, 0.7f);
            b.endX = Mathf.Approximately(o.endX, 0f) ? 0f : r.originX + o.endX;
            b.killY = r.originTop - r.height - 6f;

            Rect zone = CellRect(r, o.trigger, roomRect);
            var tg = new GameObject("Disparador_Roca");
            tg.layer = 2;
            tg.transform.SetParent(parent, false);
            var box = tg.AddComponent<BoxCollider2D>();
            box.isTrigger = true;
            box.offset = zone.center;
            box.size = zone.size;
            var trig = tg.AddComponent<RollingBoulderTrigger>();
            trig.boulder = b;
        }

        static void MakeBeetle(Ctx c, Transform parent, RoomData r, ObjData o, Rect roomRect)
        {
            NewArt n = c.na;
            // surface = lado donde está la roca: floor (piso), ceiling (techo), left (pared izquierda), right (pared derecha).
            Vector2 normal = Vector2.up;
            Vector2 move = Vector2.right;
            if (Is(o.surface, "ceiling")) { normal = Vector2.down; move = Vector2.right; }
            else if (Is(o.surface, "left")) { normal = Vector2.right; move = Vector2.up; }
            else if (Is(o.surface, "right")) { normal = Vector2.left; move = Vector2.up; }
            move = DirVec(o.dir, move);
            Vector2 center = CellTL(r, o.x, o.y) + new Vector2(0.5f, -0.5f) - normal * 0.1f;

            var go = new GameObject("Escarabajo");
            go.transform.SetParent(parent, false);
            go.transform.position = center;
            var circle = go.AddComponent<CircleCollider2D>();
            circle.isTrigger = true;
            circle.radius = 0.36f;
            SpriteRenderer sr = NewSprite(c, go.transform, "Sprite", n.beetle[0], Vector3.zero, 11);
            var bt = go.AddComponent<CaveBeetle>();
            bt.spriteRenderer = sr;
            bt.walkFrames = HazardUtil.Range(n.beetle, 0, 4);
            bt.deathFrames = HazardUtil.Range(n.beetle, 4, 4);
            bt.speed = D(o.speed, 1.8f);
            bt.leash = o.range;
            bt.startNormal = normal;
            bt.startDirection = move;
            bt.clock.activeRect = CellRect(r, o.trigger, roomRect);
        }

        static void MakeWorm(Ctx c, Transform parent, RoomData r, ObjData o, Rect roomRect)
        {
            NewArt n = c.na;
            var go = new GameObject("Gusano_de_Roca");
            go.transform.SetParent(parent, false);
            go.transform.position = CellTL(r, o.x, o.y) + new Vector2(0.5f, -1f);
            SpriteRenderer sr = NewSpriteSized(c, go.transform, "Sprite", n.worm[0], new Vector3(0f, 1f, 0f), 11, 1f, 2f);
            var w = go.AddComponent<RockWorm>();
            w.spriteRenderer = sr;
            w.frames = n.worm;
            w.triggerHalfWidth = D(o.range, 2.2f);
            w.rumbleTime = D(o.warn, 0.45f);
            w.biteTime = D(o.hold, 1f);
            w.cooldown = D(o.interval, 1.5f);
            w.clock.activeRect = CellRect(r, o.trigger, roomRect);
        }

        static void MakeBatObject(Ctx c, Transform parent, RoomData r, ObjData o, Rect roomRect)
        {
            Vector2 center = CellTL(r, o.x, o.y) + new Vector2(0.5f, -0.5f);
            CaveBat bat = MakeBat(c, parent, center, o.practice);
            bat.attackFrames = c.na.batAttack;
            bat.clock.activeRect = CellRect(r, o.trigger, roomRect);
            if (o.practice) return;
            string p = (o.pattern ?? "hover").ToLowerInvariant();
            if (p == "patrol")
            {
                bat.pattern = CaveBat.BatPattern.Patrol;
                bat.patrolOffset = new Vector2(o.dx, -o.dy);
                if (o.path != null && o.path.Length >= 2)
                {
                    var pts = new List<Vector2>();
                    for (int i = 0; i + 1 < o.path.Length; i += 2)
                        pts.Add(CellTL(r, o.path[i], o.path[i + 1]) + new Vector2(0.5f, -0.5f));
                    bat.pathPoints = pts.ToArray();
                }
                bat.patrolSpeed = D(o.speed, 2.5f);
                bat.patrolPause = D(o.interval, 0.2f);
            }
            else if (p == "circle")
            {
                bat.pattern = CaveBat.BatPattern.Circle;
                bat.circleRadius = D(o.radius, 2f);
                bat.circleSpeed = D(o.speed, 1.4f);
                bat.circleStartAngle = o.angle;
            }
            else if (p == "swoop")
            {
                bat.pattern = CaveBat.BatPattern.Swoop;
                bat.detectRange = D(o.range, 6.5f);
                bat.coneAxis = DirVec(o.dir, Vector2.down);
                bat.coneHalfAngle = D(o.angle, 50f);
                bat.telegraphTime = D(o.warn, 0.35f);
                bat.diveSpeed = D(o.speed, 14f);
                bat.swoopCooldown = D(o.interval, 1.2f);
            }
        }

        static void MakeSlimeObject(Ctx c, Transform parent, RoomData r, ObjData o, Rect roomRect)
        {
            Vector2 floor = CellTL(r, o.x, o.y) + new Vector2(0.5f, -1f);
            CaveSlime slime = MakeSlime(c, parent, floor);
            slime.projectileFrames = c.na.projectile;
            slime.clock.activeRect = CellRect(r, o.trigger, roomRect);
            slime.startDirection = Is(o.dir, "left") ? -1 : 1;
            slime.startOffset = o.offset;
            string p = (o.pattern ?? "idle").ToLowerInvariant();
            if (p == "patrol")
            {
                slime.pattern = CaveSlime.SlimePattern.Patrol;
                slime.patrolSpeed = D(o.speed, 1.2f);
                slime.leash = o.range;
            }
            else if (p == "hopper")
            {
                slime.pattern = CaveSlime.SlimePattern.Hopper;
                slime.hopInterval = D(o.interval, 1.8f);
                slime.hopTelegraph = D(o.warn, 0.3f);
                slime.leash = o.range;
            }
            else if (p == "spitter")
            {
                slime.pattern = CaveSlime.SlimePattern.Spitter;
                slime.spitInterval = D(o.interval, 2.6f);
                slime.spitTelegraph = D(o.warn, 0.45f);
                slime.spitRange = D(o.range, 11f);
            }
        }
    }
}
#endif
