using System;
using System.Collections.Generic;
using UnityEngine;

namespace PurrTales
{
    /// <summary>
    /// Cerebro de la Torre (Nivel 2): valores de la especificación (los mismos que verificó el simulador),
    /// reloj de la sala (arranca en 0 al entrar a una sala o al reaparecer, como en el simulador),
    /// estado de las campanas (bloques azul / naranja), del gong y de los cascabeles de cara B.
    /// Va en GameSystems; las piezas lo consultan con <see cref="Instance"/> o con los atajos estáticos.
    /// </summary>
    [DefaultExecutionOrder(-200)]
    [DisallowMultipleComponent]
    public class TowerLevel : MonoBehaviour, ILevelResettable
    {
        [Serializable]
        public class Spec
        {
            public float beat = 1.2f, halfBeat = 0.6f;
            public float runeSpeed = 16f, runeKeep = 0.45f, hasteMin = 10f, veilMin = 23f;
            public float frostAccel = 0.25f, frostDecel = 3f;
            public float bubbleHold = 0.2f, bubbleSpeed = 24f, bubbleFly = 0.3f, bubbleRespawn = 1f, bubbleRadius = 0.6f;
            public float cannonSpeed = 26f, cannonFly = 0.35f, cannonMinHold = 0.12f, cannonRespawn = 0.6f;
            public float echoStep = 3f, echoSpeed = 18f;
            public float gongOpen = 3.6f, keyRadius = 1.1f;
            public float lowGravity = 0.35f, lowGravityFall = 8f;
            public float rushRadius = 0.6f, orbRadius = 0.5f, orbRespawn = 2.5f;
            public float crumbleShake = 0.5f, crumbleGone = 2.5f;
            public float springSpeed = 18f;
            public float gearSpeed = 20f, gearReturn = 3f, gearPause = 0.4f, gearDelay = 0.1f;
            public float crusherFall = 24f, crusherRise = 2f, crusherWait = 0.6f, crusherTell = 0.25f;
            public float armorSpeed = 1.5f, armorTurn = 0.4f;
            public float boltSpeed = 14f, boltStuck = 2f;
            public float windSpeed = 10f, fogSpeed = 2.5f, counterSpeed = 4f;
        }

        public static TowerLevel Instance { get; private set; }
        static readonly Spec fallback = new Spec();
        public static Spec S { get { return Instance != null ? Instance.spec : fallback; } }

        public Spec spec = new Spec();

        [Header("Tiles especiales (los consulta el gato bajo sus pies)")]
        public List<Vector2Int> specialCells = new List<Vector2Int>();
        public string specialChars = "";

        [Header("Cascabeles de cara B")]
        public int totalBSideBells = 6;

        /// <summary>Se dispara al entrar a una sala nueva y al reaparecer: las piezas vuelven a su estado inicial.</summary>
        public static event Action Restarted;
        /// <summary>Cada dash del gato (dirección en 8 sentidos).</summary>
        public static event Action<Vector2> Dashed;

        readonly Dictionary<Vector2Int, char> special = new Dictionary<Vector2Int, char>();
        static readonly HashSet<string> bsideBells = new HashSet<string>();
        float roomStart;
        RoomZone lastRoom;
        PlayerDash hookedDash;

        /// <summary>Reloj de la sala actual.</summary>
        public static float T { get { return Instance != null ? Time.time - Instance.roomStart : Time.time; } }
        /// <summary>0 = bloques azules sólidos, 1 = naranjas sólidos.</summary>
        public int Bell { get; private set; }
        /// <summary>Hasta cuándo (reloj de sala) están abiertas las rejas rúnicas.</summary>
        public float GongUntil { get; private set; }
        public bool GatesOpen { get { return T < GongUntil; } }
        public static int BSideBells { get { return bsideBells.Count; } }

        void Awake()
        {
            Instance = this;
            special.Clear();
            int n = Mathf.Min(specialCells.Count, specialChars != null ? specialChars.Length : 0);
            for (int i = 0; i < n; i++) special[specialCells[i]] = specialChars[i];
            LevelSession.Register(this);
            roomStart = Time.time;
            GongUntil = -99f;
        }

        void OnDestroy()
        {
            if (Instance == this) Instance = null;
            LevelSession.Unregister(this);
            if (hookedDash != null) hookedDash.DashStarted -= OnDash;
        }

