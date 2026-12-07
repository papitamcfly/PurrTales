#if UNITY_EDITOR
using System;
using System.Collections.Generic;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;
using Object = UnityEngine.Object;
using Random = System.Random;

namespace PurrTales.EditorTools
{
    /// <summary>
    /// Segunda parte del constructor del Nivel 3 (La Fortaleza):
    /// salas, entidades dinámicas (Cráneos, Orbes, Conductos, Quebradizas, Villano + BossGate, Hechicera,
    /// Gemas, Checkpoints, Meta), decoración gótica, sistemas, parallax de 4 capas y auditoría automática.
    /// </summary>
    public static partial class PurrTalesNivel3Builder
    {
        static Color ZoneColor(string zone)
        {
            switch (zone)
            {
                case "A": return ZoneAColor;
                case "B": return ZoneBColor;
                case "C": return ZoneCColor;
                default: return ZoneDColor;
            }
        }

        static Vector2 RoomEntryTile(Room r)
        {
            switch (r.entrySide)
            {
                case "L": return new Vector2(0f, r.entryVal - 1f);
                case "R": return new Vector2(r.w - 1f, r.entryVal - 1f);
                case "T": return new Vector2(r.entryVal, 0f);
                case "B": return new Vector2(r.entryVal, r.h - 1f);
                default: return new Vector2(0f, r.h - 2f);
            }
        }

        // ------------------------------------------------------------------ salas y entidades

        static void BuildRoomsAndEntities(Ctx c)
        {
            foreach (Room r in c.data.rooms)
            {
                Rect rect = RoomRect(r);
                var zoneGo = new GameObject("Sala_" + r.id + " " + r.name);
                zoneGo.layer = 2; // Ignore Raycast
                zoneGo.transform.SetParent(c.roomsRoot, false);
                var box = zoneGo.AddComponent<BoxCollider2D>();
                box.isTrigger = true;
                box.offset = rect.center;
                box.size = rect.size;

                var zone = zoneGo.AddComponent<RoomZone>();
                zone.roomId = r.id;
                zone.roomName = r.name;
                zone.zoneLetter = r.zone;
                zone.zoneName = r.zoneName;
                zone.kind = r.kind;
                zone.index = r.index;
                zone.bounds = rect;
                zone.ambientColor = ZoneColor(r.zone);
                r.zoneComp = zone;

                Transform roomEntities = Group(c.entities, "Sala_" + r.id);
                r.objects = roomEntities;

                bool isBossRoom = r.bossPhases != null && r.bossPhases.Count > 0;
                Vector2 entryTile = RoomEntryTile(r);
                Checkpoint closestEntryCp = null;
                float bestDistSq = float.MaxValue;
                var roomCheckpoints = new List<Checkpoint>();
                var roomSkulls = new List<FloatingSkull>();
                var roomOrbs = new List<DarkOrb>();
                var roomConduits = new List<EnergyConduit>();
                SorceressNPC roomSorceress = null;

                // 1) Plataformas quebradizas (D): agrupar tramos horizontales contiguos y enlazar en linked[].
                for (int row = 0; row < r.h; row++)
                {
                    int col = 0;
                    while (col < r.w)
                    {
                        if (r.Ch(col, row) != 'D') { col++; continue; }
                        int sCol = col;
                        while (col < r.w && r.Ch(col, row) == 'D') col++;
                        MakeCrumbleRun(c, roomEntities, r, row, sCol, col - sCol);
                    }
                }

                // 2) Entidades de tiles en rows[] (ignora O y E crudos para evitar duplicados con orbs[]/conduits[]).
                for (int row = 0; row < r.h; row++)
                {
                    for (int col = 0; col < r.w; col++)
                    {
                        char ch = r.Ch(col, row);
                        Vector2 floor = CellFloor(r, col, row);
                        Vector2 center = CellCenter(r, col, row);
                        switch (ch)
                        {
                            case '@':
                            case 'C':
                            {
                                Checkpoint cp = MakeCheckpoint(c, roomEntities, "Farol_" + r.id + "_" + col + "_" + row, floor, true);
                                roomCheckpoints.Add(cp);
                                float dSq = (new Vector2(col, row) - entryTile).sqrMagnitude;
                                if (dSq < bestDistSq) { bestDistSq = dSq; closestEntryCp = cp; }
                                if (ch == '@') c.start = cp;
                                break;
                            }
                            case 'K':
                            {
                                float skullRespawn = isBossRoom ? 3.0f : 0f;
                                roomSkulls.Add(MakeSkull(c, roomEntities, "Craneo_" + r.id + "_" + col + "_" + row, center, skullRespawn));
                                break;
                            }
                            case 'G':
                            {
                                c.gems++;
                                MakeGem(c, roomEntities, center, "N3-" + r.id);
                                break;
                            }
                            case 'H':
                            {
                                // La Hechicera solo aparece al final (Sala 20), libre y de pie sobre el piso.
                                if (isBossRoom) break;
                                roomSorceress = MakeSorceress(c, roomEntities, "Hechicera", floor + new Vector2(0f, 1f), false);
                                break;
                            }
                            case 'M':
                            {
                                MakeGoal(c, roomEntities, floor);
                                break;
                            }
                        }
                    }
                }

                // Si la sala no tiene farol explícito (Sala 20), agregar punto de entrada discreto para permitir warp y respawn.
                if (closestEntryCp == null)
                {
                    int ec = Mathf.Clamp(r.entrySide == "L" ? 2 : (r.entrySide == "R" ? r.w - 3 : r.entryVal), 1, r.w - 2);
                    int er = Mathf.Clamp(r.entrySide == "L" || r.entrySide == "R" ? r.entryVal - 1 : r.h - 2, 1, r.h - 2);
                    closestEntryCp = MakeCheckpoint(c, roomEntities, "Entrada_" + r.id, CellFloor(r, ec, er), false);
                }

                zone.entryCheckpoint = closestEntryCp;
                if (roomCheckpoints.Count > 1)
                {
                    foreach (Checkpoint cp in roomCheckpoints)
                        if (cp != closestEntryCp && cp.activeGlow != null)
                            cp.activeGlow.transform.localScale = Vector3.one * 4.2f;
                }

                // 3) Orbes Oscuros exclusivamente desde room.orbs[]
                for (int i = 0; i < r.orbs.Count; i++)
                    roomOrbs.Add(MakeDarkOrb(c, roomEntities, "Orbe_" + r.id + "_" + (i + 1), r, r.orbs[i], rect));

                // 4) Conductos de Energía exclusivamente desde room.conduits[]
                for (int i = 0; i < r.conduits.Count; i++)
                    roomConduits.Add(MakeEnergyConduit(c, roomEntities, "Conducto_" + r.id + "_" + (i + 1), r, r.conduits[i], rect));

                // 5) Jefe Final (VillainBoss + BossGate) en Sala 19
                if (isBossRoom)
                {
                    BossGate gate = MakeBossGate(c, roomEntities, r);
                    MakeVillainBoss(c, roomEntities, r, rect, gate, roomOrbs, roomConduits, roomSkulls);
                }

                // 6) Final del juego en la sala de la Hechicera (Sala 20): conjuro, el gato se vuelve hechicero y FIN
                if (!isBossRoom && roomSorceress != null)
                    MakeEnding(c, roomEntities, rect, roomSorceress);
            }

            if (c.start == null && c.data.rooms.Count > 0)
                c.start = c.data.rooms[0].zoneComp.entryCheckpoint;
            if (c.start == null)
                throw new Exception("El Nivel 3 no tiene punto de inicio (@) ni checkpoints (C).");
        }

