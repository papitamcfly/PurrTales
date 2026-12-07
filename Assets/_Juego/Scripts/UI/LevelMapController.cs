using System;
using System.Collections.Generic;
using UnityEngine;

namespace PurrTales
{
    [Serializable]
    public class MapNode
    {
        public string id;
        [Tooltip("0 = Inicio (no es nivel).")]
        public int levelNumber;
        [Tooltip("Posición en píxeles del mapa (origen arriba-izquierda).")]
        public Vector2 pixel;
        public SpriteRenderer renderer;
    }

    [Serializable]
    public class MapPath
    {
        public int fromNode;
        public int toNode;
        [Tooltip("Waypoints en píxeles del mapa, desde fromNode hasta toNode.")]
        public Vector2[] waypoints;
        public SpriteRenderer[] dots;
    }

    /// <summary>
    /// Mapa de la montaña (vista isométrica): el gato camina por los caminos entre nodos.
    /// Izquierda/abajo = nodo anterior, derecha/arriba = siguiente, Enter = jugar, Esc = menú principal.
    /// También se puede hacer clic en un nodo para caminar hasta él (y clic otra vez para entrar).
    /// </summary>
    public class LevelMapController : MonoBehaviour
    {
        // Estados de nodo dentro de cada cuadro de UI_Mapa_Nodos (4 por cuadro).
        public const int NodeLocked = 0, NodeAvailable = 1, NodeCompleted = 2, NodeStart = 3;
        // Animaciones de UI_Mapa_Gato.
        enum CatAnim { Abajo = 0, Arriba = 1, Lado = 2, Idle = 3 }

        [Header("Mapa")]
        public Vector2 mapSizePx = new Vector2(320f, 180f);
        public float pixelsPerUnit = 16f;
        public MapNode[] nodes;
        public MapPath[] paths;
        public Camera mapCamera;

        [Header("Nodos (UI_Mapa_Nodos: cuadro * 4 + estado)")]
        public Sprite[] nodeSprites;
        public float nodeFrameDuration = 0.15f;
        [Tooltip("Radio en píxeles para hacer clic en un nodo.")]
        public float nodeClickRadiusPx = 10f;

        [Header("Camino (UI_Mapa_Puntos_Camino)")]
        public Sprite dotUnlocked;
        public Sprite dotLocked;

        [Header("Gato (UI_Mapa_Gato)")]
        public SpriteRenderer cat;
        public Sprite[] catSprites;
        public float catFrameDuration = 0.16f;
        public float catSpeedPx = 60f;

        [Header("Panel de información")]
        public PixelText titleText;
        public PixelText nameText;
        public PixelText statusText;
        public PixelText statLine1;
        public PixelText statLine2;
        public SpriteRenderer badge;
        [Tooltip("UI_Insignias_Niveles: 0-2 desbloqueadas, 3-5 bloqueadas.")]
        public Sprite[] badgeSprites;
        public GameObject badgeGroup;

        [Header("Colores")]
        public Color lockedColor = new Color(0.64f, 0.61f, 0.71f);
        public Color availableColor = new Color(0.95f, 0.77f, 0.24f);
        public Color completedColor = new Color(0.18f, 0.83f, 0.84f);
        public Color soonColor = new Color(0.82f, 0.55f, 0.95f);

        int currentNode;
        int targetNode = -1;
        readonly List<Vector2> route = new List<Vector2>();
        int routeIndex;
        readonly Queue<int> pendingNodes = new Queue<int>();

        CatAnim catAnim = CatAnim.Idle;
        bool catFlip;
        float catTimer;
        int catFrame;
        float nodeTimer;
        int nodeFrame;

        bool IsMoving { get { return targetNode >= 0; } }

        void Start()
        {
            if (mapCamera == null) mapCamera = Camera.main;
            if (nodes == null || nodes.Length == 0) return;

            currentNode = Mathf.Clamp(GameProgress.LastMapNode, 0, nodes.Length - 1);
            while (currentNode > 0 && !IsNodeUnlocked(currentNode)) currentNode--;

            if (cat != null) cat.transform.position = PxToWorld(nodes[currentNode].pixel, cat.transform.position.z);
            RefreshNodes();
            RefreshPaths();
            RefreshPanel();
            SetCatAnim(CatAnim.Idle, false);
        }

        void Update()
        {
            AnimateNodes();
            AnimateCat();

            if (IsMoving)
            {
                StepAlongRoute();
                return;
            }
            if (SceneFlow.IsTransitioning) return;

            Vector2Int nav = MenuInput.Navigate;
            int dir = 0;
            if (nav.x > 0 || nav.y > 0) dir = 1;
            else if (nav.x < 0 || nav.y < 0) dir = -1;
            if (dir != 0)
            {
                TryWalkTo(currentNode + dir);
                return;
            }

            if (MenuInput.PointerClicked && mapCamera != null)
            {
                int clicked = NodeAtPointer();
                if (clicked >= 0)
                {
                    if (clicked == currentNode) EnterCurrent();
                    else WalkToNode(clicked);
                    return;
                }
            }

            if (MenuInput.Submit) EnterCurrent();
            else if (MenuInput.Back)
            {
                GameAudio.Play("ui_back");
                SceneFlow.ReturnToMainMenu();
            }
        }