        void Start()
        {
            HookPlayer();
        }

        void HookPlayer()
        {
            PlayerDeathHandler p = HazardUtil.Player;
            if (p == null || p.dash == null || hookedDash == p.dash) return;
            if (hookedDash != null) hookedDash.DashStarted -= OnDash;
            hookedDash = p.dash;
            hookedDash.DashStarted += OnDash;
        }

        void FixedUpdate()
        {
            if (hookedDash == null) HookPlayer();
            LevelDirector d = LevelDirector.Instance;
            RoomZone room = d != null ? d.CurrentRoom : null;
            if (room != lastRoom)
            {
                lastRoom = room;
                Restart();
            }
        }

        public void ResetForRespawn()
        {
            Restart();
        }

        void Restart()
        {
            roomStart = Time.time;
            Bell = 0;
            GongUntil = -99f;
            if (Restarted != null) Restarted();
        }

        void OnDash(Vector2 dir)
        {
            Bell = 1 - Bell;
            if (Dashed != null) Dashed(dir);
        }

        public void StrikeGong()
        {
            GongUntil = T + spec.gongOpen;
        }

        // ------------------------------------------------------------------ utilidades

        public char CharAt(Vector2Int cell)
        {
            char c;
            return special.TryGetValue(cell, out c) ? c : '\0';
        }

        public static char At(Vector2Int cell)
        {
            return Instance != null ? Instance.CharAt(cell) : '\0';
        }

        /// <summary>Onda cuadrada del reloj de sala: true durante <paramref name="duty"/> de cada <paramref name="period"/>.</summary>
        public static bool PhaseOn(float period, float duty, float offset)
        {
            if (period <= 0f) return true;
            return Mathf.Repeat(T + offset, period) < duty - 1e-6f;
        }

        /// <summary>Segundos que faltan para el próximo encendido (0 si ya está encendido).</summary>
        public static float UntilOn(float period, float duty, float offset)
        {
            if (period <= 0f) return 0f;
            float u = Mathf.Repeat(T + offset, period);
            return u < duty ? 0f : period - u;
        }

        public static bool CollectBSideBell(string id)
        {
            return bsideBells.Add(id);
        }

        public static bool HasBSideBell(string id)
        {
            return bsideBells.Contains(id);
        }

        /// <summary>Posición en una ruta recorrida a velocidad constante, ida y vuelta (o en bucle), con pausas en cada punto.</summary>
        public static Vector2 PathPos(Vector2[] pts, float speed, float t, float pause, bool loop)
        {
            if (pts == null || pts.Length == 0) return Vector2.zero;
            if (pts.Length == 1 || speed <= 0f) return pts[0];
            int n = pts.Length;
            int segs = loop ? n : (n - 1) * 2;
            float total = 0f;
            for (int i = 0; i < segs; i++)
            {
                Vector2 a, b;
                Seg(pts, i, loop, out a, out b);
                total += Vector2.Distance(a, b) / speed + pause;
            }
            if (total <= 0f) return pts[0];
            float u = Mathf.Repeat(t, total);
            for (int i = 0; i < segs; i++)
            {
                Vector2 a, b;
                Seg(pts, i, loop, out a, out b);
                float d = Vector2.Distance(a, b) / speed;
                if (u < pause) return a;
                u -= pause;
                if (u < d) return Vector2.Lerp(a, b, d > 0f ? u / d : 1f);
                u -= d;
            }
            return pts[0];
        }

        static void Seg(Vector2[] pts, int i, bool loop, out Vector2 a, out Vector2 b)
        {
            int n = pts.Length;
            if (loop) { a = pts[i]; b = pts[(i + 1) % n]; return; }
            if (i < n - 1) { a = pts[i]; b = pts[i + 1]; return; }
            int k = i - (n - 1);              // vuelta: segmentos al revés
            a = pts[n - 1 - k];
            b = pts[n - 2 - k];
        }

        /// <summary>Capas macizas de la Torre (sin madera de un sentido ni rejas).</summary>
        public static LayerMask SolidMask
        {
            get { return GameLayers.MaskOf(GameLayers.Ground, GameLayers.Wall, GameLayers.PortalSurface); }
        }

        public static void Toast(string main, string sub, float seconds)
        {
            LevelDirector d = LevelDirector.Instance;
            if (d != null && d.hud != null) d.hud.Toast(main, sub, seconds);
        }
    }
}