        // ------------------------------------------------------------------ fábricas de piezas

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

        static Checkpoint MakeCheckpoint(Ctx c, Transform parent, string name, Vector2 floor, bool visibleLantern)
        {
            var go = new GameObject(name);
            go.layer = 2;
            go.transform.SetParent(parent, false);
            go.transform.position = floor;
            var col = go.AddComponent<BoxCollider2D>();
            col.isTrigger = true;
            col.size = new Vector2(1.2f, 2.5f);
            col.offset = new Vector2(0f, 1.25f);

            var cp = go.AddComponent<Checkpoint>();
            cp.respawnOffset = new Vector2(0f, 0.5f);

            if (visibleLantern)
            {
                SpriteRenderer vis = NewSprite(c, go.transform, "Farol", c.art.lantern[0], new Vector3(0f, 1f, 0f), 4);
                SpriteRenderer glow = NewGlow(c, go.transform, new Vector3(0f, 1.5f, 0f), ArcaneGlow, new Vector2(3f, 3f), 0.38f, 2.2f);
                glow.enabled = false;
                cp.animRenderer = vis;
                cp.idleFrames = Range(c.art.lantern, 0, 3);
                cp.activeFrames = Range(c.art.lantern, 4, 9);
                cp.frameDuration = 0.12f;
                cp.activeGlow = glow;
            }
            return cp;
        }

