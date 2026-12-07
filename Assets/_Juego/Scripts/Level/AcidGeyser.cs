using UnityEngine;
using UnityEngine.Events;

namespace PurrTales
{
    /// <summary>
    /// Géiser de ácido en el piso (el objeto vive en el centro de la base, sobre el piso).
    /// Ciclo: Reposo (burbujea) → Aviso (brilla, <see cref="warnTime"/> s) → Erupción (columna de <see cref="columnHeight"/> tiles
    /// que mata) → Reposo. <see cref="startOffset"/> desfasa varios géiseres para encadenarlos con ritmo.
    /// Cuadros: N1_Geiser_Base (0-3 reposo, 4-5 aviso), N1_Geiser_Chorro (4, mosaico vertical), N1_Geiser_Tope (4).
    /// </summary>
    public class AcidGeyser : MonoBehaviour, ILevelResettable
    {
        public enum GeyserState { Idle, Warning, Erupting }

        public SpriteRenderer baseRenderer;
        public SpriteRenderer columnRenderer;
        public SpriteRenderer topRenderer;
        public Sprite[] baseIdleFrames;
        public Sprite[] baseWarnFrames;
        public Sprite[] columnFrames;
        public Sprite[] topFrames;
        public float frameDuration = 0.12f;

        [Header("Ciclo")]
        [Tooltip("Altura de la columna en tiles.")]
        public float columnHeight = 4f;
        public float idleTime = 2f;
        public float warnTime = 0.5f;
        public float eruptTime = 1.1f;
        [Tooltip("Segundos que tarda la columna en alcanzar su altura.")]
        public float growTime = 0.12f;
        [Tooltip("Adelanta el ciclo estos segundos.")]
        public float startOffset = 0f;
        [Tooltip("Mitad del ancho del hitbox de la columna.")]
        public float hitHalfWidth = 0.34f;
        public RoomClock clock = new RoomClock();
        public float warnShakeAmplitude = 0.02f;

        public UnityEvent onWarning;
        public UnityEvent onErupt;
        public UnityEvent onRest;

        public GeyserState State { get { return state; } }

        GeyserState state = GeyserState.Idle;
        float currentHeight;
        float animTimer;
        Rect hitRect;
        bool hitActive;
        float nextShake;

        float Cycle { get { return Mathf.Max(0.1f, idleTime + warnTime + eruptTime); } }

        void Awake()
        {
            if (baseRenderer == null) baseRenderer = GetComponentInChildren<SpriteRenderer>();
            HazardRegistry.Register(this, "geyser", "GÉISER DE ÁCIDO", "BRILLA ANTES DE ESCUPIR - APRENDE SU RITMO");
            Apply();
        }

        void OnEnable() { LevelSession.Register(this); }

        void OnDisable()
        {
            LevelSession.Unregister(this);
            HazardRegistry.Unregister(this);
        }

        public void ResetForRespawn()
        {
            clock.Reset();
            state = GeyserState.Idle;
            currentHeight = 0f;
            Apply();
        }

        void Update()
        {
            if (clock.Tick(Time.deltaTime)) UpdateCycle();
            Apply();
        }

        void SetState(GeyserState next)
        {
            if (next == state) return;
            state = next;
            if (next == GeyserState.Warning && onWarning != null) onWarning.Invoke();
            else if (next == GeyserState.Erupting && onErupt != null) onErupt.Invoke();
            else if (next == GeyserState.Idle && onRest != null) onRest.Invoke();
            if (next == GeyserState.Warning) GameAudio.PlayAt("geyser_warn", transform.position, 0.7f);
            else if (next == GeyserState.Erupting) GameAudio.PlayAt("geyser_erupt", transform.position, 0.8f);
        }

        void UpdateCycle()
        {
            float t = Mathf.Repeat(clock.Elapsed + startOffset, Cycle);
            if (t < idleTime)
            {
                SetState(GeyserState.Idle);
                currentHeight = 0f;
            }
            else if (t < idleTime + warnTime)
            {
                SetState(GeyserState.Warning);
                currentHeight = 0f;
            }
            else
            {
                SetState(GeyserState.Erupting);
                float u = t - idleTime - warnTime;
                float grow = Mathf.Clamp01(u / Mathf.Max(0.01f, growTime));
                float shrink = Mathf.Clamp01((eruptTime - u) / Mathf.Max(0.01f, growTime));
                currentHeight = columnHeight * Mathf.Min(grow, shrink);
            }
        }

        void Apply()
        {
            animTimer += Time.deltaTime;
            Vector3 p = transform.position;
            bool erupting = state == GeyserState.Erupting && currentHeight > 0.05f;
            hitActive = erupting;
            if (erupting)
                hitRect = new Rect(p.x - hitHalfWidth, p.y, hitHalfWidth * 2f, Mathf.Max(0.05f, currentHeight - 0.15f));

            if (baseRenderer != null)
            {
                Sprite[] set = state == GeyserState.Warning && baseWarnFrames != null && baseWarnFrames.Length > 0 ? baseWarnFrames : baseIdleFrames;
                float dur = state == GeyserState.Warning ? frameDuration * 0.6f : frameDuration;
                Sprite s = HazardUtil.Loop(set, animTimer, dur);
                if (s != null) baseRenderer.sprite = s;
                baseRenderer.transform.localPosition = state == GeyserState.Warning
                    ? new Vector3(Random.Range(-warnShakeAmplitude, warnShakeAmplitude), baseRenderer.transform.localPosition.y, 0f)
                    : new Vector3(0f, baseRenderer.transform.localPosition.y, 0f);
            }
            // La columna ocupa de y = 1 (sobre la base de 1 tile) hasta currentHeight; el tope va encima.
            float bodyH = Mathf.Max(0f, currentHeight - 2f);
            if (columnRenderer != null)
            {
                columnRenderer.enabled = erupting && bodyH > 0.01f;
                if (columnRenderer.enabled)
                {
                    HazardUtil.SetTiled(columnRenderer, HazardUtil.Loop(columnFrames, animTimer, frameDuration), new Vector2(1f, bodyH));
                    columnRenderer.transform.localPosition = new Vector3(0f, 1f + bodyH * 0.5f, 0f);
                }
            }
            if (topRenderer != null)
            {
                topRenderer.enabled = erupting;
                if (erupting)
                {
                    Sprite s = HazardUtil.Loop(topFrames, animTimer, frameDuration);
                    if (s != null) topRenderer.sprite = s;
                    topRenderer.transform.localPosition = new Vector3(0f, Mathf.Max(0.5f, currentHeight - 0.5f), 0f);
                }
            }
            if (state == GeyserState.Warning && clock.Running && Time.time >= nextShake)
            {
                nextShake = Time.time + 0.15f;
                HazardUtil.Shake(warnShakeAmplitude, 0.15f);
            }
        }

        void FixedUpdate()
        {
            if (!hitActive) return;
            PlayerDeathHandler p = HazardUtil.LivePlayer;
            if (p != null && HazardUtil.RectHitsPlayer(hitRect, 0.03f)) p.Die();
        }

        void OnDrawGizmosSelected()
        {
            Gizmos.color = new Color(0.5f, 1f, 0.3f, 0.6f);
            Vector3 p = transform.position;
            Gizmos.DrawWireCube(p + new Vector3(0f, columnHeight * 0.5f, 0f), new Vector3(hitHalfWidth * 2f, columnHeight, 0.1f));
        }
    }
}