        // ------------------------------------------------------------ Estado

        bool IsNodeUnlocked(int index)
        {
            if (index < 0 || index >= nodes.Length) return false;
            int level = nodes[index].levelNumber;
            return level <= 0 || GameProgress.IsUnlocked(level);
        }

        int NodeState(int index)
        {
            int level = nodes[index].levelNumber;
            if (level <= 0) return NodeStart;
            if (!GameProgress.IsUnlocked(level)) return NodeLocked;
            return GameProgress.IsCompleted(level) ? NodeCompleted : NodeAvailable;
        }

        void RefreshNodes()
        {
            if (nodeSprites == null || nodeSprites.Length < 4) return;
            int frames = nodeSprites.Length / 4;
            int f = frames > 0 ? nodeFrame % frames : 0;
            for (int i = 0; i < nodes.Length; i++)
            {
                if (nodes[i].renderer == null) continue;
                nodes[i].renderer.sprite = nodeSprites[f * 4 + NodeState(i)];
            }
        }

        void RefreshPaths()
        {
            if (paths == null) return;
            for (int p = 0; p < paths.Length; p++)
            {
                bool open = IsNodeUnlocked(paths[p].toNode) && IsNodeUnlocked(paths[p].fromNode);
                if (paths[p].dots == null) continue;
                for (int d = 0; d < paths[p].dots.Length; d++)
                {
                    if (paths[p].dots[d] != null) paths[p].dots[d].sprite = open ? dotUnlocked : dotLocked;
                }
            }
        }

        void RefreshPanel()
        {
            MapNode node = nodes[currentNode];
            if (node.levelNumber <= 0)
            {
                Set(titleText, "INICIO", availableColor);
                Set(nameText, "EL VIAJE", Color.white);
                Set(statusText, "", Color.white);
                Set(statLine1, "ELIGE UN", lockedColor);
                Set(statLine2, "NIVEL", lockedColor);
                if (badgeGroup != null) badgeGroup.SetActive(false);
                return;
            }

            LevelCatalog.LevelInfo info;
            LevelCatalog.TryGet(node.levelNumber, out info);
            int level = node.levelNumber;
            bool unlocked = GameProgress.IsUnlocked(level);
            bool completed = GameProgress.IsCompleted(level);
            bool hasScene = LevelCatalog.ResolveScene(level) != null;

            Set(titleText, info.title, availableColor);
            Set(nameText, info.name, Color.white);

            if (!unlocked)
            {
                Set(statusText, "BLOQUEADO", lockedColor);
                Set(statLine1, "COMPLETA EL", lockedColor);
                Set(statLine2, "NIVEL " + (level - 1), lockedColor);
            }
            else if (!hasScene)
            {
                Set(statusText, "PRÓXIMAMENTE", soonColor);
                Set(statLine1, "", lockedColor);
                Set(statLine2, "", lockedColor);
            }
            else if (completed)
            {
                Set(statusText, "COMPLETADO", completedColor);
                Set(statLine1, "GEMAS " + GameProgress.BestGems(level) + "/" + info.totalGems, Color.white);
                Set(statLine2, "TIEMPO " + GameProgress.FormatTime(GameProgress.BestTime(level)), Color.white);
            }
            else
            {
                Set(statusText, "DISPONIBLE", availableColor);
                Set(statLine1, "ENTER PARA", lockedColor);
                Set(statLine2, "JUGAR", lockedColor);
            }

            if (badgeGroup != null) badgeGroup.SetActive(true);
            if (badge != null && badgeSprites != null)
            {
                int idx = (unlocked ? 0 : 3) + (level - 1);
                if (idx >= 0 && idx < badgeSprites.Length) badge.sprite = badgeSprites[idx];
            }
        }

        static void Set(PixelText t, string text, Color c)
        {
            if (t == null) return;
            t.SetText(text);
            t.SetColor(c);
        }

        // ---------------------------------------------------------- Movimiento

        void WalkToNode(int index)
        {
            pendingNodes.Clear();
            int step = index > currentNode ? 1 : -1;
            for (int i = currentNode + step; i != index + step; i += step)
            {
                if (step > 0 && !IsNodeUnlocked(i)) break;
                pendingNodes.Enqueue(i);
            }
            if (pendingNodes.Count > 0) TryWalkTo(pendingNodes.Dequeue());
        }