        static void MakeCrumbleRun(Ctx c, Transform parent, Room r, int row, int startCol, int count)
        {
            var list = new List<CrumblingPlatform>(count);
            for (int i = 0; i < count; i++)
            {
                Vector2 center = CellCenter(r, startCol + i, row);
                var go = new GameObject("Plataforma_Quebradiza_" + r.id + "_" + (startCol + i) + "_" + row);
                go.layer = c.ground;
                go.transform.SetParent(parent, false);
                go.transform.position = center;

                var box = go.AddComponent<BoxCollider2D>();
                box.size = Vector2.one;

                SpriteRenderer sr = NewSprite(c, go.transform, "Sprite", c.art.crumble[0], Vector3.zero, 2);
                var cp = go.AddComponent<CrumblingPlatform>();
                cp.spriteRenderer = sr;
                cp.frames = c.art.crumble;
                cp.crackTime = 0.50f;
                cp.breakTime = 0.25f;
                cp.respawnTime = 2.50f;
                cp.oneWay = false;
                list.Add(cp);
            }
            if (list.Count > 1)
            {
                CrumblingPlatform[] arr = list.ToArray();
                for (int i = 0; i < arr.Length; i++) arr[i].linked = arr;
            }
        }

        static FloatingSkull MakeSkull(Ctx c, Transform parent, string name, Vector2 center, float respawnAfterSeconds)
        {
            var go = new GameObject(name);
            go.layer = 2; // Ignore Raycast (no bloquea rayos de portales)
            go.transform.SetParent(parent, false);
            go.transform.position = center;

            var col = go.AddComponent<CircleCollider2D>();
            col.isTrigger = true;
            col.radius = 0.50f;

            SpriteRenderer sr = NewSprite(c, go.transform, "Sprite", c.art.skull[0], Vector3.zero, 11);
            SpriteRenderer glow = NewGlow(c, go.transform, Vector3.zero, ArcaneGlow, new Vector2(1.7f, 1.7f), 0.26f, 2.8f);

            var skull = go.AddComponent<FloatingSkull>();
            skull.spriteRenderer = sr;
            skull.patrolFrames = Range(c.art.skull, 0, 3);
            skull.attackFrames = Range(c.art.skull, 4, 6);
            skull.defeatFrames = Range(c.art.skull, 7, 10);
            skull.glow = glow;
            skull.respawnAfterSeconds = respawnAfterSeconds;
            return skull;
        }

        static DarkOrb MakeDarkOrb(Ctx c, Transform parent, string name, Room r, OrbSpec spec, Rect roomRect)
        {
            Vector2 pA = CellCenter(r, spec.c0, spec.r0);
            Vector2 pB = CellCenter(r, spec.c1, spec.r1);

            var go = new GameObject(name);
            go.layer = 2; // Ignore Raycast
            go.transform.SetParent(parent, false);
            go.transform.position = pA;

            var col = go.AddComponent<CircleCollider2D>();
            col.isTrigger = true;
            col.radius = 0.36f;

            SpriteRenderer sr = NewSprite(c, go.transform, "Sprite", c.art.orb[0], Vector3.zero, 12);
            SpriteRenderer glow = NewGlow(c, go.transform, Vector3.zero, ArcaneGlow, new Vector2(1.9f, 1.9f), 0.36f, 3.6f);

            var orb = go.AddComponent<DarkOrb>();
            orb.spriteRenderer = sr;
            orb.frames = c.art.orb;
            orb.glow = glow;
            orb.pointA = pA;
            orb.pointB = pB;
            orb.speed = spec.speed;
            orb.initialPhase = spec.phase;
            orb.clock.activeRect = roomRect;
            return orb;
        }

        static EnergyConduit MakeEnergyConduit(Ctx c, Transform parent, string name, Room r, ConduitSpec spec, Rect roomRect)
        {
            int minC = int.MaxValue, maxC = int.MinValue, minR = int.MaxValue, maxR = int.MinValue;
            foreach (Vector2Int cell in spec.cells)
            {
                if (cell.x < minC) minC = cell.x;
                if (cell.x > maxC) maxC = cell.x;
                if (cell.y < minR) minR = cell.y;
                if (cell.y > maxR) maxR = cell.y;
            }
            bool vertical = (maxR - minR) > (maxC - minC);
            int span = vertical ? (maxR - minR + 1) : (maxC - minC + 1);
            Vector2 center = new Vector2(
                r.ox + (minC + maxC + 1) * 0.5f,
                r.top - (minR + maxR + 1) * 0.5f);

            var go = new GameObject(name);
            go.layer = 2; // Ignore Raycast
            go.transform.SetParent(parent, false);
            go.transform.position = center;

            var col = go.AddComponent<BoxCollider2D>();
            col.isTrigger = true;
            col.size = vertical ? new Vector2(0.76f, span - 0.24f) : new Vector2(span - 0.24f, 0.76f);

            SpriteRenderer sr = NewSprite(c, go.transform, "Sprite", c.art.conduit[0], Vector3.zero, 10);
            sr.transform.localScale = new Vector3(span / 3f, 1f, 1f);
            if (vertical) sr.transform.localRotation = Quaternion.Euler(0f, 0f, 90f);

            Vector2 glowScale = vertical ? new Vector2(1.4f, span * 1.15f) : new Vector2(span * 1.15f, 1.4f);
            SpriteRenderer glow = NewGlow(c, go.transform, Vector3.zero, ArcaneGlow, glowScale, 0.45f, 6f);
            glow.sortingOrder = 9;

            var cond = go.AddComponent<EnergyConduit>();
            cond.spriteRenderer = sr;
            cond.frames = c.art.conduit;
            cond.glow = glow;
            cond.onSeconds = spec.onSeconds;
            cond.offSeconds = spec.offSeconds;
            cond.initialPhase = spec.phase;
            cond.vertical = vertical;
            cond.clock.activeRect = roomRect;
            return cond;
        }

