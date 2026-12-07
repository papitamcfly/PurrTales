using UnityEngine;

namespace PurrTales
{
    /// <summary>
    /// Conducto de energía arcana de La Fortaleza (definido en el array "conduits" de Nivel3_Salas.json).
    /// Soporta orientación horizontal y vertical (rotando visual 90 grados) y longitud variable (3 o 4 celdas).
    /// Cicla entre fase ON (letal al contacto) y OFF (seguro), con telegrafía clara durante los últimos 0.25 s de OFF.
    /// </summary>
    [RequireComponent(typeof(BoxCollider2D))]
    public class EnergyConduit : MonoBehaviour, ILevelResettable
    {
        [Header("Visuales")]
        public SpriteRenderer spriteRenderer;
        [Tooltip("Los 8 cuadros de N3_Conducto_Energia (48x16).")]
        public Sprite[] frames;
        public SpriteRenderer glow;
        public float onFrameDuration = 0.06f;

        [Header("Ciclo ON/OFF")]
        public float onSeconds = 1.2f;
        public float offSeconds = 1.5f;
        [Tooltip("Fase inicial en segundos (sincronizada con phase en Nivel3_Salas.json).")]
        public float initialPhase = 0f;
        [Tooltip("Segundos de telegrafía antes de pasar de OFF a ON.")]
        public float telegraphSeconds = 0.25f;
        public bool vertical;
        [Tooltip("Reloj de sala: arranca al entrar en la sala y se reinicia al reaparecer.")]
        public RoomClock clock = new RoomClock();

        static readonly Color OnColor = Color.white;
        static readonly Color OffColor = new Color(0.32f, 0.22f, 0.42f, 0.32f);
        static readonly Color WarnA = new Color(1f, 0.58f, 0.96f, 0.78f);
        static readonly Color WarnB = new Color(1f, 0.88f, 0.48f, 0.92f);
        static readonly Color GlowOnColor = new Color(0.76f, 0.36f, 1f, 0.52f);
        static readonly Color GlowWarnColor = new Color(1f, 0.72f, 0.45f, 0.36f);

        BoxCollider2D col;
        bool isOn;
        bool suppressed;
        float animTimer;

        public bool IsOn { get { return isOn && !suppressed; } }

        void Awake()
        {
            col = GetComponent<BoxCollider2D>();
            col.isTrigger = true;
            if (spriteRenderer == null) spriteRenderer = GetComponentInChildren<SpriteRenderer>();
            Evaluate(0f, 0f);
            HazardRegistry.Register(this, "energy-conduit", "CONDUCTO DE ENERGÍA", "PULSA EN CICLOS ON/OFF - CRUZA CUANDO SE APAGUE");
        }

        void OnEnable()
        {
            LevelSession.Register(this);
        }

        void OnDisable()
        {
            LevelSession.Unregister(this);
            HazardRegistry.Unregister(this);
        }

        void Update()
        {
            if (suppressed) return;
            float dt = Time.deltaTime;
            animTimer += dt;
            float t = clock.Tick(dt) ? clock.Elapsed : 0f;
            Evaluate(t, animTimer);
        }

        void Evaluate(float t, float visualTime)
        {
            bool active;
            bool telegraph = false;
            if (offSeconds <= 1e-6f)
            {
                active = true;
            }
            else
            {
                float period = Mathf.Max(0.05f, onSeconds + offSeconds);
                float u = Mathf.Repeat(t + initialPhase, period);
                active = u < onSeconds;
                if (!active)
                {
                    float remaining = period - u;
                    telegraph = remaining <= Mathf.Min(telegraphSeconds, offSeconds);
                }
            }

            isOn = active;
            if (col != null) col.enabled = active && !suppressed;

            if (spriteRenderer != null)
            {
                if (active)
                {
                    Sprite sp = HazardUtil.Loop(frames, visualTime, onFrameDuration);
                    if (sp != null) spriteRenderer.sprite = sp;
                    spriteRenderer.color = OnColor;
                }
                else if (telegraph)
                {
                    Sprite sp = HazardUtil.Loop(frames, visualTime, onFrameDuration * 1.4f);
                    if (sp != null) spriteRenderer.sprite = sp;
                    bool blink = Mathf.Repeat(Time.time * 22f, 1f) < 0.5f;
                    spriteRenderer.color = blink ? WarnB : WarnA;
                }
                else
                {
                    if (frames != null && frames.Length > 0) spriteRenderer.sprite = frames[0];
                    spriteRenderer.color = OffColor;
                }
            }

            if (glow != null)
            {
                if (active)
                {
                    glow.enabled = true;
                    float pulse = 0.85f + 0.15f * Mathf.Sin(Time.time * 12f);
                    Color c = GlowOnColor;
                    c.a *= pulse;
                    glow.color = c;
                }
                else if (telegraph)
                {
                    glow.enabled = true;
                    float blink = Mathf.Repeat(Time.time * 22f, 1f) < 0.5f ? 1f : 0.4f;
                    Color c = GlowWarnColor;
                    c.a *= blink;
                    glow.color = c;
                }
                else
                {
                    glow.enabled = false;
                }
            }
        }

        void OnTriggerEnter2D(Collider2D other) { Touch(other); }
        void OnTriggerStay2D(Collider2D other) { Touch(other); }

        void Touch(Collider2D other)
        {
            if (!isOn || suppressed) return;
            PlayerDeathHandler p = HazardUtil.FromCollider(other);
            if (p != null) p.Die();
        }

        /// <summary>Desactiva o reactiva el conducto desde el Jefe Final (al derrotarlo).</summary>
        public void SetSuppressed(bool value)
        {
            suppressed = value;
            if (suppressed)
            {
                isOn = false;
                if (col != null) col.enabled = false;
                if (spriteRenderer != null)
                {
                    if (frames != null && frames.Length > 0) spriteRenderer.sprite = frames[0];
                    spriteRenderer.color = new Color(0.25f, 0.18f, 0.35f, 0.14f);
                }
                if (glow != null) glow.enabled = false;
            }
            else
            {
                Evaluate(clock.Elapsed, animTimer);
            }
        }

        public void ResetForRespawn()
        {
            suppressed = false;
            clock.Reset();
            Evaluate(0f, 0f);
        }
    }
}