        void TryWalkTo(int index)
        {
            if (index < 0 || index >= nodes.Length || index == currentNode) return;
            if (!IsNodeUnlocked(index))
            {
                pendingNodes.Clear();
                GameAudio.Play("map_locked");
                return;
            }

            MapPath path = FindPath(currentNode, index);
            route.Clear();
            if (path != null && path.waypoints != null && path.waypoints.Length > 0)
            {
                bool forward = path.fromNode == currentNode;
                for (int i = 0; i < path.waypoints.Length; i++)
                    route.Add(path.waypoints[forward ? i : path.waypoints.Length - 1 - i]);
            }
            else
            {
                route.Add(nodes[currentNode].pixel);
                route.Add(nodes[index].pixel);
            }
            routeIndex = 1;
            targetNode = index;
        }

        MapPath FindPath(int a, int b)
        {
            if (paths == null) return null;
            for (int i = 0; i < paths.Length; i++)
            {
                if ((paths[i].fromNode == a && paths[i].toNode == b) || (paths[i].fromNode == b && paths[i].toNode == a)) return paths[i];
            }
            return null;
        }

        float mapStepTimer;

        void StepAlongRoute()
        {
            if (cat == null || routeIndex >= route.Count)
            {
                ArriveAtTarget();
                return;
            }

            Vector2 targetPx = route[routeIndex];
            Vector3 targetWorld = PxToWorld(targetPx, cat.transform.position.z);
            Vector3 pos = cat.transform.position;
            Vector3 delta = targetWorld - pos;

            // Animación según la dirección en pantalla del tramo actual.
            Vector2 seg = targetPx - route[routeIndex - 1];
            if (Mathf.Abs(seg.y) > Mathf.Abs(seg.x) * 0.9f) SetCatAnim(seg.y < 0f ? CatAnim.Arriba : CatAnim.Abajo, catFlip);
            else SetCatAnim(CatAnim.Lado, seg.x < 0f);

            float step = catSpeedPx / pixelsPerUnit * Time.deltaTime;
            mapStepTimer -= Time.deltaTime;
            if (mapStepTimer <= 0f)
            {
                mapStepTimer = 0.24f;
                GameAudio.Play("map_step", 0.6f);
            }
            if (delta.magnitude <= step)
            {
                cat.transform.position = targetWorld;
                routeIndex++;
                if (routeIndex >= route.Count) ArriveAtTarget();
            }
            else
            {
                cat.transform.position = pos + delta.normalized * step;
            }
        }

        void ArriveAtTarget()
        {
            if (targetNode >= 0) currentNode = targetNode;
            targetNode = -1;
            route.Clear();

            if (pendingNodes.Count > 0)
            {
                TryWalkTo(pendingNodes.Dequeue());
                return;
            }

            SetCatAnim(CatAnim.Idle, false);
            GameProgress.LastMapNode = currentNode;
            RefreshPanel();
        }

        void EnterCurrent()
        {
            int level = nodes[currentNode].levelNumber;
            if (level <= 0 || !GameProgress.IsUnlocked(level)) return;
            if (!SceneFlow.IsTransitioning) GameAudio.Play("map_enter");
            SceneFlow.EnterLevel(level);
        }

        int NodeAtPointer()
        {
            Vector2 w = MenuInput.PointerWorld(mapCamera);
            float r = nodeClickRadiusPx / pixelsPerUnit;
            for (int i = 0; i < nodes.Length; i++)
            {
                Vector3 p = PxToWorld(nodes[i].pixel, 0f);
                if (Vector2.Distance(w, new Vector2(p.x, p.y)) <= r) return i;
            }
            return -1;
        }

        // ---------------------------------------------------------- Animación

        void AnimateNodes()
        {
            nodeTimer += Time.unscaledDeltaTime;
            if (nodeTimer >= nodeFrameDuration)
            {
                nodeTimer -= nodeFrameDuration;
                nodeFrame++;
                RefreshNodes();
            }
        }

        void SetCatAnim(CatAnim anim, bool flip)
        {
            if (anim == catAnim && flip == catFlip) return;
            catAnim = anim;
            catFlip = flip;
            catFrame = 0;
            catTimer = 0f;
            ApplyCatSprite();
        }

        void AnimateCat()
        {
            catTimer += Time.unscaledDeltaTime;
            if (catTimer >= catFrameDuration)
            {
                catTimer -= catFrameDuration;
                catFrame = (catFrame + 1) % 2;
                ApplyCatSprite();
            }
        }

        void ApplyCatSprite()
        {
            if (cat == null || catSprites == null || catSprites.Length < 8) return;
            cat.sprite = catSprites[(int)catAnim * 2 + catFrame];
            cat.flipX = catFlip;
        }

        Vector3 PxToWorld(Vector2 px, float z)
        {
            Vector3 origin = transform.position;
            return new Vector3(origin.x + (px.x - mapSizePx.x * 0.5f) / pixelsPerUnit,
                               origin.y + (mapSizePx.y * 0.5f - px.y) / pixelsPerUnit, z);
        }
    }
}