        static BossGate MakeBossGate(Ctx c, Transform parent, Room r)
        {
            // Bloquea la salida derecha de Sala 19 (col = r.w - 1, filas 15..18 sobre el piso r.exitVal = 19).
            int col = r.w - 1;
            int topRow = r.exitVal - 1;
            while (topRow > 0 && "#WP".IndexOf(r.Ch(col, topRow - 1)) < 0) topRow--;
            int botRow = r.exitVal - 1;
            int span = Mathf.Max(1, botRow - topRow + 1);

            Vector2 center = new Vector2(
                r.ox + col + 0.5f,
                r.top - (topRow + botRow + 1) * 0.5f);

            var go = new GameObject("BossGate_Salon_Trono");
            go.layer = c.ground; // Sólida (Ground), sin PortalSurface ni Wall
            go.transform.SetParent(parent, false);
            go.transform.position = center;

            var box = go.AddComponent<BoxCollider2D>();
            box.isTrigger = false;
            box.size = new Vector2(0.85f, span);

            SpriteRenderer sr = NewSprite(c, go.transform, "Barrera", c.art.conduit[0], Vector3.zero, 13);
            sr.transform.localRotation = Quaternion.Euler(0f, 0f, 90f);
            sr.transform.localScale = new Vector3(span / 3f, 0.9f, 1f);

            SpriteRenderer glow = NewGlow(c, go.transform, Vector3.zero, CrimsonGlow, new Vector2(1.8f, span * 1.15f), 0.45f, 4f);
            glow.sortingOrder = 12;

            var gate = go.AddComponent<BossGate>();
            gate.barrierRenderer = sr;
            gate.barrierFrames = c.art.conduit;
            gate.glow = glow;
            return gate;
        }

        static VillainBoss MakeVillainBoss(Ctx c, Transform parent, Room r, Rect roomRect, BossGate gate,
            List<DarkOrb> orbs, List<EnergyConduit> conduits, List<FloatingSkull> skulls)
        {
            var positions = new Vector2[r.bossPhases.Count];
            for (int i = 0; i < r.bossPhases.Count; i++)
                positions[i] = CellCenter(r, r.bossPhases[i].x, r.bossPhases[i].y);

            var go = new GameObject("Jefe_Villano");
            go.layer = 2; // Ignore Raycast
            go.transform.SetParent(parent, false);
            go.transform.position = positions.Length > 0 ? (Vector3)positions[0] : (Vector3)roomRect.center;

            var col = go.AddComponent<CircleCollider2D>();
            col.isTrigger = true;
            col.radius = 0.95f;

            SpriteRenderer sr = NewSprite(c, go.transform, "Sprite", c.art.villain[0], Vector3.zero, 14);
            SpriteRenderer glow = NewGlow(c, go.transform, Vector3.zero, CrimsonGlow, new Vector2(3.6f, 3.6f), 0.34f, 2.5f);
            glow.sortingOrder = 13;
            // El brillo lo controla el Villano según la fase (sin pulso automático que lo pise).
            var gp = glow.GetComponent<GlowPulse>();
            if (gp != null) Object.DestroyImmediate(gp);
            SpriteRenderer shield = NewSprite(c, go.transform, "Escudo", c.art.shield[0], Vector3.zero, 15);
            shield.transform.localScale = new Vector3(1.3f, 1.3f, 1f);

            var boss = go.AddComponent<VillainBoss>();
            boss.spriteRenderer = sr;
            boss.idleFrames = Range(c.art.villain, 0, 5);
            boss.castFrames = Range(c.art.villain, 6, 11);
            boss.damageFrames = Range(c.art.villain, 12, 14);
            boss.defeatFrames = Range(c.art.villain, 15, 20);
            boss.trueIdleFrames = Range(c.art.trueForm, 0, 3);
            boss.trueCastFrames = Range(c.art.trueForm, 4, 7);
            boss.trueHurtFrames = Range(c.art.trueForm, 8, 9);
            boss.trueStunFrames = Range(c.art.trueForm, 10, 13);
            boss.trueDefeatFrames = Range(c.art.trueForm, 14, 19);
            boss.hostileSpellFrames = Range(c.art.spells, 0, 3);
            boss.returnedSpellFrames = Range(c.art.spells, 4, 7);
            boss.meteorFrames = Range(c.art.spells, 8, 11);
            boss.waveFrames = Range(c.art.spells, 12, 15);
            boss.burstFrames = Range(c.art.spells, 16, 19);
            boss.shieldFrames = Range(c.art.shield, 0, 3);
            boss.shieldBreakFrames = Range(c.art.shield, 4, 7);
            boss.glowSprite = c.art.glow;
            boss.glow = glow;
            boss.shieldRenderer = shield;
            boss.sealRenderers = new SpriteRenderer[0];
            boss.phasePositions = positions;
            boss.arenaBounds = roomRect;
            boss.floorY = r.top - r.exitVal;           // piso de la arena (fila de la salida)
            boss.ceilingY = r.top - 3f;                // bajo la bóveda (techo de 2 filas)
            boss.startX = roomRect.xMin + 7f;
            boss.bossGate = gate;
            boss.arenaOrbs = orbs.ToArray();
            boss.arenaConduits = conduits.ToArray();
            boss.arenaSkulls = skulls.ToArray();
            return boss;
        }

        static void MakeEnding(Ctx c, Transform parent, Rect roomRect, SorceressNPC sorceress)
        {
            var go = new GameObject("Final_Hechicero");
            go.transform.SetParent(parent, false);
            go.transform.position = sorceress.transform.position;
            var end = go.AddComponent<EndingSequence>();
            end.sorceress = sorceress;
            end.goal = c.goal;
            end.sorcererSheet = c.art.sorcerer;
            end.glowSprite = c.art.glow;
            end.spriteMaterial = c.art.mat;
            end.roomRect = roomRect;
            end.levelNumber = 3;
        }

        static SorceressNPC MakeSorceress(Ctx c, Transform parent, string name, Vector2 pos, bool captive)
        {
            var go = new GameObject(name);
            go.layer = 2;
            go.transform.SetParent(parent, false);
            go.transform.position = pos;

            SpriteRenderer sr = NewSprite(c, go.transform, "Sprite", c.art.sorceress[captive ? 0 : 6], Vector3.zero, 12);
            Color glowCol = captive ? ArcaneGlow : GoldGlow;
            SpriteRenderer glow = NewGlow(c, go.transform, Vector3.zero, glowCol, new Vector2(3.2f, 3.2f), captive ? 0.36f : 0.48f, 2f);
            glow.sortingOrder = 11;

            var npc = go.AddComponent<SorceressNPC>();
            npc.spriteRenderer = sr;
            npc.captiveFrames = Range(c.art.sorceress, 0, 5);
            npc.helpCelebrateFrames = Range(c.art.sorceress, 6, 9);
            npc.glow = glow;
            npc.captive = captive;
            return npc;
        }

        static void MakeGem(Ctx c, Transform parent, Vector2 center, string id)
        {
            var go = new GameObject("Gema_" + id);
            go.layer = 2;
            go.transform.SetParent(parent, false);
            go.transform.position = center;

            var col = go.AddComponent<CircleCollider2D>();
            col.isTrigger = true;
            col.radius = 0.42f;

            SpriteRenderer sr = NewSprite(c, go.transform, "Sprite", c.art.gem[0], Vector3.zero, 12);
            var gem = go.AddComponent<GemPickup>();
            gem.gemId = id;
            gem.spriteRenderer = sr;
            gem.frames = c.art.gem;
            gem.glow = NewGlow(c, go.transform, Vector3.zero, PinkGlow, new Vector2(1.9f, 1.9f), 0.42f, 3f);
        }

        static void MakeGoal(Ctx c, Transform parent, Vector2 floor)
        {
            var root = new GameObject("Meta_Rescate_Hechicera");
            root.transform.SetParent(parent, false);
            root.transform.position = floor;

            NewSprite(c, root.transform, "Altar", c.art.altar, new Vector3(0f, 0.5f, 0f), 4);

            var heart = new GameObject("Corazon_Final");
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
            col.radius = 1.2f;

            c.goal = heart.AddComponent<LevelGoal>();
            c.goal.levelNumber = 3;
            c.goal.returnToMapOnComplete = true;
            c.goal.returnDelay = 4.5f;

            NewGlow(c, heart.transform, Vector3.zero, GoldGlow, new Vector2(6.5f, 6.5f), 0.38f, 1.4f);
            NewGlow(c, root.transform, new Vector3(0f, 0.6f, 0f), PinkGlow, new Vector2(4.5f, 2.2f), 0.28f, 1.1f);
        }

        // ------------------------------------------------------------------ decoración y halos

        static void BuildDecor(Ctx c)
        {
            Art a = c.art;
            foreach (Room r in c.data.rooms)
            {
                var rnd = new Random(3000 + r.index * 37);
                Transform roomFx = Group(c.fx, "Sala_" + r.id);

                for (int row = 2; row < r.h - 1; row++)
                {
                    for (int col = 1; col < r.w - 1; col++)
                    {
                        char ch = r.Ch(col, row);
                        if (ch != '.') continue;
                        Vector2Int p = Cell(r, col, row);
                        var pos = new Vector3Int(p.x, p.y, 0);
                        char below = At(c, new Vector2Int(p.x, p.y - 1));
                        char above = At(c, new Vector2Int(p.x, p.y + 1));

                        // Brasero arcano o escombro sobre suelo de obsidiana despejado.
                        if (below == '#' && r.Ch(col - 1, row) == '.' && r.Ch(col + 1, row) == '.')
                        {
                            double roll = rnd.NextDouble();
                            if (roll < 0.06)
                            {
                                c.decorBack.SetTile(pos, a.brazier);
                                NewGlow(c, roomFx, new Vector3(p.x + 0.5f, p.y + 0.7f, 0f), ArcaneGlow, new Vector2(2.2f, 2.2f), 0.22f, 2.5f);
                            }
                            else if (roll < 0.14)
                            {
                                c.decorBack.SetTile(pos, a.rubble);
                            }
                        }
                        // Ventanal gótico en pared despejada (2 tiles de alto).
                        else if (below == '.' && above == '.' && row >= 4 && row <= r.h - 5 && col % 9 == 4 && rnd.NextDouble() < 0.35)
                        {
                            c.decorBack.SetTile(pos, a.winBot);
                            c.decorBack.SetTile(new Vector3Int(p.x, p.y + 1, 0), a.winTop);
                            NewGlow(c, roomFx, new Vector3(p.x + 0.5f, p.y + 1f, 0f), ArcaneGlow, new Vector2(2.4f, 3.2f), 0.14f, 1.2f);
                        }
                    }
                }

                // Halos sobre la lava arcana (~) y los tramos de pinchos.
                for (int row = 0; row < r.h; row++)
                {
                    int col = 0;
                    while (col < r.w)
                    {
                        char ch = r.Ch(col, row);
                        bool topLava = ch == '~' && (row == 0 || r.Ch(col, row - 1) != '~');
                        if (!topLava) { col++; continue; }
                        int start = col;
                        while (col < r.w && r.Ch(col, row) == '~' && (row == 0 || r.Ch(col, row - 1) != '~')) col++;
                        int len = col - start;
                        Vector2Int a0 = Cell(r, start, row);
                        NewGlow(c, roomFx, new Vector3(a0.x + len * 0.5f, a0.y + 0.95f, 0f),
                            LavaGlow, new Vector2(len * 1.15f + 1.2f, 2.0f), 0.22f, 1.4f).sortingOrder = 16;
                    }
                }
            }
        }

        // ------------------------------------------------------------------ sistemas, jugador, cámara, fondo y HUD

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

            // ---- Jugador
            Vector3 spawn = c.start.RespawnPosition;
            playerGo.transform.position = spawn;
            var death = playerGo.GetComponent<PlayerDeathHandler>();
            var dash = playerGo.GetComponent<PlayerDash>();
            var movement = playerGo.GetComponent<PlayerMovement>();
            var gun = playerGo.GetComponent<PortalGun>();
            var rb = playerGo.GetComponent<Rigidbody2D>();

            if (death != null)
            {
                death.killY = c.minBottom - 6f;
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
                gun.unlocked = c.data.portalGunUnlockedAtStart;
            }
            if (rb != null) rb.position = spawn;

            // ---- Cámara por salas + Vista Táctica ampliada (salas de hasta 60x38 tiles)
            var cam = camGo.GetComponent<Camera>();
            cam.orthographic = true;
            cam.orthographicSize = OrthoSize;
            cam.clearFlags = CameraClearFlags.SolidColor;
            cam.backgroundColor = new Color(0.055f, 0.018f, 0.095f, 1f);
            foreach (CameraFollow f in camGo.GetComponents<CameraFollow>()) Object.DestroyImmediate(f);

            var roomCam = GetOrAdd<RoomCamera>(camGo);
            roomCam.target = playerGo.transform;
            roomCam.targetBody = rb;
            roomCam.tacticalEnabled = true;
            roomCam.tacticalMaxSize = TacticalMaxSize;
            camGo.transform.position = new Vector3(spawn.x, spawn.y, -10f);
            if (gun != null) gun.aimCamera = cam;

            // ---- Fondo parallax de 4 capas de la Fortaleza
            BuildBackground(c, camGo.transform);

            // ---- Motas de luz
            var motesGo = new GameObject("Motas_de_Luz");
            var motes = motesGo.AddComponent<AmbientMotes>();
            motes.viewCamera = cam;
            motes.frames = c.art.mote;
            motes.material = c.art.mat;
            motes.tint = ZoneAColor;

            // ---- HUD y Director
            var hud = GetOrAdd<LevelHUD>(systems);
            hud.font = c.art.font;
            hud.gemIcon = c.art.gem[0];
            hud.player = death;
            hud.goal = c.goal;

            var director = GetOrAdd<LevelDirector>(systems);
            director.levelNumber = 3;
            director.totalGems = c.gems;
            director.rooms = c.data.rooms.Select(r => r.zoneComp).OrderBy(z => z.index).ToArray();
            director.player = death;
            director.playerDash = dash;
            director.portalGun = gun;
            director.roomCamera = roomCam;
            director.hud = hud;
            director.motes = motes;
            director.portalGunUnlockedAtStart = c.data.portalGunUnlockedAtStart;
        }

        static void BuildBackground(Ctx c, Transform cam)
        {
            var root = new GameObject("Fondo_Parallax_Fortaleza");
            var pb = root.AddComponent<ParallaxBackground>();
            pb.cameraTransform = cam;
            const float scale = 1.25f;
            float width = c.art.bg1.rect.width / c.art.bg1.pixelsPerUnit * scale;
            pb.layers = new[]
            {
                BgLayer(c, root.transform, "Capa1_Salon_Lejano", new[] { c.art.bg1 }, -100, 0.04f, width, scale),
                BgLayer(c, root.transform, "Capa2_Columnas", new[] { c.art.bg2 }, -90, 0.12f, width, scale),
                BgLayer(c, root.transform, "Capa3_Cadenas_Estandartes", new[] { c.art.bg3 }, -80, 0.25f, width, scale),
                BgLayer(c, root.transform, "Capa4_Particulas", c.art.bg4, -70, 0.42f, width, scale)
            };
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
            return new ParallaxBackground.Layer { root = layerGo.transform, factorX = factor, width = width };
        }

        // ------------------------------------------------------------------ auditoría obligatoria

        [MenuItem("Purr-tales/Auditar Nivel 3 (Fortaleza)", false, 42)]
        public static bool AuditBuiltScene()
        {
            Scene scene = EditorSceneManager.OpenScene(ScenePath, OpenSceneMode.Single);
            var errors = new List<string>();

            var zones = Object.FindObjectsByType<RoomZone>(FindObjectsSortMode.None).OrderBy(z => z.index).ToArray();
            if (zones.Length != 20) errors.Add("Se esperaban 20 RoomZone, encontradas: " + zones.Length);

            // Sin traslapes de RoomZone (interior estricto)
            for (int i = 0; i < zones.Length; i++)
            {
                if (zones[i].entryCheckpoint == null)
                    errors.Add("Sala " + zones[i].roomId + " no tiene entryCheckpoint.");
                for (int j = i + 1; j < zones.Length; j++)
                {
                    Rect a = zones[i].bounds, b = zones[j].bounds;
                    bool overlap = a.xMin < b.xMax && a.xMax > b.xMin && a.yMin < b.yMax && a.yMax > b.yMin;
                    if (overlap) errors.Add("Traslape entre Sala " + zones[i].roomId + " y Sala " + zones[j].roomId);
                }
            }

            var gems = Object.FindObjectsByType<GemPickup>(FindObjectsSortMode.None);
            if (gems.Length != 10) errors.Add("Se esperaban 10 GemPickup, encontrados: " + gems.Length);

            var director = Object.FindFirstObjectByType<LevelDirector>();
            if (director == null) errors.Add("Falta LevelDirector.");
            else
            {
                if (director.levelNumber != 3) errors.Add("LevelDirector.levelNumber != 3 (" + director.levelNumber + ")");
                if (director.totalGems != 10) errors.Add("LevelDirector.totalGems != 10 (" + director.totalGems + ")");
                if (!director.portalGunUnlockedAtStart) errors.Add("LevelDirector.portalGunUnlockedAtStart debe ser true.");
            }

            var roomCam = Object.FindFirstObjectByType<RoomCamera>();
            if (roomCam == null || !roomCam.tacticalEnabled || roomCam.tacticalMaxSize < 20f)
                errors.Add("RoomCamera debe tener tacticalEnabled=true y tacticalMaxSize>=20.");

            var boss = Object.FindFirstObjectByType<VillainBoss>();
            var gate = Object.FindFirstObjectByType<BossGate>();
            if (boss == null) errors.Add("Falta VillainBoss en Sala 19.");
            else
            {
                if (boss.phasePositions == null || boss.phasePositions.Length < 3)
                    errors.Add("VillainBoss debe tener al menos 3 puntos (phasePositions).");
                if (boss.bossGate == null || boss.bossGate != gate)
                    errors.Add("VillainBoss no está enlazado a BossGate.");
                if (boss.trueIdleFrames == null || boss.trueIdleFrames.Length < 4 || boss.hostileSpellFrames == null || boss.hostileSpellFrames.Length < 4)
                    errors.Add("VillainBoss sin arte de Forma Verdadera o de hechizos.");
                if (boss.shieldRenderer == null) errors.Add("VillainBoss sin escudo.");
                if (boss.arenaSkulls == null || boss.arenaSkulls.Length < 1)
                    errors.Add("VillainBoss debe referenciar los cráneos de la arena.");
            }
            if (gate == null) errors.Add("Falta BossGate en Sala 19.");

            var sorceresses = Object.FindObjectsByType<SorceressNPC>(FindObjectsSortMode.None);
            if (sorceresses.Length != 1 || sorceresses[0].captive)
                errors.Add("Se esperaba 1 Hechicera libre (solo en la Sala 20); halladas: " + sorceresses.Length);

            var ending = Object.FindFirstObjectByType<EndingSequence>();
            if (ending == null || ending.sorceress == null || ending.sorcererSheet == null || ending.sorcererSheet.Length < 14)
                errors.Add("Falta el final (EndingSequence con la Hechicera y Hechicero.png) en la Sala 20.");

            var goal = Object.FindFirstObjectByType<LevelGoal>();
            if (goal == null || goal.levelNumber != 3)
                errors.Add("LevelGoal debe existir en Sala 20 con levelNumber=3.");

            var skulls = Object.FindObjectsByType<FloatingSkull>(FindObjectsSortMode.None);
            var orbs = Object.FindObjectsByType<DarkOrb>(FindObjectsSortMode.None);
            var conduits = Object.FindObjectsByType<EnergyConduit>(FindObjectsSortMode.None);
            var crumbles = Object.FindObjectsByType<CrumblingPlatform>(FindObjectsSortMode.None);

            string[] requiredScenes =
            {
                Root + "/Scenes/MenuPrincipal.unity",
                Root + "/Scenes/Mapa.unity",
                Root + "/Scenes/PurrTales_Prueba.unity",
                Root + "/Scenes/Nivel1_Grutas.unity",
                Root + "/Scenes/Nivel2_Torre.unity",
                ScenePath
            };
            var buildPaths = EditorBuildSettings.scenes.Where(s => s.enabled).Select(s => s.path).ToList();
            foreach (string sp in requiredScenes)
            {
                if (!System.IO.File.Exists(sp)) errors.Add("Falta escena en disco: " + sp);
                if (!buildPaths.Contains(sp)) errors.Add("Falta escena habilitada en EditorBuildSettings: " + sp);
            }
            bool inBuild = buildPaths.Contains(ScenePath);

            string summary = string.Format(
                "[PurrTales] Auditoría Nivel 3 ({0}): RoomZones={1}, Gems={2}, Skulls={3}, Orbs={4}, Conduits={5}, Crumbles={6}, Boss={7}, Gate={8}, Sorceress={9}, GoalLvl={10}, InBuild={11}",
                scene.name, zones.Length, gems.Length, skulls.Length, orbs.Length, conduits.Length, crumbles.Length,
                boss != null ? boss.phasePositions.Length + "f" : "NO", gate != null ? "OK" : "NO",
                sorceresses.Length, goal != null ? goal.levelNumber.ToString() : "NO", inBuild);
            Debug.Log(summary);

            foreach (string err in errors) Debug.LogError("[PurrTales] Auditoría Nivel 3 ERROR: " + err);
            return errors.Count == 0;
        }
    }
}
#endif
